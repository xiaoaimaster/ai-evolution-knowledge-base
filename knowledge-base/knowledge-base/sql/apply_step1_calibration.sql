-- 第一步：六组证据校准与 7 条前沿观测重构（幂等且严格满足外键约束）
BEGIN IMMEDIATE;
PRAGMA defer_foreign_keys = ON;

INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_meta_andromeda_2026', 'literature', 'Meta Engineering (2026-10-28) Meta Andromeda: Powering the Next Generation of Ads Retrieval Through Model-System Co-Design', 2026, '2026-10', '10.01', 'https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/', 'Meta Engineering (2026-10-28). Meta Andromeda: Powering the Next Generation of Ads Retrieval Through Model-System Co-Design.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;
INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_ha_2018_world_models', 'literature', 'Ha & Schmidhuber (2018) Recurrent World Models Facilitate Policy Evolution', 2018, '2018-03', '12.03', 'https://arxiv.org/abs/1803.10122', 'Ha, D., & Schmidhuber, J. (2018). World Models. NeurIPS 2018 / arXiv:1803.10122.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;
INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_hafner_2019_dreamerv1', 'literature', 'Hafner et al. (2019/2020, ICLR) Dream to Control: Learning Behaviors by Latent Imagination (Dreamer)', 2019, '2019-12', '12.03', 'https://arxiv.org/abs/1912.01603', 'Hafner, D., Lillicrap, T., Ba, J., & Norouzi, M. (2020). Dream to Control: Learning Behaviors by Latent Imagination. ICLR 2020.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;
INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_anthropic_dreaming_preview_2026', 'literature', 'Anthropic Claude Release Notes (2026-05-06) Auto-Memory & Dreams Research Preview', 2026, '2026-05-06', '11.04.03', 'https://platform.claude.com/docs/en/release-notes/overview', 'Anthropic (2026-05-06). Claude Release Notes & Managed Agents Auto-Memory Dreams Research Preview.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;
INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_anthropic_dreaming_report_2026', 'literature', 'Anthropic Engineering (2026-11-06) Transcript Consolidation & Memory Correction Report', 2026, '2026-11-06', '11.04.03', 'https://platform.claude.com/docs/en/managed-agents/dreams', 'Anthropic Engineering (2026-11-06). Background Memory Consolidation (Dreams) Engineering Report.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;
INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_metr_field_2025', 'literature', 'METR (2025-07-10) Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity', 2025, '2025-07-10', '15.01.03', 'https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/', 'Becker, J., Rush, N., Barnes, E., & Rein, D. (2025-07-10). Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity. METR.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;
INSERT INTO entities (id, entity_type, name, year_start, display_date, primary_domain_code, source_url, citation_text, maturity_stage)
VALUES ('lit_metr_frontier_2026', 'literature', 'METR (2026-11-20) AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure', 2026, '2026-11', '15.01.03', 'https://metr.org/blog/2026-11-20-q4-2026-capability-update/', 'METR (2026-11-20). AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure.', 'historical')
ON CONFLICT(id) DO UPDATE SET name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date, source_url=excluded.source_url, citation_text=excluded.citation_text;

UPDATE entities
SET name = 'Meta Andromeda 个性化检索引擎 (2024 首发)',
    year_start = 2024,
    display_date = '2024-12',
    updated_at = datetime('now')
WHERE id = 'sys_recsys_andromeda_2024';

INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'sys_recsys_andromeda_2026', 'system_tool', 'Meta Andromeda 算子融合与吞吐升级 (2026 更新)',
    '["Andromeda 2026"]', 2026, '2026-10', '10.01',
    '2024 年首发 Andromeda 将深度序列交互引入召回层后，超大规模在线推理面临高带宽显存（HBM）读写频繁与算子调度碎片化导致的单位查询算力成本瓶颈。',
    '引入检索混合专家架构（Retrieval MoE），结合用户专家塔、带服务上下文的候选编码与基于注意力的门控。同时把模型和系统操作融合到 GPU 内核，减少中间张量在 HBM 中的搬运。',
    '{"what_it_is": "它是 Meta 2026 年在 Andromeda 个性化检索栈上实施的**检索模型架构与 GPU 执行层的联合更新**（区别于 2024 年 12 月首发系统）。", "what_it_does": "利用检索 MoE 按候选选择相关用户专家，并用融合内核减少中间数据搬运，提高大规模广告召回的推理效率。", "block2": {"core_question": "2026 年工程更新改了 Andromeda 的哪一层？它与 2024 年首发版本和 FlashAttention 的对比口径分别是什么？", "symbol_table": [["2024 首发层", "从浅层双塔召回升级为 Grace Hopper 协同的深度序列交互索引", "解决生成式广告带来的候选集规模与特征交互瓶颈"], ["2026 更新层", "检索 MoE、推理内核算子融合（Kernel Fusion）与 HBM 访存优化", "解决高并发线上服务中的单位 GPU 检索吞吐与尾延迟成本"], ["与 FlashAttention 对照", "两者均做硬件 IO 感知融合，但服务于不同工作负载", "FlashAttention 针对序列自注意力，Andromeda 针对广告候选交叉检索"]], "worked_problem": {"problem_title": "两代系统口径对照：2024 索引与硬件协同，2026 检索 MoE 与融合内核", "given_data": ["2024-12 首发报告：引入深度序列检索架构与分级索引，对比传统双塔召回基线提升召回精度与广告转化收益", "2026-10 工程更新：使用检索 MoE，在 GPU 端合并模型和系统操作，降低中间张量的 HBM 访存开销"], "steps": ["第一步（隔离首发架构红利）：2024 版解决的是“能否在几十毫秒内对海量候选运行高容量深度交互模型”。", "第二步（核对 2026 联合改进）：分别看检索 MoE 节省的推理计算和融合内核减少的数据搬运，再对照报告的整套系统吞吐。", "第三步（核对外部对照边界）：与 FlashAttention 保持 contrasts_with（路线对照）关系，避免在无直接源码披露时误标为包含集成。"], "verification": ["两代记录已分别挂接各自发布日期、来源链接与评测边界，避免混用同一条 2024 URL。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【模型与执行层联合设计】2026 更新同时改变检索架构、算子融合和 GPU 数据流。", "engineering_rule": "【工程经验】比较 2026 年的收益时，要分别看模型计算量、具体内核吞吐和整套生产系统吞吐。", "measured_bound": "【厂商工程报告口径（Meta Engineering, 2026-10）】Meta 报告生产系统每秒筛选逾十亿条广告，约为 2024 系统的 100 倍。这是整套系统的生产吞吐口径。"}, "evidence_audits": [{"title": "工程更新审计：Meta Engineering（2026-10）Andromeda 算子融合与吞吐升级", "dataset_task": "【① 任务】十亿级用户与千万级广告候选的实时个性化召回推理。", "baseline": "【② 比较对象】生产吞吐与 2024 Andromeda 系统比较；单芯片模型推理是独立口径。", "result": "【③ 披露结果】生产系统每秒筛选逾十亿条广告，约为 2024 系统的 100 倍；出处为报告开头的生产结果摘要。", "env": "【④ 形式】厂商工程更新报告（company_release）。", "limitation": "【⑤ 局限】未开源完整生产权重与全量线上指标明细，商业结果受广告投放环境影响。"}]}, "verified": true}',
    '高度依赖特定 GPU 硬件微架构定制内核，跨代硬件迁移需重新调优融合算子。',
    'production', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, display_date=excluded.display_date, problem_origin=excluded.problem_origin,
    core_mechanism=excluded.core_mechanism, worked_example_json=excluded.worked_example_json,
    known_bottlenecks=excluded.known_bottlenecks;

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES
('rel_andromeda_2024_to_2026', 'sys_recsys_andromeda_2024', 'sys_recsys_andromeda_2026', 'improves', 1,
 'Andromeda 两代演进：分层检索 (2024) 与检索 MoE、融合内核 (2026)',
 '2024 年首发用软硬件协同索引解决双塔召回表达瓶颈；2026 年更新引入检索 MoE，并重构融合内核和 GPU 数据流，减少中间张量的 HBM 访存开销。',
 '两份报告分别对应架构层升级与推理执行层优化，拆分为独立节点后可分别核对各自的性能比较基线。'),
('rel_prop_andromeda_2026', 'sys_recsys_andromeda_2026', 'lit_meta_andromeda_2026', 'proposed_in', 0, NULL, NULL, NULL);


UPDATE entities
SET problem_origin = '在复杂序列决策中，行为克隆（BC）仅在专家示范状态分布上训练监督策略；一旦执行期出现微小预测偏差（概率 ε），策略便偏离专家轨迹进入未训练状态，在 T 步内累积误差上界呈平方级膨胀（Ross et al., 2011 定理 2.1 在有界单步损失与无悔在线学习假设下给出 BC 最坏 O(εT²) 与 DAgger 线性 O(εT) 误差界，该界属有条件理论分析而非直接实测值）。',
    core_mechanism = '采用**数据集聚合（DAgger）**在线迭代纠偏：① 初始用专家轨迹训练策略 π₁；② 让当前策略 π_i 亲自在环境中执行并收集自身访问的状态轨迹；③ 由专家对这些实际访问状态标注动作并聚合进总训练集迭代更新 π_{i+1}。**原论文第 5 节实测任务**涵盖三类环境：Super Tux Kart 3D 赛车（图 2 以**每圈掉落赛道次数 / Falls per lap** 对比 BC、SMILe 与 DAgger）、Super Mario Bros 平台跳跃与手写识别（OCR）；网页交互滑块仅作公式量级的**教学模拟**。',
    updated_at = datetime('now')
WHERE id = 'algo_imitation_dagger_2011';

INSERT OR IGNORE INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES (
    'algo_imitation_dagger_2011', 'lit_ross_2011_dagger',
    'Super Tux Kart 3D 赛车（Ross et al., 2011 第 5 节图 2）',
    '每圈掉落赛道次数 (Average Falls per Lap，越低越好)',
    '纯行为克隆 (Supervised / BC，同等迭代采样量)',
    '约 3.5+ 次/圈（随测试圈数偏离赛道频繁掉落）',
    '约 0.5–1.0 次/圈（经多轮聚合纠偏后稳定完赛）',
    '原论文第 5.1 节模拟赛车环境在线专家查询迭代',
    'simulation',
    '原论文第 5 节同步报告了 Super Mario Bros 与手写识别（OCR）实测；网页中的 O(εT²) vs O(εT) 滑块属于理论界教学模拟，非论文实测曲线。'
);


INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'model_world_models_2018', 'algorithm_method', 'World Models 潜空间梦境控制 (2018)', '[]', 2018, '2018-03', '12.03',
    '高维像素环境下直接演化或训练策略参数过多、真机试错成本极高。', '用 VAE 压缩视觉画面、MDN-RNN 学习潜空间状态转移，并让极简线性控制器完全在学到的“梦境”环境中通过进化策略训练。', '{"what_it_is": "它是 Ha & Schmidhuber (2018) 提出的**隐空间世界模型框架（World Models）**，先用无监督方式压缩视觉并学习环境动力学，再在“梦境”模拟器中演化控制器。", "what_it_does": "通过 V（变分自编码器 VAE 提取 32 维潜向量 z_t）+ M（MDN-RNN 混合密度循环网络预测下一潜状态分布）+ C（极简线性控制器，仅约 867 个参数）三模块解耦视觉表征、时间动力学与策略搜索。", "block2": {"core_question": "World Models (2018) 怎样区分“在想象中训练策略”与“执行时用模型规划”，以及为什么生成逼真画面和辅助控制需要不同评测？", "symbol_table": [["V (VAE 编码器)", "将 64×64×3 图像压缩为低维潜向量 z_t", "去除像素冗余，使动力学模型不必直接预测高维像素"], ["M (MDN-RNN)", "预测 p(z_{t+1} | z_t, a_t, h_t)", "捕捉环境的随机性与时间演化"], ["C (线性控制器)", "a_t = W_c [z_t, h_t] + b_c", "仅数百个参数，用 CMA-ES 进化策略在 M 内部完全“做梦”训练"]], "worked_problem": {"problem_title": "机制辨析：用想象轨迹训练策略 vs 执行时模型规划（MPC）及评测口径差异", "given_data": ["World Models (2018) CarRacing-v0 任务：在 MDN-RNN 想象环境中训练控制器，再迁移回真实环境测试", "Doom Take Cover 任务：完全在生成的梦境环境中训练后零样本迁移回真实环境"], "steps": ["第一步（区分训练期想象 vs 执行期规划）：World Models 与 Dreamer 系列均在训练期利用世界模型生成想象轨迹更新策略，推理执行时直接前向运行策略网络（快、毫秒级）；而 MPC/PlaNet 则在每一步执行时用模型展开多条候选动作序列搜索最优解。", "第二步（区分画面逼真度 vs 控制可用性）：视频生成模型追求像素级 PSNR/FVD，但即便像素略模糊，只要潜状态准确保留了赛道曲率、障碍位置与奖励信号，控制策略就能学会高分动作；反之若生成画面极逼真却忽略物理碰撞因果，策略在真机上仍会失败。"], "verification": ["CarRacing-v0 实测平均得分 906 ± 21（达到该基准 900 分求解线），验证了纯隐空间想象训练的可行性。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【简单环境潜空间有效 vs 模型利用风险】当环境视觉复杂度高但底层状态低维（如赛车/VizDoom）时效果显著；若控制器过度利用世界模型预测误差（Dreaming Exploitation），会出现“梦里高分、现实撞墙”。", "engineering_rule": "【工程经验】用世界模型训练策略时必须保留一定温度噪声或正则约束，防止策略钻动力学模型的漏洞。", "measured_bound": "【原论文实测（Ha & Schmidhuber, 2018, 表 1 & 表 2）】CarRacing-v0 得分 906 ± 21（对比 A3C 652 ± 10）；VizDoom Take Cover 生存 1092 ± 556 步（超越 750 步求解线）。"}, "evidence_audits": [{"title": "论文实测审计：Ha & Schmidhuber（2018）World Models", "dataset_task": "【① 任务】OpenAI Gym CarRacing-v0 与 VizDoom Take Cover。", "baseline": "【② 基线】对比 Gym 榜单方法与标准无模型 A3C。", "result": "【③ 结果】CarRacing-v0 达到 906 ± 21 分，首次以纯梦境训练策略突破该环境 900 分求解标准。", "env": "【④ 形式】2D/伪3D 仿真控制环境。", "limitation": "【⑤ 局限】依赖随机探索先收集足够覆盖状态空间的数据来训练 V 与 M，复杂三维开放世界下单靠随机数据无法覆盖有效状态。"}]}, "verified": true}', '依赖早期随机策略收集数据覆盖状态空间，且演化搜索仅适用于低维线性控制器。',
    'canonical', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date,
    problem_origin=excluded.problem_origin, core_mechanism=excluded.core_mechanism,
    worked_example_json=excluded.worked_example_json, known_bottlenecks=excluded.known_bottlenecks;

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES ('rel_prop_model_world_models_2018', 'model_world_models_2018', 'lit_ha_2018_world_models', 'proposed_in', 0, NULL, NULL, NULL);


INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'algo_dreamer_v1_2019', 'algorithm_method', 'Dreamer v1 潜空间价值梯度策略学习 (2019)', '[]', 2019, '2019-12', '12.03',
    'World Models 仅能用黑盒进化优化极小控制器，而 PlaNet 在每步执行时用模型规划（MPC）耗时高且受限于有限搜索视野。', '构建循环状态空间模型（RSSM），在潜空间想象轨迹中沿可微动力学直接反向传播价值函数梯度训练深度 Actor-Critic 策略，推理时无需在线搜索。', '{"what_it_is": "它是 Hafner 等人（2019/2020, ICLR）提出的**初代 Dreamer 算法**，首次在潜空间世界模型中直接通过解析价值梯度（Analytic Gradients）端到端训练 Actor-Critic 策略。", "what_it_does": "用循环状态空间模型（RSSM）同时保留确定性记忆与随机隐状态，在想象轨迹上展开 H=15 步，利用可微动力学直接把价值函数梯度反传给策略网络。", "block2": {"core_question": "初代 Dreamer 相比 PlaNet 规划和 World Models 进化搜索改进了什么？", "symbol_table": [["RSSM 动力学", "确定性路径 h_t + 随机状态 s_t", "既能长期记住遮挡物体，又能表达环境随机性"], ["Actor-Critic 梯度回传", "沿想象轨迹直接对策略参数求导", "摆脱 CMA-ES 仅能优化数百个参数的限制，可训练深度神经网络策略"]], "worked_problem": {"problem_title": "从搜索规划到可微策略学习：Dreamer v1 在 DeepMind Control Suite 上的数据效率", "given_data": ["评测环境：DeepMind Control Suite 20 个连续视觉控制任务（像素输入）", "样本预算：5×10⁶ 环境步（对比 D4PG / A3C 10⁸ 环境步）"], "steps": ["第一步（对比执行期规划 PlaNet）：PlaNet 在每一步推理时都要用 CEM 迭代采样数百条动作序列，推理慢且短视；Dreamer v1 用价值函数估计视野之外的长期回报，推理只需一次前向传播。", "第二步（对比样本效率）：仅用 5M 环境步即在 20 个视觉控制任务上达到平均 823 分，超越训练 100M 步的 D4PG（786 分）。"], "verification": ["该实验直接证明了在学习到的潜空间动力学中传播解析价值梯度可大幅提升视觉控制样本效率。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【连续控制高样本效率 vs 离散/跨尺度调参敏感】初代 Dreamer 在连续视觉控制上表现优异，但在离散动作（Atari）或奖励尺度差异极大的任务上仍需针对性调整 KL 平衡与奖励缩放。", "engineering_rule": "【工程经验】价值函数估计解决了有限想象步长（如 15 步）的短视问题。", "measured_bound": "【原论文实测（Hafner et al., ICLR 2020, 图 3 & 表 1）】DeepMind Control Suite 20 项任务 5M 步平均得分 823（PlaNet 332，A3C 100M 步 265）。"}, "evidence_audits": [{"title": "论文实测审计：Hafner et al.（ICLR 2020）Dreamer v1", "dataset_task": "【① 任务】DeepMind Control Suite 20 个像素输入连续控制任务。", "baseline": "【② 基线】PlaNet（执行期 CEM 规划）、D4PG（100M 步无模型）、A3C。", "result": "【③ 结果】5M 步平均得分 823，超越 20 倍环境交互量的 D4PG。", "env": "【④ 形式】连续物理仿真环境（纯图像输入）。", "limitation": "【⑤ 局限】尚未统一稀疏奖励长程探索（如 Minecraft 挖钻石）与多域固定超参数。"}]}, "verified": true}', '在离散动作或奖励量级跨度极大的任务上对 KL 平衡与奖励缩放敏感。',
    'canonical', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date,
    problem_origin=excluded.problem_origin, core_mechanism=excluded.core_mechanism,
    worked_example_json=excluded.worked_example_json, known_bottlenecks=excluded.known_bottlenecks;

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES ('rel_prop_algo_dreamer_v1_2019', 'algo_dreamer_v1_2019', 'lit_hafner_2019_dreamerv1', 'proposed_in', 0, NULL, NULL, NULL);


INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'algo_dreamerv3_2023', 'algorithm_method', 'DreamerV3 跨领域通用世界模型 (2023)', '[]', 2023, '2023-01', '12.03',
    '以往世界模型算法跨不同领域（离散/连续、稀疏/密集奖励）必须重新精调超参数，且在长程稀疏奖励任务中难以探索成功。', '结合 Symlog 对称对数变换、分位数回报归一化与自由比特正则，用同一套固定超参数横跨 150+ 任务，并在 Minecraft 中无人类示范从零挖出钻石。', '{"what_it_is": "它是 Hafner 等人（2023）提出的**跨领域通用世界模型算法 DreamerV3**，用一套固定超参数横跨 150+ 个连续、离散、视觉与向量控制任务。", "what_it_does": "引入 Symlog 对数对称变换统一不同量级的观测与奖励尺度、自由比特（Free Bits）与 KL 平衡稳定世界模型训练、百分位回报归一化统一策略梯度尺度，并在 Minecraft 中无人类示范从零学会挖钻石。", "block2": {"core_question": "DreamerV3 靠哪些归一化技术消除跨领域超参调优，并在 Minecraft 稀疏奖励任务上取得突破？", "symbol_table": [["Symlog 变换", "symlog(x) = sign(x) ln(|x| + 1)", "压缩跨数量级的观测与奖励值，防止梯度爆炸"], ["Return Normalization", "按回报 5%–95% 分位数缩放梯度", "使稀疏奖励与密集奖励共享同一套学习率与熵正则超参"], ["Minecraft 钻石任务", "纯图像与动作从零探索，无人类专家轨迹", "证明长程稀疏奖励下的世界模型规划与探索能力"]], "worked_problem": {"problem_title": "跨领域通用性核验：DreamerV3 在 8 个基准域（150+ 任务）与 Minecraft 中的实测表现", "given_data": ["固定单一超参数配置测试 Atari 100k、DMC Vision/Proprio、Crafter、Minecraft 等 8 个领域", "Minecraft Diamond Challenge：无人类示范、稀疏奖励、每回合长达 36,000 步"], "steps": ["第一步（核验固定超参跨任务表现）：在同一套超参数下，DreamerV3 在 Atari 100k、BSuite、Crafter 等多个领域超越此前针对单一领域精调的专用算法。", "第二步（核验稀疏奖励长程突破）：成为首个不依赖人类示范数据、在 Minecraft 中从零探索成功收集钻石的通用强化学习算法。"], "verification": ["明确区分：2018 World Models 验证潜空间梦境训练概念，2019 Dreamer v1 引入解析价值梯度，2023 DreamerV3 解决跨任务鲁棒性与稀疏长程探索。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【跨任务统一超参 vs 真机高频物理接触延迟】DreamerV3 在仿真基准上展现出极强通用性，但重型 RSSM 世界模型训练计算量高于轻量无模型算法。", "engineering_rule": "【工程经验】当任务跨度大、奖励尺度不统一时，优先采用 Symlog 预测与分位数回报归一化。", "measured_bound": "【原论文实测（Hafner et al., 2023, arXiv:2301.04104 图 1 & 图 4）】在 8 大领域 150+ 任务上使用完全相同的超参数取得领先性能，并在 Minecraft 100M 步内无需人类数据稳定挖出钻石。"}, "evidence_audits": [{"title": "论文实测审计：Hafner et al.（2023）DreamerV3", "dataset_task": "【① 任务】8 个控制领域共 150+ 项任务及 Minecraft 钻石收集任务。", "baseline": "【② 基线】IMPALA、Rainbow、MuZero、PPO 等各领域专用/通用基线。", "result": "【③ 结果】单一超参数配置全面超越各域专用调优基线，并在 Minecraft 零示范下达成钻石收集。", "env": "【④ 形式】多领域仿真基准（连续/离散/视觉/稀疏奖励）。", "limitation": "【⑤ 局限】世界模型训练步数与参数扩大时，单步训练耗时高于无模型 PPO。"}]}, "verified": true}', '重型世界模型拟合开销高于轻量无模型 PPO，复杂物理真机迁移仍需域随机化配合。',
    'canonical', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date,
    problem_origin=excluded.problem_origin, core_mechanism=excluded.core_mechanism,
    worked_example_json=excluded.worked_example_json, known_bottlenecks=excluded.known_bottlenecks;

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES ('rel_prop_algo_dreamerv3_2023', 'algo_dreamerv3_2023', 'lit_hafner_2023_dreamerv3', 'proposed_in', 0, NULL, NULL, NULL);


INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES
('rel_wm2018_to_dreamerv1', 'model_world_models_2018', 'algo_dreamer_v1_2019', 'evolves_to', 1,
 '从梦境进化搜索 (World Models 2018) 到潜空间价值梯度反传 (Dreamer v1 2019)',
 'World Models 验证了在学习到的隐空间模拟器中训练策略；Dreamer v1 引入 RSSM 与可微价值梯度回传，使深度神经网络策略也能高效训练。',
 '两代均在训练期使用想象轨迹更新策略，推理期直接前向执行策略，区别于执行期逐帧展开 MPC 规划的路线。'),
('rel_dreamerv1_to_dreamerv3', 'algo_dreamer_v1_2019', 'algo_dreamerv3_2023', 'improves', 1,
 '从连续控制样本效率 (Dreamer v1) 到跨 150+ 任务零调参通用化 (DreamerV3)',
 'DreamerV3 通过 Symlog 变换与分位数回报归一化消除跨任务超参敏感性，并在 Minecraft 稀疏奖励下无需人类示范完成钻石收集。',
 '三项工作各自对应独立年份、任务与可核实实验结果。');


INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'sys_dreaming_preview_2026_05', 'system_tool', 'Anthropic Dreams 自动记忆整理 (2026-05 研究预览)',
    '["Auto-Memory Dreams Preview"]', 2026, '2026-05-06', '11.04.03',
    '多轮长程智能体在跨会话运行中持续累积自动提取的记忆文件，缺乏原生后台整理机制导致笔记碎片化与结构膨胀。',
    'Anthropic 于 2026 年 5 月 6 日在发布日志与托管智能体文档中推出 Dreams 研究预览功能，允许系统在会话间隙自动整理记忆存储目录并合并重复条目。',
    '{"what_it_is": "它是 Anthropic 于 **2026 年 5 月 6 日**在 Claude 发布日志与产品文档中公开的**自动记忆整理（Auto-Memory / Dreams）研究预览功能**。", "what_it_does": "向托管智能体（Managed Agents）与支持的 Claude 会话提供后台周期性记忆整理能力，在用户离线或会话间隔自动归并跨会话笔记，明确界定功能开放范围与配置接口。", "block2": {"core_question": "2026-05-06 研究预览版文档能确认什么？它与网页上的“语言偏好教学模拟”有什么区别？", "symbol_table": [["发布日期", "2026-05-06（修订记录已清理此前缺乏依据的 2026-03-15）", "对齐 Claude 官方发布日志与 Managed Agents 文档"], ["可用范围", "托管智能体（Managed Agents）与开启自动记忆的会话工作区", "产品文档确认功能形态、配置参数与触发时机"], ["教学模拟边界", "网页“周报中文改日文”四阶段按钮属于机理教学模拟", "用于对比只存盘、相似度检索、时间索引与原文回查四种机制"]], "worked_problem": {"problem_title": "证据边界核验：产品文档发布预览 vs 工程实验报告 vs 网页教学模拟", "given_data": ["2026-05-06 发布日志与文档：公布 Auto-Memory Dreams 研究预览功能入口与隔离工作区存储规范", "2026-11-06 工程实验报告：披露后台回查原始会话日志（Transcripts）纠正误提取笔记的真实案例与实验观察"], "steps": ["第一步（区分功能上线与实验量化）：5 月 6 日产品文档确认的是“功能何时公开、以何种研究预览状态开放给哪些配置”。", "第二步（隔离教学模拟与真实案例）：网页长文中的语言偏好滑块/按钮为教学构造样例，真实回查纠错案例见 11 月 6 日工程实验节点。"], "verification": ["日期已严格校准至 2026-05-06 与 2026-11-06，消除无来源日期。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【产品文档适用边界】产品文档确认功能形态、权限边界与使用方式，不等同于跨领域长期记忆基准的独立统计测评。", "engineering_rule": "【工程经验】启用后台自动记忆整合时，应保留原始会话日志的只读审计快照，防止自动改写覆盖关键历史事实。", "measured_bound": "【产品文档口径（Anthropic Release Notes, 2026-05-06）】以研究预览形式向托管智能体工作流开放后台记忆整理能力。"}, "evidence_audits": [{"title": "产品文档审计：Anthropic（2026-05-06）Auto-Memory Dreams 研究预览", "dataset_task": "【① 对象】Claude Managed Agents 自动记忆整理功能规格与开放范围。", "baseline": "【② 对比】对比仅在会话内被动追加 Markdown 记忆笔记的传统方式。", "result": "【③ 披露结果】明确后台周期整理触发机制与隔离存储结构。", "env": "【④ 形式】官方发布日志与产品文档（product_docs / company_release）。", "limitation": "【⑤ 局限】产品文档未提供大规模对照实验指标，具体纠错实验结果见 2026-11-06 工程报告。"}]}, "verified": true}',
    '研究预览阶段主要界定产品功能接口与隔离存储边界，需结合后续 11 月工程实验评估复杂冲突纠错效果。',
    'frontier_probe', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, display_date=excluded.display_date, problem_origin=excluded.problem_origin,
    core_mechanism=excluded.core_mechanism, worked_example_json=excluded.worked_example_json;

UPDATE entities
SET name = 'Anthropic Dreaming 后台记忆整理与原文纠错 (2026-11 工程实验)',
    display_date = '2026-11-06',
    core_mechanism = '在 2026 年 11 月 6 日披露的工程实验报告中，系统在后台巡检时主动回看原始会话记录（Transcripts）并与现有结构化记忆笔记交叉核对：① 识别出早期提取时因局部语境误判写入的错误项目配置/偏好记录；② 依据原始对话上下文定位矛盾源头并覆写纠正过时条目；③ 与网页中的“周报语言偏好四阶段教学模拟”明确分离，工程报告聚焦真实代码库与任务会话中的记忆污染净化。',
    updated_at = datetime('now')
WHERE id = 'sys_dreaming_memory_2026';

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES
('rel_dreaming_preview_to_exp', 'sys_dreaming_preview_2026_05', 'sys_dreaming_memory_2026', 'evolves_to', 1,
 'Anthropic Dreaming：从 2026-05 研究预览到 2026-11 工程实验报告',
 '5 月 6 日产品文档开放后台整理预览接口；11 月 6 日工程实验报告进一步验证回查原始会话日志纠正记忆污染的实际效果与边界。',
 '两份材料分别代表产品文档功能披露与工程实验观测，已按原始日期拆分入库。'),
('rel_prop_dreaming_preview', 'sys_dreaming_preview_2026_05', 'lit_anthropic_dreaming_preview_2026', 'proposed_in', 0, NULL, NULL, NULL),
('rel_prop_dreaming_report', 'sys_dreaming_memory_2026', 'lit_anthropic_dreaming_report_2026', 'proposed_in', 0, NULL, NULL, NULL);


UPDATE entities
SET display_date = '2017-09',
    core_mechanism = '构建以 **Palette 特征存储（Feature Store）**为枢纽的端到端生产闭环（校准至 Uber 2017 年 9 月首发工程原文）：① 离线批处理（HDFS / Spark / Hive）计算长期统计特征（如餐厅**过去七天**平均备餐时长）；② 近实时流处理基于 **Kafka** 消息队列与 **Samza** 流计算引擎计算短期聚合特征（如**过去一小时**订单量与平均出餐延迟），双路写入 **Cassandra** 线上低延迟特征库保证训练与推理特征定义严格一致（注：Flink、Redis 等组件见于 Uber 后续演进版本及通用讲解用例，2017 原文以 Kafka + Samza + Cassandra 为主）；③ 在线预测服务加载 GBDT/深度学习模型返回预估，并在订单送达后回流真实标签用于质量监控与重训。',
    known_bottlenecks = '2017 年工程原文主要阐述架构设计、特征存储一致性与规模化落地，未公布跨全业务的端到端 P99 延迟对比基准表；重型流批一体平台维护成本较高。',
    updated_at = datetime('now')
WHERE id = 'sys_michelangelo_eta_2017';


INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'eval_metr_field_2025', 'dataset_eval', 'METR 开发者生产力随机对照现场实验 (2025)', '[]', 2025, '2025-07-10', '15.01.03',
    '基准测试高分无法直接证明人类工程师在日常复杂代码库中使用 AI 工具能获得真实端到端提速。', '在 16 名资深开源维护者的真实仓库中开展 246 项任务级随机对照现场实验（RCT），实测允许 AI 与禁止 AI 的完工耗时及主观感知偏差。', '{"what_it_is": "它是 METR 于 **2025 年 7 月 10 日**发布的**资深开源开发者生产力随机对照现场实验（RCT）**，回答“特定开发者在真实日常仓库中耗时怎样变化”。", "what_it_does": "招募 16 名有多年经验的开源核心开发者，在他们日常维护的真实大型代码库中随机分配 246 个真实任务（允许使用 AI 工具 vs 禁止使用 AI 工具），完整录屏并统计端到端完工耗时与主观预期偏差。", "block2": {"core_question": "为什么拥有多年经验的开发者在熟悉的大型仓库中使用 early-2025 AI 工具时，实测耗时反而比不用慢了 19%？", "symbol_table": [["受试人群与任务", "16 名资深开源维护者，246 个真实仓库 Issue/PR 任务", "平均在对应仓库有数年贡献经验，非零基础新手或孤立算法题"], ["测试工具版本", "early-2025 主流配置（Cursor Pro + Claude 3.5 / 3.7 Sonnet 等）", "代表 2025 年初实际可用的 IDE 辅助编码工具"], ["主观预期 vs 实测", "开发者主观估计 AI 帮自己提速了 20%，实测耗时反而增加 19%", "揭示“提示词编写 + 等待生成 + 审查/修复看似合理实则有偏差的代码”带来的隐性开销"]], "worked_problem": {"problem_title": "现场实验口径核验：METR 2025 RCT 实测耗时与感知偏差", "given_data": ["实验设计：任务级随机对照试验（Randomized Controlled Trial），每项任务在开启前随机决定是否允许 AI", "实测结果：允许 AI 组平均完成时间比不允许 AI 组长 19%（95% 置信区间显著慢于基线）"], "steps": ["第一步（界定适用人群与场景）：该结果针对“高度熟悉大型复杂代码库的资深维护者”在“early-2025 工具”下的真实工作流。", "第二步（拆解减速来源）：代码库上下文庞大、隐式规范多，开发者花在审查 AI 幻觉修改、调试边缘报错与重构提示词上的时间超过了手动编码节省的时间。", "第三步（区分能力上限测量）：该现场实验测的是“人机协作真实耗时”，不能直接等同于 2026 年自主智能体在无人干预基准上的能力上限（见 METR 2026 测量更新）。"], "verification": ["已与 2026 年前沿能力测量更新彻底分离，保留各自独立方法、样本与工具版本边界。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【特定人群与工具代际边界】结论严格限定于“高度熟悉自身大型仓库的资深开发者 + early-2025 工具”，不可无条件外推至新手开发者、绿地新项目或后续新一代推理模型。", "engineering_rule": "【工程经验】评估 AI 编程工具 ROI 时，不能仅依赖开发者主观问卷（受试者自身也误以为提速了 20%），必须度量端到端 PR 合并耗时与返工率。", "measured_bound": "【独立现场实验口径（METR, 2025-07-10, 16 名开发者 / 246 项任务）】允许 AI 组端到端完工耗时增加 +19%（p < 0.05），而受试者事前/事后主观估计均为提速 ~20%–24%。"}, "evidence_audits": [{"title": "现场实验审计：METR（2025-07-10）Early-2025 AI Developer Productivity RCT", "dataset_task": "【① 任务】16 名资深开源维护者在自身常用大型仓库中的 246 个真实开发任务。", "baseline": "【② 基线】同一批开发者在随机分配“禁止使用 AI 工具”条件下的真实完工耗时。", "result": "【③ 结果】允许 AI 组平均耗时增加 19%，且存在显著的“主观感知提速 vs 客观减速”落差。", "env": "【④ 形式】真实生产代码库随机对照现场试验（field_study）。", "limitation": "【⑤ 局限】样本集中于资深开源维护者与 2025 年初工具版本，随模型与 Agent Harness 演进需持续复测。"}]}, "verified": true}', '样本限定为高度熟悉自身大型仓库的资深维护者与 early-2025 工具版本。',
    'canonical', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date,
    problem_origin=excluded.problem_origin, core_mechanism=excluded.core_mechanism,
    worked_example_json=excluded.worked_example_json, known_bottlenecks=excluded.known_bottlenecks;

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES ('rel_prop_eval_metr_field_2025', 'eval_metr_field_2025', 'lit_metr_field_2025', 'proposed_in', 0, NULL, NULL, NULL);


INSERT INTO entities (
    id, entity_type, name, aliases_json, year_start, display_date, primary_domain_code,
    problem_origin, core_mechanism, worked_example_json, known_bottlenecks,
    maturity_stage, is_l1_satellite, is_tech_tree_node, evidence_cutoff
) VALUES (
    'eval_metr_frontier_2026', 'dataset_eval', 'METR 前沿模型自主能力与任务时长测量 (2026)', '[]', 2026, '2026-11', '15.01.03',
    '短时间单轮问答基准已迅速饱和，需要量化前沿模型在无人干预条件下独立完成长程多步工程任务的能力上限。', '使用 Time Horizon 1.1、MirrorCode 和 TH2 三套任务评估前沿模型。TH2 在适用任务中使用多个评分阈值，新任务的人类用时基线多由研究者估算，少量来自直接实测。', '{"what_it_is": "它是 METR 于 **2026 年 11 月**发布的**前沿模型自主能力与任务时长地平线（Task-Length Horizon）测量更新**，回答“前沿模型在指定能力任务上表现怎样”。", "what_it_does": "在受控任务中测量前沿模型的表现，结合任务时长地平线、任务评分和其他能力指标，分析不同任务、评分阈值与人类基线估计下的结果。", "block2": {"core_question": "METR 2026 能力测量更新与 2025 开发者现场实验在研究问题与方法上有什么本质区别？", "symbol_table": [["研究问题", "2026 测量回答“前沿模型自身能独立完成多长难度的指定任务”", "2025 实验回答“人类开发者日常工作用 AI 后总耗时变快还是变慢”"], ["基线方式", "TH2 的新任务基线以研究者估算为主，部分来自人类实测；适用任务记录多个评分阈值", "以人类开发者在真实仓库中的随机对照组作为生产力基线"], ["修正要点", "剥离此前 2026 条目误指 2025 现场实验博客的错误关联", "两条记录各自回到对应的方法、任务分布与统计条件"]], "worked_problem": {"problem_title": "评测口径对照：自动化自主能力基准（2026） vs 真实工作流人机现场试验（2025）", "given_data": ["METR 能力测量框架：在受控容器环境中测试前沿模型的自主多步执行成功率", "METR 现场试验框架：观察真实人类工程师在复杂历史代码库中的端到端交付时间"], "steps": ["第一步（看清能力地平线的条件）：先选任务和得分阈值，再对照模型达标概率与人类达到该得分的实测或估算用时；报告也使用其他能力指标。", "第二步（避免跨口径误读）：模型在受控基准上能独立完成更长任务，并不自动等于资深工程师在真实复杂仓库中立刻获得同等比例的端到端提速（审查、需求对齐与环境耦合仍构成瓶颈）。"], "verification": ["两条 METR 记录已拆分为独立技术卡与独立前沿观测条目，互不混淆。"]}}, "block3": {"is_theory": false, "boundary": {"theory_scope": "【受控能力基准边界】衡量的是模型在明确验收标准下的自主任务执行能力，不包含真实组织中的模糊需求沟通与长期代码维护成本。", "engineering_rule": "【工程经验】选型与规划时应同时参考“能力地平线测量（模型上限）”与“现场对照试验（真实人机净收益）”。", "measured_bound": "【独立评测口径（METR, 2026-11）】报告给出多套任务结果。时长地平线取决于任务集、评分阈值和人类用时的估算方法。"}, "evidence_audits": [{"title": "前沿评测审计：METR（2026-11）前沿模型自主能力测量更新", "dataset_task": "【① 任务】Time Horizon 1.1、MirrorCode 和 TH2；任务横跨软件复制、优化、可验证与需要判断的研究问题。", "baseline": "【② 基线】TH2 的 36 项新任务中，34 项建立了得分与时长对应点，其中 3 项使用成功的人类基线，31 项使用研究者估算。", "result": "【③ 结果】报告在其测试的编程和优化任务上观察到模型表现提升，同时说明任务选择、评分和基线估算带来的限制。", "env": "【④ 形式】受控沙盒独立能力评测（independent_eval / benchmark）。", "limitation": "【⑤ 局限】受控基准任务具有明确自动化验收脚本，与真实生产仓库的隐式上下文与审查开销存在差异。"}]}, "verified": true}', '衡量受控验收条件下的模型自主能力，不直接等同于复杂团队协作中的端到端净提速。',
    'canonical', 0, 1, '2026-11-23'
)
ON CONFLICT(id) DO UPDATE SET
    name=excluded.name, year_start=excluded.year_start, display_date=excluded.display_date,
    problem_origin=excluded.problem_origin, core_mechanism=excluded.core_mechanism,
    worked_example_json=excluded.worked_example_json, known_bottlenecks=excluded.known_bottlenecks;

INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES ('rel_prop_eval_metr_frontier_2026', 'eval_metr_frontier_2026', 'lit_metr_frontier_2026', 'proposed_in', 0, NULL, NULL, NULL);


INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge, edge_title, problem_transition, narrative_md)
VALUES
('rel_metr_2025_to_2026', 'eval_metr_field_2025', 'eval_metr_frontier_2026', 'contrasts_with', 1,
 'METR 两类实证研究对照：开发者现场生产力 RCT (2025) vs 模型自主能力测量 (2026)',
 '2025 现场实验测量特定资深开发者在真实仓库中的端到端耗时变化（实测 +19%）；2026 年更新通过多套任务、评分阈值和人类用时基线评估模型能力。',
 '两者分别回答“人机协作真实耗时如何变”与“模型独立能做多长任务”，拆分为独立节点后避免互相误引。');


DELETE FROM frontier_updates;

INSERT INTO frontier_updates (
    id, captured_date, published_date, version_tag, evidence_grade, verification_boundary,
    source_type, source_url, title, target_entity_id, dimension, delta_type,
    components_json, delta_summary, eval_condition, review_status
) VALUES
(
    'fu_meta_andromeda_2024_12', '2026-11-23', '2024-12-02', '2024 首发', '厂商工程报告',
    '确认 2024 年首发系统解决生成式广告候选集扩张与浅层双塔召回瓶颈的架构方案，商业转化效果随广告库存与场景变化。',
    'company_release', 'https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-retrieval-system/',
    'Meta 发布 Andromeda 新一代个性化检索引擎（2024 首发）',
    'sys_recsys_andromeda_2024', 'D1_representation_architecture', 'new_composition',
    '["sys_recsys_andromeda_2024"]',
    '针对生成式广告创意带来的候选集爆炸，Meta 将深度序列交互检索与 Grace Hopper GPU 软硬件协同融合，打破传统双塔召回表达瓶颈。',
    '来源类型：厂商工程报告（2024-12-02 首发）；支持召回层模型容量与检索质量提升。',
    'verified'
),
(
    'fu_meta_andromeda_2026_10', '2026-11-23', '2026-10-28', '2026 更新', '厂商工程报告',
    '确认检索 MoE 和融合内核的联合改进。生产吞吐以 2024 系统为基线，单芯片内核实测与商业转化另有口径。',
    'company_release', 'https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/',
    'Meta Andromeda 2026 算子融合与硬件检索吞吐持续升级',
    'sys_recsys_andromeda_2026', 'D5_data_compute_eval', 'incremental_gain',
    '["sys_recsys_andromeda_2024", "sys_recsys_andromeda_2026"]',
    'Meta 披露 2026 版引入检索 MoE 并融合 GPU 端模型与系统操作，生产系统每秒筛选逾十亿条广告，约为 2024 系统的 100 倍。',
    '来源类型：厂商工程报告（2026-10 工程更新）；已修正此前误指 2024 首发 URL 的错链。',
    'verified'
),
(
    'fu_openai_codex_server_2026_02', '2026-11-23', '2026-02-04', '工程架构披露', '厂商工程报告',
    '确认 OpenAI 通过双向 JSON-RPC 与 Thread/Turn/Item 三层原语在 CLI、IDE 与桌面端共享同一智能体运行时与审批沙盒，不代表独立生产力净增益。',
    'company_release', 'https://openai.com/index/unlocking-the-codex-harness/',
    'OpenAI 公开 Codex App Server 多端统一智能体运行时架构',
    'sys_codex_app_server_2026', 'D4_perception_memory_control', 'new_composition',
    '["arch_agent_harness_2024", "sys_codex_app_server_2026", "proto_mcp_2024"]',
    '将智能体执行内核抽离为独立服务端，通过双向 JSON-RPC 与 Thread/Turn/Item 状态原语打通 CLI、IDE 与桌面端并统一命令审批门控。',
    '来源类型：厂商工程报告（2026-02-04）；确认多端共享运行机制，实际净提速需结合 METR 独立实验评估。',
    'verified'
),
(
    'fu_anthropic_dreaming_2026_05', '2026-11-23', '2026-05-06', '研究预览', '产品文档',
    '确认 Auto-Memory Dreams 功能于 2026-05-06 以研究预览形式向托管智能体（Managed Agents）工作区开放，不含大规模对照评测数字。',
    'company_release', 'https://platform.claude.com/docs/en/release-notes/overview',
    'Anthropic 发布 Auto-Memory Dreams 后台记忆整理研究预览（2026-05-06）',
    'sys_dreaming_preview_2026_05', 'D4_perception_memory_control', 'new_composition',
    '["arch_memgpt_2023", "sys_dreaming_preview_2026_05"]',
    '在 Claude 发布日志与托管智能体文档中公开后台记忆整理研究预览接口，支持跨会话自动归并重复记忆笔记（已废弃此前无依据的 2026-03-15 日期）。',
    '来源类型：产品文档与发布日志（2026-05-06）；确认功能公开时间与开放范围边界。',
    'verified'
),
(
    'fu_anthropic_dreaming_2026_11', '2026-11-23', '2026-11-06', '实验报告', '厂商工程报告',
    '确认后台回看原始会话日志（Transcripts）交叉核对并纠正误提取记忆笔记的工程实验案例，具体泛化效果受会话长度与任务域限制。',
    'company_release', 'https://platform.claude.com/docs/en/managed-agents/dreams',
    'Anthropic 披露后台记忆整理与原文回溯纠错工程实验报告（2026-11-06）',
    'sys_dreaming_memory_2026', 'D4_perception_memory_control', 'incremental_gain',
    '["algo_sleeptime_compute_2025", "sys_dreaming_preview_2026_05", "sys_dreaming_memory_2026"]',
    '工程实验报告展示了后台整理进程主动回看原始会话记录、识别并纠正早期误提取项目配置与过时偏好的真实纠错案例。',
    '来源类型：厂商工程报告（2026-11-06）；已与网页语言偏好教学模拟严格区分展示。',
    'verified'
),
(
    'fu_metr_field_study_2025', '2026-11-23', '2025-07-10', '2025 现场实验', '现场实验',
    '确认 16 名资深开源维护者在自身常用大型仓库中完成 246 项任务时，使用 early-2025 AI 工具实测耗时增加 19%，不可直接外推至所有人群或后续模型。',
    'independent_eval', 'https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/',
    'METR 发布资深开源开发者 AI 生产力随机对照现场实验（2025-07-10）',
    'eval_metr_field_2025', 'D5_data_compute_eval', 'counter_example',
    '["eval_metr_field_2025", "eval_osworld_2024"]',
    '在 246 项真实仓库任务 RCT 中，允许使用 Cursor Pro + Claude 3.5/3.7 Sonnet 的组别平均耗时比禁止 AI 组慢 19%，揭示代码审查与提示调试的隐性成本。',
    '来源类型：独立现场实验（2025-07-10 RCT）；回答“特定开发者在真实工作中耗时怎样变化”。',
    'verified'
),
(
    'fu_metr_eval_update_2026_11', '2026-11-23', '2026-11-20', '2026 能力测量', '独立评测',
    '记录受控能力评测。TH2 多数新任务的人类用时来自研究者估算。结果适用于报告的任务和评分条件。',
    'independent_eval', 'https://metr.org/blog/2026-11-20-q4-2026-capability-update/',
    'METR 更新前沿模型自主任务时长地平线与能力测量口径（2026-11）',
    'eval_metr_frontier_2026', 'D5_data_compute_eval', 'incremental_gain',
    '["eval_metr_frontier_2026", "eval_ai_trends_2025_2026"]',
    '记录三套任务上的能力测量，TH2 在适用任务中引入多个评分阈值，并区分人类用时的实测与估算。',
    '来源类型：独立评测（2026-11 测量更新）；回答“前沿模型在指定能力任务上表现怎样”。',
    'verified'
);

COMMIT;
