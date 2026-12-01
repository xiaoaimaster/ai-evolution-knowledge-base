-- 同步档案、长文与结构化证据。前沿快照在 SQL 阶段之后导入。

BEGIN IMMEDIATE;

-- Dreaming：产品发布、受控工程实验和网页教学素材分开引用。

UPDATE entities
SET source_url = 'https://www.anthropic.com/research/components-of-agent-memory',
    name = 'Anthropic Engineering (2026-11-06), The components of agent memory',
    citation_text = 'Anthropic Engineering, 2026-11-06. The components of agent memory, “Dreaming can correct memory”.'
WHERE id = 'lit_anthropic_dreaming_report_2026';

UPDATE entities
SET source_url = 'https://platform.claude.com/docs/en/managed-agents/dreams',
    name = 'Claude Platform Docs: Dreams 产品文档',
    citation_text = 'Claude Platform Docs. Dreams (Claude Managed Agents). 功能接口与用法。'
WHERE id = 'lit_anthropic_dreams_docs_2026';

UPDATE entities
SET source_url = 'https://platform.claude.com/docs/en/release-notes/overview#may-6-2026',
    name = 'Claude Platform Release Notes (2026-05-06): Auto-memory and Dreams',
    citation_text = 'Claude Platform Release Notes, 2026-05-06. 托管智能体自动记忆与 Dreams 发布记录。'
WHERE id = 'lit_anthropic_dreaming_preview_2026';

DELETE FROM entity_relations WHERE id = 'rel_lit_sys_dreaming_memory_2026' AND target_id = 'lit_sys_dreaming_memory_2026';

UPDATE entities
SET source_url = 'https://www.anthropic.com/research/components-of-agent-memory',
    name = 'Anthropic Engineering (2026-11-06), The components of agent memory',
    citation_text = '旧文献 ID，指向同一份 Anthropic 2026-11-06 工程报告。'
WHERE id = 'lit_sys_dreaming_memory_2026';

UPDATE entities
SET maturity_stage = 'experimental',
    core_mechanism = 'Anthropic 于 2026 年 5 月开放 Dreams 研究预览，11 月发表记忆工程报告。在《宝可梦》的托管智能体实验中，Claude 的记忆笔记写错了宝可梦中心相对月见山的方位。Dreaming 回查原始会话轨迹，发现错误并重写笔记。订正后的轨迹于第 1,935 个动作抵达华蓝市；原始错误笔记和无笔记的两条对照轨迹在 3,000 个动作内均未抵达。网页的周报语言偏好是另一个虚构情景，用来解释这一机制。'
WHERE id = 'sys_dreaming_memory_2026';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.what_it_is', 'Anthropic 在托管智能体中展示的后台记忆整理（Dreaming）机制。它能回查会话记录、纠正笔记，也能从已有材料整理出新的记忆表示。',
    '$.what_it_does', '让智能体在会话之间核对和维护长期笔记。下面的语言偏好推演用虚构数据演示如何标记更新前后的状态。',
    '$.block2.worked_problem.problem_title', '教学推演：Dreaming 怎样修复一条虚构的语言偏好笔记？',
    '$.block2.worked_problem.verification[0]', '教学检查：能否同时找出仍有效的偏好和它生效的时间？当原话含糊时，应保留待确认状态，避免把猜测写成事实。',
    '$.block3.boundary.theory_scope', '回看日志可以为笔记纠错提供依据，也会增加后台计算和数据保留成本。含糊记录和误删长尾信息仍是需要验证的风险。',
    '$.block3.boundary.measured_bound', '在《宝可梦》的托管智能体实验中，Claude 的记忆笔记写错了宝可梦中心相对月见山的方位。Dreaming 回查原始会话轨迹，发现错误并重写笔记。订正后的轨迹于第 1,935 个动作抵达华蓝市；原始错误笔记和无笔记的两条对照轨迹在 3,000 个动作内均未抵达。',
    '$.block3.evidence_audits[0]', json('{"title":"来源核验：Anthropic 2026 年 11 月 6 日工程报告","dataset_task":"《宝可梦》中的跨会话路线导航和位置笔记纠错。","baseline":"同一案例的两条对照轨迹：使用未经订正的笔记、无记忆笔记。","result":"订正后的轨迹于第 1,935 个动作抵达华蓝市；原始错误笔记和无笔记的两条对照轨迹在 3,000 个动作内均未抵达。","env":"Anthropic 报告的 Claude 托管智能体受控演示，详见 Dreaming can correct memory 小节及轨迹图。","limitation":"三条展示轨迹可说明本例如何纠错，尚不足以估计真实业务效果或偏好更新成功率。周报语言动画使用虚构数据。"}'))
WHERE id = 'sys_dreaming_memory_2026';

UPDATE evidence_benchmarks
SET literature_id = 'lit_anthropic_dreaming_report_2026',
    dataset_or_env = 'Anthropic 托管智能体《宝可梦》路线导航记忆纠错演示',
    metric_name = '是否抵达华蓝市、首次抵达时累计动作数',
    baseline_label = '使用未经订正的笔记；无记忆笔记',
    baseline_value = '两个对照轨迹在 3,000 个动作内均未抵达',
    reported_value = '回查会话轨迹并订正位置笔记后，于第 1,935 个动作抵达',
    compute_budget = '图中的轨迹观察窗口为 3,000 个累计动作；没有对应 Token 或成本比较',
    scope_type = 'simulation',
    uncertainty_note = 'Anthropic 2026-11-06 工程报告 Dreaming can correct memory 小节。展示同一游戏情境下的三条轨迹，业务适用性仍待独立复测。'
WHERE id = 69;

UPDATE frontier_updates
SET source_url = 'https://platform.claude.com/docs/en/release-notes/overview#may-6-2026',
    title = 'Anthropic 在托管智能体中发布 Dreams 研究预览（2026-05-06）',
    delta_summary = 'Claude 发布日志公布 Auto-memory 和 Dreams。Dreams 在研究预览中用于在会话之间整理记忆。',
    verification_boundary = '发布日期和开放范围以 5 月发布日志为依据。具体纠错实验见 11 月工程报告。'
WHERE id = 'fu_anthropic_dreaming_2026_05';

UPDATE frontier_updates
SET source_url = 'https://www.anthropic.com/research/components-of-agent-memory',
    delta_summary = '在《宝可梦》的托管智能体实验中，Claude 的记忆笔记写错了宝可梦中心相对月见山的方位。Dreaming 回查原始会话轨迹，发现错误并重写笔记。订正后的轨迹于第 1,935 个动作抵达华蓝市；原始错误笔记和无笔记的两条对照轨迹在 3,000 个动作内均未抵达。',
    verification_boundary = 'Anthropic 的受控游戏演示可核对回查和纠错机制，业务部署范围、语言偏好维护成功率和其他场景效果仍待验证。',
    eval_condition = 'Anthropic 工程报告（2026-11-06）Dreaming can correct memory 小节，比较 Dreaming 订正、原始笔记和无笔记三条游戏轨迹。'
WHERE id = 'fu_anthropic_dreaming_2026_11';

UPDATE planets
SET story_json = (
    SELECT json_set(planets.story_json,
    '$.chapters[' || idx.key || '].refs[3].title', 'Anthropic Engineering (2026-11-06), The components of agent memory',
    '$.chapters[' || idx.key || '].paragraphs[2]', '为了在交互前就理清多轮矛盾并降低在线推理负担，2025 年 <strong>Sleep-time Compute</strong> 研究提出利用两次用户交互之间的空闲算力预先整理、索引与重构已有上下文（将研究任务条件与专门的记忆纠错评测分开度量）；2026 年 <strong>Anthropic Dreaming</strong> 工程实践进一步展示了后台离线回看原始会话日志、对比既有笔记、合并冲突条目与纠正过时/错误记忆的整理流程（11.04.03）。2026 年 5 月 6 日是 Dreams 研究预览的发布日期；11 月 6 日的工程报告展示了《宝可梦》的纠错实验：Claude 的记忆笔记写错了宝可梦中心相对月见山的方位。Dreaming 回查原始会话轨迹，发现错误并重写笔记。订正后的轨迹于第 1,935 个动作抵达华蓝市；原始错误笔记和无笔记的两条对照轨迹在 3,000 个动作内均未抵达。本章的周报语言示例是教学推演。与此同时，面对多源长文档并发调研，Orchestrator-Worker 多智能体编排（11.05）通过隔离上下文子智能体并发处理并汇总带来源结论，进一步压低主控负载。')
    FROM json_each(planets.story_json, '$.chapters') AS idx
    WHERE json_extract(idx.value, '$.id') = 'ch4_agent_memory_multi'
)
WHERE id = 'p7_agent_rag'
  AND EXISTS (
    SELECT 1 FROM json_each(planets.story_json, '$.chapters')
    WHERE json_extract(value, '$.id') = 'ch4_agent_memory_multi'
  );

-- DAgger：从原论文 §5.1 和图 2 恢复赛车任务、对照组与轮次。

UPDATE entities
SET problem_origin = '行为克隆在专家访问的状态上训练。部署时一旦选错动作，策略可能进入示范里很少见的状态，后续失误随之累积。Ross 等人在论文第 2 节讨论了行为克隆最坏情况下的二次量级，并在有界代价增量及无悔学习等条件下分析了 DAgger 的线性量级。',
    core_mechanism = 'DAgger 让当前策略参与生成轨迹，请专家为访问到的状态标注动作，再把新样本加入同一个数据集迭代训练。原论文第 5 节包含 Super Tux Kart 赛车、Super Mario Bros 和手写识别。Ross 等人报告，DAgger 训练到第 5 轮时获得的策略几乎从不跌落，第 15 轮获得的策略在该实验中未跌落。SMILe 训练 20 轮后平均约每圈跌落两次；只用专家轨迹的监督基线未随数据增加而改善。交互滑块只展示理论量级。'
WHERE id = 'algo_imitation_dagger_2011';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.worked_problem.problem_title', '教学手算：用 20 步任务比较平方和线性两种误差量级',
    '$.block2.worked_problem.steps[0]', '第一步：在简化示意中，将 ε = 0.05 与 T = 20 代入 εT²，得到 20。这说明早期偏离可能持续影响后续动作；20 是示意量级。',
    '$.block2.worked_problem.steps[1]', '第二步：为单独看视界长度的影响，示意里用同一系数代入 εT，得到 1。论文中两种界里的损失是在各自状态分布上定义的，还涉及条件和常数。',
    '$.block2.worked_problem.verification[0]', '滑块展示视界 T 对两种量级的影响。若要判断赛车实验实际少掉落多少次，请看原论文图 2。',
    '$.block3.boundary.theory_scope', 'DAgger 在学习者自己访问的状态上收集专家标签，缓解训练与执行的分布偏移。第 2 节的理论比较依赖代价增量、损失界和在线学习条件，线性量级不保证任何一次试验的错误步数。',
    '$.block3.boundary.measured_bound', 'Ross 等人报告，DAgger 训练到第 5 轮时获得的策略几乎从不跌落，第 15 轮获得的策略在该实验中未跌落。SMILe 训练 20 轮后平均约每圈跌落两次；只用专家轨迹的监督基线未随数据增加而改善。',
    '$.block3.evidence_audits[0].dataset_task', '原论文第 5 节：Super Tux Kart 赛车、Super Mario Bros、手写识别。这里拆读第 5.1 节的赛车实验。',
    '$.block3.evidence_audits[0].baseline', '图 2 对照：仅用专家轨迹的监督学习、SMILe（α = 0.1）、DAgger。',
    '$.block3.evidence_audits[0].result', 'Ross 等人报告，DAgger 训练到第 5 轮时获得的策略几乎从不跌落，第 15 轮获得的策略在该实验中未跌落。SMILe 训练 20 轮后平均约每圈跌落两次；只用专家轨迹的监督基线未随数据增加而改善。',
    '$.block3.evidence_audits[0].env', 'Super Tux Kart 的 Star Track 赛道。DAgger 与 SMILe 各训练 20 轮，每轮一圈，约 1,000 个训练样本；图 2 列出若干轮次及 95% 置信区间。')
WHERE id = 'algo_imitation_dagger_2011';

DELETE FROM evidence_benchmarks WHERE entity_id = 'algo_imitation_dagger_2011' AND dataset_or_env LIKE '%飞行避障%';

UPDATE evidence_benchmarks
SET dataset_or_env = 'Super Tux Kart 模拟赛车，Star Track（Ross et al. 2011 §5.1，图 2）',
    metric_name = '平均每圈跌落赛道次数（越低越好）',
    baseline_label = '专家轨迹监督基线；SMILe（α = 0.1）',
    baseline_value = '监督基线随样本增加未见改善；SMILe 第 20 轮约 2 次/圈',
    reported_value = 'DAgger 第 5 轮得到的策略几乎无跌落，第 15 轮得到的策略在该实验中无跌落',
    compute_budget = 'DAgger 与 SMILe 各跑 20 轮，每轮一圈，约 1,000 个训练样本',
    scope_type = 'simulation',
    uncertainty_note = '图 2 给出指定轮次平均跌落次数的 95% 置信区间。15 轮与 20 轮对应不同检查点；其他任务见原文第 5.2、5.3 节。'
WHERE id = 80;

UPDATE planets
SET story_json = (
    SELECT json_set(planets.story_json,
    '$.chapters[' || idx.key || '].paragraphs[1]', '2011 年 Ross 等人提出 **DAgger（Dataset Aggregation）** 破解了这一困局：让当前策略亲自在真实/仿真环境中跑出访问状态分布，再请专家对这些“机器人自己走偏后的状态”给出纠正动作并聚合进数据集迭代重训。DAgger 在学习者自己访问的状态上收集专家标签，缓解训练与执行的分布偏移。第 2 节的理论比较依赖代价增量、损失界和在线学习条件，线性量级不保证任何一次试验的错误步数。Ross 等人报告，DAgger 训练到第 5 轮时获得的策略几乎从不跌落，第 15 轮获得的策略在该实验中未跌落。SMILe 训练 20 轮后平均约每圈跌落两次；只用专家轨迹的监督基线未随数据增加而改善。另一条路线则是**世界模型与控制（World Models / Dreamer / MPC）**：不同于只被动生成视频画面的视频模型，控制型世界模型在潜空间学习动作条件转移 $p(z_{t+1} \mid z_t, a_t)$ 与奖励预测，让智能体在采取真实物理动作前，先在内部想象多条候选动作序列的未来后果并择优执行。')
    FROM json_each(planets.story_json, '$.chapters') AS idx
    WHERE json_extract(idx.value, '$.id') = 'ch2b_imitation_world_control'
)
WHERE id = 'p8_robotics_embodied'
  AND EXISTS (
    SELECT 1 FROM json_each(planets.story_json, '$.chapters')
    WHERE json_extract(value, '$.id') = 'ch2b_imitation_world_control'
  );

-- Uber：按 2017 年发布资料说明部署，虚构 ETA 例子单独标识。

UPDATE entities
SET source_url = 'https://www.uber.com/us/en/blog/michelangelo-machine-learning-platform/'
WHERE id = 'lit_uber_michelangelo_2017';

UPDATE entities
SET core_mechanism = '2017 年 Uber 工程报告列出三类输入：请求特征（如时刻、位置）、批量计算的历史特征（如餐厅过去七天平均备餐时长）、近实时特征（如过去一小时平均备餐时长）。短窗口特征由 Kafka 接收事件、Samza 聚合，写入 Cassandra 以供线上查询，同时记录到 HDFS 供后续训练。批量历史特征也可预先载入 Cassandra。Uber Eats 的微服务调用 GBDT 回归模型，把预计时间显示给用户。',
    known_bottlenecks = '该工程报告记录了具名生产部署和数据流，未披露这项 ETA 服务的 P99 延迟、预测误差改进或上线前后对照结果。'
WHERE id = 'sys_michelangelo_eta_2017';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.worked_problem', json('{"problem_title":"教学推演：一家餐厅突然变忙时，近实时特征能带来什么信息？","given_data":["虚构输入：过去七天平均备餐 12 分钟，过去一小时平均备餐 21 分钟，预计配送 15 分钟。这里用加法近似总时长。"],"steps":["第一步：仅看历史窗口，示意预测为 12 + 15 = 27 分钟。","第二步：若给近期统计更高权重，简化示意使用 21 + 15 = 36 分钟，可以较快反映刚刚发生的变化。","第三步：送达后可以把真实耗时和此前的预测比较。连续出现低估时，可先检查数据和服务，再决定是否重新训练。"],"verification":["调整窗口或配送时间，观察同一个例子的预测怎样变。这里的数字和加法专为教学设计，Uber 原文的生产预测使用 GBDT 回归。"]}'),
    '$.block3.boundary.theory_scope', '共用批处理特征和回流近实时时特征有助于减少训练与服务偏差。流式聚合、回填、在线存储和数据质量仍需要各自运维。',
    '$.block3.boundary.measured_bound', '该工程报告记录了具名生产部署和数据流，未披露这项 ETA 服务的 P99 延迟、预测误差改进或上线前后对照结果。',
    '$.block3.evidence_audits[0]', json('{"title":"工程实践来源：Uber Engineering（2017）Meet Michelangelo","dataset_task":"Uber Eats 用户看到的送达时间预测，涵盖下单前和送餐中。","baseline":"原文未给出这项服务的量化对照基线。","result":"公开架构表明，历史和近实时备餐信息会进入 GBDT 服务，预测由业务微服务调用并展示。","env":"批处理与 HDFS 数据湖、Kafka／Samza 流式聚合、Cassandra 在线特征存储。","limitation":"该工程报告记录了具名生产部署和数据流，未披露这项 ETA 服务的 P99 延迟、预测误差改进或上线前后对照结果。"}'))
WHERE id = 'sys_michelangelo_eta_2017';

UPDATE evidence_benchmarks
SET dataset_or_env = 'Uber Eats 送达时间预测生产服务（Uber Engineering，2017）',
    metric_name = '部署事实：特征窗口、计算链路与预测服务',
    baseline_label = NULL,
    baseline_value = NULL,
    reported_value = '七天批量备餐特征与一小时近实时备餐特征供 GBDT 预测使用；结果由微服务返回用户界面。',
    compute_budget = 'HDFS / Spark / Hive；Kafka / Samza；Cassandra；公开资料未报告服务算力预算',
    scope_type = 'production',
    uncertainty_note = '该工程报告记录了具名生产部署和数据流，未披露这项 ETA 服务的 P99 延迟、预测误差改进或上线前后对照结果。'
WHERE id = 76;

UPDATE planets
SET story_json = (
    SELECT json_set(planets.story_json,
    '$.chapters[' || idx.key || '].refs[0].url', 'https://www.uber.com/us/en/blog/michelangelo-machine-learning-platform/',
    '$.chapters[' || idx.key || '].paragraphs[1]', '2017 年 Uber 工程报告列出三类输入：请求特征（如时刻、位置）、批量计算的历史特征（如餐厅过去七天平均备餐时长）、近实时特征（如过去一小时平均备餐时长）。短窗口特征由 Kafka 接收事件、Samza 聚合，写入 Cassandra 以供线上查询，同时记录到 HDFS 供后续训练。批量历史特征也可预先载入 Cassandra。Uber Eats 的微服务调用 GBDT 回归模型，把预计时间显示给用户。',
    '$.chapters[' || idx.key || '].audit_note', '该工程报告记录了具名生产部署和数据流，未披露这项 ETA 服务的 P99 延迟、预测误差改进或上线前后对照结果。')
    FROM json_each(planets.story_json, '$.chapters') AS idx
    WHERE json_extract(idx.value, '$.id') = 'ch3b_prod_mlops'
)
WHERE id = 'p9_infra_eval_gov'
  AND EXISTS (
    SELECT 1 FROM json_each(planets.story_json, '$.chapters')
    WHERE json_extract(value, '$.id') = 'ch3b_prod_mlops'
  );

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block3.control_intro', '通用工程检查：线上特征与预测质量各要监控什么？',
    '$.block3.control_table[0]', json('["流式窗口长度与刷新频率","近期波动 vs 更新成本","例如可每分钟更新一个过去一小时的滚动统计","混淆窗口与刷新频率，可能延后发现突发变化","分别设置观察窗口和刷新间隔，记录线上特征时点"]'))
WHERE id = 'sys_michelangelo_eta_2017';

UPDATE entity_relations
SET problem_transition = 'Uber Eats 的 GBDT 回归使用请求信息、过去七天的批量备餐统计和 Kafka／Samza 计算的过去一小时统计；线上特征可由 Cassandra 读取，由业务微服务调用模型。'
WHERE id = 'rel_gbdt_composes_michelangelo';

-- 三张技术档案：补直接文献关系，保留一阶逻辑与 NTP 的教学对照。

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_paradigm_shifts_history_lit_mcdermott_1982', 'paradigm_shifts_history', 'lit_mcdermott_1982', 'depends_on');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_paradigm_shifts_history_lit_krizhevsky_2012_alexnet', 'paradigm_shifts_history', 'lit_krizhevsky_2012_alexnet', 'depends_on');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_paradigm_shifts_history_lit_bahdanau_2015_attn', 'paradigm_shifts_history', 'lit_bahdanau_2015_attn', 'depends_on');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_paradigm_shifts_history_lit_vaswani_2017_transformer', 'paradigm_shifts_history', 'lit_vaswani_2017_transformer', 'depends_on');

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.worked_problem.given_data[0]', '转折一（规则 → 统计）：R1/XCON 展示了用领域规则处理计算机配置的方法。扩展这类系统时，新增知识与维护规则是重要成本。',
    '$.block2.worked_problem.given_data[1]', '转折二（手工特征 → 深度学习）：2012 年 AlexNet 在 ILSVRC 上使用约 120 万张训练图像和两块 GPU，展示了端到端学习图像表示的效果。',
    '$.block2.worked_problem.given_data[2]', '转折三（循环序列 → 注意力）：循环网络沿时间步计算。Transformer 用自注意力减少同一层内部的串行依赖，使整段序列的训练计算更便于并行。',
    '$.block2.worked_problem.steps[0]', '第一步：人工规则扩展时要持续编码、检查领域知识。若积累了合适样本，统计学习提供从数据估计模型的途径；不同场景的成本与效果需要分别考察。',
    '$.block3.boundary.measured_bound', '对照依据：McDermott（1982）描述 R1 的知识与规则组织；Krizhevsky 等（2012）报告 ImageNet 识别实验；Bahdanau 等（2014 预印本，2015 会议）与 Vaswani 等（2017）展示机器翻译中两种注意力用法。',
    '$.block3.evidence_audits[0].result', '本档案按问题组织代表性工作，从规则维护、表示学习与训练并行三个角度解释方法变迁。不同任务可能长期保留旧方法，也可能把多种方法合用。')
WHERE id = 'paradigm_shifts_history';

INSERT INTO entities (id, entity_type, name, primary_domain_code, source_url, citation_text)
VALUES ('lit_stanford_intrologic_fol', 'literature', 'Stanford Introduction to Logic, Lesson 16: First-Order Logic', '02.01', 'https://logic.stanford.edu/intrologic/lectures/lecture_16.pdf', '斯坦福 Introduction to Logic 课程讲义，第 16 讲。用于核对谓词、变量、量词和解释的语义。');

UPDATE entities
SET source_url = 'https://www.cs.tufts.edu/~nr/cs257/archive/john-alan-robinson/resolution.pdf'
WHERE id = 'lit_robinson_1965';

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_fo_logic_formal_lit_stanford_intrologic_fol', 'fo_logic_formal', 'lit_stanford_intrologic_fol', 'depends_on');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_fo_logic_formal_lit_robinson_1965', 'fo_logic_formal', 'lit_robinson_1965', 'depends_on');

UPDATE entities
SET source_url = 'https://proceedings.neurips.cc/paper_files/paper/2017/file/b2ab001909a8a6f04b51920306046ce5-Paper.pdf'
WHERE id = 'lit_rocktaschel_2017_ntp';

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_ntp_neurosymbolic_lit_rocktaschel_2017_ntp', 'ntp_neurosymbolic', 'lit_rocktaschel_2017_ntp', 'proposed_in');

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.worked_problem.steps[3]', '第四步：在这个教学算例里，取路径上最低匹配分，min(1.00, 0.89) = 0.89。可回看哪项事实靠软匹配连上了规则；0.89 是演示设定的近似得分，经典逻辑蕴含仍需要明确前提。',
    '$.block3.boundary.measured_bound', 'NeurIPS 2017 原论文表 1，Countries S2 的 AUC-PR：ComplEx 87.95 ± 2.8，NTPλ 93.04 ± 0.4；S3：ComplEx 48.44 ± 6.3，NTP 56.68 ± 17.6，NTPλ 77.26 ± 17.0。以上按原表的百分数尺度列示。',
    '$.block3.evidence_audits[0].baseline', '原文表 1 对照 ComplEx、单独的 NTP 和联合训练 NTPλ。不同知识库用到的指标不同。',
    '$.block3.evidence_audits[0].result', 'NeurIPS 2017 原论文表 1，Countries S2 的 AUC-PR：ComplEx 87.95 ± 2.8，NTPλ 93.04 ± 0.4；S3：ComplEx 48.44 ± 6.3，NTP 56.68 ± 17.6，NTPλ 77.26 ± 17.0。以上按原表的百分数尺度列示。',
    '$.block3.evidence_audits[0].limitation', '表 1 在 Countries S3 的波动较大。这组实验衡量知识库补全，无法直接推广到所有图谱或任意形式证明；软搜索本身也有计算成本。')
WHERE id = 'ntp_neurosymbolic';

UPDATE evidence_benchmarks
SET dataset_or_env = 'Countries S2 与 S3 多跳知识库补全（Rocktäschel & Riedel，2017 年原论文表 1）',
    metric_name = 'AUC-PR（精确率—召回率曲线下面积，百分数尺度）',
    baseline_label = 'ComplEx；以及单独的 NTP（S3）',
    baseline_value = 'ComplEx：S2 87.95 ± 2.8；S3 48.44 ± 6.3。单独 NTP：S3 56.68 ± 17.6。',
    reported_value = 'NTPλ（联合训练）：S2 93.04 ± 0.4；S3 77.26 ± 17.0。',
    compute_budget = '实验口径见原论文第 5、6 节与表 1',
    uncertainty_note = '按原表保留 ± 数值。S3 各次结果有较大波动；这里记录基准上的结果差异。'
WHERE id = 81;

UPDATE hypothesis_logs
SET new_evidence = 'Anthropic Dreaming 在《宝可梦》受控案例中通过回查纠正记忆，并改变了该次导航结果。上下文工程和 Codex App Server 提供其他系统设计实例；METR 2025 现场实验提醒，完成任务所需的审查、返工时间可能影响净收益。仍需固定模型和任务范围检验完整 Harness 对稳定性与成本的影响。',
    judgment_effect = 'mixed',
    source_url = 'https://www.anthropic.com/research/components-of-agent-memory',
    evidence_grade = '厂商工程演示与独立现场证据，适用范围不同'
WHERE id = 'hlog_2026_h3b_baseline';

-- 同一证据中的词汇表与预览范围同步校准。

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.symbol_table', json('[["离线批量特征","餐厅过去七天平均备餐时长","让模型了解该餐厅较长期的备餐水平"],["近实时特征","餐厅过去一小时平均备餐时长，Kafka 传递事件、Samza 聚合","反映较近期的备餐情况"],["特征存储与回流","从 Cassandra 取线上特征，近实时特征也记录到 HDFS","让线上所用的特征可以成为后续训练数据"]]'))
WHERE id = 'sys_michelangelo_eta_2017';

UPDATE entities
SET name = 'Claude Platform Release Notes (2026-05-06): Dreams research preview'
WHERE id = 'lit_anthropic_dreaming_preview_2026';

UPDATE frontier_updates
SET delta_summary = 'Claude 发布日志公布 Managed Agents 的 Dreams 研究预览。它读取已有记忆和历史会话，整理出新的记忆存储，可合并重复笔记和替换过时记录。'
WHERE id = 'fu_anthropic_dreaming_2026_05';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.what_it_is', 'Anthropic 于 2026 年 5 月 6 日通过 Claude 发布日志公布的托管智能体 Dreams 研究预览。',
    '$.what_it_does', 'Dreams 读取已有记忆和过去的会话记录，生成经过整理的记忆。发布当时需要申请访问，接口通过指定的测试请求头开放。',
    '$.block2.symbol_table[0][1]', '2026-05-06，见 Claude Platform 发布日志',
    '$.block2.symbol_table[1]', json('["可用范围","Claude Managed Agents 研究预览","试用须申请访问，接口使用 dreaming-2026-04-21 测试请求头"]'),
    '$.block2.worked_problem.given_data[0]', '5 月 6 日发布日志确认研究预览、访问条件及功能范围，包括合并重复条目和替换过时条目。',
    '$.block3.evidence_audits[0].title', 'Anthropic 发布记录：Dreams 研究预览（2026-05-06）',
    '$.block3.evidence_audits[0].baseline', '发布日志未提供对照实验。',
    '$.block3.evidence_audits[0].result', '确认研究预览开放、接口访问条件及记忆整理功能。')
WHERE id = 'sys_dreaming_preview_2026_05';

UPDATE entities
SET source_url = 'https://www.sciencedirect.com/science/article/pii/0004370282900212'
WHERE id = 'lit_mcdermott_1982';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.symbol_table[1][2]', '专家系统需要持续维护和检验领域规则；通用计算平台与专用符号机之间的成本竞争也影响了市场。')
WHERE id = 'event_ai_winters_1973_1988';

COMMIT;
