#!/usr/bin/env bash
set -euo pipefail

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-18001}"
DB_PATH="${AI_KB_DB_PATH:-knowledge-base/ai_knowledge.db}"
LOG_FILE="$(mktemp -t ai-kb-uvicorn-XXXXXX.log)"
SERVER_PID=""

cleanup() {
  local exit_code=$?
  if [[ "${exit_code}" -ne 0 && -f "${LOG_FILE}" ]]; then
    echo "=== Uvicorn logs (exit ${exit_code}) ===" >&2
    cat "${LOG_FILE}" >&2 || true
  fi
  if [[ -n "${SERVER_PID}" ]] && kill -0 "${SERVER_PID}" 2>/dev/null; then
    kill "${SERVER_PID}" 2>/dev/null || true
    wait "${SERVER_PID}" 2>/dev/null || true
  fi
  rm -f "${LOG_FILE}"
}
trap cleanup EXIT

if [[ ! -f "${DB_PATH}" ]]; then
  echo "[smoke] Rebuilding missing database at ${DB_PATH}"
  python knowledge-base/rebuild_knowledge_base.py --db "${DB_PATH}"
fi

echo "[smoke] Starting FastAPI server on http://${HOST}:${PORT}"
AI_KB_DB_PATH="${DB_PATH}" python -m uvicorn service.main:app --host "${HOST}" --port "${PORT}" >"${LOG_FILE}" 2>&1 &
SERVER_PID=$!

ready=0
for _ in $(seq 1 30); do
  if curl -fsS "http://${HOST}:${PORT}/health" >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 0.5
done

if [[ "${ready}" -ne 1 ]]; then
  echo "[smoke] Server failed to become ready within 15s" >&2
  exit 1
fi

echo "[smoke] Running LIVE_BASE_URL assertions against http://${HOST}:${PORT}"
LIVE_BASE_URL="http://${HOST}:${PORT}" pytest tests/test_api_contract.py -q   -k "test_health_contract_and_db_counts or test_rag_query_relevance_citations_and_sla or test_rag_query_out_of_kb_abstains_with_empty_citations or test_entity_detail_links_proposed_in_literature or test_rag_query_citations_include_linked_literature_urls"

echo "[smoke] Live HTTP smoke test passed"
