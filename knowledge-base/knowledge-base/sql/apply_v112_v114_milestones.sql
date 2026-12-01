-- v114 里程碑，应用于现有完整库结构。
BEGIN IMMEDIATE;

UPDATE entity_relations
SET relation_type = 'contrasts_with',
    edge_title = 'FlashAttention 与 Andromeda：注意力算子和检索内核的对照',
    problem_transition = 'FlashAttention 优化注意力中的数据搬运。Andromeda 使用面向广告候选召回的定制检索内核。两者各自在自己的工作负载中处理显存访问与吞吐约束。',
    narrative_md = '现有记录支持在各自场景中使用硬件感知的优化。Andromeda 是否集成 FlashAttention 仍待直接证据。'
WHERE id = 'rel_flash_composes_andromeda'
  AND source_id = 'sys_flashattention_2022' AND target_id = 'sys_recsys_andromeda_2024';

UPDATE entity_relations
SET relation_type = 'contrasts_with',
    edge_title = 'DAgger 与 RT-2：示教纠偏与跨任务视觉语言动作学习',
    problem_transition = 'DAgger 为策略自己访问到的状态补专家标签，处理偏离示范后的误差累积。RT-2 将机器人轨迹与互联网视觉语言数据联合训练，研究跨任务泛化。',
    narrative_md = '两者围绕怎样从示教学习动作展开，比较各自的数据条件和任务能力。RT-2 是否使用 DAgger 仍待直接证据。'
WHERE id = 'rel_dagger_to_rt2'
  AND source_id = 'algo_imitation_dagger_2011' AND target_id = 'model_rt2_vla_2023';

UPDATE entities SET primary_domain_code = '11.03.02'
WHERE id = 'proto_mcp_2024';

-- 与已校正的技术关系一致，观察记录保留经来源明确的部件。
UPDATE frontier_updates
SET components_json = '["sys_recsys_andromeda_2024"]'
WHERE id = 'fu_meta_andromeda_2024_12';

-- v114 附件只提供以下三条目录占位，保留其待补状态。
INSERT INTO entities (id, primary_domain_code, name, entity_type, maturity_stage)
VALUES
    ('paradigm_shifts_history', '01.03.03', '历次范式转移拐点', 'concept_theory', 'conceptual'),
    ('fo_logic_formal', '02.01', '一阶谓词逻辑与形式化表示', 'concept_theory', 'conceptual'),
    ('ntp_neurosymbolic', '02.05', '可微定理证明 NTP', 'algorithm_method', 'conceptual')
ON CONFLICT(id) DO NOTHING;

-- 保留原包的判据表述，进一步的反证条件在研究过程中再定义。
INSERT INTO hypotheses (
    id, dimension, content, target_years, falsifiability_criteria,
    title, description, support_signals, downgrade_rules
)
VALUES
    ('hyp_scale_2030', '算力', '到2030年算力扩展面临能源瓶颈', '2027-2035', '数据中心PUE与总MW消耗追踪', '算力扩展的能源约束', '到2030年算力扩展面临能源瓶颈', '数据中心PUE与总MW消耗追踪', '待研究时明确削弱或反驳假说的观察条件。'),
    ('hyp_data_wall_2028', '数据', '合成数据将替代自然数据成为主要训练源', '2027-2035', '预训练语料中合成数据的占比超过60%', '预训练中的合成数据占比', '合成数据将替代自然数据成为主要训练源', '预训练语料中合成数据的占比超过60%', '待研究时明确削弱或反驳假说的观察条件。')
ON CONFLICT(id) DO NOTHING;

COMMIT;
