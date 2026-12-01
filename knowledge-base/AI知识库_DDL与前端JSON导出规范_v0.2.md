# AI 知识库 SQLite 设计与前端 JSON 导出规范（v0.2）

> **配套文件**：可执行建表脚本见同目录 `ai_knowledge_schema.sql`；分类规范依据见 `AI领域知识分类总目录_v0.2.md`。

## 一、数据库设计核心思路（12 张表如何配合）

1. **目录导航层（`planets`, `domains`）**：后台 `domains` 严格存储 17 个一级领域及二/三级固定编号（如 `05.03.02`），并通过 `primary_planet_id` 映射到前台 `9` 颗主行星。

2. **实体分离层（`entities`, `entity_secondary_domains`）**：8 类实体全部落入 `entities`，通过计算列 `is_technical` 自动区分 **6 类技术实体**（`1`）与 **2 类背景实体**（`0`），保证技术概念与论文文献彻底分离。

3. **正交标注层（`entity_tech_dimensions`, `entity_historical_context`, `entity_meta_tags`）**：

   * 6 类技术实体通过 `entity_tech_dimensions` 强制标注 5 大维度，且显式标明 `lifecycle_phase`（`training` / `runtime` / `both`）。

   * 历史背景维度（`algorithm`, `data`, `compute`, `economy`, `society`, `institution`）存入 `entity_historical_context`，回答“为什么当时能发生”。

4. **演进与证据层（`entity_relations`, `evidence_benchmarks`, `glossary_terms`）**：

   * `entity_relations` 同时承接实体间的语义关系（如 `proposed_in`, `evaluates`）和横向科技树的可点击主干连线（`is_tech_tree_edge = 1`）。

   * `evidence_benchmarks` 严格记录数据集/环境口径、基线对照与不确定性说明。

5. **未来探查器预留层（`frontier_updates`, `hypotheses`）**：未来探查器抓到的增量动态直接以 `pending` 状态入库并挂载到 `target_entity_id` 和对应维度，人工确认（`verified`）后自动汇入前端视图。

6. **质量审计视图（`v_technical_entities_audit`）**：一键查出哪些技术实体漏填了 5 维标签或漏填了 `known_bottlenecks`（遗留瓶颈）。

## 二、前端渲染所需的 JSON 导出 Schema（L1–L4 四级按需加载）

为避免前端首屏加载臃肿，建议由 Python 导出脚本将 SQLite 数据静态编译为四类轻量化 JSON 文件供 `AI技术演化_星空与技术树.html` 按需读取：

### 1. `l1_universe.json`（首页星空 + 横向科技树骨架）

```
{
  "meta": {
    "version": "0.2",
    "evidence_cutoff": "2026-11-03",
    "generated_at": "2026-11-19T18:30:00+09:00"
  },
  "planets": [
    {
      "id": "p3_dl_arch",
      "slug": "deep-learning-architecture",
      "name": "深度学习与神经架构",
      "orbit_order": 3,
      "color_hex": "#60A5FA",
      "recent_pulse_count": 0,
      "satellites": [
        {
          "entity_id": "arch_lstm_1997",
          "name": "LSTM 门控记忆",
          "year": 1997,
          "primary_domain_code": "05.03.02"
        }
      ]
    }
  ],
  "tech_tree": {
    "nodes": [
      {
        "entity_id": "arch_transformer_2017",
        "name": "Transformer",
        "year": 2017,
        "planet_id": "p3_dl_arch",
        "primary_domain_code": "05.04",
        "short_summary": "以纯自注意力替代循环与卷积，实现全序列并行训练"
      }
    ],
    "edges": [
      {
        "edge_id": "edge_seq2seq_to_transformer",
        "source_id": "arch_lstm_1997",
        "target_id": "arch_transformer_2017",
        "title": "机器翻译怎样走到 Transformer？",
        "summary": "从倒序读入、软对齐到纯自注意力的中间试错"
      }
    ]
  }
}

```

### 2. `l2_planet_<slug>.json`（点击某主行星进入内部技术版图）

```
{
  "planet": {
    "id": "p7_agent_rag",
    "name": "检索、记忆与智能体工程",
    "mapped_domains": ["10", "11"]
  },
  "domain_tree": [
    {
      "code": "11.02",
      "name": "Agent Harness（智能体运行脚手架与工程控制）",
      "children": [
        {
          "code": "11.02.01",
          "name": "上下文工程",
          "entities": [
            {
              "id": "sys_agent_harness_2025",
              "name": "Agent Harness 工程",
              "entity_type": "system_tool",
              "year_start": 2025,
              "primary_dimensions": ["D4_perception_memory_control"],
              "has_frontier_updates": true
            }
          ]
        }
      ]
    }
  ]
}

```

### 3. `l3_entity_<id>.json`（原子技术深度卡片）

```
{
  "id": "arch_transformer_2017",
  "entity_type": "model_architecture",
  "name": "Transformer 架构",
  "display_date": "2017-06",
  "primary_domain": { "code": "05.04", "name": "注意力机制与 Transformer 架构" },
  "secondary_domains": [{ "code": "06.02", "name": "机器翻译演进脉络" }],
  "core_narrative": {
    "problem_origin": "RNN/LSTM 必须按时间步串行计算，长序列下并行度低且远距离依赖路径过长。",
    "core_mechanism": "完全抛弃循环结构，用缩放点积自注意力在常数步内直接关联序列任意两词，并用位置编码保留词序。",
    "worked_example": {
      "type": "attention_slider_demo",
      "prompt_sentence": "The animal didn't cross the street because it was too tired.",
      "interactive_config": { "default_token": "it", "layer": 5 }
    },
    "known_bottlenecks": "标准自注意力的计算与显存复杂度随序列长度 N 呈 O(N^2) 平方增长。"
  },
  "tech_dimensions": [
    {
      "dimension": "D1_representation_architecture",
      "role_weight": "primary",
      "lifecycle_phase": "both",
      "change_summary": "用多头自注意力 + 残差 + LayerNorm 替代循环隐藏状态"
    },
    {
      "dimension": "D3_learning_reasoning_planning",
      "role_weight": "secondary",
      "lifecycle_phase": "training",
      "change_summary": "支持训练期全序列并行梯度计算"
    }
  ],
  "historical_context": [
    {
      "driver_dim": "compute",
      "context_note": "2017 年多 GPU/TPU 集群普及，使大规模并行矩阵乘法远比串行时间步更具硬件优势。"
    }
  ],
  "literature": [
    {
      "id": "lit_vaswani_2017",
      "title": "Attention Is All You Need",
      "year": 2017,
      "source_url": "https://arxiv.org/abs/1706.03762"
    }
  ],
  "benchmarks": [
    {
      "dataset_or_env": "WMT14 En-De",
      "metric_name": "BLEU",
      "baseline_label": "GNMT+RL",
      "baseline_value": "24.6",
      "reported_value": "28.4 (Big)",
      "compute_budget": "8x P100 GPUs, 3.5 days",
      "scope_type": "benchmark",
      "uncertainty_note": "原论文英法子集与附录部分训练步数口径存在微调差异"
    }
  ],
  "glossary_terms": [
    {
      "id": "term_self_attention",
      "term": "自注意力",
      "short_tooltip": "让句子里的每个词直接计算与其他所有词的相关权重，一步拉近远距离语义联系。"
    }
  ],
  "frontier_updates": []
}

```

### 4. `l4_edge_<id>.json`（科技树因果连线深度档案）

```
{
  "edge_id": "edge_seq2seq_to_transformer",
  "title": "机器翻译怎样走到 Transformer？",
  "source": { "id": "arch_lstm_1997", "name": "LSTM / Seq2Seq" },
  "target": { "id": "arch_transformer_2017", "name": "Transformer" },
  "intermediate_chain": [
    { "step": 1, "label": "短语统计翻译 (SMT)", "bottleneck": "人工对齐特征与长距调序困难" },
    { "step": 2, "label": "Seq2Seq 倒序读入", "bottleneck": "整句压进定长向量导致长句信息丢失" },
    { "step": 3, "label": "Bahdanau 软对齐注意力", "bottleneck": "保留了 RNN 串行瓶颈，训练吞吐受限" }
  ],
  "narrative_md": "完整连线长文内容...",
  "interactive_json": { "type": "translation_attention_weights", "pairs": ["fr-en"] },
  "references": ["lit_sutskever_2014", "lit_bahdanau_2014", "lit_vaswani_2017"]
}

```