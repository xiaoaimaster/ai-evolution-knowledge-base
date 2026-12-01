BEGIN IMMEDIATE;

UPDATE evidence_records
SET baseline_comparison = '较此前模型推理实现；首发公开材料未披露完整基线配置',
    application_scope = '首发报告中的端到端模型推理 QPS，报告描述了 Grace Hopper 上的检索优化',
    source_citation = 'Meta 2024-12 首发报告，An optimized retrieval model 小节',
    value_text = '端到端模型推理 QPS 提升超过 3 倍'
WHERE id = 'ev_andromeda_2024_qps';

UPDATE evidence_records
SET name = '门控内核吞吐提升 5.3 倍',
    measurement_target = 'Meta 与 NVIDIA 优化的检索 MoE 门控内核',
    application_scope = 'Meta–NVIDIA 合作报告中的 Hopper 平台门控内核吞吐测试'
WHERE id = 'ev_andromeda_2024_kernel_tput';

UPDATE evidence_records
SET name = '完整召回每秒处理超过 10 亿条广告',
    measurement_target = '单台 GPU 服务器的生产召回流水线，包括匹配、打分和 Top-K',
    baseline_comparison = '绝对吞吐数值；报告摘要另以 2024 年 Andromeda 系统作相对比较',
    application_scope = '同机部署的端到端召回链路'
WHERE id = 'ev_andromeda_2026_pipeline_tput';

UPDATE evidence_records
SET name = 'Facebook 转化增加 2.4%',
    application_scope = '自 2025 年以来的 Facebook 平台',
    baseline_comparison = '未披露',
    value_text = '自 2025 年以来增加 2.4%'
WHERE id = 'ev_andromeda_2024_roas';

UPDATE evidence_records
SET name = '召回流水线 P99 尾延迟（待验证）',
    baseline_comparison = '未披露',
    application_scope = '完整召回流水线；具体 P99 测量条件未披露',
    source_citation = 'Meta 2026-10 工程报告未披露该召回流水线的 P99 数值和测量条件'
WHERE id = 'ev_andromeda_2026_pipeline_p99';

UPDATE entity_relations
SET problem_transition = '对比双塔内积与更细致的用户–广告交互，以及通用向量近邻检索与带业务条件的定制匹配。',
    narrative_md = '【怎样算分】双塔分别把用户和物品编码为向量，常用内积给候选打分。物品向量可预先算好，用户表示按业务的实时性要求生成或更新。Andromeda 做更细致的用户–广告交互，并用 GPU 算子融合降低执行开销。
【怎样找候选】HNSW 用近似近邻搜索找出相似向量，可以与双塔配合。Andromeda 把业务投放条件纳入定制匹配。
【适用条件】通用向量检索也可配合过滤。实际延迟和召回取决于候选分布、过滤条件和索引实现。Meta 的公开报告描述了定制方案的工程取舍，未给出这两套系统在相同硬性条件下的独立对照。'
WHERE id = 'rel_andromeda_vs_twotower';

-- Edit the body in place and keep chapter presentation settings.
WITH chapter AS (
    SELECT planets.id AS planet_id, '$.chapters[' || entry.key || '].paragraphs' AS path
    FROM planets, json_each(planets.story_json, '$.chapters') AS entry
    WHERE planets.id = 'p7_agent_rag'
      AND json_extract(entry.value, '$.id') = 'ch_andromeda_evolution'
)
UPDATE planets
SET story_json = json_set(story_json, (SELECT path FROM chapter), json('[
  {
    "id": "ad-request",
    "text": "【1. 跟着一条广告请求走】一条广告请求进入召回层后，首先按投放条件确定哪些广告有资格参与，接着给候选打分、取出 Top-K，最终交给下游排序。Andromeda 负责召回，后续排序在召回交付候选后进行。"
  },
  {
    "id": "launch-2024",
    "text": "【2. 2024 年：怎样让召回能用更细致的模型】候选池大、响应时间紧，模型无法对所有候选做同等复杂的计算。分层索引缩小需要深入检查的范围，联合训练对齐模型与索引分布。利用 GPU 本地特征存储和模型内部算子融合，支撑细致评分。在 Meta 首发报告中，这项整体改造使[证据：ev_andromeda_2024_qps]。"
  },
  {
    "id": "co-location",
    "text": "【3. 2026 年：为什么把召回搬到同一台服务器】新版生产系统同时用了检索 MoE、融合打分和同机部署。Meta 发现，打分吞吐提高后，如果匹配和 Top-K 还在分开的主机上，跨主机传送候选列表会卡住整条链路。把匹配、打分和 Top-K 放到同一台 GPU 服务器后，中间候选留在本机，请求和最终结果仍进出服务器。代价是团队必须重做 GPU 索引，使它支持复杂的广告定向条件和实时更新。"
  },
  {
    "id": "retrieval-moe-2026",
    "text": "【4. 检索 MoE、融合打分与后续优化】生产模型让每条候选广告调用相关的用户专家，以更低计算成本完成细致打分。融合内核把中间结果留在 GPU 片上，减少反复写回显存。Meta 与 NVIDIA 随后针对门控内核及匹配、打分之间的数据布局继续优化。在联合测试中，[证据：ev_andromeda_2024_kernel_tput]。这里比较的是门控内核优化前后的表现。"
  },
  {
    "id": "results",
    "text": "【5. 最后是哪一层变快，结果怎样验证】Meta 在单台 GPU 服务器上报告了[证据：ev_andromeda_2026_pipeline_tput]。业务侧，Meta 披露自 2025 年以来[证据：ev_andromeda_2024_roas]。这项业务数据的具体比较基线没有公开。[证据：ev_andromeda_2026_pipeline_p99]，公开报告未给出数值和测量条件。"
  }
]'))
WHERE id IN (SELECT planet_id FROM chapter);

UPDATE entity_relations
SET narrative_md = '【条件变化】2024 年系统已有模型内部算子融合。2026 年生产方案进一步引入检索 MoE 与融合打分，以支撑更大规模的细粒度候选计算。
【公开记录的发现】打分吞吐提高后，匹配和 Top-K 若分开执行，跨主机传输中间候选会成为瓶颈。
【改动】将匹配、打分和 Top-K 放在同一台 GPU 服务器。中间候选留在本机，请求和最终结果仍需跨主机传输。
【效果与代价】团队重做 GPU 索引，以保留复杂投放规则和实时更新。在生产方案基础上，Meta 与 NVIDIA 又对门控内核和流水线部件之间的数据布局进行性能测试与优化。',
    interactive_json = '{
  "type": "data_transfer_sim",
  "title": "中间结果要搬到哪里？",
  "vars": {
    "candidates": 10000,
    "dim": 128,
    "element_bytes": 2,
    "top_k": 100,
    "id_bytes": 8
  },
  "scenarios": [
    {
      "name": "分开执行",
      "materialize_vector": true,
      "send_candidates": true,
      "description": "打分时写回并读出一份中间向量，候选特征还需要跨主机搬运。"
    },
    {
      "name": "融合打分",
      "materialize_vector": false,
      "send_candidates": true,
      "description": "融合打分省掉这次显存读写，候选特征仍需跨主机搬运。"
    },
    {
      "name": "同机部署",
      "materialize_vector": false,
      "send_candidates": false,
      "description": "候选特征留在本机，请求和最终结果仍需进出服务器。"
    }
  ]
}'
WHERE id = 'rel_andromeda_2024_to_2026';

UPDATE entities
SET worked_example_json = '{
  "what_it_is": "它是 Meta 2024 年首发的**深度序列交互个性化检索引擎**，用 GPU 软硬件协同重构了广告召回层。",
  "what_it_does": "接收一条请求，通过分层定向匹配筛选出相关子集，并在延迟约束下利用模型内部的 GPU 算子融合完成打分。",
  "block2": {
    "core_question": "跟一条请求看 2024 版：定向匹配、分层打分和 Top-K 是怎么跑完的？",
    "symbol_table": [
      [
        "1. 定向匹配",
        "分层索引缩小范围",
        "快速筛出符合条件的子集"
      ],
      [
        "2. 融合打分",
        "模型内融合支撑细致评分",
        "把模型和索引联合训练"
      ],
      [
        "3. 选取 Top-K",
        "召回的最后一步",
        "截取分数最高的一批发给排序"
      ]
    ],
    "worked_problem": {
      "problem_title": "请求溯源：2024 版为什么需要分层索引与 GPU 算子协同？",
      "given_data": [
        "候选池大、响应时间紧，模型无法对所有候选做同等复杂的计算"
      ],
      "steps": [
        "第一步：分层索引根据硬性过滤条件缩减需要深入检查的候选范围。",
        "第二步：索引策略与检索模型联合训练保证分布对齐。",
        "第三步：利用 GPU 本地特征存储和模型内部算子融合，支撑细致评分。"
      ],
      "verification": [
        "这解释了为什么 2024 版能引入更复杂的检索模型。"
      ]
    }
  },
  "block3": {
    "is_theory": false,
    "boundary": {
      "theory_scope": "【模型融合】2024版在模型内部融合，支撑了单机计算效率。",
      "engineering_rule": "【联合训练】索引策略必须与检索模型联合训练。",
      "measured_bound": "【2024 首发报告】端到端模型推理 QPS 提升超过 3 倍，具体基线配置未披露。"
    },
    "evidence_audits": []
  },
  "verified": true
}'
WHERE id = 'sys_recsys_andromeda_2024';

UPDATE entities
SET worked_example_json = '{
  "what_it_is": "它是 2026 年 Andromeda 的**检索 MoE 与同机部署重构**。",
  "what_it_does": "用 MoE 优化打分，并把匹配、打分和 Top-K 同机部署，大幅削减网络传输。",
  "block2": {
    "core_question": "打分变快后，为什么整条链路仍会卡住？",
    "symbol_table": [
      [
        "检索 MoE",
        "模型侧改造",
        "让不同广告调用相关的用户专家，降低开销"
      ],
      [
        "同机部署",
        "系统侧改造",
        "将匹配、打分和 Top-K 放到同一 GPU 服务器，减少中间候选的跨主机传输"
      ],
      [
        "重做 GPU 索引",
        "工程代价",
        "新索引支持广告实时新增、过期，并保留原有定向语义"
      ]
    ],
    "worked_problem": {
      "problem_title": "瓶颈转移：当打分吞吐继续提高，跨主机传输成为新瓶颈",
      "given_data": [
        "匹配和 Top-K 仍在独立主机时，中间候选需要跨机交换。"
      ],
      "steps": [
        "第一步：引入检索 MoE 优化模型打分。",
        "第二步：当打分吞吐提高，跨主机搬运候选列表占满网络。",
        "第三步：把匹配、打分和 Top-K 放到同一 GPU 服务器，大量中间候选留在本机。工程代价是重做 GPU 索引。"
      ],
      "verification": [
        "同机部署缓解了阶段间候选搬运带来的网络瓶颈。"
      ]
    }
  },
  "block3": {
    "is_theory": false,
    "boundary": {
      "theory_scope": "【系统重构】2026版扩展到执行链路物理同机。",
      "engineering_rule": "【实时更新】GPU 索引必须支持实时高频的增删改更新。",
      "measured_bound": "【2026 工程报告】生产流水线的吞吐与后续门控内核测试分别报告，详见长文与查证卡。"
    },
    "evidence_audits": []
  },
  "verified": true
}',
    core_mechanism = '检索 MoE 让候选广告调用相关的用户专家。融合打分减少 GPU 内部的中间结果写回。同机部署让匹配、打分和 Top-K 在同一台 GPU 服务器完成，减少跨主机候选搬运。'
WHERE id = 'sys_recsys_andromeda_2026';

COMMIT;
