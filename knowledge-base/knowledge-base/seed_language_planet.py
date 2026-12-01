#!/usr/bin/env python3
"""
Seed Language & Pretrained Large Models Planet (p4_language_llm, Domain 06):
Batch 1 — 6 representative V1.0 verified entities across 06.01, 06.03, 06.04, 06.05, 06.06:
1. algo_word2vec_2013 (06.01): Word2Vec 与分布式词向量 (Skip-gram / Negative Sampling)
2. algo_bpe_tokenizer_2016 (06.01): 子词切分与 BPE 分词器
3. model_bert_2018 (06.03): BERT 与双向掩码预训练 (MLM)
4. model_gpt3_2020 (06.04): GPT 系列与自回归上下文学习 (CLM / Few-Shot ICL)
5. paradigm_cot_prompt_2022 (06.05): 思维链提示与多步推理 (Chain-of-Thought)
6. model_codex_2021 (06.06): 代码大模型与程序合成 (Codex / HumanEval)
Plus cross-planet Transformer entry to p3_dl_arch::arch_transformer_2017 and 2 real interactive labs.
"""
import argparse
import json
import sqlite3
from pathlib import Path

LITERATURES = [
    ("lit_mikolov_2013b_neg", "Distributed Representations of Words and Phrases and their Compositionality", 2013, "2013-10", "06.01",
     "https://arxiv.org/abs/1310.4546",
     "Mikolov, T., Sutskever, I., Chen, K., Corrado, G., & Dean, J. (2013). NIPS 2013 (arXiv:1310.4546)."),
    ("lit_koehn_2003_smt", "Statistical Phrase-Based Translation", 2003, "2003-05", "06.02",
     "https://aclanthology.org/N03-1017/",
     "Koehn, P., Och, F. J., & Marcu, D. (2003). HLT-NAACL 2003, 48–54."),
    ("lit_wang_2022_sc", "Self-Consistency Improves Chain of Thought Reasoning in Language Models", 2023, "2022-03", "06.05",
     "https://arxiv.org/abs/2203.11171",
     "Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., Narang, S., Chowdhery, A., & Zhou, D. (2023). ICLR 2023 (arXiv:2203.11171)."),
    ("lit_touvron_2023_llama", "LLaMA: Open and Efficient Foundation Language Models", 2023, "2023-02", "06.04",
     "https://arxiv.org/abs/2302.13971",
     "Touvron, H., et al. (2023). arXiv:2302.13971."),
    ("lit_jiang_2024_mixtral", "Mixtral of Experts", 2024, "2024-01", "06.04",
     "https://arxiv.org/abs/2401.04088",
     "Jiang, A. Q., et al. (2024). arXiv:2401.04088."),
    ("lit_mikolov_2013_w2v", "Efficient Estimation of Word Representations in Vector Space", 2013, "2013-01", "06.01",
     "https://arxiv.org/abs/1301.3781",
     "Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013). ICLR 2013 Workshop (arXiv:1301.3781)."),
    ("lit_sennrich_2016_bpe", "Neural Machine Translation of Rare Words with Subword Units", 2016, "2015-08", "06.01",
     "https://arxiv.org/abs/1508.07909",
     "Sennrich, R., Haddow, B., & Birch, A. (2016). ACL 2016 (arXiv:1508.07909)."),
    ("lit_devlin_2019_bert", "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding", 2019, "2018-10", "06.03",
     "https://arxiv.org/abs/1810.04805",
     "Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). NAACL-HLT 2019 (arXiv:1810.04805)."),
    ("lit_brown_2020_gpt3", "Language Models are Few-Shot Learners", 2020, "2020-05", "06.04",
     "https://arxiv.org/abs/2005.14165",
     "Brown, T. B., et al. (2020). NeurIPS 2020 (arXiv:2005.14165)."),
    ("lit_wei_2022_cot", "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models", 2022, "2022-01", "06.05",
     "https://arxiv.org/abs/2201.11903",
     "Wei, J., et al. (2022). NeurIPS 2022 (arXiv:2201.11903)."),
    ("lit_chen_2021_codex", "Evaluating Large Language Models Trained on Code", 2021, "2021-07", "06.06",
     "https://arxiv.org/abs/2107.03374",
     "Chen, M., et al. (2021). arXiv:2107.03374."),
]


def _make_entity(eid, etype, name, aliases, year, ddate, dcode, porig, cmech, wobj, kbottle, stage, sat, tree, sec, dims, hctx, lit_id):
    wobj["verified"] = True
    return {
        "id": eid,
        "entity_type": etype,
        "name": name,
        "aliases_json": json.dumps(aliases, ensure_ascii=False),
        "year_start": year,
        "display_date": ddate,
        "primary_domain_code": dcode,
        "problem_origin": porig,
        "core_mechanism": cmech,
        "worked_example_json": json.dumps(wobj, ensure_ascii=False),
        "known_bottlenecks": kbottle,
        "maturity_stage": stage,
        "is_l1_satellite": sat,
        "is_tech_tree_node": tree,
        "secondary_domains": sec,
        "tech_dimensions": dims,
        "historical_context": hctx,
        "literature_id": lit_id,
    }


TECH_ENTITIES = [
    # 1. Word2Vec (06.01)
    _make_entity(
        "algo_word2vec_2013", "algorithm_method", "Word2Vec 与分布式词向量", ["Word2Vec", "Skip-gram", "CBOW"],
        2013, "2013-01", "06.01",
        "早期 NLP 用 One-hot 独热编码表示词，词表有多大向量就有多维，且任意两个词正交内积为 0（完全看不出“猫”和“狗”比“猫”和“桌子”更相近）。",
        "依据分布假说（共现上下文决定词义），用浅层双线性投影从海量无标注文本预测中心词与上下文词共现，学出低维稠密向量，使语义相近的词在向量空间聚集并支持向量类比运算。",
        {
            "what_it_is": "它是自然语言处理从离散符号步入**连续稠密语义向量空间**的里程碑方法（2013 年 Mikolov 等人提出 Skip-gram 与 CBOW 架构）。",
            "what_it_does": "输入海量无标注语料中的（中心词, 上下文词）滑动窗口共现对，通过负采样二元对数损失优化词向量矩阵，输出每个词的低维稠密语义嵌入。",
            "block2": {
                "core_question": "面对十万级词表的全局 Softmax 分母计算灾难，Skip-gram 负采样（SGNS）怎样把多分类问题转化为“1 个正共现对 + k 个随机负样本”的二元对数损失？",
                "diagram": "lang_word2vec_sgns",
                "formula_groups": [{"name": "公式组 1：Skip-gram 负采样（SGNS）目标函数", "math_key": "lang_w2v_sgns", "note": "把真实共现词对点积推向正无穷（σ→1），把随机采样的无关负词点积压向负无穷（σ(−x)→1），每步只需更新 1+k 个词向量。"}],
                "symbol_table": [
                    ["v_c, u_o", "中心词向量与真实上下文词向量", "两者点积越大表示语义共现关联越强"],
                    ["u_neg", "从词频分布随机抽出的负样本词向量", "作为对照反例推开无关词对"],
                    ["σ(x) = 1/(1+e⁻ˣ)", "Sigmoid 二元概率映射", "把点积得分映射到 (0, 1) 共现概率"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 1 个正上下文对与 1 个负样本词对的 SGNS 损失",
                    "given_data": ["中心词 c='king'，真实上下文正例 o='crown'，点积得分 u_pos·v_c = +2.0", "随机采得负样本 neg='apple'，点积得分 u_neg·v_c = −1.0"],
                    "steps": [
                        "第一步（计算正例判真概率与损失）：σ(+2.0) = 1 / (1 + e⁻²) ≈ 0.8808 ⇒ −ln(0.8808) ≈ 0.1269。",
                        "第二步（计算负例拒真概率与损失）：σ(−(−1.0)) = σ(+1.0) = 1 / (1 + e⁻¹) ≈ 0.7311 ⇒ −ln(0.7311) ≈ 0.3132。",
                        "第三步（求和得到本样本对总损失）：L_SGNS = 0.1269 + 0.3132 = 0.4401。"
                    ],
                    "verification": [
                        "打分项对比校验：本例每个正例计算的打分项从十万级降到 k+1 项（如 k=5 时只需 6 项）；原论文（Mikolov et al., 2013b §2.2、表 1）亦对比了分层 Softmax 与负采样在不同词表与任务上的实际训练耗时与准确率。",
                        "印证第一块核心思想：通过局部共现对比而非全局归一化，Word2Vec 得以在数十亿词语料上高效学出连续语义空间。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【静态单义词局限】Word2Vec 为每个词分配**唯一的静态向量**（One vector per word），无法区分多义词（如“苹果公司”和“吃苹果”共用同一个向量），也未建模语序与长距离句法结构。",
                    "engineering_rule": "【工程经验】在现代大模型中，静态词嵌入已被上下文动态表征（BERT/GPT 的隐藏层）取代；但在超高并发推荐/搜索召回（Item2Vec）、轻量文本聚类与冷启动检索中，静态嵌入因 O(1) 查表速度依然实用。",
                    "measured_bound": "【经典实测口径（Mikolov et al., 2013）】在 Google News 约 1000 亿词规模训练的 Skip-gram 向量在语义与句法词类比基准（如 king−man+woman ≈ queen）上显著超越此前神经网络语言模型（NNLM），且训练耗时从数周降至数小时。"
                },
                "control_intro": "训练高质量词向量时最核心的两个超参数：",
                "control_table": [
                    ["上下文窗口大小 (Window Size)", "句法 vs 主题语义", "中心词左右各看多少个词", "小窗口 (2–3) → 偏重词性与局部句法替换关系", "大窗口 (8–10) → 偏重段落主题与领域关联"],
                    ["高频词下采样与负采样数 k", "停用词抑制与梯度质量", "按词频概率丢弃 'the/的' 等高频虚词", "不降采样 → 大量算力浪费在毫无区分度的停用词上", "适度降采样 + k=5~15 负样本 → 语义聚集更清晰"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接把静态 Word2Vec 当作上下文化语义理解器", "wrong": "用静态词向量平均做复杂否定句或一词多义消歧（如“银行利率” vs “河岸 bank”）。", "consequence": "静态向量把所有义项混成同一个平均向量，且词袋平均完全丢失“狗咬人 vs 人咬狗”的语序。", "fix": "需要语境消歧与句法理解时改用双向/自回归上下文编码器（BERT / LLM）。"},
                    {"title": "翻车坑 ②：遇到未登录词（OOV）直接报错或全部丢成 `&lt;UNK&gt;`", "wrong": "对形态丰富的语言或专业新词直接做整词切分。", "consequence": "生僻词与拼写变体全部退化成同一个 `&lt;UNK&gt;` 向量，信息彻底丢失。", "fix": "采用 FastText 字符 n-gram 或现代标准的 BPE 子词切分。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Mikolov 等（2013，arXiv:1301.3781）《Word2Vec》", "dataset_task": "【① 任务】Google 语义/句法词类比测试集（19,544 条）与大规模语料训练效率评测。", "baseline": "【② 基线】对比 NNLM、RNNLM 与早期 Collobert-Weston 词嵌入。", "result": "【③ 结果】移除非线性隐藏层改为浅层对数双线性投影（Skip-gram/CBOW），速度提升数个数量级且类比准确率大幅领先。", "env": "【④ 环境】单机多线程 C 实现。", "limitation": "【⑤ 局限】每个词只有一个静态向量，无法根据上下文动态消歧多义词。"}]
            }
        },
        "为每个词分配唯一静态向量，无法区分一词多义，也无法直接编码语序与长程句法结构。",
        "production", 1, 1, [("05.01", "离散词符号向连续表示的起点")],
        [("D1_representation_architecture", "primary", "both", "高维正交离散 One-hot 编码", "基于分布共现的低维稠密连续语义向量", "首次让词汇语义相似性与类比关系可用向量内积和加减度量。")],
        [("algorithm", "2013 年 Word2Vec 掀起了 NLP 预训练词向量的第一波普及浪潮。")],
        "lit_mikolov_2013_w2v"
    ),

    # 2. BPE Tokenizer (06.01)
    _make_entity(
        "algo_bpe_tokenizer_2016", "algorithm_method", "子词切分与 BPE 分词器", ["BPE", "Byte-Pair Encoding", "Tokenizer"],
        2016, "2015-08", "06.01",
        "整词词表会导致生僻词/专有名词全部变成未知符 `&lt;UNK&gt;` 且 Embedding 矩阵臃肿；纯字符级切分虽然没有未知词，却会把序列长度拉长 4–5 倍，拖垮序列模型算力与记忆跨度。",
        "从基础字符（或 UTF-8 字节）出发，统计语料中相邻符号对的出现频率，迭代地把最高频相邻符号对合并成新子词加入词表，直到达到目标词表大小，从而兼顾“零未知词”与“紧凑序列长度”。",
        {
            "what_it_is": "它是现代几乎所有大语言模型（GPT、LLaMA、Claude 等）的**标准文本切分入口算法**（2016 年由 Sennrich 等人引入神经机器翻译）。",
            "what_it_does": "训练期按语料共现频率学出一张有序合并规则表（Merge Table）；推理期按规则把任意输入文本确定性地切分为子词 Token ID 序列。",
            "block2": {
                "core_question": "给定一个微型语料及其词频，BPE 算法怎样通过“统计相邻符号对频率 → 合并最高频对”既不丢掉生僻词，又把序列总长度压下来？",
                "diagram": "lang_bpe_merge",
                "formula_groups": [{"name": "公式组 1：BPE 贪心最高频相邻对合并规则", "math_key": "lang_bpe_rule", "note": "每执行一次合并，新子词加入词表，同时语料中所有该符号对出现处长度减 1，总 Token 数严格减少 freq(a*, b*)。"}],
                "symbol_table": [
                    ["&lt;/w&gt;", "词尾边界标记", "区分词中子串与词尾后缀，保证合并后仍能无损还原空格与原词"],
                    ["freq(a, b)", "相邻符号对 (a, b) 在语料中的加权总频次", "决定本轮优先把哪两个碎片粘成一个更长的子词"],
                    ["|V| (词表规模)", "预设的目标子词词表上限（如 32k–128k）", "平衡序列压缩率与输出层 Softmax 嵌入矩阵显存大小"]
                ],
                "worked_problem": {
                    "problem_title": "完整推演题：在 4 词微型语料上执行 BPE 第 1 步合并并计算序列压缩量",
                    "given_data": ["带词尾符的初始字符切分语料与频次：'l o w &lt;/w&gt;' (5次)、'l o w e s t &lt;/w&gt;' (2次)、'n e w e r &lt;/w&gt;' (6次)、'w i d e r &lt;/w&gt;' (3次)", "当前初始总 Token 数 = 4×5 + 7×2 + 6×6 + 6×3 = 20 + 14 + 36 + 18 = 88 个"],
                    "steps": [
                        "第一步（统计所有相邻符号对频次）：('e','r') 出现在 newer(6) 与 wider(3) 中，总频次 = 6 + 3 = 9；('r','&lt;/w&gt;') 同样为 6 + 3 = 9；('l','o') 与 ('o','w') 均为 5 + 2 = 7。",
                        "第二步（按频次选出最高频对执行第 1 轮合并）：('e','r') 与 ('r','&lt;/w&gt;') 同为最高频 9 次，并列时按首次遇到的顺序选 ('e', 'r') 合并为新子词 'er' 并加入词表。",
                        "第三步（更新语料切分并计算新长度）：newer 变为 'n e w er &lt;/w&gt;'（5词），wider 变为 'w i d er &lt;/w&gt;'（5词），语料总 Token 数从 88 降至 88 − 9 = 79 个。"
                    ],
                    "verification": [
                        "压缩守恒校验：5×4 + 2×7 + 6×5 + 3×5 = 20 + 14 + 30 + 15 = 79，恰好等于 88 − 9。",
                        "印证第一块核心思想：高频词根/后缀（如 'er'、'low'）迅速合并成整块；字符级 BPE 可把陌生词拆成已知字符或子词，而完整基础字节覆盖的字节级实现（BBPE）可回退到字节。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【字节级回退保障（Radford et al., 2019 GPT-2 BBPE）】基于字符的 BPE 遇到未见过的外语字符或生僻 Emoji 仍可能产生 `&lt;UNK&gt;`；现代 GPT-2 以降普遍采用 **Byte-level BPE (BBPE)**，以 256 个基础 UTF-8 字节为起点，从而在理论上保证对任意 UTF-8 文本实现 100% 零 `&lt;UNK&gt;` 无损编码。",
                    "engineering_rule": "【工程经验】词表并非越大越好也并非越小越好：词表太小（如 32k）会导致中文/代码被切得极碎、推理上下文与生成耗时翻倍；现代多语种大模型（如 Llama-3 / Qwen）普遍扩至 100k–150k 以显著提升非英语与代码的压缩率。",
                    "measured_bound": "【经典实测口径（Sennrich et al., 2016 ACL）】在 WMT'15 英译德与英译俄任务上，BPE 子词切分在无需超大词表或额外字典回退的条件下，在含大量复合词与生僻词测试集上显著超越传统 `&lt;UNK&gt;` 替换基线（表 1–3：在最佳子词方案下，英→德相对词典回退基线提升 +1.1 BLEU（来自字符二元组），英→俄提升 +1.3 BLEU（来自 BPE）；若看 8 模型集成的联合 BPE 对照，英→德由 24.2 升至 24.7，英→俄由 22.8 升至 24.1）。"
                },
                "control_intro": "设计与训练大模型 Tokenizer 时最关键的两个取舍：",
                "control_table": [
                    ["词表大小 |V| (32k vs 128k)", "序列压缩率 vs 嵌入显存", "决定 Embedding 层与 LM Head 矩阵参数量", "词表大 → 同段文本 Token 更少、推理更快，但词表矩阵占显存更大且低频词训练不足", "词表小 → 词表参数省，但中文/代码序列暴长拖慢注意力"],
                    ["语料语种与代码配比", "跨语言公平性与算力税", "训练 Tokenizer 所用语料的语言分布", "纯英文语料训出的 BPE → 中文一个汉字切出 2–3 个字节 Token，推理费率翻倍", "均衡中英代码语料训练 → 中文与代码压缩率大幅提高"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接用纯英文主导的 32k 分词器微调中文或专业代码模型", "wrong": "未扩词表或未换分词器直接拿老旧英文模型微调中文对话。", "consequence": "常见汉字被拆成 2–3 个 UTF-8 字节碎片，不仅上下文窗口瞬间缩水一半，模型还需额外耗费层数去拼合单字。", "fix": "选用多语种大词表基座或做受控词表扩充（配合均值初始化与充分持续预训练）。"},
                    {"title": "翻车坑 ②：数字按常规高频合并切分导致大数算术错位", "wrong": "把 `123456` 切分成 `[123, 456]` 或 `[12, 345, 6]` 等不规则块。", "consequence": "模型连两位数字的个位和十位对齐都看不清，算术加减乘除准确率大幅受损。", "fix": "在预处理正则中强制将数字拆为单数字（如 Llama-3）或固定 1–3 位切分。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Sennrich, Haddow & Birch（2016，ACL / arXiv:1508.07909）", "dataset_task": "【① 任务】WMT'15 英译德与英译俄开放词汇神经机器翻译。", "baseline": "【② 基线】对比固定整词词表（50k）配合字典 `&lt;UNK&gt;` 替换基线。", "result": "【③ 结果】在基础字符或字节覆盖充分的条件下消除开放词汇 `&lt;UNK&gt;` 瓶颈（表 1–3：英→德字符二元组 +1.1、英→俄 BPE +1.3 BLEU；8 模型集成联合 BPE 英→德 24.2→24.7、英→俄 22.8→24.1）。", "env": "【④ 形式】2016 年 ACL 经典论文（后经 GPT-2 推广为字节级 BBPE 成为行业通用入口）。", "limitation": "【⑤ 局限】贪心合并对大小写、空格和数字切分极敏感，且不同语种间存在“Token 税”不均问题。"}]
            }
        },
        "贪心按频次合并会导致不同语种压缩率不均（Token 税），且不规则数字/空格切分会影响算术与代码对齐。",
        "production", 1, 1, [("05.06.01", "大模型预训练统一文本入口")],
        [("D1_representation_architecture", "primary", "both", "整词词表（大量生僻词退化为 &lt;UNK&gt;）或纯字符超长序列", "基于语料共现频率贪心合并的子词词表（BPE / BBPE）", "字符级拆分子词、字节级回退字节，在兼顾开放词汇覆盖的前提下大幅压缩序列长度。")],
        [("algorithm", "最初源自 1994 年数据压缩算法，2016 年由 Sennrich 引入神经翻译并演化为大模型标准前端。")],
        "lit_sennrich_2016_bpe"
    ),

    # 3. BERT (06.03)
    _make_entity(
        "model_bert_2018", "model_architecture", "BERT 与双向掩码预训练 (MLM)", ["BERT", "MLM", "Masked Language Model"],
        2019, "2018-10", "06.03",
        "单向从左到右的语言模型在编码当前词时看不到后面的上下文，难以胜任完形填空、命名实体识别、阅读理解跨度抽取等需要双侧语境融合的自然语言理解（NLU）任务。",
        "沿用 Transformer 编码器架构，随机选中输入句子中 15% 的位置执行掩码语言建模（MLM：其中 80% 替换为 [MASK]、10% 替换为随机词、10% 保留原词），强迫双向自注意力同时结合左右两侧完整语境来预测原词；微调下游 NLU 任务时只需在顶层接一个轻量分类头。",
        {
            "what_it_is": "它是开启 NLP **“大规模预训练 + 下游微调”**时代的双向理解代表作（2018 年底由 Google Devlin 等人发布）。",
            "what_it_does": "预训练阶段用双向上下文预测 15% 被选中词元（原版还包含下一句预测 NSP，本题演示 MLM）；微调阶段以同一套预训练编码器权重快速适配文本分类、序列标注与抽取式问答。",
            "block2": {
                "core_question": "为什么 BERT 在随机选出 15% 的 Token 后，不把它们全部替换成 `[MASK]`，而是采用 80% `[MASK]` / 10% 随机词 / 10% 保留原词的策略？",
                "diagram": "lang_bert_mlm",
                "formula_groups": [{"name": "公式组 1：BERT 掩码语言模型（MLM）交叉熵损失", "math_key": "lang_bert_mlm_loss", "note": "公式中 w̃ 表示经过 80% [MASK] / 10% 随机词 / 10% 保留原词处理后的完整输入序列；虽然编码器对全部位置都做双向自注意力，但预训练损失只在这 15% 被选中的位置集合 M 上计算。"}],
                "symbol_table": [
                    ["M (掩码位置集合)", "整句中随机抽出的 15% 目标词位置", "只有这些位置参与最终交叉熵反传，避免全句无脑直通复制"],
                    ["80 / 10 / 10 替换规则", "选中位置的三种处理方式", "缓解预训练有 `[MASK]` 而下游微调没有 `[MASK]` 带来的分布不一致"],
                    ["Bidirectional Mask", "全连接非因果注意力掩码", "允许每个词同时看见左右两侧全部上下文"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 20 词句子上 BERT MLM 选中位置分配与交叉熵损失",
                    "given_data": ["输入长度 T = 20 个 Token，按 15% 比例选中 |M| = 20 × 0.15 = 3 个位置", "在位置集合 M 上模型预测原词的概率分别为：0.50、0.80、0.40"],
                    "steps": [
                        "第一步（检验 80/10/10 分布与训练-微调一致性）：3 个位置中按期望约 80%（~2.4 个）替换为 `[MASK]`、10%（~0.3 个）替换为随机词、10%（~0.3 个）保持原词不变（微调阶段输入里从不出现 `[MASK]`，10%/10% 迫使模型对普通可见词也保持语境表征）。",
                        "第二步（计算 3 个选中位置的负对数似然）：−ln(0.50) ≈ 0.6931，−ln(0.80) ≈ 0.2231，−ln(0.40) ≈ 0.9163。",
                        "第三步（求平均 MLM 损失）：L_MLM = (0.6931 + 0.2231 + 0.9163) / 3 = 1.8325 / 3 ≈ 0.6108。"
                    ],
                    "verification": [
                        "单步计算效率校验：每步只有 15% 位置计算监督损失，因此 BERT 预训练收敛所需的样本步数通常比逐词监督的自回归 CLM 更多，但换来了双侧深度语义融合。",
                        "印证第一块核心思想：正是这 80/10/10 的巧妙设计，把自监督完形填空无缝桥接到了无 `[MASK]` 的下游真实文本分类与抽取任务。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【理解强、生成弱的结构分工】由于采用全双向非因果注意力且假设被遮蔽词之间条件独立，BERT 极度擅长判别式理解（分类、NER、语义检索 Embedding），但不适合直接用于开放式长文本自回归生成（与 GPT 形成鲜明互补）。",
                    "engineering_rule": "【工程经验】尽管开放对话大模型已全面转向 Decoder-only GPT 路线，但在工业界**向量检索编码器（BGE / E5 / Sentence-BERT）、重排器（Reranker）与超低延迟意图分类/风控审核**场景中，双向 Encoder 架构（BERT/RoBERTa 变体）因计算轻量、双侧语义饱满至今仍是主力。",
                    "measured_bound": "【经典实测口径（Devlin et al., 2019 NAACL 表 1–2）】BERT-Large 在 GLUE 基准上取得 80.5% 平均分（较此前最佳绝对提升 7.7 个百分点）、在 MultiNLI 达 86.7% 准确率、在 SQuAD v1.1 测试集（7 模型集成并加入 TriviaQA 数据配置，表 2）上达 93.2 F1（超越当时人类参考基线 91.2）。"
                },
                "control_intro": "预训练或微调双向 Encoder 时的两个核心控制点：",
                "control_table": [
                    ["掩码比例与全词掩码 (WWM)", "任务难度控制", "中文或英文多子词是否整词一起遮蔽", "仅遮单个子词 → 模型靠相邻半截字轻易猜出，学不到深层语义", "全词掩码 (Whole Word Masking) → 显著提升中文语义表征"],
                    ["下游微调头与池化方式", "表示提取方式", "取 `[CLS]` 还是对有效 Token 做 Mean Pooling", "未经过对比学习的原生 `[CLS]` 直接算余弦相似度效果很差", "语义检索需经对比微调并常取 Mean Pooling"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接拿原生 BERT `[CLS]` 向量做文本相似度检索", "wrong": "未做句向量对比微调，直接提取原生 BERT 最后一层 `[CLS]` 算余弦相似度。", "consequence": "原生 BERT 句子向量存在各向异性坍塌，相似度甚至不如简单 TF-IDF。", "fix": "使用经对比学习微调的专用嵌入模型（如 Sentence-BERT / BGE / E5）。"},
                    {"title": "翻车坑 ②：企图用双向 BERT 像 GPT 一样自回归续写长文章", "wrong": "把双向掩码模型硬套到开放式多轮对话生成中。", "consequence": "缺乏严格因果自回归概率链，生成长句连贯性与效率远逊于 Decoder-only 模型。", "fix": "开放生成与对话任务一律采用因果自回归（CLM）大模型。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Devlin 等（2019，NAACL / arXiv:1810.04805）《BERT》", "dataset_task": "【① 任务】GLUE（8 项 NLU 任务）、SQuAD v1.1/v2.0 抽取式阅读理解与 SWAG 常识推理。", "baseline": "【② 基线】对比 ELMo、OpenAI GPT（单向 Transformer）及此前任务专用架构。", "result": "【③ 结果（表 1–3）】BERT-Large 在 GLUE 达 80.5%（+7.7%）、SQuAD v1.1（7 模型集成并加入 TriviaQA 数据配置，表 2）达 93.2 F1；消融证明双向 MLM 是超越单向语言模型的关键。", "env": "【④ 环境】BooksCorpus (800M 词) + 英文维基百科 (2500M 词)，Cloud TPU 预训练。", "limitation": "【⑤ 局限】预训练 `[MASK]` 与微调无掩码存在轻微失配，且无法直接执行高效自回归生成（后续 RoBERTa 取消 NSP 任务并优化训练进一步提分）。"}]
            }
        },
        "双向编码架构不适合自回归开放生成，且预训练期 `[MASK]` 符在下游微调中并不存在（带来轻微分布失配）。",
        "production", 1, 1, [("05.04", "Transformer 双向编码器分支")],
        [("D2_task_objective_constraint", "primary", "training", "单向从左到右语言模型或浅层静态词向量", "15% 随机掩码（80/10/10）双向完形填空目标（MLM）", "使同一 Transformer 架构学出融合左右双侧语境的深层理解表征。")],
        [("algorithm", "2018 年底引爆“预训练+微调”范式，至今仍是工业检索 Embedding 与 Reranker 核心底座。")],
        "lit_devlin_2019_bert"
    ),

    # 4. GPT-3 / CLM & ICL (06.04)
    _make_entity(
        "model_gpt3_2020", "model_architecture", "GPT 系列与自回归上下文学习 (CLM / ICL)", ["GPT-3", "CLM", "In-Context Learning"],
        2020, "2020-05", "06.04",
        "BERT 范式虽然强大，但每换一个新任务仍需收集数千条标注数据重新做梯度微调；人们渴望一个不改模型权重、仅凭在提示词里给几个示例就能直接泛化到新任务的通用模型。",
        "沿用纯解码器（Decoder-only）Transformer，施加下三角因果掩码执行最简洁的“预测下一个词（CLM）”自回归预训练；当参数与数据扩展至千亿级（GPT-3 175B）时，模型涌现出无需任何梯度更新的“上下文学习（In-Context Learning）”能力。",
        {
            "what_it_is": "它是确立现代大语言模型**纯解码器自回归范式**的里程碑（2018 GPT-1 奠基，2020 年 GPT-3 175B 首次震撼展示 Few-Shot 上下文学习）。",
            "what_it_does": "训练期按链式法则对每个位置预测下一词计算因果交叉熵；推理期只需在 Prompt 中放入 0-shot 指令或几个示范样例（Few-shot），不更新任何权重即可完成新任务。",
            "block2": {
                "core_question": "自回归因果语言模型（CLM）怎样通过概率链式法则把整段文本的概率拆解为逐词条件概率乘积，并与困惑度（Perplexity）直接挂钩？",
                "diagram": "lang_gpt_clm",
                "formula_groups": [{"name": "公式组 1：自回归概率链式分解与困惑度（PPL）", "math_key": "lang_clm_ppl", "note": "每个位置只能看到前面词元（因果掩码），所有位置同时参与下一词预测训练；困惑度越低说明模型对下文预测越确定精准。"}],
                "symbol_table": [
                    ["P(w_t | w_<t)", "给定前文全部词元条件下，预测第 t 个词的条件概率", "由 Decoder-only Transformer 配合下三角因果掩码并行算出"],
                    ["NLL (平均负对数似然)", "全部词元交叉熵损失的平均值", "预训练直接优化的核心标量损失"],
                    ["PPL = exp(NLL)", "困惑度（Perplexity）", "可直观理解为模型每步平均在多少个等可能候选词中犹豫（越低越好）"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 3 词句子的自回归联合概率、平均 NLL 损失与困惑度 PPL",
                    "given_data": ["3 词序列 (w₁, w₂, w₃)，自回归模型在各步给出的条件概率分别为：", "给定句首标记 &lt;bos&gt; 预测首词 P(w₁ | &lt;bos&gt;) = 0.20，以及 P(w₂ | w₁) = 0.50，P(w₃ | w₁, w₂) = 0.80"],
                    "steps": [
                        "第一步（计算整句联合概率）：P(w₁, w₂, w₃) = 0.20 × 0.50 × 0.80 = 0.080。",
                        "第二步（计算平均负对数似然 NLL）：NLL = −(ln 0.20 + ln 0.50 + ln 0.80) / 3 = (1.6094 + 0.6931 + 0.2231) / 3 = 2.5256 / 3 ≈ 0.8419。",
                        "第三步（计算模型困惑度 PPL）：PPL = exp(0.8419) = (1 / 0.080)^(1/3) = 12.5^(1/3) ≈ 2.3208。"
                    ],
                    "verification": [
                        "密度校验：相比 BERT 每次只在 15% 选中位置计算损失，CLM 对所有有效的下一词预测位置计损失，训练信号稠密且自然统一生成与理解。",
                        "印证第一块核心思想：正是这种简洁无偏的下一词预测目标随规模放大，催生了超越单一任务微调的通用上下文学习能力。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【上下文学习（ICL）边界（Brown et al., 2020）】GPT-3 证明了无需梯度更新的 Few-Shot 提示在许多翻译、问答与常识任务上可逼近微调模型；但原论文也诚实指出，在部分自然语言推理（如 ANLI、WiC）及需要严格对比双句关系的任务上，纯上下文提示仍明显落后于专有双向微调模型（如 RoBERTa/T5），且原生预训练模型尚未对齐人类指令偏好。",
                    "engineering_rule": "【工程经验】现代开源与闭源大语言模型几乎统一采用 GPT 开创的 Decoder-only + CLM 路线（辅以 RoPE、GQA、SwiGLU 优化）；在具体业务落地时，遵循“Zero/Few-shot Prompting → RAG 注入知识 → SFT/DPO 专属微调”的渐进成本阶梯。",
                    "measured_bound": "【经典实测口径（Brown et al., 2020, NeurIPS）】GPT-3 拥有 175B 参数、在约 3,000 亿 Token 上训练；在 TriviaQA 上 Few-shot 达 71.2% 准确率、在 LAMBADA 上达 86.4%、在 SuperGLUE 上 71.8（仍略低于当时 SOTA 89.0），并首次量化了 0-shot → 1-shot → Few-shot 随参数规模平滑跃升的趋势。"
                },
                "control_intro": "使用自回归大语言模型（CLM / ICL）推理时的两个核心调控旋钮：",
                "control_table": [
                    ["Few-Shot 示例选择与顺序", "上下文学习方差控制", "Prompt 中放入哪些演示样例及其排列顺序", "样例格式混乱或全放同一类标签 → 模型受近期偏见严重跑偏", "挑选语义相似、标签均衡的示例 → 显著稳住输出格式"],
                    ["解码采样策略 (Temperature / Top-p)", "确定性 vs 创造性", "控制对输出词表概率分布的平坦化与截断", "Temperature=0（贪心）→ 适合事实提取与代码确定性输出", "Temperature=0.7–1.0 + Top-p → 适合头脑风暴与创意写作"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把未对齐的纯 CLM 基座模型当成对话助手直接给终端用户使用", "wrong": "直接让只做过下一词预测预训练的 Base Model 回答用户提问。", "consequence": "模型不知道自己在回答问题，常常接着用户问题继续编出第二个问题、第三个问题（续写惯性）。", "fix": "必须经过 SFT 指令微调与 RLHF/DPO 对齐，或用明确的对话模板配合 Few-shot 示例引导。"},
                    {"title": "翻车坑 ②：对 Few-shot 示例顺序与格式敏感度掉以轻心", "wrong": "把最后一条示例固定放同一类别答案，上线后发现模型总是复读那个类别。", "consequence": "自回归模型存在显著的“近因偏见”（Recency Bias）与多数标签偏见。", "fix": "均衡示例类别并随机打乱，或通过校准（Calibration）修正先验偏移。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Brown 等（2020，NeurIPS / arXiv:2005.14165）《GPT-3》", "dataset_task": "【① 任务】跨越 42 个公开基准评测 0-shot、1-shot 与 Few-shot（10–100 示例）在无任何梯度更新下的表现。", "baseline": "【② 基线】对比从 125M 到 13B 的同系列小模型，以及全量微调 SOTA 模型（BERT/RoBERTa/T5）。", "result": "【③ 结果】175B GPT-3 在 TriviaQA (71.2%)、CoQA、WebQS 等开放知识问答与 3 位数加减上接近或超越微调 SOTA，但在 ANLI 等推理任务上仍有明显短板。", "env": "【④ 环境】CommonCrawl 过滤+WebText2+Books+Wiki 约 300B Token 预训练，微软 Azure 集群。", "limitation": "【⑤ 局限】纯无监督 CLM 目标未经过人类意图对齐（直接催生了 2022 年 InstructGPT），且 175B 推理成本高昂。"}]
            }
        },
        "原生纯 CLM 基座缺乏人类指令对齐且对 Prompt 示例排列敏感；在部分严格判别推理基准上，未微调提示仍弱于专有双向微调。",
        "production", 1, 1, [("05.06.01", "自回归预训练主范式")],
        [("D2_task_objective_constraint", "primary", "training", "依赖标注数据微调或 15% 掩码理解目标", "全序列 100% 位置因果下一词预测（CLM）+ 规模化上下文学习", "用单一无监督生成目标统一理解与生成，催生零微调 Few-Shot 泛化能力。")],
        [("algorithm", "2020 年 GPT-3 确立了 Decoder-only 路线和大模型“预训练+提示”的新时代。")],
        "lit_brown_2020_gpt3"
    ),

    # 5. Chain-of-Thought (06.05)
    _make_entity(
        "paradigm_cot_prompt_2022", "algorithm_method", "思维链提示与多步推理 (Chain-of-Thought)", ["CoT", "Chain-of-Thought"],
        2022, "2022-01", "06.05",
        "自回归大模型对每个输出 Token 只分配一次固定深度的前向传播算力（System 1 直觉）；面对需要多步算术、逻辑推导或符号追踪的问题，如果强迫它“一步直接吐出最终答案”，中间状态根本装不下多步计算，极易算错。",
        "通过在少样本示例中演示“把问题拆成中间推理步骤”或使用“让我们一步步思考”引导，让模型先在上下文窗口里写出中间思考 Token 作为可读写草稿纸（Scratchpad），把多步推理的计算负载摊薄到多个生成步上，再输出最终答案。",
        {
            "what_it_is": "它是释放大语言模型**多步算术、符号与常识推理潜力**的关键提示与推理范式（2022 年由 Google Wei 等人系统提出）。",
            "what_it_does": "不改变模型任何权重，仅通过诱导模型在最终答案前显式生成中间推理步骤文本，将单步固定深度计算扩展为与问题步数成正比的序贯计算。",
            "block2": {
                "core_question": "为什么把“直接输出答案”改成先写出中间步骤文本（CoT），就能大幅提高自回归大模型在多步应用题上的正确率？",
                "diagram": "lang_cot_scratchpad",
                "formula_groups": [{"name": "公式组 1：思维链边际分解与串联步长分解", "math_key": "lang_cot_prob", "note": "直接 P(a|x) 要求单次前向穿透所有逻辑跳数；引入中间步骤 z 后变成先生成可观测步骤 P(z|x) 再据此得出答案 P(a|x,z)。"}],
                "symbol_table": [
                    ["z (中间思维链)", "模型自己写出的逐步推导文本 Token", "充当自回归模型的外部“工作记忆草稿纸”"],
                    ["k (推理步骤数)", "问题拆解后的子步骤数量", "每多写一步 z_i，模型就多获得一次完整的 Transformer 全层前向计算"],
                    ["P(a | x, z)", "看到自己写出的中间推导后再出最终答案", "难度从多跳心算骤降为单步汇总"]
                ],
                "worked_problem": {
                    "problem_title": "条件概率计算：在给定每步条件成功概率的条件下，计算两步都正确的概率",
                    "given_data": ["某 2 步算术应用题需要计算 (12 + 8) × 3", "教学设定：假设单步直出答对率为 0.20；若拆成显式两步，设第一步正确率为 0.90，且在第一步正确的条件下第二步正确率亦为 0.90（此数值为教学条件设定，非实测数据）"],
                    "steps": [
                        "第一步（标准直出提示 Standard Prompting）：模型必须在生成第 1 个答案 Token 的单次前向中同时完成加法与乘法，成功率为 20.0%。",
                        "第二步（思维链分解 Chain-of-Thought）：模型先用多个 Token 写出 `12+8=20`（第一步成功概率 0.90），将其留在上下文中；随后基于 `20` 再做单步乘法 `20×3=60`（第二步成功概率 0.90）。",
                        "第三步（计算两步串联都正确的条件概率乘积）：P_both = 0.90 × 0.90 = 0.81（81.0%）；注意这演示的是给定每步条件准确率后的乘法组合，具体实测增益见第三块表 2 审计。"
                    ],
                    "verification": [
                        "计算图深度校验：每输出一个中间 Token，Transformer 全部 L 层网络都会重新执行一次完整计算并把结果写进 KV Cache 供后续步骤读取，等效于动态加深了计算图深度。",
                        "印证第一块核心思想：思维链并非玄学魔法，而是为固定层深的自回归模型外接了按需伸缩的“文本草稿纸”。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【规模涌现与忠实度边界（Wei et al., 2022; Turpin et al., 2023）】Wei 等人发现 CoT 在小模型（<10B）上收益微弱甚至不如直接作答（易写出流畅但胡乱的伪推理），直到模型达到约百亿至千亿参数规模才出现明显跃升。此外，模型写出的 CoT 文本有时只是“事后合理化”而非其内部真实决策依据（Faithfulness 问题）。",
                    "engineering_rule": "【工程经验】CoT 是后续自洽性多数投票（Self-Consistency）与新一代强化学习长思考模型（o1 / DeepSeek-R1）的直接概念前身；但在工程上，对简单事实提取应关闭显式长 CoT 以免白白消耗延迟与输出费用。",
                    "measured_bound": "【经典实测口径（Wei et al., 2022 表 2 & Wang et al., 2023）】在 GSM8K 基准上，Wei 等人 (2022) 报告 PaLM 540B 标准提示为 17.9%，加入 8 条 CoT 示例后升至 56.9%；随后 Wang 等人 (2022/2023) 通过自洽性多数投票（Self-Consistency）将 PaLM 540B 在 GSM8K 进一步提升至 74.4%。"
                },
                "control_intro": "设计思维链提示或推理流水线时的两个关键控制项：",
                "control_table": [
                    ["Few-shot CoT vs Zero-shot CoT", "格式稳定性 vs 通用性", "给 4–8 个手写推理示范还是仅加一句 'Let's think step by step'", "Few-shot CoT → 推理粒度与输出格式极其可控", "Zero-shot CoT → 零成本通用，但有时步骤跳跃"],
                    ["Self-Consistency (多路投票)", "方差抑制", "采样多条 CoT 路径并对最终答案多数投票", "单条贪心 CoT → 一步算错就全错", "采样 N=5~16 路取众数 → 显著压低偶发计算失误"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：在几十亿参数以下的小模型上盲目套用复杂 CoT 提示", "wrong": "对未经专门推理蒸馏的 1B–3B 小模型硬塞长篇复杂思维链模板。", "consequence": "小模型语言连贯性不足以支撑长链逻辑不漂移，中途算错后反而被自己写出的错误中间步骤带偏。", "fix": "对小模型优先使用经过长 CoT 强化学习或强模型推理轨迹蒸馏（Distillation）的模型。"},
                    {"title": "翻车坑 ②：轻信模型写出的 CoT 过程一定忠实反映其真实因果推理", "wrong": "认为只要 CoT 看着逻辑通顺，模型就一定是靠这条逻辑得出结论的。", "consequence": "研究表明 Prompt 中掺入微妙偏见提示时，模型会在 CoT 里编造看似合理却完全隐瞒偏见来源的说辞。", "fix": "关键决策应配合外部代码/计算器工具执行中间步骤（PAL / Tool-augmented CoT）。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Wei 等（2022，NeurIPS / arXiv:2201.11903）《Chain-of-Thought》", "dataset_task": "【① 任务】GSM8K、SVAMP、ASDiv、AQuA 等数学应用题，以及常识推理（CSQA/StrategyQA）与符号操作（Last Letter/Coin Flip）。", "baseline": "【② 基线】对比相同模型与相同示例数量但去掉中间推理过程的 Standard Prompting 基线。", "result": "【③ 结果】PaLM 540B 在 GSM8K 从 17.9% 跃升至 56.9%，且证明增益随模型规模呈现明显的规模涌现特征。", "env": "【④ 环境】LaMDA 137B、GPT-3 175B 与 PaLM 8B/62B/540B 评估。", "limitation": "【⑤ 局限】人工编写高质量思维链示例耗时且仅在足够大模型上有效（后来被 RL 自动探索长 CoT 所突破）。"}]
            }
        },
        "在小模型上收益有限甚至容易中途算错带偏后续；且生成的文本推理链并不总能忠实反映模型内部真实计算依据。",
        "production", 1, 1, [("05.06.04", "推理时计算扩展的提示前身")],
        [("D3_learning_reasoning_planning", "primary", "runtime", "单次前向直接输出最终答案", "先在上下文输出中间推理步骤 Token 作为可读写草稿纸，再得出最终答案", "把固定层深的单步计算扩展为与问题复杂度匹配的序贯推理深度。")],
        [("algorithm", "2022 年提出后迅速成为大模型提示工程标准技巧，并直接启发了 2024 年强化学习内化长思考模型。")],
        "lit_wei_2022_cot"
    ),

    # 6. Codex / Code LLMs (06.06)
    _make_entity(
        "model_codex_2021", "model_architecture", "代码大模型与程序合成 (Codex / HumanEval)", ["Codex", "HumanEval", "Code LLM"],
        2021, "2021-07", "06.06",
        "自然语言文本往往缺乏严格的可执行真值检验，而传统基于规则/搜索的程序合成方法又难以理解人类用自然语言描述的开放编程意图。",
        "在数百 GB 公开开源代码（如 GitHub Python 代码库）上继续微调/预训练自回归大模型，使其学会从函数签名与自然语言文档字符串（Docstring）合成可执行程序，并建立基于真实单元测试沙盒的 `pass@k` 无偏评测准则。",
        {
            "what_it_is": "它是开启 **AI 辅助编程（GitHub Copilot）与代码智能时代**的奠基工作（2021 年由 OpenAI Chen 等人在《Evaluating Large Language Models Trained on Code》提出）。",
            "what_it_does": "输入函数头定义、自然语言需求注释与上下文代码，自回归生成完整函数体；评测期在隔离沙盒中运行隐藏单元测试，用无偏组合公式计算 `pass@k` 功能正确率。",
            "block2": {
                "core_question": "为什么代码合成不能再用翻译的 BLEU 分数评价，而要引入基于单元测试的 `pass@k`，且为什么要使用组合数无偏公式而非直接算 `1 − (1−c/n)^k`？",
                "diagram": "lang_codex_passk",
                "formula_groups": [{"name": "公式组 1：HumanEval 无偏 pass@k 组合估计公式", "math_key": "lang_codex_passk_eq", "note": "为避免采样方差过大，陈等人在原文 §2.1 中先生成 n ≥ k 个候选程序并测出通过数 c，再通过组合抽取概率计算无偏估计。"}],
                "symbol_table": [
                    ["n (总采样程序数)", "对同一道编程题生成的候选代码总份数（如 n=200）", "确保抽样估计方差足够低"],
                    ["c (通过测试数)", "在隔离沙盒里跑通全部单元测试的正确代码份数", "以真实可执行功能等价性（Functional Correctness）替代文本相似度"],
                    ["pass@k", "任意抽取 k 份代码中至少有 1 份通过全部测试的无偏概率", "直接衡量“给开发者提供 k 个候选或重复试 k 次”时的实际解决率"]
                ],
                "worked_problem": {
                    "problem_title": "完整组合推演：在 n = 10 份生成代码中测出 c = 3 份通过测试，计算无偏 pass@2",
                    "given_data": ["某道 HumanEval 编程题共生成 n = 10 份候选 Python 实现", "经单元测试沙盒运行，其中 c = 3 份通过全部断言（其余 n − c = 7 份失败）", "需计算目标指标：k = 2 时的无偏 pass@2"],
                    "steps": [
                        "第一步（计算从 10 份里任抽 2 份的总组合数）：C(10, 2) = (10 × 9) / 2 = 45。",
                        "第二步（计算抽到的 2 份“全部来自 7 份失败代码”的组合数）：C(10 − 3, 2) = C(7, 2) = (7 × 6) / 2 = 21。",
                        "第三步（求至少 1 份通过的无偏概率 pass@2）：pass@2 = 1 − (21 / 45) = 1 − (7 / 15) = 8 / 15 ≈ 0.5333（53.33%）。"
                    ],
                    "verification": [
                        "无偏性校验：若错用有偏近似 `1 − (1 − 3/10)² = 1 − 0.49 = 0.5100`，会低估真实无放回抽样的 pass@2（0.5333），组合公式则严格无偏。",
                        "印证第一块核心思想：正是把评测标准从“代码长得像不像参考答案（BLEU）”转为“能不能真正跑过单元测试（pass@k）”，才让代码大模型得以稳步迭代并成为智能体（Agent）执行工具的核心引擎。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【功能正确性 vs 安全性与多文件上下文边界】即使代码语法合法、能跑过简单单元测试，生成代码仍可能包含**安全漏洞（SQL 注入/硬编码密钥）、过时 API 调用、以及跨多文件仓库级依赖遗漏**；且单次生成（pass@1）与多路采样（pass@100）之间存在巨大鸿沟。",
                    "engineering_rule": "【工程经验】代码生成拥有编译器和单元测试这两个“可执行验证信号”（通过测试代表满足测试覆盖到的行为），非常适合配合 **执行反馈迭代修复（Generate → Run Test → Fix Error Trace）** 或 Fill-in-the-Middle (FIM) 中间填充补全；生产落地必须在严格隔离容器（Docker/Firecracker）中执行生成代码。",
                    "measured_bound": "【经典实测口径（Chen et al., 2021, arXiv:2107.03374）】12B 参数的 Codex 在独立创建的 164 道手写 Python 编程题基准 **HumanEval** 上，单次 pass@1 达 28.81%、pass@100 达 72.31%（而未在代码上专门微调的 175B GPT-3 在同一基准上仅为 0%），随后配合重复采样过滤策略在工程中广泛落地。"
                },
                "control_intro": "使用代码大模型时决定可用性与安全性的核心控制点：",
                "control_table": [
                    ["采样温度 T 与 k 的协同", "pass@1 vs pass@k 权衡", "单次直接采纳用低温，多路搜索挑优用高温", "pass@1 用高温 → 引入随机语法错误降低单次命中率", "pass@1 设 T=0~0.2；pass@100 设 T=0.6~0.8 增加候选多样性"],
                    ["上下文检索与 FIM 中间填充", "仓库级补全准确率", "不仅看光标前代码，还结合光标后代码与跨文件引用", "仅看单文件前缀 → 频繁幻觉调用不存在的函数签名", "Repo-level RAG + FIM 双侧感知 → 大幅降低接口幻觉"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接用字符串匹配或 BLEU 评估生成代码，忽略真实执行测试", "wrong": "用标准答案代码的 BLEU 或编辑距离来给模型打分。", "consequence": "两段变量名不同但逻辑完全等价的正确代码可能 BLEU 很低，而只差一个符号死循环的错代码 BLEU 却极高。", "fix": "在隔离沙盒中运行真实单元测试用例，统一按 `pass@k` 功能正确率评测。"},
                    {"title": "翻车坑 ②：在宿主机无隔离环境下直接 `exec()` 模型生成的未知代码", "wrong": "为了跑自动测试反馈，直接在本地或生产服务器进程里 `exec` 大模型输出的 Python 脚本。", "consequence": "生成代码可能包含误删文件、无限 Fork 炸弹或恶意依赖注入，直接破坏宿主环境。", "fix": "所有代码验证必须放在无特权、断网、限时限内存的沙盒容器中运行。"}
                ],
                "evidence_audits": [{"title": "奠基论文审计：Chen 等（2021，arXiv:2107.03374）《Evaluating LLMs Trained on Code》", "dataset_task": "【① 数据集与任务】在 159 GB GitHub Python 代码上微调 GPT-3 家族（最高 12B），并在新发布的 164 道手写 Python 算法题 **HumanEval** 上评测功能正确率。", "baseline": "【② 基线】对比原始 175B GPT-3（0% pass@1）、GPT-Neo 2.7B（6.41%）与 TabNine。", "result": "【③ 结果（表 1–3）】Codex-12B 在 HumanEval 取得 28.81% pass@1 与 72.31% pass@100；建立无偏 `pass@k` 组合估计方法成为行业统一基准。", "env": "【④ 环境】159 GB 过滤后 Python 代码微调，隔离沙盒单元测试执行。", "limitation": "【⑤ 局限】HumanEval 仅测单函数短算法题，后续 SWE-bench 等进一步把评测推向真实多文件 GitHub 仓库 Issue 修复。"}]
            }
        },
        "单文件局部视角难以覆盖复杂多文件仓库依赖，且生成代码存在安全漏洞与幻觉 API 风险，必须配合沙盒执行验证。",
        "production", 1, 1, [("05.06.04", "代码沙盒提供可执行验证信号")],
        [("D5_data_compute_eval", "primary", "both", "以静态文本相似度 BLEU 衡量程序合成", "百 GB 级代码语料训练 + 沙盒单元测试驱动的无偏 pass@k 评测", "打通“自然语言意图 → 可执行代码 → 沙盒反馈修正”的闭环，奠定 AI 编程与工具调用底座。")],
        [("economy", "2021 年 Codex 论文直接催生了 GitHub Copilot 等商业 AI 编程助手的全面普及。")],
        "lit_chen_2021_codex"
    ),

    # 7. 短语式统计机器翻译 (06.02)
    _make_entity(
        "algo_smt_phrase_2003", "algorithm_method", "短语式统计机器翻译 (Phrase-Based SMT)", ["Phrase-Based SMT", "Moses"],
        2003, "2003-05", "06.02",
        "早期基于词对齐的统计翻译（IBM 模型）逐词硬翻译，难以处理固定搭配、习惯用语和跨词块语序重排（例如德语动词后置）。",
        "以连续多词短语（Phrase）作为基本翻译单元，结合短语翻译概率、调序惩罚与目标语言 n-gram 语言模型构成对数线性（Log-linear）打分模型，用束搜索解码出最优译文。",
        {
            "what_it_is": "它是神经网络端到端翻译（Seq2Seq）诞生前统治机器翻译十余年的**经典统计机器翻译范式**（2003 年 Koehn, Och & Marcu 系统定型，代表开源工具为 Moses）。",
            "what_it_does": "从双语平行语料中抽取短语对齐表并结合单语 n-gram 语言模型，通过多特征加权对数线性打分与束搜索输出译文；其固有模块割裂与局部窗口局限直接催生了端到端 Seq2Seq 与软对齐注意力。",
            "block2": {
                "core_question": "短语式 SMT 怎样通过“对数线性特征加权求和”同时平衡短语忠实度（翻译概率）与译文流畅度（目标语言模型）？",
                "diagram": "lang_smt_phrase",
                "formula_groups": [{"name": "公式组 1：对数线性统计机器翻译解码目标", "math_key": "lang_smt_noisy", "note": "将噪声信道模型推广为 M 项特征函数 h_m(e,f) 的加权线性组合（常用 MERT 最小错误率训练调权重 λ_m）。"}],
                "symbol_table": [
                    ["h₁(e, f)", "短语翻译对数概率特征", "衡量候选译文短语与源语短语的对齐忠实度"],
                    ["h₂(e)", "目标语言 n-gram 语言模型对数概率", "衡量译文在目标语言中的语法流畅度"],
                    ["λ_m", "各子特征权重系数", "需人工设计特征并用开发集调参平衡"]
                ],
                "worked_problem": {
                    "problem_title": "完整打分推演：在两条候选译文中用对数线性特征总分选出最优译文",
                    "given_data": ["权重设定：翻译特征 λ₁ = 1.0，语言模型特征 λ₂ = 1.0", "候选译文 A（直译生硬）：h₁ = −1.0，h₂ = −2.0", "候选译文 B（短语地道）：h₁ = −1.2，h₂ = −0.8"],
                    "steps": [
                        "第一步（计算候选 A 对数线性总分）：Score(A) = 1.0×(−1.0) + 1.0×(−2.0) = −3.0。",
                        "第二步（计算候选 B 对数线性总分）：Score(B) = 1.0×(−1.2) + 1.0×(−0.8) = −2.0。",
                        "第三步（比较决策）：Score(B) = −2.0 > Score(A) = −3.0，解码器优先选择短语搭配更自然流畅的候选 B。"
                    ],
                    "verification": [
                        "噪声信道等价校验：当 λ₁=λ₂=1 时，最大化 ln P(f|e) + ln P(e) 严格等价于最大化后验 P(e|f)。",
                        "历史过渡印证：正因为 SMT 必须手工拼装分词、词对齐、短语抽取、调序与 n-gram 多套离散流水线，才引出了 2014 年端到端神经网络“编码整句、逐步生成”的 Seq2Seq 革命。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【流水线割裂局限】短语式 SMT 将翻译拆分为相互独立的统计子模块（GIZA++ 词对齐、短语启发抽取、独立 n-gram LM、MERT 调权），各步误差逐级累积，且受限于局部短语窗口，难以建模长距离跨句语义与形态变化。",
                    "engineering_rule": "【工程经验】通用高质量翻译已全面转向神经机器翻译（NMT / Transformer / LLM）；仅在极少数需要绝对可控硬词典术语匹配、零 GPU 极低功耗的受限嵌入式场景仍有历史参考价值。",
                    "measured_bound": "【经典实测口径（Koehn, Och & Marcu, 2003, HLT-NAACL 图 2、表 3）】在 Europarl 德译英主实验（1,755 条测试句，图 2）上，短语长度限至 3 词即可捕获绝大多数 BLEU 收益，长于 3 词收益有限；在法译英对比评测（表 3）中，IBM Model 4 基线 BLEU 为 0.2787，短语模型提升至 0.3294，加词汇权重的短语模型进一步提升至 0.3389。"
                },
                "control_intro": "短语式统计翻译系统的两个核心控制因素：",
                "control_table": [
                    ["最大短语长度 (Max Phrase Length)", "记忆容量 vs 稀疏性", "允许抽取连续多少词的短语对齐块", "长度=1 → 退化回逐词翻译，语序错乱", "长度 3–7 → 捕获常见搭配，再长则数据稀疏难以匹配"],
                    ["调序窗口限制 (Distortion Limit)", "长距调序 vs 搜索爆炸", "允许相邻短语在译文中跨越多少个词重新排列", "限制过严 → 德/日语动词后置翻不顺", "放开无限制 → 束搜索复杂度指数上升"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把 SMT 的局部短语表套用到长距离跨句语法重排", "wrong": "指望只靠 3–5 词局部短语表解决英语-日语/德语间的超长距离从句倒装。", "consequence": "缺乏全局句子语义编码，长句往往翻得支离破碎。", "fix": "改用具备全局上下文编码与注意力软对齐的神经 Seq2Seq / Transformer 翻译模型。"},
                    {"title": "翻车坑 ②：多模块流水线逐级独立调优导致误差累积", "wrong": "单独优化词对齐准确率却发现最终端到端 BLEU 反而下降。", "consequence": "中间统计目标与最终翻译质量目标不一致。", "fix": "采用端到端可微联合训练的神经翻译架构。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Koehn, Och & Marcu（2003，HLT-NAACL pp. 48–54）", "dataset_task": "【① 任务】Europarl 德-英主实验（1,755 条测试句，图 2）及法-英等平行语料机器翻译（BLEU 评测，表 3）。", "baseline": "【② 基线】对比基于词对齐的 IBM Model 4 与不同短语抽取策略。", "result": "【③ 结果】德-英 1,755 句主实验证明短语上限取 3 后收益有限；法-英表 3 为 IBM Model 4 (0.2787) → 短语模型 (0.3294) → 加词汇权重的短语模型 (0.3389)。", "env": "【④ 形式】2003 年统计机器翻译奠基论文（直接促成开源 Moses 引擎）。", "limitation": "【⑤ 局限】离散查表与 n-gram 局部窗口限制了泛化与长距依赖，最终在 2014–2017 年被神经 Seq2Seq 与 Transformer 取代。"}]
            }
        },
        "多模块离散流水线误差累积且缺乏全局语义表征，面对远距离语序调序与未见搭配泛化能力受限。",
        "historical", 1, 1, [("05.03.03", "神经编码器—解码器替代的前代主线")],
        [("D1_representation_architecture", "primary", "both", "逐词映射的 IBM 统计翻译", "短语对齐表 + n-gram 语言模型 + 对数线性多特征联合解码", "大幅改善局部搭配与短距语序，却也因多模块割裂而催生了端到端神经翻译。")],
        [("algorithm", "2003 年定型了随后十余年工业机器翻译的标准流水线。")],
        "lit_koehn_2003_smt"
    ),

    # 8. LLaMA (06.04)
    _make_entity(
        "model_llama_2023", "model_architecture", "LLaMA 与开放权重现代解码器", ["LLaMA", "RMSNorm", "Open-Weight LLM"],
        2023, "2023-02", "06.04",
        "早期闭源千亿模型（如 GPT-3 175B）推理门槛极高，而按 Kaplan 比例训出的超大模型往往处于“参数过剩、数据欠训”状态，中小团队无法在单机/少卡上低成本部署强模型。",
        "整合开源社区验证的高效解码器配方（Pre-RMSNorm、RoPE 旋转位置编码、SwiGLU 激活），严格基于公开可得语料，以远超 Chinchilla 20:1 的充足 Token（1T–1.4T）超训 7B–65B 中小参数模型并开放权重。",
        {
            "what_it_is": "它是引爆**全球开源大模型生态**的现代解码器架构标杆（2023 年 2 月 Meta Touvron 等人发布），证明了“用充足数据超训中小模型”比盲目堆大参数更具推理性价比。",
            "what_it_does": "用去除均值计算的 RMSNorm 与旋转位置编码稳住深层自回归训练，在有限参数预算下喂入万亿级高质量 Token，输出推理部署友好的开源权重基座。",
            "block2": {
                "core_question": "LLaMA 为什么用 RMSNorm 替代传统 LayerNorm？给定隐藏向量 x = [3.0, 4.0]，RMSNorm 怎样省去均值计算仍能稳住激活尺度？",
                "diagram": "lang_llama_arch",
                "formula_groups": [{"name": "公式组 1：RMSNorm 均方根归一化公式", "math_key": "lang_llama_rms", "note": "省略了传统 LayerNorm 减均值 μ 的步骤，仅按均方根缩放向量长度（再乘可学增益 g_i），在保持训练稳定性的同时减少 GPU 访存开销。"}],
                "symbol_table": [
                    ["RMS(x)", "输入向量各分量平方均值的平方根", "仅需一次平方归约，省去均值减法与中心化"],
                    ["g_i", "可学习的逐维度缩放权重", "初始化为 1.0，保留各通道幅度调节自由度"],
                    ["Inference Over-training", "推理友好型超训（如 7B 训 1T Token）", "训练变长但线上推理极快，13B 即在多数基准匹敌 175B GPT-3"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算向量 x = [3.0, 4.0] 的 RMSNorm 归一化输出",
                    "given_data": ["某隐藏层 2 维向量 x = [3.0, 4.0]，可学缩放增益 g = [1.0, 1.0]，取 ε = 0 简化演示"],
                    "steps": [
                        "第一步（计算均方值）：(3.0² + 4.0²) / 2 = (9 + 16) / 2 = 12.5。",
                        "第二步（开方求均方根 RMS(x)）：RMS(x) = √12.5 ≈ 3.5355。",
                        "第三步（逐分量缩放输出）：x̄₁ = 3.0 / 3.5355 ≈ 0.8485，x̄₂ = 4.0 / 3.5355 ≈ 1.1314。"
                    ],
                    "verification": [
                        "均方根单位校验：(0.8485² + 1.1314²) / 2 = (0.7200 + 1.2800) / 2 = 1.0000，输出均方根严格锁定为 1。",
                        "生态影响校验：LLaMA-13B 凭借这套配方与 1T Token 超训，在多数公开基准上超越参数大 13 倍的 GPT-3 175B，直接催生了后续 Alpaca、Vicuna、Qwen、Mistral 等开源生态爆发。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【推理最优 vs 训练最优权衡】初代 LLaMA 明确放弃 Chinchilla 的“单次训练最低 FLOPs 20:1 配比”，对 7B/13B 模型喂入 1T Token（7B 约 143:1、13B 约 77:1），对 33B/65B 喂入 1.4T Token，因为工业场景下模型上线后的总推理算力远超单次训练算力（后续 Llama 3 8B 更推至 15T Token）。",
                    "engineering_rule": "【工程经验】初代 LLaMA 确立了 Pre-RMSNorm + RoPE + SwiGLU 配方，后续 Llama 2（34B/70B）及主流开源稠密解码器进一步引入 GQA（分组查询注意力）压缩 KV Cache；选型时优先看有效上下文窗口（RoPE 基频扩展）与推理吞吐，而非单看原始参数量。",
                    "measured_bound": "【经典实测口径（Touvron et al., 2023, arXiv:2302.13971 表 2–5）】仅用公开语料训练的 LLaMA-13B 在多数标准常识与阅读理解基准上超越 GPT-3 175B；LLaMA-65B 在 MMLU、NaturalQuestions 与代码基准上与 Chinchilla-70B 及 PaLM-540B 具备直接竞争力。"
                },
                "control_intro": "设计或部署 LLaMA 系列开源模型时的核心控制点：",
                "control_table": [
                    ["超训比例 (D / N)", "训练成本 vs 推理单价", "每参数分配多少训练 Token", "20:1 → 训练最省但同等智能需更大参数", "100:1–1500:1 → 训练更久但 7B/8B 即可承担生产主力"],
                    ["RoPE 基频与 GQA 分组数（Llama 2+）", "长文本外推与 KV Cache", "控制旋转编码周期及键值头共享比例", "原版 2k/4k RoPE 直接输 32k → 困惑度崩溃", "拉大 RoPE 基频 (如 500k) + GQA → 长文本稳且显存大幅压缩"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接把未经对话微调的 LLaMA Base 权重当成 ChatGPT 对话", "wrong": "下载 LLaMA-Base 权重直接做开放问答产品。", "consequence": "Base 模型只受过自回归续写训练，容易出现自问自答、停不下来或无拒答边界。", "fix": "选用经过 SFT + RLHF/DPO 对齐的 Instruct/Chat 版本或自行微调。"},
                    {"title": "翻车坑 ②：超越原版预训练上下文长度直接推理不做 RoPE 调整", "wrong": "向仅在 2048/4096 长度训练的模型直接输入 16k 文档。", "consequence": "未见过的相对旋转角度导致注意力分布紊乱，后半段输出彻底退化为乱码。", "fix": "采用 NTK-aware / YaRN 缩放或选用原生支持长上下文的模型。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Touvron 等（2023，arXiv:2302.13971）《LLaMA》", "dataset_task": "【① 任务】常识推理（BoolQ/PIQA/HellaSwag/WinoGrande）、闭卷问答、MMLU、GSM8K 与 HumanEval。", "baseline": "【② 基线】对比 GPT-3 (175B)、Gopher (280B)、Chinchilla (70B) 与 PaLM (540B)。", "result": "【③ 结果】LLaMA-13B 在多数基准上超越 175B GPT-3；65B 整体追平或逼近 Chinchilla-70B 与 PaLM-540B。", "env": "【④ 环境】1.0T–1.4T 公开语料 Token，2048 块 A100-80GB 训练。", "limitation": "【⑤ 局限】初代 LLaMA (2023) 上下文为 2K（2048）、以英文/拉丁语系为主且权重按非商用研究许可申请制发布；Llama 2 扩至 4K 上下文并在 34B/70B 引入 GQA、开放商用许可，Llama 3 进一步扩至 8K–128K。"}]
            }
        },
        "稠密模型推理时每个 Token 仍需激活全部参数；且超训小模型会显著拉长前期预训练集群耗时。",
        "production", 1, 1, [("05.06.01", "推理最优超训配方验证")],
        [("D1_representation_architecture", "primary", "both", "闭源巨无霸 175B+ 参数与 Post-LN", "Pre-RMSNorm + RoPE + SwiGLU 配方 + 万亿 Token 超训中小模型", "以公开权重和低部署门槛引爆全球开源大模型与微调生态。")],
        [("economy", "2023 年 LLaMA 权重公开直接催生了全球开源大模型与端侧部署浪潮。")],
        "lit_touvron_2023_llama"
    ),

    # 9. Sparse MoE / Mixtral (06.04)
    _make_entity(
        "model_moe_mixtral_2024", "model_architecture", "稀疏混合专家模型 (Sparse MoE / Mixtral)", ["MoE", "Mixtral 8x7B", "Sparse Routing"],
        2024, "2024-01", "06.04",
        "稠密模型每生成一个词都必须把所有 FFN 权重乘一遍，参数量越做越大导致训练和推理计算量线性暴涨、延迟居高不下。",
        "将每层前馈网络（FFN）替换为 E 个并行专家网络，并加一个轻量门控路由器（Router）：每个输入词元只被动态路由到得分最高的 Top-K 个专家（如 8 选 2）参与计算，从而将“总参数知识容量”与“单步实际激活计算量”解耦。",
        {
            "what_it_is": "它是打破稠密模型“容量越大、推理越慢”死结的**稀疏条件计算主流架构**（由 Shazeer 2017 / Switch Transformer 2022 推进，2024 年 Mixtral 8×7B 成为开源标杆，并延续至 DeepSeek-V3 等前沿模型）。",
            "what_it_does": "门控网络为每个 Token 计算 E 个专家的权重并仅激活 Top-K 个专家做加权求和，使得总参数达数百亿甚至数千亿的模型，每次推理只需付出约十亿级激活参数的算力代价。",
            "block2": {
                "core_question": "Mixtral 8×7B 总共有 46.7B 参数，为什么每生成一个词实际只激活 12.9B 参数？门控 Top-2 路由权重又是怎样重新归一化的？",
                "diagram": "lang_moe_routing",
                "formula_groups": [{"name": "公式组 1：Top-K 稀疏门控加权输出公式", "math_key": "lang_moe_topk", "note": "先只保留路由器打分最高的 K 个专家 logits，再对这 K 项做 Softmax 归一化得到加权系数，其余 E−K 个专家直接跳过不计算。"}],
                "symbol_table": [
                    ["E (专家总数)", "每层配备的独立 FFN 专家个数（如 Mixtral 取 E=8）", "决定模型的总参数容量与知识记忆上限"],
                    ["K (激活专家数)", "每个 Token 实际路由进入的专家数（如 Top-2）", "决定单步推理的实际浮点计算量（FLOPs）"],
                    ["G_i(x)", "Top-K 归一化后的专家输出混合权重", "确保选中专家输出按相对置信度平滑融合"]
                ],
                "worked_problem": {
                    "problem_title": "完整计算题：计算 Mixtral 风格的 Top-2 路由归一化权重与激活参数量占比",
                    "given_data": ["路由门控对 4 个专家输出原始打分 logits = [2.0, −1.0, 1.0, 0.0]，采用 Top-2 路由", "Mixtral 8×7B 结构拆解（按论文表 1 口径）：非专家共享参数（Attention + Embed + 路由等）≈ 1.61B，共有 8 个专家组，每组独享 FFN 参数 ≈ 5.64B"],
                    "steps": [
                        "第一步（选出 Top-2 专家并做 Softmax 归一化）：最高两项为 E₁ (2.0) 与 E₃ (1.0)，其余 E₂, E₄ 屏蔽；w₁ = e² / (e² + e¹) ≈ 0.7311，w₃ = 1 − 0.7311 = 0.2689。",
                        "第二步（计算总参数量）：Total = 共享参数 1.61B + 8 × 5.64B = 1.61B + 45.12B = 46.73B（约 46.7B）。",
                        "第三步（计算每词元实际激活参数量与占比）：Active = 共享参数 1.61B + 2 × 5.64B = 12.89B（约 12.9B，仅占总参数 46.7B 的约 27.6%！）。"
                    ],
                    "verification": [
                        "路由权重校验：0.7311 + 0.2689 = 1.0000，仅 2 个专家被计算，其余专家前向零 FLOPs。",
                        "工程直觉印证：总参数决定需要多少显存把模型“装下”（46.7B），而激活参数（12.9B）决定生成每个词到底算得“有多快”。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【激活参数 vs 权重显存 vs 实测速度】三者必须分开评估：① **激活参数（12.9B）**决定单词元前向 FLOPs；② **权重显存（46.7B）**在全 GPU 部署下仍需全量驻留显存（CPU Offload 等异构方案除外），单机个人消费级显存反而不如 13B 稠密模型好装；③ **实测推理速度**受硬件平台、量化精度、批大小与跨卡 All-to-All 通信影响，是条件性结论。",
                    "engineering_rule": "【工程经验】MoE 极度适合云端高并发服务端推理与万亿级大模型预训练降本；训练时必须加入辅助负载均衡损失（Auxiliary Load-Balancing Loss 或无辅助偏置调节）防止所有 Token 都挤向少数几个“热门专家”导致训练塌缩。",
                    "measured_bound": "【经典实测口径（Jiang et al., 2024, arXiv:2401.04088）】Mixtral 8×7B 总参 46.7B、每词激活 12.9B，在 MMLU、GSM8K、HumanEval 等多数基准上达到或超越 70B 稠密模型 LLaMA-2 70B 与 GPT-3.5，而每词元激活参数量仅为 70B 稠密模型的约五分之一（表 2；实际推理加速幅度取决于硬件、精度、批大小与通信开销）。"
                },
                "control_intro": "训练与部署稀疏 MoE 模型的两个核心控制项：",
                "control_table": [
                    ["负载均衡策略 (Aux Loss vs Loss-free)", "防专家路由坍塌", "防止 90% 词元全被路由到第 1 个专家而其余专家闲置", "无均衡约束 → 退化成单专家小模型", "均衡系数过大 → 强行把词分给不擅长专家损伤精度"],
                    ["专家粒度 (8×7B 粗粒度 vs 细粒度共享专家)", "知识组合灵活性", "切分少量大专家还是大量小专家+常驻共享专家", "粗粒度 8 选 2 → 路由组合数少", "细粒度（如 DeepSeekMoE 256 选 8 + 共享专家）→ 专业化与收敛更强"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：只看“激活参数 12.9B”，以为单张 24GB 显卡就能轻松跑原精度 Mixtral", "wrong": "以为计算量等于 13B 模型，显存需求也就 26GB 左右。", "consequence": "所有 8 个专家总共 46.7B 权重都必须常驻显存（FP16 需约 93GB+），单卡直接 OOM。", "fix": "按**总参数量**规划显存容量（或进行 4-bit 量化），按**激活参数量**估算计算速度。"},
                    {"title": "翻车坑 ②：多卡专家并行时负载不均导致“长尾等待拖垮吞吐”", "wrong": "微调 MoE 时关闭负载均衡或某领域样本高度集中触发同一专家。", "consequence": "某一张卡堆满 80% 请求，其余卡干等（Straggler），分布式 All-to-All 延迟暴涨。", "fix": "保持合理容量因子（Capacity Factor）或微调时冻结路由器（Router）。"}
                ],
                "evidence_audits": [{"title": "标杆论文审计：Jiang 等（2024，arXiv:2401.04088）《Mixtral of Experts》", "dataset_task": "【① 任务】MMLU、GSM8K、MATH、HumanEval、MBPP 与多语言基准测试。", "baseline": "【② 基线】对比 LLaMA-2 7B/13B/70B 与 GPT-3.5。", "result": "【③ 结果】以 12.9B 激活参数在多数基准追平或超越 70B 稠密 LLaMA-2，并在数学与代码上展现明显优势。", "env": "【④ 环境】8×7B 稀疏路由器（每层 Top-2），32k 上下文。", "limitation": "【⑤ 局限】总参数显存占用依然巨大（46.7B），对个人单卡本地部署不够友好。"}]
            }
        },
        "总参数仍需完整驻留显存，不降低静态显存门槛；且多卡分布式推理受跨卡 All-to-All 路由通信与负载不均制约。",
        "production", 1, 1, [("05.06.01", "稀疏规模扩展主力架构")],
        [("D1_representation_architecture", "primary", "both", "每词激活全部参数的稠密 FFN", "Top-K 稀疏门控路由 + 多并行专家 FFN", "把“总知识参数容量”与“单步前向计算量”解耦，实现大模型高性价比缩放。")],
        [("compute", "2024 年 Mixtral 与后续 DeepSeek-V3 使稀疏 MoE 成为万亿级大模型训练与云端推理的标配。")],
        "lit_jiang_2024_mixtral"
    ),

]

RELATIONS = [
    ("rel_w2v_to_bpe", "algo_word2vec_2013", "algo_bpe_tokenizer_2016", "improves", 1,
     "子词切分应对 OOV", "整词词向量遇到生僻词就变 &lt;UNK&gt; 怎么办？",
     "字符级 BPE 把陌生词拆成已知字符或子词，字节级实现（BBPE）可回退到字节并压低词表膨胀。", "{}"),
    ("rel_w2v_to_bert", "algo_word2vec_2013", "model_bert_2018", "evolves_to", 1,
     "静态词向量走向动态语境", "静态词向量无法区分一词多义怎么办？",
     "BERT 用双向 Transformer 编码器与 MLM 掩码目标，为每个词算出随上下文动态变化的表征。", "{}"),
    ("rel_smt_to_bert", "algo_smt_phrase_2003", "model_bert_2018", "evolves_to", 1,
     "从统计短语跨阶段过渡到神经编码", "短语式 SMT 割裂流水线如何经 Seq2Seq/Transformer 走向统一表示？",
     "神经 Seq2Seq 与软对齐跨过桥梁到 Transformer 后，BERT 进一步将编码器与预训练结合。", "{}"),
    ("rel_bpe_to_gpt3", "algo_bpe_tokenizer_2016", "model_gpt3_2020", "depends_on", 1,
     "字节级子词统一输入入口", "千亿模型如何编码多语种与代码文本？",
     "GPT 系列采用字节级 BPE 作为统一前置分词器，使任意 UTF-8 文本皆可回退字节进入自回归预测。", "{}"),
    ("rel_bert_vs_gpt3", "model_bert_2018", "model_gpt3_2020", "contrasts_with", 1,
     "架构可见范围与预训练目标分化", "编码器/双向/MLM 与解码器/因果/CLM 如何分化？",
     "BERT 采用编码器双向全可见配合 15% 选中位置 MLM 主攻理解；GPT 采用解码器因果可见配合下一词 CLM 统一生成与 ICL。", "{}"),
    ("rel_gpt3_to_llama", "model_gpt3_2020", "model_llama_2023", "improves", 1,
     "开放权重与推理友好超训", "闭源 175B 推理昂贵，中小参数能达到同样智能吗？",
     "LLaMA 用 Pre-RMSNorm/RoPE/SwiGLU 配合万亿级 Token 超训 7B–65B 模型并开放权重。", "{}"),
    ("rel_llama_to_moe", "model_llama_2023", "model_moe_mixtral_2024", "contrasts_with", 1,
     "稠密超训 vs 稀疏路由解耦算力", "在相同开源生态下，稠密架构与稀疏 MoE 如何各自优化推理效率？",
     "Mixtral 基于 Mistral 7B 架构将稠密 FFN 替换为 Top-2 稀疏混合专家，与 LLaMA 稠密超训路线形成对照：以 12.9B 激活算力承载 46.7B 总参数。", "{}"),
    ("rel_gpt3_to_cot", "model_gpt3_2020", "paradigm_cot_prompt_2022", "evolves_to", 1,
     "直觉作答走向显式多步推导", "单次前向装不下多步算术与逻辑推导怎么办？",
     "思维链（CoT）让自回归模型先写出中间思考 Token 作为工作记忆草稿纸，再得出最终答案。", "{}"),
    ("rel_gpt3_to_codex", "model_gpt3_2020", "model_codex_2021", "evolves_to", 1,
     "通用文本走向可执行程序合成", "怎样让自回归大模型理解意图并写出可跑通测试的代码？",
     "Codex 在海量代码上延续预训练并建立基于单元测试沙盒的无偏 pass@k 评测标准。", "{}"),
]

BENCHMARKS = [
    ("model_bert_2018", "lit_devlin_2019_bert", "GLUE / SQuAD v1.1 自然语言理解基准", "GLUE Avg / F1",
     "OpenAI GPT (单向) / ELMo", "72.8 (官方榜单, §4.1)", "BERT-Large: 80.5% GLUE / 93.2 F1 (SQuAD v1.1)", "Cloud TPU", "benchmark", "NAACL 2019 表 1–2"),
    ("model_gpt3_2020", "lit_brown_2020_gpt3", "TriviaQA / LAMBADA / SuperGLUE (Few-Shot)", "Accuracy / Score",
     "13B GPT-3 / Fine-tuned SOTA", "SuperGLUE SOTA 89.0", "175B Few-Shot: TriviaQA 71.2% / LAMBADA 86.4% / SuperGLUE 71.8", "300B Tokens 预训练", "benchmark", "NeurIPS 2020"),
    ("paradigm_cot_prompt_2022", "lit_wei_2022_cot", "GSM8K 小学数学多步推理", "Solve Rate (%)",
     "Standard Prompting (PaLM 540B)", "17.9%", "CoT Prompting: 56.9%（+Self-Consistency 74.4%）", "8 条示范样本", "benchmark", "NeurIPS 2022 表 1"),
    ("model_codex_2021", "lit_chen_2021_codex", "HumanEval Python 程序合成 (164 题)", "pass@k (%)",
     "GPT-3 175B / GPT-Neo 2.7B", "GPT-3: 0% / GPT-Neo: 6.41%", "Codex-12B: pass@1 28.81% / pass@100 72.31%", "159 GB Python 代码微调", "benchmark", "arXiv:2107.03374 表 1–3"),
    ("algo_smt_phrase_2003", "lit_koehn_2003_smt", "Europarl 法-英机器翻译 (表 3) / 德-英短语长度消融 (图 2)", "BLEU",
     "IBM Model 4 (表 3 法-英)", "0.2787", "短语模型 0.3294 / 加词汇权重 0.3389（德-英 1,755 句上限=3 收益有限）", "双语平行语料统计抽取", "benchmark", "HLT-NAACL 2003 图 2, 表 3"),
    ("model_llama_2023", "lit_touvron_2023_llama", "常识推理 / MMLU / NaturalQuestions", "Accuracy / EM",
     "GPT-3 175B / Chinchilla 70B", "GPT-3 175B", "LLaMA-13B 多数基准超 GPT-3；65B 逼近 Chinchilla-70B", "1.0–1.4T 公开 Token", "benchmark", "arXiv:2302.13971 表 2–5"),
    ("model_moe_mixtral_2024", "lit_jiang_2024_mixtral", "MMLU / GSM8K / HumanEval", "Accuracy / pass@1",
     "LLaMA-2 70B (稠密)", "70B 激活参数", "Mixtral 8×7B (仅 12.9B 激活) 追平或超越 70B", "Top-2 稀疏路由", "benchmark", "arXiv:2401.04088"),
]

GLOSSARY = [
    ("term_mlm_vs_clm", "掩码语言建模 vs 因果语言建模 (MLM vs CLM)", "pretraining",
     "MLM 看双侧上下文猜被遮蔽的 15% 词；CLM 仅看左侧前文逐词预测下一个词。",
     "决定了同一套 Transformer 分化为 BERT（理解向）与 GPT（生成向）两大路线。", "none"),
    ("term_icl", "上下文学习 (In-Context Learning, ICL)", "llm",
     "不更新模型任何梯度权重，仅通过在 Prompt 中给出示例即可让大模型适配新任务的能力。",
     "2020 年 GPT-3 175B 首次大规模展示该涌现特性。", "none"),
    ("term_cot", "思维链 (Chain-of-Thought, CoT)", "reasoning",
     "引导模型在最终答案前先生成逐步推导过程，以扩展单步前向计算深度。",
     "2022 年提出后成为大模型数学与逻辑推理的基础方法。", "none"),
]

ENTITY_GLOSSARY = [
    ("model_bert_2018", "term_mlm_vs_clm"),
    ("model_gpt3_2020", "term_mlm_vs_clm"),
    ("model_gpt3_2020", "term_icl"),
    ("paradigm_cot_prompt_2022", "term_cot"),
]

LANG_PLANET_STORY = {
    "title": "语言与预训练大模型演进史：从统计翻译与分词向量，到预训练分化与稀疏开放生态",
    "guide": {
        "problem": "如何把离散人类语言转化为可计算表征，并通过机器翻译过渡、预训练目标分化与稀疏架构演化出通用语言与代码智能？",
        "routes": "语言表示底座（Word2Vec / BPE）→ 机器翻译过渡（短语 SMT → 跨星 Seq2Seq/Transformer ↗）→ 架构与目标分化（BERT vs GPT-3）→ 开放稀疏与推理应用（LLaMA / MoE / CoT / Codex）",
        "start_hint": "已覆盖 06.01–06.06 全部分支共 9 个 V1.0 节点与 2 个实时实验室；跨行星可直达深度学习行星的 Seq2Seq 软对齐与 Transformer 档案。"
    },
    "lead": "母问题：在人类语言高度离散、一词多义且依赖长程语境的约束下，计算机如何从海量无标注文本出发，逐步演进出既能精准理解语义、又能泛化执行多步推理与代码合成的通用大语言模型？\n\n注：神经网络编码器—解码器（Seq2Seq）、软对齐与 Transformer 的通用矩阵原理已收录于「深度学习与神经架构」行星；本行星重点展开分词表示、机器翻译过渡、预训练目标分化、开放权重生态与推理应用。",
    "chapters": [
        {
            "id": "ch1_lang_rep_tokenizer",
            "refs": [
                {"title": "Mikolov et al. (2013a) Word2Vec", "url": "https://arxiv.org/abs/1301.3781"},
                {"title": "Mikolov et al. (2013b) Negative Sampling", "url": "https://arxiv.org/abs/1310.4546"},
                {"title": "Sennrich et al. (2016) BPE Subword Units", "url": "https://arxiv.org/abs/1508.07909"}
            ],
            "era": "第一章 · 语言表示底座（2013—2016）",
            "title": "从稀疏独热符号到连续词向量（Word2Vec）与子词切分（BPE）",
            "paragraphs": [
                "早期统计 NLP 把每个词看作互相正交的离散 ID，既看不出“猫”和“狗”的语义相近，又一遇到生僻词就退化成 `&lt;UNK&gt;`。2013 年 Word2Vec 结合负采样（Mikolov et al., 2013a/2013b）证明：仅靠无标注文本局部窗口共现，就能以每个正例 k+1 项的低开销高效学出支持类比推理的稠密语义向量空间。",
                "但静态词向量每个词只有一个死向量，无法区分多义词，也解决不了生僻复合词切分难题。2016 年 Sennrich 等人将 BPE 引入神经翻译：字符级 BPE 可把陌生词拆成已知字符或子词，而完整基础字节覆盖的字节级实现（BBPE）更可回退到字节，在紧凑序列长度下解决开放词汇表示。"
            ],
            "math_key": "lang_w2v_sgns",
            "lab_type": "lang_bpe_merge_lab",
            "turn_changed": "这一阶段解决了什么：为神经网络输入层确立了“连续分布语义 + 字符/字节级子词切分”的表示基础。",
            "turn_unsolved": "还有什么问题留给下一章：有了词与子词输入，句子级别的翻译与理解怎样从统计流水线走向端到端神经网络？",
            "audit_note": "【史实与边界审计】补引 2013b 负采样原论文；严格区分字符级 BPE 与字节级 BBPE 的回退边界。",
            "linked_nodes": [
                {"id": "algo_word2vec_2013", "name": "Word2Vec"},
                {"id": "algo_bpe_tokenizer_2016", "name": "BPE 分词器"}
            ]
        },
        {
            "id": "ch2_lang_mt_bridge",
            "refs": [
                {"title": "Koehn, Och & Marcu (2003) Phrase-Based SMT", "url": "https://aclanthology.org/N03-1017/"},
                {"title": "Bahdanau et al. (2015) Soft Alignment (跨星档案)", "url": "https://arxiv.org/abs/1409.0473"},
                {"title": "Vaswani et al. (2017) Transformer (跨星档案)", "url": "https://arxiv.org/abs/1706.03762"}
            ],
            "era": "第二章 · 机器翻译的过渡桥梁（2003—2017）",
            "title": "为什么机器翻译提出“编码整句、逐步生成译文”，又怎样把注意力带进主干？",
            "paragraphs": [
                "2003 年起统治机器翻译十余年的短语式统计翻译（Phrase-Based SMT），需要人工拼装词对齐、短语表、调序惩罚与 n-gram 语言模型等离散子模块。各步误差独立累积，遇到远距离语序倒装时往往捉襟见肘——这直接促使研究者思考：能否用单一神经网络“先编码整句语义，再逐步生成译文”？",
                "这一思路先是催生了 Seq2Seq 神经编码器—解码器；紧接着为解决整句压成单一定长向量的瓶颈，Bahdanau 等人 (2015) 引入了软对齐注意力；最终 Vaswani 等人 (2017) 在 Transformer 中用自注意力取代主干循环层（这两项架构原理的完整推导均可点击下方按钮直达「深度学习与神经架构」行星查看，并可点击页首的「返回『语言与预训练大模型』对应章节」按钮一键回到此处）。"
            ],
            "math_key": "lang_smt_noisy",
            "turn_changed": "这一阶段解决了什么：解释了现代大模型架构（Transformer）为何源自机器翻译对“端到端全局语义编码与对齐”的迫切需求。",
            "turn_unsolved": "还有什么问题留给下一章：有了通用的 Transformer 底座之后，语言模型内部又如何围绕“结构选择、可见范围与训练目标”产生分化？",
            "audit_note": "【史实与边界审计】打通“短语式 SMT → Seq2Seq → 软对齐 → Transformer”完整历史桥梁，并与深度学习行星复用档案。",
            "linked_nodes": [
                {"id": "algo_smt_phrase_2003", "name": "短语式统计翻译 SMT"}
            ],
            "cross_planet_links": [
                {"planet_id": "p3_dl_arch", "id": "arch_seq2seq_bahdanau_2014", "name": "Seq2Seq 与软对齐注意力"},
                {"planet_id": "p3_dl_arch", "id": "arch_transformer_2017", "name": "Transformer 架构"}
            ]
        },
        {
            "id": "ch3_lang_mlm_vs_clm",
            "refs": [
                {"title": "Devlin et al. (2019) BERT", "url": "https://arxiv.org/abs/1810.04805"},
                {"title": "Brown et al. (2020) GPT-3", "url": "https://arxiv.org/abs/2005.14165"}
            ],
            "era": "第三章 · 架构、可见范围与预训练目标分化（2018—2020）",
            "title": "编码器 vs 解码器、双向 vs 因果可见范围、MLM vs 下一词预测",
            "paragraphs": [
                "从 2018 到 2020 年，语言大模型围绕三个正交维度分化出两条主线——而不是仅仅换了一个损失函数：① **结构与可见范围**：BERT 采用 Transformer 编码器与全连接双向可见范围，让每个词同时看左右两侧语境；GPT 系列采用纯解码器与下三角因果可见范围，严格屏蔽未来词元。② **预训练目标**：BERT 对 15% 选中位置执行双向完形填空（MLM，外加原版 NSP 句子关系预测）；GPT 则对所有有效的下一词预测位置执行因果自回归交叉熵（CLM）。",
                "两条路线在基准上呈现出清晰的定位分工：BERT-Large 经下游微调后在 GLUE 理解基准取得 80.5% 平均分（SQuAD v1.1 七模型集成加 TriviaQA 达 93.2 F1）；而 GPT-3 (175B) 不经任何梯度微调，在 Few-Shot 少样本条件下即在 TriviaQA 达 71.2%、SuperGLUE 达 71.8（表 3.3、3.8），首次展示出无需微调的上下文学习（ICL）能力。"
            ],
            "math_key": "lang_clm_ppl",
            "lab_type": "lang_mlm_clm_lab",
            "turn_changed": "这一阶段解决了什么：清晰界定了双向编码理解路线与因果解码生成路线的结构、可见性与目标差异。",
            "turn_unsolved": "还有什么问题留给下一章：175B 闭源稠密模型太重且难推理多步逻辑，开源生态与推理范式如何接棒？",
            "audit_note": "【史实与边界审计】分别报告 BERT 微调（GLUE/SQuAD）与 GPT-3 少样本（TriviaQA/SuperGLUE）条件，不混为一谈。",
            "linked_nodes": [
                {"id": "model_bert_2018", "name": "BERT (双向 MLM)"},
                {"id": "model_gpt3_2020", "name": "GPT-3 (因果 CLM)"}
            ]
        },
        {
            "id": "ch4_lang_open_moe_reason",
            "refs": [
                {"title": "Touvron et al. (2023) LLaMA", "url": "https://arxiv.org/abs/2302.13971"},
                {"title": "Jiang et al. (2024) Mixtral of Experts", "url": "https://arxiv.org/abs/2401.04088"},
                {"title": "Wei et al. (2022) Chain-of-Thought", "url": "https://arxiv.org/abs/2201.11903"},
                {"title": "Wang et al. (2023) Self-Consistency", "url": "https://arxiv.org/abs/2203.11171"},
                {"title": "Chen et al. (2021) Codex / HumanEval", "url": "https://arxiv.org/abs/2107.03374"}
            ],
            "era": "第四章 · 开放权重、稀疏专家与推理代码扩展（2021—2024）",
            "title": "LLaMA 超训与 MoE 解耦算力，加上思维链（CoT）与代码验证（Codex）",
            "paragraphs": [
                "GPT-3 之后，模型架构沿着两个方向继续降本增效：2023 年 LLaMA 用 Pre-RMSNorm、RoPE、SwiGLU 与万亿 Token 超训开放权重中小模型（13B 即在多数基准匹敌 175B GPT-3），引爆开源生态（并无缝衔接深度学习行星的 SFT/DPO/LoRA）；2024 年 Mixtral 8×7B 则用 Top-2 稀疏混合专家（MoE）把 46.7B 总参数容量与 12.9B 每词激活计算量解耦。",
                "在能力边界突破上：2022 年 Wei 等人提出思维链（CoT），让 PaLM 540B 在 GSM8K 从 17.9% 跃升至 56.9%（随后 Wang 等人 (2023) 在 56.5% CoT 基线上用自洽性多数投票进一步推至 74.4%）；2021 年 Codex 则在 159 GB 代码上训练，并用隔离沙盒单元测试驱动的无偏 `pass@k` 取代静态文本匹配，开启 AI 编程与可执行验证的新范式。"
            ],
            "math_key": "lang_moe_topk",
            "turn_changed": "这一阶段解决了什么：打通了“开源低成本基座 + 稀疏推理效率 + 分步推理与代码可执行验证”的现代 LLM 全链条。",
            "turn_unsolved": "后续延伸方向：如何把纯文本大模型扩展到图像/音视频多模态世界与外部检索记忆智能体，将在后续行星继续展开。",
            "audit_note": "【史实与边界审计】单列 Wei (2022) 与 Wang (2022/2023) 两组 GSM8K 实验归属；明确 MoE 总参数驻留显存与激活算力的区别。",
            "linked_nodes": [
                {"id": "model_llama_2023", "name": "LLaMA 开放权重"},
                {"id": "model_moe_mixtral_2024", "name": "稀疏 MoE / Mixtral"},
                {"id": "paradigm_cot_prompt_2022", "name": "思维链 CoT"},
                {"id": "model_codex_2021", "name": "Codex / HumanEval"}
            ]
        }
    ]
}

def seed_language_planet(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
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

        extra_lit_links = [
            ("rel_lit_w2v_neg", "algo_word2vec_2013", "lit_mikolov_2013b_neg"),
            ("rel_lit_cot_sc", "paradigm_cot_prompt_2022", "lit_wang_2022_sc"),
        ]
        for rid, src_id, lit_id in extra_lit_links:
            conn.execute(
                """
                INSERT INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge)
                VALUES (?, ?, ?, 'proposed_in', 0)
                ON CONFLICT(id) DO UPDATE SET target_id = excluded.target_id
                """,
                (rid, src_id, lit_id),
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

        for gid, term, cat, tip, story, demo in GLOSSARY:
            conn.execute(
                """
                INSERT INTO glossary_terms (id, term, category, short_tooltip, origin_story_md, interactive_demo_type)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET short_tooltip = excluded.short_tooltip, origin_story_md = excluded.origin_story_md
                """,
                (gid, term, cat, tip, story, demo),
            )

        for eid, tid in ENTITY_GLOSSARY:
            conn.execute(
                "INSERT OR IGNORE INTO entity_glossary_links (entity_id, term_id) VALUES (?, ?)",
                (eid, tid),
            )

        conn.execute(
            "UPDATE planets SET story_json = ? WHERE id = 'p4_language_llm'",
            (json.dumps(LANG_PLANET_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 语言与预训练大模型行星 (p4_language_llm) 全分支共 {len(TECH_ENTITIES)} 个 V1.0 节点灌库完成。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    args = parser.parse_args()
    seed_language_planet(Path(args.db))
