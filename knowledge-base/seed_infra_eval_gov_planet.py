#!/usr/bin/env python3
"""
Seed Infrastructure, Evaluation & Governance Planet (p9_infra_eval_gov) into SQLite.
Covers 13 (ImageNet), 14 (FlashAttention), 15.01 (OSWorld), 15.02 (SAE Mechanistic Interpretability),
16.02 (NIST AI RMF 1.0), and 17.01 (AlphaFold 2), with cross-planet links to AlexNet & Transformer.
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
        "lit_deng_2009_imagenet",
        "Deng et al. (2009, CVPR) ImageNet: A large-scale hierarchical image database",
        2009, "2009-06", "13.01",
        "https://www.computer.org/csdl/proceedings-article/cvpr/2009/05206848/12OmNxWcH55",
        "Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K., & Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. CVPR 2009, 248–255.",
    ),
    (
        "lit_dao_2022_flashattention",
        "Dao et al. (2022, NeurIPS) FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness",
        2022, "2022-05", "14.02",
        "https://arxiv.org/abs/2205.14135",
        "Dao, T., Fu, D. Y., Ermon, S., Rudra, A., & Ré, C. (2022). FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness. NeurIPS 2022.",
    ),
    (
        "lit_xie_2024_osworld",
        "Xie et al. (2024, NeurIPS) OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments",
        2024, "2024-04", "15.01.02",
        "https://arxiv.org/abs/2404.07972",
        "Xie, T., Zhang, D., Chen, J., et al. (2024). OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments. NeurIPS 2024.",
    ),
    (
        "lit_bricken_2023_sae",
        "Bricken et al. (2023, Anthropic) Towards Monosemanticity: Decomposing Language Models With Dictionary Learning",
        2023, "2023-10", "15.02",
        "https://transformer-circuits.pub/2023/monosemantic-features",
        "Bricken, T., Templeton, A., Batson, J., et al. (2023). Towards Monosemanticity: Decomposing Language Models With Dictionary Learning. Transformer Circuits Thread.",
    ),
    (
        "lit_nist_2023_rmf",
        "NIST (2023, NIST AI 100-1) Artificial Intelligence Risk Management Framework (AI RMF 1.0)",
        2023, "2023-01", "16.02",
        "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf",
        "National Institute of Standards and Technology. (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1.",
    ),
    (
        "lit_jumper_2021_alphafold2",
        "Jumper et al. (2021, Nature) Highly accurate protein structure prediction with AlphaFold",
        2021, "2021-07", "17.01",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/",
        "Jumper, J., Evans, R., Pritzel, A., et al. (2021). Highly accurate protein structure prediction with AlphaFold. Nature, 596, 583–589.",
    ),
]

TECH_ENTITIES = [
    _make_entity(
        "data_imagenet_2009", "dataset_eval",
        "ImageNet 大规模层级图像库",
        ["ImageNet", "ILSVRC"],
        2009, "2009-06", "13.01",
        "2000 年代末计算机视觉数据集普遍只有几千到数万张图（如 Caltech-101、PASCAL VOC），小样本基准容易让手工特征方法过拟合，无法支撑高容量深度神经网络的端到端表征学习。",
        "依托 WordNet 语义层级树组织大规模视觉概念，结合互联网多引擎图像抓取与众包（Amazon Mechanical Turk）多轮投票清洗，在 2009 年首发版本中建成涵盖 5,247 个同义词集、共 320 万张干净标注图像（后续扩展至 1,400 万+ 图像），并衍生出年度 ILSVRC 1,000 类标准竞赛基准。",
        {
            "what_it_is": "它是 Deng 等人（2009，CVPR）发布的**首个千万级规划、基于 WordNet 语义树组织的大规模层级标注图像数据库**。",
            "what_it_does": "把计算机视觉的竞争焦点从“精巧手工特征适应小数据集”彻底转向“大规模数据驱动深度表征”，直接催生了 2012 年 AlexNet 突破。",
            "block2": {
                "core_question": "面对互联网抓取图片大量含噪的问题，众包数据工程怎样通过冗余抓取与多人投票把净样本规模稳定做到百万级？",
                "diagram": "infra_data_flywheel",
                "formula_groups": [{"name": "公式组 1：清洗后净样本预算与抓取放大倍数", "math_key": "infra_imagenet_clean", "note": "给定目标净样本数 N_target 与单张候选图众包通过率 p_pass，原始抓取量需按 1 / p_pass 放大并叠加多轮投票人次数。"}],
                "symbol_table": [
                    ["N_target", "每个类目期望保留的干净图像数", "如每个同义词集目标保留 500 张高清干净标注图"],
                    ["p_pass", "网络原始抓取候选图通过众包校验的比例", "反映搜索引擎图文相关性与分辨率筛选噪声"],
                    ["k_vote", "每张候选图分配的独立众包标注员人数", "通过多数共识过滤误标与低质量样本"],
                ],
                "worked_problem": {
                    "problem_title": "数据清洗与众包预算手算：构建 500 个类目的干净视觉子集需要多少抓取与标注",
                    "given_data": [
                        "计划构建 500 个 WordNet 叶节点类目，每个类目最终需保留 N_target = 500 张干净图像（总计 250,000 张净图）",
                        "互联网关键词抓取的候选图平均通过率 p_pass = 0.60（60%），每张候选图由 k_vote = 3 名独立标注员投票确认"
                    ],
                    "steps": [
                        "第一步（按期望值估算单类抓取预算）：在假定通过率 60% 时，N_raw_per_class = ceil(500 / 0.60) = **834 张**候选图（教学预算估算，非论文实测固定值）。",
                        "第二步（计算总抓取规模）：500 个类目共需抓取 N_raw_total = 500 × 834 = **417,000 张**候选图像。",
                        "第三步（计算总标注人次数）：按每张候选图 3 人投票计算，共需 417,000 × 3 = **1,251,000 人次**众包判断。",
                    ],
                    "verification": [
                        "数据集—竞赛—模型分工：ImageNet 提供大规模层级标注库，ILSVRC 提供统一 1,000 类评测赛道，最终由 AlexNet 等深度模型在竞赛中验证表征优势。",
                        "质量边界提醒：大规模网络抓取同时引入了采样偏差与隐私/版权问题，促成后续数据去重与合规审计分支。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【数据规模红利 vs 采样偏置与标签噪声】大规模互联网抓取极大提升了视觉泛化能力，但也不可避免地带有摄影构图偏置（物体居中）、类别长尾不均及多标签图像强行单标签化等问题。",
                    "engineering_rule": "【工程经验】现代预训练数据工程已从“单纯堆量”转向**“清洗—去重—配比（Data Mixing）”**：通过精确/语义去重消除重复记忆，再用小模型代理实验（Proxy Scaling）确定各域数据黄金配比。",
                    "measured_bound": "【论文实测口径（Deng et al. 2009 CVPR）】2009 年发表时 ImageNet 12 个子树已包含 5,247 个同义词集与 320 万张干净标注图像（后续扩展至 1,400 万+ 图像），并验证了层次结构下类别间语义距离与视觉相似性的一致性。",
                },
                "control_intro": "构建大规模监督/预训练数据集时的两个核心工程控制点：",
                "control_table": [
                    ["众包投票冗余度 k_vote", "标签准确率 vs 标注成本", "每条样本分配的独立审核员数量", "k_vote = 1 无复核 → 噪声高达 15–30%", "动态置信度投票（简单样本少投、边界样本多投）"],
                    ["训练/测试集去重阈值", "评测真实性 vs 过滤误杀", "跨集合相似度去重（pHash / Embedding）门槛", "未去重导致测试集泄露 → 虚高刷榜", "严格近重复剔除 + 污染率审计报告"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：只追求样本总数而忽视类目均衡与去重", "wrong": "把互联网爬来的千万张重复网图不经去重和过滤直接灌入训练集。", "consequence": "模型大量背诵高频重复样本，验证集分数虚高而真实泛化停滞。", "fix": "在入库前执行精确哈希去重、语义去重与质量分过滤。"},
                    {"title": "翻车坑 ②：忽略数据集本身的社会偏置与隐私合规", "wrong": "未经脱敏与偏置审计直接将公开网页人脸/人物图用于商业训练。", "consequence": "引发隐私泄露、刻板印象放大及后续合规下架风险。", "fix": "建立人脸模糊/敏感类目过滤与 Datasheets 数据卡透明度记录。"},
                ],
                "evidence_audits": [{"title": "奠基数据集审计：Deng et al.（2009，CVPR）", "dataset_task": "【① 任务】构建覆盖 WordNet 层级语义的百万级视觉识别基础设施。", "baseline": "【② 基线】对比当时主流的万级规模数据集（Caltech-101、PASCAL VOC）。", "result": "【③ 结果】2009 年首发即达 5,247 个同义词集、320 万张标注图像（后续超 1,400 万），确立现代视觉基准标准。", "env": "【④ 形式】普林斯顿大学主导的学术基础设施与众包标注工程。", "limitation": "【⑤ 局限】单标签假设难以表达复杂多物体场景，且网页爬取存在构图与人口统计偏置。"}],
            },
        },
        "单标签分类假设难以覆盖复杂真实场景，且互联网抓取带来了构图偏置、重复样本与隐私合规挑战。",
        "historical", 1, 1, [("15.01", "衍生出 ILSVRC 标准评测基准")],
        [("D5_data_compute_eval", "primary", "training", "万级规模手工精选小数据集", "基于 WordNet 层级树 + 众包投票的百万至千万级标注图像库", "证明数据规模与质量工程是释放深度神经网络潜力的第一燃料。")],
        [("data", "直接支撑了 2012 年 AlexNet 视觉拐点，开启深度学习十年黄金期。")],
        "lit_deng_2009_imagenet",
    ),
    _make_entity(
        "sys_flashattention_2022", "algorithm_method",
        "FlashAttention IO 感知精确注意力",
        ["FlashAttention", "IO-Aware Attention", "Tiling"],
        2022, "2022-05", "14.02",
        "Transformer 自注意力计算复杂度与显存占用均随序列长度呈 O(N²) 增长，但实际训练瓶颈往往不在 GPU 浮点算力（FLOPs），而在频繁把 N×N 注意力矩阵在慢速高带宽显存（HBM）和高速片上 SRAM 之间来回搬运。",
        "严格保持与标准注意力**数学完全等价（Exact）**，围绕 GPU 存储层级重构计算流：① **分块计算（Tiling）**：将 Q、K、V 切分成能放进片上快速 SRAM 的小块；② **在线 Softmax 归约（Online Softmax）**：在 SRAM 内一边遍历 K、V 块，一边维护局部最大值与归一化因子完成融合矩阵乘加，绝不把完整的 N×N 中间矩阵写回 HBM；③ **反向重计算（Recomputation）**：反向传播时只保存输出 O 与对数和指数统计量（O(N) 显存），在 SRAM 内实时重算注意力块。",
        {
            "what_it_is": "它是 Dao 等人（2022，NeurIPS）提出的**面向 GPU 存储层级（HBM ↔ SRAM）的 IO 感知精确注意力融合算法**。",
            "what_it_does": "在不做任何稀疏近似的前提下，将注意力显存从 O(N²) 压缩到 O(N)（最高节省 20×），并在 GPT-2 上实现最高 **7.6×** 的端到端注意力加速，使长上下文大模型训练成为可能。",
            "block2": {
                "core_question": "为什么算力没变甚至多做了一次重计算，FlashAttention 反而比标准 PyTorch 注意力快数倍？",
                "diagram": "infra_hbm_sram",
                "formula_groups": [{"name": "公式组 1：标准注意力 vs FlashAttention 的 HBM 访存复杂度", "math_key": "infra_flash_io", "note": "标准注意力每步必须把 N×N 矩阵写回并读出 HBM，访存为 Θ(Nd + N²)；FlashAttention 通过片上 SRAM 容量 M 分块融合，将 HBM 访存降至 Θ(N² d² M⁻¹)。"}],
                "symbol_table": [
                    ["N, d", "序列长度与单头特征维度", "长序列时 N² 项远大于 Nd，主导 HBM 读写延迟"],
                    ["M (片上 SRAM 容量)", "GPU SM 片上极高速缓存大小", "A100 每个 SM 约百 KB 级，决定单次可驻留的块大小"],
                    ["HBM 访存量", "慢速显存与计算核心间的字节搬运总次数", "内存受限（Memory-bound）算子的真正墙钟时间瓶颈"],
                ],
                "worked_problem": {
                    "problem_title": "存储墙手算：序列长 N = 4096 时，标准注意力与 FlashAttention 的 HBM 中间矩阵读写对比",
                    "given_data": [
                        "某 Transformer 单头序列长度 N = 4096，精度为 FP16（每元素 2 字节）",
                        "标准实现需在 HBM 中实例化并读写完整 N×N 注意力得分矩阵 S 与概率矩阵 P；FlashAttention 将块驻留 SRAM，无需将 S、P 落盘 HBM"
                    ],
                    "steps": [
                        "第一步（计算单个 N×N 矩阵大小）：4096 × 4096 = 16,777,216 个元素 × 2 字节 ≈ **32 MB / 矩阵 / 头**（若 32 个头、Batch=8，单层仅 S、P 两个矩阵就达 32 × 8 × 2 × 32 MB = **16 GB** 瞬时显存！）。",
                        "第二步（统计标准实现中间矩阵 HBM 读写）：写 S（32 MB）+ 读 S 算 Softmax 写 P（64 MB）+ 读 P 乘 V（32 MB）= 单头前向额外搬运 **128 MB** 慢速 HBM 数据。",
                        "第三步（对比 FlashAttention）：所有 S_ij、P_ij 均在片上 SRAM 瞬时算出并直接与 V_j 累加进输出 O_i，中间矩阵 HBM 读写直接降为 **0 MB**，仅保留 O(N) 归一化统计量供反向重算。",
                    ],
                    "verification": [
                        "反直觉洞察：反向传播虽然多算了一遍局部 QK^T（FLOPs 略增），但因为省去了海量慢速 HBM 读写，总墙钟时间反而大幅缩短。",
                        "工程生态影响：FlashAttention 已成为 PyTorch `scaled_dot_product_attention` 与所有主流大模型推理/训练框架的默认底座。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【精确等价加速 vs 仍受 O(N²) 算力增长约束】FlashAttention 消除了 O(N²) 显存墙和 HBM 访存瓶颈，但矩阵乘法的总浮点运算量依然是 O(N² d)；当序列长到数十万 Token 时，计算本身仍会成为瓶颈，需配合环状注意力（Ring Attention）或多机并行。",
                    "engineering_rule": "【工程经验】推理阶段生成长文本时，FlashAttention 需与 **PagedAttention（vLLM）** 或 **GQA（分组查询注意力）** 协同，前者解决 Prefill 与解码算子融合，后者解决 KV Cache 显存碎片与容量瓶颈。",
                    "measured_bound": "【论文实测口径（Dao et al. 2022 NeurIPS）】在 NVIDIA A100 GPU 上，FlashAttention 相比 PyTorch 标准注意力在 BERT-large 上提速 15%（打破 MLPerf 记录），在 GPT-2（序列 1K）上实现最高 **7.6×** 注意力加速与 **3×** 端到端加速，且显存节省高达 **20×**。",
                },
                "control_intro": "系统层部署与调优 FlashAttention 时的两个核心工程要点：",
                "control_table": [
                    ["SRAM 分块尺寸 (B_r, B_c)", "硬件占用率 vs 寄存器溢出", "依据 GPU 架构（Ampere/Hopper）SRAM 容量设定的块大小", "盲目设大导致 Shared Memory 不足、并发 Warp 暴跌", "按头维度 d 与芯片架构匹配官方最优分块核函数"],
                    ["序列长度与多卡切分", "单卡算子融合 vs 跨卡通信", "当序列突破单卡显存或算力上限时的上下文并行方式", "单卡硬塞 128K 序列 → 前向 OOM 或极慢", "结合序列并行 / Ring Attention 把块分布到多卡协同计算"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：只看理论 FLOPs 忽略 GPU 访存带宽（Roofline 瓶颈）", "wrong": "以为 Softmax 与 Dropout 只占不到 1% FLOPs，没必要费劲做算子融合。", "consequence": "在 Memory-bound 算子上 GPU 计算核心大量时间在空等 HBM 数据，利用率不足 10%。", "fix": "用 Kernel Fusion 把逐元素操作和矩阵乘一起锁在 SRAM 内完成。"},
                    {"title": "翻车坑 ②：把 FlashAttention 误当成会掉精度的近似算法", "wrong": "担心开启 FlashAttention 会损害模型收敛精度而强行关闭。", "consequence": "白白损失数倍训练吞吐与数倍上下文长度上限。", "fix": "FlashAttention 与标准注意力在数学上完全等价（仅浮点累加顺序存在微小差异），可放心默认开启。"},
                ],
                "evidence_audits": [{"title": "系统论文审计：Dao et al.（2022，NeurIPS）", "dataset_task": "【① 任务】BERT-large（MLPerf 1.1）、GPT-2 及长序列（Path-X 16K/64K）Transformer 训练。", "baseline": "【② 基线】对比 PyTorch 标准注意力、Megatron-LM 及近似稀疏注意力基线。", "result": "【③ 结果】GPT-2 上实现最高 7.6× 注意力加速、3× 端到端提速与高达 20× 显存节省，且完全保持精确注意力数学等价。", "env": "【④ 形式】NVIDIA A100 GPU CUDA 底层算子融合与 IO 复杂度理论证明。", "limitation": "【⑤ 局限】FLOPs 仍为 O(N²d)，超长上下文需配合 Ring Attention 或稀疏/线性注意力机制。"}],
            },
        },
        "虽消除了 O(N²) 显存与访存墙，但总浮点计算量仍为 O(N² d)，百万级超长上下文仍需多卡上下文并行或稀疏/混合架构协同。",
        "production", 1, 1, [("05.04", "直接突破标准 Transformer 的长序列显存与速度瓶颈")],
        [("D5_data_compute_eval", "primary", "both", "标准 HBM 实例化 N×N 注意力矩阵实现", "基于 GPU 存储层级的 SRAM 分块融合 + 在线 Softmax + 反向重计算", "在不损失精度的前提下将注意力显存降至线性 O(N) 并大幅提升训练吞吐。")],
        [("compute", "揭示算力利用率核心受限于存储层级带宽（Memory Wall），推动 AI 系统工程走向软硬件协同设计。")],
        "lit_dao_2022_flashattention",
    ),
    _make_entity(
        "eval_osworld_2024", "dataset_eval",
        "OSWorld 真实桌面环境智能体评测",
        ["OSWorld", "Execution-based Eval", "GUI Agent Benchmark"],
        2024, "2024-04", "15.01.02",
        "静态问答基准（如 MMLU）只测模型“会不会做选择题”，且极易遭受预训练数据污染；而早期模拟网页评测往往是简化假环境，无法反映智能体在真实操作系统中跨软件、改文件、处理报错的真实生产力。",
        "构建基于真实虚拟机（Ubuntu / Windows）的开放域桌面环境评测基准（Xie et al., 2024）：① **全真多应用环境**：包含 369 个 Ubuntu 任务（及 43 个 Windows 任务），覆盖浏览器、VS Code、LibreOffice、GIMP、终端等真实桌面应用与跨软件文件 I/O；② **确定性初始状态 + 基于执行的评测脚本**：每个任务自带环境初始化脚本与**执行结果校验脚本**（直接检查文件系统、配置或数据库最终状态，而非只看智能体嘴上说“我完成了”）。",
        {
            "what_it_is": "它是 Xie 等人（2024，NeurIPS）构建的**首个面向多模态智能体的全真跨应用操作系统评测基准**。",
            "what_it_does": "戳破了静态榜单“高分低能”的泡沫：在 369 个真实桌面任务上，**人类完成率超 72.36%，而当时最强多模态智能体仅达 12.24%**，为智能体真实落地划出清晰标尺。",
            "block2": {
                "core_question": "为什么评估真实智能体必须用“虚拟机最终状态执行校验”，而不能只用 LLM 裁判看对话或只检查“文件是否存在”？",
                "diagram": "infra_osworld_loop",
                "formula_groups": [{"name": "公式组 1：基于状态校验的真实任务成功率与虚高偏差", "math_key": "infra_eval_exec", "note": "只有当虚拟机的最终文件/系统状态精确满足任务全部后置断言 f_eval(S_final) = 1 时才记为成功，避免模型“假装完成”或输出空文件骗分。"}],
                "symbol_table": [
                    ["S_init → S_final", "虚拟机初始快照与智能体操作后的最终系统状态", "涵盖真实文件、注册表/配置、应用进程与浏览器 DOM"],
                    ["f_eval(S_final)", "任务专属的确定性 Python 状态校验脚本", "直接比对文件哈希、表格公式计算结果或终端输出"],
                    ["72.36% vs 12.24%", "OSWorld 原论文人类水平 vs 当时最佳模型成绩", "暴露出 GUI 定位（Grounding）与长程操作知识的巨大鸿沟"],
                ],
                "worked_problem": {
                    "problem_title": "评测口径审计手算：为什么“只检查文件是否存在”会制造虚假繁荣？",
                    "given_data": [
                        "【独立教学算例（非原论文 369 个跨应用任务）】设某电子表格专项测试含 200 个任务，某智能体真正算对并保存的有 30 个（真实成功率 30 / 200 = 15.0%）",
                        "另有 20 个任务中，智能体虽然填错了公式导致结果为空或错误，但仍保存出了同名文件"
                    ],
                    "steps": [
                        "第一步（若采用粗糙的“文件存在即通过”脚本）：系统误判通过数 = 30 + 20 = 50 个，算出虚高成功率 = 50 / 200 = **25.0%**（虚增 10.0 个百分点！）。",
                        "第二步（采用严格状态断言 f_eval(S_final)）：脚本打开表格逐单元格校验公式与计算数值，过滤掉 20 个“假完成”文件。",
                        "第三步（真实能力还原）：真实通过数锁定为 30 个（**15.0%**），准确暴露出模型在精确操作上的真实短板。",
                    ],
                    "verification": [
                        "与静态基准互补：静态基准测知识广度，OSWorld 类沙盒执行评测测端到端闭环可靠性。",
                        "延伸警示（METR 2025 现场试验）：真实软件工程现场试验进一步提醒，实验室基准得分提升并不自动等价于真实工作流净提速，还需考虑人工复核与改错耗时。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【高保真防作弊 vs 环境重、评测慢】真实虚拟机沙盒彻底杜绝了“背答案”和“口头欺骗”，但每个任务需拉起完整 OS 镜像并运行多步截图—推理循环，单次全量评测耗时极长、算力与运维开销大，且少数依赖外部实时网页的任务易受网络波动影响。",
                    "engineering_rule": "【工程经验】构建 Agent 评测体系应采用**“分层漏斗”**：日常开发迭代用轻量确定性单元测试（秒级回归），发版前跑 OSWorld 类全真沙盒（小时级），上线后用线上真实用户采纳率与人工返工率做最终闭环。",
                    "measured_bound": "【论文实测口径（Xie et al. 2024 NeurIPS）】在 369 个 Ubuntu 真实桌面任务上，人类受试者达成 **72.36%** 以上成功率，而当时最优基线配置（**GPT-4 + 无障碍树输入、15 步上限**）仅获 **12.24%**，主要失分于 GUI 定位与桌面操作常识不足。",
                },
                "control_intro": "设计真实环境智能体评测时的两个关键口径控制点：",
                "control_table": [
                    ["验收脚本颗粒度", "防假完成 vs 误杀合法替代路径", "校验最终系统状态而非固定中间点击坐标", "写死每一步鼠标坐标 → 换个合法快捷键就被判错", "只严格断言最终业务状态（文件内容/系统配置）"],
                    ["环境快照与随机种子隔离", "结果可复现 vs 状态污染", "每个任务执行后是否彻底重置虚拟机快照", "上一题留下的文件影响下一题 → 评测结果不可信", "每次评测从干净确定性镜像快照启动"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：拿“模型自评 / LLM-as-a-Judge 看截图”替代真实状态校验", "wrong": "让另一个大模型看智能体最后一张屏幕截图就打分判通过。", "consequence": "很多后台文件写入错误、隐藏公式报错在截图中根本看不出，导致虚高误判。", "fix": "能用程序直接读取文件系统、DOM 或数据库断言的，绝不用纯视觉主观猜测。"},
                    {"title": "翻车坑 ②：用静态题库高分直接宣称“已达人类专家生产力”", "wrong": "看到模型在 MMLU 或选择题榜单上超过 90%，就推论可以无人值守接管真实电脑办公。", "consequence": "一进入真实多步软件操作就因小错累积导致成功率跌至十几个百分点。", "fix": "必须补充 OSWorld 类长程执行评测与 METR 类真实工作流耗时对照试验。"},
                ],
                "evidence_audits": [{"title": "基准论文审计：Xie et al.（2024，NeurIPS Datasets & Benchmarks Track）", "dataset_task": "【① 任务】369 个 Ubuntu（及 43 个 Windows）真实跨应用开放域电脑操作任务。", "baseline": "【② 基线】人类受试者表现（>72.36%）与主流开源/闭源 LLM/VLM 智能体。", "result": "【③ 结果】当时最强模型仅获 12.24% 成功率，揭示多模态智能体距离日常电脑助手仍有显著差距。", "env": "【④ 形式】真实虚拟机沙盒 + 初始快照配置 + 确定性执行状态验证脚本。", "limitation": "【⑤ 局限】虚拟机评测资源消耗大、运行较慢，且部分开放网页任务受外部网站改版影响。"}],
            },
        },
        "虚拟机沙盒全量评测资源消耗高、运行周期长，且开放互联网任务受外部网页动态改版影响。",
        "production", 1, 1, [("11.01", "直接检验工具调用与计算机操作智能体的真实闭环能力")],
        [("D5_data_compute_eval", "primary", "runtime", "易受数据污染的静态选择题与简化模拟环境", "真实 OS 虚拟机沙盒 + 确定性执行状态断言脚本", "把智能体评测从“纸上谈兵”拉回真实操作系统生产力标尺。")],
        [("institution", "推动 AI 评测从静态知识考卷全面转向真实环境长程执行与现场生产力实测。")],
        "lit_xie_2024_osworld",
    ),
    _make_entity(
        "interp_sae_2023", "algorithm_method",
        "稀疏自编码器机制可解释性 (SAE)",
        ["Sparse Autoencoder", "Monosemanticity", "Mechanistic Interpretability"],
        2023, "2023-10", "15.02",
        "大模型内部单个神经元往往呈现“多义性（Polysemanticity）”——同一个神经元既会对“猫脸”激活，又会对“汽车前脸”或“特定代码语法”激活，因为模型为了压缩海量概念采用了“叠加态（Superposition）”，导致人类无法直接读懂或安全调控单个神经元。",
        "利用稀疏字典学习（Sparse Autoencoder, SAE）把低维混叠的神经网络激活向量解耦映射到超高维稀疏特征空间（Bricken et al., 2023; Templeton et al., 2024）：① **过完备升维编码**：用宽得多的编码器（如扩展数十至数百倍）将残差流或 MLP 激活 x 映射为稀疏特征向量 f = ReLU(W_enc (x - b_dec) + b_enc)；② **稀疏重构约束**：通过 L2 重构损失 + L1 稀疏惩罚联合训练，迫使每次前向传播只激活极少数（如几十个）特征；③ **单义特征发现与干预（Steering）**：学出的每个字典方向往往对应高度纯化的“单义概念”（如特定城市、代码报错或安全拒绝特征），可用于审计与因果干预。",
        {
            "what_it_is": "它是 Anthropic 等团队（2023–2024）推进的**通过过完备稀疏自编码器拆解大模型内部“叠加态”激活、提取可解释单义特征的机制可解释性方法**。",
            "what_it_does": "把晦涩混叠的黑盒激活向量拆解成人类可读的概念字典，并支持在推理时通过钳制特定特征值来验证或引导模型行为。",
            "block2": {
                "core_question": "稀疏自编码器（SAE）如何通过“重构误差 + L1 稀疏惩罚”的简单目标，把混叠的神经元激活拆解成干净的单义特征？",
                "diagram": "infra_sae_dict",
                "formula_groups": [{"name": "公式组 1：SAE 字典重构与 L1 稀疏惩罚损失", "math_key": "infra_sae_loss", "note": "第一项保证从稀疏特征 f 能忠实还原原模型激活 x，第二项 λ||f||₁ 迫使绝大多数特征保持为 0，从而抑制多个无关概念混在同一个特征里。"}],
                "symbol_table": [
                    ["x ∈ ℝ^d", "原大模型某层神经元或残差流激活向量", "存在多义叠加态，直接看单个维度难以解释"],
                    ["f ∈ ℝ^M (M ≫ d)", "SAE 学出的超高维稀疏特征激活向量", "只有极少数非零分量，每个分量对应一个潜在单义概念"],
                    ["λ (L1 稀疏系数)", "平衡“保真重构”与“极度稀疏”的超参数", "λ 过小则特征仍混杂，λ 过大则丢失原模型信息"],
                ],
                "worked_problem": {
                    "problem_title": "字典稀疏重构手算：计算 2 维激活向量在 SAE 字典下的重构误差与稀疏惩罚",
                    "given_data": [
                        "某层残差流激活向量 x = [3.0, 4.0]^T",
                        "SAE 字典包含两个单位特征方向 d₁ = [0.6, 0.8]^T、d₂ = [1.0, 0.0]^T；稀疏编码器输出激活 f = [5.0, 0.0]^T（仅特征 1 激活），稀疏惩罚系数 λ = 0.05"
                    ],
                    "steps": [
                        "第一步（计算字典重构激活 x̂）：x̂ = f₁ d₁ + f₂ d₂ = 5.0 × [0.6, 0.8]^T + 0.0 × [1.0, 0.0]^T = **[3.0, 4.0]^T**。",
                        "第二步（计算 L2 重构误差项）：||x - x̂||₂² = (3.0 - 3.0)² + (4.0 - 4.0)² = **0.00**（无损还原了原激活！）。",
                        "第三步（计算 L1 稀疏惩罚与总损失）：L1 项 = λ (|f₁| + |f₂|) = 0.05 × (5.0 + 0.0) = **0.25**；故该样本总损失 L = 0.00 + 0.25 = **0.25**。",
                    ],
                    "verification": [
                        "稀疏性意义：本例只动用 1 个特征（L0 = 1）就完美重构了 2 维激活，避免了用两个特征同时半激活造成语义混叠。",
                        "边界提醒：真实大模型（如 Claude 3 Sonnet）需要数百万级特征字典，且特征集仍不完备（存在重构残差与“死特征”问题）。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【透视黑盒内部结构 vs 特征集不完备与算力昂贵】SAE 能够发现大量惊艳的语义特征与安全特征，但它只是对原模型激活的“事后近似字典”，存在不可忽略的重构误差（丢失部分细微能力），且训练百万级特征字典本身消耗可观算力。",
                    "engineering_rule": "【工程经验】当前机制可解释性主要用于**安全审计、越狱/幻觉机制定位与离线特征监控**，生产环境极少直接用“SAE 重构输出”替换原模型前向计算，以免损失原模型精度。",
                    "measured_bound": "【论文实测口径（Bricken et al. 2023; Templeton et al. 2024）】在单层 512 神经元 MLP 的 Toy Transformer 上扩展至多达 131,072 个特征后成功提取大量单义特征；随后在工业级模型 Claude 3 Sonnet 中层残差流上进一步扩展至百万级特征字典，验证了概念激活与因果特征干预（Steering）的可行性。",
                },
                "control_intro": "训练与使用稀疏自编码器做模型可解释性审计时的两个核心权衡：",
                "control_table": [
                    ["L1 稀疏系数 λ", "特征单义纯度 vs 重构保真度", "控制平均每样本激活特征数（L0）的惩罚权重", "λ 过大 → 重构损失飙升，关键推理信号丢失", "扫参绘制 L0–重构损失帕累托曲线，取拐点配置"],
                    ["字典扩展倍数 M / d", "概念覆盖完备度 vs 死特征浪费", "SAE 隐藏层维度相对原模型残差流维度的倍率", "M 太小 → 特征被迫继续多义混叠", "配合死特征重采样（Dead Feature Resampling）稳定扩宽"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把“特征相关激活”直接等同于“充分解释全部安全风险”", "wrong": "因为没在 SAE 里监测到某个有害特征激活，就断定模型绝对安全。", "consequence": "SAE 字典本身并不完备，漏掉的残差误差中仍可能藏着未捕获的异常行为。", "fix": "将 SAE 作为白盒辅助诊断工具，必须与黑盒红队测试和系统级护栏结合使用。"},
                    {"title": "翻车坑 ②：用未经校验的粗暴特征钳制（Steering）直接上线", "wrong": "强行把某个特征拉到极高值指望消除幻觉或强迫服从。", "consequence": "过度钳制会破坏激活流形分布，导致模型语无伦次或能力全面退化。", "fix": "在基准集上严格评估干预幅度对通用能力与安全性的双边影响。"},
                ],
                "evidence_audits": [{"title": "机制可解释性审计：Bricken et al.（2023，Anthropic）", "dataset_task": "【① 任务】对单层 Transformer（512 神经元 MLP）激活进行无监督字典分解并验证单义性。", "baseline": "【② 基线】直接检查原始 MLP 神经元（普遍呈多义叠加态）与小规模自编码器。", "result": "【③ 结果】提取出高度单义的可解释特征（后续 2024 年进一步扩展至 Claude 3 Sonnet 百万级特征并实现特征干预）。", "env": "【④ 形式】Transformer Circuits 机制可解释性实证研究与人工/自动化特征标注评估。", "limitation": "【⑤ 局限】字典学习存在重构残差、死特征以及超大规模模型训练成本高等局限。"}],
            },
        },
        "存在重构残差与“死特征”问题，特征字典尚未达到完全完备，且大规模字典训练算力成本较高。",
        "experimental", 1, 1, [("16.01", "为高风险模型提供透明化审计与风险监测抓手")],
        [("D1_representation_architecture", "primary", "both", "直接读取多义叠加态的原始黑盒神经元", "过完备稀疏自编码器（L2 重构 + L1 稀疏惩罚）分解单义概念方向", "让人类首次得以从大规模语言模型内部稳定读出并干预具象语义特征。")],
        [("algorithm", "推动 AI 安全研究从纯黑盒提示词红队走向白盒内部表征审计。")],
        "lit_bricken_2023_sae",
    ),
    _make_entity(
        "gov_nist_rmf_2023", "protocol_standard",
        "NIST AI 风险管理框架 (AI RMF 1.0)",
        ["NIST AI RMF", "NIST AI 100-1", "AI Governance"],
        2023, "2023-01", "16.02",
        "随着生成式 AI 快速渗透医疗、金融与公共服务，单靠模型侧的准确率和事后补丁已无法覆盖数据偏置、系统幻觉、第三方供应链与社会信任风险；组织急需一套跨技术与管理层的通用风险治理语言。",
        "由美国国家标准与技术研究院（NIST）于 2023 年 1 月正式发布（NIST AI 100-1），围绕可信 AI 七大特征（有效可靠、安全、韧性、可问责透明、可解释、隐私增强、公平可控有害偏置）构建四大核心功能闭环：① **Govern（治理）**：贯穿全流程的组织制度、角色权责与风险文化；② **Map（映射）**：识别部署语境、预期用途与潜在影响；③ **Measure（度量）**：用定量与定性评测追踪风险；④ **Manage（管控）**：对已识别风险按优先级分配缓解资源与应急停机预案。",
        {
            "what_it_is": "它是 NIST（2023）发布的**面向 AI 系统全生命周期的自愿性风险管理标准框架（NIST AI 100-1）**。",
            "what_it_does": "确立了 **Govern–Map–Measure–Manage** 四维协同治理循环，成为连接技术评测指标与企业合规/法规监管（如 ISO/IEC 42001、EU AI Act）的通用操作蓝图。",
            "block2": {
                "core_question": "当一个 AI 系统存在潜在失误危害时，治理框架怎样通过定量风险度量（Measure）与工程缓解（Manage）决定它能否上线？",
                "diagram": "infra_nist_rmf",
                "formula_groups": [{"name": "公式组 1：风险暴露度量与缓解后残余风险判定", "math_key": "infra_risk_matrix", "note": "在 Map 阶段界定危害严重度 S，在 Measure 阶段实测发生概率 P，在 Manage 阶段通过护栏把期望风险 R = P × S 压低至组织可接受阈值 R_max 以下。"}],
                "symbol_table": [
                    ["S ∈ [1, 5] (危害严重度)", "风险一旦发生对个人/组织/社会造成的后果等级", "如医疗分诊错误属于高严重度（S = 4）"],
                    ["P (失效发生概率)", "评测集中测得的真实异常或误判率", "通过红队测试、OSWorld 沙盒或现场试点实测获得"],
                    ["R = P × S (残余风险分)", "预期风险敞口", "须低于 Govern 阶段设定的上线门禁阈值 R_max"],
                ],
                "worked_problem": {
                    "problem_title": "上线门禁决策推演：医疗分诊助手的 Map–Measure–Manage 风险闭环计算",
                    "given_data": [
                        "【虚构组织教学规则】设某虚构医疗机构在 Govern 阶段自定上线残余风险阈值 R_max = 0.30（5 分制期望危害，非 NIST 强制数字）",
                        "Map 阶段界定“错误分诊漏报”严重度 S = 4；Measure 阶段裸模型实测漏报概率 P_raw = 0.25；Manage 阶段引入“低置信度拒答 + 强制人工复核”后，漏报概率降至 P_mit = 0.05"
                    ],
                    "steps": [
                        "第一步（评估裸模型初始风险）：R_raw = P_raw × S = 0.25 × 4 = **1.00**（远超门禁阈值 0.30，**禁止直接裸跑上线**）。",
                        "第二步（评估 Manage 缓解措施后残余风险）：R_mit = P_mit × S = 0.05 × 4 = **0.20**。",
                        "第三步（上线与持续监控判定）：R_mit = 0.20 ≤ 0.30 仅表示通过该教学例设定的一项量化检查；组织仍需结合具体情境与人工复核策略决定是否灰度上线。",
                    ],
                    "verification": [
                        "制度与技术互补：NIST AI RMF 本身属于自愿性技术指南（不可直接认证），在实践中常与可认证管理体系 ISO/IEC 42001 及具有法律约束力的 EU AI Act 配合落地。",
                        "人机协同底线：高风险决策永远不能因为“模型平均分高”就去掉人类最终问责与应急熔断开关。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【全生命周期通用框架 vs 非强制认证指南】NIST AI RMF 1.0 刻意保持技术中立与跨行业通用，因此不提供具体行业的硬性阈值数字，也不具备法律强制力或认证资质（认证需对接 ISO/IEC 42001，强制合规需对接具体地区法案）。",
                    "engineering_rule": "【工程经验】落地企业 AI 治理最忌“只写纸面制度不接工程指标”：必须把 Map 的风险清单直接绑定到 Measure 的自动化评测流水线（如偏置、幻觉、越狱通过率）和 Manage 的线上熔断开关。",
                    "measured_bound": "【标准文件口径（NIST AI 100-1, 2023-01）】2023 年 1 月 26 日正式发布，经多轮公开征求意见与行业研讨会定稿，明确 Govern 为跨全周期的横切治理功能，Map、Measure、Manage 为针对具体系统语境与生命周期阶段的循环执行功能。",
                },
                "control_intro": "将 AI 风险管理框架真正嵌入工程交付流水线时的两个关键控制点：",
                "control_table": [
                    ["风险门禁与灰度放行", "交付效率 vs 事故兜底", "上线前 Measure 评测未达标时是否硬性拦截", "只做形式化填表，评测不达标照样全量上线", "把核心安全红线写入 CI/CD 发布门禁并保留一键回滚"],
                    ["第三方模型/数据供应链审计", "采购敏捷 vs 黑盒连带风险", "对外部 API 或开源基座的数据来源与限制披露审查", "对供应商能力盲目轻信，出事才发现无日志可查", "要求提供模型卡/数据卡与故障应急响应 SLA"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把 AI 治理做成“与研发脱节的纯法务填表”", "wrong": "合规团队写一份几十页 PDF 报告锁进抽屉，研发上线流程完全不看评测指标。", "consequence": "模型迭代一换版本，原有风险假设全部失效，线上事故频发。", "fix": "通过 Govern 明确研发与合规共同权责，把 Measure 指标自动化接入发布流水线。"},
                    {"title": "翻车坑 ②：混淆自愿框架与强制法规或认证标准", "wrong": "以为口头声明遵循 NIST AI RMF 就自动满足欧盟 AI 法案或第三方审计认证。", "consequence": "在跨国合规或金融/医疗准入审计中因缺乏法定文档与认证体系被驳回。", "fix": "明确区分：NIST AI RMF（自愿治理蓝图）、ISO/IEC 42001（可认证管理体系）与各地强制性法规。"},
                ],
                "evidence_audits": [{"title": "权威标准审计：NIST AI 100-1（2023 年 1 月，AI RMF 1.0）", "dataset_task": "【① 任务】为各类 AI 系统提供覆盖个人、组织与社会影响的通用风险管理指南。", "baseline": "【② 基线】对比传统仅关注信息安全的通用框架（如 NIST SP 800-37）及零散伦理原则。", "result": "【③ 结果】确立 Govern–Map–Measure–Manage 四大核心功能与七项可信特征，成为全球产业界与监管对话的核心参考标准之一。", "env": "【④ 形式】美国国家标准与技术研究院公开标准文件（非强制、不可认证指南，与 ISO/IEC 42001 互补）。", "limitation": "【⑤ 局限】作为通用指南不包含具体行业的定量合规阈值，需结合具体业务场景自行细化落地面板。"}],
            },
        },
        "属于非强制性通用指南，不包含具体行业定量门禁数字，需与自动化评测、ISO/IEC 42001 及地方法规协同落地。",
        "production", 1, 1, [("15.01", "依赖定量评测体系提供 Measure 度量依据")],
        [("D2_task_objective_constraint", "primary", "both", "碎片化事后补丁与纯研发口头合规", "Govern 贯穿全局 + Map–Measure–Manage 全周期风险管理闭环", "建立起工程评测指标与社会制度治理之间的标准化桥梁。")],
        [("institution", "标志着 AI 治理从抽象伦理倡议走向可操作、可度量的工程与组织标准体系。")],
        "lit_nist_2023_rmf",
    ),
    _make_entity(
        "app_alphafold2_2021", "model_architecture",
        "AlphaFold 2 蛋白质结构预测 (AI for Science)",
        ["AlphaFold 2", "AF2", "Evoformer"],
        2021, "2021-07", "17.01",
        "根据氨基酸序列直接预测三维空间折叠结构是困扰生物学界五十年的难题：传统 X 射线晶体学与冷冻电镜实验解析一个蛋白往往耗时数月甚至数年，而仅靠物理力场模拟又面临天文数字级的构象搜索空间。",
        "将生物演化先验与几何等变深度学习深度融合（Jumper et al., 2021）：① **Evoformer 双轨信息交互**：同时维护多序列比对（MSA，反映演化共变异）与残基对距离图（Pair Representation），通过三角注意力与三角乘积更新满足三维空间几何三角不等式约束；② **SE(3) 等变结构模块（Structure Module）**：直接把每个氨基酸残基建模为独立刚体骨架（旋转+平移），端到端预测全原子 3D 坐标；③ **回收迭代（Recycling）**：把预测出的 3D 坐标与表征重新送回网络入口反复精炼（默认 4 轮）。",
        {
            "what_it_is": "它是 DeepMind（2021，Nature）提出的**首个达到原子级实验测定精度的端到端蛋白质三维结构预测模型**。",
            "what_it_does": "在 CASP14 国际蛋白结构预测竞赛中以压倒性优势夺冠（Cα 骨架中位误差 **0.96 Å RMSD₉₅** vs 次优 **2.8 Å**；全原子 **1.5 Å** vs 次优 **3.5 Å**），将结构生物学推进“AI 预测+实验验证”新纪元。",
            "block2": {
                "core_question": "AlphaFold 2 怎样在不依赖暴力分子动力学搜索的情况下，靠 Evoformer + 回收迭代（Recycling）把序列精炼成亚埃级 3D 坐标？",
                "diagram": "infra_af2_pipe",
                "formula_groups": [{"name": "公式组 1：Recycling 有效迭代深度与亚埃级原子误差尺度", "math_key": "infra_af2_evoformer", "note": "共享权重的 48 个 Evoformer 块经过 4 次前向执行（Recycling），在 CASP14 上达成 Cα 骨架 0.96 Å、全原子 1.5 Å 的中位 RMSD₉₅。"}],
                "symbol_table": [
                    ["MSA & Pair 表征", "多序列比对矩阵与 N×N 残基对距离表征", "前者编码共演化信息，后者满足 3D 空间三角几何一致性"],
                    ["N_blocks × N_cycle", "共享的 48 个 Evoformer 块 × 4 次前向执行", "通过回收迭代反复精炼表征，推理时提升局部几何精度"],
                    ["Cα 0.96 Å / 全原子 1.5 Å", "CASP14 中位 RMSD₉₅ 误差（vs 次优 2.8 Å / 3.5 Å）", "1 Å = 0.1 nm，达到高精度三维结构预测水平"],
                ],
                "worked_problem": {
                    "problem_title": "架构前向次数与精度指标核对：共享 48 个 Evoformer 块经 4 次前向执行与 CASP14 误差对比",
                    "given_data": [
                        "AlphaFold 2 主干包含 N_blocks = 48 个 Evoformer 块，推理阶段默认执行 N_cycle = 4 轮 Recycling（初始 1 轮 + 回收 3 轮）",
                        "CASP14 评测中 AlphaFold 2 的 Cα 骨架中位误差 RMSD₉₅ 为 0.96 Å（次优 2.8 Å），全原子中位误差为 1.5 Å（次优 3.5 Å）"
                    ],
                    "steps": [
                        "第一步（统计前向执行次数）：共享权重的 48 个 Evoformer 块共经过 **4 次前向执行**（48 × 4 = 192 次块前向运算，且训练时仅最后一轮保留梯度）。",
                        "第二步（对比 CASP14 次优基线）：Cα 骨架误差从次优方法的 2.8 Å 降至 **0.96 Å**，全原子误差从 3.5 Å 降至 **1.5 Å**，显著缩小了计算预测与高分辨率结构解析之间的差距。",
                    ],
                    "verification": [
                        "物理归纳偏置的胜利：成功并非单靠“堆 Transformer 参数”，而是把三角几何不等式与 SE(3) 旋转平移不变性写进了网络结构。",
                        "科学边界提醒：AF2 擅长静态单链单体折叠结构，面对强柔性无序区、配体小分子结合与动态构象系综仍需后续 AlphaFold 3 与实验互补。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【静态单体原子级精度 vs 动态构象与复合物局限】AlphaFold 2 彻底改写了单链蛋白质静态折叠预测，但对无序蛋白区域（IDRs）、点突变导致的构象剧变以及蛋白质—小分子/核酸相互作用复合物仍存在明显局限（需后续 AlphaFold 3 等扩散结构模型接力）。",
                    "engineering_rule": "【工程经验】AI for Science 部署必须输出**校准后的局部置信度（如 pLDDT 与 PAE 矩阵）**，科学家绝不应把低置信度预测区直接当成真实晶体结构去做药物对接。",
                    "measured_bound": "【论文实测口径（Jumper et al. 2021 Nature）】在 CASP14 盲测中，AlphaFold 2 的 Cα 骨架中位误差为 **0.96 Å RMSD₉₅**（次优 2.8 Å），全原子中位误差为 **1.5 Å**（次优 3.5 Å），并已开放海量蛋白结构预测供科研检索。",
                },
                "control_intro": "在科研与制药管线中使用 AlphaFold 类结构预测模型时的两个关键控制点：",
                "control_table": [
                    ["局部置信度 pLDDT 过滤", "结构覆盖度 vs 假阳性对接", "利用模型自预测的残基级置信度筛选可靠区域", "忽略 pLDDT < 50 的飘带区域直接做分子对接 → 全部失真", "仅对高置信度（pLDDT > 70–90）结构域开展下游设计"],
                    ["MSA 检索深度", "演化信号强度 vs 推理耗时", "输入多序列比对数据库的序列覆盖广度", "孤儿蛋白缺乏同源序列 → 精度显著下降", "结合蛋白语言模型（ESM 等）补充无 MSA 场景表征"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把所有 AI 预测结构都当成绝对刚性真理", "wrong": "不看 pLDDT 与 PAE 误差矩阵，直接把低置信度预测环区当作真实药靶口袋。", "consequence": "耗费大量湿实验经费合成出的候选分子在真实蛋白上完全不结合。", "fix": "严格按 pLDDT/PAE 分区采信，关键结合位点必须结合冷冻电镜/晶体实验复核。"},
                    {"title": "翻车坑 ②：忽视物理对称性与领域归纳偏置只靠通用大模型硬拟合", "wrong": "直接把蛋白质坐标当普通文本数字喂给未做几何约束的通用序列模型。", "consequence": "旋转一下坐标系预测就崩掉，样本效率极低。", "fix": "在科学计算任务中显式嵌入 SE(3) 等变性、守恒律或物理几何约束。"},
                ],
                "evidence_audits": [{"title": "科学突破审计：Jumper et al.（2021，Nature 596）", "dataset_task": "【① 任务】CASP14 蛋白质三维结构盲测预测。", "baseline": "【② 基线】对比传统物理力场折叠模拟与 CASP14 其余参赛深度学习/模板方法。", "result": "【③ 结果】Cα 骨架中位 RMSD₉₅ 达 0.96 Å（次优 2.8 Å）、全原子 1.5 Å（次优 3.5 Å）。", "env": "【④ 形式】Evolutionary MSA + Evoformer + SE(3) 结构模块（获 2024 年诺贝尔化学奖相关认可）。", "limitation": "【⑤ 局限】主要针对静态单链折叠，对动态构象变化、无序区及配体/核酸复合物预测受限。"}],
            },
        },
        "主要解决静态折叠结构，对动态构象系综、无序蛋白区域及点突变敏感性仍受限于共演化先验。",
        "production", 1, 1, [("05.04", "Transformer 注意力与等变几何模块在科学计算中的深度变体")],
        [("D1_representation_architecture", "primary", "both", "依赖物理力场采样或手工片段拼接的结构预测", "MSA-Pair 双轨 Evoformer + SE(3) 等变结构模块 + Recycling 迭代", "首次在科学基础难题上用 AI 达到实验测定级原子精度。")],
        [("institution", "开创 AI for Science 范式，证明领域物理几何偏置与深度学习结合可攻克五十年基础科学难题。")],
        "lit_jumper_2021_alphafold2",
    ),
]

RELATIONS = [
    (
        "rel_imagenet_to_alexnet",
        "data_imagenet_2009",
        "model_alexnet_2012",
        "evolves_to",
        1,
        "百万级视觉数据集催化深度卷积突破",
        "ImageNet 与 ILSVRC 1,000 类标准竞赛为高容量深度卷积网络提供训练与评测舞台",
        "2009 年 ImageNet 建成 320 万张标注图像库并衍生 ILSVRC 竞赛，直接支撑 2012 年 AlexNet 在大规模图像分类中取得历史性突破。",
        None,
    ),
    (
        "rel_osworld_contrasts_sae",
        "eval_osworld_2024",
        "interp_sae_2023",
        "contrasts_with",
        1,
        "外部执行评测 vs 内部机制分析",
        "两条并列的技术审计路线：前者从真实桌面外部状态验真，后者从内部稀疏字典拆解特征",
        "OSWorld（2024）通过虚拟机外部状态断言检验端到端执行可靠性，SAE（2023）通过过完备稀疏自编码器拆解内部叠加态激活；两者共同为风险治理的 Measure 度量环节提供互补证据。",
        None,
    ),
]

BENCHMARKS = [
    (
        "data_imagenet_2009", "lit_deng_2009_imagenet",
        "ImageNet (2009 首发 12 子树)",
        "标注规模与语义覆盖度",
        "Caltech-101 / PASCAL VOC", "万级图像与数十类目",
        "5,247 个同义词集、320 万张干净图（后续超 1,400 万）",
        "WordNet 层级树 + 众包多轮投票清洗",
        "benchmark",
        "Deng et al. (2009) CVPR 首发规模，后续 ILSVRC 1,000 类成为视觉十年核心标尺。",
    ),
    (
        "sys_flashattention_2022", "lit_dao_2022_flashattention",
        "GPT-2 (1K) / BERT-large / Path-X",
        "墙钟加速比与显存节省",
        "PyTorch 标准精确注意力", "1.0× 基准速度与 O(N²) 显存",
        "GPT-2 注意力最高 7.6× 加速、端到端 3×、显存省 20×",
        "NVIDIA A100 GPU (SRAM Tiling + Online Softmax)",
        "benchmark",
        "Dao et al. (2022) 实测表明数学完全等价下仅靠消除 HBM 读写即可实现数倍加速。",
    ),
    (
        "eval_osworld_2024", "lit_xie_2024_osworld",
        "OSWorld (369 Ubuntu 真实桌面任务)",
        "端到端任务执行成功率",
        "人类受试者 (>72.36%)", "多步电脑办公基准线",
        "当时最优多模态智能体仅 12.24%",
        "真实虚拟机沙盒 + 状态断言脚本",
        "benchmark",
        "Xie et al. (2024) 揭示静态榜单高分模型在真实 GUI 与跨应用操作上仍存在巨大鸿沟。",
    ),
    (
        "interp_sae_2023", "lit_bricken_2023_sae",
        "1-Layer Transformer (512 神经元 MLP)",
        "特征单义性与可解释度",
        "原始多义叠加态神经元", "单一神经元混叠多个无关概念",
        "扩展至 131,072 特征字典提取出高纯度单义特征",
        "过完备稀疏自编码器 (L2 重构 + L1 稀疏)",
        "benchmark",
        "Bricken et al. (2023) 验证了字典学习拆解叠加态的可行性，2024 年进一步扩展至工业级大模型。",
    ),
    (
        "gov_nist_rmf_2023", "lit_nist_2023_rmf",
        "跨行业 AI 系统全生命周期治理",
        "组织风险管理覆盖度",
        "零散事后安全补丁与纯伦理口号", "缺乏研发与管理联动的闭环",
        "Govern–Map–Measure–Manage 四维全生命周期框架",
        "NIST AI 100-1 公开标准指南",
        "field_study",
        "NIST AI RMF 1.0 为自愿性治理蓝图，实践中与 ISO/IEC 42001 及强制性法规互补。",
    ),
    (
        "app_alphafold2_2021", "lit_jumper_2021_alphafold2",
        "CASP14 蛋白质结构盲测竞赛",
        "骨架原子中位误差 RMSD₉₅",
        "CASP14 次优物理/深度学习系统", "误差约为 AF2 的 3 倍",
        "Cα 0.96 Å / 全原子 1.5 Å RMSD₉₅",
        "48 Evoformer 块 × 4 轮 Recycling + SE(3) 结构模块",
        "benchmark",
        "Jumper et al. (2021) Nature 实测突破困扰结构生物学五十年的蛋白质折叠难题。",
    ),
]

INFRA_EVAL_GOV_STORY = {
    "title": "底座、评测与社会治理演进史：从数据算力基建、沙盒审计到可信治理与科学突破",
    "guide": {
        "problem": "再聪明的模型结构，如果没有高质量数据、不撞上存储墙的算力系统、防作弊的真实环境评测以及可审计的治理护栏，就无法安全可靠地走进真实社会与基础科学。",
        "routes": "数据与算力底座（13 ImageNet / 14 FlashAttention）→ 真实评测与白盒审计（15 OSWorld / SAE）→ 制度治理与 AI for Science（16 NIST AI RMF / 17 AlphaFold 2）",
        "start_hint": "已为 13–17 五大分支各收录代表节点并配齐 2 个交互实验；可跨星直达「视觉与听觉感知」AlexNet 或「深度学习与神经架构」Transformer 查看上下游联动。"
    },
    "lead": "母问题：前八颗行星讲的是“算法与模型如何变聪明”，而最后一颗行星回答的是“智能系统靠什么地基托举、用什么尺子检验真伪、又如何在人类社会与科学前沿中安全落地”。从千万级数据清洗、GPU 片上 SRAM 算子融合，到虚拟机真机评测、白盒特征拆解与全生命周期风险治理，这五条暗线共同决定了 AI 技术的真实边界。",
    "chapters": [
        {
            "id": "ch1_infra_data_compute",
            "refs": [
                {"title": "Deng et al. (2009, CVPR) ImageNet", "url": "https://www.computer.org/csdl/proceedings-article/cvpr/2009/05206848/12OmNxWcH55"},
                {"title": "Dao et al. (2022, NeurIPS) FlashAttention", "url": "https://arxiv.org/abs/2205.14135"}
            ],
            "era": "第一章 · 数据基础设施与 IO 感知算力底座（2009—2022）",
            "title": "ImageNet 用数据规模解锁深度表征，FlashAttention 用 SRAM 分块击穿 GPU 存储墙",
            "paragraphs": [
                "深度学习革命的第一把钥匙不是新公式，而是基础设施。2009 年 Deng 等人借助 WordNet 语义层级与众包多轮投票建成 ImageNet（首发 320 万张干净图像），让高容量神经网络第一次拥有了不会轻易过拟合的视觉燃料（直接催化了「视觉与听觉感知」行星的 AlexNet 拐点）。",
                "当模型与序列长度随大模型浪潮指数膨胀后，瓶颈迅速从“算力不够”变成“GPU 显存搬运太慢”。2022 年 Dao 等人提出 FlashAttention：不改变标准 Transformer 注意力的任何数学结果，而是把 Q、K、V 切块放进高速片上 SRAM，配合在线 Softmax 融合计算，彻底省去把 N×N 中间矩阵写回慢速 HBM 的巨额开销，实现高达 20× 显存节省与最高 7.6× 注意力加速。"
            ],
            "math_key": "infra_flash_io",
            "lab_type": "infra_flash_io_lab",
            "turn_changed": "这一阶段解决了什么：用千万级高质量数据与 IO 感知系统工程，托举起现代基础模型的规模化训练与长上下文推理。",
            "turn_unsolved": "还有什么问题留给下一章：底座跑得越来越快，但榜单分数越来越像“背题刷榜”，怎样用真实环境测出真实能力，又怎样看懂黑盒内部到底学了什么？",
            "audit_note": "【史实与边界审计】严格区分 ImageNet 2009 首发规模（320 万）与后续扩展规模（1,400 万+），并强调 FlashAttention 数学完全等价但总 FLOPs 仍为 O(N²d)。",
            "linked_nodes": [
                {"id": "data_imagenet_2009", "name": "ImageNet 大规模图像库"},
                {"id": "sys_flashattention_2022", "name": "FlashAttention IO 感知注意力"}
            ],
            "cross_planet_links": [
                {"planet_id": "p5_vision_audio", "id": "model_alexnet_2012", "name": "AlexNet 深度卷积突破"},
                {"planet_id": "p3_dl_arch", "id": "arch_transformer_2017", "name": "Transformer 原始架构"}
            ]
        },
        {
            "id": "ch2_eval_interp",
            "refs": [
                {"title": "Xie et al. (2024, NeurIPS) OSWorld", "url": "https://arxiv.org/abs/2404.07972"},
                {"title": "Bricken et al. (2023) Towards Monosemanticity", "url": "https://transformer-circuits.pub/2023/monosemantic-features"}
            ],
            "era": "第二章 · 真实环境执行评测与白盒机制可解释性（2023—2025）",
            "title": "OSWorld 用真实电脑沙盒戳破刷榜泡沫，SAE 用稀疏字典拆解神经元叠加态",
            "paragraphs": [
                "如果模型在静态选择题榜单上考了 90 分，是否意味着它能替你独立办公？2024 年 OSWorld 在 369 个真实 Ubuntu 跨应用桌面任务上给出冷静答案：人类轻松完成 72.36% 以上，而当时最强基线配置（GPT-4 配合无障碍树输入）仅达 12.24%。基于虚拟机最终状态的确定性执行校验，让“口头假完成”无所遁形。",
                "光从外部看到模型会出错还不够，安全审计还需要看清模型内部。针对神经元普遍存在的“多义叠加态”，2023 年 Anthropic 提出用过完备稀疏自编码器（SAE）把激活向量拆解到超高维稀疏字典中——每次只激活极少数特征，从而提取出人类可读、甚至可用于因果干预（Steering）的单义概念方向。"
            ],
            "math_key": "infra_sae_loss",
            "lab_type": "infra_sae_sparse_lab",
            "turn_changed": "这一阶段解决了什么：建立了“外部全真环境执行评测 + 内部白盒字典特征审计”的双重可信度检验工具。",
            "turn_unsolved": "还有什么问题留给最后一章：有了评测尺子与白盒显微镜，企业与社会如何把它们变成可落地的风险治理制度，AI 又如何在基础科学中交出超越经验的答卷？",
            "audit_note": "【史实与边界审计】明确 OSWorld 人类 72.36% vs 模型 12.24% 的真实落差，同时指出 SAE 存在重构残差与字典不完备性，不能单独替代系统级安全护栏。",
            "linked_nodes": [
                {"id": "eval_osworld_2024", "name": "OSWorld 真实桌面评测"},
                {"id": "interp_sae_2023", "name": "稀疏自编码器可解释性 (SAE)"}
            ]
        },
        {
            "id": "ch3_gov_science",
            "refs": [
                {"title": "NIST AI 100-1 (2023) AI RMF 1.0", "url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf"},
                {"title": "Jumper et al. (2021, Nature) AlphaFold 2", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/"}
            ],
            "era": "第三章 · 全生命周期风险治理与 AI for Science（2021—2025）",
            "title": "NIST AI RMF 把安全评测接入制度门禁，AlphaFold 2 攻克五十年蛋白质折叠难题",
            "paragraphs": [
                "技术指标只有嵌入组织权责闭环才能真正保护真实用户。2023 年 NIST AI RMF 1.0 确立了 Govern（贯穿治理）—Map（语境映射）—Measure（定量度量）—Manage（风险管控）四大核心功能，作为自愿采用的风险管理指南，指导组织结合自身情境确定风险容忍度（如搭配人工复核与置信度拒答），并与 ISO/IEC 42001 认证及强制法规形成互补。",
                "而在科学探索的另一端，当深度学习架构与物理几何先验深度融合时，AI 正在成为人类科学发现的新望远镜：2021 年 AlphaFold 2 凭借共享 48 个 Evoformer 块经过 4 次前向执行与 SE(3) 结构模块，在 CASP14 上达成 Cα 0.96 Å（次优 2.8 Å）与全原子 1.5 Å（次优 3.5 Å）的精度——以坚实的底座、严谨的评测与负责任的治理护航，这正是整个 AI 技术演化星海的最终落点。"
            ],
            "math_key": "infra_af2_evoformer",
            "turn_changed": "这一阶段解决了什么：把外部执行评测与内部机制分析接入组织风险管理指南，同时见证深度学习与物理几何先验在基础科学中的突破。",
            "turn_unsolved": "持续演进的前沿：底座效率、客观评测与人机共治仍将随前沿模型能力同步演进。",
            "audit_note": "【史实与边界审计】区分自愿指南（NIST AI RMF 1.0）与可认证标准/强制法规；强调 AlphaFold 2 需配合 pLDDT 置信度过滤且不替代湿实验验证。",
            "linked_nodes": [
                {"id": "gov_nist_rmf_2023", "name": "NIST AI 风险管理框架 (RMF 1.0)"},
                {"id": "app_alphafold2_2021", "name": "AlphaFold 2 蛋白质结构预测"}
            ]
        }
    ],
    "epilogue": {
        "title": "全站结语 · 九颗行星的技术全景回望（1943—2025）",
        "body": "从 1943 年 McCulloch-Pitts 阈值神经元出发，历经符号搜索（P1）、统计学习（P2）、深度学习架构（P3）、语言大模型（P4）、视觉听觉感知（P5）、多模态与生成世界（P6）、检索记忆与智能体（P7）及具身物理世界（P8），最后在本行星（P9）的数据、算力、评测与治理底座上收束：数据决定了模型能学到什么，算力与系统工程决定了规模上限，真实环境评测与机制可解释性负责检验真伪，而风险治理框架则划定安全负责任落地的边界。"
    }
}


def seed_infra_eval_gov_planet(db_path: Path):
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
            "UPDATE planets SET story_json = ? WHERE id = 'p9_infra_eval_gov'",
            (json.dumps(INFRA_EVAL_GOV_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 底座、评测与社会治理行星 (p9_infra_eval_gov) 灌库完成，共 {len(TECH_ENTITIES)} 个 V1.0 节点与 {len(RELATIONS)} 条演进关系。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    seed_infra_eval_gov_planet(args.db)
