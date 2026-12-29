"""Minimal interactive Gradio demo for AI Evolution Knowledge Base.

Reuses the exact same `service.rag_engine.SQLiteGraphRAG` and
`service.retriever.SharedKnowledgeRetriever` used by FastAPI (`service/main.py`)
and offline evaluation (`eval/run_rag_eval.py`). No separate retrieval logic.

Run locally (after installing requirements-service.txt + requirements-demo.txt):
    python demo_app.py
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

from service.rag_engine import SQLiteGraphRAG
from service.retriever import DEFAULT_DENSE_GATE_THRESHOLD, DEFAULT_HYBRID_GATE_THRESHOLD

REPO_ROOT = Path(__file__).resolve().parent
DB_PATH = os.getenv("AI_KB_DB_PATH", str(REPO_ROOT / "knowledge-base" / "ai_knowledge.db"))

_rag: SQLiteGraphRAG | None = None


def get_rag() -> SQLiteGraphRAG:
    global _rag
    if _rag is None:
        if not os.path.exists(DB_PATH):
            raise FileNotFoundError(
                f"Database not found: {DB_PATH}. Run: python knowledge-base/rebuild_knowledge_base.py --db knowledge-base/ai_knowledge.db"
            )
        _rag = SQLiteGraphRAG(DB_PATH)
    return _rag


STRATEGY_CHOICES = [
    ("Hybrid RRF + 跨字段重排 + 稀疏门控（默认线上）", "hybrid_rrf_rerank"),
    ("BM25 词法基线（无余弦门控）", "bm25_baseline"),
    ("BM25 + 1-Hop 图谱扩展（无余弦门控）", "bm25_graph_1hop"),
    ("TF-IDF + SVD 稠密语义（余弦门控）", "dense_svd_semantic"),
]

EXAMPLES = [
    ["Transformer 架构的核心机制是什么？", "hybrid_rrf_rerank", DEFAULT_HYBRID_GATE_THRESHOLD, 5, True],
    ["从 RNN、LSTM 到 Seq2Seq 注意力再到 Transformer，序列建模演进的关键节点有哪些？", "hybrid_rrf_rerank", DEFAULT_HYBRID_GATE_THRESHOLD, 5, True],
    ["手冲咖啡中浅烘耶加雪菲的理想水温、研磨度与三段式注水比例是多少？", "hybrid_rrf_rerank", DEFAULT_HYBRID_GATE_THRESHOLD, 5, True],
    ["React 19", "hybrid_rrf_rerank", DEFAULT_HYBRID_GATE_THRESHOLD, 5, True],
]


def _format_citations(citations: list[dict]) -> str:
    if not citations:
        return "_无命中引文（已触发拒答保护或无候选实体）。_"
    lines = [
        "| # | 实体 ID | 技术名称 | 得分 | 关联文献（关系类型） |",
        "| :---: | :--- | :--- | :---: | :--- |",
    ]
    for idx, c in enumerate(citations, start=1):
        lits = c.get("related_literature") or []
        if lits:
            lit_texts = []
            for lit in lits[:2]:
                title = str(lit["title"]).replace("|", "/")
                rel = lit["relation_type"]
                url = lit.get("source_url")
                if url:
                    lit_texts.append(f"[{title}]({url}) (`{rel}`)")
                else:
                    lit_texts.append(f"{title} (`{rel}`)")
            lit_cell = "<br>".join(lit_texts)
        else:
            lit_cell = "无关联文献"
        name = str(c["name"]).replace("|", "/")
        lines.append(f"| {idx} | `{c['entity_id']}` | {name} | `{c['score']:.3f}` | {lit_cell} |")
    return "\n".join(lines)


def _format_lineage(lineage: dict) -> str:
    if not lineage:
        return "_未展开演化关系（已关闭图谱扩展或已触发拒答）。_"
    up = lineage.get("upstream") or []
    dn = lineage.get("downstream") or []
    sections = []
    if up:
        lines = ["**上游演进 / 依赖**\n"]
        for item in up[:6]:
            lines.append(f"- `{item['related_id']}` {item['related_name']} (`{item['relation_type']}`)")
        sections.append("\n".join(lines))
    if dn:
        lines = ["**下游演化 / 关联**\n"]
        for item in dn[:6]:
            lines.append(f"- `{item['related_id']}` {item['related_name']} (`{item['relation_type']}`)")
        sections.append("\n".join(lines))
    return "\n\n".join(sections) if sections else "_该实体暂无 1-Hop 演化边。_"


def run_query(
    question: str,
    strategy: str = "hybrid_rrf_rerank",
    gate_threshold: float = DEFAULT_HYBRID_GATE_THRESHOLD,
    top_k: int = 5,
    include_lineage: bool = True,
) -> Tuple[str, str, str, str]:
    q = (question or "").strip()
    if not q:
        return "⚠️ 请输入问题后再查询。", "", "", ""

    threshold_arg = None
    if strategy in ("hybrid_rrf_rerank", "dense_svd_semantic"):
        threshold_arg = float(gate_threshold)

    res = get_rag().answer(
        question=q,
        top_k=int(top_k),
        include_lineage=bool(include_lineage),
        use_llm=False,
        strategy=strategy,
        gate_threshold=threshold_arg,
    )

    if res["abstained"]:
        status = (
            f"🛑 **已触发拒答** | 原因：`{res['abstention_reason']}` | "
            f"策略：`{res['strategy']}` | 得分：`{res['gate_score']}` / 阈值：`{res['gate_threshold']}` | "
            f"耗时：`{res['latency_ms']} ms`"
        )
    else:
        thresh_txt = res["gate_threshold"] if res["gate_threshold"] is not None else "未启用"
        status = (
            f"✅ **正常召回** | 模式：`{res['mode']}` | 策略：`{res['strategy']}` | "
            f"得分：`{res['gate_score']}` / 阈值：`{thresh_txt}` | "
            f"耗时：`{res['latency_ms']} ms`"
        )

    return (
        status,
        res["answer"],
        _format_citations(res["citations"]),
        _format_lineage(res["lineage"]),
    )


def on_strategy_change(strategy: str) -> float:
    if strategy == "dense_svd_semantic":
        return DEFAULT_DENSE_GATE_THRESHOLD
    return DEFAULT_HYBRID_GATE_THRESHOLD


def build_demo():
    import gradio as gr

    with gr.Blocks(title="AI 技术演化知识库 · RAG 交互演示") as demo:
        gr.Markdown(
            "# AI 技术演化知识库 · RAG 交互演示\n"
            "直接复用正式 FastAPI 服务的统一检索与拒答内核（`service.rag_engine.SQLiteGraphRAG`），"
            "离线可启动、零外部 API 依赖。支持切换检索策略、调节门控阈值、查看关联文献溯源与 1-Hop 演化关系。"
        )
        with gr.Row():
            with gr.Column(scale=5):
                question_box = gr.Textbox(
                    label="提问",
                    placeholder="例如：Transformer 架构的核心机制是什么？",
                    lines=3,
                )
                strategy_radio = gr.Radio(
                    choices=STRATEGY_CHOICES,
                    value="hybrid_rrf_rerank",
                    label="检索策略（与 API strategy 参数一致）",
                )
                with gr.Row():
                    threshold_slider = gr.Slider(
                        minimum=0.0,
                        maximum=0.5,
                        step=0.005,
                        value=DEFAULT_HYBRID_GATE_THRESHOLD,
                        label="拒答门控阈值（BM25 模式不使用）",
                    )
                    topk_slider = gr.Slider(
                        minimum=1,
                        maximum=10,
                        step=1,
                        value=5,
                        label="Top-K",
                    )
                lineage_check = gr.Checkbox(value=True, label="展开 1-Hop 上下游演化关系")
                submit_btn = gr.Button("检索并生成回答", variant="primary")
            with gr.Column(scale=7):
                status_md = gr.Markdown(label="状态与耗时")
                answer_md = gr.Markdown(label="回答（抽取式引用，离线零幻觉）")
                citations_md = gr.Markdown(label="命中引文与关联文献")
                lineage_md = gr.Markdown(label="1-Hop 演化关系图谱")

        gr.Examples(
            examples=EXAMPLES,
            inputs=[question_box, strategy_radio, threshold_slider, topk_slider, lineage_check],
            label="快捷示例（含机制题 / 多跳演进题 / 越界拒答题 / 易混淆短词）",
        )

        strategy_radio.change(
            fn=on_strategy_change,
            inputs=strategy_radio,
            outputs=threshold_slider,
        )
        submit_btn.click(
            fn=run_query,
            inputs=[question_box, strategy_radio, threshold_slider, topk_slider, lineage_check],
            outputs=[status_md, answer_md, citations_md, lineage_md],
        )
        question_box.submit(
            fn=run_query,
            inputs=[question_box, strategy_radio, threshold_slider, topk_slider, lineage_check],
            outputs=[status_md, answer_md, citations_md, lineage_md],
        )
    return demo


if __name__ == "__main__":
    port = int(os.getenv("GRADIO_PORT", "7860"))
    build_demo().launch(server_name="127.0.0.1", server_port=port)
