
BEGIN IMMEDIATE;
PRAGMA defer_foreign_keys = ON;

INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) VALUES
('ev_andromeda_2024_kernel_tput', '单卡 MoE 门控内核吞吐', '2026 版在 Grace Hopper 上的门控内核 (Interaction Network)', '该项内核优化前的实现', '仅在同构 Grace Hopper 下单卡有效', 'Meta 2026-10 工程报告, Interaction Network 小节', '提速 5.3 倍', 'verified'),
('ev_andromeda_2026_pipeline_tput', '完整召回流水线吞吐', '单台 GPU 服务器上的生产召回流水线（覆盖匹配、打分和 Top-K）', '分离部署的旧管线', '通过同机部署消除跨机传输', 'Meta 2026-10 工程报告, A Single GPU Pipeline 小节', '每秒处理超过 10 亿条广告', 'verified'),
('ev_andromeda_2026_pipeline_p99', '召回流水线 P99 延迟', '整条流水线的端到端尾延迟', '分离部署的旧管线', '同机部署消除网络 IO 抖动', '待验证', '待验证', 'pending'),
('ev_andromeda_2024_roas', 'Facebook 转化变化', 'Facebook 业务结果', '上一代基线引擎', '涵盖 Facebook 全局广告流量', 'Meta 2026-10 工程报告', '自 2025 年以来转化增加 2.4%', 'verified');

UPDATE evidence_records SET name='单卡 MoE 门控内核吞吐', measurement_target='2026 版在 Grace Hopper 上的门控内核 (Interaction Network)', baseline_comparison='该项内核优化前的实现', source_citation='Meta 2026-10 工程报告, Interaction Network 小节', value_text='提速 5.3 倍', status='verified' WHERE id='ev_andromeda_2024_kernel_tput';
UPDATE evidence_records SET name='完整召回流水线吞吐', measurement_target='单台 GPU 服务器上的生产召回流水线（覆盖匹配、打分和 Top-K）', baseline_comparison='分离部署的旧管线', source_citation='Meta 2026-10 工程报告, A Single GPU Pipeline 小节', value_text='每秒处理超过 10 亿条广告', status='verified' WHERE id='ev_andromeda_2026_pipeline_tput';
UPDATE evidence_records SET name='召回流水线 P99 延迟', measurement_target='整条流水线的端到端尾延迟', baseline_comparison='分离部署的旧管线', source_citation='待验证', value_text='待验证', status='pending' WHERE id='ev_andromeda_2026_pipeline_p99';
UPDATE evidence_records SET name='Facebook 转化变化', measurement_target='Facebook 业务结果', baseline_comparison='上一代基线引擎', source_citation='Meta 2026-10 工程报告', value_text='自 2025 年以来转化增加 2.4%', status='verified' WHERE id='ev_andromeda_2024_roas';

UPDATE entities
SET problem_origin = '当可投放广告越来越多，Meta 怎样在严格的延迟约束下，为更多候选做更细致的召回打分？',
    core_mechanism = '将定向匹配、检索模型和 GPU 联合设计。分层索引将搜索范围缩小到相关性最高的子集；模型内引入检索网络，用较小模型粗筛、较大模型进行有限的高维特征交叉；通过 Grace Hopper 本地特征缓存与 GPU 算子融合，支撑细致评分而不超时。',
    worked_example_json = '{"what_it_is":"它是 Meta 2024 年首发的**深度序列交互个性化检索引擎**，用 GPU 软硬件协同重构了广告召回层。","what_it_does":"接收一条请求，通过分层定向匹配筛选出相关子集，并在延迟约束下利用模型内部的 GPU 算子融合完成打分。","block2":{"core_question":"跟一条请求看 2024 版：定向匹配、分层打分和 Top-K 是怎么跑完的？","symbol_table":[["1. 定向匹配","从候选池中缩小搜索范围","分层索引快速筛出符合条件的子集"],["2. 融合打分","GPU 内算子融合支持细致评分","把模型和索引联合训练，并让不同的模型复杂度对应不同的处理分段"],["3. 选取 Top-K","召回的最后一步","截取分数最高的一批结果发给下游排序"]],"worked_problem":{"problem_title":"请求溯源：2024 版为什么需要分层索引与 GPU 算子协同？","given_data":["候选集：千万乃至数亿条","流程限制：缩小到几千条后，还需要高精度打分且不能超时"],"steps":["第一步：分层索引根据硬性过滤条件缩减候选。","第二步：使用较小模型先粗筛，再用更大模型做高维特征交叉；模型内部实施了 GPU 算子融合。","第三步：打完分数后选取 Top-K。但此时匹配、打分、Top-K 仍在不同主机上执行。"],"verification":["这解释了为什么打分内核已经加快，但整条召回链路仍可能卡住（被后续网络传输拖垮）。详细推演见右侧长文。"]}},"block3":{"is_theory":false,"boundary":{"theory_scope":"【模型融合边界】2024 版解决了模型单次前向打分的计算效率问题。","engineering_rule":"【联合训练】索引策略必须与检索模型联合训练，保证打分分布一致。","measured_bound":"【厂商工程报告】显著提升了单卡内核打分速度，并在业务大盘上取得了转化收益。"},"evidence_audits":[{"title":"工程报告：Meta Andromeda 2024-12 首发","dataset_task":"【① 对象】千万级候选广告池在严格延迟约束下的召回打分。","baseline":"【② 对比】基于浅层双塔的上一代召回系统。","result":"【③ 结果】单机打分提速，业务大盘 ROAS 提升。","env":"【④ 形式】厂商技术博客。","limitation":"【⑤ 局限】各阶段独立部署导致的跨机网络传输成为致命痛点。"}]},"verified":true}',
    updated_at = datetime('now')
WHERE id = 'sys_recsys_andromeda_2024';

UPDATE entities
SET problem_origin = '打分加快后，为什么整条链路仍会卡住？Meta 怎样在 2026 年降低一次细致打分的开销？',
    core_mechanism = '引入检索 MoE 让不同广告调用相关的用户专家；把融合扩展到模型与系统操作，将索引匹配、打分和 Top-K 候选选择放到同一 GPU 服务器（同机部署），消除跨机网络搬运。',
    worked_example_json = '{"what_it_is":"它是 2026 年 Andromeda 的**检索 MoE 与系统执行链路重构**。","what_it_does":"不仅用 MoE 优化了打分，更把匹配、打分和选 Top-K 放在同机部署，大幅削减网络传输。","block2":{"core_question":"跟一条请求看 2026 版：检索 MoE 与同机部署怎样省掉数据搬运？","symbol_table":[["检索 MoE","模型侧改造","让不同广告调用不同的用户专家，提高表达力与效率"],["同机部署 (Co-location)","系统侧改造","匹配、打分、Top-K 留在同一台 GPU，只发送最后选出的候选 ID"],["GPU 实时索引","工程挑战","GPU 上的索引必须支持广告实时新增、更新和过期，且保留定向语义"]],"worked_problem":{"problem_title":"瓶颈转移：模型与执行链路一起改","given_data":["2024 版状况：模型打分已变快，但匹配、打分、Top-K 仍在独立主机分离部署","现象：单机变快，全链路延迟反而卡住"],"steps":["第一步：当内核能处理更多候选时，匹配出来的几千几万条候选的特征需要在不同主机间跨机传输，网络成为瓶颈。","第二步：实施 Co-location。这使得请求只需要发一次信息，收一次最终 Top-K 结果。算子融合省掉了中间显存读写，同机部署省掉了网络传输。","第三步：为此付出的工程代价是重构 GPU 索引，使其支持实时高频的增删改更新。"],"verification":["通过消灭中间传输，实现了【完整召回流水线吞吐】的跃升。"]}},"block3":{"is_theory":false,"boundary":{"theory_scope":"【端到端同机优化】2026 版的突破不仅是模型架构（MoE），更是整个执行链路物理拓扑的重构。","engineering_rule":"【实时性挑战】把索引移上 GPU 并与打分绑定，意味着必须解决极高频写入时的碎片化与锁竞争。","measured_bound":"【厂商工程报告】在打分内核提速 5.3x 的基础上，整条流水线单 GPU 每秒可处理超 10 亿条广告。"},"evidence_audits":[{"title":"工程报告：Meta Andromeda 2026-10 工程更新","dataset_task":"【① 对象】消除召回漏斗各阶段间的网络 IO 传输瓶颈。","baseline":"【② 对比】分离部署的旧链路实现。","result":"【③ 结果】内核单点提速，并带来系统级流水线吞吐跃升。","env":"【④ 形式】厂商技术博客。","limitation":"【⑤ 局限】完整链路的 P99 尾延迟绝对数值尚未公开。"}]},"verified":true}',
    updated_at = datetime('now')
WHERE id = 'sys_recsys_andromeda_2026';

INSERT OR IGNORE INTO entity_evidence_links (entity_id, evidence_id) VALUES 
('sys_recsys_andromeda_2024', 'ev_andromeda_2024_roas'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2024_kernel_tput'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2026_pipeline_tput'),
('sys_recsys_andromeda_2026', 'ev_andromeda_2026_pipeline_p99');

UPDATE entity_relations 
SET problem_transition = '模型与执行链路一起改，瓶颈随之转移。',
    narrative_md = '【什么条件变了】2024版已有模型内部融合。2026版引入检索 MoE，把融合扩展到模型与系统操作，再将索引匹配、打分和 Top-K 候选选择放到同一 GPU 服务器。
【公开记录的尝试】单个内核优化后，团队继续分析整条流水线，发现部件之间的数据搬运仍占了显著的延迟。
【最后改了什么】实施系统级的**同机部署 (Co-location)**。将匹配、打分和 Top-K 放在同一台 GPU 服务器上，消灭跨机网络传输。
【效果与代价】打分过程的中间结果留在 GPU 片上，极大提升流水线吞吐。工程代价是必须重做 GPU 索引以支持广告实时新增、更新和过期。',
    interactive_json = '{"type":"data_transfer_sim", "title":"教学交互：中间结果要搬到哪里？", "vars":{"candidates":10000, "dim":128}, "scenarios":[{"name":"分开执行", "network":"高传输", "hbm":"高读写"}, {"name":"融合打分", "network":"高传输", "hbm":"极低"}, {"name":"同机部署", "network":"极低", "hbm":"极低"}]}'
WHERE id = 'rel_andromeda_2024_to_2026';

INSERT OR IGNORE INTO relation_evidence_links (relation_id, evidence_id) VALUES 
('rel_andromeda_2024_to_2026', 'ev_andromeda_2024_kernel_tput'),
('rel_andromeda_2024_to_2026', 'ev_andromeda_2026_pipeline_tput'),
('rel_andromeda_2024_to_2026', 'ev_andromeda_2026_pipeline_p99');

UPDATE entity_relations
SET problem_transition = '对比通用检索方案与业务定制方案在打分怎样计算和候选怎样找到上的取舍。',
    narrative_md = '【打分怎样计算】通用双塔将用户和物品预先离线编码，线上仅通过内积快速打分；Andromeda 在请求中让模型做更细致的交互，引入了 GPU 算子融合。
【候选怎样找到】HNSW 根据向量距离找近邻；Andromeda 采用定向匹配索引，原生支持业务硬性条件并指导模型打分。
【权衡取舍】带同一组定向过滤条件时，通用 HNSW 会退化；Andromeda 定制索引能保住召回质量与延迟，代价则是丧失了通用向量数据库的横向复用可能。'
WHERE id = 'rel_andromeda_vs_twotower';

COMMIT;
