"""FastAPI RESTful service wrapping ai_knowledge.db and SQLiteGraphRAG."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query

from service.rag_engine import SQLiteGraphRAG
from service.schemas import (
    EntityDetailResponse,
    EntityListResponse,
    EntitySummary,
    HealthResponse,
    RAGQueryRequest,
    RAGQueryResponse,
)

DEFAULT_DB_PATH = str(
    Path(__file__).resolve().parent.parent / "knowledge-base" / "ai_knowledge.db"
)


def get_db_path() -> str:
    return os.getenv("AI_KB_DB_PATH", DEFAULT_DB_PATH)


app = FastAPI(
    title="AI Evolution Knowledge Base API",
    version="1.0.0",
    description="RESTful Knowledge Graph & Lightweight RAG/Agent Service over ai_knowledge.db",
)

_rag_instance: Optional[SQLiteGraphRAG] = None
_rag_db_path: Optional[str] = None


def get_rag() -> SQLiteGraphRAG:
    global _rag_instance, _rag_db_path
    db_path = get_db_path()
    if _rag_instance is None or _rag_db_path != db_path:
        if not os.path.exists(db_path):
            raise HTTPException(status_code=503, detail=f"Database not found: {db_path}")
        _rag_instance = SQLiteGraphRAG(db_path)
        _rag_db_path = db_path
    return _rag_instance


def _connect() -> sqlite3.Connection:
    db_path = get_db_path()
    if not os.path.exists(db_path):
        raise HTTPException(status_code=503, detail=f"Database not found: {db_path}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    conn = _connect()
    try:
        tech_cnt = conn.execute("SELECT COUNT(*) FROM entities WHERE is_technical = 1").fetchone()[0]
        lit_cnt = conn.execute("SELECT COUNT(*) FROM entities WHERE entity_type = 'literature'").fetchone()[0]
        rel_cnt = conn.execute("SELECT COUNT(*) FROM entity_relations").fetchone()[0]
        planet_cnt = conn.execute("SELECT COUNT(*) FROM planets").fetchone()[0]
        domain_cnt = conn.execute("SELECT COUNT(*) FROM domains").fetchone()[0]
    finally:
        conn.close()
    return HealthResponse(
        status="ok",
        service="ai-evolution-knowledge-base-api",
        technical_entities=tech_cnt,
        literature_entities=lit_cnt,
        relations=rel_cnt,
        planets=planet_cnt,
        domains=domain_cnt,
    )


@app.get("/api/v1/entities", response_model=EntityListResponse, tags=["knowledge-graph"])
def list_entities(
    q: Optional[str] = Query(default=None, max_length=100, description="Keyword substring filter"),
    entity_type: Optional[str] = Query(default=None, description="Filter by entity_type"),
    year_from: Optional[int] = Query(default=None, ge=1900, le=2100),
    year_to: Optional[int] = Query(default=None, ge=1900, le=2100),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> EntityListResponse:
    clauses = ["e.is_technical = 1"]
    params = []

    if q:
        clauses.append("(e.name LIKE ? OR e.problem_origin LIKE ? OR e.core_mechanism LIKE ?)")
        like_q = f"%{q.strip()}%"
        params.extend([like_q, like_q, like_q])
    if entity_type:
        clauses.append("e.entity_type = ?")
        params.append(entity_type)
    if year_from is not None:
        clauses.append("e.year_start >= ?")
        params.append(year_from)
    if year_to is not None:
        clauses.append("e.year_start <= ?")
        params.append(year_to)

    where_sql = " AND ".join(clauses)
    conn = _connect()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) FROM entities e WHERE {where_sql}", params
        ).fetchone()[0]
        rows = conn.execute(
            f"""
            SELECT e.id, e.name, e.entity_type, e.display_date, e.year_start,
                   e.primary_domain_code, COALESCE(d.name, '') AS domain_name,
                   e.maturity_stage
            FROM entities e
            LEFT JOIN domains d ON e.primary_domain_code = d.code
            WHERE {where_sql}
            ORDER BY e.year_start ASC, e.id ASC
            LIMIT ? OFFSET ?
            """,
            [*params, limit, offset],
        ).fetchall()
    finally:
        conn.close()

    items = [EntitySummary(**dict(r)) for r in rows]
    return EntityListResponse(total=total, limit=limit, offset=offset, items=items)


@app.get("/api/v1/entities/{entity_id}", response_model=EntityDetailResponse, tags=["knowledge-graph"])
def get_entity_detail(entity_id: str) -> EntityDetailResponse:
    conn = _connect()
    try:
        row = conn.execute(
            """
            SELECT e.id, e.name, e.entity_type, e.display_date, e.year_start,
                   COALESCE(d.name, '') AS domain_name,
                   e.problem_origin, e.core_mechanism, e.known_bottlenecks, e.source_url
            FROM entities e
            LEFT JOIN domains d ON e.primary_domain_code = d.code
            WHERE e.id = ?
            """,
            (entity_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail=f"Entity not found: {entity_id}")

    rag = get_rag()
    lineage = rag.trace_lineage(entity_id)
    benchmarks = rag.get_benchmarks(entity_id)
    related_literature = rag.get_related_literature(entity_id)
    detail = dict(row)
    if not (detail.get("source_url") or "").strip():
        detail["source_url"] = next(
            (lit["source_url"] for lit in related_literature if lit.get("source_url")),
            None,
        )
    return EntityDetailResponse(
        **detail,
        lineage=lineage,
        benchmarks=benchmarks,
        related_literature=related_literature,
    )


@app.post("/api/v1/rag/query", response_model=RAGQueryResponse, tags=["rag-agent"])
def rag_query(req: RAGQueryRequest) -> RAGQueryResponse:
    rag = get_rag()
    result = rag.answer(
        question=req.question,
        top_k=req.top_k,
        include_lineage=req.include_lineage,
        use_llm=req.use_llm,
        strategy=req.strategy,
        gate_threshold=req.gate_threshold,
    )
    return RAGQueryResponse(**result)
