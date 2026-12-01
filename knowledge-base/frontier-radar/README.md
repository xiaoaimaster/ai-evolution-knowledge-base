# AI 前沿探查器

探查器读取公开订阅和站点索引，按规范网址与版本保存候选，再将经原文核验的条目交付知识库。当前覆盖 arXiv 的 8 个分类、AI 公司公告与工程动态、开源仓库发布、METR，以及研究者技术博客和公开 Bluesky 帖。配置保存在 [来源清单](data/radar_sources.json)。

## 日常运行

在项目根目录执行。每次用一个新目录保存采集、复核和交接结果。

    python frontier-radar/frontier_radar.py --collect --days 3 --out frontier-radar/runs/本次运行/candidates.json
    python frontier-radar/frontier_radar.py --queue-out --limit 36 --out frontier-radar/runs/本次运行/review-queue.json

候选保存在 frontier-radar/runs/queue.sqlite。重复见到同一网址时更新最后见到的时间。arXiv 的修订公告按来源公告日期单独保留。采集报告逐个列出来源状态、返回数、日期窗口内候选数和错误。一个来源失败时，其余来源照常处理。空订阅显示零记录，全部来源失败时命令返回非零。

默认回看近三天。RSS、公开原帖接口和站点索引各有可见窗口，补采范围以来源实际返回为准。站点索引的更新时间只用于发现文章，核验时需回到原文确认发布日期。公开帖子和研究者文章作为线索保存，涉及性能、上线范围或第三方效果时进一步查原始报告或直接发布者。

## 核验并发布

AI 或维护者逐条打开原文，把决定保存为本次运行目录里的 review.json。文件是 JSON 数组，每项有候选的 id、status（verified、pending、rejected）和 reason。verified 还要求以下字段：

| 字段 | 填写内容 |
|---|---|
| title | 面向读者的标题，可沿用原题 |
| source_url | 能直接支持摘要的原始文件或发布页 |
| source_locator | 可查位置，如小节、图表、发行说明条目 |
| delta_summary | 本次具体变化，注明是作者报告、公司发布或独立测试 |
| verification_boundary | 核实范围，缺少测量、复测或部署范围时在这里交代 |
| published_date | 原文支持的 YYYY-MM-DD，未披露可留 null |
| track、dimension、delta_type | 可选主题与分类，仍没有稳定谱系时归入未定型观测 |
| eval_condition、version_tag | 测试条件及版本，可按原文填 |

    python frontier-radar/frontier_radar.py --review frontier-radar/runs/本次运行/review.json --out frontier-radar/runs/本次运行/verified.json

脚本校验复核字段，仅将 verified 条目提交给知识库并重发两个 HTML。pending 留在本地等待后续核查，rejected 保留在运行记录。发布成功后才更新队列状态。若数据库已经提交而网页同步中断，可用保存下来的交接文件重跑导入同步。旧的 --feed 本地样例模式也可继续使用。

前沿研究看「底座、评测与社会治理」行星的长文页中的「前沿观测」。未经归线的已核验条目可在这里按日期追踪。

## 维护和重建

保留 runs 中的 verified.json 和 review.json，便于查看每次采集和核验的依据。正式发布的批次由知识库自动保存到 knowledge-base/data/frontier_releases，默认重建命令会按发布顺序重放。未核验候选和复核日志按运行批次保留，可用来追加证据。

来源清单支持 xml（RSS/Atom）、sitemap（需指定 path_prefixes）和 bluesky（公开作者动态）。新增来源后，检查实际返回条数和代表性原文链接。

## 发布技术图谱增量

普通核验可以只填写观测。只有原文确实支持入图时，才在一条 `status: "verified"` 的决定中加上 `graph_actions` 数组。写已有对象时复用稳定 ID。技术关系的两端和阶段引用的节点须真实存在，或在同一批创建。也可以只填写 `target_entity_id`，把观测关联到已有技术。

| 操作 | 主要字段 |
|---|---|
| `technology` | `id`、`entity_type`、`name`、`primary_domain_code`。算法和模型需写 `core_mechanism`，系统需写 `problem_origin`。更新时填写要修改的字段。 |
| `route` | `id`、`planet_id`、`title`。已有章节可以直接作为下方阶段的 `route_id`。 |
| `stage` | `id`、`route_id`、`text`、`entity_ids`。可指定 `stage_type`。对照阶段至少关联两张技术卡。 |
| `relation` | `id`、`source_id`、`target_id`、`relation_type`。新增时写 `problem_transition` 或 `narrative_md`，说明关系依据。 |

技术卡、阶段和关系可以用 `evidence_ids` 引用已有查证卡。模型或系统目前没有足够证据写成技术卡时，省略这些操作，观测仍可单独发布。入图校验失败时，整个知识库导入批次回滚，队列保持待处理。

下面是核验记录中两个字段的格式示例，实际发布时应使用原文支持的内容，并补齐上节的核验字段。

```json
{
  "target_entity_id": "new_model_example",
  "graph_actions": [
    {
      "type": "technology",
      "id": "new_model_example",
      "entity_type": "model_architecture",
      "name": "示例模型",
      "primary_domain_code": "06.04",
      "core_mechanism": "在此填写原文支持的机制。"
    },
    {
      "type": "route",
      "id": "example_model_route",
      "planet_id": "p4_language_llm",
      "title": "示例模型的演进"
    },
    {
      "type": "stage",
      "id": "example_release",
      "route_id": "example_model_route",
      "stage_type": "engineering",
      "text": "在此填写这一步解决的问题和公开证据支持的边界。",
      "entity_ids": ["new_model_example"]
    }
  ]
}
```

## 用 AI 查找和核验

用文本编辑器打开 [AI API 配置文件](data/ai_api.json)，手动填写三项。交付版都留空。

| 字段 | 填写内容 |
|---|---|
| `endpoint` | 服务商提供的完整 Responses API 地址，含 `/responses` 路径。 |
| `model` | 该服务商提供的模型 ID。 |
| `api_key` | 你自己的 API 密钥。 |

采集和核验需要所填接口支持 Responses API 的 `web_search` 和结构化输出。配置填好后运行下列命令。密钥只在本机填写，分享项目时使用留空的配置。

从项目根目录执行，`$radarRun` 每次取一个新的批次目录。

```powershell
$radarRun = "frontier-radar/runs/ai-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
python frontier-radar/frontier_radar.py --collect --ai-search --days 3 --out "$radarRun/candidates.json"
python frontier-radar/frontier_radar.py --ai-verify --limit 6 --out "$radarRun/ai-review.json"
python frontier-radar/frontier_radar.py --review "$radarRun/ai-review.json" --out "$radarRun/verified.json"
```

- **查找**时订阅照常采集，AI 增加一次网页搜索，最多纳入 8 条有搜索来源和日期的线索。日期作为候选信息，留待核验。可加 `--ai-query "长记忆与智能体运行工程"` 聚焦主题。如果 AI 搜索失败，订阅结果照常保存，失败原因列在采集报告里。
- **核验**默认从待审队列选择最多 6 条，也可用 `--candidate-id` 指定一条候选。每条单独查证。网页工具须有打开原始来源的记录，且结果包含原文位置、能支持的技术结论和证据边界。只找到搜索摘要、转述或社交线索的记录仍为 `pending`。模型、响应编号和证据说明随复核文件保存。若 API 中途失败，已取得的决定会保存，命令返回失败状态，剩余候选留在队列。
- **发布**使用原有命令。可以先打开 `ai-review.json` 检查结论，再发布到前沿观测舱。需要入图时，由维护者在核验记录中另行填写 `graph_actions`。API 核验本身只生成复核文件。
