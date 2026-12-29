"""Pydantic v2 API schemas for AI Evolution Knowledge Base FastAPI service."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


RetrievalStrategy = Literal[
    "hybrid_rrf_rerank",
    "bm25_baseline",
    "bm25_graph_1hop",
    "dense_svd_semantic",
]


class HealthResponse(BaseModel):
    status: str
    service: str
    technical_entities: int
    literature_entities: int
    relations: int
    planets: int
    domains: int


class EntitySummary(BaseModel):
    id: str
    name: str
    entity_type: str
    display_date: Optional[str] = None
    year_start: Optional[int] = None
    primary_domain_code: str
    domain_name: str
    maturity_stage: Optional[str] = None


class EntityListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[EntitySummary]


class LiteratureRef(BaseModel):
    literature_id: str
    title: str
    relation_type: str
    display_date: Optional[str] = None
    source_url: Optional[str] = None


class EntityDetailResponse(BaseModel):
    id: str
    name: str
    entity_type: str
    display_date: Optional[str] = None
    year_start: Optional[int] = None
    domain_name: str
    problem_origin: Optional[str] = None
    core_mechanism: Optional[str] = None
    known_bottlenecks: Optional[str] = None
    source_url: Optional[str] = None
    lineage: Dict[str, List[Dict[str, Any]]]
    benchmarks: List[Dict[str, Any]]
    related_literature: List[LiteratureRef] = Field(default_factory=list)


class RAGQueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description="Natural language query")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of retrieved entities")
    include_lineage: bool = Field(default=True, description="Include 1-hop graph lineage & benchmarks")
    use_llm: bool = Field(default=False, description="Call OpenAI-compatible LLM when OPENAI_API_KEY is set")
    strategy: RetrievalStrategy = Field(
        default="hybrid_rrf_rerank",
        description="Retrieval strategy (default: hybrid_rrf_rerank with sparse cosine abstention gate)",
    )
    gate_threshold: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional override for abstention gate threshold",
    )


class CitationItem(BaseModel):
    entity_id: str
    name: str
    entity_type: str
    display_date: Optional[str] = None
    score: float
    source_url: Optional[str] = None
    related_literature: List[LiteratureRef] = Field(default_factory=list)


class ToolTraceStep(BaseModel):
    tool: str
    input: Dict[str, Any]
    result_count: int


class RAGQueryResponse(BaseModel):
    question: str
    mode: str
    answer: str
    citations: List[CitationItem]
    lineage: Dict[str, List[Dict[str, Any]]]
    tool_trace: List[ToolTraceStep]
    latency_ms: float
    # Backward-compatible optional fields added for abstention & strategy transparency
    abstained: bool = False
    abstention_reason: Optional[str] = None
    strategy: str = "hybrid_rrf_rerank"
    gate_score: Optional[float] = None
    gate_threshold: Optional[float] = None
