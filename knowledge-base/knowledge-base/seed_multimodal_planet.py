#!/usr/bin/env python3
"""
Seed Multimodal & Generative World Planet (p6_multimodal_world) into SQLite.
Covers 09.01-09.03: CLIP (2021), BLIP-2 (2023), LLaVA (2023), DiT (2022/2023).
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
        "lit_radford_2021_clip",
        "Radford et al. (2021, ICML) Learning Transferable Visual Models From Natural Language Supervision (CLIP)",
        2021, "2021-02", "09.01",
        "https://arxiv.org/abs/2103.00020",
        "Radford, A., et al. (2021). Learning Transferable Visual Models From Natural Language Supervision. ICML, PMLR 139: 8748–8763.",
    ),
    (
        "lit_li_2023_blip2",
        "Li et al. (2023, ICML) BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and LLMs",
        2023, "2023-01", "09.02",
        "https://arxiv.org/abs/2301.12597",
        "Li, J., Li, D., Savarese, S., & Hoi, S. (2023). BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models. ICML.",
    ),
    (
        "lit_liu_2023_llava",
        "Liu et al. (2023, NeurIPS) Visual Instruction Tuning (LLaVA)",
        2023, "2023-04", "09.02",
        "https://arxiv.org/abs/2304.08485",
        "Liu, H., Li, C., Wu, Q., & Lee, Y. J. (2023). Visual Instruction Tuning. NeurIPS.",
    ),
    (
        "lit_peebles_2023_dit",
        "Peebles & Xie (2023, ICCV) Scalable Diffusion Models with Transformers (DiT)",
        2023, "2022-12", "09.03",
        "https://arxiv.org/abs/2212.09748",
        "Peebles, W., & Xie, S. (2023). Scalable Diffusion Models with Transformers. ICCV, 4172–4182.",
    ),
]

TECH_ENTITIES = [
    _make_entity(
        "model_clip_2021", "model_architecture",
        "CLIP 对比语言-图像预训练 (Contrastive Language-Image Pre-training)",
        ["CLIP", "Contrastive VLP", "Zero-Shot Vision"],
        2021, "2021-02", "09.01",
        "传统监督视觉模型（如 ImageNet ResNet）被锁死在固定的 1000 个离散类别标签里，每遇到新概念就必须重新标图微调，且在自然分布偏移（如素描、渲染图）上泛化脆弱。",
        "用双塔编码器（图像编码器 ViT/ResNet + 文本编码器 Transformer）把图文各自投影到同一 L2 归一化共享语义空间；在 4 亿互联网图文对上执行对称 InfoNCE 对比学习，拉近配对图文余弦相似度、推远批内其余 N²−N 个错配对，从而直接用文本提示词实现零样本视觉分类与跨模态检索。",
        {
            "what_it_is": "它是**打通视觉与自然语言共享语义空间的现代跨模态基石**（Radford et al., ICML 2021）。",
            "what_it_does": "把固定类别标签升级为开放词表自然语言监督，实现零样本图像分类、图文跨模态检索，并为 Stable Diffusion 与 LLaVA 提供通用视觉/文本编码器。",
            "block2": {
                "core_question": "CLIP 怎样在 N×N 图文相似度矩阵上执行对称对比损失，又是如何不经微调直接做零样本分类的？",
                "diagram": "mm_clip_contrast",
                "formula_groups": [{"name": "公式组 1：L2 归一化图文余弦相似度与温度缩放 Logits", "math_key": "mm_clip_sim", "note": "图像特征 I_e 与文本特征 T_e 经线性投影和 L2 归一化后，点乘再乘可学习温度系数 exp(t) 得到 N×N 相似度矩阵，沿行与列分别计算对称交叉熵。"}],
                "symbol_table": [
                    ["I_e, T_e (L2 归一)", "双塔图像/文本单位嵌入向量", "点乘即等价余弦相似度，消除模长干扰"],
                    ["N × N 相似度矩阵", "批内图文两两配对矩阵", "对角线 N 个为正样本，非对角线 N²−N 个为负样本"],
                    ["Prompt Template", "如 'a photo of a {label}.'", "零样本分类时把候选类名填进句式，算图与各句文本相似度"],
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 2×2 批内 CLIP 相似度矩阵与零样本分类概率",
                    "given_data": ["2 个图文对归一化后相似度矩阵 S（已乘温度系数 τ⁻¹ = 10）：对角线正样本 S₁₁ = 2.0, S₂₂ = 2.0；非对角线错配 S₁₂ = 0.0, S₂₁ = 0.0"],
                    "steps": [
                        "第一步（计算第 1 张图匹配第 1 条文本的概率）：p₁₁ = e^(2.0) / (e^(2.0) + e^(0.0)) = 7.389 / (7.389 + 1.0) ≈ 0.8808。",
                        "第二步（计算对称交叉熵损失）：图像→文本损失 = −ln(0.8808) ≈ 0.1269；因矩阵对称，文本→图像损失同样 ≈ 0.1269，平均对称损失 = 0.1269。",
                        "第三步（理解大 Batch 作用）：实际 CLIP 使用高达 32,768 的超大 Batch，每个正样本同时对比 32,767 个负样本，强迫双塔学出细粒度跨模态语义对齐。",
                    ],
                    "verification": [
                        "零样本迁移校验：无需任何 ImageNet 训练集微调，CLIP ViT-L/14 在 ImageNet 零样本分类即追平监督 ResNet-50，且在分布偏移集上显著更稳。",
                        "架构效率发现（§3.2）：CLIP 视觉 Transformer（ViT）的计算效率约为同级别 CLIP ResNet 的 3 倍。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【全局语义对齐强 vs 细粒度计数与组合逻辑弱】CLIP 把整张图压成一个全局向量（“词袋式”对齐），擅长物体与风格识别，却不擅长“左边红球、右边蓝块”的空间关系绑定、精确物体计数与复杂密排 OCR。",
                    "engineering_rule": "【工程经验】当前几乎所有开源图文检索与文生图模型（Stable Diffusion 文本端）及多模态大模型（LLaVA 视觉塔）都以 CLIP 或其改进版（SigLIP / OpenCLIP）为底座。",
                    "measured_bound": "【经典实测口径（Radford et al., 2021 ICML / arXiv:2103.00020）】在 4 亿图文对上训练：零样本无需 ImageNet 标签即在 ImageNet 上匹配全监督 ResNet-50（76.2%）；线性探测方面，ViT-L/14@336px 在 12 数据集评测套件上平均领先最佳监督基线（Noisy Student EfficientNet-L2）2.6 个百分点，在 27 数据集扩展套件上平均领先约 5 个百分点（图 10），且 CLIP ViT 算力效率约为 CLIP ResNet 的 3 倍。",
                },
                "control_intro": "使用或微调 CLIP 时的两个核心控制点：",
                "control_table": [
                    ["提示词模板工程 (Prompt Ensembling)", "消除一词多义", "单一单词文本太短导致语义歧义", "直接输入单个词 'crane' → 混淆起重机与仙鹤", "用 'a photo of a {label}, a type of bird.' 多模板平均 → 零样本准确率涨数个百分点"],
                    ["输入分辨率与视觉塔选择", "细粒度感知", "提升 ViT 分辨率（如 224→336）", "低分辨率 224 → 小物体与文字极易漏看", "336px 或动态分块 → 细粒度识别显著改善"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：拿原生 CLIP 余弦相似度做精确空间方位或计数判断", "wrong": "用 CLIP 给“三只猫在桌子左边”和“两只猫在桌子右边”打分排序。", "consequence": "CLIP 倾向于把文本当无序语义集合，经常给颠倒关系打高分。", "fix": "空间推理与计数任务需交给接通视觉 Patch 序列的自回归 VLM（如 LLaVA / Qwen-VL）。"},
                    {"title": "翻车坑 ②：在极小 Batch Size 下从头复现对比学习", "wrong": "只用 Batch=16 从头训 CLIP 对比损失。", "consequence": "批内负样本太少，双塔容易走捷径坍塌。", "fix": "采用大 Batch（配合梯度累积/跨卡 Gather）或改用无需全局 Softmax 的 SigLIP 损失。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Radford 等（2021，ICML / arXiv:2103.00020）", "dataset_task": "【① 任务】ImageNet 及 27 个跨领域视觉数据集的零样本迁移、线性探测与分布偏移鲁棒性评测。", "baseline": "【② 基线】对比 ImageNet 监督预训练 ResNet 与 Noisy Student EfficientNet-L2。", "result": "【③ 结果】ImageNet 零样本匹配监督 ResNet-50（76.2%）；12 数据集线性探测领先最佳监督基线 +2.6 个百分点；27 数据集线性探测领先约 +5 个百分点（图 10）。", "env": "【④ 形式】4 亿互联网图文对（WIT），2021 年 ICML 经典论文。", "limitation": "【⑤ 局限】单向量全局对比对细粒度计数、空间左右绑定及抽象逻辑推理能力较弱。"}],
            },
        },
        "单向量全局图文对比缺乏细粒度空间关系绑定与精确计数能力，且直接继承互联网文本偏见。",
        "production", 1, 1, [("07.02", "基于 ViT 视觉塔的跨模态语义对齐扩展")],
        [("D1_representation_architecture", "primary", "both", "固定 1000 类离散 One-hot 标签监督", "双塔共享归一化空间 + 4 亿图文对称 InfoNCE 对比学习", "使视觉模型摆脱固定分类词表限制，直接具备开放词表零样本迁移能力。")],
        [("algorithm", "确立了图文统一表示标准，直接支撑 Stable Diffusion、LLaVA 等后续全部多模态生态。")],
        "lit_radford_2021_clip",
    ),

    _make_entity(
        "model_blip2_2023", "model_architecture",
        "BLIP-2 与 Q-Former 轻量跨模态桥接",
        ["BLIP-2", "Q-Former", "Frozen VLM"],
        2023, "2023-01", "09.02",
        "从零联合训练几十亿至上百亿参数的视觉编码器与大语言模型成本高得惊人（如 Flamingo 80B 需训练上百亿可调参数），而直接把全图数百个视觉 Patch 硬塞进 LLM 又会迅速撑爆上下文长度。",
        "彻底冻结预训练图像编码器与大语言模型，只在中间插入一个仅 188M 参数的轻量查询变换器（Q-Former）：用一组可学习的固定数量 Query 向量（如 32 个），分两阶段先从冻结图像编码器中“蒸馏”最相关的视觉语义，再线性投影到冻结 LLM 的词嵌入空间，实现极低成本的图文对话与推理。",
        {
            "what_it_is": "它是**以“冻结双端 + 轻量 Q-Former 桥接”打破百亿多模态训练算力壁垒的代表架构**（Li et al., ICML 2023）。",
            "what_it_does": "仅训练约 1.88 亿桥接参数，就把现成最强视觉塔与最强开源 LLM 拼接成零样本视觉问答与图像描述模型。",
            "block2": {
                "core_question": "Q-Former 怎样用 32 个可学习 Query 向量充当“信息漏斗”，在冻结双端的前提下完成视觉到语言的对齐？",
                "diagram": "mm_blip2_qformer",
                "formula_groups": [{"name": "公式组 1：Q-Former 视觉 Token 压缩与参数节省比", "math_key": "mm_vlm_proj", "note": "将图像编码器输出的 N_img=257 个视觉特征经 Cross-Attention 浓缩为固定 N_q=32 个 Query 向量，再经线性层 W_proj 投影至 LLM 隐藏维 D_llm。"}],
                "symbol_table": [
                    ["32 个可学习 Query", "固定长度信息瓶颈", "无论原图多少 Patch，只向 LLM 输送最紧要的 32 个视觉 Token"],
                    ["两阶段预训练", "表示学习 → 生成引导", "阶段 1 对齐图文表示（ITC/ITM/ITG）；阶段 2 连接冻结 LLM 生成"],
                    ["54× 更少可训参数", "对比 Flamingo-80B", "只训 Q-Former，彻底免去重训百亿 LLM 权重的灾难性遗忘与算力开销"],
                ],
                "worked_problem": {
                    "problem_title": "完整序列压缩推演：对比直接输入视觉 Patch 与 Q-Former 压缩后的 LLM 上下文开销",
                    "given_data": ["ViT-L/14 输出 N_img = 257 个特征向量；BLIP-2 的 Q-Former 设置 N_q = 32 个 Query 向量；假设自注意力开销近似与视觉 Token 数的平方成正比"],
                    "steps": [
                        "第一步（计算视觉 Token 压缩比）：257 / 32 ≈ 8.03 倍（送入 LLM 的视觉前缀长度从 257 缩减至 32 个 Token）。",
                        "第二步（估算纯视觉段自注意力矩阵缩放）：257² = 66,049 项 vs 32² = 1,024 项，视觉段内部自注意力格子数缩小约 64.5 倍。",
                        "第三步（核对论文参数与性能实测）：仅训练 188M Q-Former 参数，BLIP-2 在零样本 VQAv2 上超越拥有 10.2B 可训参数的 Flamingo-80B 达 8.7%（可训参数少 54 倍）。",
                    ],
                    "verification": [
                        "两阶段必要性：若跳过第一阶段表示学习直接连 LLM，Q-Former 很难自发学会从图像里抽取精细文本相关特征。",
                        "适用边界：32 个 Query 压缩极大省算力，但在需要逐字读取密集文档（OCR）时会有信息瓶颈（因此 LLaVA 等选择保留全部 Patch）。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【训练极省算力 vs 固定 Query 压缩丢失密集细节】32 个 Query 足够概括日常照片主体并回答常识问题，但面对密密麻麻的表格截图、长文档 OCR 或精细计数时，信息漏斗会丢失部分局部空间细节。",
                    "engineering_rule": "【工程经验】若预算有限或需要把固定数量视觉 Token 喂给长对话 LLM，Q-Former / Perceiver Resampler 非常高效；若主攻文档 OCR 与高精定位，则保留完整 Patch（如 LLaVA / 动态分块）。",
                    "measured_bound": "【经典实测口径（Li et al., 2023 ICML / arXiv:2301.12597）】冻结 CLIP/EVA-ViT 与 FlanT5/OPT 后，BLIP-2 仅凭 Q-Former 在零样本 VQAv2 上超越 Flamingo-80B 8.7%，而可训参数量减少 54 倍。",
                },
                "control_intro": "设计或微调 Q-Former 桥接架构时的两个核心控制点：",
                "control_table": [
                    ["Query 向量个数 (N_q = 32 vs 64/128)", "推理压缩率 vs 细节保真", "控制从视觉塔抽取的信息通道宽窄", "N_q 过小 → 复杂多物体与文字细节被挤丢", "N_q 增大 → 保留更多细节但拉长 LLM 前缀"],
                    ["两阶段预训练解耦", "表征对齐稳定性", "先图文对比/匹配，再接冻结 LLM", "跳过阶段 1 → 桥接器难收敛且视觉幻觉多", "完整两阶段 → 极少可训参数即可稳定对齐"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：用 32-Query 压缩模型直接做密集小字发票 OCR", "wrong": "未经高分保留直接用标准 BLIP-2 识别密排小字表格。", "consequence": "32 个向量装不下数百个字符位置信息，模型开始凭常识瞎猜数字。", "fix": "换用保留完整多分辨率 Patch 的 VLM（如 LLaVA-NeXT / Qwen-VL）。"},
                    {"title": "翻车坑 ②：误以为冻结 LLM 就不需要考虑显存", "wrong": "只算 188M Q-Former 显存，忽略冻结的 11B FlanT5 仍需驻留显存。", "consequence": "推理/训练时依然需要装下完整冻结主干的显存（至少半精度或量化）。", "fix": "结合 4-bit/8-bit 量化或选用合适量级底座 LLM。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Li, Li, Savarese & Hoi（2023，ICML / arXiv:2301.12597）", "dataset_task": "【① 任务】零样本 VQAv2 视觉问答、NoCaps 图像描述与 Flickr30K 图文检索。", "baseline": "【② 基线】对比 Flamingo-80B（10.2B 可训参数）与端到端微调 VLM。", "result": "【③ 结果】在零样本 VQAv2 上超越 Flamingo-80B 8.7%，可训参数减少 54 倍。", "env": "【④ 形式】2023 年 ICML 经典论文（两阶段冻结预训练范式）。", "limitation": "【⑤ 局限】固定 32 Query 压缩对超密集 OCR 与空间精定位存在瓶颈。"}],
            },
        },
        "固定数量 Query 压缩漏斗在面对密集文字 OCR 与多小物体精定位时会损失局部细节。",
        "production", 1, 0, [("09.01", "在 CLIP 静态对比之上引入跨模态生成对话")],
        [("D1_representation_architecture", "primary", "both", "端到端解冻重训百亿视觉与语言双主干", "冻结视觉塔 + 冻结 LLM + 轻量 Q-Former 两阶段桥接", "以 54 倍更少可训参数实现零样本视觉-语言指令对话。")],
        [("economy", "大幅降低多模态大模型研发门槛，启发大量轻量桥接 VLM 架构。")],
        "lit_li_2023_blip2",
    ),

    _make_entity(
        "model_llava_2023", "model_architecture",
        "LLaVA 与视觉指令微调 (Visual Instruction Tuning)",
        ["LLaVA", "Visual Instruction Tuning", "Multimodal LLM"],
        2023, "2023-04", "09.02",
        "传统图文数据集大多只有简短死板的“看图说话”描述（如“一只狗在草地上”），缺乏多轮推理、复杂指令遵循和细节追问数据，导致早期开源 VLM 聊起来非常生硬。",
        "架构上化繁为简：直接用一个极简线性投影矩阵 W（LLaVA-1.5 升级为两层 MLP），把 CLIP ViT 输出的全部视觉 Patch Token 直接映射进 LLaMA/Vicuna 词嵌入空间；数据上另辟蹊径，用纯文本 GPT-4 根据图像标注与边界框合成 15.8 万条高质量多轮“视觉指令微调”数据，先预训练投影层对齐特征、再端到端微调投影层与 LLM。",
        {
            "what_it_is": "它是**以“极简连接器 + 视觉指令微调数据工程”引爆开源多模态大模型生态的标杆**（Liu et al., NeurIPS 2023）。",
            "what_it_does": "用最简单的线性/MLP 投影把完整视觉 Patch 喂给开源 LLM，并证明高质量指令微调数据比复杂连接器结构更关键。",
            "block2": {
                "core_question": "LLaVA 为什么放弃复杂的 Q-Former，直接用一层线性矩阵 W 把 256 个视觉 Patch 拼进 LLM 输入？",
                "diagram": "mm_llava_proj",
                "formula_groups": [{"name": "公式组 1：视觉 Patch 线性投影与多模态自回归拼接", "math_key": "mm_vlm_proj", "note": "CLIP ViT 输出特征 Z_v 经投影矩阵 W 映射为视觉词元 H_v = W·Z_v，与用户文字指令词元 H_q 直接拼接输入 LLM 自回归生成回答。"}],
                "symbol_table": [
                    ["Z_v (CLIP Patch 特征)", "保留完整空间网格特征（如 16×16=256）", "不经 Query 压缩，保留每个局部区域的原始空间对应关系"],
                    ["投影层 W (Linear / MLP)", "极简模态对齐桥梁", "第一阶段冻结双端只训 W，第二阶段解冻 W+LLM 联合微调"],
                    ["158K 视觉指令集", "对话 + 细节描述 + 复杂推理", "由纯文本 GPT-4 基于 COCO 标注合成，教会模型按人类意图看图回答"],
                ],
                "worked_problem": {
                    "problem_title": "完整维度推演：计算 LLaVA 第一阶段线性投影矩阵 W 的参数量",
                    "given_data": ["视觉编码器 CLIP ViT-L/14 输出 N = 256 个 Patch 特征，每个特征维度 D_v = 1,024；语言模型 Vicuna-13B 隐藏维度 D_llm = 5,120"],
                    "steps": [
                        "第一步（计算投影矩阵 W 的形状与参数量）：将 1,024 维映射至 5,120 维（含偏置），参数量为 (1,024 + 1) × 5,120 = 5,248,000（仅约 **5.25M 参数**，占 13B LLM 的 0.04%！）。",
                        "第二步（计算拼接后的 LLM 输入序列长度）：若用户提问占 30 个文本 Token，则输入 LLM 的总序列为 256 (视觉) + 30 (文本) = 286 个 Token。",
                        "第三步（理解两阶段训练分工）：Stage 1 只训这 5.25M 投影参数对齐词空间（数小时即可完成）；Stage 2 再放开 LLM 与投影层做指令微调，即可涌现多轮视觉推理能力。",
                    ],
                    "verification": [
                        "结构极简校验：LLaVA 证明了当数据质量足够高时，简单的 MLP 投影配合全量 Patch 输入往往比复杂交叉注意力门控更容易训稳。",
                        "后续演进：LLaVA-1.5/NeXT 沿用“ViT + MLP + LLM”范式，仅通过动态高分辨率切图（AnyRes）即大幅提升 OCR 与细粒度理解。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【架构极简高效 vs 视觉 Token 占满上下文】保留全部 Patch（如 256 或 576 个）保住了空间细节，但多张高清图或视频帧输入时会迅速消耗数千至上万上下文长度，带来高昂 KV Cache 开销。",
                    "engineering_rule": "【工程经验】当今绝大多数主流开源与闭源 VLM（如 Qwen-VL、InternVL、LLaVA-NeXT）均采用“ViT + MLP 投影 + LLM”的 LLaVA 式极简架构，再辅以动态切片与 Token 合并控制长度。",
                    "measured_bound": "【经典实测口径（Liu et al., 2023 NeurIPS / arXiv:2304.08485）】在 ScienceQA（含图文科学问答）上与 GPT-4 协同达到 92.53% 准确率（刷新当时 SOTA）；在自建 LLaVA-Bench 复杂视觉指令评测上相对 GPT-4 评价取得 85.1% 相对得分，且开源了全部 158K 指令数据、代码与权重。",
                },
                "control_intro": "构建或微调 LLaVA 类 VLM 时的两个核心控制点：",
                "control_table": [
                    ["动态高分切片 (AnyRes / Token Merge)", "OCR 清晰度 vs 推理延迟", "大图切成子块分别过 ViT 再合并或压缩", "固定 224/336 单图缩放 → 文档小字全糊", "动态切片 → 清晰读出细小文字，但单图增至上千 Token"],
                    ["两阶段解冻节奏", "防视觉特征被随机梯度冲毁", "Stage 1 冻结双端只对齐 W，Stage 2 微调 LLM", "一上来全参随机对齐 → 破坏预训练语言能力", "两阶段渐进微调 → 稳住语言推理同时学会看图"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：多轮视频或十张高清大图同时输入未做 Token 预算控制", "wrong": "每张图按 576–2,000 Token 直接喂 20 张图进 4K 上下文窗口。", "consequence": "视觉 Token 直接顶爆上下文长度并引发显存 OOM。", "fix": "对多图/视频采用自适应池化（如 2×2 Pixel Shuffle 降 4 倍 Token）或长上下文底座。"},
                    {"title": "翻车坑 ②：把视觉幻觉问题全归咎于连接器不够复杂", "wrong": "盲目堆叠多层跨模态门控却仍用低质量简短 Caption 数据训练。", "consequence": "模型依然“看图瞎编”未出现的物体。", "fix": "优先清洗并扩充高质量正负样本指令与细粒度定位数据。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Liu, Li, Wu & Lee（2023，NeurIPS / arXiv:2304.08485）", "dataset_task": "【① 任务】ScienceQA 多模态科学问答与 LLaVA-Bench 开放视觉对话/细节描述/复杂推理。", "baseline": "【② 基线】对比 BLIP-2、OpenFlamingo 及单模态 GPT-4。", "result": "【③ 结果】在 ScienceQA 协同 GPT-4 达 92.53% 刷新纪录，LLaVA-Bench 复杂视觉对话达 GPT-4 评价 85.1% 相对分。", "env": "【④ 形式】2023 年 NeurIPS 论文（开源 158K GPT-4 合成视觉指令集成为行业标配）。", "limitation": "【⑤ 局限】保留全部视觉 Patch 在多图/高分辨率下会显著拉长 LLM 上下文序列长度。"}],
            },
        },
        "高分辨率多图或视频输入下，未压缩的视觉 Patch 序列会迅速膨胀并占用大量 LLM 上下文与显存。",
        "production", 1, 0, [("06.04", "直接复用 LLaMA/Vicuna 开源大语言模型底座")],
        [("D1_representation_architecture", "primary", "both", "复杂门控交叉注意力或重型 Q-Former 压缩", "极简线性/MLP 投影 + 完整视觉 Patch + 视觉指令微调数据", "确立了开源多模态大模型的极简标准架构与数据合成范式。")],
        [("algorithm", "成为 Qwen-VL、InternVL 等现代主流视觉语言大模型的共同架构起点。")],
        "lit_liu_2023_llava",
    ),

    _make_entity(
        "model_dit_2022", "model_architecture",
        "DiT 扩散变换器与时空世界模型底座",
        ["DiT", "Diffusion Transformer", "World Model Backbone"],
        2023, "2022-12", "09.03",
        "Latent Diffusion 证明了潜空间生成的威力，但其去噪主干仍沿用卷积 U-Net——卷积 U-Net 缺乏像语言模型那样的干净统一缩放律，也难以直接把“空间图像”和“时间视频帧”统一成同一套时空 Patch 序列。",
        "在潜空间扩散框架中彻底用标准 Vision Transformer 替换卷积 U-Net：把潜特征 z_t 切成 p×p 潜空间块（Latent Patches）展平为 Token 序列，并通过自适应层归一化（adaLN-Zero）把时间步 t 与类别/文本条件高效注入每个 Transformer 块，从而将大语言模型的缩放律（Scaling Law）完整引入视觉与视频生成。",
        {
            "what_it_is": "它是**将扩散生成从卷积 U-Net 全面推进到可扩展 Transformer（并直接奠定 Sora 等视频/世界模型架构）的里程碑**（Peebles & Xie, ICCV 2023）。",
            "what_it_does": "证明了增加 Transformer 深度/宽度或缩小 Patch 尺寸（提高前向 Gflops）能单调稳定提升生成质量，打通图像、长视频与物理世界模拟的统一架构。",
            "block2": {
                "core_question": "DiT 怎样用“潜空间 Patchify + adaLN-Zero”取代 U-Net，为什么它能直接扩展到视频时空生成？",
                "diagram": "mm_dit_block",
                "formula_groups": [{"name": "公式组 1：潜空间 Patchify Token 数与 adaLN-Zero 条件调制", "math_key": "mm_dit_patch", "note": "对 H_z×W_z 潜特征图按步长 p 切块得到 N = (H_z×W_z)/p² 个潜 Token；adaLN-Zero 从条件向量回归出缩放/平移参数 (γ, β, α) 调制每个残差分支。"}],
                "symbol_table": [
                    ["Latent Patch (p=2)", "潜空间基本分块单元", "在 32×32 潜图上取 p=2 得 256 个 Token，计算量远低于像素空间"],
                    ["adaLN-Zero", "零初始化自适应层归一化", "把时间步 t 与条件向量映射为逐通道 γ/β/α，初始α=0 让块近似恒等映射稳训"],
                    ["Gflops 缩放律", "算力越大 FID 越低", "无论加深、加宽还是减半 p（增 4 倍 Token），生成 FID 均随 Gflops 单调下降"],
                ],
                "worked_problem": {
                    "problem_title": "完整序列与缩放推演：计算 DiT-XL/2 在 256×256 潜空间上的 Token 数与跨视频扩展",
                    "given_data": ["256×256×3 图像经 f=8 VAE 压缩为 32×32×4 潜特征图；对比 Patch 尺寸 p = 4 与 p = 2（即 DiT-XL/2）"],
                    "steps": [
                        "第一步（计算 p=4 与 p=2 的潜 Token 数量）：当 p=4 时，N = (32/4)×(32/4) = 8×8 = 64 个 Token；当 p=2 时，N = (32/2)×(32/2) = 16×16 = **256 个 Token**（Token 数增为 4 倍）。",
                        "第二步（理解缩放律结论）：随着模型从 DiT-S/4 放大到 DiT-XL/2（Token 增密、前向 Gflops 提高），ImageNet 256×256 类条件生成（启用 CFG）取得 **2.27** FID，在论文比较的配置中，更高 Gflops 与更好的 FID 强相关。",
                        "第三步（理解向视频/世界模型的自然延展）：因为输入只是单纯的 Token 序列，在后续视频架构延伸中，将 2D 空间块扩展为 3D 时空块（Spacetime Patches）成为构建长视频扩散模型的重要思路（仍需配合时空压缩、长序列注意力与物理数据训练）。",
                    ],
                    "verification": [
                        "Zero-init 稳训机制：adaLN-Zero 将残差门控 α 初始化为 0，使训练初期每个 DiT 块近似恒等映射，极深网络也能平稳起步。",
                        "范式统一意义：文本（Transformer）、理解（ViT/VLM）与生成（DiT）至此全部收敛到同一套 Transformer 计算原语。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【缩放律极佳 + 时空统一性强 vs 二次方注意力视频算力墙】DiT 摆脱了 U-Net 的分辨率绑定，非常适合多分辨率视频生成；但视频时空 Token 动辄数万个，全注意力 $O(N^2)$ 开销极大（需靠 3D 因果 VAE、窗口/稀疏注意力或流匹配降步数缓解）。",
                    "engineering_rule": "【工程经验】当前新一代文生图（SD3 / FLUX）与视频/世界生成模型（Sora / Wan / CogVideoX）已全面从 U-Net 转向 DiT（及 MMDiT 双流耦合）主干，并普遍用 Flow Matching 替代传统离散 DDPM 噪声调度。",
                    "measured_bound": "【经典实测口径（Peebles & Xie, 2023 ICCV / arXiv:2212.09748）】在类别条件 ImageNet 256×256 与 512×512 基准上，DiT-XL/2 全面超越此前所有基于 U-Net 的扩散模型，在 ImageNet 256×256 类条件生成（启用 CFG）上取得 SOTA FID **2.27**，并在论文比较的配置中观测到更高 Gflops 与更低 FID 强相关。",
                },
                "control_intro": "训练或扩展 DiT 架构时的两个核心控制点：",
                "control_table": [
                    ["潜 Patch 尺寸 p (8 / 4 / 2)", "生成细节 vs 算力平方膨胀", "p 减半则 Token 数 N 增为 4 倍", "p 过大（如 8）→ 计算极快但丢失细微纹理", "p=2 → 细节极佳但 Gflops 显著上升"],
                    ["条件注入机制 (adaLN-Zero vs Cross-Attn)", "参数效率 vs 细粒度文本对齐", "adaLN-Zero 只注入全局向量，MMDiT/Cross-Attn 对齐长文本", "纯类别标签 → adaLN-Zero 最省参数且效果最好", "长段复杂文本描述 → 需结合 Cross-Attention 或 MMDiT 双流交互"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接把大段复杂长文本压缩成单个全局向量塞进 adaLN-Zero", "wrong": "文生图模型只用 adaLN-Zero 注入单个 pooled CLIP 向量，不保留逐词交叉注意力。", "consequence": "模型丢失“红帽子蓝衣服”等逐词属性绑定，画面张冠李戴。", "fix": "文生图/文生视频需采用 DiT + Cross-Attention 或 SD3/FLUX 式 MMDiT 双流文本-图像联合注意力。"},
                    {"title": "翻车坑 ②：视频 DiT 未做时间维压缩直接按逐帧潜特征展开", "wrong": "30 fps 视频直接每帧进 2D VAE 再拼进 DiT。", "consequence": "5 秒视频产生数万 Token，全注意力显存瞬间爆炸。", "fix": "采用 3D 时空因果 VAE 在时间维先压缩 4–8 倍再切时空 Patch。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Peebles & Xie（2023，ICCV / arXiv:2212.09748）", "dataset_task": "【① 任务】ImageNet 256×256 与 512×512 类条件高分辨率图像生成（FID/sFID/IS/Precision-Recall）。", "baseline": "【② 基线】对比 ADM、LDM-4（U-Net 主干）及 StyleGAN-XL 等顶尖生成模型。", "result": "【③ 结果】DiT-XL/2 在 ImageNet 256×256 取得 2.27 FID（超越所有此前扩散模型），并在论文比较的配置中观测到更高 Gflops 与更好 FID 强相关。", "env": "【④ 形式】2023 年 ICCV 经典论文（直接启发 Sora、SD3、FLUX 等现代 DiT 家族）。", "limitation": "【⑤ 局限】随潜 Token 数增加，标准全局自注意力计算量呈平方增长，长视频生成需配合时空压缩与高效注意力。"}],
            },
        },
        "长视频高分辨率下时空 Token 序列动辄数万，全局自注意力呈平方级增长，且纯全局条件注入需扩展双流注意力才能精准对齐长文本。",
        "production", 1, 1, [("07.04", "替代 LDM 中卷积 U-Net 主干并向视频/世界生成扩展")],
        [("D1_representation_architecture", "primary", "both", "潜空间卷积 U-Net 去噪主干（LDM）", "潜空间 Patchify + adaLN-Zero 标准 Transformer（DiT）", "首次将大模型 Gflops 缩放律完整引入扩散生成，并为时空视频与世界模型奠定统一主干。")],
        [("algorithm", "引发图像与视频生成从 U-Net 向 Transformer 全面迁移（SD3 / FLUX / Sora）。")],
        "lit_peebles_2023_dit",
    ),
]

RELATIONS = [
    ("rel_clip_to_blip2", "model_clip_2021", "model_blip2_2023", "evolves_to", 1,
     "从静态匹配走向冻结大模型对话", "CLIP 只能算相似度打分，如何让视觉理解直接接入语言推理？",
     "BLIP-2 冻结 CLIP 视觉塔与大语言模型，中间插入 32-Query 的 Q-Former 桥接出零样本视觉问答能力。", "{}"),
    ("rel_clip_to_llava", "model_clip_2021", "model_llava_2023", "evolves_to", 1,
     "从全局向量走向全 Patch 视觉指令微调", "怎样以极简架构保住图像局部空间细节并支持多轮复杂指令？",
     "LLaVA 用极简线性/MLP 投影直接将 CLIP ViT 全量 Patch 送入 LLM，并借助 GPT-4 合成视觉指令集微调。", "{}"),
    ("rel_blip2_vs_llava", "model_blip2_2023", "model_llava_2023", "contrasts_with", 1,
     "信息漏斗压缩 vs 全量 Patch 极简投影", "VLM 连接器应该用 Query 压缩 Token 还是直接保留全图 Patch？",
     "BLIP-2 用 32 个 Query 极度节省 LLM 序列长度；LLaVA 保留完整 Patch 细节并证明指令数据质量更决定上限。", "{}"),
    ("rel_clip_to_dit", "model_clip_2021", "model_dit_2022", "contrasts_with", 1,
     "跨模态理解对齐 vs 可扩展时空生成", "当理解侧全部收敛到 Transformer 后，扩散生成主干如何同步统一？",
     "DiT 用潜空间 Patchify + adaLN-Zero Transformer 取代 U-Net，将缩放律引入图像与时空视频生成。", "{}"),
]

BENCHMARKS = [
    ("model_clip_2021", "lit_radford_2021_clip", "ImageNet-1K 零样本图像分类 (Zero-Shot)", "Top-1 准确率 (%)",
     "全监督 ResNet-50 (128 万训练图)", "76.2%", "CLIP ViT-L/14@336px 零样本达到 76.2%（无需 ImageNet 标签微调）", "4 亿互联网图文对 (WIT)", "benchmark", "ICML 2021 §3.1.1"),
    ("model_clip_2021", "lit_radford_2021_clip", "12 个跨领域视觉数据集线性探测 (Linear Probe)", "平均相对最优监督基线差值",
     "Noisy Student EfficientNet-L2", "此前最佳监督特征", "CLIP ViT-L/14@336px 平均领先约 +2.6 个百分点", "4 亿互联网图文对 (WIT)", "benchmark", "ICML 2021 图 10"),
    ("model_clip_2021", "lit_radford_2021_clip", "27 个扩展视觉数据集线性探测 (Linear Probe)", "平均相对最优监督基线差值",
     "Noisy Student EfficientNet-L2", "此前最佳监督特征", "CLIP ViT-L/14@336px 平均领先约 +5 个百分点", "4 亿互联网图文对 (WIT)", "benchmark", "ICML 2021 图 10"),
    ("model_blip2_2023", "lit_li_2023_blip2", "零样本 VQAv2 视觉问答", "Accuracy (%) / 可训参数",
     "Flamingo-80B", "10.2B 可训参数", "BLIP-2 超越 Flamingo-80B +8.7%（可训参数少 54 倍）", "188M Q-Former", "benchmark", "ICML 2023"),
    ("model_llava_2023", "lit_liu_2023_llava", "ScienceQA / LLaVA-Bench 视觉对话", "Acc / GPT-4 相对分",
     "单模态 GPT-4 / 早期 VLM", "82.69% (ScienceQA)", "ScienceQA 协同 GPT-4 达 92.53%；LLaVA-Bench 达 85.1%", "158K 指令微调", "benchmark", "NeurIPS 2023"),
    ("model_dit_2022", "lit_peebles_2023_dit", "ImageNet 256×256 类条件生成", "FID (越低越好)",
     "ADM / LDM-4 (U-Net 主干)", "LDM-4 FID 3.60", "DiT-XL/2 取得 SOTA FID 2.27", "潜空间 p=2 Transformer", "benchmark", "ICCV 2023"),
]

MULTIMODAL_PLANET_STORY = {
    "title": "多模态与生成世界演进史：从图文对比共享空间，到 VLM 桥接与时空世界底座",
    "guide": {
        "problem": "当文本（BPE）、视觉（ViT Patch）与音频（RVQ）都已被切成同构 Token 后，AI 如何跨越模态鸿沟实现“看懂并对话”，又如何把理解与生成统一到同一套可扩展架构上？",
        "routes": "跨模态对比对齐（CLIP）→ 视觉语言模型分支（BLIP-2 Q-Former vs LLaVA 极简投影+指令微调）→ 可扩展时空生成底座（DiT）",
        "start_hint": "已覆盖 09.01–09.03 全部分支共 4 个核心 V1.0 节点与 1 个实时对比实验室。"
    },
    "lead": "母问题：人类从不把眼睛看到的画面、耳朵听到的声音和脑海里的语言割裂成三套独立系统；而在 AI 演进的前六十年里，视觉与语言模型却长期各自为战。多模态智能的本质，正是打破离散类别标签的牢笼，在统一语义空间与可扩展 Transformer 底座上，同时打通“跨模态理解推理”与“时空世界生成”。",
    "chapters": [
        {
            "id": "ch1_mm_clip_align",
            "refs": [
                {"title": "Radford et al. (2021, ICML) CLIP", "url": "https://arxiv.org/abs/2103.00020"}
            ],
            "era": "第一章 · 跨模态共享空间（2021）",
            "title": "CLIP 用 4 亿图文对打破固定分类词表，确立开放世界对齐底座",
            "paragraphs": [
                "在 CLIP 之前，图像分类模型被死死锁在 ImageNet 的 1,000 个固定整数编号里，模型既不知道“金毛犬”和“拉布拉多”在语言上的联系，也无法在未经微调时识别新概念。2021 年 Radford 等人提出 CLIP，让图像编码器与文本编码器在 4 亿互联网图文对上执行对称 InfoNCE 对比学习：只需把目标类别写进一句自然语言提示（如 'a photo of a {label}.'），即可通过计算余弦相似度直接完成零样本图像分类。",
                "CLIP 在 ImageNet 上的零样本分类准确率达到 76.2%，与原始监督 ResNet-50 相当。在线性探测设置下，ViT-L/14@336px 在 12 个数据集上的平均得分比此前最佳对比/监督模型高约 2.6 个百分点，在扩展的 27 个数据集上平均高约 5 个百分点（原论文图 10）。这一共享空间随即成为文生图（Stable Diffusion）与视觉语言模型共同的语义基石。"
            ],
            "math_key": "mm_clip_sim",
            "lab_type": "mm_clip_sim_lab",
            "turn_changed": "这一阶段解决了什么：用自然语言取代固定离散标签，建立起视觉与文本通用的共享嵌入空间。",
            "turn_unsolved": "还有什么问题留给下一章：CLIP 只能算全局整图相似度打分，既不能多轮对话，也分不清“左边红球右边蓝块”，如何把视觉直接接进大语言模型？",
            "audit_note": "【史实与边界审计】预训练使用约 4 亿图文对；明确区分 ImageNet 零样本（76.2%）、12 数据集线性探测（+2.6 个百分点）与 27 数据集线性探测（+5 个百分点，图 10）。",
            "linked_nodes": [
                {"id": "model_clip_2021", "name": "CLIP 跨模态对齐"}
            ]
        },
        {
            "id": "ch2_mm_vlm_bridge",
            "refs": [
                {"title": "Li et al. (2023, ICML) BLIP-2", "url": "https://arxiv.org/abs/2301.12597"},
                {"title": "Liu et al. (2023, NeurIPS) LLaVA", "url": "https://arxiv.org/abs/2304.08485"}
            ],
            "era": "第二章 · 视觉语言模型 VLM 的两条桥接路线（2023）",
            "title": "BLIP-2 用轻量 Q-Former 省算力，LLaVA 用极简线性投影 + 指令微调引爆生态",
            "paragraphs": [
                "要把最强视觉编码器与最强开源 LLM 拼在一起，直接面对两个难题：重训百亿双端太贵，且直接塞入数百个视觉 Patch 会拉长序列。2023 年初 Li 等人提出 BLIP-2：彻底冻结双端主干，只在中间训练一个 188M 参数的 Q-Former，用 32 个可学习 Query 向量充当信息漏斗，以比 Flamingo-80B 少 54 倍的可训参数在零样本 VQAv2 上反超 8.7%。",
                "紧接着 Liu 等人提出 LLaVA，证明了另一条更极简且保留空间细节的路线：跳过复杂 Q-Former，直接用一层线性矩阵（约 5.25M 参数）把 CLIP ViT 全部 256 个 Patch 投影进 LLaMA/Vicuna 词空间，并另辟蹊径用 GPT-4 合成 15.8 万条“视觉指令微调”多轮对话与推理数据。LLaVA 不仅在 ScienceQA 上协同 GPT-4 达到 92.53% 刷新纪录，更凭借“ViT + MLP + LLM”极简架构成为当今主流开源 VLM 的共同起点。"
            ],
            "math_key": "mm_vlm_proj",
            "turn_changed": "这一阶段解决了什么：打通了视觉局部感知与大语言模型复杂多轮推理的桥接，形成开源 VLM 标准工程配方。",
            "turn_unsolved": "还有什么问题留给下一章：理解侧已全面收敛到 Transformer，但视觉与视频生成仍停留在卷积 U-Net 上，生成侧如何也获得大模型的缩放律并走向物理世界模拟？",
            "audit_note": "【史实与边界审计】对照 BLIP-2 (32 Query 省序列 vs 密集 OCR 瓶颈) 与 LLaVA (5.25M 投影 + 158K 指令数据)。",
            "linked_nodes": [
                {"id": "model_blip2_2023", "name": "BLIP-2 (Q-Former)"},
                {"id": "model_llava_2023", "name": "LLaVA (视觉指令微调)"}
            ]
        },
        {
            "id": "ch3_mm_dit_world",
            "refs": [
                {"title": "Peebles & Xie (2023, ICCV) DiT", "url": "https://arxiv.org/abs/2212.09748"}
            ],
            "era": "第三章 · 可扩展扩散变换器与世界模型雏形（2022—2024）",
            "title": "DiT 用潜空间 Patch 取代 U-Net，把缩放律带入图像、长视频与物理世界模拟",
            "paragraphs": [
                "当多模态理解已全面拥抱 Transformer 时，生成侧却仍依赖卷积 U-Net。Peebles 与 Xie 在 DiT 中彻底将潜空间去噪主干替换为标准 Transformer：把 32×32 潜特征图按 p=2 切成 256 个潜空间块（Latent Patches），通过零初始化自适应层归一化（adaLN-Zero）注入时间步与条件，最终在 ImageNet 256×256 类条件生成（启用 CFG）上取得 2.27 FID，并在论文比较的配置中展示出更高 Gflops 与更好 FID 的强相关性。",
                "这一架构改变的意义远不止一张静态高清图：一旦视觉生成变成了纯粹的“Token 序列去噪”，二维潜空间 Patch 序列也为后续视频扩散模型将“空间块”延伸为“时空块（Spacetime Patches）”提供了架构参考，标志着理解与生成在底层算子上实现大一统。"
            ],
            "math_key": "mm_dit_patch",
            "turn_changed": "这一阶段解决了什么：用 DiT 统一了视觉生成的 Transformer 缩放律，为长视频与物理世界模拟器提供了可扩展底座。",
            "turn_unsolved": "后续延伸方向：当大模型既能看、能听、能说又能模拟世界变化后，如何把它接入外部检索、长期记忆与工具执行脚手架变成真正干活的智能体？这将在下一颗「检索、记忆与智能体工程」行星展开。",
            "audit_note": "【史实与边界审计】严格对齐 DiT-XL/2 256×256 FID 2.27（对比 LDM-4 3.60）与 p=2→256 Token 计算。",
            "linked_nodes": [
                {"id": "model_dit_2022", "name": "DiT 扩散变换器"}
            ]
        }
    ]
}


def seed_multimodal_planet(db_path: Path):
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
            "UPDATE planets SET story_json = ? WHERE id = 'p6_multimodal_world'",
            (json.dumps(MULTIMODAL_PLANET_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 多模态与生成世界行星 (p6_multimodal_world) 灌库完成，共 {len(TECH_ENTITIES)} 个 V1.0 节点与 {len(RELATIONS)} 条演进关系。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    seed_multimodal_planet(args.db)
