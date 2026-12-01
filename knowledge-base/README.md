# 知识库维护

在此目录打开 [星空与技术树](AI技术演化_星空与技术树_linked.html)。
总体技术史从网页底栏进入，达特茅斯双日期入口可跳到对应段落。
前沿观测和假说验证日志可从「底座、评测与社会治理」及相关专题查看。

- `docs/` 包含总体技术史与证据索引、假说验证日志、六周计划和修订记录。
- 基础数据和增量依次来自种子脚本与 SQL。`data/frontier_release_snapshot.json` 保存本版重建所用的 8 条观测增量。
- 前沿日常增量交给 `import_frontier.py`。用 `--feed` 指定交接 JSON，或用 `--review` 提交已发布条目的复核，再以 `--sync-html` 更新两个网页。同步时会把发布输入保存在 `data/frontier_releases/`，默认重建按发布顺序重放。已发布条目的复核也保存在数据库的 `frontier_review_decisions`。

在此目录执行 `python rebuild_knowledge_base.py`，结果写入新建的 `rebuilt/`。
仅重建 SQLite 可用 `python rebuild_knowledge_base.py --db 新文件.db`。
前沿导入与复核文件格式见 [项目说明](../README.md)。候选文件由他人提供时，也可以直接在本目录独立导入。

## 技术图谱的数据结构

| 存储 | 用途 |
|---|---|
| `entities` | 技术卡继续用原 ID 和类型。算法、模型、系统分别由各自的子类校验。 |
| `technology_routes` | 脉络章节、归属行星和文章级配置。 |
| `technology_route_stages` | 按顺序保存脉络阶段，支持历史、工程和方法对照。 |
| `technology_stage_entities` | 阶段和技术卡的多对多关联，允许同一张卡在多条脉络中作为入口。 |
| `entity_relations` | 技术节点之间的演化、依赖、合用或对照，沿用原关系类型。 |
| `technology_stage_evidence` | 阶段引用的查证卡，可与节点或关系共用已有证据 ID。 |
| `frontier_graph_actions` | 已核验观测执行过的入图操作。重复提交同一操作时跳过。 |

旧库首次经过 `import_frontier.py` 时，会把原有长文章节和段落迁入图谱表。网页发布程序从图谱表读取脉络和阶段。重建时先执行基础内容补丁，再迁移章节并重放前沿发布归档。既有 SQL 仍用于维护基础专题。增量通过带有原始来源的核验记录维护，新行在其归属章节末尾追加。

把观测送回复核只更新观测本身及其引用的展示。已据此写入的技术卡、脉络或关系保留操作记录。复核如果发现内容有误，应另提交有证据的订正。
