
BEGIN IMMEDIATE;
PRAGMA defer_foreign_keys = ON;

-- =========================================================================
-- 1. Evidence Records Update (Append-only & Exact Matches)
-- =========================================================================
-- Ensure all evidence records exist first
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2024_kernel_tput', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2026_pipeline_tput', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2026_pipeline_p99', '', '', '', '', '', '', 'pending');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2024_roas', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2024_qps', '', '', '', '', '', '', 'verified');

UPDATE evidence_records 
SET name = '模型推理 QPS 提升超过 3 倍', 
    measurement_target = '2024版 Andromeda 模型端到端推理查询数', 
    baseline_comparison = '基于浅层双塔的旧版系统', 
    application_scope = '未披露',
    source_citation = 'Meta 2024-12 首发报告', 
    value_text = '每秒提升超过 3 倍', 
    status = 'verified' 
WHERE id = 'ev_andromeda_2024_qps';

UPDATE evidence_records 
SET name = '门控内核吞吐提升 5.3 倍', 
    measurement_target = 'Meta 与 NVIDIA 对检索 MoE 门控内核的优化测试', 
    baseline_comparison = '该内核优化前的表现', 
    application_scope = '未披露',
    source_citation = 'Meta 2026-10 工程报告, Interaction Network 小节', 
    value_text = '提速 5.3 倍', 
    status = 'verified' 
WHERE id = 'ev_andromeda_2024_kernel_tput';

UPDATE evidence_records 
SET name = '每秒处理超过 10 亿条广告', 
    measurement_target = '2026 年生产系统单台 GPU 服务器的完整召回流水线（包含匹配、打分和 Top-K）', 
    baseline_comparison = '未披露具体比较基线', 
    application_scope = '未披露',
    source_citation = 'Meta 2026-10 工程报告, A Single GPU Pipeline 小节', 
    value_text = '每秒处理超过 10 亿条广告', 
    status = 'verified' 
WHERE id = 'ev_andromeda_2026_pipeline_tput';

UPDATE evidence_records 
SET name = '召回流水线 P99 延迟', 
    measurement_target = '整条流水线的端到端尾延迟', 
    baseline_comparison = '未披露具体比较基线', 
    application_scope = '未披露',
    source_citation = 'Meta 2026-10 工程报告（缺少具体尾延迟和测量条件）', 
    value_text = '待验证', 
    status = 'pending' 
WHERE id = 'ev_andromeda_2026_pipeline_p99';

UPDATE evidence_records 
SET name = 'Facebook 转化增加 2.4%', 
    measurement_target = '2026 年报告披露的 Facebook 业务结果', 
    baseline_comparison = '原文未披露具体比较基线', 
    application_scope = '未披露',
    source_citation = 'Meta 2026-10 工程报告', 
    value_text = '自 2025 年以来增加 2.4%', 
    status = 'verified' 
WHERE id = 'ev_andromeda_2024_roas';


-- =========================================================================
-- 2. Entities & Relations Updates (The Narrative)
-- =========================================================================
UPDATE entities
SET problem_origin = '当可投放广告越来越多，Meta 怎样在严格的延迟约束下，为更多候选做更细致的召回打分？',
    core_mechanism = '将定向匹配、检索模型和 GPU 联合设计。分层索引缩小搜索范围；模型内部实施 GPU 算子融合，并利用 Grace Hopper 本地特征缓存支撑高维计算。',
    worked_example_json = '{"what_it_is":"它是 Meta 2024 年首发的**深度序列交互个性化检索引擎**，用 GPU 软硬件协同重构了广告召回层。","what_it_does":"接收一条请求，通过分层定向匹配筛选出相关子集，并在延迟约束下利用模型内部的 GPU 算子融合完成打分。","block2":{"core_question":"跟一条请求看 2024 版：定向匹配、分层打分和 Top-K 是怎么跑完的？","symbol_table":[["1. 定向匹配","分层索引缩小范围","快速筛出符合条件的子集"],["2. 融合打分","模型内融合支撑细致评分","把模型和索引联合训练"],["3. 选取 Top-K","召回的最后一步","截取分数最高的一批发给排序"]],"worked_problem":{"problem_title":"请求溯源：2024 版为什么需要分层索引与 GPU 算子协同？","given_data":["候选池大、响应时间紧，模型无法对所有候选做同等复杂的计算"],"steps":["第一步：分层索引根据硬性过滤条件缩减需要深入检查的候选范围。","第二步：索引策略与检索模型联合训练保证分布对齐。","第三步：利用 GPU 本地特征存储和模型内部算子融合，支撑细致评分。"],"verification":["这解释了为什么 2024 版能引入更复杂的检索模型。"]}},"block3":{"is_theory":false,"boundary":{"theory_scope":"【模型融合】2024版在模型内部融合，支撑了单机计算效率。","engineering_rule":"【联合训练】索引策略必须与检索模型联合训练。","measured_bound":"【2024报告】单机推理 QPS 显著提升。"},"evidence_audits":[]},"verified":true}',
    updated_at = datetime('now')
WHERE id = 'sys_recsys_andromeda_2024';

UPDATE entities
SET problem_origin = '打分加快后，为什么整条链路仍会卡住？Meta 怎样在 2026 年降低一次细致打分的开销？',
    core_mechanism = '引入检索 MoE 让不同广告调用相关的用户专家。随后实施同机部署（Co-location），将匹配、打分和 Top-K 放在同一台 GPU，消除跨机网络搬运。',
    worked_example_json = '{"what_it_is":"它是 2026 年 Andromeda 的**检索 MoE 与同机部署重构**。","what_it_does":"用 MoE 优化打分，并把匹配、打分和 Top-K 同机部署，大幅削减网络传输。","block2":{"core_question":"打分变快后，为什么整条链路仍会卡住？","symbol_table":[["检索 MoE","模型侧改造","让不同广告调用相关的用户专家，降低开销"],["同机部署","系统侧改造","将匹配、打分和 Top-K 放到同一 GPU，消除跨机传输"],["重做 GPU 索引","工程代价","新索引支持广告实时新增、过期，并保留原有定向语义"]],"worked_problem":{"problem_title":"瓶颈转移：当打分吞吐继续提高，跨主机传输成为新瓶颈","given_data":["匹配和 Top-K 仍在独立主机时，中间候选需要跨机交换。"],"steps":["第一步：引入检索 MoE 优化模型打分。","第二步：当打分吞吐提高，跨主机搬运候选列表占满网络。","第三步：把匹配、打分和 Top-K 放到同一 GPU 服务器，大量中间候选留在本机。工程代价是重做 GPU 索引。"],"verification":["通过同机部署解决了整条流水线的带宽问题。"]}},"block3":{"is_theory":false,"boundary":{"theory_scope":"【系统重构】2026版扩展到执行链路物理同机。","engineering_rule":"【实时更新】GPU 索引必须支持实时高频的增删改更新。","measured_bound":"【2026报告】内核单点提速，并带来流水线吞吐跃升。"},"evidence_audits":[]},"verified":true}',
    updated_at = datetime('now')
WHERE id = 'sys_recsys_andromeda_2026';

-- 修复证据链接，解除旧的错乱挂载 (ONLY DELETE KNOWN WRONG ONES)
DELETE FROM entity_evidence_links WHERE entity_id = 'sys_recsys_andromeda_2024' AND evidence_id IN ('ev_andromeda_2024_kernel_tput', 'ev_andromeda_2024_roas');
INSERT OR IGNORE INTO entity_evidence_links (entity_id, evidence_id) VALUES 
('sys_recsys_andromeda_2024', 'ev_andromeda_2024_qps'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2024_kernel_tput'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2026_pipeline_tput'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2026_pipeline_p99'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2024_roas');

UPDATE entity_relations 
SET problem_transition = '打分快了以后，为什么跨主机传输成为瓶颈，如何通过同机部署解决。',
    narrative_md = '【条件变化】2024 版已有模型内部融合，2026 版又引入检索 MoE 让模型打分变快。当打分吞吐继续提高时，新的瓶颈出现。
【公开记录的尝试】生产系统发现：当匹配和 Top-K 仍在独立主机时，跨机搬运庞大的候选列表占满了网络。
【改动】实施系统级的**同机部署 (Co-location)**。将匹配、打分和 Top-K 放在同一台 GPU 服务器上。
【效果与代价】大量中间候选留在本机，请求和最终结果才进出服务器，消除了网络瓶颈。工程代价是必须重做 GPU 索引，使其支持复杂的广告定向条件和实时更新能力。随后，Meta 与 NVIDIA 才合作对门控内核和流水线数据布局做了进一步优化。',
    interactive_json = '{"type":"data_transfer_sim", "title":"教学演示：中间结果要搬到哪里？", "vars":{"candidates":10000, "dim":128}, "scenarios":[{"name":"分开执行", "network":"高传输", "hbm":"高读写"}, {"name":"融合打分", "network":"高传输", "hbm":"低读写"}, {"name":"同机部署", "network":"极低", "hbm":"低读写"}]}'
WHERE id = 'rel_andromeda_2024_to_2026';

-- Delete the specific wrongly attached edge evidence, keep others
DELETE FROM relation_evidence_links WHERE relation_id = 'rel_andromeda_2024_to_2026' AND evidence_id = 'ev_andromeda_2024_qps';
INSERT OR IGNORE INTO relation_evidence_links (relation_id, evidence_id) VALUES 
('rel_andromeda_2024_to_2026', 'ev_andromeda_2024_kernel_tput'),
('rel_andromeda_2024_to_2026', 'ev_andromeda_2026_pipeline_tput'),
('rel_andromeda_2024_to_2026', 'ev_andromeda_2026_pipeline_p99');

INSERT INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES (
    'rel_andromeda_vs_twotower', 'sys_recsys_andromeda_2024', 'algo_hnsw_2018', 'contrasts_with', 1,
    '方法对照：怎样算分，怎样找候选',
    '对照双塔内积与用户–广告交互，以及通用向量近邻检索与面向业务条件的定制匹配。',
    '【怎样算分】比较预先编码用户和物品、用内积快速打分（通用双塔），以及在请求中做更细致的用户-广告交互（Andromeda）。后者为此必须引入 GPU 算子融合。
【怎样找候选】比较通用近似近邻索引（HNSW，只看通用向量空间距离）与 Andromeda 的定制匹配索引（原生支持业务硬性条件）。双塔和 HNSW 本可完美组合。
【适用条件】带同一组硬性定向过滤条件时，通用方案虽然开发快但可能在硬过滤下退化并损失召回质量；业务定制方案保住了延迟与召回，但增加了高昂的工程重构和维护成本。具体工作负载下谁更快、谁召回更好，需具体数据支撑。'
)
ON CONFLICT(id) DO UPDATE SET 
    problem_transition = excluded.problem_transition,
    narrative_md = excluded.narrative_md,
    edge_title = excluded.edge_title;

COMMIT;


UPDATE planets SET story_json = '{"title": "检索、记忆与智能体工程演进史：从经典排序与 RAG，到工具协议、长期记忆与多智能体", "guide": {"problem": "静态权重的大语言模型既不知道今天的实时事实，也无法独自操作外部软件与跨越会话记住用户偏好——如何给大脑接上“可检索外存、标准化双手、持久记忆与安全脚手架”？", "routes": "检索与工业推荐（BM25 / HNSW / RAG / Meta Andromeda）→ 核心行动与运行脚手架（ReAct / Harness / Codex App Server）→ 工具协议（MCP）→ 跨会话记忆与多智能体（MemGPT → LongMemEval → Sleep-time → Dreaming）", "start_hint": "已覆盖 10.01–10.03（含工业推荐系统主线）与 11.01–11.05 全部分支共 13 个 V1.0 节点与 3 个实时实验室。"}, "lead": "母问题：如果说前几颗行星造出了一颗知识渊博却被关在“静态权重房间”里的大脑，那么「检索、记忆与智能体工程」要解决的正是如何为这颗大脑接上外部图书馆（检索）、可验证的双手（工具协议）、跨时间的笔记本（长期记忆），以及确保它既不胡乱删库也不被垃圾信息撑爆的安全脚手架（Harness）。", "chapters": [{"id": "ch1_ir_hybrid_rag", "refs": [{"title": "Robertson et al. (1994, TREC-3) Okapi BM25", "url": "https://www.microsoft.com/en-us/research/publication/okapi-at-trec-3/"}, {"title": "Malkov & Yashunin (2016/2020) HNSW", "url": "https://arxiv.org/abs/1603.09320"}, {"title": "Lewis et al. (2020, NeurIPS) RAG", "url": "https://arxiv.org/abs/2005.11401"}], "era": "第一章 · 从词法、向量检索到检索增强生成（1994—2020）", "title": "BM25 守住字面精确度，HNSW 打通毫秒语义索引，RAG 接上非参数记忆", "paragraphs": ["信息检索的两条底层支柱各有所长：1994 年 TREC-3 定型的 Okapi BM25 用词频饱和参数 k₁（默认 1.2）和长度归一化参数 b（默认 0.75）解决了堆词作弊与长文档占优问题，至今仍是精准查找专有名词和报错码的利器；而 2016/2020 年 Malkov 与 Yashunin 提出的 HNSW 则像“跳表式高速公路”，以 O(log N) 复杂度在百万至亿级高维向量中实现 95%+ 召回的毫秒级语义检索，两者通过 RRF 倒数排名融合组成了现代混合检索。", "2020 年 Lewis 等人提出 RAG，正式把“参数化生成模型（BART）”与“非参数外挂向量索引（Wikipedia DPR）”合二为一，在 Natural Questions 等三项开放域问答上刷新 SOTA。自此，大模型无需重新训练即可热更新知识，并能依托分块（Chunking）、GraphRAG 与引文核查大幅压低事实幻觉。"], "math_key": "rag_bm25_score", "lab_type": "rag_bm25_sat_lab", "turn_changed": "这一阶段解决了什么：打破了大模型静态训练截止日期与闭卷幻觉限制，建起可实时更新、可引文溯源的外挂知识底座。", "turn_unsolved": "还有什么问题留给下一章：只会“先检索一次再回答”的静态流水线应对不了多步探索与软件操作，大模型怎样才能根据环境反馈动态行动？", "audit_note": "【史实与边界审计】严格对齐 BM25 默认参数 k₁=1.2, b=0.75、HNSW 复杂度与 RAG 三项开放域问答基准。", "linked_nodes": [{"id": "algo_bm25_1994", "name": "Okapi BM25 检索"}, {"id": "algo_hnsw_2018", "name": "HNSW 向量索引"}, {"id": "model_rag_2020", "name": "RAG 检索增强生成"}]}, {"id": "ch1b_industrial_recsys", "refs": [{"title": "Meta Engineering (2024-12-02) Meta Andromeda: Next-gen personalization retrieval engine", "url": "https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-retrieval-system/"}, {"title": "Meta Engineering (2026-10-28) Meta Andromeda GPU Kernel & System Co-Design Update", "url": "https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/"}], "era": "第一章（续） · 工业级个性化推荐与大规模候选检索（2016—2026）", "title": "从双塔召回—精排漏斗到 Meta Andromeda：百万级候选池下的软硬件协同检索重构", "paragraphs": ["传统检索（BM25 / HNSW）解决的是“用户主动输入明确查询词”的文档匹配，而现代信息流与广告推荐面临的是更严苛的实时漏斗：必须在数十毫秒内从千万乃至数亿候选中筛选出最契合用户实时兴趣的几十条结果，通常拆分为“多路召回（Retrieval）→ 粗排（Pre-ranking）→ 精排（Ranking）→ 重排（Re-ranking）”四级漏斗。", "随着生成式广告创意与自动化投放使候选广告库激增几个数量级，2024 年 12 月 Meta 工程团队发布 **Andromeda** 新一代个性化检索系统（2026 年另引入检索 MoE 与 GPU 融合内核）：不再把“模型结构”与“底层 GPU 硬件”分开设计，而是将深度序列交互特征压缩进轻量级分层索引、结合 Grace Hopper 架构高带宽互联与定制 CUDA 融合算子，使召回阶段就能运行过去只有精排才跑得动的高容量深度网络。"], "math_key": "rag_hnsw_level", "turn_changed": "这一阶段解决了什么：打通了“用户实时反馈 → 海量候选召回 → 深度排序 → 线上延迟约束”的工业推荐主干，并把检索与 GPU 算子融合连成一体。", "turn_unsolved": "工程代价与边界：深度召回检索对专用 GPU 集群内存带宽与定制内核高度敏感，中小团队若无亿级候选规模应优先使用成熟的双塔向量召回 + 轻量排序漏斗。", "audit_note": "【史实与边界审计】严格区分 Meta Andromeda 的系统算力效率与召回能力工程实测（engineering.fb.com）与不同业务线最终转化率波动。", "linked_nodes": [{"id": "sys_recsys_andromeda_2024", "name": "工业推荐与 Meta Andromeda"}], "cross_planet_links": [{"planet_id": "p9_infra_eval_gov", "id": "sys_flashattention_2022", "name": "FlashAttention IO 感知算子融合"}]}, {"id": "ch2_agent_react_harness", "refs": [{"title": "Yao et al. (2022/2023, ICLR) ReAct", "url": "https://arxiv.org/abs/2210.03629"}, {"title": "Anthropic (2024-12) Building Effective Agents", "url": "https://www.anthropic.com/engineering/building-effective-agents"}, {"title": "OpenAI (2026-02-04) Unlocking the Codex harness: how we built the App Server", "url": "https://openai.com/index/unlocking-the-codex-harness/"}], "era": "第二章 · 从 ReAct 行动循环到 Agent Harness 运行脚手架（2022—2024）", "title": "Thought-Action-Observation 点燃自主循环，Harness 兜住上下文与安全下限", "paragraphs": ["2022 年 Yao 等人提出的 ReAct 让语言模型在同一条生成轨迹里交替输出内部思考（Thought）与外部动作（Action），并把环境返回的真实观察（Observation）写回上下文校准下一步推理——在 ALFWorld 与 WebShop 上成功率分别绝对提升 34% 与 10%，有效遏制了纯思维链的事实幻觉。", "但生产实践很快证明：裸跑 ReAct 极易在工具报错时陷入死循环，或被几十 KB 网页返回撑爆上下文（例如 32K 窗口在未裁剪的 6,000-Token 工具返回下不到 4 轮就爆仓）。因此现代智能体必须在外部套上确定的 Agent Harness：负责上下文预算裁剪（11.02.01）、容器沙盒隔离与不可逆写操作确认门控（11.02.02），以及指数退避重试与死循环熔断（11.02.03）。", "2026 年 2 月，OpenAI 工程团队公开了 **Codex App Server** 架构：将智能体循环封装为基于双向 JSON-RPC 的常驻运行时服务端，抽象出 `Thread`（跨会话线程）、`Turn`（单轮用户请求周期）与 `Item`（原子输入/推理/工具执行/文件变更项）三层状态原语，并自带审批门控（Approval）与差异流式推送，使同一套 Harness 引擎得以无缝接入 CLI 终端、VS Code / JetBrains 插件与独立桌面应用（实际开发者效率收益仍须结合 METR 等独立现场试验综合判断）。"], "math_key": "agent_ctx_budget", "lab_type": "agent_ctx_budget_lab", "turn_changed": "这一阶段解决了什么：确立了智能体的自主闭环推理机制，并用工程脚手架把不可预测的 LLM 循环变成安全可控的生产系统。", "turn_unsolved": "还有什么问题留给下一章：每个 Agent 都要为几十个外部软件重造专有插件胶水代码，工具生态如何标准化互联？", "audit_note": "【史实与边界审计】对齐 ReAct ALFWorld (+34%) / WebShop (+10%) 实测；明确 Harness 权限分级与防提示注入隔离边界。", "linked_nodes": [{"id": "paradigm_react_2022", "name": "ReAct 推理行动循环"}, {"id": "arch_agent_harness_2024", "name": "Agent Harness 脚手架"}, {"id": "sys_codex_app_server_2026", "name": "Codex App Server 运行时"}]}, {"id": "ch3_agent_mcp_protocol", "refs": [{"title": "Anthropic (2024) Model Context Protocol", "url": "https://www.anthropic.com/news/model-context-protocol"}, {"title": "MCP Specification (2025-06-18)", "url": "https://modelcontextprotocol.io/specification/2025-06-18"}], "era": "第三章 · 开放工具协议生态（2024）", "title": "MCP 用 JSON-RPC 2.0 打造“AI 的 USB-C 接口”，终结 M×N 插件适配地狱", "paragraphs": ["在标准化出现前，M 个 AI 客户端对接 N 个外部数据源需要编写 M×N 套私有插件。2024 年 11 月 Anthropic 开源发布 Model Context Protocol（MCP），基于 JSON-RPC 2.0 统一定义 Tools、Resources 与 Prompts 三大原语，让外部工具只需开发一次 MCP Server 即可被所有兼容宿主即插即用，将全生态集成复杂度从 M×N 降至 M+N。", "同时工程实践也揭示了协议与上下文预算的联动关系：当挂载上百个 MCP 工具时，全量 Schema 会瞬间烧掉数万 Token，因此生产系统常将 MCP 与动态工具发现（Tool Search）或 Agent Skills（11.03.03）按需加载结合使用。"], "math_key": "agent_mcp_scale", "turn_changed": "这一阶段解决了什么：建立了 AI 智能体连接外部世界工具与数据的开放通用通信标准。", "turn_unsolved": "还有什么问题留给下一章：面对跨天跨周的长期协作与十几份超长文档，单智能体的固定对话窗口依然不够用，记忆和并发协作如何破局？", "audit_note": "【史实与边界审计】明确区分模型侧 Function Calling 能力与宿主-工具间通信协议 MCP；警示全量工具 Schema 膨胀问题。", "linked_nodes": [{"id": "proto_mcp_2024", "name": "MCP 开放工具协议"}]}, {"id": "ch4_agent_memory_multi", "refs": [{"title": "Packer et al. (2023) MemGPT", "url": "https://arxiv.org/abs/2310.08560"}, {"title": "Wu et al. (2024 / ICLR 2025) LongMemEval", "url": "https://arxiv.org/abs/2410.10813"}, {"title": "Lin et al. (2025) Sleep-time Compute", "url": "https://arxiv.org/abs/2504.13171"}, {"title": "Anthropic Engineering (2026-11-06), The components of agent memory", "url": "https://www.anthropic.com/research/components-of-agent-memory"}, {"title": "Claude Platform Docs: Auto-Memory & Dreams", "url": "https://platform.claude.com/docs/en/managed-agents/dreams"}], "era": "第四章 · 跨会话记忆演化（2023—2026）与多智能体并发协作", "title": "从 MemGPT 分层分页到 LongMemEval、Sleep-time Compute 与 Dreaming 记忆纠错", "paragraphs": ["跨会话记忆的核心考题可以用同一个日常场景贯穿检验：<strong>“用户上个月说报告用中文，今天改成日文；系统下次怎样用对新偏好，又怎样准确回答‘上个月用的是什么语言’？”</strong> 沿这条技术线看，2023 年 MemGPT 借鉴操作系统虚拟内存分页（RAM ↔ Disk），把上下文划分为主存核心记忆与外部持久库，解决了“窗口放不下全部历史时怎样保存和调回信息”的基础存算问题（11.04.01–11.04.02）。", "但“能存下来、能搜出来”并不等于“能用对”。2024 年预印本、2025 年会议版 <strong>LongMemEval</strong> 系统拆解了长程对话记忆的五项核心能力——<strong>信息提取、跨会话推理、时间推理、知识更新与拒答</strong>：当“上个月用中文”和“今天改用日文”同时存在时，仅靠语义相似度检索往往会把两条旧话一起召回，导致偏好覆盖失败或时间线混淆。", "为了在交互前就理清多轮矛盾并降低在线推理负担，2025 年 <strong>Sleep-time Compute</strong> 研究提出利用两次用户交互之间的空闲算力预先整理、索引与重构已有上下文（将研究任务条件与专门的记忆纠错评测分开度量）；2026 年 <strong>Anthropic Dreaming</strong> 工程实践进一步展示了后台离线回看原始会话日志、对比既有笔记、合并冲突条目与纠正过时/错误记忆的整理流程（11.04.03）。2026 年 5 月 6 日是 Dreams 研究预览的发布日期；11 月 6 日的工程报告展示了《宝可梦》的纠错实验：Claude 的记忆笔记写错了宝可梦中心相对月见山的方位。Dreaming 回查原始会话轨迹，发现错误并重写笔记。订正后的轨迹于第 1,935 个动作抵达华蓝市；原始错误笔记和无笔记的两条对照轨迹在 3,000 个动作内均未抵达。本章的周报语言示例是教学推演。与此同时，面对多源长文档并发调研，Orchestrator-Worker 多智能体编排（11.05）通过隔离上下文子智能体并发处理并汇总带来源结论，进一步压低主控负载。"], "math_key": "agent_multi_speedup", "lab_type": "agent_memory_timeline_lab", "turn_changed": "这一阶段解决了什么：把跨会话记忆从“简单存盘与相似度检索（MemGPT）”，推进到“五维时间/更新基准评测（LongMemEval）+ 交互间离线预计算（Sleep-time Compute）+ 回溯原文纠错整理（Dreaming 2026）”。", "turn_unsolved": "后续延伸方向：当具备记忆与工具调用能力的智能体离开屏幕、进入真实物理三维世界操控机械臂与移动底盘时，会遇到怎样的物理实时性与安全挑战？这将在下一颗「机器人与具身智能」行星展开。", "audit_note": "【史实与三层证据隔离】明确区分：① 网页四阶段交互模拟（教学演示）；② Anthropic 工程与文档公开的后台会话日志回溯整理机制（实际实现）；③ 跨多领域长期线上普遍效果（仍需独立长周期基准持续验证）。", "linked_nodes": [{"id": "arch_memgpt_2023", "name": "MemGPT 分层记忆 (2023)"}, {"id": "eval_longmemeval_2025", "name": "LongMemEval 五维记忆评测 (2025)"}, {"id": "algo_sleeptime_compute_2025", "name": "Sleep-time Compute 离线预计算 (2025)"}, {"id": "sys_dreaming_memory_2026", "name": "Dreaming 记忆整理与纠错 (2026)"}, {"id": "arch_multi_agent_2024", "name": "多智能体编排"}]}, {"id": "ch_andromeda_evolution", "era": "工业推荐与检索：单次请求的演化（2024—2026）", "title": "当可投放广告越来越多，Meta 怎样在严格的延迟约束下，为更多候选做更细致的召回打分？", "paragraphs": ["【1. 跟着一条广告请求走】一条广告请求进入召回层后，首先按投放条件确定哪些广告有资格参与，接着给候选打分、取出 Top-K，最终交给下游排序。读者先知道 Andromeda 负责管到这最后一步。", "【2. 2024 年：怎样让召回能用更细致的模型】候选池大、响应时间紧，模型无法对所有候选做同等复杂的计算。分层索引缩小需要深入检查的范围，联合训练对齐模型与索引分布。利用 GPU 本地特征存储和模型内部算子融合，支撑细致评分。[查证卡：模型推理 QPS 提升超过 3 倍]", "【3. 2026 年：怎样让更细致的打分跑得动】检索 MoE 让一条广告调用相关的用户专家。融合打分减少了 GPU 内部中间结果的写回和重读，进一步提升了打分速度。[查证卡：门控内核吞吐提升 5.3 倍]", "【4. 为什么打分快了，整条召回流水线还需要改】当打分吞吐继续提高，跨主机搬运庞大的候选列表占满了网络。把匹配、打分和 Top-K 放到同一台 GPU 服务器后，大量中间候选留在本机。这带来了一项明确的工程代价：团队必须重做 GPU 索引，以支持复杂的广告定向条件和实时更新能力。", "【5. 最后是哪一层变快，结果怎样验证】同机部署消除了网络瓶颈，使得整条流水线吞吐实现跃升。[查证卡：每秒处理超过 10 亿条广告] 这最终反映在了业务结果上。[查证卡：Facebook 转化增加 2.4%] 但对于 P99 尾延迟，仍需具体绝对数值验证。[查证卡：召回流水线 P99 延迟]"], "linked_nodes": [{"id": "sys_recsys_andromeda_2024", "name": "Meta Andromeda 2024 版"}, {"id": "sys_recsys_andromeda_2026", "name": "Meta Andromeda 2026 版"}]}]}' WHERE id = 'p7_agent_rag';
