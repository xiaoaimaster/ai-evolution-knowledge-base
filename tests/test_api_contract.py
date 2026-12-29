"""Pytest automated API contract, boundary, and Graph RAG regression suite.

Supports both in-process FastAPI TestClient (default for fast CI) and real live
HTTP verification via `requests` when LIVE_BASE_URL is provided.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from unittest.mock import patch
import pytest
import requests
from fastapi.testclient import TestClient

from eval.run_rag_eval import evaluate_all
from service.main import app


REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "knowledge-base" / "ai_knowledge.db"
DATASET_PATH = REPO_ROOT / "eval" / "eval_dataset_60.json"
LIVE_BASE_URL = os.getenv("LIVE_BASE_URL", "").rstrip("/")
client = TestClient(app)


def _load_eval_queries() -> list[dict]:
    return json.loads(DATASET_PATH.read_text(encoding="utf-8"))["queries"]


OUT_OF_KB_CASES = [
    (q["id"], q["question"])
    for q in _load_eval_queries()
    if not q["expected_entity_ids"]
]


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


# ---------------------------------------------------------------------------
# 5. Abstention Gate, LLM Short-Circuit & Eval-API Parity Contracts
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("qid,question", OUT_OF_KB_CASES)
def test_rag_query_out_of_kb_abstains_with_empty_citations(qid: str, question: str):
    resp = api_post(
        "/api/v1/rag/query",
        {"question": question, "top_k": 5, "include_lineage": True, "use_llm": False},
    )
    assert resp.status_code == 200, qid
    body = resp.json()
    assert body.get("abstained") is True, f"{qid} should abstain, got: {body.get('citations')}"
    assert body.get("mode") == "abstained", f"{qid} mode mismatch: {body.get('mode')}"
    assert body.get("abstention_reason"), f"{qid} missing abstention_reason"
    assert body["citations"] == [], f"{qid} leaked citations: {body['citations']}"
    assert body["lineage"] == {}, f"{qid} leaked lineage: {body['lineage']}"
    assert [step["tool"] for step in body["tool_trace"]] == ["search_entities"]


@pytest.mark.skipif(bool(LIVE_BASE_URL), reason="In-process LLM short-circuit check")
def test_rag_query_abstention_never_calls_external_llm():
    out_of_kb_q = OUT_OF_KB_CASES[-1][1]
    with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-should-not-be-used"}):
        with patch("service.rag_engine.urllib_request.urlopen") as mock_urlopen:
            resp = api_post(
                "/api/v1/rag/query",
                {"question": out_of_kb_q, "top_k": 5, "include_lineage": True, "use_llm": True},
            )
            mock_urlopen.assert_not_called()
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("abstained") is True
    assert body.get("mode") == "abstained"
    assert body["citations"] == []


def test_api_matches_shared_eval_ordered_entity_ids_and_abstention():
    eval_res = evaluate_all(str(DB_PATH), str(DATASET_PATH), top_k=5)
    hybrid_by_id = {
        row["id"]: row for row in eval_res["strategies"]["hybrid_rrf_rerank"]["per_query"]
    }
    mismatches = []
    for q in _load_eval_queries():
        resp = api_post(
            "/api/v1/rag/query",
            {"question": q["question"], "top_k": 5, "include_lineage": True, "use_llm": False},
        )
        assert resp.status_code == 200
        body = resp.json()
        expected = hybrid_by_id[q["id"]]
        api_ids = [c["entity_id"] for c in body["citations"]]
        api_abstained = body.get("abstained")
        if api_ids != expected["retrieved"] or api_abstained != expected["abstained"]:
            mismatches.append(
                {
                    "id": q["id"],
                    "api_ids": api_ids,
                    "eval_ids": expected["retrieved"],
                    "api_abstained": api_abstained,
                    "eval_abstained": expected["abstained"],
                }
            )
    assert not mismatches, f"API/Eval parity mismatches ({len(mismatches)}): {mismatches[:5]}"


# ---------------------------------------------------------------------------
# 6. Linked Literature Citation Enrichment Contracts
# ---------------------------------------------------------------------------
def test_entity_detail_links_proposed_in_literature():
    resp = api_get("/api/v1/entities/arch_transformer_2017")
    assert resp.status_code == 200
    body = resp.json()
    lits = body.get("related_literature", [])
    assert len(lits) >= 1
    assert lits[0]["relation_type"] == "proposed_in"
    assert lits[0]["literature_id"] == "lit_vaswani_2017_transformer"
    assert lits[0]["source_url"] == "https://arxiv.org/abs/1706.03762"
    assert body["source_url"] == "https://arxiv.org/abs/1706.03762"


def test_entity_detail_links_depends_on_and_multiple_literature():
    r_fol = api_get("/api/v1/entities/fo_logic_formal")
    assert r_fol.status_code == 200
    fol_lits = r_fol.json().get("related_literature", [])
    assert len(fol_lits) >= 1
    assert all(item["relation_type"] == "depends_on" for item in fol_lits)
    assert any(item["source_url"] for item in fol_lits)

    r_hist = api_get("/api/v1/entities/paradigm_shifts_history")
    assert r_hist.status_code == 200
    hist_lits = r_hist.json().get("related_literature", [])
    assert len(hist_lits) >= 2
    assert all(item["relation_type"] == "depends_on" for item in hist_lits)


def test_rag_query_citations_include_linked_literature_urls():
    resp = api_post(
        "/api/v1/rag/query",
        {"question": "Transformer 架构的核心机制是什么？", "top_k": 3, "include_lineage": True, "use_llm": False},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["abstained"] is False
    assert len(body["citations"]) >= 1
    first = body["citations"][0]
    assert first["source_url"]
    assert len(first["related_literature"]) >= 1
    assert first["related_literature"][0]["relation_type"] == "proposed_in"
    assert "关联文献：" in body["answer"]


# ---------------------------------------------------------------------------
# 7. P1-1 Alias, Short-Query, Polite-Wrapper & Version Disambiguation Probes
# ---------------------------------------------------------------------------
CHALLENGE_PATH = REPO_ROOT / "eval" / "eval_challenge.json"


def _load_regression_probes() -> list[tuple[str, str, list[str]]]:
    splits = json.loads(CHALLENGE_PATH.read_text(encoding="utf-8"))["splits"]
    return [(q["id"], q["question"], q["expected_entity_ids"]) for q in splits["regression_probes"]]


@pytest.mark.parametrize("qid,question,expected_ids", _load_regression_probes())
def test_p1_regression_probes(qid: str, question: str, expected_ids: list[str]):
    resp = api_post(
        "/api/v1/rag/query",
        {"question": question, "top_k": 5, "include_lineage": True, "use_llm": False},
    )
    assert resp.status_code == 200, qid
    body = resp.json()
    if not expected_ids:
        assert body["abstained"] is True, f"{qid} ({question}) should abstain, got {body['citations']}"
        assert body["citations"] == []
    else:
        assert body["abstained"] is False, f"{qid} ({question}) falsely abstained: {body['abstention_reason']}"
        assert body["citations"][0]["entity_id"] in expected_ids, (
            f"{qid} ({question}) expected top1 in {expected_ids}, got {[c['entity_id'] for c in body['citations'][:3]]}"
        )
