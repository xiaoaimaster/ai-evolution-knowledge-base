"""Lightweight SQLite Hybrid RAG & Tool-Calling Agent for AI Evolution Knowledge Base.

Zero GPU / zero heavy ML dependencies: uses bilingual CJK bigram + Latin word
tokenization with BM25 lexical scoring, 1-hop knowledge graph lineage expansion,
optional OpenAI-compatible LLM synthesis, and deterministic extractive fallback.
"""

from __future__ import annotations

import json
import math
import os
import re
import sqlite3
import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from urllib import request as urllib_request
from urllib.error import URLError


from service.retriever import DEFAULT_STRATEGY, SharedKnowledgeRetriever


TOKEN_RE = re.compile(r"[a-z0-9_+#.-]+|[\u4e00-\u9fff]+", re.IGNORECASE)
CJK_STOPCHARS = set("的是什么了与和在有中对为及等用如何怎吗呢")


def tokenize_bilingual(text: str) -> List[str]:
    """Tokenize mixed Chinese/English technical text into lowercase terms + CJK bigrams."""
    if not text:
        return []
    tokens: List[str] = []
    for seg in TOKEN_RE.findall(text.lower()):
        if "\u4e00" <= seg[0] <= "\u9fff":
            filtered = "".join(ch for ch in seg if ch not in CJK_STOPCHARS)
            if not filtered:
                continue
            if len(filtered) == 1:
                tokens.append(filtered)
            else:
                tokens.extend(filtered[i : i + 2] for i in range(len(filtered) - 1))
                tokens.extend(list(filtered))
        else:
            tokens.append(seg)
    return tokens


@dataclass
class IndexedDoc:
    entity_id: str
    name: str
    entity_type: str
    display_date: str
    year_start: Optional[int]
    domain_name: str
    problem_origin: str
    core_mechanism: str
    known_bottlenecks: str
    source_url: Optional[str]
    tokens: Counter
    length: int


class SQLiteGraphRAG:
    """BM25 + 1-hop Knowledge Graph RAG Engine backed by ai_knowledge.db."""

    def __init__(self, db_path: str, k1: float = 1.5, b: float = 0.75) -> None:
        self.db_path = db_path
        self.k1 = k1
        self.b = b
        self.docs: List[IndexedDoc] = []
        self.doc_map: Dict[str, IndexedDoc] = {}
        self.df: Counter = Counter()
        self.avg_dl: float = 1.0
        self._retriever: Optional[SharedKnowledgeRetriever] = None
        self._literature_map: Dict[str, List[Dict[str, Any]]] = {}
        self._load_index()

    @property
    def retriever(self) -> SharedKnowledgeRetriever:
        if self._retriever is None:
            self._retriever = SharedKnowledgeRetriever(
                db_path=self.db_path,
                docs=self.docs,
                tokenize_fn=tokenize_bilingual,
                bm25_search_fn=self.search_entities,
            )
        return self._retriever

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _load_index(self) -> None:
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT e.id, e.name, e.aliases_json, e.entity_type, e.display_date,
                       e.year_start, e.problem_origin, e.core_mechanism,
                       e.known_bottlenecks, e.source_url,
                       COALESCE(d.name, '') AS domain_name
                FROM entities e
                LEFT JOIN domains d ON e.primary_domain_code = d.code
                WHERE e.is_technical = 1
                ORDER BY e.year_start ASC, e.id ASC
                """
            ).fetchall()
        finally:
            conn.close()

        docs: List[IndexedDoc] = []
        df: Counter = Counter()
        total_len = 0

        for r in rows:
            aliases = ""
            try:
                alias_list = json.loads(r["aliases_json"] or "[]")
                if isinstance(alias_list, list):
                    aliases = " ".join(str(a) for a in alias_list)
            except json.JSONDecodeError:
                aliases = ""

            # Up-weight entity name & aliases (3x) so exact concept mentions rank highest
            weighted_text = " ".join(
                [
                    (r["name"] or "") * 1,
                    r["name"] or "",
                    r["name"] or "",
                    aliases,
                    aliases,
                    r["domain_name"] or "",
                    r["problem_origin"] or "",
                    r["core_mechanism"] or "",
                    r["known_bottlenecks"] or "",
                ]
            )
            toks = tokenize_bilingual(weighted_text)
            tf = Counter(toks)
            doc = IndexedDoc(
                entity_id=r["id"],
                name=r["name"],
                entity_type=r["entity_type"],
                display_date=r["display_date"] or (str(r["year_start"]) if r["year_start"] else ""),
                year_start=r["year_start"],
                domain_name=r["domain_name"],
                problem_origin=r["problem_origin"] or "",
                core_mechanism=r["core_mechanism"] or "",
                known_bottlenecks=r["known_bottlenecks"] or "",
                source_url=r["source_url"],
                tokens=tf,
                length=max(len(toks), 1),
            )
            docs.append(doc)
            self.doc_map[doc.entity_id] = doc
            total_len += doc.length
            for term in tf.keys():
                df[term] += 1

        self.docs = docs
        self.df = df
        self.avg_dl = (total_len / len(docs)) if docs else 1.0
        self._load_literature_map()

    def _load_literature_map(self) -> None:
        """Preload tech -> literature links prioritizing `proposed_in` over `depends_on`/others."""
        conn = self._connect()
        lit_map: Dict[str, List[Dict[str, Any]]] = {}
        try:
            rows = conn.execute(
                """
                SELECT r.source_id AS entity_id,
                       r.relation_type,
                       l.id AS literature_id,
                       l.name AS title,
                       l.display_date,
                       l.source_url
                FROM entity_relations r
                JOIN entities l ON r.target_id = l.id
                WHERE l.entity_type = 'literature'
                ORDER BY r.source_id ASC,
                         CASE
                           WHEN r.relation_type = 'proposed_in' THEN 0
                           WHEN r.relation_type = 'depends_on' THEN 1
                           ELSE 2
                         END,
                         COALESCE(l.year_start, 9999) ASC,
                         l.id ASC
                """
            ).fetchall()
        finally:
            conn.close()

        for row in rows:
            item = {
                "literature_id": row["literature_id"],
                "title": row["title"],
                "relation_type": row["relation_type"],
                "display_date": row["display_date"],
                "source_url": (row["source_url"] or "").strip() or None,
            }
            lit_map.setdefault(row["entity_id"], []).append(item)
        self._literature_map = lit_map

    def get_related_literature(self, entity_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Return linked literature entities for a technical entity, prioritizing proposed_in."""
        return list(self._literature_map.get(entity_id, [])[:limit])

    def search_entities(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Tool 1: BM25 lexical search over all indexed technical entities."""
        q_tokens = tokenize_bilingual(query)
        if not q_tokens or not self.docs:
            return []

        n_docs = len(self.docs)
        q_lower = query.strip().lower()
        scored: List[Tuple[float, IndexedDoc]] = []

        for doc in self.docs:
            score = 0.0
            for t in q_tokens:
                tf = doc.tokens.get(t, 0)
                if tf == 0:
                    continue
                df = self.df.get(t, 0)
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                denom = tf + self.k1 * (1.0 - self.b + self.b * (doc.length / self.avg_dl))
                score += idf * (tf * (self.k1 + 1.0)) / denom

            # Exact phrase & technical term boost on entity name
            name_lower = doc.name.lower()
            if q_lower in name_lower or (len(name_lower) >= 2 and name_lower in q_lower):
                score += 8.0
            for qt in set(q_tokens):
                if len(qt) >= 3 and qt.isascii() and qt in name_lower:
                    score += 8.0
                elif len(qt) == 2 and not qt.isascii() and qt in name_lower:
                    score += 2.5

            if score > 0:
                scored.append((score, doc))

        scored.sort(key=lambda x: (-x[0], x[1].entity_id))
        results = []
        for s, d in scored[:top_k]:
            results.append(
                {
                    "entity_id": d.entity_id,
                    "name": d.name,
                    "entity_type": d.entity_type,
                    "display_date": d.display_date,
                    "domain_name": d.domain_name,
                    "score": round(s, 4),
                    "problem_origin": d.problem_origin,
                    "core_mechanism": d.core_mechanism,
                    "known_bottlenecks": d.known_bottlenecks,
                    "source_url": d.source_url,
                }
            )
        return results

    def trace_lineage(self, entity_id: str, limit: int = 8) -> Dict[str, List[Dict[str, Any]]]:
        """Tool 2: 1-hop upstream/downstream evolution edges & linked literature."""
        conn = self._connect()
        try:
            incoming = conn.execute(
                """
                SELECT r.relation_type, r.edge_title, r.problem_transition,
                       e.id AS related_id, e.name AS related_name, e.display_date
                FROM entity_relations r
                JOIN entities e ON r.source_id = e.id
                WHERE r.target_id = ?
                LIMIT ?
                """,
                (entity_id, limit),
            ).fetchall()
            outgoing = conn.execute(
                """
                SELECT r.relation_type, r.edge_title, r.problem_transition,
                       e.id AS related_id, e.name AS related_name, e.display_date, e.source_url
                FROM entity_relations r
                JOIN entities e ON r.target_id = e.id
                WHERE r.source_id = ?
                LIMIT ?
                """,
                (entity_id, limit),
            ).fetchall()
        finally:
            conn.close()

        return {
            "upstream": [dict(row) for row in incoming],
            "downstream": [dict(row) for row in outgoing],
        }

    def get_benchmarks(self, entity_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Tool 3: Retrieve verified benchmark records for an entity."""
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT dataset_or_env, metric_name, baseline_label, baseline_value,
                       reported_value, scope_type
                FROM evidence_benchmarks
                WHERE entity_id = ?
                LIMIT ?
                """,
                (entity_id, limit),
            ).fetchall()
        finally:
            conn.close()
        return [dict(r) for r in rows]

    def _call_llm_if_configured(
        self, question: str, context_blocks: List[str]
    ) -> Optional[str]:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            return None
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        payload = {
            "model": model,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "你是 AI 技术演化知识库助手。仅依据提供的知识图谱上下文回答问题，"
                        "引用实体 ID（如 [arch_transformer_2017]），严禁编造上下文之外的数据。"
                    ),
                },
                {
                    "role": "user",
                    "content": f"问题：{question}\n\n检索到的知识图谱上下文：\n"
                    + "\n\n".join(context_blocks),
                },
            ],
        }
        req = urllib_request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib_request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"].strip()
        except (URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
            return None

    def answer(
        self,
        question: str,
        top_k: int = 5,
        include_lineage: bool = True,
        use_llm: bool = False,
        strategy: str = DEFAULT_STRATEGY,
        gate_threshold: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Run unified retrieval/abstention -> graph expansion -> synthesis workflow."""
        t0 = time.perf_counter()
        tool_trace: List[Dict[str, Any]] = []

        # Step 1: Shared multi-strategy retrieval & calibrated abstention gate
        retrieval = self.retriever.retrieve(
            question,
            strategy=strategy,
            top_k=top_k,
            gate_threshold=gate_threshold,
        )
        tool_trace.append(
            {
                "tool": "search_entities",
                "input": {
                    "query": question,
                    "top_k": top_k,
                    "strategy": retrieval.strategy,
                    "abstained": retrieval.abstained,
                    "gate_score": retrieval.gate_score,
                    "gate_threshold": retrieval.gate_threshold,
                },
                "result_count": len(retrieval.items),
            }
        )

        if retrieval.abstained or not retrieval.items:
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            if retrieval.gate_threshold is not None:
                refusal_msg = (
                    f"未在知识库中检索到足够相关的技术实体，已触发拒答保护"
                    f"（策略：{retrieval.strategy}，相关性得分 {retrieval.gate_score} < 阈值 {retrieval.gate_threshold}，"
                    f"原因：{retrieval.abstention_reason}）。"
                    "请尝试使用 AI 技术演化相关具体概念提问（如 Transformer、XGBoost、ResNet、SVM）。"
                )
            else:
                refusal_msg = (
                    "未在知识库中检索到高度相关的技术实体，请尝试更换具体技术名称"
                    "（如 Transformer、XGBoost、ResNet、SVM）。"
                )
            return {
                "question": question,
                "mode": "abstained",
                "answer": refusal_msg,
                "citations": [],
                "lineage": {},
                "tool_trace": tool_trace,
                "latency_ms": elapsed_ms,
                "abstained": True,
                "abstention_reason": retrieval.abstention_reason or "no_candidate",
                "strategy": retrieval.strategy,
                "gate_score": retrieval.gate_score,
                "gate_threshold": retrieval.gate_threshold,
            }

        hits: List[Dict[str, Any]] = []
        for eid, score in retrieval.items:
            doc = self.doc_map.get(eid)
            if doc is None:
                continue
            related_lit = self.get_related_literature(doc.entity_id)
            direct_url = (doc.source_url or "").strip() or None
            primary_lit_url = next(
                (item["source_url"] for item in related_lit if item.get("source_url")),
                None,
            )
            hits.append(
                {
                    "entity_id": doc.entity_id,
                    "name": doc.name,
                    "entity_type": doc.entity_type,
                    "display_date": doc.display_date,
                    "domain_name": doc.domain_name,
                    "score": round(float(score), 4),
                    "problem_origin": doc.problem_origin,
                    "core_mechanism": doc.core_mechanism,
                    "known_bottlenecks": doc.known_bottlenecks,
                    "source_url": direct_url or primary_lit_url,
                    "related_literature": related_lit,
                }
            )

        # Step 2: Graph lineage + benchmark expansion on top entity
        primary = hits[0]
        lineage: Dict[str, List[Dict[str, Any]]] = {}
        benchmarks: List[Dict[str, Any]] = []
        if include_lineage:
            lineage = self.trace_lineage(primary["entity_id"])
            tool_trace.append(
                {
                    "tool": "trace_lineage",
                    "input": {"entity_id": primary["entity_id"]},
                    "result_count": len(lineage["upstream"]) + len(lineage["downstream"]),
                }
            )
            benchmarks = self.get_benchmarks(primary["entity_id"])
            if benchmarks:
                tool_trace.append(
                    {
                        "tool": "get_benchmarks",
                        "input": {"entity_id": primary["entity_id"]},
                        "result_count": len(benchmarks),
                    }
                )

        # Build structured grounding context
        context_blocks: List[str] = []
        for h in hits[:3]:
            block = (
                f"[{h['entity_id']}] {h['name']} ({h['display_date']} · {h['domain_name']})\n"
                f"- 前置痛点：{h['problem_origin'] or '暂无'}\n"
                f"- 核心机制：{h['core_mechanism'] or '暂无'}\n"
                f"- 遗留瓶颈：{h['known_bottlenecks'] or '暂无'}"
            )
            context_blocks.append(block)

        mode = "extractive_fallback"
        answer_text: Optional[str] = None
        if use_llm:
            answer_text = self._call_llm_if_configured(question, context_blocks)
            if answer_text:
                mode = "llm_rag"

        if not answer_text:
            lines = [
                f"核心命中实体：{primary['name']} [{primary['entity_id']}]（{primary['display_date']}，所属领域：{primary['domain_name']}）。"
            ]
            if primary["problem_origin"]:
                lines.append(f"前置痛点：{primary['problem_origin']}")
            if primary["core_mechanism"]:
                lines.append(f"核心机制：{primary['core_mechanism']}")
            if primary["known_bottlenecks"]:
                lines.append(f"遗留瓶颈：{primary['known_bottlenecks']}")
            if include_lineage and (lineage.get("upstream") or lineage.get("downstream")):
                up_names = [u["related_name"] for u in lineage.get("upstream", [])[:3]]
                dn_names = [d["related_name"] for d in lineage.get("downstream", [])[:3]]
                if up_names:
                    lines.append(f"上游演进/依赖：{'、'.join(up_names)}。")
                if dn_names:
                    lines.append(f"下游演化/关联：{'、'.join(dn_names)}。")
            if benchmarks:
                b0 = benchmarks[0]
                lines.append(
                    f"代表评测证据：{b0['dataset_or_env']} 上 {b0['metric_name']} = {b0['reported_value']}。"
                )
            if primary.get("related_literature"):
                lit_parts = []
                for lit in primary["related_literature"][:3]:
                    url_part = f" ({lit['source_url']})" if lit.get("source_url") else ""
                    lit_parts.append(f"{lit['title']} [{lit['relation_type']}]{url_part}")
                lines.append(f"关联文献：{'；'.join(lit_parts)}。")
            answer_text = "\n".join(lines)

        citations = [
            {
                "entity_id": h["entity_id"],
                "name": h["name"],
                "entity_type": h["entity_type"],
                "display_date": h["display_date"],
                "score": h["score"],
                "source_url": h["source_url"],
                "related_literature": h["related_literature"],
            }
            for h in hits
        ]

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        return {
            "question": question,
            "mode": mode,
            "answer": answer_text,
            "citations": citations,
            "lineage": lineage,
            "tool_trace": tool_trace,
            "latency_ms": elapsed_ms,
            "abstained": False,
            "abstention_reason": None,
            "strategy": retrieval.strategy,
            "gate_score": retrieval.gate_score,
            "gate_threshold": retrieval.gate_threshold,
        }
