"""Pytest automated API contract, boundary, and Graph RAG regression suite.

Supports both in-process FastAPI TestClient (default for fast CI) and real live
HTTP verification via `requests` when LIVE_BASE_URL is provided.
"""

from __future__ import annotations

import os
import pytest
import requests
from fastapi.testclient import TestClient

from service.main import app


LIVE_BASE_URL = os.getenv("LIVE_BASE_URL", "").rstrip("/")
client = TestClient(app)


def api_get(path: str, params: dict | None = None):
    if LIVE_BASE_URL:
        return requests.get(f"{LIVE_BASE_URL}{path}", params=params, timeout=10)
    return client.get(path, params=params)


def api_post(path: str, payload: dict):
    if LIVE_BASE_URL:
        return requests.post(f"{LIVE_BASE_URL}{path}", json=payload, timeout=10)
    return client.post(path, json=payload)


# ---------------------------------------------------------------------------
# 1. System Health & Knowledge Base Integrity Contracts
# ---------------------------------------------------------------------------
def test_health_contract_and_db_counts():
    resp = api_get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["service"] == "ai-evolution-knowledge-base-api"
    assert data["technical_entities"] == 151
    assert data["literature_entities"] >= 155
    assert data["relations"] >= 300
    assert data["planets"] == 9
    assert data["domains"] >= 100


# ---------------------------------------------------------------------------
# 2. Entity Listing, Filtering & Pagination Contracts
# ---------------------------------------------------------------------------
def test_list_entities_default_pagination():
    resp = api_get("/api/v1/entities", params={"limit": 10, "offset": 0})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 151
    assert body["limit"] == 10
    assert body["offset"] == 0
    assert len(body["items"]) == 10
    for item in body["items"]:
        assert item["id"]
        assert item["name"]
        assert item["entity_type"]


@pytest.mark.parametrize(
    "entity_type",
    ["concept_theory", "algorithm_method", "model_architecture", "system_tool"],
)
def test_list_entities_filter_by_type(entity_type: str):
    resp = api_get("/api/v1/entities", params={"entity_type": entity_type, "limit": 50})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] > 0
    assert all(item["entity_type"] == entity_type for item in body["items"])


def test_list_entities_filter_by_year_range():
    resp = api_get("/api/v1/entities", params={"year_from": 2015, "year_to": 2020, "limit": 50})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] > 0
    for item in body["items"]:
        assert 2015 <= item["year_start"] <= 2020


def test_list_entities_keyword_search():
    resp = api_get("/api/v1/entities", params={"q": "XGBoost"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] >= 1
    assert any("XGBoost" in item["name"] for item in body["items"])


# ---------------------------------------------------------------------------
# 3. Entity Detail & Negative / Boundary Validation Contracts
# ---------------------------------------------------------------------------
def test_get_entity_detail_existing_node():
    resp = api_get("/api/v1/entities/sys_xgboost_2016")
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == "sys_xgboost_2016"
    assert "XGBoost" in body["name"]
    assert "lineage" in body
    assert "upstream" in body["lineage"] and "downstream" in body["lineage"]
    assert isinstance(body["benchmarks"], list)


def test_get_entity_detail_not_found_returns_404():
    resp = api_get("/api/v1/entities/nonexistent_entity_9999")
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"year_from": 1800},
    ],
)
def test_list_entities_invalid_query_params_return_422(params: dict):
    resp = api_get("/api/v1/entities", params=params)
    assert resp.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"question": ""},
        {"question": "Transformer", "top_k": 0},
        {"question": "Transformer", "top_k": 25},
    ],
)
def test_rag_query_invalid_payload_returns_422(payload: dict):
    resp = api_post("/api/v1/rag/query", payload)
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# 4. Graph RAG & Tool-Calling Agent Regression Contracts
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "question,expected_substr",
    [
        ("XGBoost 解决了什么痛点？", "XGBoost"),
        ("支持向量机 SVM 核技巧", "支持向量机"),
        ("Transformer 架构的核心机制是什么？", "Transformer"),
        ("LightGBM 相比传统 GBDT 改进了什么？", "LightGBM"),
    ],
)
def test_rag_query_relevance_citations_and_sla(question: str, expected_substr: str):
    resp = api_post(
        "/api/v1/rag/query",
        {"question": question, "top_k": 5, "include_lineage": True, "use_llm": False},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["mode"] == "extractive_fallback"
    assert len(body["citations"]) >= 1
    top_names = [c["name"] for c in body["citations"][:3]]
    assert any(expected_substr.lower() in n.lower() for n in top_names), f"Got: {top_names}"
    assert body["citations"][0]["entity_id"] in body["answer"]
    tools_used = [step["tool"] for step in body["tool_trace"]]
    assert "search_entities" in tools_used
    assert "trace_lineage" in tools_used
    assert body["latency_ms"] < 500.0


def test_rag_query_without_lineage_skips_graph_tool():
    resp = api_post(
        "/api/v1/rag/query",
        {"question": "随机森林", "top_k": 3, "include_lineage": False, "use_llm": False},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["citations"]) <= 3
    tools_used = [step["tool"] for step in body["tool_trace"]]
    assert tools_used == ["search_entities"]
    assert body["lineage"] == {}
