# AI Evolution Knowledge Base — Service, Docker & Pytest 补强模块说明

本升级包在原有 `ai-evolution-knowledge-base`（151 个核心技术节点、163 篇文献实体、328 条演化关系）基础上，新增三个可本地实跑、可接入 GitHub Actions CI 的高 ROI 工程模块：

## 1. 新增模块清单

- **`service/rag_engine.py`（SQLite 知识库轻量 Graph RAG / Tool-Calling Agent）**
  - 纯 Python 标准库 + SQLite 实现中英双语分词（CJK Bigram + 英文词元）与 BM25 检索，零 GPU 依赖。
  - 内置 3 个确定性工具调用节点：`search_entities`（词法检索）、`trace_lineage`（1-hop 上下游演化关系图谱扩展）、`get_benchmarks`（权威评测数据查询）。
  - 支持配置 `OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL` 接入任意 OpenAI 兼容大模型进行带引用问答；未配置 Key 时自动降级为确定性抽取式引用回答，保证 CI 与本地演示零幻觉可复现。
- **`service/main.py` + `service/schemas.py` + `Dockerfile` + `docker-compose.yml`（FastAPI + Docker 容器化封装）**
  - 提供 4 个 Pydantic v2 强契约 RESTful 接口：`GET /health`、`GET /api/v1/entities`、`GET /api/v1/entities/{entity_id}`、`POST /api/v1/rag/query`。
  - 提供非 root 用户的 `python:3.11-slim` 轻量 `Dockerfile`（内置 `/health` 健康检查）与 `docker-compose.yml`。
- **`tests/test_api_contract.py` + `pytest.ini` + `.github/workflows/service-ci.yml`（Pytest 接口自动化与契约回归）**
  - 覆盖健康检查与数据库完整性、多条件筛选分页、404/422 参数边界校验、中英文 RAG 召回相关性、引用可溯源性、工具调用轨迹与 `< 500ms` 响应时延 SLA，支持 `TestClient` 进程内与 `LIVE_BASE_URL` 真实 HTTP（`requests`）双模式运行。
  - 自动生成独立自包含 HTML 测试报告（`reports/pytest_api_report.html`）与 JUnit XML，并接入 GitHub Actions CI。

## 2. 本地运行与接入 GitHub 仓库步骤

1. 将本升级包解压并合并到你本地的 `ai-evolution-knowledge-base` 仓库根目录（不会覆盖原有脚本与数据库）。
2. 安装依赖并运行 Pytest 接口自动化回归：
   ```bash
   pip install -r requirements-service.txt
   pytest tests/test_api_contract.py --html=reports/pytest_api_report.html --self-contained-html
   ```
3. 本地启动 FastAPI 服务（或使用 Docker）：
   ```bash
   uvicorn service.main:app --host 0.0.0.0 --port 8000
   # 浏览器访问 http://127.0.0.1:8000/docs 查看自动生成的 OpenAPI/Swagger 文档
   # 或使用 Docker 一键启动：
   docker compose up --build -d
   ```
4. 使用真实 HTTP 模式跑一遍 `requests` 回归（验证端到端网络服务）：
   ```bash
   LIVE_BASE_URL=http://127.0.0.1:8000 pytest tests/test_api_contract.py
   ```
5. 提交并推送至 GitHub 触发 `Service API & RAG Pytest CI` 流水线：
   ```bash
   git add service tests Dockerfile docker-compose.yml .dockerignore pytest.ini requirements-service.txt .github/workflows/service-ci.yml SERVICE_UPGRADE_README.md
   git commit -m "feat: add SQLite Graph RAG, FastAPI + Docker packaging, and Pytest API contract CI"
   git push
   ```
