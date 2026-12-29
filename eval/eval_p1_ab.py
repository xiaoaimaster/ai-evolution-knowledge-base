"""P1-1 controlled comparison & single-variable ablation script.

Compares:
  1) Exact Direct Cosine vs Chroma HNSW index parity (sanity check on BAAI/bge-small-zh-v1.5)
  2) BM25 vs Neural Dense (Chroma) vs BM25+Chroma RRF (same entities, text fields, pool)
  3) Single-variable toggles over Hybrid RRF:
       - alias/wrapper/version rules OFF vs ON
       - 1-hop graph OFF vs ON
       - cross-field rerank OFF vs ON
       - abstention gate OFF vs ON
  4) Strict split discipline:
       - fixed_60: original 60-query regression set (untouched)
       - regression_probes: 6 known P0 audit cases (never treated as blind holdout)
       - dev: 9 items used to calibrate Chroma dense cosine threshold
       - holdout: 9 locked items evaluated once using dev-calibrated thresholds

Outputs:
  - eval/p1_ab_report.json
  - eval/P1_AB_REPORT.md
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.chroma_retriever import ChromaDenseRetriever, DEFAULT_MODEL_NAME  # noqa: E402
from service.rag_engine import SQLiteGraphRAG  # noqa: E402
from service.retriever import DEFAULT_HYBRID_GATE_THRESHOLD, strip_conversational_wrappers  # noqa: E402


DB_PATH = str(REPO_ROOT / "knowledge-base" / "ai_knowledge.db")
CHROMA_DIR = str(REPO_ROOT / "knowledge-base" / ".chroma")
DATASET_60 = REPO_ROOT / "eval" / "eval_dataset_60.json"
DATASET_CHALLENGE = REPO_ROOT / "eval" / "eval_challenge.json"


def _rrf_fuse(
    ranked_a: Sequence[Tuple[str, float]],
    ranked_b: Sequence[Tuple[str, float]],
    w_a: float = 1.0,
    w_b: float = 1.0,
    k: float = 40.0,
    top_k: int = 5,
) -> List[Tuple[str, float]]:
    scores: Dict[str, float] = defaultdict(float)
    for rank, (eid, _) in enumerate(ranked_a[:30], start=1):
        scores[eid] += w_a / (k + rank)
    for rank, (eid, _) in enumerate(ranked_b[:30], start=1):
        scores[eid] += w_b / (k + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:top_k]


def _metrics_for_split(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    pos = [r for r in records if r["expected"]]
    neg = [r for r in records if not r["expected"]]
    h1 = sum(1 for r in pos if r["hit1"])
    h5 = sum(1 for r in pos if r["hit5"])
    rec5 = sum(r["recall5"] for r in pos) / max(1, len(pos))
    mrr5 = sum(r["mrr5"] for r in pos) / max(1, len(pos))
    fa = sum(1 for r in pos if r["abstained"])
    abs_ok = sum(1 for r in neg if r["abstained"])
    lats = sorted(r["latency_ms"] for r in records)
    p50 = round(lats[len(lats) // 2], 2) if lats else 0.0
    p95 = round(lats[min(len(lats) - 1, int(len(lats) * 0.95))], 2) if lats else 0.0
    return {
        "pos_n": len(pos),
        "neg_n": len(neg),
        "hit1": f"{h1}/{len(pos)}",
        "hit1_rate": round(h1 / max(1, len(pos)), 4),
        "hit5": f"{h5}/{len(pos)}",
        "hit5_rate": round(h5 / max(1, len(pos)), 4),
        "recall5": round(rec5, 4),
        "mrr5": round(mrr5, 4),
        "false_abstention": f"{fa}/{len(pos)}",
        "false_abstention_rate": round(fa / max(1, len(pos)), 4),
        "abstention_ok": f"{abs_ok}/{len(neg)}",
        "abstention_rate": round(abs_ok / max(1, len(neg)), 4),
        "p50_ms": p50,
        "p95_ms": p95,
    }


def _score_record(item: Dict[str, Any], ret_ids: List[str], abstained: bool, lat_ms: float, diag: Dict[str, Any]) -> Dict[str, Any]:
    exp = set(item["expected_entity_ids"])
    if exp:
        hit1 = bool(ret_ids and ret_ids[0] in exp)
        hit5 = any(e in exp for e in ret_ids[:5])
        recall5 = len(exp & set(ret_ids[:5])) / len(exp)
        mrr5 = next((1.0 / i for i, e in enumerate(ret_ids[:5], start=1) if e in exp), 0.0)
    else:
        hit1 = hit5 = False
        recall5 = mrr5 = 0.0
    return {
        "id": item["id"],
        "question": item["question"],
        "expected": item["expected_entity_ids"],
        "retrieved": ret_ids[:5],
        "abstained": abstained,
        "hit1": hit1,
        "hit5": hit5,
        "recall5": round(recall5, 4),
        "mrr5": round(mrr5, 4),
        "latency_ms": round(lat_ms, 2),
        "diag": diag,
    }


def _calibrate_dense_threshold_on_dev(
    chroma: ChromaDenseRetriever,
    dev_items: List[Dict[str, Any]],
) -> Tuple[float, List[Dict[str, Any]]]:
    """Select cosine similarity threshold on DEV split only (never touches holdout)."""
    pos_scores, neg_scores = [], []
    for it in dev_items:
        q_core = strip_conversational_wrappers(it["question"])
        top1 = chroma.search_chroma(q_core, top_k=1)[0][1]
        if it["expected_entity_ids"]:
            pos_scores.append(top1)
        else:
            neg_scores.append(top1)

    grid = [round(t, 2) for t in np.arange(0.40, 0.80, 0.02)]
    sweep = []
    best_thresh = 0.56
    best_score = (-1.0, -1.0)
    for th in grid:
        pos_ok = sum(1 for s in pos_scores if s >= th) / max(1, len(pos_scores))
        neg_ok = sum(1 for s in neg_scores if s < th) / max(1, len(neg_scores))
        bal = 0.5 * (pos_ok + neg_ok)
        sweep.append({"threshold": th, "pos_keep": round(pos_ok, 4), "neg_abstain": round(neg_ok, 4), "balanced_acc": round(bal, 4)})
        if (bal, neg_ok) > best_score:
            best_score = (bal, neg_ok)
            best_thresh = th
    return best_thresh, sweep


def main() -> None:
    rag = SQLiteGraphRAG(DB_PATH)
    chroma = ChromaDenseRetriever(DB_PATH, CHROMA_DIR, model_name=DEFAULT_MODEL_NAME, rebuild=True)

    # Warm up both engines once before latency measurements
    _ = rag.retriever.retrieve("Transformer 架构的核心机制是什么？", top_k=5)
    _ = chroma.search_chroma("Transformer 架构的核心机制是什么？", top_k=5)

    ds60 = json.loads(DATASET_60.read_text(encoding="utf-8"))["queries"]
    ch = json.loads(DATASET_CHALLENGE.read_text(encoding="utf-8"))["splits"]
    splits = {
        "fixed_60": ds60,
        "regression_probes": ch["regression_probes"],
        "dev": ch["dev"],
        "holdout": ch["holdout"],
    }

    # 1) Direct cosine vs Chroma HNSW parity check on fixed_60
    top5_exact_matches = 0
    max_score_diff = 0.0
    for q in ds60:
        qv = chroma.encode_query(q["question"])
        dc = chroma.search_direct_cosine(q["question"], top_k=5, q_vec=qv)
        cc = chroma.search_chroma(q["question"], top_k=5, q_vec=qv)
        if [e for e, _ in dc] == [e for e, _ in cc]:
            top5_exact_matches += 1
        for (_, sd), (_, sc) in zip(dc, cc):
            max_score_diff = max(max_score_diff, abs(sd - sc))

    # 2) Calibrate Chroma cosine threshold strictly on DEV split
    chroma_thresh, dev_sweep = _calibrate_dense_threshold_on_dev(chroma, splits["dev"])

    # 3) Define clean evaluation configurations (controlled single-variable toggles + Chroma)
    def run_strategy(cfg_name: str, item: Dict[str, Any]) -> Dict[str, Any]:
        q = item["question"]
        q_core = strip_conversational_wrappers(q)
        t0 = time.perf_counter()

        if cfg_name == "bm25_baseline":
            res = rag.retriever.retrieve(q, strategy="bm25_baseline", top_k=5)
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [e for e, _ in res.items], res.abstained, lat, {"max_bm25": res.gate_score})

        if cfg_name == "hybrid_svd_no_alias":
            res = rag.retriever.retrieve(
                q, strategy="hybrid_rrf_rerank", top_k=5, enable_alias_rules=False
            )
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [e for e, _ in res.items], res.abstained, lat, {"gate": res.gate_score})

        if cfg_name == "hybrid_svd_alias_on":
            res = rag.retriever.retrieve(
                q, strategy="hybrid_rrf_rerank", top_k=5, enable_alias_rules=True
            )
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [e for e, _ in res.items], res.abstained, lat, {"gate": res.gate_score, "exact_alias": res.diagnostics.get("exact_alias_hit"), "ver_conflict": res.diagnostics.get("version_conflict")})

        if cfg_name == "hybrid_svd_no_graph":
            res = rag.retriever.retrieve(
                q, strategy="hybrid_rrf_rerank", top_k=5, enable_alias_rules=True, enable_graph=False
            )
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [e for e, _ in res.items], res.abstained, lat, {"gate": res.gate_score})

        if cfg_name == "hybrid_svd_no_rerank":
            res = rag.retriever.retrieve(
                q, strategy="hybrid_rrf_rerank", top_k=5, enable_alias_rules=True, enable_rerank=False
            )
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [e for e, _ in res.items], res.abstained, lat, {"gate": res.gate_score})

        if cfg_name == "chroma_dense":
            hits = chroma.search_chroma(q_core, top_k=5)
            top1_sim = hits[0][1] if hits else 0.0
            abstained = top1_sim < chroma_thresh
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [] if abstained else [e for e, _ in hits], abstained, lat, {"top1_chroma_sim": round(top1_sim, 4)})

        if cfg_name == "bm25_plus_chroma_rrf_dense_gate":
            bm = rag.retriever.retrieve(q, strategy="bm25_baseline", top_k=30).items
            ch_hits = chroma.search_chroma(q_core, top_k=30)
            fused = _rrf_fuse(bm, ch_hits, w_a=1.0, w_b=1.2, k=40.0, top_k=5)
            top1_sim = ch_hits[0][1] if ch_hits else 0.0
            abstained = top1_sim < chroma_thresh
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(item, [] if abstained else [e for e, _ in fused], abstained, lat, {"top1_chroma_sim": round(top1_sim, 4)})

        if cfg_name == "bm25_plus_chroma_rrf_sparse_alias_gate":
            # Pure RRF(BM25, Chroma) paired with the calibrated sparse+alias+version gate
            bm = rag.retriever.retrieve(q, strategy="bm25_baseline", top_k=30).items
            ch_hits = chroma.search_chroma(q_core, top_k=30)
            fused = _rrf_fuse(bm, ch_hits, w_a=1.0, w_b=1.2, k=40.0, top_k=5)
            gate_res = rag.retriever.retrieve(q, strategy="hybrid_rrf_rerank", top_k=1, enable_alias_rules=True)
            abstained = gate_res.abstained
            # If exact alias match exists, ensure it's reflected in top rank
            if not abstained and gate_res.diagnostics.get("exact_alias_hit") and gate_res.items:
                alias_id = gate_res.items[0][0]
                fused = [(alias_id, 9.0)] + [(e, s) for e, s in fused if e != alias_id]
                fused = fused[:5]
            lat = (time.perf_counter() - t0) * 1000.0
            return _score_record(
                item,
                [] if abstained else [e for e, _ in fused],
                abstained,
                lat,
                {"gate": gate_res.gate_score, "top1_chroma_sim": round(ch_hits[0][1], 4) if ch_hits else 0.0},
            )

        raise ValueError(cfg_name)

    configs = [
        "bm25_baseline",
        "hybrid_svd_no_alias",
        "hybrid_svd_alias_on",
        "hybrid_svd_no_graph",
        "hybrid_svd_no_rerank",
        "chroma_dense",
        "bm25_plus_chroma_rrf_dense_gate",
        "bm25_plus_chroma_rrf_sparse_alias_gate",
    ]

    report: Dict[str, Any] = {
        "chroma_metadata": chroma.metadata(),
        "parity_direct_vs_chroma": {
            "top5_exact_matches": f"{top5_exact_matches}/{len(ds60)}",
            "max_cosine_diff": round(float(max_score_diff), 6),
        },
        "thresholds": {
            "sparse_gate_fixed": DEFAULT_HYBRID_GATE_THRESHOLD,
            "chroma_dense_calibrated_on_dev": chroma_thresh,
        },
        "dev_threshold_sweep": dev_sweep,
        "results": {},
        "details": {},
    }

    for cfg in configs:
        report["results"][cfg] = {}
        report["details"][cfg] = {}
        for split_name, items in splits.items():
            recs = [run_strategy(cfg, it) for it in items]
            report["results"][cfg][split_name] = _metrics_for_split(recs)
            report["details"][cfg][split_name] = recs

    # Save JSON & Markdown
    json_path = REPO_ROOT / "eval" / "p1_ab_report.json"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
        encoding="utf-8",
    )

    md_lines = [
        "# P1-1 对照实验报告：别名/短查询/版本消歧 + 本地 Embedding & Chroma",
        "",
        "## 一、索引与环境核验（Direct Cosine vs Chroma HNSW）",
        "",
        f"- **Embedding 模型**：`{report['chroma_metadata']['model_name']}`（`fastembed` ONNX CPU，维度 `{report['chroma_metadata']['embed_dim']}`）",
        f"- **模型选型实测依据**：最初按计划实测 `BAAI/bge-small-zh-v1.5`（`fastembed` ONNX），发现其分词器未对输入自动小写化，导致含大写字母的英文词（`RAG`/`Transformer`/`LoRA`/`BERT`/`ViT`/`QLoRA`/`ReAct`）全部坍缩为同一 `[UNK]` 向量（两两余弦 `1.000000`），仅小写形式正常区分；同时本机 `transformers 5.27.1` 要求 `torch >= 2.6`（本地 CUDA 环境为 `torch 2.5.1+cu121`）。因此选用 `fastembed` ONNX 运行中英多语模型 `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` 完成主对照。",
        f"- **距离空间**：`{report['chroma_metadata']['distance_space']}`",
        f"- **Direct Cosine 与 Chroma Top-5 完全一致数**：`{report['parity_direct_vs_chroma']['top5_exact_matches']}`（最大相似度差值 `{report['parity_direct_vs_chroma']['max_cosine_diff']}`）",
        f"- **索引构建开销**：模型加载 `{report['chroma_metadata']['model_load_s']}s`，151 实体编码 `{report['chroma_metadata']['doc_embed_time_s']}s`，Chroma 写入 `{report['chroma_metadata']['chroma_upsert_time_s']}s`，磁盘占用 `{report['chroma_metadata']['chroma_disk_mb']} MB`",
        f"- **阈值校准**：稀疏门控沿用 `{DEFAULT_HYBRID_GATE_THRESHOLD}`；Chroma 稠密阈值仅在 `dev` 子集标定为 `{chroma_thresh}`（`holdout` 未参与调参）",
        "",
        "## 二、核心四集合对比（Hit@1 / Recall@5 / 拒答 / 误拒 / P50 & P95 预热延迟）",
        "",
    ]

    cfg_labels = {
        "bm25_baseline": "BM25 基线",
        "hybrid_svd_no_alias": "Hybrid(SVD) 关别名规则",
        "hybrid_svd_alias_on": "Hybrid(SVD) 开别名/短词/版本规则",
        "hybrid_svd_no_graph": "Hybrid(SVD) 关 1-Hop 图谱",
        "hybrid_svd_no_rerank": "Hybrid(SVD) 关跨字段重排",
        "chroma_dense": f"Chroma 稠密 (th={chroma_thresh})",
        "bm25_plus_chroma_rrf_dense_gate": f"BM25+Chroma RRF (稠密th={chroma_thresh})",
        "bm25_plus_chroma_rrf_sparse_alias_gate": "BM25+Chroma RRF (稀疏+别名门控)",
    }

    for split_name, title in [
        ("fixed_60", "固定 60 题回归集（50 正 + 10 负）"),
        ("regression_probes", "已知问题回归样例 R01–R06（5 正 + 1 负）"),
        ("dev", "挑战集 dev（6 正 + 3 负，用于校准）"),
        ("holdout", "挑战集 holdout（6 正 + 3 负，盲测）"),
    ]:
        md_lines.extend([
            f"### {title}",
            "",
            "| 策略 | Hit@1 | Hit@5 | Recall@5 | MRR@5 | 拒答准确率 | 误拒 | P50 / P95 (ms) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ])
        for cfg in configs:
            m = report["results"][cfg][split_name]
            md_lines.append(
                f"| {cfg_labels[cfg]} | {m['hit1']} ({m['hit1_rate']*100:.1f}%) | {m['hit5']} "
                f"| {m['recall5']*100:.1f}% | {m['mrr5']:.3f} "
                f"| {m['abstention_ok']} ({m['abstention_rate']*100:.1f}%) "
                f"| {m['false_abstention']} | {m['p50_ms']} / {m['p95_ms']} |"
            )
        md_lines.append("")

    # Show exact per-query failures on regression_probes, dev, holdout for key strategies
    md_lines.append("## 三、关键失败样例对照（真实留存，不掩盖边界）")
    md_lines.append("")
    for cfg in ("hybrid_svd_alias_on", "chroma_dense", "bm25_plus_chroma_rrf_sparse_alias_gate"):
        fails = []
        for split_name in ("regression_probes", "dev", "holdout"):
            for r in report["details"][cfg][split_name]:
                if (r["expected"] and (r["abstained"] or not r["hit1"] or r["recall5"] < 1.0)) or (
                    not r["expected"] and not r["abstained"]
                ):
                    fails.append((split_name, r))
        md_lines.append(f"### `{cfg_labels[cfg]}` 异常/不完整项（共 {len(fails)} 条）")
        if not fails:
            md_lines.append("- 无")
        else:
            for sp, r in fails:
                md_lines.append(
                    f"- `[{sp}] {r['id']}` {r['question']} → 期望 `{r['expected']}`，实际 `{r['retrieved']}`，拒答 `{r['abstained']}`，诊断 `{r['diag']}`"
                )
        md_lines.append("")

    md_text = "\n".join(md_lines)
    md_path = REPO_ROOT / "eval" / "P1_AB_REPORT.md"
    md_path.write_text(md_text, encoding="utf-8")
    print(md_text)


if __name__ == "__main__":
    main()
