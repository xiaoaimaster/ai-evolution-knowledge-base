"""Reproducible 4-Strategy RAG Evaluation Suite for AI Evolution Knowledge Base.

Delegates directly to the shared retriever (`service.retriever.SharedKnowledgeRetriever`)
used by the FastAPI service (`service.rag_engine` / `service.main`) so offline evaluation
and live API behavior stay strictly aligned.

Zero GPU / zero heavy ML dependencies (uses Python stdlib + NumPy).
"""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Allow running from repo root or eval/ directory
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.rag_engine import SQLiteGraphRAG  # noqa: E402
from service.retriever import (  # noqa: E402
    DEFAULT_DENSE_GATE_THRESHOLD,
    DEFAULT_HYBRID_GATE_THRESHOLD,
    SUPPORTED_STRATEGIES,
)


class RAGEvaluator:
    """Thin evaluation adapter over the production SQLiteGraphRAG shared retriever."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.rag = SQLiteGraphRAG(db_path)

    def retrieve(
        self,
        query: str,
        strategy: str,
        top_k: int = 5,
        gate_threshold: Optional[float] = None,
    ) -> Tuple[List[Tuple[str, float]], bool, Dict[str, float]]:
        res = self.rag.retriever.retrieve(
            query,
            strategy=strategy,
            top_k=top_k,
            gate_threshold=gate_threshold,
        )
        return res.items, res.abstained, res.diagnostics


def compute_ndcg(retrieved_ids: Sequence[str], expected_set: set, k: int = 5) -> float:
    if not expected_set:
        return 0.0
    dcg = 0.0
    for idx, eid in enumerate(retrieved_ids[:k], start=1):
        if eid in expected_set:
            dcg += 1.0 / math.log2(idx + 1)
    ideal_hits = min(len(expected_set), k)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def _load_db_stats(db_path: str) -> Dict[str, int]:
    conn = sqlite3.connect(db_path)
    try:
        tech_cnt = conn.execute("SELECT COUNT(*) FROM entities WHERE is_technical = 1").fetchone()[0]
        total_cnt = conn.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        rel_cnt = conn.execute("SELECT COUNT(*) FROM entity_relations").fetchone()[0]
    finally:
        conn.close()
    return {
        "technical_entities": int(tech_cnt),
        "total_entities": int(total_cnt),
        "relations": int(rel_cnt),
    }


def evaluate_all(db_path: str, dataset_path: str, top_k: int = 5) -> Dict[str, Any]:
    with open(dataset_path, "r", encoding="utf-8") as f:
        ds = json.load(f)
    queries = ds["queries"]

    evaluator = RAGEvaluator(db_path)
    valid_ids = set(evaluator.rag.doc_map.keys())
    db_stats = _load_db_stats(db_path)

    missing_ids = []
    for q in queries:
        for eid in q["expected_entity_ids"]:
            if eid not in valid_ids:
                missing_ids.append((q["id"], eid))
    if missing_ids:
        raise ValueError(f"Ground-truth entity_ids missing from DB: {missing_ids}")

    results: Dict[str, Any] = {
        "dataset": ds["dataset_name"],
        "version": ds["version"],
        "db_stats": db_stats,
        "gate_thresholds": {
            "dense_svd_semantic": DEFAULT_DENSE_GATE_THRESHOLD,
            "hybrid_rrf_rerank": DEFAULT_HYBRID_GATE_THRESHOLD,
        },
        "total_queries": len(queries),
        "positive_queries": sum(1 for q in queries if q["expected_entity_ids"]),
        "negative_queries": sum(1 for q in queries if not q["expected_entity_ids"]),
        "strategies": {},
    }

    for strat in SUPPORTED_STRATEGIES:
        per_query = []
        latencies_ms = []
        cat_buckets: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

        total_citations = 0
        record_lookup_hits = 0
        direct_url_hits = 0
        linked_lit_url_hits = 0

        for q in queries:
            t0 = time.perf_counter()
            top_items, abstained, diag = evaluator.retrieve(q["question"], strat, top_k=top_k)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            latencies_ms.append(elapsed_ms)

            ret_ids = [eid for eid, _ in top_items]
            exp_set = set(q["expected_entity_ids"])

            # Distinguish:
            #   (1) entity record resolvable in SQLite,
            #   (2) technical entity has its own direct source_url,
            #   (3) direct source_url OR linked literature via entity_relations has source_url.
            # Note: None of these verify quote-level semantic entailment of generated answers.
            for eid in ret_ids:
                total_citations += 1
                doc = evaluator.rag.doc_map.get(eid)
                if doc is not None and (doc.core_mechanism or doc.problem_origin or doc.name):
                    record_lookup_hits += 1
                has_direct = bool(doc is not None and (doc.source_url or "").strip())
                if has_direct:
                    direct_url_hits += 1
                has_linked = has_direct or any(
                    bool((lit.get("source_url") or "").strip())
                    for lit in evaluator.rag.get_related_literature(eid)
                )
                if has_linked:
                    linked_lit_url_hits += 1

            is_positive = len(exp_set) > 0
            if is_positive:
                hit1 = 1.0 if (ret_ids and ret_ids[0] in exp_set) else 0.0
                hit3 = 1.0 if any(e in exp_set for e in ret_ids[:3]) else 0.0
                hit5 = 1.0 if any(e in exp_set for e in ret_ids[:5]) else 0.0
                recall5 = len(exp_set & set(ret_ids[:5])) / len(exp_set)
                rr = 0.0
                for idx, eid in enumerate(ret_ids[:5], start=1):
                    if eid in exp_set:
                        rr = 1.0 / idx
                        break
                ndcg5 = compute_ndcg(ret_ids, exp_set, k=5)
                rec = {
                    "id": q["id"],
                    "category": q["category"],
                    "question": q["question"],
                    "expected": q["expected_entity_ids"],
                    "retrieved": ret_ids,
                    "abstained": abstained,
                    "hit1": hit1,
                    "hit3": hit3,
                    "hit5": hit5,
                    "recall5": round(recall5, 4),
                    "mrr5": round(rr, 4),
                    "ndcg5": round(ndcg5, 4),
                    "latency_ms": round(elapsed_ms, 2),
                    "diag": diag,
                }
            else:
                rec = {
                    "id": q["id"],
                    "category": q["category"],
                    "question": q["question"],
                    "expected": [],
                    "retrieved": ret_ids,
                    "abstained": abstained,
                    "abstention_correct": 1.0 if abstained else 0.0,
                    "latency_ms": round(elapsed_ms, 2),
                    "diag": diag,
                }
            per_query.append(rec)
            cat_buckets[q["category"]].append(rec)

        pos_recs = [r for r in per_query if r["expected"]]
        neg_recs = [r for r in per_query if not r["expected"]]

        def avg(items: List[Dict[str, Any]], key: str) -> float:
            return round(sum(x[key] for x in items) / max(1, len(items)), 4)

        by_cat: Dict[str, Any] = {}
        for cat, items in cat_buckets.items():
            if cat == "out_of_kb_negative":
                by_cat[cat] = {
                    "count": len(items),
                    "abstention_accuracy": avg(items, "abstention_correct"),
                }
            else:
                by_cat[cat] = {
                    "count": len(items),
                    "hit1": avg(items, "hit1"),
                    "hit3": avg(items, "hit3"),
                    "hit5": avg(items, "hit5"),
                    "recall5": avg(items, "recall5"),
                    "mrr5": avg(items, "mrr5"),
                    "ndcg5": avg(items, "ndcg5"),
                }

        lat_sorted = sorted(latencies_ms)
        p50 = round(lat_sorted[len(lat_sorted) // 2], 2)
        p95 = round(lat_sorted[min(len(lat_sorted) - 1, int(len(lat_sorted) * 0.95))], 2)

        record_lookup_rate = round(record_lookup_hits / max(1, total_citations), 4)
        direct_url_rate = round(direct_url_hits / max(1, total_citations), 4)
        linked_lit_url_rate = round(linked_lit_url_hits / max(1, total_citations), 4)

        results["strategies"][strat] = {
            "overall_positive": {
                "hit1": avg(pos_recs, "hit1"),
                "hit3": avg(pos_recs, "hit3"),
                "hit5": avg(pos_recs, "hit5"),
                "recall5": avg(pos_recs, "recall5"),
                "mrr5": avg(pos_recs, "mrr5"),
                "ndcg5": avg(pos_recs, "ndcg5"),
                "false_abstention_rate": round(
                    sum(1 for r in pos_recs if r["abstained"]) / max(1, len(pos_recs)), 4
                ),
            },
            "overall_negative": {
                "abstention_accuracy": avg(neg_recs, "abstention_correct"),
            },
            "entity_record_lookup_rate": record_lookup_rate,
            "direct_source_url_rate": direct_url_rate,
            "linked_literature_url_rate": linked_lit_url_rate,
            # Legacy aliases retained for backward compatibility
            "source_url_present_rate": linked_lit_url_rate,
            "citation_grounding_rate": record_lookup_rate,
            "latency_ms": {"p50": p50, "p95": p95},
            "by_category": by_cat,
            "per_query": per_query,
        }

    return results


def render_markdown_report(res: Dict[str, Any]) -> str:
    stats = res.get("db_stats", {})
    pos_n = res["positive_queries"]
    neg_n = res["negative_queries"]
    thresholds = res.get("gate_thresholds", {})
    hyb_thresh = thresholds.get("hybrid_rrf_rerank", DEFAULT_HYBRID_GATE_THRESHOLD)

    lines = [
        f"# AI 技术演化知识库 · RAG 离线定量评测报告（{res['total_queries']} 题分层基准）",
        "",
        f"- **基准集**：`{res['dataset']}`（v{res['version']}，共 {res['total_queries']} 题：{pos_n} 条正向检索题 + {neg_n} 条超范围拒答题）",
        (
            f"- **评测范围**：通过共用检索入口 `service.retriever.SharedKnowledgeRetriever` "
            f"直接基于 `knowledge-base/ai_knowledge.db`（{stats.get('technical_entities', '?')} 个技术实体 / "
            f"{stats.get('total_entities', '?')} 个总实体 / {stats.get('relations', '?')} 条演化关系）执行零外网、可复现的四路对照实验。"
        ),
        "- **运行说明**：所有策略与线上 FastAPI 默认服务（`POST /api/v1/rag/query`）共用同一实现，不依赖外部大模型或 GPU。",
        "",
        "## 一、四路检索策略核心指标总览",
        "",
        f"| 策略 | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR@5 | nDCG@5 | 拒答准确率 ({neg_n}题) | 误拒率 ({pos_n}题) | 实体可回查率 | 自身链接率 | 关联文献链接覆盖率 | P95 耗时 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    labels = {
        "bm25_baseline": "1. BM25 基线",
        "bm25_graph_1hop": "2. BM25 + 1-Hop 图谱扩展",
        "dense_svd_semantic": "3. TF-IDF + SVD 稠密语义",
        "hybrid_rrf_rerank": "4. Hybrid RRF + 跨字段重排 + 拒答门控（默认线上）",
    }
    for key, label in labels.items():
        s = res["strategies"][key]
        op = s["overall_positive"]
        on = s["overall_negative"]
        lines.append(
            f"| {label} | {op['hit1']*100:.1f}% | {op['hit3']*100:.1f}% | {op['hit5']*100:.1f}% "
            f"| {op['recall5']*100:.1f}% | {op['mrr5']:.4f} | {op['ndcg5']:.4f} "
            f"| {on['abstention_accuracy']*100:.1f}% | {op['false_abstention_rate']*100:.1f}% "
            f"| {s['entity_record_lookup_rate']*100:.1f}% | {s['direct_source_url_rate']*100:.1f}% "
            f"| {s['linked_literature_url_rate']*100:.1f}% | {s['latency_ms']['p95']:.2f} ms |"
        )

    lines.extend([
        "",
        "> **指标口径说明**：`实体可回查率` 仅衡量返回的 `entity_id` 能在 SQLite 中查到对应非空记录；`自身链接率` 衡量技术实体自身的 `source_url` 字段；`关联文献链接覆盖率` 衡量通过 `entity_relations`（优先 `proposed_in`，其次 `depends_on` 等）关联到带链接文献的比例；**三者均不代表生成回答对论文原文的逐句语义支持或真实性校验**。",
        "",
        "## 二、分题型细粒度消融对比（Hit@5 / Recall@5 / MRR@5）",
        "",
        "| 题型（题数） | BM25 基线 (Hit@5 / MRR) | BM25+图谱 (Hit@5 / MRR) | 稠密语义 (Hit@5 / MRR) | Hybrid RRF+重排 (Hit@5 / MRR / Recall@5) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    cat_labels = [
        ("exact_technical", "精确术语与机制"),
        ("semantic_paraphrase", "口语改写/跨词表"),
        ("lineage_multi_hop", "多实体演化溯源"),
    ]
    for ckey, cname in cat_labels:
        b = res["strategies"]["bm25_baseline"]["by_category"][ckey]
        g = res["strategies"]["bm25_graph_1hop"]["by_category"][ckey]
        d = res["strategies"]["dense_svd_semantic"]["by_category"][ckey]
        h = res["strategies"]["hybrid_rrf_rerank"]["by_category"][ckey]
        lines.append(
            f"| {cname}（{b['count']}题） | {b['hit5']*100:.1f}% / {b['mrr5']:.3f} "
            f"| {g['hit5']*100:.1f}% / {g['mrr5']:.3f} "
            f"| {d['hit5']*100:.1f}% / {d['mrr5']:.3f} "
            f"| {h['hit5']*100:.1f}% / {h['mrr5']:.3f} / {h['recall5']*100:.1f}% |"
        )

    # Error analysis strictly derived from current run
    h_queries = res["strategies"]["hybrid_rrf_rerank"]["per_query"]
    missed_hit5 = [q for q in h_queries if q["expected"] and q["hit5"] < 1.0]
    missed_hit1 = [q for q in h_queries if q["expected"] and q["hit1"] < 1.0]
    partial_recall = [q for q in h_queries if q["expected"] and q["recall5"] < 1.0]
    missed_neg = [q for q in h_queries if (not q["expected"]) and (not q["abstained"])]
    false_abs = [q for q in h_queries if q["expected"] and q["abstained"]]

    lines.extend([
        "",
        "## 三、Hybrid RRF + 重排策略的失败与不完整样例分析",
        "",
        f"- **正向未命中 Top-5 题数**：{len(missed_hit5)} / {pos_n}",
        f"- **正向未命中 Top-1 题数**：{len(missed_hit1)} / {pos_n}",
        f"- **正向 Top-5 召回不全（Recall@5 < 1.0）题数**：{len(partial_recall)} / {pos_n}",
        f"- **正向误拒题数**：{len(false_abs)} / {pos_n}",
        f"- **负向未拒答（误召回）题数**：{len(missed_neg)} / {neg_n}",
    ])
    if missed_hit5:
        lines.append("")
        lines.append("### 正向未命中 Top-5 样例")
        for q in missed_hit5[:8]:
            lines.append(f"- `{q['id']}` ({q['category']}): {q['question']} → 期望 `{q['expected']}`，实际 `{q['retrieved']}`，诊断 `{q['diag']}`")
    if missed_hit1:
        lines.append("")
        lines.append("### 正向未命中 Top-1 样例")
        for q in missed_hit1[:8]:
            lines.append(f"- `{q['id']}` ({q['category']}): {q['question']} → 期望 `{q['expected']}`，实际 `{q['retrieved']}`，诊断 `{q['diag']}`")
    if partial_recall:
        lines.append("")
        lines.append("### 多实体未完全召回样例（Recall@5 < 1.0）")
        for q in partial_recall[:8]:
            missing = [e for e in q["expected"] if e not in q["retrieved"]]
            lines.append(f"- `{q['id']}`: 召回 {q['recall5']*100:.1f}%，漏检 `{missing}`，实际 `{q['retrieved']}`")
    if missed_neg:
        lines.append("")
        lines.append("### 负向误召回样例")
        for q in missed_neg[:8]:
            lines.append(f"- `{q['id']}`: {q['question']} → 误召回 `{q['retrieved'][:3]}`，诊断 `{q['diag']}`")

    # Dynamic summary conclusions computed strictly from current metrics
    bm25 = res["strategies"]["bm25_baseline"]
    g1 = res["strategies"]["bm25_graph_1hop"]
    dense = res["strategies"]["dense_svd_semantic"]
    hyb = res["strategies"]["hybrid_rrf_rerank"]

    bm25_para_mrr = bm25["by_category"]["semantic_paraphrase"]["mrr5"]
    hyb_para_mrr = hyb["by_category"]["semantic_paraphrase"]["mrr5"]
    para_count = bm25["by_category"]["semantic_paraphrase"]["count"]
    multi_count = bm25["by_category"]["lineage_multi_hop"]["count"]
    hyb_abs_ok = sum(1 for q in h_queries if (not q["expected"]) and q["abstained"])

    lines.extend([
        "",
        "## 四、本次运行动态结论与能力边界",
        "",
        (
            f"1. **拒答门控对比**：BM25 基线超范围拒答准确率为 **{bm25['overall_negative']['abstention_accuracy']*100:.1f}%**，"
            f"TF-IDF + SVD 稠密策略为 **{dense['overall_negative']['abstention_accuracy']*100:.1f}%**；"
            f"启用 L2 归一化稀疏余弦门控（阈值 `{hyb_thresh}`）的 Hybrid 策略达到 "
            f"**{hyb['overall_negative']['abstention_accuracy']*100:.1f}%（{hyb_abs_ok}/{neg_n}）**，"
            f"同时正向误拒率为 **{hyb['overall_positive']['false_abstention_rate']*100:.1f}%（{len(false_abs)}/{pos_n}）**。"
        ),
        (
            f"2. **分题型权衡**：在 {para_count} 道口语改写题上，Hybrid RRF + 跨字段重排 MRR@5 为 "
            f"**{hyb_para_mrr:.3f}**（BM25 基线 **{bm25_para_mrr:.3f}**）；"
            f"整体 Recall@5 上，BM25 为 **{bm25['overall_positive']['recall5']*100:.1f}%**，"
            f"BM25 + 1-Hop 图谱为 **{g1['overall_positive']['recall5']*100:.1f}%**，"
            f"Hybrid RRF 为 **{hyb['overall_positive']['recall5']*100:.1f}%**（{multi_count} 道多实体溯源题存在 {len(partial_recall)} 题未完全召回）。"
        ),
        (
            f"3. **诚实边界说明**：当前知识库包含 {stats.get('technical_entities', '?')} 个技术实体，"
            "离线语义通道采用零 GPU/零外网依赖的 TF-IDF + 96 维 SVD；"
            "该 60 题集已接近饱和，且门控阈值仍需在独立留出挑战集（含短缩写、同名异义及高相似越界题）上二次验证。"
        ),
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 4-strategy RAG evaluation over ai_knowledge.db")
    parser.add_argument(
        "--db",
        default=str(REPO_ROOT / "knowledge-base" / "ai_knowledge.db"),
        help="Path to ai_knowledge.db",
    )
    parser.add_argument(
        "--dataset",
        default=str(Path(__file__).resolve().parent / "eval_dataset_60.json"),
        help="Path to 60-query benchmark JSON",
    )
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent),
        help="Output directory for eval_report.json and EVAL_REPORT.md",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    results = evaluate_all(args.db, args.dataset, top_k=5)
    json_path = out_dir / "eval_report.json"
    md_path = out_dir / "EVAL_REPORT.md"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    md_text = render_markdown_report(results)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)

    print(md_text)


if __name__ == "__main__":
    main()
