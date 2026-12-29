#!/usr/bin/env bash
set -euo pipefail

IMAGE_TAG="${IMAGE_TAG:-ai-kb-api:ci}"
CONTAINER_NAME="${CONTAINER_NAME:-ai-kb-api-smoke}"
HOST_PORT="${HOST_PORT:-18000}"
DB_PATH="${AI_KB_DB_PATH:-knowledge-base/ai_knowledge.db}"

cleanup() {
  local exit_code=$?
  if [[ "${exit_code}" -ne 0 ]]; then
    echo "=== Docker container logs (exit ${exit_code}) ===" >&2
    docker logs "${CONTAINER_NAME}" >&2 || true
  fi
  docker rm -f "${CONTAINER_NAME}" >/dev/null 2>&1 || true
}
trap cleanup EXIT

if ! command -v docker >/dev/null 2>&1; then
  echo "[docker-verify] docker command not found" >&2
  exit 1
fi

if [[ ! -f "${DB_PATH}" ]]; then
  echo "[docker-verify] Rebuilding missing database at ${DB_PATH}"
  python knowledge-base/rebuild_knowledge_base.py --db "${DB_PATH}"
fi

echo "[docker-verify] Building Docker image ${IMAGE_TAG}"
docker build -t "${IMAGE_TAG}" .
docker image ls "${IMAGE_TAG}" --format "table {{.Repository}}:{{.Tag}}	{{.Size}}"

docker rm -f "${CONTAINER_NAME}" >/dev/null 2>&1 || true
echo "[docker-verify] Starting container ${CONTAINER_NAME} on 127.0.0.1:${HOST_PORT}"
docker run -d --name "${CONTAINER_NAME}" -p "127.0.0.1:${HOST_PORT}:8000" "${IMAGE_TAG}" >/dev/null

ready=0
for _ in $(seq 1 40); do
  if curl -fsS "http://127.0.0.1:${HOST_PORT}/health" >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 0.5
done

if [[ "${ready}" -ne 1 ]]; then
  echo "[docker-verify] Container failed health check within 20s" >&2
  exit 1
fi

echo "[docker-verify] Running LIVE_BASE_URL assertions against container"
LIVE_BASE_URL="http://127.0.0.1:${HOST_PORT}" pytest tests/test_api_contract.py -q   -k "test_health_contract_and_db_counts or test_rag_query_relevance_citations_and_sla or test_rag_query_out_of_kb_abstains_with_empty_citations or test_entity_detail_links_proposed_in_literature or test_rag_query_citations_include_linked_literature_urls"

echo "[docker-verify] Container verification passed"
