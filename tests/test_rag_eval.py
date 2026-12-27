"""Pytest regression suite for the 60-query AI Evolution Knowledge Base RAG benchmark.

Verifies:
  1. Dataset-to-SQLite integrity (every expected entity_id exists in ai_knowledge.db and is_technical=1).
  2. Balanced stratification (50 positive queries across 3 categories + 10 out-of-KB negative queries).
  3. Non-regression quality floors for both BM25 baseline and Hybrid RRF + Rerank + Abstention Gate.
  4. 100% extractive citation grounding (all returned entity IDs resolve to valid DB records).
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from eval.run_rag_eval import evaluate_all

REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "knowledge-base" / "ai_knowledge.db"
DATASET_PATH = REPO_ROOT / "eval" / "eval_dataset_60.json"


@pytest.fixture(scope="module")
def dataset() -> dict:
    assert DATASET_PATH.exists(), f"Missing eval dataset: {DATASET_PATH}"
    return json.loads(DATASET_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def eval_report() -> dict:
    assert DB_PATH.exists(), f"Missing SQLite DB: {DB_PATH}"
    assert DATASET_PATH.exists(), f"Missing eval dataset: {DATASET_PATH}"
    return evaluate_all(str(DB_PATH), str(DATASET_PATH), top_k=5)


def test_dataset_schema_and_stratification(dataset: dict) -> None:
    queries = dataset["queries"]
    assert len(queries) == 60
    ids = [q["id"] for q in queries]
    assert len(set(ids)) == 60, "Duplicate query IDs found"

    positives = [q for q in queries if q["expected_entity_ids"]]
    negatives = [q for q in queries if not q["expected_entity_ids"]]
    assert len(positives) == 50
    assert len(negatives) == 10


def test_expected_entities_exist_in_sqlite_db(dataset: dict) -> None:
    conn = sqlite3.connect(str(DB_PATH))
    try:
        tech_ids = {
            row[0]
            for row in conn.execute("SELECT id FROM entities WHERE is_technical = 1").fetchall()
        }
    finally:
        conn.close()

    missing = []
    for q in dataset["queries"]:
        for eid in q["expected_entity_ids"]:
            if eid not in tech_ids:
                missing.append((q["id"], eid))
    assert not missing, f"Dataset references missing/non-technical entities: {missing}"


def test_bm25_baseline_non_regression(eval_report: dict) -> None:
    bm25 = eval_report["strategies"]["bm25_baseline"]
    pos = bm25["overall_positive"]
    assert pos["hit5"] >= 0.95
    assert pos["recall5"] >= 0.95
    assert pos["mrr5"] >= 0.95
    assert bm25["citation_grounding_rate"] == 1.0


def test_hybrid_rrf_rerank_and_abstention_gate(eval_report: dict) -> None:
    hybrid = eval_report["strategies"]["hybrid_rrf_rerank"]
    pos = hybrid["overall_positive"]
    neg = hybrid["overall_negative"]

    # Positive retrieval floors
    assert pos["hit1"] >= 0.95
    assert pos["hit5"] >= 0.98
    assert pos["recall5"] >= 0.97
    assert pos["mrr5"] >= 0.98
    assert pos["ndcg5"] >= 0.95

    # Hallucination / Out-of-KB guardrails
    assert neg["abstention_accuracy"] >= 0.90, f"Low abstention accuracy: {neg}"
    assert pos["false_abstention_rate"] <= 0.02, f"High false abstention rate: {pos}"
    assert hybrid["citation_grounding_rate"] == 1.0
