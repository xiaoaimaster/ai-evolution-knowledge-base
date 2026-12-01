#!/usr/bin/env python3
"""
Seed Retrieval, Memory & Agent Engineering Planet (p7_agent_rag) into SQLite.
Covers 10.01-10.03 (IR & RAG) and 11.01-11.05 (Agent, Harness, MCP, Memory, Multi-Agent):
8 V1.0 nodes + 7 relations + benchmarks + 4-chapter AGENT_RAG_PLANET_STORY.
"""

import argparse
import json
import sqlite3
from pathlib import Path

DEFAULT_DB = Path("/tmp/test_ml_full.db")


def _make_entity(
    eid, etype, name, aliases, year, date_str, primary_domain,
    problem, mechanism, worked_example, bottlenecks, maturity,
    is_l1_sat, is_tree_node, secondary_domains, tech_dims, hist_ctx, lit_id
):
    we = dict(worked_example)
    we["verified"] = True
    return {
        "id": eid,
        "entity_type": etype,
        "name": name,
        "aliases_json": json.dumps(aliases, ensure_ascii=False),
        "year_start": year,
        "display_date": date_str,
        "primary_domain_code": primary_domain,
        "problem_origin": problem,
        "core_mechanism": mechanism,
        "worked_example_json": json.dumps(we, ensure_ascii=False),
        "known_bottlenecks": bottlenecks,
        "maturity_stage": maturity,
        "is_l1_satellite": is_l1_sat,
        "is_tech_tree_node": is_tree_node,
        "secondary_domains": secondary_domains,
        "tech_dimensions": tech_dims,
        "historical_context": hist_ctx,
        "literature_id": lit_id,
    }


LITERATURES = [
    (
        "lit_robertson_1994_bm25",
        "Robertson et al. (1994, TREC-3) Okapi at TREC-3 (BM25)",
        1994, "1994-11", "10.01",
        "https://www.microsoft.com/en-us/research/publication/okapi-at-trec-3/",
        "Robertson, S. E., Walker, S., Jones, S., Hancock-Beaulieu, M. M., & Gatford, M. (1994). Okapi at TREC-3. Proceedings of TREC-3.",
    ),
    (
        "lit_malkov_2018_hnsw",
        "Malkov & Yashunin (2016/2020, IEEE TPAMI) Efficient and Robust ANNS Using HNSW Graphs",
        2018, "2016-03", "10.02",
        "https://arxiv.org/abs/1603.09320",
        "Malkov, Y. A., & Yashunin, D. A. (2020). Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs. IEEE TPAMI, 42(4), 824–836.",
    ),
    (
        "lit_lewis_2020_rag",
        "Lewis et al. (2020, NeurIPS) Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        2020, "2020-05", "10.03",
        "https://arxiv.org/abs/2005.11401",
        "Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS.",
    ),
    (
        "lit_yao_2022_react",
        "Yao et al. (2022/2023, ICLR) ReAct: Synergizing Reasoning and Acting in Language Models",
        2022, "2022-10", "11.01",
        "https://arxiv.org/abs/2210.03629",
        "Yao, S., et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. ICLR.",
    ),
    (
        "lit_packer_2023_memgpt",
        "Packer et al. (2023) MemGPT: Towards LLMs as Operating Systems",
        2023, "2023-10", "11.04",
        "https://arxiv.org/abs/2310.08560",
        "Packer, C., Wooders, S., Lin, K., Fang, V., Patil, S. G., Stoica, I., & Gonzalez, J. E. (2023). MemGPT: Towards LLMs as Operating Systems. arXiv:2310.08560.",
    ),
    (
        "lit_anthropic_2024_mcp",
        "Anthropic (2024) Model Context Protocol (MCP) Open Specification",
        2024, "2024-11", "11.03",
        "https://www.anthropic.com/news/model-context-protocol",
        "Anthropic (2024). Introducing the Model Context Protocol. https://modelcontextprotocol.io/specification/2025-06-18",
    ),
]

TECH_ENTITIES = [
    _make_entity(
        "algo_bm25_1994", "algorithm_method",
        "Okapi BM25 概率词法检索",
        ["BM25", "Okapi BM25", "Lexical Retrieval"],
        1994, "1994-11", "10.01",
        "朴素 TF-IDF 按词频线性累加打分，导致堆砌几十次关键词的“作弊长文档”得分虚高，且长文档天然比短文档更容易命中更多词项。",
        "在概率检索框架中引入两个核心非线性调节：用 k₁ 控制词频（TF）的边际饱和上限（词频再高也趋近于 1+k₁ 的封顶），并用 b 控制文档长度相对语料平均长度 avgdl 的归一化惩罚，配合逆文档频率 IDF 精准衡量词项稀有度。",
        {
            "what_it_is": "它是**统治现代搜索引擎与混合检索（Hybrid Search）词汇路至今的经典概率排序公式**（Robertson et al., TREC-3 1994）。",
            "what_it_does": "对精确专有名词、型号编号、错误码与罕见术语实现毫秒级倒排索引精准召回，与向量语义检索形成不可替代的互补。",
            "block2": {
                "core_question": "BM25 怎样通过参数 k₁ 防止关键词堆砌刷分，又怎样用参数 b 消除长文档天然占便宜？",
                "diagram": "rag_bm25_curve",
                "formula_groups": [{"name": "公式组 1：Okapi BM25 词频饱和与长度归一化打分项", "math_key": "rag_bm25_score", "note": "当 b=0.75、k₁=1.2（Lucene 默认值）时，词频 tf 趋于无穷大时饱和因子上限为 k₁+1 = 2.2，彻底封死堆词刷分空间。"}],
                "symbol_table": [
                    ["k₁ (默认 1.2)", "词频饱和调节参数", "控制出现多次的词还能带来多少额外增益；上限封顶为 k₁+1"],
                    ["b (默认 0.75)", "文档长度归一化参数", "b=1 完全按长度比例惩罚长文档，b=0 完全忽略文档长度"],
                    ["IDF(q_i)", "逆文档频率权重", "越罕见的技术术语权重越高，常见停用词权重趋近 0"],
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：验证 BM25 在词频暴涨 10 倍时的边际饱和效应",
                    "given_data": ["文档长度 |d| 等于语料平均长度 avgdl（故 |d|/avgdl = 1），取标准参数 k₁ = 1.2, b = 0.75，某查询词 IDF = 2.0", "对比该词在文档中出现 tf = 3 次 与 堆砌至 tf = 30 次 的得分差异"],
                    "steps": [
                        "第一步（计算 tf = 3 时的 BM25 词频因子）：3 × (1.2 + 1) / (3 + 1.2 × 1) = 6.6 / 4.2 ≈ 1.571；乘以 IDF=2.0 得 3.142。",
                        "第二步（计算 tf = 30 时的 BM25 词频因子）：30 × 2.2 / (30 + 1.2) = 66.0 / 31.2 ≈ 2.115；乘以 IDF=2.0 得 4.231。",
                        "第三步（对比饱和收益）：词频暴涨 **10 倍**（3 → 30），朴素线性 TF 得分会暴涨 10 倍，而 BM25 得分仅增加 34.7%（永远无法突破理论上限 2.2 × 2.0 = 4.40）。",
                    ],
                    "verification": [
                        "长度惩罚校验：若文档长度翻倍（|d|/avgdl = 2），分母调节项变为 1.2 × (0.25 + 0.75×2) = 2.10，合理压低长文虚高得分。",
                        "工业互补价值：在 RAG 中遇到精确产品型号“RTX-4090D”或报错码“ERR_503”时，BM25 往往比稠密向量检索更准。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【精确词法匹配极强 vs 无法跨越同义词鸿沟】BM25 只认字面词项重叠，面对“手机发烫”与“设备过热”这类无共同字面的语义等价表达会完全漏检（Vocabulary Mismatch）。",
                    "engineering_rule": "【工程经验】生产级 RAG 很少单用纯向量检索，标配是 **BM25（词法）+ 稠密向量（语义）双路召回**，再用倒数排名融合（RRF）与交叉编码器重排（Reranker）。",
                    "measured_bound": "【经典实测口径（Robertson et al., 1994 TREC-3）】在 TREC-3 大规模信息检索评测中，引入词频饱和与接近 0.75 文档长度归一化参数的 Okapi BM25 成为概率检索标准，至今仍是 Apache Lucene / Elasticsearch 的默认相关性排序函数（k₁=1.2, b=0.75）。",
                },
                "control_intro": "调优 BM25 检索质量的两个核心控制项：",
                "control_table": [
                    ["分词器粒度 (中文分词 vs N-gram)", "专有名词召回率", "决定索引词项如何切分", "中文按单字切 → 丢词组语义", "专业词典分词 + 字符 2-gram → 兼顾新词与术语"],
                    ["长度归一化参数 b (0–1)", "长短文档公平性", "短摘要 vs 长技术手册混排时的偏置", "b=0 → 几十页长 PDF 霸榜", "b≈0.75 → 长短文档按信息密度公平竞争"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：中文 RAG 直接套用英文空格分词跑 BM25", "wrong": "未接中文分词器直接按空格切分中文文档建倒排索引。", "consequence": "整句话被当成一个超长词项，BM25 召回率几乎为零。", "fix": "接入 jieba/pkuseg 或双字 N-gram 混合索引。"},
                    {"title": "翻车坑 ②：用纯向量检索彻底取代 BM25 处理代码/工单库", "wrong": "去掉词法索引，只靠 Embedding 查错误码与函数名。", "consequence": "向量模型对“ERR_1042”和“ERR_1043”给出极高相似度，张冠李戴。", "fix": "采用 BM25 + 向量混合检索（Hybrid Search + RRF）。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Robertson 等（1994，TREC-3）", "dataset_task": "【① 任务】TREC-3 Ad-hoc 大规模文本检索排序评测。", "baseline": "【② 基线】对比早期的 Robertson–Spärck Jones 概率模型与线性 TF-IDF。", "result": "【③ 结果】BM25 通过词频饱和与 b≈0.75 文档长度归一化显著提升排序相关性，沿用为 Lucene/ES 默认打分。", "env": "【④ 形式】1994 年 TREC-3 经典论文（后在 2009 FnTIR 系统总结）。", "limitation": "【⑤ 局限】纯词袋字面匹配无法捕捉同义改写与跨语种语义关联。"}],
            },
        },
        "纯字面词袋匹配无法识别同义词改写（语义鸿沟），需与稠密向量检索互补。",
        "production", 1, 1, [("10.02", "与 HNSW 向量索引构成混合检索另一极")],
        [("D1_representation_architecture", "primary", "both", "线性累加词频 TF-IDF", "词频非线性饱和 k₁ + 文档长度归一化 b", "彻底解决长文档占优与关键词堆砌问题，成为工业词法检索基石。")],
        [("economy", "支撑全球搜索引擎（Elasticsearch/Lucene）与现代 RAG 混合检索底座。")],
        "lit_robertson_1994_bm25",
    ),

    _make_entity(
        "algo_hnsw_2018", "algorithm_method",
        "HNSW 分层可导航小世界图向量索引",
        ["HNSW", "Vector Index", "ANNS"],
        2018, "2016-03", "10.02",
        "稠密向量把“设备过热”和“手机发烫”映射到相近位置，但在百万乃至亿级 1536 维向量库里做暴力精确余弦扫描（Flat Scan）延迟高达数百毫秒至数秒，无法支撑实时检索。",
        "借鉴跳表（Skip List）思想构建多层近邻图：高层节点稀疏且连线跨度大（负责快速粗定位“高速路”），底层（Layer 0）包含全部向量且连线密集（负责精细近邻搜索）；检索时从顶层入口贪心下降至底层，以极少距离计算实现 O(log N) 近似最近邻检索。",
        {
            "what_it_is": "它是**当今绝大多数工业级向量数据库默认采用的高召回低延迟图索引算法**（Malkov & Yashunin, 2016/2020 TPAMI）。",
            "what_it_does": "把千万级高维语义向量的检索时间从秒级暴力扫描压缩至数毫秒，同时保持 95%–99% 以上的 Top-K 召回率。",
            "block2": {
                "core_question": "HNSW 为什么像“高速公路 + 城市街道”一样分层建图？参数 M 和 efSearch 分别控制什么？",
                "diagram": "rag_hnsw_layers",
                "formula_groups": [{"name": "公式组 1：HNSW 节点最高层数指数衰减分布", "math_key": "rag_hnsw_level", "note": "插入新向量时按指数衰减概率抽取其所在最高层 ℓ = floor(-ln(uniform(0,1)) × m_L)，保证高层节点呈指数级稀疏。"}],
                "symbol_table": [
                    ["M (默认 16–32)", "每个节点在每层的最大邻居边数", "决定图连通度、内存占用与索引构建速度"],
                    ["efSearch", "查询期动态候选队列长度", "推理时可随时调大换更高召回率，无需重建索引"],
                    ["RRF (倒数排名融合)", "1 / (k + rank) 混合融合", "把 BM25 词法排名与 HNSW 向量排名无量纲平滑合并"],
                ],
                "worked_problem": {
                    "problem_title": "完整检索推演：一次 HNSW 逐层贪心下降与底层束搜索过程",
                    "given_data": ["共 3 层图（Layer 2 入口点 A，Layer 1 含 A/B/C，Layer 0 含全部向量）；查询向量 q 到各点距离：d(q,A)=0.85, d(q,B)=0.42, d(q,C)=0.35, d(q,D)=0.18, d(q,E)=0.22"],
                    "steps": [
                        "第一步（Layer 2 贪心粗定位）：从入口点 A 出发，检查 A 在 Layer 2 的邻居，若无更近节点则锁定当前局部最优点 A，并垂直降入 Layer 1。",
                        "第二步（Layer 1 中距跳跃）：从 A 出发访问邻居 B (0.42 < 0.85) 与 C (0.35 < 0.42)，贪心走到 C 后再降入 Layer 0。",
                        "第三步（Layer 0 精确近邻搜索）：在全量层以 C 为起点展开 efSearch=4 的局部优先队列，迅速发现 D (0.18) 与 E (0.22)——总共仅计算 5 次距离即命中 Top-2，而无需扫描全库。",
                    ],
                    "verification": [
                        "复杂度缩放校验：HNSW 在 N 个向量上查询复杂度近似 O(log N)，比暴力扫描 O(N) 快几个数量级。",
                        "混合检索延伸（RRF 融合）：在生产中若将 BM25（第1/第5名）与 HNSW（第10/第2名）用 RRF 1/(60+rank) 融合，两路均靠前的文档总分 0.03151 会高于单路第一的 0.03068。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【毫秒级高召回 vs 内存占用高与动态删除碎片】HNSW 需要将图连接与向量常驻 RAM 才能跑出极致低延迟（100 万条 1536 维 FP32 向量仅原始向量就占 ~6 GB，加上图边表常超 8–10 GB），且频繁删除更新会造成图连通性退化。",
                    "engineering_rule": "【工程经验】内存充裕的千万级在线语义检索首选 HNSW（配合 SQ8/Binary 量化降本）；十亿级低成本归档库则常采用磁盘混合索引（DiskANN）或倒排量化（IVF-PQ）。",
                    "measured_bound": "【经典实测口径（Malkov & Yashunin, 2016/2020 TPAMI, arXiv:1603.09320）】在 SIFT1M、GIST1M、Deep1M 等高维基准上，HNSW 在 95%+ 召回率区间相比早期 NSW、LSH 与树索引实现数量级更高的每秒查询吞吐（QPS），且无需额外粗排辅助结构。",
                },
                "control_intro": "运维 HNSW 向量索引时的两个核心控制旋钮：",
                "control_table": [
                    ["构图连接度 M & efConstruction", "索引内存 vs 召回上限", "M 越大每节点边越多（默认 16–32）", "M 过小（如 4）→ 高维聚类数据易陷入局部死胡同", "M 过大（如 64）→ 内存与建库时间暴涨"],
                    ["查询宽度 efSearch", "毫秒延迟 vs 召回率", "查询期维护的动态优先队列大小", "efSearch < topK → 漏掉大量近邻", "按需调高 efSearch → 不重建索引即可换取 99% 召回"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：带高选择性元数据过滤（Pre/Post-Filter）时直接跑默认 HNSW", "wrong": "先用 HNSW 找全局 Top-10，再过滤 `year == 2026`。", "consequence": "全局 Top-10 里可能一条都不满足过滤条件，直接返回空结果。", "fix": "使用支持过滤感知图遍历（Filtered HNSW）的向量库或先按低基数分区再检索。"},
                    {"title": "翻车坑 ②：低估图边表与 FP32 向量内存导致 OOM", "wrong": "按 1536×4B 算完向量大小就买刚好大小的内存服务器。", "consequence": "忽略图邻接表与系统开销，索引加载直接 OOM。", "fix": "预留 1.5–2× 内存冗余或启用 SQ8/FP16 量化。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Malkov & Yashunin（2016/2020，IEEE TPAMI / arXiv:1603.09320）", "dataset_task": "【① 任务】SIFT1M、GIST1M、GloVe 等百万至亿级高维近似最近邻检索（ANNS）。", "baseline": "【② 基线】对比单层 NSW、KD-Tree/FLANN、LSH 与 Annoy。", "result": "【③ 结果】在高召回率区间实现最高 QPS 与对数级复杂度缩放，成为主流向量数据库默认图索引。", "env": "【④ 形式】2016 arXiv / 2020 TPAMI 经典论文（支撑 Milvus、Qdrant、pgvector、Faiss）。", "limitation": "【⑤ 局限】纯内存驻留成本较高，且海量动态删除需要定期图压缩重建。"}],
            },
        },
        "图拓扑与向量常驻内存成本较高，且带极窄元数据过滤条件时容易出现过滤后结果不足。",
        "production", 1, 1, [("10.03", "为 RAG 提供毫秒级非参数语义记忆召回底座")],
        [("D1_representation_architecture", "primary", "both", "O(N) 暴力扫描或易在高维退化的树/LSH 索引", "指数衰减分层可导航小世界图（HNSW）", "在高维语义空间实现 95%+ 召回下的毫秒级近似近邻检索。")],
        [("economy", "成为现代向量数据库与 RAG 语义检索引擎的事实标准索引结构。")],
        "lit_malkov_2018_hnsw",
    ),

    _make_entity(
        "model_rag_2020", "model_architecture",
        "RAG 检索增强生成 (Retrieval-Augmented Generation)",
        ["RAG", "Non-Parametric Memory", "Grounded Generation"],
        2020, "2020-05", "10.03",
        "纯靠预训练权重（参数化记忆）的大模型存在三大死结：知识停留在训练截止日期无法实时更新、冷门事实极易一本正经地产生幻觉、且无法给出可核查的原文出处。",
        "将模型记忆拆成“参数化权重（负责语言推理）”与“非参数外挂索引（负责实时可更新事实）”两部分：先由神经检索器从外部向量库召回 Top-K 相关文档片段，再将片段作为条件上下文拼接进生成器，从而输出有据可查、可随时替换知识库的回答。",
        {
            "what_it_is": "它是**连接外部动态知识库与大模型推理、抑制幻觉并实现引文溯源的现代架构标准**（Lewis et al., NeurIPS 2020）。",
            "what_it_does": "无需重新微调模型权重，即可通过更新外部索引实时刷新事实知识，并支持按块引用（10.03.01 Chunking）、图谱增强（10.03.02 GraphRAG）与引文核查（10.03.03）。",
            "block2": {
                "core_question": "原版 RAG-Sequence 与 RAG-Token 有何区别？为什么生产系统必须把长文档切块（Chunking）并控制 Top-K 预算？",
                "diagram": "rag_pipeline_arch",
                "formula_groups": [{"name": "公式组 1：RAG-Sequence 潜在文档边缘化生成概率", "math_key": "rag_marginal_prob", "note": "将检索到的 Top-K 文档 z 视为潜变量，对每篇文档的检索概率 p_η(z|x) 与生成整句条件概率 p_θ(y|x,z) 乘积求和。"}],
                "symbol_table": [
                    ["p_η(z | x)", "非参数检索器概率（DPR/向量匹配）", "从千万级文档索引中快速召回 Top-K 最相关证据片段"],
                    ["Chunking (分块)", "如 512 Token + 64 重叠窗口", "平衡单块语义完整性与检索粒度，避免无关噪声淹没焦点"],
                    ["Grounding / Citation", "引文溯源与幻觉约束", "强迫模型仅依据检索证据作答并标注来源链接"],
                ],
                "worked_problem": {
                    "problem_title": "完整概率与预算推演：计算 RAG-Sequence 对 Top-2 证据文档的边缘生成概率",
                    "given_data": ["问题 x 经向量检索召回 2 篇文档 z₁, z₂，检索权重分别为 p_η(z₁|x) = 0.70, p_η(z₂|x) = 0.30", "给定 z₁ 生成目标答案 y 的概率为 0.60，给定 z₂ 生成 y 的概率为 0.20"],
                    "steps": [
                        "第一步（计算各证据分支贡献）：z₁ 分支 = 0.70 × 0.60 = 0.42；z₂ 分支 = 0.30 × 0.20 = 0.06。",
                        "第二步（边缘化求和得最终生成概率）：P(y | x) = 0.42 + 0.06 = 0.48。",
                        "第三步（理解工程上下文拼接演进）：现代长上下文 LLM 工程中常直接将 Top-K（如 K=5）分块拼入同一 Prompt 做联合交叉推理，并辅以 Reranker 精排压低无关块。",
                    ],
                    "verification": [
                        "知识热更新优势：只需替换或增量写入向量库里的文档 z，无需对 LLM 做任何梯度训练，答案立刻更新。",
                        "经典性能印证：2020 年原论文在 Natural Questions、TriviaQA 与 WebQuestions 三大开放域问答上刷新 SOTA，生成结果更具体且事实性更强。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【实时可更新 + 可溯源 vs 跨文档全局归纳弱】标准分块 Top-K RAG 擅长定位局部具体事实，但面对“总结全库 1,000 份财报的共性趋势”这种全局聚合问题无能为力（需借助 10.03.02 GraphRAG 社区摘要解决），且“垃圾进、垃圾出”高度依赖前期解析与分块质量。",
                    "engineering_rule": "【工程经验】工业级 RAG 的 80% 瓶颈不在大模型本身，而在**PDF/表格解析、Chunking 分块策略（10.03.01）、混合召回+重排、以及强制引文校验（10.03.03）**。",
                    "measured_bound": "【经典实测口径（Lewis et al., 2020 NeurIPS / arXiv:2005.11401）】以预训练 BART-Large 为参数记忆、Wikipedia 稠密向量索引（DPR）为非参数记忆，RAG 在 Natural Questions、WebQuestions 与 CuratedTrec 三项开放域问答上刷新当时 SOTA，并证明在知识密集型生成任务上事实性显著高于纯参数化 seq2seq 基线。",
                },
                "control_intro": "搭建生产级 RAG 管线时的两个核心控制点：",
                "control_table": [
                    ["Chunk 大小与 Overlap (10.03.01)", "检索粒度 vs 上下文完整", "切分文档时的块长与重叠字数", "块过小（100字）→ 丢上下文主语", "块过大（2000字）→ 稀释向量均值导致召回下降"],
                    ["召回 Top-K + Reranker 精排", "召回率 vs 迷失中间效应", "先粗召回 50 块再用交叉编码器精排取前 5", "无重排直接塞 20 块 → 关键证据被淹没", "粗召 + Reranker 精排前 5 → 精度与信噪比双升"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：PDF 双栏排版与跨页表格直接按固定字符数暴力截断", "wrong": "用简单文本提取 + 固定每 500 字符硬切。", "consequence": "表格表头与数值分离、双栏左右串行，大模型读到残缺碎片开始胡编。", "fix": "采用版面感知解析器（保留 Markdown 表格与标题层级）做语义/结构分块。"},
                    {"title": "翻车坑 ②：检索为空或证据冲突时不拒绝作答", "wrong": "不管召回相似度多低，一律塞给模型让它回答。", "consequence": "模型退回参数记忆瞎编，却挂着“来自知识库”的伪引文。", "fix": "设置重排相关性阈值，低于阈值明确回复“未检索到依据”。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Lewis 等（2020，NeurIPS / arXiv:2005.11401）", "dataset_task": "【① 任务】Natural Questions、TriviaQA、WebQuestions、CuratedTrec 开放域问答与事实核查（FEVER）。", "baseline": "【② 基线】对比纯参数闭卷 T5/BART 以及专用抽取式 DPR-Reader 架构。", "result": "【③ 结果】在三项开放域问答刷新 SOTA，生成结果比纯参数基线更具体、事实更准确且具备来源可追溯性。", "env": "【④ 形式】2020 年 NeurIPS 经典论文（正式确立 RAG 命名与双记忆范式）。", "limitation": "【⑤ 局限】Top-K 局部检索对跨全库全局总结任务较弱（后续由 GraphRAG 补足），且检索错误会传导至生成端。"}],
            },
        },
        "强依赖文档解析与分块质量，局部 Top-K 召回难以胜任全局跨文档归纳，且检索噪声会直接诱发生成幻觉。",
        "production", 1, 0, [("10.03.01", "文档解析、分块策略与元数据过滤"), ("10.03.02", "GraphRAG 全局图谱社区摘要扩展"), ("10.03.03", "引文溯源与幻觉抑制机制")],
        [("D1_representation_architecture", "primary", "both", "纯参数化闭卷权重记忆", "参数化生成模型 + 非参数动态向量索引（RAG）", "使大模型知识可实时热更新、可引文溯源，大幅压低事实幻觉。")],
        [("algorithm", "成为企业级知识库问答与大模型落地应用最核心的基础架构。")],
        "lit_lewis_2020_rag",
    ),

    _make_entity(
        "paradigm_react_2022", "algorithm_method",
        "ReAct 推理与行动交错范式 (Reason + Act)",
        ["ReAct", "Thought-Action-Observation", "Agent Loop"],
        2022, "2022-10", "11.01",
        "纯思维链（CoT）只在大模型内部自言自语，一旦遇到自身不知道的最新事实或中间计算错误，就会把错误推理一路放大（幻觉传播）；而纯行动模型又缺乏多步规划与异常恢复能力。",
        "让大语言模型在同一个生成轨迹中交替输出“思考（Thought）”与“行动（Action）”，外部环境执行行动后把真实“观察（Observation）”写回上下文，驱动下一轮思考——用外部世界事实随时校准内部推理，用内部推理动态规划下一步工具调用。",
        {
            "what_it_is": "它是**奠定现代 AI Agent“思考—行动—观察”核心运行循环的基石范式**（Yao et al., 2022 / ICLR 2023）。",
            "what_it_does": "把大语言模型从“单次问答机器”升级为能够查资料、调工具、看报错并自我修正的闭环行动智能体。",
            "block2": {
                "core_question": "ReAct 为什么比“纯 CoT 推理”幻觉少得多，又怎样在多步失败时自我纠偏？",
                "diagram": "agent_react_loop",
                "formula_groups": [{"name": "公式组 1：ReAct 历史轨迹条件策略分布", "math_key": "agent_react_policy", "note": "第 t 步的思考或行动 a_t 条件于完整历史上下文 c_t = (o₁, a₁, ..., o_{t-1}, a_{t-1}, o_t)，外部真实观测 o_t 持续锚定推理不跑偏。"}],
                "symbol_table": [
                    ["Thought (思考)", "内部推理与子目标拆解", "决定现在缺什么信息、该调哪个工具、如何解释上一步结果"],
                    ["Action (行动)", "外部环境交互/工具调用", "发出结构化搜索、代码执行或 API 请求"],
                    ["Observation (观察)", "外部真实环境返回结果", "打破纯内部推理封闭性，把真实事实或报错写回上下文"],
                ],
                "worked_problem": {
                    "problem_title": "完整循环推演：追踪 ReAct 3 步闭环解决 HotpotQA 多跳事实问答",
                    "given_data": ["问题：“Apple Remote 最早兼容的设备除了 Front Row 之外，还兼容哪款 2006 年发布的电脑？”（纯 CoT 容易记混年份）"],
                    "steps": [
                        "第一步（Thought 1 → Action 1）：思考“需要先查 Apple Remote 兼容列表”，执行 Action `Search[Apple Remote]`，获得 Observation 提及“Front Row 与 iMac / MacBook Pro”。",
                        "第二步（Thought 2 → Action 2）：思考“需核实哪款机型在 2006 年初发布”，执行 Action `Search[MacBook Pro 2006]`，获得 Observation 确认发布时间为 2006 年 1 月。",
                        "第三步（Thought 3 → Finish）：外部观察互相印证后，输出最终确定答案——检索能提供可核对的证据，但检索失败仍可能使推理偏离（原论文 §3.3 给出了检索失败导致推理出错的案例）。",
                    ],
                    "verification": [
                        "幻觉抑制机制校验：原论文在 HotpotQA 上证实，CoT 虽然推理流畅但 56% 的失败源自事实幻觉；ReAct 借助外部维基检索显著压低了幻觉率。",
                        "与 CoT 互补性：当 ReAct 因检索无果卡住时切换回 CoT（ReAct + CoT-SC）可进一步刷新多跳问答最佳成绩。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【外部接地纠错强 vs 串行多轮延迟与上下文膨胀】ReAct 每走一步都要经历一次 LLM 推理 + 外部工具等待，多步串行延迟叠加；且把每次工具冗长返回原封不动写回上下文，极易在十余步后撑爆上下文或诱发死循环重复调用。",
                    "engineering_rule": "【工程经验】现代 Agent 普遍以 ReAct（配合原生 Function Calling）为底层循环，但必须在外部套上 **Agent Harness（11.02）** 限制最大步数、压缩工具返回内容、并发派发独立工具调用。",
                    "measured_bound": "【经典实测口径（Yao et al., 2022/2023 ICLR, arXiv:2210.03629）】在 HotpotQA 与 FEVER 知识推理基准上，ReAct 显著克服了 CoT 的事实幻觉问题；在 ALFWorld 与 WebShop 交互式决策基准上，ReAct 分别超越模仿学习/强化学习基线 34% 与 10% 的绝对成功率。",
                },
                "control_intro": "控制 ReAct 智能体循环稳定性的两个核心旋钮：",
                "control_table": [
                    ["最大步数上限 (Max Steps)", "防死循环成本失控", "限制 Thought-Action 最大迭代轮次", "不设上限 → 工具报错时陷入无限重试烧光 Token", "设合理上限（如 10–25 步）+ 超限优雅收尾"],
                    ["观测摘要与截断 (Observation)", "防上下文污染", "只保留工具返回的关键字段而非整页 HTML", "原始 50KB 网页直接塞回 → 淹没任务目标", "提取摘要/核心行再写回 → 保持推理清晰聚焦"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：放任 ReAct 在同一错误参数上无限循环重试", "wrong": "工具返回“参数格式错误”后，模型连续 15 轮发出完全相同的 Action。", "consequence": "白白烧掉数万 Token 且任务永远卡死。", "fix": "在 Harness 层检测重复相同工具调用或连续报错，强制注入纠偏提示或触发回退。"},
                    {"title": "翻车坑 ②：能并行调用的多个独立查询串行跑 ReAct", "wrong": "查 5 个城市的天气也分成 5 轮 ReAct 串行等待。", "consequence": "端到端延迟暴增 5 倍。", "fix": "支持单轮并行工具调用（Parallel Tool Calling）或派发子智能体。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Yao 等（2022/2023，ICLR / arXiv:2210.03629）", "dataset_task": "【① 任务】HotpotQA、FEVER 多跳推理与 ALFWorld、WebShop 交互式环境决策。", "baseline": "【② 基线】对比标准提示、CoT（纯思考）、Act-only（纯行动）及 IL/RL 基线。", "result": "【③ 结果】在 ALFWorld 与 WebShop 成功率绝对提升 34% 与 10%，在 HotpotQA/FEVER 上有效抑制 CoT 事实幻觉。", "env": "【④ 形式】2023 年 ICLR 经典论文（现代所有工具调用 Agent 的基础循环）。", "limitation": "【⑤ 局限】纯串行多步交互延迟较高，且上下文随轨迹线性增长需要外部 Harness 治理。"}],
            },
        },
        "多步串行循环延迟较高，且冗长工具返回会迅速膨胀上下文，缺乏外部脚手架约束时易在报错上陷入死循环。",
        "production", 1, 0, [("06.06", "CoT 内部推理走向外部环境交互的自然延伸")],
        [("D2_task_objective_constraint", "primary", "runtime", "纯内部封闭思维链（CoT）或无思考盲目动作", "Thought-Action-Observation 交错闭环", "用外部真实观测实时校准内部推理，奠定现代工具智能体标准循环。")],
        [("algorithm", "成为所有 LLM Agent 与编码助手（如 Devin/Cursor/Claude Code）的底层执行循环。")],
        "lit_yao_2022_react",
    ),

    _make_entity(
        "arch_agent_harness_2024", "system_tool",
        "Agent Harness 智能体运行脚手架与护栏工程",
        ["Agent Harness", "Context Engineering", "Sandbox & Guardrails"],
        2024, "2024-06", "11.02",
        "裸跑一个只会输出 ReAct 的大模型离生产可用还差很远：模型可能把几百 KB 日志全塞进上下文导致降智，可能在终端里误删文件、越权发邮件，或在网络超时/工具报错时直接崩溃。",
        "在底层 LLM 循环外围构建一套确定性的系统工程脚手架（Harness）：① **上下文工程（11.02.01）**：预算分配、工具结果裁剪与历史压缩；② **沙盒隔离与确认门控（11.02.02）**：容器隔离执行、只读/读写权限分级及高危操作人工确认卡；③ **重试回退与护栏（11.02.03）**：指数退避重试、循环熔断与输出 schema 校验。",
        {
            "what_it_is": "它是**把“脆弱的提示词 Demo”变成“可靠生产级 AI 系统”的核心工程基础设施**。",
            "what_it_does": "管住上下文信噪比、兜住代码与文件操作安全底线，并在工具失败或超时时自动恢复或优雅降级。",
            "block2": {
                "core_question": "为什么说“模型决定上限，Harness 决定工程下限”？一套可靠的运行脚手架怎样分配上下文预算与执行安全门控？",
                "diagram": "agent_harness_layers",
                "formula_groups": [{"name": "公式组 1：Agent 上下文窗口预算分配约束", "math_key": "agent_ctx_budget", "note": "系统指令、工具定义、记忆摘要、当前轨迹与预留输出空间之和必须严格小于模型上下文上限，超出即触发压缩或裁剪。"}],
                "symbol_table": [
                    ["上下文工程 (11.02.01)", "Prompt 预算与信息密度治理", "防止工具返回垃圾文本稀释注意力（Context Rot）"],
                    ["沙盒与确认门控 (11.02.02)", "不可逆操作防线", "删库、发外部邮件、支付等必须弹确认卡，代码在容器沙盒运行"],
                    ["熔断与重试回退 (11.02.03)", "故障恢复策略", "网络抖动指数退避重试；连续失败自动切换备用方案"],
                ],
                "worked_problem": {
                    "problem_title": "完整预算推演：计算 32K 上下文窗口下多轮工具调用的爆仓临界点",
                    "given_data": ["模型上下文上限 L_max = 32,768 Tokens；固定系统指令 + 工具 Schema 占 4,000 Tokens，预留输出空间 4,096 Tokens", "每轮 ReAct 思考+动作约 300 Tokens，但某未裁剪的网页抓取工具每次返回 6,000 Tokens"],
                    "steps": [
                        "第一步（计算可用轨迹总预算）：32,768 − 4,000 − 4,096 = **24,672 Tokens**。",
                        "第二步（计算未裁剪工具下的极限轮数）：每轮消耗 300 + 6,000 = 6,300 Tokens → 24,672 / 6,300 ≈ **3.9 轮**（第 4 轮还没跑完上下文就爆仓了！）。",
                        "第三步（引入 Harness 上下文压缩后）：若 Harness 在写入轨迹前只提取关键段落将工具返回压至 800 Tokens（每轮 1,100 Tokens），可用轮数立刻暴增至 24,672 / 1,100 ≈ **22 轮**，且信噪比大幅提高。",
                    ],
                    "verification": [
                        "权限分级校验：读文件/搜索等只读操作自动放行提升流畅度；发邮件/删除/写外部系统等不可逆写操作必须经用户确认门控拦截。",
                        "工程铁律：不要让 LLM 自己记住别越权，必须在 Harness 代码层做硬隔离。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【确定性护栏强 vs 过度约束损伤灵活性】过严的静态规则或频繁弹窗确认会让用户不胜其烦，而过于激进的上下文压缩又可能误删后续步骤必需的精确 ID 或 URL。",
                    "engineering_rule": "【工程经验】工业界最佳实践是“**只读自动放行 + 不可逆外部写操作确认门控 + 压缩保留关键标识符（URL/ID/路径）**”，并把长运行任务状态持久化以便断点恢复。",
                    "measured_bound": "【工程基准经验】在 SWE-bench 等真实软件工程长程智能体评测中，完善的文件编辑校验、测试沙盒反馈、错误熔断与上下文摘要压缩往往比单纯微调基础模型带来更显著的端到端通过率提升。",
                },
                "control_intro": "设计 Agent Harness 时的两个核心工程权衡：",
                "control_table": [
                    ["确认门控粒度 (Human-in-the-loop)", "安全性 vs 自动化体验", "哪些动作需要暂停等待用户批准", "每步读文件都弹窗 → 体验瘫痪", "仅外部发送/删除/资金操作确认 → 兼顾安全与流畅"],
                    ["轨迹压缩保留策略", "Token 成本 vs 关键细节", "历史轮次超出阈值时保留什么", "暴力截断丢 URL/ID → 下游引用编造", "保留结构化实体与 URL，仅压过程废话 → 零失真"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把安全边界只写在 System Prompt 里而不在沙盒层拦截", "wrong": "只在提示词写“绝对不要删除系统文件”，却把宿主机 root shell 直接暴露给模型。", "consequence": "一旦遇到提示注入（Prompt Injection）或模型幻觉，系统直接被破坏。", "fix": "在非特权隔离沙盒容器内执行代码，并在工具代码层做路径白名单校验。"},
                    {"title": "翻车坑 ②：工具返回超长报错堆栈不截断直接喂回模型", "wrong": "把 20,000 行编译日志原封不动塞进下一轮 Prompt。", "consequence": "瞬间挤占全部注意力预算，模型忘记最初任务目标。", "fix": "Harness 自动保留首尾关键报错行与摘要提示。"},
                ],
                "evidence_audits": [{"title": "工程架构审计：现代 Agent Harness 三层规范（11.02.01–11.02.03）", "dataset_task": "【① 任务】长程多步代码修复、工作区自动化与不可逆外部操作安全执行。", "baseline": "【② 基线】对比无护栏、无沙盒隔离与无上下文裁剪的裸 ReAct 循环。", "result": "【③ 结果】显著降低上下文溢出、无限重试死循环与越权操作风险，稳定支撑 20+ 轮复杂任务。", "env": "【④ 形式】工程系统架构标准（融合 Anthropic / 现代编码 Agent 实践）。", "limitation": "【⑤ 局限】复杂的沙盒容器冷启动与确认门控会增加系统编排复杂度。"}],
            },
        },
        "过度激进的上下文裁剪可能丢失关键中间标识符，而过密的人工确认门控会打断端到端自动化流畅度。",
        "production", 1, 0, [("11.02.01", "上下文工程与 Token 预算控制"), ("11.02.02", "沙盒隔离、权限分级与确认门控"), ("11.02.03", "重试熔断与护栏控制")],
        [("D4_perception_memory_control", "primary", "runtime", "无护栏、无裁剪的裸 Prompt 循环", "上下文预算治理 + 沙盒权限门控 + 重试熔断", "使不可预测的大模型推理在工程系统层面变得安全可控、可恢复。")],
        [("economy", "决定了 AI Agent 能否真正进入企业生产环境与日常办公流。")],
        None,
    ),

    _make_entity(
        "proto_mcp_2024", "protocol_standard",
        "MCP 模型上下文协议 (Model Context Protocol)",
        ["MCP", "Tool Protocol", "USB-C for AI"],
        2024, "2024-11", "11.03",
        "过去每个 AI 应用（Claude、IDE、自研 Agent）想接入 GitHub、Slack、本地数据库或网盘，都必须为每套宿主分别手写一套专有胶水插件，导致 M 个宿主 × N 个工具的 M×N 重复适配地狱。",
        "由 Anthropic 提出并开源的标准化客户端-服务器协议（常被称为“AI 的 USB-C 接口”）：基于 JSON-RPC 2.0 统一定义 Tools（可执行函数）、Resources（只读上下文数据）与 Prompts（预设模板）三大原语，让任何工具只需实现一次 MCP Server，即可被所有兼容 MCP Client 的智能体即插即用。",
        {
            "what_it_is": "它是**解决 AI 智能体与外部工具/数据源碎片化集成的开放标准协议**（Anthropic, 2024.11 发布）。",
            "what_it_does": "把 M×N 的定制插件维护成本降维成 M+N 的标准化生态，并与 Function Calling（11.03.01）和 Agent Skills（11.03.03）共同构成现代工具生态。",
            "block2": {
                "core_question": "MCP 怎样把 M×N 集成复杂度降到 M+N？为什么大量连接 MCP 工具时反而会撑爆上下文？",
                "diagram": "agent_mcp_usbc",
                "formula_groups": [{"name": "公式组 1：MCP 标准化集成接口复杂度降维", "math_key": "agent_mcp_scale", "note": "M 个 AI 宿主与 N 个外部数据源之间不再需要 M×N 份私有胶水代码，各自实现标准协议即可降至 M+N。"}],
                "symbol_table": [
                    ["MCP Host / Client", "AI 应用宿主（如 IDE/桌面客户端）", "负责维护与多个 MCP Server 的连接并把能力暴露给 LLM"],
                    ["MCP Server", "轻量外部能力封装服务端", "通过 stdio 本地进程或 Streamable HTTP 暴露 Tools/Resources"],
                    ["Tools vs Resources", "可执行动作 vs 只读数据流", "清晰区分带副作用的写操作与被动读取的数据资源"],
                ],
                "worked_problem": {
                    "problem_title": "完整集成与上下文开销推演：对比 M×N 私有插件与 MCP 生态 + 按需加载",
                    "given_data": ["生态内有 M = 10 个主流 AI 宿主应用与 N = 50 个外部工具服务；每个工具的 JSON Schema 定义平均占 400 Tokens"],
                    "steps": [
                        "第一步（计算集成开发工作量）：私有插件模式下全生态需维护 10 × 50 = **500 套**适配代码；采用 MCP 标准后只需 10 个 Client + 50 个 Server = **60 套**（降幅近 9 倍）。",
                        "第二步（警惕“全量工具 Schema 塞满上下文”陷阱）：若一个 Agent 同时挂载 50 个工具且全量塞进 System Prompt，光工具说明书就占 50 × 400 = **20,000 Tokens**！",
                        "第三步（理解按需加载与 Skills/Code Exec 结合）：通过动态工具发现（Tool Search）或结合 Agent Skills（11.03.03）按需加载，日常仅占千余 Token，要用时再展开。",
                    ],
                    "verification": [
                        "协议安全边界校验：MCP 协议要求宿主在调用外部 Server 工具前由用户或策略控制权限，Server 之间相互隔离。",
                        "与 Function Calling 关系：Function Calling 是 LLM 输出结构化参数的模型能力，MCP 则是宿主与外部工具通信的网络/进程标准协议。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【生态复用极强 vs 工具描述膨胀与远端安全信任】标准协议极大降低了跨平台接入成本，但如果把几十个 MCP Server 上百个工具全量注入 Prompt，会严重稀释模型注意力；且接入第三方远程 MCP Server 必须防范恶意工具描述注入（Tool Poisoning）。",
                    "engineering_rule": "【工程经验】用 MCP 统一打通内外部数据源与 SaaS 工具；当工具数超过 15–20 个时，务必配合工具检索/分组按需加载，或让 Agent 通过沙盒代码执行批量调用 MCP（Code Execution with MCP）。",
                    "measured_bound": "【官方规范口径（Anthropic, 2024.11; MCP Spec 2025-06-18）】确立了基于 JSON-RPC 2.0 的 Host–Client–Server 三方架构及 Tools / Resources / Prompts 核心原语，并迅速获得主流编程 IDE 与 AI 平台广泛支持。",
                },
                "control_intro": "生产接入 MCP 生态时的两个核心控制点：",
                "control_table": [
                    ["工具暴露粒度 (全量 vs 按需发现)", "上下文开销 vs 调用命中率", "一次暴露多少个 Tool Schema 给模型", "全量塞入 100 个工具 → Prompt 暴涨且模型选错工具", "按领域分组 + 按需加载 → 省 Token 且准确率高"],
                    ["传输与权限隔离 (stdio vs HTTP)", "安全信任边界", "本地进程沙盒还是远程 OAuth 鉴权", "随意运行未知远程 MCP → 存在数据外泄与投毒风险", "白名单校验 + 敏感写操作确认门控 → 安全可控"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把所有几十个 MCP Server 工具一股脑全挂在单次会话里", "wrong": "同时开启 10 个 MCP Server 共 120 个函数全量塞进 Prompt。", "consequence": "每次对话还没提问就先烧掉 3 万 Token，且模型在相似工具名间频繁选错。", "fix": "按任务场景裁剪 MCP 列表或启用按需工具发现/Skills 懒加载。"},
                    {"title": "翻车坑 ②：混淆 Function Calling 与 MCP", "wrong": "认为用了大模型 Function Calling 就等于支持了 MCP。", "consequence": "忽略了跨进程通信、权限声明、Resources 数据订阅等标准协议层能力。", "fix": "明确 Function Calling 是模型端语法，MCP 是应用到工具的通信协议。"},
                ],
                "evidence_audits": [{"title": "协议标准审计：Anthropic（2024.11）Model Context Protocol 规范", "dataset_task": "【① 任务】标准化连接 LLM 应用宿主与本地/远程外部数据源、API 及开发工具。", "baseline": "【② 基线】对比各家私有专有插件格式（M×N 碎片化适配）。", "result": "【③ 结果】以 JSON-RPC 2.0 统一 Tools/Resources/Prompts 原语，将集成复杂度从 M×N 降至 M+N。", "env": "【④ 形式】开源开放标准协议（github.com/modelcontextprotocol）。", "limitation": "【⑤ 局限】海量工具全量注入会挤占上下文预算，且需在宿主侧防范第三方工具描述投毒。"}],
            },
        },
        "接入过多 MCP Server 时全量工具 Schema 会挤占上下文，且第三方服务器需宿主侧做好鉴权与防注入隔离。",
        "production", 1, 0, [("11.03.01", "底层依赖大模型 Function Calling 结构化输出"), ("11.03.03", "与 Agent Skills 按需加载互补控制上下文预算")],
        [("D4_perception_memory_control", "primary", "runtime", "M×N 私有定制插件胶水代码", "标准化 JSON-RPC 2.0 协议（M+N 生态）", "实现 AI 应用与外部工具/数据源的即插即用标准化互联。")],
        [("institution", "迅速成为跨厂商 AI Agent 工具接入的开放行业标准。")],
        "lit_anthropic_2024_mcp",
    ),

    _make_entity(
        "arch_memgpt_2023", "system_tool",
        "MemGPT 操作系统式分层虚拟记忆",
        ["MemGPT", "Virtual Context", "Long-Term Memory"],
        2023, "2023-10", "11.04",
        "即使现代大模型有 128K 上下文，在跨天、跨周的长期陪伴对话或超长文档审阅中依然会被聊满；一旦简单丢弃早期历史，智能体就会患上“金鱼脑”彻底忘记用户核心偏好与前情。",
        "把操作系统的“虚拟内存分页（RAM ↔ Disk）”思想引入大模型：将有限的上下文窗口视为高速主存（Main Context），将外部数据库视为无限外存（Recall / Archival Storage）；赋予模型一组自主记忆编辑与分页检索工具（如 `core_memory_append`、`archival_memory_search`），让 LLM 自己决定把什么长期事实写进持久记忆、何时把旧消息换出或换回。",
        {
            "what_it_is": "它是**将操作系统虚拟内存管理引入智能体长期记忆的开创性架构**（Packer et al., 2023）。",
            "what_it_does": "让智能体突破固定上下文窗口限制，自主维护工作记忆（11.04.01）、跨会话长期档案（11.04.02）与记忆反思更新（11.04.03）。",
            "block2": {
                "core_question": "MemGPT 怎样像操作系统管理内存一样管理上下文窗口？主存区里的“核心记忆块”起什么作用？",
                "diagram": "agent_memgpt_os",
                "formula_groups": [{"name": "公式组 1：虚拟上下文主存分区占用约束", "math_key": "agent_ctx_budget", "note": "主存上下文划分为不可驱逐的“系统指令 + 核心记忆块（Persona/User）”与可分页驱逐的“FIFO 对话队列”，队列溢出时触发警告并由模型主动归档。"}],
                "symbol_table": [
                    ["Core Memory (核心记忆)", "常驻主存的可读写事实块", "类似高频缓存，存放用户姓名、偏好与当前目标，跨会话永不丢失"],
                    ["Recall / Archival Storage", "外部无限容量持久外存", "分别存完整历史对话流水账与向量化长期知识库"],
                    ["Memory-Edit Tool Calls", "模型自主触发的读写函数", "模型通过函数调用自主决定更新、删除或翻页检索旧记忆"],
                ],
                "worked_problem": {
                    "problem_title": "完整分页推演：模拟 MemGPT 在上下文达 70% 警戒线时的自主换页流程",
                    "given_data": ["主存窗口上限 8,192 Tokens：系统提示+工具占 2,000 Tokens，核心记忆块占 1,000 Tokens，FIFO 对话区剩余 5,192 Tokens（70% 警戒线约 5,734 总 Tokens）"],
                    "steps": [
                        "第一步（触发内存压力告警）：随着多轮对话推进，总 Token 达到 5,800（超过 70%），系统向模型注入一条内部告警：`Memory warning: approaching context limit`。",
                        "第二步（模型自主执行持久化写入）：模型识别出用户刚提到的“下周去东京出差且不吃海鲜”是持久偏好，主动调用 `core_memory_append` 写入核心记忆块（占 +30 Tokens）。",
                        "第三步（FIFO 队列安全驱逐）：随后系统将最早的闲聊对话刷入外存 Recall Storage 并从主存 FIFO 队列弹出，主存立刻回落至安全水位——重要事实既没丢，窗口也腾出来了。",
                    ],
                    "verification": [
                        "反“金鱼脑”校验：即使 3 周后开启全新会话，Core Memory 依然在首轮直接加载，且模型可随时调 `archival_memory_search` 翻出 3 周前细节。",
                        "工程演进注意：实际生产中为避免模型忘记写记忆或写脏记忆，常结合后台异步反思/记忆整理管线（11.04.03）定期去重纠错。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【突破窗口上限 + 跨会话持久化 vs 自主写记忆延迟与幻觉污染】让模型自己决定何时写记忆会增加额外工具调用轮次；若模型把临时玩笑或错误猜测写入长期记忆，会在未来所有会话中持续误导自己（记忆投毒/陈旧）。",
                    "engineering_rule": "【工程经验】现代智能体记忆系统通常采用“**会话内显式核心记忆 + 会话后异步提取整理（11.04.03）**”的双轨制，明确区分客观事实与临时猜测，并支持用户随时纠正或删除记忆。",
                    "measured_bound": "【经典实测口径（Packer et al., 2023, arXiv:2310.08560）】在跨会话深度信息回忆与多文档超长上下文问答（远远超出基座模型 8K/16K 原生窗口）上，MemGPT 显著击败固定截断窗口基线，验证了虚拟上下文分页的有效性。",
                },
                "control_intro": "运维智能体长期记忆时的两个核心控制点：",
                "control_table": [
                    ["记忆写入门控 (敏感信息与时效)", "隐私安全 vs 记忆丰富度", "禁止自动保存密码/敏感隐私与瞬时报错", "把临时报错写进长期记忆 → 以后每次都误以为工具坏了", "仅存持久偏好与已核实事实 → 长期有效不误导"],
                    ["记忆去重与冲突覆盖 (11.04.03)", "一致性维护", "新信息推翻旧事实时更新而非叠加碎片", "反复追加“用户喜欢 A”“用户不喜欢 A” → 自相矛盾", "按主题键覆盖更新并附时间/来源 → 记忆清晰可靠"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把一次性系统报错或工具超时写入长期记忆", "wrong": "模型遇到一次 API 503 报错后顺手记进长期档案：“该工具不可用”。", "consequence": "此后几个月的新会话里模型再也不敢调用该工具。", "fix": "明确禁止持久化瞬时工具/网络错误，只记录持久事实与验证有效的策略。"},
                    {"title": "翻车坑 ②：只增不改导致记忆库碎片化与新旧冲突", "wrong": "每次聊天都新建一条独立记忆碎块。", "consequence": "检索时新旧两条相反记忆同时命中，模型无所适从。", "fix": "采用结构化记忆 ID 与更新合并机制（Memory Consolidation）。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Packer 等（2023，arXiv:2310.08560）", "dataset_task": "【① 任务】超长跨会话多轮对话一致性保持与超窗口多文档检索问答。", "baseline": "【② 基线】对比固定上下文窗口截断（FIFO）与单次普通 RAG 基线。", "result": "【③ 结果】在远超原生上下文窗口的任务上实现稳定记忆回忆与检索，大幅领先截断基线。", "env": "【④ 形式】2023 年 UC Berkeley 论文（开源项目演进为 Letta）。", "limitation": "【⑤ 局限】依赖模型自觉调用记忆函数，若模型能力较弱可能漏写或写入冗余噪声。"}],
            },
        },
        "依赖模型自主触发记忆读写会增加轮次开销，且错误或过时信息一旦写入持久记忆容易在后续会话中持续误导。",
        "production", 1, 0, [("11.04.01", "主存工作记忆与 FIFO 队列状态追踪"), ("11.04.02", "跨会话长期记忆持久化"), ("11.04.03", "记忆整理、反思与冲突纠错")],
        [("D4_perception_memory_control", "primary", "runtime", "固定上下文窗口硬截断（金鱼脑）", "OS 分层虚拟内存（主存+外存）+ 模型自主分页读写", "使智能体真正具备跨会话长期记忆与超长程任务连续性。")],
        [("algorithm", "确立了现代 AI 助手与 Agent 长期个性化记忆系统的分层参考架构。")],
        "lit_packer_2023_memgpt",
    ),

    _make_entity(
        "arch_multi_agent_2024", "system_tool",
        "多智能体协作与编排 (Orchestrator-Worker)",
        ["Multi-Agent", "Subagent Delegation", "Orchestrator-Worker"],
        2024, "2024-08", "11.05",
        "当一个复杂任务需要同时调研 5 个竞品、阅读十几份几十页的 PDF 或并发修改多个独立模块时，单智能体把所有原始网页和文档全塞进同一个上下文窗口，会迅速引发上下文臃肿（Context Bloat）、注意力分散与极高串行耗时。",
        "采用“主控编排者（Orchestrator）+ 独立子智能体（Worker/Subagent）”的分治架构：主控者拆解子任务并并发派发给拥有独立洁净上下文窗口的子智能体；每个子智能体专注读完各自原始长文档或独立调研，只把提炼后的结构化结论与来源链接交回主控者汇总综合。",
        {
            "what_it_is": "它是**解决超大规模多源调研与并发复杂工程任务的上下文隔离与加速架构**。",
            "what_it_does": "用多份洁净隔离的子上下文换取主控者思维清晰度与并发吞吐，避免单个大窗口被海量中间读取内容淹没。",
            "block2": {
                "core_question": "多智能体比单智能体到底强在哪里？为什么“独立洁净上下文 + 并发派发”能同时提速并提质？",
                "diagram": "agent_multi_orch",
                "formula_groups": [{"name": "公式组 1：并发子任务耗时与主控上下文降载模型", "math_key": "agent_multi_speedup", "note": "k 个独立调研子任务并发执行时，端到端耗时由串行求和 ∑ t_i 降为 max(t_i) + 汇总开销，且主控上下文仅接收精炼摘要而非全量原文。"}],
                "symbol_table": [
                    ["Orchestrator (主控者)", "任务拆解、派发与最终综合", "保持主上下文极度精简，不亲自吞下十几份原始长文"],
                    ["Worker / Subagent (子智能体)", "独立洁净上下文的专职执行者", "各自消化大文件或单实体深挖，返回带 URL/来源的结构化结论"],
                    ["Handoff (交接协议)", "结构化输出与来源保真", "要求子智能体把原文 URL、精确数字与状态一并传回防失真"],
                ],
                "worked_problem": {
                    "problem_title": "完整上下文与耗时推演：对比单智能体串行 vs 4 路并发子智能体调研",
                    "given_data": ["任务：深度对比 4 款大模型芯片架构，每份白皮书读入需消耗 25,000 Tokens 原文、耗时 30 秒；最终主控综合输出需 10 秒"],
                    "steps": [
                        "第一步（看单智能体串行困境）：4 份原文全读入同一个窗口共 4 × 25,000 = **100,000 Tokens**（极易引发长上下文注意力退化），串行耗时 4 × 30 + 10 = **130 秒**。",
                        "第二步（看 4 路 Orchestrator-Worker 并发）：4 个子智能体各自在洁净的 25K 窗口内并行工作，耗时仅 max(30s) = 30 秒；各自提炼出 1,000 Tokens 带引用摘要交回主控。",
                        "第三步（核对主控负载与总耗时）：主控上下文仅占 4 × 1,000 = **4,000 Tokens**（缩小 25 倍！），总端到端耗时缩至 30 + 10 = **40 秒**（提速 3.25 倍）。",
                    ],
                    "verification": [
                        "反过度拆分原则：对于只有 1 个简单查询的小任务，派发子智能体反而多出启动与通信开销，应直接在主循环完成。",
                        "引用保真铁律：子智能体向上汇报时必须把原始证据 URL 紧贴在每个数据旁，防止中间摘要丢失溯源链接。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【上下文隔离 + 并发加速 vs 通信损耗与信息失真】多智能体最适合彼此独立、输入材料庞大的子任务；若各步骤高度强耦合且频繁互相修改同一份状态（如同一段紧密耦合代码），多智能体来回传话反而会丢失细节、拉高总 Token 成本。",
                    "engineering_rule": "【工程经验】遵循“**单任务直跑、多实体/大文档并发派发、禁止无限套娃递归派生**”原则；同时注意主控者绝不能替被确认门控阻塞的子智能体自动点击批准。",
                    "measured_bound": "【工程实践口径】在多源深度研究（Deep Research）与大型代码库跨模块重构评测中，采用 Orchestrator-Worker 隔离上下文并发架构比单长上下文循环在复杂多文档综合准确率与端到端时延上具备显著优势，代价是总 Token 消耗量约为单体的 2–4 倍。",
                },
                "control_intro": "编排多智能体系统时的两个核心控制点：",
                "control_table": [
                    ["任务切分粒度 (并发条件)", "加速收益 vs 通信开销", "仅在子任务真正独立且材料大时拆分", "把简单 1 步问答拆成 3 个 Agent 互相客套 → 又慢又贵", "多实体对比 / 多大文件阅读并发派发 → 又快又准"],
                    ["交接结构化约束 (URL/数字保真)", "防逐级总结失真", "规定子智能体返回格式必须保留原始引用", "子智能体只回一句模糊结论 → 主控丧失核查依据", "强制保留精确数值与原文链接 → 汇总零幻觉"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：允许子智能体继续无限派生孙智能体（Nested Delegation）", "wrong": "不限制派生深度，让 Agent 之间互相循环转发任务。", "consequence": "任务树指数爆炸、账单失控且死锁难以排查。", "fix": "工程上通常限制单层编排（禁止子智能体再派生下一级）。"},
                    {"title": "翻车坑 ②：主控在只收到部分子智能体完成通知时提前瞎总结", "wrong": "3 个并行子智能体刚完成 1 个就立刻向用户输出不完整结论。", "consequence": "丢失其余 2 个关键分支结果。", "fix": "显式检查全部活跃子智能体状态，全部完成后再统一综合输出。"},
                ],
                "evidence_audits": [{"title": "工程架构审计：Orchestrator-Worker 多智能体编排规范（11.05）", "dataset_task": "【① 任务】多源深度研究、跨年/跨实体对比分析与多文档协同综合。", "baseline": "【② 基线】对比单智能体单窗口串行读取全部长文档。", "result": "【③ 结果】主控上下文负载压缩一个数量级，并发端到端耗时由 ∑t_i 降至 max(t_i)，同时避免长窗注意力退化。", "env": "【④ 形式】现代多智能体生产编排架构标准。", "limitation": "【⑤ 局限】总 Token 消耗高于单智能体，且强耦合串行任务拆分收益较低。"}],
            },
        },
        "总 Token 消耗成倍增加，且高度紧耦合的强依赖串行任务在多智能体间传递容易产生上下文失真。",
        "production", 1, 0, [("11.02", "依赖 Harness 统一管理子智能体确认门控与状态汇总")],
        [("D4_perception_memory_control", "primary", "runtime", "单智能体单窗口串行吞入全部材料", "主控编排者 + 隔离上下文子智能体并发分治", "突破单窗口信息过载瓶颈，实现复杂多源调研与大文档处理的并行加速。")],
        [("economy", "支撑 Deep Research 与大型自动化研发团队编排系统。")],
        None,
    ),
]

RELATIONS = [
    ("rel_bm25_to_hnsw", "algo_bm25_1994", "algo_hnsw_2018", "contrasts_with", 1,
     "精确词法倒排 vs 近似语义图索引", "词袋匹配跨不过同义词鸿沟，高维向量暴力扫描又太慢怎么办？",
     "BM25 精准守住专有名词与错误码，HNSW 以分层图实现 O(log N) 语义检索，二者通过 RRF 融合互补。", "{}"),
    ("rel_hnsw_to_rag", "algo_hnsw_2018", "model_rag_2020", "depends_on", 1,
     "非参数向量索引支撑 RAG 记忆", "大模型知识过时且容易产生幻觉怎么办？",
     "RAG 将 HNSW/DPR 向量库作为外挂非参数记忆，在生成前实时召回相关文档片段锚定事实与出处。", "{}"),
    ("rel_rag_to_react", "model_rag_2020", "paradigm_react_2022", "evolves_to", 1,
     "从单次静态检索走向多步动态行动", "只检索一次不够解决多跳复杂问题怎么办？",
     "ReAct 让模型交替生成 Thought 与 Action，根据环境返回的 Observation 动态决定下一轮检索或工具调用。", "{}"),
    ("rel_react_to_harness", "paradigm_react_2022", "arch_agent_harness_2024", "depends_on", 1,
     "裸循环必须套上工程脚手架", "ReAct 遇到工具报错死循环、上下文爆仓或高危写操作怎么办？",
     "Agent Harness 在外部提供上下文裁剪预算、容器沙盒隔离、确认门控与重试熔断。", "{}"),
    ("rel_harness_to_mcp", "arch_agent_harness_2024", "proto_mcp_2024", "depends_on", 1,
     "标准协议接入外部工具生态", "每个 Agent 都要为几十个数据源手写专有插件怎么办？",
     "MCP 用开放 JSON-RPC 2.0 协议把 M×N 定制适配降至 M+N，让 Harness 即插即用各类工具与资源。", "{}"),
    ("rel_harness_to_memgpt", "arch_agent_harness_2024", "arch_memgpt_2023", "contrasts_with", 1,
     "外部脚手架裁剪 vs 模型自主虚拟内存", "跨天跨周的长期协作中上下文总会聊满怎么办？",
     "MemGPT 借鉴操作系统虚拟内存分页，让智能体自主在主存核心记忆与外部持久库间读写换页。", "{}"),
    ("rel_harness_to_multi", "arch_agent_harness_2024", "arch_multi_agent_2024", "evolves_to", 1,
     "从单智能体走向隔离并发编排", "十几份长文档全塞进一个窗口导致注意力退化怎么办？",
     "Orchestrator-Worker 把独立子任务并发派发给洁净上下文的子智能体，汇总带引用结论。", "{}"),
]

BENCHMARKS = [
    ("algo_bm25_1994", "lit_robertson_1994_bm25", "TREC-3 Ad-hoc 大规模信息检索", "检索相关性 / P@N",
     "线性 TF-IDF / 早期概率模型", "长文档得分虚高", "词频饱和 k₁=1.2 + 长度归一 b=0.75 成为 Lucene/ES 标准", "倒排索引毫秒级", "benchmark", "TREC-3 1994"),
    ("algo_hnsw_2018", "lit_malkov_2018_hnsw", "SIFT1M / GIST1M / Deep1M 向量检索", "QPS @ 95%+ Recall",
     "NSW / LSH / KD-Tree", "高维召回/吞吐骤降", "95%+ 召回下实现数量级更高 QPS 与 O(log N) 缩放", "分层近邻图", "benchmark", "TPAMI 2020"),
    ("model_rag_2020", "lit_lewis_2020_rag", "Natural Questions / WebQuestions / CuratedTrec", "Exact Match (EM)",
     "纯参数化 T5 / BART 闭卷", "无实时更新与溯源", "刷新三项开放域问答 SOTA，显著提升生成事实性", "BART + Wikipedia DPR", "benchmark", "NeurIPS 2020"),
    ("paradigm_react_2022", "lit_yao_2022_react", "ALFWorld / WebShop / HotpotQA", "成功率 / EM (%)",
     "Act-only / IL-RL / CoT", "CoT 易事实幻觉", "ALFWorld +34%、WebShop +10% 绝对成功率提升", "交错Thought-Action", "benchmark", "ICLR 2023"),
    ("arch_memgpt_2023", "lit_packer_2023_memgpt", "超窗口跨会话对话与多文档 QA", "长程回忆准确率",
     "固定窗口 FIFO 截断", "超窗后彻底遗忘", "在远超 8K/16K 原生窗口下保持跨会话一致性回忆", "虚拟上下文分页", "benchmark", "arXiv:2310.08560"),
]

AGENT_RAG_PLANET_STORY = {
    "title": "检索、记忆与智能体工程演进史：从经典排序与 RAG，到工具协议、长期记忆与多智能体",
    "guide": {
        "problem": "静态权重的大语言模型既不知道今天的实时事实，也无法独自操作外部软件与跨越会话记住用户偏好——如何给大脑接上“可检索外存、标准化双手、持久记忆与安全脚手架”？",
        "routes": "检索底座（BM25 / HNSW / RAG）→ 核心行动循环（ReAct）→ 工程脚手架与工具生态（Agent Harness / MCP）→ 长期记忆与并发协作（MemGPT / Multi-Agent）",
        "start_hint": "已覆盖 10.01–10.03 与 11.01–11.05 全部分支共 8 个 V1.0 节点与 2 个实时实验室。"
    },
    "lead": "母问题：如果说前几颗行星造出了一颗知识渊博却被关在“静态权重房间”里的大脑，那么「检索、记忆与智能体工程」要解决的正是如何为这颗大脑接上外部图书馆（检索）、可验证的双手（工具协议）、跨时间的笔记本（长期记忆），以及确保它既不胡乱删库也不被垃圾信息撑爆的安全脚手架（Harness）。",
    "chapters": [
        {
            "id": "ch1_ir_hybrid_rag",
            "refs": [
                {"title": "Robertson et al. (1994, TREC-3) Okapi BM25", "url": "https://www.microsoft.com/en-us/research/publication/okapi-at-trec-3/"},
                {"title": "Malkov & Yashunin (2016/2020) HNSW", "url": "https://arxiv.org/abs/1603.09320"},
                {"title": "Lewis et al. (2020, NeurIPS) RAG", "url": "https://arxiv.org/abs/2005.11401"}
            ],
            "era": "第一章 · 从词法、向量检索到检索增强生成（1994—2020）",
            "title": "BM25 守住字面精确度，HNSW 打通毫秒语义索引，RAG 接上非参数记忆",
            "paragraphs": [
                "信息检索的两条底层支柱各有所长：1994 年 TREC-3 定型的 Okapi BM25 用词频饱和参数 k₁（默认 1.2）和长度归一化参数 b（默认 0.75）解决了堆词作弊与长文档占优问题，至今仍是精准查找专有名词和报错码的利器；而 2016/2020 年 Malkov 与 Yashunin 提出的 HNSW 则像“跳表式高速公路”，以 O(log N) 复杂度在百万至亿级高维向量中实现 95%+ 召回的毫秒级语义检索，两者通过 RRF 倒数排名融合组成了现代混合检索。",
                "2020 年 Lewis 等人提出 RAG，正式把“参数化生成模型（BART）”与“非参数外挂向量索引（Wikipedia DPR）”合二为一，在 Natural Questions 等三项开放域问答上刷新 SOTA。自此，大模型无需重新训练即可热更新知识，并能依托分块（Chunking）、GraphRAG 与引文核查大幅压低事实幻觉。"
            ],
            "math_key": "rag_bm25_score",
            "lab_type": "rag_bm25_sat_lab",
            "turn_changed": "这一阶段解决了什么：打破了大模型静态训练截止日期与闭卷幻觉限制，建起可实时更新、可引文溯源的外挂知识底座。",
            "turn_unsolved": "还有什么问题留给下一章：只会“先检索一次再回答”的静态流水线应对不了多步探索与软件操作，大模型怎样才能根据环境反馈动态行动？",
            "audit_note": "【史实与边界审计】严格对齐 BM25 默认参数 k₁=1.2, b=0.75、HNSW 复杂度与 RAG 三项开放域问答基准。",
            "linked_nodes": [
                {"id": "algo_bm25_1994", "name": "Okapi BM25 检索"},
                {"id": "algo_hnsw_2018", "name": "HNSW 向量索引"},
                {"id": "model_rag_2020", "name": "RAG 检索增强生成"}
            ]
        },
        {
            "id": "ch2_agent_react_harness",
            "refs": [
                {"title": "Yao et al. (2022/2023, ICLR) ReAct", "url": "https://arxiv.org/abs/2210.03629"}
            ],
            "era": "第二章 · 从 ReAct 行动循环到 Agent Harness 运行脚手架（2022—2024）",
            "title": "Thought-Action-Observation 点燃自主循环，Harness 兜住上下文与安全下限",
            "paragraphs": [
                "2022 年 Yao 等人提出的 ReAct 让语言模型在同一条生成轨迹里交替输出内部思考（Thought）与外部动作（Action），并把环境返回的真实观察（Observation）写回上下文校准下一步推理——在 ALFWorld 与 WebShop 上成功率分别绝对提升 34% 与 10%，有效遏制了纯思维链的事实幻觉。",
                "但生产实践很快证明：裸跑 ReAct 极易在工具报错时陷入死循环，或被几十 KB 网页返回撑爆上下文（例如 32K 窗口在未裁剪的 6,000-Token 工具返回下不到 4 轮就爆仓）。因此现代智能体必须在外部套上确定的 Agent Harness：负责上下文预算裁剪（11.02.01）、容器沙盒隔离与不可逆写操作确认门控（11.02.02），以及指数退避重试与死循环熔断（11.02.03）。"
            ],
            "math_key": "agent_ctx_budget",
            "lab_type": "agent_ctx_budget_lab",
            "turn_changed": "这一阶段解决了什么：确立了智能体的自主闭环推理机制，并用工程脚手架把不可预测的 LLM 循环变成安全可控的生产系统。",
            "turn_unsolved": "还有什么问题留给下一章：每个 Agent 都要为几十个外部软件重造专有插件胶水代码，工具生态如何标准化互联？",
            "audit_note": "【史实与边界审计】对齐 ReAct ALFWorld (+34%) / WebShop (+10%) 实测；明确 Harness 权限分级与防提示注入隔离边界。",
            "linked_nodes": [
                {"id": "paradigm_react_2022", "name": "ReAct 推理行动循环"},
                {"id": "arch_agent_harness_2024", "name": "Agent Harness 脚手架"}
            ]
        },
        {
            "id": "ch3_agent_mcp_protocol",
            "refs": [
                {"title": "Anthropic (2024) Model Context Protocol", "url": "https://www.anthropic.com/news/model-context-protocol"},
                {"title": "MCP Specification (2025-06-18)", "url": "https://modelcontextprotocol.io/specification/2025-06-18"}
            ],
            "era": "第三章 · 开放工具协议生态（2024）",
            "title": "MCP 用 JSON-RPC 2.0 打造“AI 的 USB-C 接口”，终结 M×N 插件适配地狱",
            "paragraphs": [
                "在标准化出现前，M 个 AI 客户端对接 N 个外部数据源需要编写 M×N 套私有插件。2024 年 11 月 Anthropic 开源发布 Model Context Protocol（MCP），基于 JSON-RPC 2.0 统一定义 Tools、Resources 与 Prompts 三大原语，让外部工具只需开发一次 MCP Server 即可被所有兼容宿主即插即用，将全生态集成复杂度从 M×N 降至 M+N。",
                "同时工程实践也揭示了协议与上下文预算的联动关系：当挂载上百个 MCP 工具时，全量 Schema 会瞬间烧掉数万 Token，因此生产系统常将 MCP 与动态工具发现（Tool Search）或 Agent Skills（11.03.03）按需加载结合使用。"
            ],
            "math_key": "agent_mcp_scale",
            "turn_changed": "这一阶段解决了什么：建立了 AI 智能体连接外部世界工具与数据的开放通用通信标准。",
            "turn_unsolved": "还有什么问题留给下一章：面对跨天跨周的长期协作与十几份超长文档，单智能体的固定对话窗口依然不够用，记忆和并发协作如何破局？",
            "audit_note": "【史实与边界审计】明确区分模型侧 Function Calling 能力与宿主-工具间通信协议 MCP；警示全量工具 Schema 膨胀问题。",
            "linked_nodes": [
                {"id": "proto_mcp_2024", "name": "MCP 开放工具协议"}
            ]
        },
        {
            "id": "ch4_agent_memory_multi",
            "refs": [
                {"title": "Packer et al. (2023) MemGPT", "url": "https://arxiv.org/abs/2310.08560"},
                {"title": "Wu et al. (2024 / ICLR 2025) LongMemEval", "url": "https://arxiv.org/abs/2410.10813"},
                {"title": "Lin et al. (2025) Sleep-time Compute", "url": "https://arxiv.org/abs/2504.13171"},
                {"title": "Anthropic Engineering (2026) Dreaming / Auto-Memory Consolidation", "url": "https://www.anthropic.com/engineering"}
            ],
            "era": "第四章 · 跨会话记忆演化（2023—2026）与多智能体并发协作",
            "title": "从 MemGPT 分层分页到 LongMemEval、Sleep-time Compute 与 Dreaming 记忆纠错",
            "paragraphs": [
                "跨会话记忆的核心考题可以用同一个日常场景贯穿检验：<strong>“用户上个月说报告用中文，今天改成日文；系统下次怎样用对新偏好，又怎样准确回答‘上个月用的是什么语言’？”</strong> 沿这条技术线看，2023 年 MemGPT 借鉴操作系统虚拟内存分页（RAM ↔ Disk），把上下文划分为主存核心记忆与外部持久库，解决了“窗口放不下全部历史时怎样保存和调回信息”的基础存算问题（11.04.01–11.04.02）。",
                "但“能存下来、能搜出来”并不等于“能用对”。2024 年预印本、2025 年会议版 <strong>LongMemEval</strong> 系统拆解了长程对话记忆的五项核心能力——<strong>信息提取、跨会话推理、时间推理、知识更新与拒答</strong>：当“上个月用中文”和“今天改用日文”同时存在时，仅靠语义相似度检索往往会把两条旧话一起召回，导致偏好覆盖失败或时间线混淆。",
                "为了在交互前就理清多轮矛盾并降低在线推理负担，2025 年 <strong>Sleep-time Compute</strong> 研究提出利用两次用户交互之间的空闲算力预先整理、索引与重构已有上下文（将研究任务条件与专门的记忆纠错评测分开度量）；2026 年 <strong>Anthropic Dreaming</strong> 工程实践进一步展示了后台离线回看原始会话日志、对比既有笔记、合并冲突条目与纠正过时/错误记忆的整理流程（11.04.03）。与此同时，面对多源长文档并发调研，Orchestrator-Worker 多智能体编排（11.05）通过隔离上下文子智能体并发处理并汇总带来源结论，进一步压低主控负载。"
            ],
            "math_key": "agent_multi_speedup",
            "lab_type": "agent_memory_timeline_lab",
            "turn_changed": "这一阶段解决了什么：把跨会话记忆从“简单存盘与相似度检索（MemGPT）”，推进到“五维时间/更新基准评测（LongMemEval）+ 交互间离线预计算（Sleep-time Compute）+ 回溯原文纠错整理（Dreaming 2026）”。",
            "turn_unsolved": "后续延伸方向：当具备记忆与工具调用能力的智能体离开屏幕、进入真实物理三维世界操控机械臂与移动底盘时，会遇到怎样的物理实时性与安全挑战？这将在下一颗「机器人与具身智能」行星展开。",
            "audit_note": "【史实与边界审计】严格区分评测基准（LongMemEval 2024/2025）、离线预计算研究（Sleep-time Compute 2025）与工程整理实践（Dreaming 2026）的证据角色；禁止持久化敏感隐私与瞬时系统报错。",
            "linked_nodes": [
                {"id": "arch_memgpt_2023", "name": "MemGPT 分层记忆 (2023)"},
                {"id": "eval_longmemeval_2025", "name": "LongMemEval 五维记忆评测 (2025)"},
                {"id": "algo_sleeptime_compute_2025", "name": "Sleep-time Compute 离线预计算 (2025)"},
                {"id": "sys_dreaming_memory_2026", "name": "Dreaming 记忆整理与纠错 (2026)"},
                {"id": "arch_multi_agent_2024", "name": "多智能体编排"}
            ]
        }

    ]
}


def seed_agent_rag_planet(db_path: Path):
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA foreign_keys = ON;")

        for lid, name, yr, ddate, dcode, url, cite in LITERATURES:
            conn.execute(
                """
                INSERT INTO entities (
                    id, entity_type, name, year_start, display_date,
                    primary_domain_code, source_url, citation_text, maturity_stage
                )
                VALUES (?, 'literature', ?, ?, ?, ?, ?, ?, 'historical')
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    source_url = excluded.source_url,
                    citation_text = excluded.citation_text,
                    updated_at = datetime('now')
                """,
                (lid, name, yr, ddate, dcode, url, cite),
            )

        for ent in TECH_ENTITIES:
            conn.execute(
                """
                INSERT INTO entities (
                    id, entity_type, name, aliases_json, year_start, display_date,
                    primary_domain_code, problem_origin, core_mechanism, worked_example_json,
                    known_bottlenecks, maturity_stage, is_l1_satellite, is_tech_tree_node
                )
                VALUES (
                    :id, :entity_type, :name, :aliases_json, :year_start, :display_date,
                    :primary_domain_code, :problem_origin, :core_mechanism, :worked_example_json,
                    :known_bottlenecks, :maturity_stage, :is_l1_satellite, :is_tech_tree_node
                )
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    problem_origin = excluded.problem_origin,
                    core_mechanism = excluded.core_mechanism,
                    worked_example_json = excluded.worked_example_json,
                    known_bottlenecks = excluded.known_bottlenecks,
                    is_l1_satellite = excluded.is_l1_satellite,
                    is_tech_tree_node = excluded.is_tech_tree_node,
                    updated_at = datetime('now')
                """,
                ent,
            )

            conn.execute("DELETE FROM entity_secondary_domains WHERE entity_id = ?", (ent["id"],))
            for sec_code, note in ent["secondary_domains"]:
                conn.execute(
                    "INSERT INTO entity_secondary_domains (entity_id, domain_code, relation_note) VALUES (?, ?, ?)",
                    (ent["id"], sec_code, note),
                )

            conn.execute("DELETE FROM entity_tech_dimensions WHERE entity_id = ?", (ent["id"],))
            for dim, role, phase, comp, direction, reason in ent["tech_dimensions"]:
                summary = f"对比 {comp}：{direction}（{reason}）"
                conn.execute(
                    """
                    INSERT INTO entity_tech_dimensions (
                        entity_id, dimension, role_weight, lifecycle_phase,
                        compared_to, change_direction, change_reason, change_summary
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (ent["id"], dim, role, phase, comp, direction, reason, summary),
                )

            conn.execute("DELETE FROM entity_historical_context WHERE entity_id = ?", (ent["id"],))
            for driver, note in ent["historical_context"]:
                conn.execute(
                    "INSERT INTO entity_historical_context (entity_id, driver_dim, context_note) VALUES (?, ?, ?)",
                    (ent["id"], driver, note),
                )

            if ent["literature_id"]:
                conn.execute(
                    """
                    INSERT INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge)
                    VALUES (?, ?, ?, 'proposed_in', 0)
                    ON CONFLICT(id) DO UPDATE SET
                        target_id = excluded.target_id,
                        relation_type = excluded.relation_type
                    """,
                    (f"rel_lit_{ent['id']}", ent["id"], ent["literature_id"]),
                )

        for rel_id, src, tgt, rtype, is_tree, title, trans, narr, inter in RELATIONS:
            conn.execute(
                """
                INSERT INTO entity_relations (
                    id, source_id, target_id, relation_type, is_tech_tree_edge,
                    edge_title, problem_transition, narrative_md, interactive_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    relation_type = excluded.relation_type,
                    edge_title = excluded.edge_title,
                    problem_transition = excluded.problem_transition,
                    narrative_md = excluded.narrative_md,
                    interactive_json = excluded.interactive_json
                """,
                (rel_id, src, tgt, rtype, is_tree, title, trans, narr, inter),
            )

        seeded_ids = [e["id"] for e in TECH_ENTITIES]
        placeholders = ",".join("?" for _ in seeded_ids)
        conn.execute(f"DELETE FROM evidence_benchmarks WHERE entity_id IN ({placeholders})", seeded_ids)
        for eid, lid, env, metric, blabel, bval, rval, cbudget, stype, unote in BENCHMARKS:
            conn.execute(
                """
                INSERT INTO evidence_benchmarks (
                    entity_id, literature_id, dataset_or_env, metric_name,
                    baseline_label, baseline_value, reported_value,
                    compute_budget, scope_type, uncertainty_note
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (eid, lid, env, metric, blabel, bval, rval, cbudget, stype, unote),
            )

        conn.execute(
            "UPDATE planets SET story_json = ? WHERE id = 'p7_agent_rag'",
            (json.dumps(AGENT_RAG_PLANET_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 检索、记忆与智能体工程行星 (p7_agent_rag) 灌库完成，共 {len(TECH_ENTITIES)} 个 V1.0 节点与 {len(RELATIONS)} 条演进关系。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    seed_agent_rag_planet(args.db)
