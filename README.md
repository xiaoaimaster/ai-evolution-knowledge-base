# AI 技术演化知识库与前沿探查器

这是可直接阅读和持续更新的完整项目。打开 [星空与技术树](knowledge-base/AI技术演化_星空与技术树_linked.html) 即可阅读技术史和已核验的前沿观测。运行探查器可以采集新线索，经原文核验后再发布到同一份数据库和网页。

## 项目结构

```text
knowledge-base/
  ai_knowledge.db                       发布时的 SQLite 数据库
  AI技术演化_星空与技术树_linked.html    网页入口
  docs/                                 研究报告、证据索引和验证日志
  sql/                                  内容增量
  data/frontier_release_snapshot.json    前沿观测的初始发布快照
  data/frontier_releases/               后续正式发布和复核的归档
  rebuild_knowledge_base.py             从空库重建并导出网页
  import_frontier.py                    导入候选、去重与按需发布网页
frontier-radar/
  data/radar_sources.json               来源清单
  data/radar_feed_sample.json           可用于演练的候选样例
  runs/                                候选队列、按批次保存的核验记录
  frontier_radar.py                     在线采集、待核验队列与核验交付
```

探查器维护来源和候选，知识库维护数据库、研究内容与网页。两边以核验后的 JSON 交接。

## 打开或重建知识库

直接打开 [星空与技术树](knowledge-base/AI技术演化_星空与技术树_linked.html)。
从项目根目录运行下面的命令，可在 `knowledge-base/rebuilt/` 得到新数据库和两个正式网页。

```bash
python knowledge-base/rebuild_knowledge_base.py
```

构建使用知识库随包保存的 SQL、基础数据、前沿快照和发布归档。可把 `knowledge-base/` 单独复制出去重建。归档按发布顺序重放，前沿更新和复核决定随数据库一起恢复。
再次构建可用 `--output-dir` 指定新目录。原数据库和网页可继续使用。

## 探查并发布新进展

在探查器进行「采集 → 原文核验 → 入库与网页同步」。原始待核验候选存在探查器的本地队列，已核验批次交给知识库，知识库保存发布归档。两个 HTML 文件由发布程序生成，可用浏览器离线打开。命令和核验字段见 [探查器维护说明](frontier-radar/README.md)。

现有每日自动化在本机项目目录运行。把压缩包解压到另一个目录后，可以在新目录手动运行同样的更新命令。

自测现有导入接口可运行：

    python knowledge-base/import_frontier.py --db knowledge-base/ai_knowledge.db --self-test

## 复核已入库的前沿观测

在 `reviews.json` 中填写观测 ID、新状态、理由以及唯一的决定编号。以下示例将一条已核验观测送回复核。实际使用时按证据填写。

```json
[
  {
    "decision_id": "review-2026-11-23-01",
    "id": "已入库的观测ID",
    "review_status": "pending",
    "reason": "原报告的测试配置有待确认。"
  }
]
```

```bash
python knowledge-base/import_frontier.py --review reviews.json --sync-html
```

`pending` 回到待核实并显示复核理由。`rejected` 从公开观测中下架，数据库保留原记录和复核历史。需要恢复为已核验时，用新的决定编号提交 `verified`。可在同一决定里用 `source_url`、`delta_summary`、`verification_boundary` 和 `published_date` 同步订正资料；发布日期不明时可将 `published_date` 设为 `null`。

重复提交同一决定会跳过。决定内容有变更时使用新编号。通过 `--sync-html` 发布的候选和复核会自动进入知识库的发布归档。历史上独立保存的交接文件仍可按以下方式额外重放。

```bash
python knowledge-base/rebuild_knowledge_base.py --output-dir knowledge-base/rebuilt --feed candidates.json --review reviews.json
```

## V115 Andromeda 深度阅读样板

- 从 2024 卡、2026 卡和两代演进连线进入同一篇长文。五个指标或待验证项都可在正文中原位查证，并链接到 Meta 原始报告。
- 同机部署段和演进连线提供「分开执行」「融合打分」「同机部署」三种教学模式。改变特征维度，可以分别查看选定中间向量的显存读写量、跨机候选传输量和示例结果量。演示参数为教学假设。
- 补充资料时，在文字补丁中按段落 ID 和证据 ID 维护内容。用上方重建命令生成两个网页后，复核三个阅读入口、证据展开，以及滑块与三种模式。

## V115 终版验收说明（Andromeda 样板，第二步真正完结篇）
- **正交验收与物理查证**：打通了单源长文、就地查证卡、滑块组件。查证卡中基线、口径、边界精确区分。P99 醒目待验证。特征维度拖动完全展示同机部署物理红利。

## 第二个深度样板 · 符号推理、搜索与规划

在「符号推理与搜索」行星点开逻辑理论机、归结、A*、STRIPS、MYCIN 或 R1，可进入长文《从找证明到制定计划：机器在搜索什么？》。正文中的研究假设、理论结果和实验各有独立查证卡。

在长文的仓库推演中，A* 模式可以切换余程估计、按步展开候选。STRIPS 模式可以切换钥匙前提、检查动作的新增与删除事实。这两项均可离线操作。新增章节、关系订正和证据由 `knowledge-base/sql/apply_v116_symbolic_depth.sql` 写入，重建时自动应用。

## 技术图谱增量

技术卡、脉络章节、脉络阶段和技术关系由知识库的 `TechnologyGraphFactory` 统一写入。没有明确谱系的观测可只发布到观测舱。证据能支持新增或更新时，在探查器的核验记录中追加 `graph_actions`。同一个技术 ID 可在多个脉络阶段复用。操作与观测一起归档，重建时按发布顺序恢复。

- [表结构和迁移方式](knowledge-base/README.md#技术图谱的数据结构)
- [核验记录和入图示例](frontier-radar/README.md#发布技术图谱增量)

## 使用 AI 查找与核验

探查器支持通过手动配置的 AI API 补充发现，并打开一手网页核验待审候选。地址、模型和密钥在出厂配置中留空，由使用者在 `frontier-radar/data/ai_api.json` 中填写。设置方式和完整命令见 [探查器的 AI 查找与核验说明](frontier-radar/README.md#用-ai-查找和核验)。

## RAG API、交互演示与容器化验证

FastAPI 服务（`service/main.py`）、离线评测（`eval/run_rag_eval.py`）与 Gradio 演示（`demo_app.py`）共用同一检索与拒答内核 `service/retriever.py`（默认 `hybrid_rrf_rerank`，稀疏余弦门控阈值 `0.175`），并通过 `entity_relations` 复用库内 163 篇文献实体链接（优先 `proposed_in`，其次 `depends_on`）。

### 本地启动 Gradio 演示（离线可用）

```bash
pip install -r requirements-service.txt -r requirements-demo.txt
python knowledge-base/rebuild_knowledge_base.py --db knowledge-base/ai_knowledge.db
python demo_app.py
```

演示界面默认监听 `http://127.0.0.1:7860`，支持切换检索策略、调节拒答门控阈值、查看关联文献链接与 1-Hop 演化关系：

| 正常召回与文献溯源 | 越界问题触发拒答 |
| :---: | :---: |
| ![正常召回演示](docs/screenshots/gradio_grounded.png) | ![拒答保护演示](docs/screenshots/gradio_abstained.png) |

### 回归测试与 Docker / Shell 冒烟脚本

```bash
# 全量 API 契约与 60 题评测回归（共 41 条用例）
pytest tests/ -v --html=reports/pytest_api_report.html --self-contained-html --junitxml=reports/junit.xml

# 独立 uvicorn 进程真实 HTTP 冒烟（Linux / Git Bash）
bash scripts/run_ci_smoke.sh

# Docker 镜像构建与容器级探活冒烟（需已安装 Docker，CI ubuntu-latest 自动执行）
bash scripts/docker_verify.sh
```

> 详细评测指标、失败样例与口径说明见 [eval/EVAL_REPORT.md](eval/EVAL_REPORT.md)。注意“实体可回查率”与“关联文献链接覆盖率”仅表示数据库记录/文献链接可解析，不代表对生成回答逐句语义蕴含的自动验证。
