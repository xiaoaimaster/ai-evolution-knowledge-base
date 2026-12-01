#!/usr/bin/env python3
"""
Seed Deep Learning & Neural Architectures Planet (p3_dl_arch, Domain 05):
Batch 1 — 6 representative V1.0 verified entities across 05.01–05.05:
1. algo_backprop_1986 (05.01): 反向传播与链式法则
2. arch_cnn_lenet_1998 (05.02): 卷积神经网络 (CNN / LeNet-5)
3. arch_resnet_2015 (05.02): 残差网络 (ResNet)
4. arch_lstm_1997 (05.03.02): 长短期记忆网络 (LSTM)
5. arch_transformer_2017 (05.04): Transformer 与缩放点积注意力
6. algo_vae_2013 (05.05): 变分自编码器 (VAE)
Plus 3-chapter DL_PLANET_STORY with 2 real interactive labs (dl_grad_flow_lab, dl_attn_scale_lab).
"""
import argparse
import json
import sqlite3
from pathlib import Path

LITERATURES = [
    ("lit_ioffe_2015_bn", "Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift", 2015, "2015-02", "05.01",
     "https://arxiv.org/abs/1502.03167",
     "Ioffe, S., & Szegedy, C. (2015). ICML 2015 (arXiv:1502.03167)."),
    ("lit_kingma_2015_adam", "Adam: A Method for Stochastic Optimization", 2015, "2014-12", "05.01",
     "https://arxiv.org/abs/1412.6980",
     "Kingma, D. P., & Ba, J. (2015). ICLR 2015 (arXiv:1412.6980)."),
    ("lit_elman_1990_rnn", "Finding Structure in Time", 1990, "1990-03", "05.03.01",
     "https://papers.baulab.info/papers/Elman-1990.pdf",
     "Elman, J. L. (1990). Cognitive Science, 14(2), 179–211."),
    ("lit_bahdanau_2015_attn", "Neural Machine Translation by Jointly Learning to Align and Translate", 2015, "2014-09", "05.03.03",
     "https://arxiv.org/abs/1409.0473",
     "Bahdanau, D., Cho, K., & Bengio, Y. (2015). ICLR 2015 (arXiv:1409.0473)."),
    ("lit_gu_2023_mamba", "Mamba: Linear-Time Sequence Modeling with Selective State Spaces", 2023, "2023-12", "05.03.04",
     "https://arxiv.org/abs/2312.00752",
     "Gu, A., & Dao, T. (2023). arXiv:2312.00752."),
    ("lit_goodfellow_2014_gan", "Generative Adversarial Nets", 2014, "2014-06", "05.05",
     "https://arxiv.org/pdf/1406.2661",
     "Goodfellow, I. J., et al. (2014). NIPS 2014 (arXiv:1406.2661)."),
    ("lit_ho_2020_ddpm", "Denoising Diffusion Probabilistic Models", 2020, "2020-06", "05.05",
     "https://arxiv.org/abs/2006.11239",
     "Ho, J., Jain, A., & Abbeel, P. (2020). NeurIPS 2020 (arXiv:2006.11239)."),
    ("lit_kaplan_2020_scaling", "Scaling Laws for Neural Language Models", 2020, "2020-01", "05.06.01",
     "https://arxiv.org/abs/2001.08361",
     "Kaplan, J., et al. (2020). arXiv:2001.08361."),
    ("lit_ouyang_2022_instruct", "Training language models to follow instructions with human feedback", 2022, "2022-03", "05.06.02",
     "https://arxiv.org/abs/2203.02155",
     "Ouyang, L., et al. (2022). NeurIPS 2022 (arXiv:2203.02155)."),
    ("lit_rafailov_2023_dpo", "Direct Preference Optimization: Your Language Model is Secretly a Reward Model", 2023, "2023-05", "05.06.03",
     "https://arxiv.org/abs/2305.18290",
     "Rafailov, R., et al. (2023). NeurIPS 2023 (arXiv:2305.18290)."),
    ("lit_snell_2024_ttc", "Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters", 2024, "2024-08", "05.06.04",
     "https://arxiv.org/abs/2408.03314",
     "Snell, C., Lee, J., Xu, K., & Kumar, A. (2024). arXiv:2408.03314."),
    ("lit_hoffmann_2022_chinchilla", "Training Compute-Optimal Large Language Models (Chinchilla)", 2022, "2022-03", "05.06.01",
     "https://arxiv.org/abs/2203.15556",
     "Hoffmann, J., et al. (2022). NeurIPS 2022 (arXiv:2203.15556)."),
    ("lit_hu_2021_lora", "LoRA: Low-Rank Adaptation of Large Language Models", 2021, "2021-06", "05.07",
     "https://arxiv.org/abs/2106.09685",
     "Hu, E. J., et al. (2021). ICLR 2022 (arXiv:2106.09685)."),
    ("lit_dettmers_2023_qlora", "QLoRA: Efficient Finetuning of Quantized LLMs", 2023, "2023-05", "05.07",
     "https://arxiv.org/abs/2305.14314",
     "Dettmers, T., et al. (2023). NeurIPS 2023 (arXiv:2305.14314)."),
    ("lit_rumelhart_1986_bp", "Learning representations by back-propagating errors", 1986, "1986-10", "05.01",
     "https://www.semanticscholar.org/paper/Learning-representations-by-back-propagating-errors-Rumelhart-Hinton/052b1d8ce63b07fec3de9dbb583772d860b7c769",
     "Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Nature, 323(6088), 533–536."),
    ("lit_lecun_1998_lenet", "Gradient-Based Learning Applied to Document Recognition", 1998, "1998-11", "05.02",
     "https://hal.science/hal-03926082/document",
     "LeCun, Y., Bottou, L., Bengio, Y., & Haffner, P. (1998). Proceedings of the IEEE, 86(11), 2278–2324."),
    ("lit_he_2016_resnet", "Deep Residual Learning for Image Recognition", 2016, "2015-12", "05.02",
     "https://arxiv.org/abs/1512.03385",
     "He, K., Zhang, X., Ren, S., & Sun, J. (2016). CVPR 2016 (arXiv:1512.03385)."),
    ("lit_hochreiter_1997_lstm", "Long Short-Term Memory", 1997, "1997-11", "05.03.02",
     "https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory",
     "Hochreiter, S., & Schmidhuber, J. (1997). Neural Computation, 9(8), 1735–1780."),
    ("lit_vaswani_2017_transformer", "Attention Is All You Need", 2017, "2017-06", "05.04",
     "https://arxiv.org/abs/1706.03762",
     "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). NIPS 2017."),
    ("lit_kingma_2014_vae", "Auto-Encoding Variational Bayes", 2014, "2013-12", "05.05",
     "https://arxiv.org/abs/1312.6114",
     "Kingma, D. P., & Welling, M. (2014). ICLR 2014 (arXiv:1312.6114)."),
    ("lit_rosenblatt_1958_perceptron", "The Perceptron: A Probabilistic Model for Information Storage and Organization in the Brain", 1958, "1958-11", "04.02",
     "https://doi.org/10.1037/h0042519",
     "Rosenblatt, F. (1958). The Perceptron: A Probabilistic Model for Information Storage and Organization in the Brain. Psychological Review, 65(6), 386–408."),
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
    # 0. 感知机 (05.01 / 04.02)
    _make_entity(
        "algo_perceptron_1958", "algorithm_method", "感知机与纠错权重学习律 (Perceptron)", ["Perceptron", "Rosenblatt Perceptron"],
        1958, "1958-11", "05.01",
        "1943 年 McCulloch-Pitts 阈值神经元连接权重必须靠人手工写死，无法从样本经验中自动调节；早期神经网络如何根据带标签训练样本自动修正连接权重以学会分类？",
        "为每个输入特征分配可调节实数权重 w_i 与偏置 b，计算加权和符号输出 ŷ = sign(wᵀx + b)；每当样本分类错误（y ≠ ŷ）时，按增量规则 w ← w + η(y − ŷ)x、b ← b + η(y − ŷ) 推动分界超平面向误分类样本一侧旋转平移，直至线性可分数据全部判对。",
        {
            "what_it_is": "它是人工神经网络与统计模式识别史上首个**能根据样本反馈自动调节权重的线性分类器**（1958 年由 Frank Rosenblatt 提出），也是现代多层神经网络与反向传播的直接历史源头。",
            "what_it_does": "输入带二分类标签的实数向量样本，通过反复扫描样本并在误分类处执行纠错权重更新，输出一条分离两类的线性决策边界（超平面）。",
            "block2": {
                "core_question": "当感知机对正类样本 x = [1.0, 2.0]（真值 y = +1）预测出错时，权重更新法则怎样移动分界直线？又为什么单条直线永远无法分开 XOR 异或四点？",
                "diagram": "dl_perceptron_xor",
                "formula_groups": [
                    {
                        "name": "公式组 1：感知机线性决策函数与误分类纠错更新规则",
                        "math_key": "dl_perceptron_rule",
                        "note": "若样本预测正确（y = ŷ），权重保持零改动；仅当预测错误时，按学习率 η 将输入向量按真实标签方向叠加到权重上。Novikoff (1962) 证明只要数据线性可分，该规则必在有限步内收敛。"
                    }
                ],
                "symbol_table": [
                    ["w, b", "输入特征权重向量与偏置阈值", "共同决定二维平面上的分类直线 w₁x₁ + w₂x₂ + b = 0"],
                    ["y ∈ {+1, −1}", "样本真实二分类标签", "监督反馈信号：预测一致时不更新，预测出错时触发修正"],
                    ["XOR 线性不可分", "异或逻辑四点：(0,0)−, (1,1)− vs (0,1)+, (1,0)+", "单层线性超平面无法同时把两对对角线同色点隔在两侧，迫使网络走向多层隐藏层"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：执行一步感知机误分类权重更新，并验证 XOR 线性不可分矛盾",
                    "given_data": [
                        "初始权重 w⁽⁰⁾ = [0.0, 0.0]，偏置 b⁽⁰⁾ = 0.0，学习率 η = 1.0（约定 z ≥ 0 判为 +1，z < 0 判为 −1）",
                        "样本 1：x⁽¹⁾ = [2.0, 1.0]，真实标签 y⁽¹⁾ = +1；样本 2：x⁽²⁾ = [−1.0, −1.0]，真实标签 y⁽²⁾ = −1"
                    ],
                    "steps": [
                        "第一步（检查样本 1 并触发更新）：z = 0×2.0 + 0×1.0 + 0 = 0（初始边界未分开样本，计为误分类或按 Novikoff y·(wᵀx+b) ≤ 0 触发更新）⇒ w⁽¹⁾ = [0, 0] + 1.0×(+1)×[2.0, 1.0] = [2.0, 1.0]，b⁽¹⁾ = +1.0。",
                        "第二步（检验样本 2 是否已正确分类）：代入新权重 z = 2.0×(−1.0) + 1.0×(−1.0) + 1.0 = −2.0 < 0 ⇒ 预测 ŷ = −1，与真值 y⁽²⁾ = −1 一致，无需更新，分界线 2x₁ + x₂ + 1 = 0 已成功分开两类。",
                        "第三步（反证 XOR 线性不可分）：设单层感知机满足 w₁x₁ + w₂x₂ + b > 0 判 +1、< 0 判 −1。对 (0,0) 得 b < 0；对 (1,1) 得 w₁ + w₂ + b < 0；对 (1,0) 得 w₁ + b > 0；对 (0,1) 得 w₂ + b > 0。将后两式相加得 w₁ + w₂ + 2b > 0，与前两式相加 w₁ + w₂ + 2b < 0 严格矛盾！"
                    ],
                    "verification": [
                        "代数不等式矛盾校验：无论怎么调整 w₁, w₂, b，单条直线绝对无法解决 XOR 问题，必须引入至少一层隐藏层（如先算 OR 与 NAND 再做 AND）。",
                        "历史主线衔接：正是单层感知机的这一限制直接引出了多层网络信用分配问题，并由 1986 年反向传播（Backpropagation）接棒求解。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【Novikoff 收敛定理（1962）】若训练集存在几何间隔 γ > 0 的线性可分超平面且样本范数 ||x|| ≤ R，感知机误分类更新次数严格不超过 (R / γ)² 步必然停机；但若数据线性不可分（含噪声重叠或 XOR 结构），感知机权重将无限震荡永不收敛。",
                    "engineering_rule": "【工程经验】现代工程中不再单独使用阶跃激活的原始感知机，而是作为多层感知机（MLP）与深度神经网络的基本神经元单元，改用可微连续激活（ReLU/GELU）配合交叉熵损失与梯度下降。",
                    "measured_bound": "【历史实验口径（Rosenblatt, 1958, Psychological Review 65(6)）】1958 年 Rosenblatt 在 IBM 704 计算机仿真及随后的 Mark I 感知机硬件（400 个光电管阵列 + 电动电位器权重）上验证了简单几何图形（如左右侧方块/字母）的自动分类学习，同时在 1969 年 Minsky & Papert《Perceptrons》中被严格指出单层架构的谓词计算局限。"
                },
                "control_intro": "影响感知机收敛速度与泛化边界的两个核心因素：",
                "control_table": [
                    ["数据线性可分性与间隔 γ", "收敛性决定因子", "两类样本间最大可分几何间隔", "间隔 γ 越大 → 收敛步数上界 (R/γ)² 越小", "线性不可分（如 XOR）→ 权重来回震荡永不停机"],
                    ["学习率 η 与特征中心化", "边界波动幅度", "每次误分类叠加样本向量的步长比例", "特征未中心化且偏置初值不合理 → 边界在原点附近剧烈摆动", "特征零均值缩放 + 偏置项协同更新 → 收敛更平稳"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：在含噪声或非线性交错数据上跑原始感知机不设最大轮数上限",
                        "wrong": "对真实带重叠标签的数据直接运行 `while has_error:` 循环。",
                        "consequence": "数据线性不可分，程序陷入死循环永远无法退出。",
                        "fix": "设置最大迭代轮数（max_epochs），或改用带软间隔的 SVM / 逻辑回归 / 多层神经网络。"
                    },
                    {
                        "title": "翻车坑 ②：忘记更新偏置项 b，强迫所有分类直线必须穿过坐标原点",
                        "wrong": "只更新权重向量 w 而不把常数 1 增广进输入向量。",
                        "consequence": "分类超平面被死死钉在原点 (0,0)，连最简单的单维阈值分类（x > 2）都学不出来。",
                        "fix": "始终增广常数偏置维度 x₀ = 1，同步更新偏置 b。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：Rosenblatt（1958，Psychological Review 65(6), 386–408）《The Perceptron》",
                        "dataset_task": "【① 研究问题与对象】研究在缺乏先验精确逻辑布线的情况下，类脑概率连接网络如何通过样本强化/纠错规则自发形成模式识别能力（原文在 IBM 704 上测试左右半场图形区分）。",
                        "baseline": "【② 比较基线】对比 1943 年 McCulloch-Pitts 固定逻辑权重网络（无学习能力）与纯随机猜测。",
                        "result": "【③ 核心成果】证明了增量纠错权重调整可使线性阈值单元自动学会线性可分图形分类（随后 1962 年 Novikoff 给出有限步收敛证明，1969 年 Minsky & Papert 剖析单层 XOR 与连通性局限）。",
                        "env": "【④ 文献形式】1958 年发表于 Psychological Review 的奠基性论文（催生 Mark I 感知机硬件与后续整个连接主义学派）。",
                        "limitation": "【⑤ 口径局限】单层线性阈值架构只能划分单一超平面，无法表达异或（XOR）等非线性组合特征，必须引入隐藏层与反向传播。"
                    }
                ]
            }
        },
        "单层线性阈值架构只能划分单一超平面，无法解决 XOR 等线性不可分问题，且在非可分含噪数据上会无限震荡不收敛。",
        "historical", 1, 1, [("04.02", "线性分类器与早期连接主义起点")],
        [
            ("D3_learning_reasoning_planning", "primary", "training", "1943 年 McCulloch-Pitts 必须手工写死权重的固定逻辑神经元", "引入可调实数权重与误分类增量纠错学习规则", "首次使人工神经网络具备从带标签样本中自动学习判别边界的能力。")
        ],
        [("algorithm", "1958 年 Rosenblatt 提出感知机引发第一波神经网络热潮，其单层 XOR 局限则直接催生了多层网络与反向传播。")],
        "lit_rosenblatt_1958_perceptron"
    ),

    # 1. 反向传播 (05.01)
    _make_entity(
        "algo_backprop_1986", "algorithm_method", "反向传播与链式法则 (Backpropagation)", ["Backpropagation", "BP"],
        1986, "1986-10", "05.01",
        "多层神经网络（MLP）虽然理论上能拟合任意非线性函数，但中间隐藏层没有现成标签，传统感知机规则不知道该如何把输出端误差准确分摊给前面每一层权重。",
        "沿计算图从输出损失出发，利用微积分链式法则逐层向后传递局部梯度（δ），以单次前向+单次反向的线性时间复杂度同时算出全部参数的精确偏导数并执行梯度下降。",
        {
            "what_it_is": "它是训练一切深度神经网络的**通用梯度计算引擎**（1986 年由 Rumelhart、Hinton 与 Williams 系统推广），让多层隐藏层首次能够自动学出有用的内部特征表示。",
            "what_it_does": "输入网络前向计算图、训练样本与损失函数，先前向算出预测值与误差，再沿计算图反向逐层乘以局部导数，输出每一层权重与偏置的梯度以供优化器更新。",
            "block2": {
                "core_question": "当一个 2 层 ReLU 网络输出预测偏低时，反向传播怎样通过链式法则把末端误差精确拆解并传回给第一层权重 w₁？",
                "diagram": "dl_backprop_chain",
                "formula_groups": [
                    {
                        "name": "公式组 1：链式法则反向梯度传播与梯度下降更新",
                        "math_key": "dl_bp_chain",
                        "note": "先算损失对输出层的误差信号 ∂L/∂ŷ，再依次乘以当前节点局部导数向后传递，最后按学习率 η 沿负梯度方向更新每个权重。"
                    }
                ],
                "symbol_table": [
                    ["L = ½(y − ŷ)²", "均方误差损失函数", "衡量预测值 ŷ 与真实标签 y 的差距（系数 ½ 方便求导消去 2）"],
                    ["δ_j = ∂L / ∂z_j", "第 j 层激活前节点的误差敏感度", "反向传播时每层只需算一次并继续往前传的核心中间量"],
                    ["η (学习率)", "梯度下降更新步长", "控制每次按负梯度方向修正权重的幅度"]
                ],
                "worked_problem": {
                    "problem_title": "完整计算题：在 2 层 ReLU 微型网络上执行一次前向传播、反向传播与权重更新",
                    "given_data": [
                        "输入 x = 2.0，真实标签 y = 1.0，学习率 η = 0.5",
                        "网络结构：h = ReLU(w₁·x)，ŷ = w₂·h，损失 L = ½(y − ŷ)²",
                        "当前初始权重：w₁ = 0.5，w₂ = 0.4"
                    ],
                    "steps": [
                        "第一步（前向传播算预测与损失）：z₁ = 0.5 × 2.0 = 1.0 > 0 ⇒ h = ReLU(1.0) = 1.0；ŷ = 0.4 × 1.0 = 0.4；损失 L = ½(1.0 − 0.4)² = 0.18。",
                        "第二步（反向传播沿链式法则算梯度）：输出误差 ∂L/∂ŷ = ŷ − y = 0.4 − 1.0 = −0.6；传给第二层权重 ∂L/∂w₂ = (∂L/∂ŷ)·h = −0.6 × 1.0 = −0.6；继续回传到隐藏层 ∂L/∂h = (∂L/∂ŷ)·w₂ = −0.6 × 0.4 = −0.24；因 z₁ > 0 故 ReLU'(1.0) = 1，得第一层梯度 ∂L/∂w₁ = (−0.24) × 1 × 2.0 = −0.48。",
                        "第三步（梯度下降更新权重）：w₂' = 0.4 − 0.5 × (−0.6) = 0.70；w₁' = 0.5 − 0.5 × (−0.48) = 0.74。"
                    ],
                    "verification": [
                        "单步下降校验：用新权重重新前向计算，z₁' = 0.74 × 2.0 = 1.48，ŷ' = 0.70 × 1.48 = 1.036，新损失 L' = ½(1.0 − 1.036)² = 0.000648 ≪ 0.18，误差单步大幅收敛。",
                        "印证第一块核心思想：无论网络多深，只需把上游传来的误差敏感度乘以本地导数，就能复用中间结果一次算出所有层梯度。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【计算复杂度】反向模式自动微分（Reverse-mode AD）计算全部 N 个参数偏导数的时间开销仅与一次前向传播同阶（约 2–3× 前向计算量），彻底优于有限差分逐参数扰动所需的 O(N) 次前向传播。",
                    "engineering_rule": "【工程经验】适合所有可微连续参数化计算图（MLP、CNN、RNN、Transformer）；但必须配合恰当的激活函数（ReLU/GELU 替代饱和 Sigmoid）、权重初始化与残差连接，否则深层连乘极易触发梯度消失或梯度爆炸。",
                    "measured_bound": "【历史实验口径（Rumelhart, Hinton & Williams, 1986, Nature 323）】原文在对称性检测、奇偶校验、二进制加法与家族关系图谱（24 人亲属关系三元组）等非线形任务上验证了 BP 能自发在隐藏层学出有语义的分布式内部表征。"
                },
                "control_intro": "在实际使用反向传播训练神经网络时，决定梯度能否稳定传到底层的两个核心控制因子是：",
                "control_table": [
                    ["激活函数选择 (Sigmoid vs ReLU)", "局部导数衰减系数", "控制每经过一层反向连乘的导数大小", "Sigmoid 最大导数仅 0.25 → 连乘 10 层缩水至 10⁻⁶ 级（梯度消失）", "ReLU 正区间导数恒为 1 → 有效缓解深层消失，但负区可能“神经元死亡”"],
                    ["学习率 η 与梯度裁剪", "参数更新步长控制", "决定沿负梯度走多远及单步最大允许梯度范数", "η 过大或未裁剪 → 在陡峭峡谷处震荡甚至数值 NaN 爆炸", "配合 Warmup 与梯度范数裁剪 → 保障深层序列/大模型初期训练平稳"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：深层网络全用 Sigmoid 激活导致“底层权重完全学不动”",
                        "wrong": "在 10 层以上的全连接或循环网络中，每一层都用传统 Sigmoid 作为激活函数。",
                        "consequence": "Sigmoid 导数最大值只有 0.25，一旦输入略大或略小导数趋近 0，反向传播连乘几层后梯度指数衰减到几乎为零。",
                        "fix": "隐藏层改用 ReLU / GELU / SiLU 等非饱和激活函数，并配合批归一化（BatchNorm/LayerNorm）与残差连接。"
                    },
                    {
                        "title": "翻车坑 ②：忘记清零历史梯度或错误使用不可微算子截断计算图",
                        "wrong": "在训练循环中忘记清空上一步累积的 `.grad`，或者在核心路径上直接用 `argmax` / 硬阈值阶跃函数却未加直通估计器（STE）。",
                        "consequence": "前者导致梯度方向被历史批次污染越滚越大；后者导致不可微节点处梯度恒为 0，上游参数彻底停止更新。",
                        "fix": "每步迭代显式清零梯度；对离散采样/量化操作使用 Softmax 软松弛、重参数化技巧或 STE。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：Rumelhart, Hinton & Williams（1986，Nature 323, 533–536）《Learning representations by back-propagating errors》",
                        "dataset_task": "【① 研究问题与任务】解决多层神经网络隐藏层信用分配（Credit Assignment）难题；原文测试了镜像对称判定、奇偶校验（Parity）、编码器问题、二进制加法以及 24 个成员的英意两大家族亲属关系推理任务。",
                        "baseline": "【② 比较基线】对比只能训练单层线性可分界面的早期感知机学习律（无法解决 XOR/奇偶校验）与手工编码局部符号表征。",
                        "result": "【③ 核心成果】证明了通过误差反向传播，隐藏层单元无需人工指定角色即可自发学出有解释性的分布式特征（如在家族树任务中自动编码国籍、辈分与分支）。",
                        "env": "【④ 文献形式】1986 年发表于 Nature 的短篇开创性论文（含数学推导与小规模概念验证实验）。",
                        "limitation": "【⑤ 口径局限】受限于 1980 年代算力与 Sigmoid 梯度消失，当年 BP 在超深层网络与大规模真实图像/语音上训练极慢，直到 2006–2012 年 GPU 算力、ReLU 与大规模数据集到来才全面爆发。"
                    }
                ]
            }
        },
        "纯反向连乘在深层非线性网络中容易遭遇梯度消失/爆炸，且必须依赖全局同步前向-反向内存缓存激活值。",
        "production", 1, 1, [("04.01", "梯度优化算法底座")],
        [
            ("D3_learning_reasoning_planning", "primary", "training", "仅能更新单层输出权重的感知机法则", "沿计算图链式法则反向逐层传递误差梯度并同步更新全部隐藏层", "首次让任意深度的可微神经网络具备端到端自动特征学习能力。")
        ],
        [("algorithm", "从 1970s 自动微分（Linnainmaa）与 Werbos (1974) 到 1986 年 Rumelhart 等人的推广，BP 成为现代深度学习的通用引擎。")],
        "lit_rumelhart_1986_bp"
    ),

    # 2. CNN / LeNet-5 (05.02)
    _make_entity(
        "arch_cnn_lenet_1998", "model_architecture", "卷积神经网络 (CNN / LeNet-5)", ["CNN", "LeNet-5"],
        1998, "1998-11", "05.02",
        "把整张图像拉平喂进全连接多层感知机（MLP），参数量会随像素数平方暴增、极易过拟合，而且图像哪怕整体平移 1 个像素就会导致特征完全错位。",
        "在网络结构中显式嵌入三大空间归纳偏置：局部感受野（只看小邻域）、卷积核权重共享（同一检测器扫遍全图）和空间下采样/池化（压缩尺寸并容忍微小位移）。",
        {
            "what_it_is": "它是专门针对二维网格数据（图像）设计的**空间归纳偏置神经网络架构**（1998 年由 LeCun 等人在 LeNet-5 中定型），靠“局部连接 + 权重共享”把视觉参数量压缩几个数量级。",
            "what_it_does": "输入原始二维图像像素矩阵，通过多层滑动卷积核提取从边缘、笔画到局部部件的层级特征图并经下采样汇聚，输出紧凑的高层视觉表征或分类概率。",
            "block2": {
                "core_question": "面对一张 32×32 的手写数字图像，LeNet-5 第一层（C1：6 个 5×5 卷积核）怎样算出 28×28×6 的特征图，又为什么只用了 156 个参数就替代了全连接层的数百万参数？",
                "diagram": "dl_cnn_conv_share",
                "formula_groups": [
                    {
                        "name": "公式组 1：二维卷积输出尺寸与参数共享量公式",
                        "math_key": "dl_cnn_size",
                        "note": "卷积核在有效区域内滑动，输出尺寸由输入边长 H、核大小 K、填充 P 和步长 S 共同决定；而每张输出特征图整张共用同一组 K×K 权重与 1 个偏置。"
                    }
                ],
                "symbol_table": [
                    ["H, K, P, S", "输入边长、卷积核大小、边缘填充、滑动步长", "决定特征图空间分辨率缩放与感受野覆盖范围"],
                    ["C_in, C_out", "输入通道数与输出特征图（卷积核）数量", "一个卷积核只负责在全图扫描提取一种局部模式（如竖线或斜角）"],
                    ["Params_conv", "卷积层可训练参数总量", "等于 C_out × (K×K×C_in + 1)，与输入图像长宽 H×W 完全无关！"]
                ],
                "worked_problem": {
                    "problem_title": "完整计算题：计算 LeNet-5 第一层 C1 的输出特征图尺寸、参数量，并与等价全连接层对比",
                    "given_data": [
                        "输入灰度图像尺寸：H = W = 32，输入通道 C_in = 1（总输入像素 32 × 32 = 1,024）",
                        "LeNet-5 C1 卷积层配置：核大小 K = 5，无填充 P = 0，步长 S = 1，输出特征图数 C_out = 6"
                    ],
                    "steps": [
                        "第一步（计算输出特征图空间尺寸）：代入公式 H_out = ⌊(32 − 5 + 2×0) / 1⌋ + 1 = 27 + 1 = 28。因此 C1 输出张量尺寸为 28 × 28 × 6（共 4,704 个输出神经元）。",
                        "第二步（计算卷积层权重共享后的参数量）：每个 5×5 卷积核有 5 × 5 × 1 = 25 个权重外加 1 个偏置，共 26 个参数；6 个独立卷积核合计 Params_conv = 6 × 26 = 156 个参数。",
                        "第三步（与同等输出规模的全连接层对比）：若把 1,024 个输入像素全连接到 4,704 个输出神经元，需要参数 1,024 × 4,704 + 4,704 = 4,821,600 个——全连接参数量是 C1 卷积层的 4,821,600 / 156 ≈ 30,908 倍！"
                    ],
                    "verification": [
                        "原文数值对齐校验：156 个可训练参数与 LeCun et al. (1998) 第 II 节对 LeNet-5 C1 层“156 trainable parameters”的记载完全一致。",
                        "印证第一块核心思想：正是因为卷积核参数量与图像分辨率 H×W 解耦，CNN 才能用极少样本学出平移等变的通用局部视觉检测器。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【归纳偏置性质】标准卷积天生具备平移等变性（Translation Equivariance：输入图像平移，输出特征图跟着同步平移），配合池化/下采样获得局部近似平移不变性；但对大角度旋转与尺度剧烈缩放并不天然不变。",
                    "engineering_rule": "【工程经验】适合具备强局部空间相关性与平移对称性的网格信号（2D 图像、1D 时序/音频、3D 体素）；在百万级图像分类与移动端边缘视觉推理上依然高效，而在需要建模全局长距离跨区域语义关联时常需深层堆叠或结合自注意力（ViT/ConvNeXt）。",
                    "measured_bound": "【历史实测口径（LeCun et al., 1998, Proc. IEEE 86(11)）】在 MNIST 手写数字基准（60,000 训练 / 10,000 测试）上，LeNet-5 在无形变增强下达到 0.95% 测试错误率，加入仿射/弹性形变增强后降至 0.8%（同一系统并被 NCR 商用部署用于全美银行支票识别）。"
                },
                "control_intro": "在设计卷积神经网络时，直接决定特征覆盖范围与计算成本的核心超参数是：",
                "control_table": [
                    ["卷积核大小 K 与堆叠层数", "有效感受野与参数效率", "用小核多层堆叠还是单个大核", "两层 3×3 串联等效 5×5 感受野，但参数从 25 降至 18 且多一次非线性", "单层过大卷积核（如 11×11）→ 参数与计算量平方膨胀"],
                    ["步长 S 与下采样频率", "空间分辨率与平移容错", "特征图宽高每隔几层减半一次", "过早激进下采样 → 丢失小目标与精细边缘定位信息", "始终不下采样 → 高分辨率特征图显存占用极高、感受野扩张慢"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：误以为“卷积核天生对任意旋转、缩放和大幅形变都有不变性”",
                        "wrong": "只用正立清晰图标训练 CNN 分类器，上线后直接面对倒置、斜拍或远近尺寸差 5 倍的现场照片。",
                        "consequence": "普通卷积只对“平移”等变，既不能旋转不变也不能大幅尺度不变，遇到大幅旋转或尺度变化准确率会断崖下跌。",
                        "fix": "训练期引入随机旋转/缩放/裁剪等数据增强，或在特征金字塔（FPN）与多尺度架构上提取跨尺度特征。"
                    },
                    {
                        "title": "翻车坑 ②：忽略“小卷积浅层感受野受限”，指望 2 层 3×3 CNN 看懂全局结构",
                        "wrong": "用很浅的 2–3 层小核卷积网络去判断图像左右两端物体是否成对呼应。",
                        "consequence": "两层 3×3 卷积的理论感受野只有 5×5 像素，网络根本无法把相距 100 像素的两个区域放到一起做关系比较。",
                        "fix": "加深网络并配合下采样扩大感受野，或在高层特征图上引入全局池化 / 自注意力模块。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：LeCun, Bottou, Bengio & Haffner（1998，Proc. IEEE 86(11), 2278–2324）",
                        "dataset_task": "【① 数据集与任务（原文第 II–V 节）】在 MNIST 手写数字基准（60k 训练 / 10k 测试，32×32 归一化输入）以及多字符切分-识别联合银行支票读取任务上评测梯度训练的图变换网络（GTN）。",
                        "baseline": "【② 比较基线】对比全连接多层感知机、线性分类器、最近邻（k-NN）、切线距离以及支持向量机（SVM）。",
                        "result": "【③ 结果与指标（原文第 IV-B 节）】LeNet-5 在标准 MNIST 上取得 0.95% 错误率，加入畸变训练后降至 0.8%（Boosted LeNet-4 为 0.7%）；且整个基于 LeNet-5 的支票识别系统在 NCR 银行商业系统中每月处理数百万张支票。",
                        "env": "【④ 实验与部署背景】1998 年发表于 Proceedings of the IEEE；结合端到端反向传播训练与工程级文档识别流水线。",
                        "limitation": "【⑤ 口径局限】1998 年受限于当时 CPU 算力与样本规模，网络仅 7 层、输入仅 32×32 灰度图；直到 2012 年 AlexNet 在 GPU 上用 ReLU + Dropout 扩展到百万级 224×224 彩色 ImageNet 图像，CNN 才真正引爆计算机视觉革命。"
                    }
                ]
            }
        },
        "浅层卷积的局部感受野难以直接建立长距离全局关联，且传统卷积核对大幅旋转与尺度变化缺乏天然不变性。",
        "production", 1, 1, [("09.01", "计算机视觉基础主干")],
        [
            ("D1_representation_architecture", "primary", "both", "拉平像素的全连接稠密连接层", "局部感受野 + 卷积核权重共享 + 空间下采样", "把视觉参数量从数百万压到百量级并显式编码二维平移等变先验。")
        ],
        [("algorithm", "受 Hubel & Wiesel 猫视觉皮层简单/复杂细胞感受野启发，由 LeCun 从 1989 年邮政编码识别一路演进定型为 LeNet-5。")],
        "lit_lecun_1998_lenet"
    ),

    # 3. ResNet (05.02)
    _make_entity(
        "arch_resnet_2015", "model_architecture", "残差网络 (ResNet)", ["ResNet", "Skip Connection"],
        2016, "2015-12", "05.02",
        "当卷积网络堆到 20–56 层以上时，即使加上了 BatchNorm 抑制梯度消失，更深网络的训练误差反而比浅层更高（网络退化问题 Degradation）——深层网络连“恒等映射（原样传递）”都学不好。",
        "把每层块的目标从直接拟合 H(x) 改写为拟合残差 F(x) = H(x) − x，并通过无参数的恒等跳跃连接（Identity Skip Connection）直接输出 y = F(x) + x，打通贯穿上百层的前向信号与反向梯度高速公路。",
        {
            "what_it_is": "它是打破深度学习“深度天花板”的**核心残差连接架构**（2015 年底提出，CVPR 2016 最佳论文），把网络从几十层一举推进到上百乃至上千层，且成为此后 Transformer 等一切超深架构的标配积木。",
            "what_it_does": "在每个计算块外部并联一条直接把输入 x 加到输出上的捷径（y = F(x) + x），在反向传播中提供一条额外的恒等梯度路径（局部导数含常数项 `1`），通常显著改善深层网络优化，但不保证梯度恒定，也不单独解决所有训练问题。",
            "block2": {
                "core_question": "为什么仅仅多加了一条不带任何权重的 `+ x` 恒等捷径，就能提供额外的梯度路径、显著缓解深层网络的反向梯度衰减？",
                "diagram": "dl_resnet_skip",
                "formula_groups": [
                    {
                        "name": "公式组 1：残差块前向映射与反向梯度加法高速公路",
                        "math_key": "dl_resnet_grad",
                        "note": "链式求导时，输出 y 对输入 x 的导数多出了恒等支路贡献的常数项 `1`。即使主分支 F'(x) 很微弱，梯度也不会被连乘归零。"
                    }
                ],
                "symbol_table": [
                    ["F(x) = H(x) − x", "残差分支需要学习的微调增量", "如果某层其实不需要改变特征，只需把权重推向 0（学 F(x)=0 远比学恒等矩阵简单）"],
                    ["x (恒等捷径)", "绕过非线性层的无参数直连通道", "前向直接把底层特征无损送到高层，反向直接把高层梯度无损送回底层"],
                    ["1 + F'(x)", "单个残差块的雅可比导数因子", "多出常数 `1` 后，深层梯度变成“主干恒等直通 + 各层微调之和”"]
                ],
                "worked_problem": {
                    "problem_title": "完整对比推演：在 10 层串联网络上比较“普通直连”与“残差捷径”的反向梯度留存比例",
                    "given_data": [
                        "设网络共 L = 10 层，每层非线性变换的局部导数均为 F'(x) = −0.25",
                        "假设最顶层传下来的损失梯度为 ∂L/∂y₁₀ = 1.0"
                    ],
                    "steps": [
                        "第一步（计算普通无捷径网络传到底层的梯度）：每层只能通过乘法传递 ∂y_l/∂y_{l-1} = F'(x) = −0.25，连乘 10 层后梯度缩小为 (−0.25)¹⁰ = 1 / 1,048,576 ≈ 9.54 × 10⁻⁷（几乎完全归零！）。",
                        "第二步（计算带残差捷径 y = F(x) + x 的单层导数）：每层导数变为 ∂y_l/∂x_{l-1} = 1 + F'(x) = 1 + (−0.25) = 0.75。",
                        "第三步（计算 10 层残差网络传到底层的梯度并对比）：连乘 10 层后，残差网络梯度为 (0.75)¹⁰ ≈ 0.0563（仍在衰减，但比无捷径网络的 9.54 × 10⁻⁷ 显著缓和，高出约 59,000 倍！）。"
                    ],
                    "verification": [
                        "边界条件校验：若某冗余层恰好 F'(x) = 0，普通网络梯度归 0 而残差网络保留 1.0；但若 F'(x) = −1，单块导数 1 + F'(x) 仍可为 0，正导数连续累积也可能放大梯度，因此恒等捷径并不保证梯度恒定不变。",
                        "印证第一块核心思想：残差连接提供额外的恒等梯度路径，通常显著改善深层网络优化，但仍需配合归一化与合适初始化。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【优化机理（He et al., 2016a/2016b）】残差网络并非单纯解决梯度消失（BatchNorm 后的普通网络依然会退化），而是改善了损失函数地形平滑度与恒等映射初始化先验，使优化器更容易学出对冗余层的“零增量”抑制；Veit et al. (2016) 进一步指出残差网络在行为上等价于大量不同深度浅层子路径的隐式集成。",
                    "engineering_rule": "【工程经验】凡是需要堆叠超过 6–8 层的现代深度网络（ResNet、DenseNet、Transformer、Diffusion U-Net 等），残差跳跃连接几乎都是不可替代的默认结构件；注意维度变换（步长=2 下采样或通道翻倍）时捷径分支需加 1×1 投影对齐维度。",
                    "measured_bound": "【经典实测口径（He et al., 2016, CVPR 表 3–5）】在 ImageNet-1k 上，加入残差连接使 34 层反超 18 层；ResNet-152 分列如下：① 表 3 验证集 10-crop 测试配置：top-5 错误率 5.71%；② 表 4 验证集另一单模型评测配置（multi-scale/dense）：top-5 错误率 4.49%；③ 表 5 独立测试集（6 模型集成）：top-5 错误率 3.57%（夺得 ILSVRC 2015 冠军）；另在 CIFAR-10 上训练了 110 层乃至 1,202 层网络。"
                },
                "control_intro": "在实际工程中搭建残差模块（Residual Block）时，以下两个设计细节直接影响训练稳定性：",
                "control_table": [
                    ["归一化与激活位置 (Post-LN/Norm vs Pre-act)", "恒等通路纯净度", "加法之后做激活还是放在残差分支内部", "原始 Post-ReLU (y = ReLU(F(x)+x)) 在极深时仍会轻微阻断恒等信号", "Pre-activation（BN-ReLU-Conv 放在 F(x) 内）让主干捷径彻底无任何非线性阻挡，1000 层更稳"],
                    ["瓶颈结构 (Bottleneck 1×1-3×3-1×1)", "深层计算量控制", "先用 1×1 降维通道、3×3 空间卷积、再用 1×1 升维", "大幅压低 50/101/152 层网络的 FLOPs，使得 152 层 ResNet 计算量仍低于 16 层 VGG", "极窄通道过度压缩信息时需注意保留足够瓶颈宽度"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：在恒等跳跃支路上滥用激活函数或过多权重变换，堵死高速公路",
                        "wrong": "把跳跃支路也加上多层卷积或 Sigmoid/Tanh 门控衰减，或者误把特征图直接覆盖而不是相加。",
                        "consequence": "破坏了“无阻挡常数项 `1`”的直通特性，深层网络重新出现优化退化。",
                        "fix": "仅在特征图尺寸或通道数变化处使用最小必要的 1×1 线性投影，其余所有同维层保持纯恒等相加（Pre-norm / Pre-activation 更佳）。"
                    },
                    {
                        "title": "翻车坑 ②：误以为加了残差连接就不需要学习率预热或归一化",
                        "wrong": "在 100+ 层残差网络上不加 BatchNorm/LayerNorm 直接用大学习率训练。",
                        "consequence": "随着残差分支层层累加，深层激活方差会按 √L 线性增长，导致前向数值饱和与梯度爆炸。",
                        "fix": "配合归一化层（BN/LN），或在无归一化设置下对残差分支末层做零初始化 / 缩放（如 Fixup / LayerScale）。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：He, Zhang, Ren & Sun（2016，CVPR / arXiv:1512.03385）《Deep Residual Learning for Image Recognition》",
                        "dataset_task": "【① 数据集与任务（原文第 4 节）】在 ImageNet 1000 类图像分类（128 万训练图 / 5 万验证图 / 10 万测试图）、CIFAR-10（10 类）以及 MS COCO 目标检测/分割任务上验证深层残差学习。",
                        "baseline": "【② 比较基线】严格控制与 VGG/Plain 网络相同的层数与参数量对比：18 层 vs 34 层普通卷积网络（Plain-18/34）以及 VGG-16、GoogLeNet。",
                        "result": "【③ 结果与指标（原文表 2–5）】① Plain-34 错误率高于 Plain-18，而 ResNet-34 相比 ResNet-18 显著下降；② ResNet-152 在验证集 10-crop 配置下 top-5 错误率 5.71%（表 3），另一验证集评测配置下为 4.49%（表 4），6 模型集成在独立测试集达 3.57%（表 5）获 ILSVRC 2015 第一名，并带动 COCO 检测相对提升 28%。",
                        "env": "【④ 实验环境】多 GPU 分布式 SGD（动量 0.9，batch size 256，标准 BatchNorm + 尺度/颜色增强）。",
                        "limitation": "【⑤ 口径局限】1,202 层极限实验在 CIFAR-10 上虽可成功优化但因参数过剩出现轻微过拟合（测试集略逊于 110 层）；后续 WideResNet、ResNeXt 与 Vision Transformer 进一步优化了宽度与全局交互。"
                    }
                ]
            }
        },
        "每层残差分支叠加后若缺乏归一化易导致激活方差随深度累积膨胀，且标准卷积残差块仍受局部感受野限制。",
        "production", 1, 1, [("05.01", "深度网络优化退化破解"), ("09.01", "视觉骨干网络核心组件")],
        [
            ("D1_representation_architecture", "primary", "both", "纯串联单路径前馈层 y = H(x)", "恒等跳跃连接 + 残差增量拟合 y = F(x) + x", "打通贯穿百层的无衰减梯度直通路径，彻底破解深度退化难题。")
        ],
        [("algorithm", "微软亚洲研究院何恺明团队于 2015 年提出，使深度网络突破百层壁垒，成为后续所有大模型架构的通用残差骨架。")],
        "lit_he_2016_resnet"
    ),

    # 4. LSTM (05.03.02)
    _make_entity(
        "arch_lstm_1997", "model_architecture", "长短期记忆网络 (LSTM)", ["LSTM", "Long Short-Term Memory"],
        1997, "1997-11", "05.03.02",
        "标准循环神经网络（RNN）按时间步重复乘以同一个权重矩阵并通过 tanh 压缩，误差在随时间反向传播（BPTT）十几步后就会指数级消失或爆炸，根本记不住句子开头的远距离主语。",
        "在隐藏状态之外单独开辟一条以加法线性更新的细胞状态高速公路（Constant Error Carousel, CEC），并由三个可学习门控（遗忘门 f、输入门 i、输出门 o）按需动态决定保留旧记忆、写入新信息与对外输出。",
        {
            "what_it_is": "它是深度学习兴起前夜解决序列长程依赖的**里程碑门控循环架构**（1997 年由 Hochreiter & Schmidhuber 提出），在 Transformer 诞生前统治了机器翻译、语音识别与时间序列预测近二十年。",
            "what_it_does": "在每个时间步 t 接收当前输入 x_t、上一刻隐藏态 h_{t-1} 和细胞态 c_{t-1}，经遗忘门和输入门执行加法更新内部长期记忆 c_t，再经输出门筛选生成对外隐藏状态 h_t。",
            "block2": {
                "core_question": "（说明：本例演示后来普及的带遗忘门 LSTM；1997 原版结构尚无显式遗忘门，由 Gers 等人于 1999 年加入。）当序列经过多个时间步后，细胞状态加法通道怎样在局部缓解普通 RNN 式的连乘梯度衰减？",
                "diagram": "dl_lstm_cell",
                "formula_groups": [
                    {
                        "name": "公式组 1：LSTM 细胞状态加法更新与输出映射",
                        "math_key": "dl_lstm_update",
                        "note": "核心奥秘在于 c_t 对 c_{t-1} 是逐元素加法（仅乘以遗忘门系数 f_t ∈ (0,1)），没有非线性激活压缩也没有矩阵连乘，从而形成时间维度上的恒定误差旋转木马（CEC）。"
                    }
                ],
                "symbol_table": [
                    ["c_t (细胞状态)", "贯穿时间步的内部长期记忆传送带", "以加法线性传递信息，类似时间轴上的“残差连接”"],
                    ["f_t ∈ (0, 1) (遗忘门)", "控制保留多少上一时刻长期记忆 c_{t-1}", "f_t ≈ 1 时完整保留旧记忆且梯度几乎无损回传；f_t ≈ 0 时彻底清零重置"],
                    ["i_t, o_t (输入/输出门)", "分别控制写入多少新候选信息 c̃_t、对外暴露多少记忆", "把“内部存什么”与“此刻往外说多少”解耦"]
                ],
                "worked_problem": {
                    "problem_title": "完整状态更新推演（带遗忘门现代版）：计算单步细胞态 c_t、输出 h_t 及细胞态直接支路局部导数",
                    "given_data": [
                        "上一时刻细胞长期记忆：c_{t-1} = 2.0；当前新候选信息：c̃_t = 1.0",
                        "本步三个门控输出值（已由 Sigmoid 算出）：遗忘门 f_t = 0.9，输入门 i_t = 0.2，输出门 o_t = 0.5"
                    ],
                    "steps": [
                        "第一步（执行细胞状态线性加法更新）：c_t = f_t · c_{t-1} + i_t · c̃_t = 0.9 × 2.0 + 0.2 × 1.0 = 1.8 + 0.2 = 2.0。",
                        "第二步（计算当前对外隐藏状态 h_t）：先对细胞态做非线性压缩 tanh(2.0) ≈ 0.9640，再经输出门筛选得 h_t = o_t · tanh(c_t) = 0.5 × 0.9640 = 0.4820。",
                        "第三步（检验细胞态直接支路局部导数）：将门控值 f_t 视为给定时，仅沿细胞态直接支路求偏导得 ∂c_t / ∂c_{t-1} = f_t = 0.9（注意：这只是固定门值下沿直接支路的局部导数，不能代替穿过全部门控与隐藏态的完整循环系统总梯度）。若连续 10 步该支路保持 f ≈ 0.9，局部留存为 0.9¹⁰ ≈ 0.3487。"
                    ],
                    "verification": [
                        "教学假设限定校验：这里的 0.3487 是在门值恒定为 0.9 的教学条件下算出的直接支路留存比例，并非普遍的长程学习保证（实际还受门控饱和与任务结构影响）。",
                        "印证第一块核心思想：时间轴上的受控加法细胞态（CEC）在结构直觉上与后来的 ResNet 跳跃连接相呼应。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【梯度传播机理】恒定误差旋转木马（CEC）通过加法更新消除了沿细胞态回传时的矩阵连乘与激活压缩，但并非绝对免疫所有时间衰减——若遗忘门 f_t 长期小于 1（如 0.5），梯度仍会随步数指数衰减；反之若无约束也可能在特定长序列上出现梯度爆炸，仍需梯度裁剪。",
                    "engineering_rule": "【工程经验】适合低功耗端侧流式语音唤醒、小样本紧凑型工业传感器时序建模（天然 O(1) 步进显存、无需保存全历史 KV Cache）；但在超长文本（千上万 Token）与大规模多 GPU 并行预训练上，因 t 步必须严格等待 t−1 步算完，无法像 Transformer 那样对全序列并行矩阵乘，已被大语言模型全面取代。",
                    "measured_bound": "【历史实验口径（Hochreiter & Schmidhuber, 1997, Neural Computation 9(8)）】在合成长延迟记忆基准（如时间跨度达 1,000 步以上的加噪序列识别、Adding 问题与乘法问题）上，传统 BPTT 与 Elman RNN 几乎完全失败，而 LSTM 稳定学出跨千步长程依赖。"
                },
                "control_intro": "在工程中使用 LSTM 处理序列时，直接影响记忆长度与训练稳定性的两个关键控制点是：",
                "control_table": [
                    ["遗忘门偏置初始化 (Forget Bias)", "初期记忆留存倾向", "训练初始把遗忘门偏置设为 +1.0（使初始 f_t ≈ 0.73）", "偏置设正 → 训练初期默认先记住历史，大幅加速长程依赖收敛", "偏置为 0 或负 → 初期默认疯狂遗忘，早期梯度回传困难"],
                    ["梯度裁剪 (Gradient Clipping)", "时间轴防爆炸安全阀", "当反向总梯度范数超过阈值（如 1.0–5.0）时等比例缩回", "防止偶发极端长序列导致权重突变 NaN 崩溃", "不加裁剪直接训长序列 → 容易在某批次突然发散"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：企图用 RNN/LSTM 在大规模 GPU 集群上训万亿 Token 超长文本大模型",
                        "wrong": "看到 LSTM 参数量比 Transformer 少、推理只需 O(1) 状态，就用多层大宽度 LSTM 去替代 Transformer 做大规模预训练。",
                        "consequence": "LSTM 第 t 步隐藏态严格依赖第 t−1 步计算结果，GPU 万核只能被迫按时间步串行等待，训练吞吐量极低；且固定维度向量仍难以无损压缩极长上下文的全部细节。",
                        "fix": "大规模并行预训练与长上下文检索任务使用 Transformer 自注意力，或采用可并行扫描的现代线性状态空间模型（Mamba/RWKV）。"
                    },
                    {
                        "title": "翻车坑 ②：忘记对变长序列 Padding 部分做 Mask 屏蔽，导致记忆被填充零冲刷",
                        "wrong": "把不同长度的句子尾部补零（Zero-padding）对齐成一个 Batch，直接让 LSTM 一路扫过所有末尾 0 直到最后一步才取 h_T。",
                        "consequence": "末尾几十个无意义的 0 会反复触发遗忘门与输入门，把前面真正有价值的句子语义冲刷稀释掉。",
                        "fix": "使用 `pack_padded_sequence` 跳过填充步，或只在每个样本各自的真实有效末尾步 `T_i` 提取隐藏状态。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：Hochreiter & Schmidhuber（1997，Neural Computation 9(8), 1735–1780）《Long Short-Term Memory》",
                        "dataset_task": "【① 任务与基准（原文第 5 节）】设计并评测跨越极长时延（100 至 >1,000 个无关噪声时间步）的 6 组序列记忆基准，包括嵌入式 Reber 文法、长时间跨度两类符号识别、以及带噪声连续值加/乘运算。",
                        "baseline": "【② 比较基线】对比实时循环学习（RTRL）、时间反向传播（BPTT）、Elman RNN、时间延迟神经网络（TDNN）以及概率模拟退火基线。",
                        "result": "【③ 核心结果】所有传统循环基线在时延超过约 10–20 步后成功率急剧崩溃，而带 CEC 与输入/输出门控的 LSTM（注：1999 年 Gers 等人进一步补齐了显式遗忘门）在 1,000+ 步长跨度上成功收敛并达成极高准确率。",
                        "env": "【④ 文献形式】1997 年发表于 Neural Computation 的架构提出与理论-实验论文（注：1997 原版尚无遗忘门，遗忘门由 Gers, Schmidhuber & Cummins 于 1999/2000 年正式加入成为现代标准 LSTM）。",
                        "limitation": "【⑤ 口径局限】原文重点聚焦长延迟序列记忆机制本身，未在现代百万词表开放文本上评测；同时门控结构带来的“时间步串行依赖”最终成为其被 Transformer 取代的根本硬件瓶颈。"
                    }
                ]
            }
        },
        "时间步之间存在强串行计算依赖，无法对整段序列并行训练，且固定长度细胞向量面对超长上下文仍存在信息压缩瓶颈。",
        "production", 1, 1, [("05.03.01", "破解普通 RNN 梯度消失困境")],
        [
            ("D1_representation_architecture", "primary", "both", "单层 tanh 覆盖式隐藏状态 h_t = tanh(Wh_{t-1}+Ux_t)", "独立加法细胞状态传送带 c_t + 遗忘/输入/输出三门控", "把时间维度上的覆盖更新改为受控增量加法，让梯度得以跨越百步以上传播。")
        ],
        [("algorithm", "Hochreiter 于 1991 年硕士论文率先揭示 RNN 梯度消失本质，随后与 Schmidhuber 于 1997 年提出 LSTM，并经 1999 年 Gers 加入遗忘门定型。")],
        "lit_hochreiter_1997_lstm"
    ),

    # 5. Transformer (05.04)
    _make_entity(
        "arch_transformer_2017", "model_architecture", "Transformer 与缩放点积注意力", ["Transformer", "Self-Attention"],
        2017, "2017-06", "05.04",
        "循环神经网络（RNN/LSTM）必须按词序一步步串行计算，不仅把 GPU 并行算力闲置一旁，而且相距 L 个词的两端信息必须经过 O(L) 步传递才能碰面，长距离语义对齐极易失真。",
        "彻底抛弃循环与卷积，让序列中所有位置在每层通过“缩放点积自注意力（Scaled Dot-Product Self-Attention）”直接做两两交互（路径长度降至 O(1)），辅以位置编码、多头投影与残差层归一化；在训练与推理预填充（Prefill）阶段实现整段序列并行计算（自回归解码生成仍逐词进行）。",
        {
            "what_it_is": "它是开启现代大语言模型与通用基础模型时代的**核心并行序列架构**（2017 年由 Google Brain 团队在《Attention Is All You Need》提出），用全局两两关联计算替代了逐词串行循环。",
            "what_it_does": "把序列所有词元同时映射为查询（Q）、键（K）、值（V）矩阵，一次性并行算出任意两个词元之间的相关性权重并加权聚合，输出融合全局上下文的新表示。",
            "block2": {
                "core_question": "当查询向量 q₁ 同时面对两个键向量 k₁、k₂ 时，缩放点积注意力怎样通过 `QKᵀ / √d_k → Softmax → 加权求和 V` 算出动态上下文向量，又为什么要除以 √d_k？",
                "diagram": "dl_transformer_attn",
                "formula_groups": [
                    {
                        "name": "公式组 1：缩放点积注意力（Scaled Dot-Product Attention）",
                        "math_key": "dl_scaled_attn",
                        "note": "先用 q·k 衡量相似度，再除以 √d_k 防止高维点积方差膨胀把 Softmax 推入梯度为零的饱和区，最后用 Softmax 权重对 V 加权平均。"
                    }
                ],
                "symbol_table": [
                    ["Q, K, V", "查询（Query）、键（Key）、值（Value）矩阵", "每个词既发出“我想找什么(Q)”，又提供“我是谁(K)”与“我能贡献的内容(V)”"],
                    ["1 / √d_k", "维度缩放因子", "使点积结果的方差保持在 1 附近，避免维数 d_k 很大时 Softmax 变成非 1 即 0 的极端硬分布"],
                    ["Softmax(·) V", "归一化注意力权重与值向量的加权合成", "高相关词分得更大权重，动态聚合成当前位置的全局上下文表征"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：在 2 个 Token 上手算缩放点积注意力输出向量（d_k = 4）",
                    "given_data": [
                        "注意力头维度 d_k = 4（因此缩放因子 √d_k = √4 = 2）",
                        "当前查询向量 q₁ = [2, 0, 2, 0]",
                        "候选键与值：k₁ = [1, 0, 1, 0], v₁ = [1, 0]；k₂ = [0, 1, 1, 0], v₂ = [0, 3]"
                    ],
                    "steps": [
                        "第一步（计算原始点积并除以 √d_k）：s₁ = (q₁·k₁)/2 = (2×1 + 0 + 2×1 + 0)/2 = 4/2 = 2.0；s₂ = (q₁·k₂)/2 = (0 + 0 + 2×1 + 0)/2 = 2/2 = 1.0。",
                        "第二步（计算 Softmax 注意力权重 α）：α₁ = e² / (e² + e¹) = e / (e + 1) ≈ 2.7183 / 3.7183 ≈ 0.7311；α₂ = 1 − 0.7311 = 0.2689。",
                        "第三步（对 Value 向量加权聚合输出）：Output = 0.7311 × [1, 0] + 0.2689 × [0, 3] = [0.7311, 0.8067]。"
                    ],
                    "verification": [
                        "归一化与缩放必要性校验：α₁ + α₂ = 0.7311 + 0.2689 = 1.0000；若不除以 √d_k=2，得分差从 1.0 放大到 2.0，权重会迅速变得更极端（0.8808 vs 0.1192），在高维 d_k=64 时更会直接饱和。",
                        "印证第一块核心思想：无论两个词在句子里相隔 2 个词还是 2,000 个词，Q 与 K 只需一次矩阵点积就能直接建立 O(1) 步长的语义直连。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【复杂度双刃剑（Vaswani et al., 2017 §3.2.3、表 1）】自注意力将序列任意两位置最大信息传递路径从 RNN 的 O(n) 压缩到 O(1)，且在训练与预填充阶段可全序列矩阵并行（自回归生成仍逐词串行）；代价是注意力核心计算量约为 O(n²·d)，朴素实现显式存储的注意力矩阵每头空间为 O(n²)。",
                    "engineering_rule": "【工程经验】已成为自然语言处理、多模态理解与基础大模型的绝对主流底座；在长上下文（如 32k–1M Token）场景中，工程上必须配合 FlashAttention（分块 IO 感知显存优化，不降复杂度但消去 O(n²) HBM 显存墙）、MQA/GQA（压缩 KV Cache）或稀疏/滑动窗口注意力。",
                    "measured_bound": "【经典实测口径（Vaswani et al., 2017 表 2）】在 WMT 2014 英译德（EN-DE）上，Transformer-big 取得 28.4 BLEU（超越此前含集成模型在内的所有最优结果超 2 BLEU）；在 WMT 2014 英译法（EN-FR）上，仅在 8 块 P100 GPU 上训练 3.5 天即以单模型取得 41.8 BLEU（训练算力开销仅为此前 RNN/CNN 竞品的零头）。"
                },
                "control_intro": "在实际训练与部署 Transformer 架构时，直接决定表达能力与显存瓶颈的两个核心参数是：",
                "control_table": [
                    ["注意力头数 h 与单头维数 d_k", "多子空间语义并行捕获", "保持总维数 d_model = h·d_k 不变时拆出多少个独立注意力头", "多头允许同时关注语法主谓、指代消解与局部搭配不同子空间", "头数过多导致单头 d_k 过小 → 每个头内积表达能力受限"],
                    ["上下文长度 n 与 KV Cache 机制", "O(n²) 计算与推理显存墙", "训练时全序列两两交互；自回归推理时缓存历史 K, V 避免重算", "上下文 n 翻倍 → 预填充算力变 4 倍，自回归生成显存线性翻倍", "工程上需采用 GQA/MQA、RoPE 外推或分段注意力控显存"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：在纯自回归解码器中忘记加“因果掩码（Causal Mask）”，导致未来信息泄漏",
                        "wrong": "训练语言模型预测下一个词时，直接运行全双向注意力而不把上三角未来位置置为 −∞。",
                        "consequence": "模型在训练时直接“偷看”到了第 t+1 个词的答案，训练损失瞬间降到接近 0，一到真实推理生成时立刻胡言乱语。",
                        "fix": "在自回归解码器 Softmax 之前，必须严格施加下三角因果掩码（将 j > i 的位置加上 −∞）。"
                    },
                    {
                        "title": "翻车坑 ②：忽略自注意力本身是“位置置换等变”的，未注入有效位置编码",
                        "wrong": "把词向量直接送进自注意力而不加任何位置信息（或对超长文本外推超出绝对位置表范围）。",
                        "consequence": "没有位置编码时，自注意力对输入词元是“置换等变”（Permutation Equivariant）的：对于“猫追狗”和“狗追猫”，同一词元（如“猫”）算出的输出向量相同、只是跟着位置一起置换，网络无法分辨谁处于主语位、谁处于宾语位。",
                        "fix": "使用正弦绝对位置编码、或现代大模型标配的旋转位置编码（RoPE）与相对位置偏置（ALiBi）。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：Vaswani 等（2017，NIPS / arXiv:1706.03762）《Attention Is All You Need》",
                        "dataset_task": "【① 数据集与任务（原文第 5–6 节）】① WMT 2014 英译德（约 450 万句对，37k 共享 BPE 词表）；② WMT 2014 英译法（约 3,600 万句对，32k word-piece）；③ 英语成分句法分析（WSJ）。",
                        "baseline": "【② 比较基线】对比 ByteNet、ConvS2S（全卷积）、GNMT+RL（深层 LSTM 序列到序列）以及多模型集成（Ensemble）基线，并在同等 FLOPs 下对比性能。",
                        "result": "【③ 结果与指标（原文表 2–4）】Transformer-big 在 WMT14 EN-DE 取得 28.4 BLEU，在 WMT14 EN-FR 取得 41.8 BLEU（8×P100 GPU 训练 3.5 天，FLOPs 仅约 2.3×10¹⁹，远低于此前 GNMT/ConvS2S 的 10²⁰–10²¹ 级）。",
                        "env": "【④ 实验环境】Tensor2Tensor 框架，8 块 NVIDIA P100 GPU，Adam 优化器配合逆平方根学习率预热（warmup_steps=4000）与标签平滑（0.1）。",
                        "limitation": "【⑤ 口径局限】原生论文针对机器翻译编码器-解码器结构，上下文仅数百词；后续 GPT/LLaMA 转向纯解码器架构，并用 Pre-LN、RoPE、SwiGLU 与 FlashAttention 解决极深稳定性与长上下文显存瓶颈。"
                    }
                ]
            }
        },
        "原生全注意力计算与显存随序列长度呈平方级 O(n²) 膨胀，且本身不包含时序位置先验，必须依赖额外位置编码与硬件级分块优化。",
        "production", 1, 1, [("06.01", "大语言模型与多模态统一底座")],
        [
            ("D1_representation_architecture", "primary", "both", "按词序串行传递的 RNN/LSTM 隐藏态", "全序列并行缩放点积自注意力 + 多头投影 + 位置编码", "将任意两词交互路径缩短至 O(1) 并彻底释放 GPU 矩阵并行吞吐量。")
        ],
        [("algorithm", "最初面向机器翻译加速而提出，却意外成为跨越 NLP、视觉（ViT）、语音与具身多模态的大一统通用主干。")],
        "lit_vaswani_2017_transformer"
    ),

    # 6. VAE (05.05)
    _make_entity(
        "algo_vae_2013", "algorithm_method", "变分自编码器 (VAE)", ["VAE", "Variational Autoencoder"],
        2014, "2013-12", "05.05",
        "普通自编码器只能把输入压缩成孤立的死点，在隐空间里随便取一个点解码出来往往是乱码；而传统变分推断面对复杂神经网络解码器时后验分布不可积分，且普通随机采样操作不能直接提供所需的低方差路径梯度（pathwise gradient）。",
        "让编码器输出连续高斯分布参数 (μ, σ) 而非单点，利用“重参数化技巧（z = μ + σ ⊙ ε）”把随机性剥离到外部固定噪声 ε 上使梯度畅通无阻，并通过最大化证据下界（ELBO = 重构对数似然 − KL 散度正则）同时学出平滑可采样的生成隐空间。",
        {
            "what_it_is": "它是现代深度生成模型（包括后续 Latent Diffusion 隐空间压缩核心）的**经典概率变分生成骨架**（由 Kingma & Welling 于 2013 年底提出、ICLR 2014 发表）。",
            "what_it_does": "编码器把样本 x 映射为隐变量高斯参数 μ 与方差 σ²，通过重参数化采样隐向量 z 后交给解码器重构原样本；推理时直接从标准正态分布采样 z 即可生成连续过渡的新样本。",
            "block2": {
                "core_question": "面对“普通随机采样不能直接提供路径梯度”的难题，VAE 怎样用重参数化技巧让低方差梯度穿过采样节点 z，又怎样用 KL 散度闭式项把学到的隐分布拉向标准正态先验？",
                "diagram": "dl_vae_reparam",
                "formula_groups": [
                    {
                        "name": "公式组 1：重参数化技巧与高斯先验 KL 散度闭式解",
                        "math_key": "dl_vae_elbo",
                        "note": "把 z ~ N(μ, σ²) 改写为确定性可微变换 z = μ + σ·ε（ε ~ N(0,1)），梯度便可直接对 μ 和 σ 求导；ELBO 中的 KL 项可解析算出，负责防止隐空间退化成互不连通的孤立尖峰。"
                    }
                ],
                "symbol_table": [
                    ["μ, σ (编码器输出)", "隐空间变分后验分布的均值与标准差", "编码器不再输出死点，而是给出一个带不确定范围的连续概率区域"],
                    ["ε ~ N(0, 1)", "独立于网络参数的外部标准正态噪声", "把随机性外包给 ε 后，从 μ, σ 到 z 变成纯加法与乘法，反向传播彻底打通"],
                    ["D_KL(q(z|x) ∥ p(z))", "后验分布与标准正态先验之间的散度惩罚", "迫使不同样本的隐分布都聚拢在原点附近并保持适当宽度，消灭隐空间空洞"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算一维隐变量 VAE 的重参数化采样、梯度导数与 KL 正则惩罚",
                    "given_data": [
                        "编码器针对某张图像输出隐分布参数：均值 μ = 1.0，标准差 σ = 0.5（方差 σ² = 0.25，ln(σ²) = ln(0.25) ≈ −1.3863）",
                        "从标准正态分布 N(0, 1) 外部采得一次随机噪声样本：ε = 0.4"
                    ],
                    "steps": [
                        "第一步（执行重参数化前向采样 z）：z = μ + σ · ε = 1.0 + 0.5 × 0.4 = 1.2。",
                        "第二步（检验梯度通道是否畅通）：对重参数化公式求偏导，得 ∂z/∂μ = 1.0，∂z/∂σ = ε = 0.4。下游解码器重构损失传回的梯度 ∂L_rec/∂z 只需乘以 1.0 和 0.4，即可无阻碍更新编码器权重！",
                        "第三步（计算高斯 KL 散度正则惩罚项）：代入闭式公式 D_KL = −½(1 + ln(σ²) − μ² − σ²) = −½(1 − 1.3863 − 1.0² − 0.25) = −½(−1.6363) ≈ 0.8181。"
                    ],
                    "verification": [
                        "极端先验对齐校验：若编码器完全退回标准正态先验（μ = 0, σ = 1, σ² = 1, ln(1) = 0），代入公式得 D_KL = −½(1 + 0 − 0 − 1) = 0，惩罚恰好归零！",
                        "印证第一块核心思想：正是“重参数化畅通梯度 + KL 约束平滑隐空间”的双重设计，让 VAE 既能端到端用反向传播训练，又能从先验采样稳定生成新图像。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【变分下界机理（Kingma & Welling, 2014）】ELBO 严格满足 ln p(x) ≥ ELBO(x) = E_q[ln p(x|z)] − D_KL(q(z|x) ∥ p(z))；由于采用均方误差/像素级条件独立似然假设以及单峰高斯后验近似，标准 VAE 在复杂自然图像上容易生成偏模糊的平均值（缺乏高频纹理细节）。",
                    "engineering_rule": "【工程经验】如今极少单独用原版像素级 VAE 直接生成超高清大图，但它演化出的 **VQ-VAE / KL-VAE（感知损失+对抗损失联合训练）** 常作为 Latent Diffusion / Stable Diffusion 等具体隐空间扩散系统的图像压缩编解码底座。",
                    "measured_bound": "【经典实测口径（Kingma & Welling, 2014）】在 MNIST 与 Frey Face 数据集上验证了 SGVB 估计器在仅每样本采样 L=1 个 ε 条件下即可高效收敛，相比 Wake-Sleep 与 MCEM 取得更优的边际对数似然下界（约 −97 nats 量级），且学出平滑连续的隐空间插值流形。"
                },
                "control_intro": "在训练与调优 VAE 及其衍生隐空间编解码器时，最核心的两个平衡旋钮是：",
                "control_table": [
                    ["β (β-VAE 中 KL 项权重)", "重构保真度 vs 隐空间正则", "调节损失函数中 L_rec + β·D_KL 的相对权重", "β 过大 → 编码器干脆无视输入 x，全部输出 μ=0, σ=1（后验坍塌 Posterior Collapse）", "β 过小 → 退化回普通自编码器，隐空间布满孤立空洞，随机采样生成质量崩坏"],
                    ["隐空间维数 d_z", "信息压缩瓶颈容量", "z 向量的维度大小", "d_z 过小 → 重构模糊失真严重", "d_z 过大 → KL 难以约束高维空间密度，采样易落入未训练盲区"]
                ],
                "pitfalls": [
                    {
                        "title": "翻车坑 ①：强自回归解码器配合高 KL 权重引发“后验坍塌”（Posterior Collapse）",
                        "wrong": "用表达能力极强的自回归/大型解码器搭配普通 VAE，并从第 1 步就施加大权重 KL 惩罚。",
                        "consequence": "解码器发现自己根本不用看编码器传来的 z 就能靠自回归把样本猜个八九不离十，于是干脆把所有输入都映射到 μ=0, σ=1 让 KL=0，隐向量 z 彻底失效。",
                        "fix": "采用 KL 退火（KL Annealing，前期 β 从 0 缓缓升至目标值）、自由比特（Free Bits）或直接换用离散码本 VQ-VAE。"
                    },
                    {
                        "title": "翻车坑 ②：直接对采样结果 `z ~ N(μ, σ²)` 调用反向传播，以为框架会自动算梯度",
                        "wrong": "在网络前向代码中直接调用外部不可微随机采样黑盒生成 z，而未写成 `μ + σ * ε` 形式。",
                        "consequence": "普通采样操作不能直接提供所需的路径梯度（若改用 REINFORCE 等得分函数估计器则往往方差过高），导致编码器难以稳定接收重构误差传回的梯度。",
                        "fix": "务必通过确定性可微变换 `z = μ + σ * eps`（其中 `eps` 来自无关固定标准正态）实现重参数化。"
                    }
                ],
                "evidence_audits": [
                    {
                        "title": "经典论文审计：Kingma & Welling（2014，ICLR / arXiv:1312.6114）《Auto-Encoding Variational Bayes》",
                        "dataset_task": "【① 数据集与任务（原文第 4–5 节）】在连续图像 Frey Face（20×28）与二值化手写数字 MNIST（28×28）上评测无监督生成建模与变分下界优化。",
                        "baseline": "【② 比较基线】对比 Wake-Sleep 算法与蒙特卡洛 EM（MCEM）在不可解析后验连续隐变量模型上的训练效率与边际似然下界。",
                        "result": "【③ 核心结果】证明重参数化后的 SGVB（随机梯度变分贝叶斯）估计器方差极低，每个数据点仅需采 L=1 个噪声样本即可用标准 SGD/Adagrad 高效优化大型联合生成-识别模型，收敛速度与对数似然下界全面领先 Wake-Sleep。",
                        "env": "【④ 文献形式】2013 年 12 月发布于 arXiv、2014 年发表于 ICLR 的奠基论文（几乎同期 Rezende 等人也独立提出了相似思想）。",
                        "limitation": "【⑤ 口径局限】原生论文基于像素级高斯/伯努利似然，重建图像偏平滑模糊；工业级高画质图像生成直到结合对抗判别器与感知损失（VQGAN / KL-VAE）及扩散模型才克服模糊局限。"
                    }
                ]
            }
        },
        "原生像素级重构似然假设导致生成图像偏模糊，且在强解码器下容易发生“后验坍塌”（隐变量被忽略）。",
        "production", 1, 1, [("05.05", "深度生成模型与隐空间压缩底座")],
        [
            ("D1_representation_architecture", "primary", "both", "确定性单点瓶颈自编码器", "连续高斯隐分布参数 (μ, σ) + 重参数化采样通道", "将离散点编码升级为可微、连续、可从先验直接采样的概率生成流形。"),
            ("D2_task_objective_constraint", "secondary", "training", "单纯最小化像素重构误差", "联合最大化变分证据下界 ELBO（重构似然 − KL 先验散度）", "在重建精度与隐空间结构规则性之间建立可解析的数学权衡。")
        ],
        [("algorithm", "Kingma 与 Welling 在变分推断与神经网络间架起桥梁，其思想后来被 Latent Diffusion / Stable Diffusion 等具体系统采用为视觉隐空间压缩底座。")],
        "lit_kingma_2014_vae"
    ),

    # 7. BatchNorm (05.01)
    _make_entity(
        "algo_batchnorm_2015", "algorithm_method", "批归一化 (Batch Normalization)", ["BatchNorm", "BN"],
        2015, "2015-02", "05.01",
        "深层网络在训练过程中，前面层参数微小更新都会逐层放大后层输入分布的剧烈漂移，迫使训练必须使用极小学习率并谨慎初始化。",
        "在每个小批量（Mini-batch）内部对各通道激活减去批均值并除以批标准差进行标准化，再乘以可学习的缩放 γ 与平移 β，从而显著平滑损失地形并允许使用更大学习率。",
        {
            "what_it_is": "它是深度学习训练加速与稳定的**经典归一化层**（2015 年由 Ioffe & Szegedy 提出），成为 ResNet 等现代卷积网络能够稳定收敛的标配前置模块。",
            "what_it_does": "训练期按当前 Mini-batch 统计均值与方差归一化激活值并滑动记录全局均值/方差；推理期切换为冻结的全局统计量执行确定性线性缩放。",
            "block2": {
                "core_question": "给定一组小批量激活值，BatchNorm 怎样通过“批内标准化 + 可学仿射变换”把分布拉回零均值单位方差又不丧失表达自由度？",
                "diagram": "dl_batchnorm_flow",
                "formula_groups": [{"name": "公式组 1：批内标准化与仿射重构", "math_key": "dl_bn_norm", "note": "先用批内均值 μ_B 与方差 σ²_B 标准化，再用可学习的 γ, β 恢复网络所需的任意尺度与偏移。"}],
                "symbol_table": [
                    ["μ_B, σ²_B", "当前小批量内的样本均值与方差", "训练期按批动态计算；推理期改用训练累计的滑动平均值"],
                    ["ε", "防止除零的小正数（如 10⁻⁵）", "保证方差极小时数值稳定"],
                    ["γ, β", "可学习的缩放与平移参数", "若原分布恰好最优，网络可学出 γ=σ_B, β=μ_B 还原恒等映射"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 3 样本小批量的 BatchNorm 标准化与仿射输出",
                    "given_data": ["某通道 3 个样本的激活值 x = [1.0, 3.0, 5.0]（m = 3，取 ε = 0 简化演示）", "当前可学参数 γ = 2.0，β = 1.0"],
                    "steps": [
                        "第一步（计算批均值与批方差）：μ_B = (1.0 + 3.0 + 5.0) / 3 = 3.0；σ²_B = ((1−3)² + (3−3)² + (5−3)²) / 3 = (4 + 0 + 4) / 3 = 8/3 ≈ 2.6667，标准差 σ_B ≈ 1.6330。",
                        "第二步（执行标准化 x̂_i）：x̂ = [(1−3)/1.6330, (3−3)/1.6330, (5−3)/1.6330] ≈ [−1.2247, 0.0000, +1.2247]。",
                        "第三步（应用可学仿射 γx̂ + β）：y = 2.0 × [−1.2247, 0, +1.2247] + 1.0 ≈ [−1.4495, 1.0000, +3.4495]。"
                    ],
                    "verification": [
                        "零均值单位方差校验：x̂ 均值为 0，平方均值 (1.2247² + 0 + 1.2247²)/3 = 3.0/3 = 1.0000。",
                        "印证第一块核心思想：无论上游输入是 [1,3,5] 还是 [101,103,105]，标准化后均落入稳定区间。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【机制再认识（Santurkar et al., 2018）】虽然 2015 原论文将加速归因于“减少内部协变量偏移（ICS）”，后续研究证明 BatchNorm 更核心的作用是显著平滑优化目标的 Lipschitz 梯度地形，使更大步长稳定可用。",
                    "engineering_rule": "【工程经验】在图像 CNN（batch size ≥ 16–32/卡）中依然高效；但在大语言模型 Transformer 或小批量检测分割任务中，因跨样本统计会受序列长度与微批大小剧烈干扰，已被按样本内部归一化的 **LayerNorm / RMSNorm** 取代。",
                    "measured_bound": "【经典实测口径（Ioffe & Szegedy, 2015 §4.2.2–4.2.3）】在 ImageNet 上将 BN 引入 Inception 并同步调整训练配置（BN-x5 提高学习率并调整正则）后，约用 1/14 的训练步数达到原 Inception 基线精度；6 模型集成在验证集达 4.9% top-5 错误率，在测试服务器上达 4.82% top-5 错误率。"
                },
                "control_intro": "部署与训练 BatchNorm 时最需要关注的两个工程控制点：",
                "control_table": [
                    ["Batch Size 大小", "批统计量噪声控制", "每张 GPU 卡参与均值/方差估计的样本数", "单卡 batch ≤ 4 → 批内方差估计噪声极大，精度明显掉点（需改用 SyncBN/GroupNorm）", "单卡 batch ≥ 32 → 批统计稳定且兼有轻微正则化效应"],
                    ["train() vs eval() 模式切换", "训练/推理一致性", "决定使用当前批统计还是冻结滑动平均统计", "推理时忘记切 eval() → 预测结果随同批其他测试样本变化甚至单样本报错", "评估前务必锁定 eval() 模式"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：推理期忘记调用 `model.eval()` 导致单样本预测崩溃或结果漂移", "wrong": "测试或线上服务直接用训练模式跑 BatchNorm。", "consequence": "单张图片方差为 0 或受同批其他用户请求污染，准确率暴跌。", "fix": "推理前统一切换至 `eval()` 使用冻结的全局滑动统计量。"},
                    {"title": "翻车坑 ②：在单卡小批量目标检测或序列 Transformer 上硬套 BatchNorm", "wrong": "显存受限每卡只放 2 张高分辨率图却仍用普通 BN。", "consequence": "2 个样本算出的均值方差严重失真。", "fix": "小批量视觉改用 GroupNorm / SyncBN；Transformer 一律使用 LayerNorm / RMSNorm。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Ioffe & Szegedy（2015，ICML / arXiv:1502.03167）", "dataset_task": "【① 任务】ImageNet 1000 类图像分类加速训练与正则化评估。", "baseline": "【② 基线】无 BN 的标准 Inception 网络。", "result": "【③ 结果（§4.2.2–4.2.3）】配合调整学习率与正则配置的 BN-x5 约用 1/14 训练步数追平基线；6 模型集成在验证集达 4.9% top-5 错误率，在测试服务器上达 4.82% top-5 错误率。", "env": "【④ 环境】分布式多机异步/同步 SGD 训练。", "limitation": "【⑤ 局限】高度依赖足够大的单卡批大小，且训练/推理不一致易埋工程隐患。"}]
            }
        },
        "强依赖足够大的单卡 Batch Size，且训练与推理统计模式不同；在序列 Transformer 与微批任务中已被 LayerNorm/RMSNorm 取代。",
        "production", 1, 1, [("05.02", "深层 CNN 标配稳定层")],
        [("D1_representation_architecture", "primary", "both", "无归一化的原始层间激活传递", "批内标准化 + 可学仿射 γx̂+β", "平滑深层优化地形并允许更大学习率稳定训练。")],
        [("algorithm", "2015 年由 Google Ioffe 与 Szegedy 提出，与同年 ResNet 共同支撑起深层视觉模型训练。")],
        "lit_ioffe_2015_bn"
    ),

    # 8. Adam (05.01)
    _make_entity(
        "algo_adam_2014", "algorithm_method", "Adam 自适应优化器", ["Adam", "AdamW"],
        2015, "2014-12", "05.01",
        "普通随机梯度下降（SGD）对所有参数使用同一全局学习率，在稀疏特征梯度或不同层曲率差异悬殊的深层网络上要么收敛极慢、要么在陡峭方向剧烈震荡。",
        "为每个参数独立维护梯度的一阶指数滑动平均（动量 m_t）与平方梯度的二阶指数滑动平均（尺度 v_t），并在初期施加零偏置校正，动态缩放每个参数的更新步长。",
        {
            "what_it_is": "它是现代深度学习与大语言模型预训练最常用的**一阶自适应矩估计优化器**（2014 年底由 Kingma & Ba 提出，后经 Loshchilov & Hutter 2019 改进为解耦权重衰减的 AdamW）。",
            "what_it_does": "输入当前步梯度 g_t，更新一阶动量 m_t 与二阶矩 v_t 并做初期纠偏 (m̂_t, v̂_t)，输出每个参数按各自历史梯度尺度归一化后的平滑更新量。",
            "block2": {
                "core_question": "为什么 Adam 在第 1 步刚初始化 m₀=0, v₀=0 时需要除以 (1−β₁ᵗ) 和 (1−β₂ᵗ) 做偏置校正？",
                "diagram": "dl_adam_momentum",
                "formula_groups": [{"name": "公式组 1：Adam 偏置校正与自适应步长更新", "math_key": "dl_adam_step", "note": "初期 m_t, v_t 从 0 起步严重偏向零，除以 (1−βᵗ) 可在最初几步恢复无偏期望尺度。"}],
                "symbol_table": [
                    ["m_t, v_t", "梯度一阶矩与梯度平方的指数移动平均（二阶原始矩）", "m_t 平滑更新方向，v_t 追踪各维度近期梯度平方尺度"],
                    ["1 − β₁ᵗ, 1 − β₂ᵗ", "初期零偏置校正分母", "消除 m₀=0, v₀=0 带来的初期缩水偏差"],
                    ["η / (√v̂_t + ε)", "自适应有效学习率", "梯度长期很大的方向自动降步长，稀疏小梯度方向保持合适步长"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：手算 Adam 在第 1 步（t=1）的动量更新、偏置校正与参数步长",
                    "given_data": ["t = 1，当前梯度 g₁ = 2.0，初始 m₀ = 0, v₀ = 0", "超参数：β₁ = 0.9, β₂ = 0.999, η = 0.1, ε = 10⁻⁸"],
                    "steps": [
                        "第一步（更新一阶与二阶滑动平均）：m₁ = 0.9×0 + 0.1×2.0 = 0.2；v₁ = 0.999×0 + 0.001×(2.0)² = 0.004。",
                        "第二步（执行偏置校正）：m̂₁ = 0.2 / (1 − 0.9¹) = 0.2 / 0.1 = 2.0；v̂₁ = 0.004 / (1 − 0.999¹) = 0.004 / 0.001 = 4.0。",
                        "第三步（计算参数更新量 Δθ₁）：Δθ₁ = −0.1 × 2.0 / (√4.0 + 10⁻⁸) ≈ −0.1 × 2.0 / 2.0 = −0.1000。"
                    ],
                    "verification": [
                        "偏置校正必要性校验：若不做偏置校正，直接用 m₁/√v₁ = 0.2/√0.004 = 3.162，步长会被初期二阶矩偏小虚高放大到 −0.3162（超调 3 倍以上）；纠偏后恰好与学习率 η = 0.1 一致。",
                        "印证第一块核心思想：Adam 在起步阶段即可稳健地按参数各自曲率尺度自适应前进。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【收敛与泛化特性】Reddi et al. (2018) 指出原始 Adam 在特定非凸/在线凸设置下因二阶矩短期衰减可能不收敛（提出 AMSGrad）；同时在部分图像分类任务中，调优良好的 SGD+Momentum 泛化测试精度有时略高于 Adam，而大模型与 Transformer 上 AdamW 几乎不可替代。",
                    "engineering_rule": "【工程经验】默认推荐解耦权重衰减的 **AdamW**（而非原始 L2 正则混合在梯度里的 Adam）；注意 Adam 需额外维护 m_t, v_t 两份 FP32 状态，显存占用约为参数本身的 2 倍（混合精度下常成显存主瓶颈，催生 8-bit Adam / Adafactor / ZeRO）。",
                    "measured_bound": "【经典实测口径（Kingma & Ba, 2015 §6.1）】原文按任务分别报告：在 MNIST 逻辑回归、多层感知机与 CIFAR-10 CNN 上 Adam 收敛快于 SGDNesterov 与 RMSProp；在 IMDb 词袋稀疏逻辑回归任务中，Adam 与 AdaGrad 的收敛速度基本相当。"
                },
                "control_intro": "使用 Adam/AdamW 训练大模型时最关键的两个控制项：",
                "control_table": [
                    ["解耦权重衰减 (AdamW vs L2)", "正则化正确性", "将 weight decay 直接作用在参数而非混入自适应二阶矩缩放中", "混入梯度中 → 梯度大的参数正则被 √v_t 削弱，失真严重", "使用 AdamW 解耦衰减 → 全部参数按一致比例收缩"],
                    ["Warmup 与 β₂ 选择", "大模型初期防发散", "前数千步线性拉升学习率，大模型常设 β₂=0.95", "无 Warmup 直接全速 → 初期样本少、二阶矩估计不稳极易梯度爆炸", "配合 Warmup + 梯度裁剪 → 保障万卡集群平稳起步"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：在 Adam 中直接用普通 L2 正则代替 AdamW 解耦权重衰减", "wrong": "把 `λθ` 加进损失函数后直接交给普通 Adam 更新。", "consequence": "正则梯度被除以 `√v_t`，导致历史梯度越大的权重受到的有效正则化反而越弱，泛化明显变差。", "fix": "在深度学习框架中统一使用 `AdamW`（Decoupled Weight Decay）。"},
                    {"title": "翻车坑 ②：低估 Adam 优化器状态的巨大显存开销", "wrong": "以为 7B 模型 FP16 参数只占 14GB，单张 24GB 显卡就能直接全量微调。", "consequence": "Adam 需存 FP32 主权重 + m_t + v_t，仅优化器与梯度就超 80GB+，立刻 OOM。", "fix": "采用 LoRA 参数高效微调、ZeRO 状态分片或 8-bit 分页优化器。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Kingma & Ba（2015，ICLR / arXiv:1412.6980）", "dataset_task": "【① 任务】MNIST、IMDB 情感分类与 CIFAR-10 卷积网络优化效率对比。", "baseline": "【② 基线】对比 SGDNesterov、AdaGrad、RMSProp 与 AdaDelta。", "result": "【③ 结果（§6.1）】在 MNIST/CIFAR-10 实验中优于对比基线，在 IMDb 稀疏词袋实验中与 AdaGrad 收敛速度相当。", "env": "【④ 环境】标准一阶随机优化实验。", "limitation": "【⑤ 局限】需额外 2× 参数量级的状态显存，且原始 L2 正则与自适应尺度耦合问题直到 AdamW (2019) 才被修正。"}]
            }
        },
        "需额外保存一阶和二阶两份优化器状态（显存翻倍），且在部分视觉任务上泛化有时略逊于精调 SGD+Momentum。",
        "production", 1, 1, [("05.06.01", "大模型预训练默认优化器")],
        [("D3_learning_reasoning_planning", "primary", "training", "全局统一学习率的普通 SGD", "分参数一阶动量 + 二阶矩尺度自适应步长 + 初期纠偏", "大幅降低对稀疏梯度与跨层曲率差异的调参敏感度。")],
        [("algorithm", "2014 年底提出并迅速成为深度学习与 LLM 时代最通用的优化器基石。")],
        "lit_kingma_2015_adam"
    ),

    # 9. Elman RNN (05.03.01)
    _make_entity(
        "arch_rnn_bptt_1990", "model_architecture", "循环神经网络与 BPTT (Elman RNN)", ["Elman RNN", "RNN", "BPTT"],
        1990, "1990-03", "05.03.01",
        "标准前馈网络（MLP/CNN）要求输入维度固定且每次预测相互独立，无法自然处理任意长度的时间序列或语言上下文历史记忆。",
        "在隐藏层引入跨时间步的自循环连接 h_t = f(W·h_{t-1} + U·x_t)，用同一组共享权重沿时间轴逐步递推，并通过时间反向传播（BPTT）训练历史依赖。",
        {
            "what_it_is": "它是深度学习处理变长序列与时间结构信息的**奠基循环神经网络架构**（1990 年由 Elman 提出简单循环网络 SRN），也是后续 LSTM、GRU 与状态空间模型的共同起点。",
            "what_it_does": "逐个时间步读入序列元素 x_t，把新输入与上一刻隐藏状态 h_{t-1} 混合后经非线性更新为 h_t，理论上可编码任意长度的历史上下文。",
            "block2": {
                "core_question": "为什么普通 RNN 沿时间展开后，仅仅因为对同一权重因子 w 连续相乘 T−k 次，就会在长序列上迅速触发梯度消失或梯度爆炸？",
                "diagram": "dl_rnn_bptt_unroll",
                "formula_groups": [{"name": "公式组 1：线性化 RNN 时间递推与 BPTT 幂次传播", "math_key": "dl_rnn_bptt", "note": "简化线性标量情景下，t 步状态对 k 步状态的导数恰好等于 w 的 (T−k) 次幂，直观揭示指数消失/爆炸根源。"}],
                "symbol_table": [
                    ["h_t", "第 t 步的固定维度循环隐藏状态", "既承担当前输出特征，又充当向后传递历史记忆的唯一载体"],
                    ["w (循环权重)", "相邻时间步之间共享的状态转移系数", "每经过 1 个时间步反向传播，梯度就必须乘一次 w（及激活导数）"],
                    ["w^(T−k)", "跨 T−k 步时间跨度的梯度缩放因子", "|w| < 1 时指数缩水消失；|w| > 1 时指数膨胀爆炸"]
                ],
                "worked_problem": {
                    "problem_title": "完整对比推演（教学标量简化）：演示固定标量转移因子 w 的 3–10 步连乘效应",
                    "given_data": ["简化标量 RNN：h_t = w·h_{t-1} + u·x_t，初始 h₀ = 0，u = 1.0", "输入脉冲：x₁ = 1.0，x₂ = 0，x₃ = 0；分别考察 w = 0.4 与 w = 1.5"],
                    "steps": [
                        "第一步（前向递推记忆衰减，w = 0.4）：h₁ = 1.0；h₂ = 0.4×1.0 + 0 = 0.4；h₃ = 0.4×0.4 + 0 = 0.16。",
                        "第二步（计算 BPTT 跨步导数 ∂h₃/∂h₁）：∂h₃/∂h₁ = (∂h₃/∂h₂)(∂h₂/∂h₁) = w² = 0.4² = 0.16。",
                        "第三步（外推至 10 步对比消失与爆炸）：若跨 10 步，w = 0.4 时梯度缩水为 0.4¹⁰ ≈ 1.05 × 10⁻⁴（消失）；若 w = 1.5 时则膨胀为 1.5¹⁰ ≈ 57.67（爆炸，实际还伴随 tanh 导数压缩）。"
                    ],
                    "verification": [
                        "教学口径限定校验：本例演示的是固定标量转移因子 w 的连乘效应，不等同于带非线性激活与矩阵特征值变化的完整一般 RNN 动力学。",
                        "印证第一块核心思想：正是这一结构性瓶颈直接催生了 1997 年 LSTM 的加法细胞态通道。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【理论与动力学边界】Siegelmann & Sontag (1995) 的图灵完备性定理针对允许状态使用无界精度的理想化模型（有限精度 RNN 仅等价于有限状态自动机）；在实际基于梯度的 BPTT 优化中，Bengio et al. (1994) 指出普通 RNN 的稳定记忆与长程梯度传播存在根本矛盾。",
                    "engineering_rule": "【工程经验】现代极少单独使用无门控的原始 Elman RNN，仅用于极短窗口教学或极简嵌入式信号平滑；长序列时序均已转向 LSTM/GRU、Transformer 或 Mamba。",
                    "measured_bound": "【历史实验口径（Elman, 1990, Cognitive Science 14(2)）】原文在时间异或（Temporal XOR）、字母序列预测与简单语法词类聚类任务上证明了 SRN 能自发从语序中学出名词/动词层次表征，但在 >10–20 步以上长间隔依赖下很快失效。"
                },
                "control_intro": "影响普通 RNN 训练稳定性的核心动力学控制因素：",
                "control_table": [
                    ["循环权重谱半径 / 初始化", "梯度消失与爆炸平衡", "正交初始化使特征值模长接近 1", "偏离 1 过多 → 几步之内迅速消失或爆炸", "正交初始化 + 梯度裁剪 → 略微延长有效窗口"],
                    ["截断 BPTT 长度 (TBPTT)", "显存与历史窗口折中", "每次反向只展开固定 k 步（如 20–50 步）", "步数太短 → 完全学不到跨句长依赖", "步数太长 → 梯度消失且显存随步数线性增长"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接用普通 RNN 做长文档或跨百步时序预测", "wrong": "用标准 `nn.RNN` 处理上百词文本指望捕捉首尾呼应。", "consequence": "10–20 步之后梯度几乎全部归零，模型实际上只看得到最近几个词。", "fix": "改用带加法门控的 LSTM/GRU，或采用 Transformer / Mamba。"},
                    {"title": "翻车坑 ②：不加梯度裁剪（Gradient Clipping）直接训练循环网络", "wrong": "循环矩阵偶尔出现大于 1 的特征值时未限制梯度范数。", "consequence": "反向梯度在几步内指数爆炸成 `NaN`，整轮训练瞬间崩溃。", "fix": "循环网络训练标配开启按全局范数裁剪（如 `clip_grad_norm_(max_norm=1.0)`）。"}
                ],
                "evidence_audits": [{"title": "奠基论文审计：Elman（1990，Cognitive Science 14(2), 179–211）《Finding Structure in Time》", "dataset_task": "【① 任务】时间序列 XOR、字母串边界预测与人工英语句法词类归纳。", "baseline": "【② 基线】对比静态时间窗口前馈网络与显式符号语法树。", "result": "【③ 结果】证明引入上一刻上下文自循环隐藏态可自发聚出语义与句法结构。", "env": "【④ 形式】1990 年认知科学经典研究论文。", "limitation": "【⑤ 局限】受制于普通覆盖式递推与 BPTT 指数衰减，有效记忆跨度极短（约 10 步量级）。"}]
            }
        },
        "普通覆盖式自循环与权重连乘导致严重的梯度消失/爆炸，有效记忆跨度极短，且时间步串行无法并行训练。",
        "historical", 1, 1, [("05.03", "序列建模演进起点")],
        [("D1_representation_architecture", "primary", "both", "固定输入窗口的无记忆前馈网络", "跨时间步参数共享的隐藏态自循环 h_t = f(W·h_{t-1}+U·x_t)", "首次使神经网络能够原生处理任意长度的变长序列。")],
        [("algorithm", "Elman (1990) 确立了简单循环网络范式，直接引出 1994 年 Bengio 梯度消失理论分析与 1997 年 LSTM。")],
        "lit_elman_1990_rnn"
    ),

    # 10. Seq2Seq + Bahdanau (05.03.03)
    _make_entity(
        "arch_seq2seq_bahdanau_2014", "model_architecture", "Seq2Seq 编解码与 Bahdanau 软对齐", ["Seq2Seq", "Bahdanau Attention"],
        2015, "2014-09", "05.03.03",
        "早期 Seq2Seq 模型把整句无论长短的源语言信息强行压缩进编码器最后一个固定长度向量中，句子一长（>20–30 词）前端信息就被严重冲刷丢失（定长信息瓶颈）。",
        "保留编码器每一个词位置的隐藏状态序列，在解码生成每个目标词时，由解码器发出查询对全部源位置打分做 Softmax 软对齐，动态加权汇总出当前专属上下文向量 c_t。",
        {
            "what_it_is": "它是**现代注意力机制的真正源头**（2014 年由 Bahdanau、Cho 与 Bengio 提出），首次打破了编解码之间“单一定长向量”的信息瓶颈，并直接孕育了后来的 Transformer。",
            "what_it_does": "编码器输出整句的隐藏状态矩阵 [h₁, …, h_T]，解码器每步计算当前状态与各源位置的对齐权重 α_{t,i}，按权重融合出动态上下文 c_t 指导翻译或生成。",
            "block2": {
                "core_question": "当解码器正要翻译目标词时，Bahdanau 软对齐怎样通过“打分 → Softmax 归一化 → 动态加权求和”从源句所有位置中按需提取上下文 c_t？",
                "diagram": "dl_seq2seq_bahdanau",
                "formula_groups": [{"name": "公式组 1：Softmax 软对齐权重与动态上下文向量", "math_key": "dl_bahdanau_ctx", "note": "不再只看编码器最后一步 h_T，而是根据对齐得分 e_{t,i} 为每个生成步实时拼出专属上下文 c_t。"}],
                "symbol_table": [
                    ["e_{t,i}", "解码第 t 步对源端第 i 个词的原始对齐得分", "衡量源端第 i 个词与当前要生成的目标词有多相关"],
                    ["α_{t,i}", "经 Softmax 归一化后的对齐注意力权重", "全部权重非负且相加等于 1，可直观可视化出跨语言词对齐热力图"],
                    ["c_t", "第 t 步动态聚合出的上下文向量", "直接绕过定长向量压缩瓶颈，把远距离源词信息无损送给解码器"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：在 2 个源端隐藏状态上计算 Bahdanau 软对齐权重 α 与上下文向量 c_t",
                    "given_data": ["源端 2 个词的编码器隐藏状态：h₁ = [1.0, 0.0]，h₂ = [0.0, 2.0]", "当前解码步算出的对齐得分：e_{t,1} = 1.0，e_{t,2} = 3.0"],
                    "steps": [
                        "第一步（计算 Softmax 注意力权重）：α_{t,1} = e¹ / (e¹ + e³) = 1 / (1 + e²) ≈ 1 / (1 + 7.3891) ≈ 0.1192；α_{t,2} = 1 − 0.1192 = 0.8808。",
                        "第二步（加权合成上下文向量 c_t）：c_t = 0.1192 × [1.0, 0.0] + 0.8808 × [0.0, 2.0] = [0.1192, 1.7616]。",
                        "第三步（观察信息路由效果与句长反例）：解码器本步将 88.1% 的注意力集中在相关度更高的第 2 个源词 h₂ 上；反例警示——若另有 9 个词都得 1 分（共 9 个 1 分词和 1 个 3 分词），相关词虽仍领先 2 分，权重却会因分母变大降至 e³/(e³+9e¹) ≈ **45.1%**（故极长句仍需局部或稀疏注意力）。"
                    ],
                    "verification": [
                        "概率和校验：0.1192 + 0.8808 = 1.0000；若改为极长句子，只要相关词得分领先 2.0，依然能稳定分得约 88% 权重。",
                        "印证第一块核心思想：软对齐把原本的“硬瓶颈压缩”升级为“可微按需检索”，成为 Transformer 自注意力的直接前身。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【架构过渡定位】Bahdanau 软对齐消除了编码器与解码器之间的定长向量瓶颈，使得长句翻译 BLEU 不再随句长超过 20 词后断崖暴跌；但其编码器与解码器内部依然依赖双向/单向 RNN（GRU/LSTM），因此仍存在时间步串行计算限制。",
                    "engineering_rule": "【工程经验】今天在工业级神经机器翻译与通用大模型上，纯 RNN+Attention 已被全面替换为全注意力 Transformer；但“Cross-Attention（交叉注意力）”这一核心模块至今仍保留在 Whisper 语音识别、T5 编解码以及扩散模型图文条件注入中。",
                    "measured_bound": "【经典实测口径（Bahdanau et al., 2015 图 2、表 1）】在论文对比的 WMT'14 英译法测试集与模型范围内：无注意力的 RNNencdec 在句子超过 20 词后 BLEU 明显下降，而标准 RNNsearch-50 取得 26.75 BLEU，延长训练版本的 RNNsearch-50* 取得 28.45 BLEU（均显著优于同设置 RNNencdec-50）。"
                },
                "control_intro": "交叉注意力对齐设计中最关键的两个选择：",
                "control_table": [
                    ["加性打分 vs 点积打分", "对齐算子计算效率", "Bahdanau 用单隐层 MLP (tanh)；Luong/Transformer 改用矩阵点积", "加性对齐适合小隐藏维高精度对齐但难矩阵并行", "点积对齐可直接走高度优化的 BLAS 矩阵乘法"],
                    ["单向编码 vs 双向编码", "源端上下文覆盖", "源端每个 h_i 是否同时融合左右两侧语境", "仅单向编码 → 前面词看不到后面词导致消歧困难", "双向编码 (BiRNN) → 每个位置包含完整双侧语义"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：保留旧版 Seq2Seq 仅传最后一个隐藏态 h_T 去生成超长摘要", "wrong": "长文档摘要直接取编码器最后一步向量喂给解码器。", "consequence": "模型几乎只能复述原文最后两句话，开头核心主旨彻底遗忘。", "fix": "在编码器与解码器之间引入交叉注意力（Cross-Attention）或直接改用自回归 Transformer。"},
                    {"title": "翻车坑 ②：混淆“硬对齐”与“软对齐”，导致对齐过程不可微", "wrong": "用不可微的 `argmax` 挑出唯一一个源词送给解码器。", "consequence": "对齐模块梯度被截断，无法通过最终翻译交叉熵端到端联合训练。", "fix": "使用 Softmax 连续概率加权（软注意力），确保端到端可微。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Bahdanau, Cho & Bengio（2015，ICLR / arXiv:1409.0473）", "dataset_task": "【① 任务】WMT'14 英译法（English-to-French）神经机器翻译，重点对比长句（30–50 词）表现。", "baseline": "【② 基线】对比无注意力的定长向量 RNNencdec（Cho et al. 2014）及 Moses 统计机器翻译系统。", "result": "【③ 结果（图 2、表 1）】在 WMT'14 EN-FR 测试集上，标准 RNNsearch-50 达 26.75 BLEU、延长训练 RNNsearch-50* 达 28.45 BLEU，在所测长句区间显著优于无注意力的 RNNencdec。", "env": "【④ 环境】双向 GRU 编码器 + 带加性软对齐的单向 GRU 解码器。", "limitation": "【⑤ 局限】编码器与解码器主干仍为串行 RNN，直到 2017 年 Transformer 才连循环本身一并替换为自注意力。"}]
            }
        },
        "虽然打破了编解码间的定长向量瓶颈，但内部仍依赖串行循环网络（RNN/GRU），未能实现全序列并行训练。",
        "historical", 1, 1, [("05.04", "Transformer 交叉注意力前身")],
        [("D1_representation_architecture", "primary", "both", "仅传递编码器末态 h_T 的定长瓶颈", "保留全部源端隐藏态 + 每步 Softmax 软对齐动态检索 c_t", "首次把“按需动态检索上下文”引入神经网络，直接催生 Transformer。")],
        [("algorithm", "2014 年提出“软注意力”，是连接循环时代与 Transformer 时代的关键桥梁。")],
        "lit_bahdanau_2015_attn"
    ),

    # 11. Mamba / SSM (05.03.04)
    _make_entity(
        "arch_mamba_ssm_2023", "model_architecture", "选择性状态空间模型 (Mamba / SSM)", ["Mamba", "Selective SSM", "S4"],
        2023, "2023-12", "05.03.04",
        "Transformer 自注意力在长序列上存在 O(N²) 预填充计算与不断膨胀的 KV Cache 显存墙；而早期线性 RNN/S4 状态转移矩阵 A, B 固定不变（线性时不变 LTI），无法像注意力那样按内容选择性记住关键 Token、忽略噪声。",
        "让状态空间离散化参数（步长 Δ_t、输入矩阵 B_t、输出矩阵 C_t）直接随当前输入 Token 动态变化（打破 LTI 限制实现内容选择），并设计硬件感知并行扫描算子在 GPU SRAM 内完成 O(N) 线性时间训练与 O(1) 显存步进推理。",
        {
            "what_it_is": "它是近年来最受瞩目的**后 Transformer 线性复杂度序列架构**之一（2023 年底由 Albert Gu 与 Tri Dao 提出），兼具“内容选择性记忆”与“长序列 O(N) 线性扩展 / 推理零 KV Cache”特性。",
            "what_it_does": "训练时通过并行前缀扫描（Parallel Scan）高效处理超长序列；自回归推理时像 RNN 一样只维护一个固定大小的状态向量 h_t，实现恒定内存与高速逐词生成。",
            "block2": {
                "core_question": "Mamba 的选择性离散参数 Δ_t 怎样一边用数学递推 `h_t = Ā_t h_{t-1} + B̄_t x_t` 实现 O(1) 状态更新，一边靠调整 Δ_t 决定“记住新输入还是保留旧状态”？",
                "diagram": "dl_mamba_selective",
                "formula_groups": [{"name": "公式组 1：选择性离散状态空间更新方程", "math_key": "dl_mamba_ssm", "note": "当 Δ_t 很大时 exp(Δ_t A)→0（清空旧记忆写入新输入）；当 Δ_t→0 时 exp(Δ_t A)→1（无损保留历史状态，忽略当前无关噪声）。"}],
                "symbol_table": [
                    ["Δ_t(x_t)", "由当前输入动态生成的离散化时间步长", "充当“内容门控”：决定此刻有多关注当前输入、多快遗忘历史"],
                    ["Ā_t = exp(Δ_t A)", "离散化后的状态衰减矩阵（常用对角矩阵）", "控制上一刻隐藏状态 h_{t-1} 的保留比例"],
                    ["h_t (定长状态)", "压缩至今上下文的固定维度隐状态", "推理期无需随上下文长度线性增长的 KV Cache"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算选择性 SSM 单步状态更新及 Δ_t 对“记忆 vs 遗忘”的调控",
                    "given_data": ["上一刻隐状态 h₀ = 2.0，连续系统衰减率 A = −2.0，当前输入 x₁ = 1.0", "由输入动态预测的离散步长 Δ₁ = 0.5（简化取 B̄₁ = Δ₁·1.0 = 0.5）"],
                    "steps": [
                        "第一步（计算选择性状态转移系数 Ā₁）：Ā₁ = exp(−2.0 × 0.5) = e⁻¹ ≈ 0.3679。",
                        "第二步（执行线性状态空间更新 h₁）：h₁ = Ā₁·h₀ + B̄₁·x₁ = 0.3679 × 2.0 + 0.5 × 1.0 = 0.7358 + 0.5 = 1.2358。",
                        "第三步（对比极小步长 Δ₁=0.05 时的过滤行为）：若当前输入是无用填充词，网络输出小步长 Δ₁=0.05 ⇒ Ā₁ = e⁻⁰·¹ ≈ 0.9048，B̄₁=0.05，则 h₁ ≈ 0.9048×2.0 + 0.05 = 1.8596（几乎完整保留旧记忆 2.0！）。"
                    ],
                    "verification": [
                        "推理显存对比校验：生成第 100,000 个 Token 时，SSM 仅读写定长 h_t（O(1) 状态内存），而标准 Transformer 需遍历 100,000 步 KV Cache。",
                        "印证第一块核心思想：正是让 Δ_t 依赖输入 x_t，才使原本死板的经典控制论状态空间拥有了类似注意力的动态筛选能力。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【表达能力与召回权衡（Gu & Dao, 2023; Jelassi et al., 2024）】Mamba 凭借 O(N) 计算与 O(1) 推理状态在百万级超长序列吞吐上远胜标准注意力；但由于所有历史信息仍必须压缩进有限维度的定长状态 h_t，在“精准逐字复制/大海捞针式多跳键值精确召回（In-context Copying/Recall）”上，纯 SSM 理论上仍弱于保留完整历史 KV 矩阵的 Transformer。",
                    "engineering_rule": "【工程经验】目前业界前沿（如 Jamba、Zamba、Nemotron-H、Mamba-2）越来越倾向于**混合架构（Hybrid Mamba + Attention）**：用大量廉价高速的 Mamba 层承担 80%–90% 的序列建模与局部归纳，再穿插少量全注意力层专门负责精确长程检索召回。",
                    "measured_bound": "【经典实测口径（Gu & Dao, 2023, arXiv:2312.00752）】在合成选择性复制（Selective Copying）与诱导头（Induction Heads，外推至 1M 长度）任务上突破此前 LTI S4 的失败瓶颈；在 The Pile 预训练（最高至 2.8B 参数规模）上达到与同规模强 Transformer（Llama 配方）相当乃至略优的困惑度与下游评估，且推理生成吞吐提升达 4–5×。"
                },
                "control_intro": "设计或选型 Mamba / SSM 架构时的核心工程权衡：",
                "control_table": [
                    ["状态维度 d_state (N)", "压缩记忆容量 vs 速度", "每个通道维护多少维内部状态", "d_state 增大 → 记忆召回容量提升（Mamba-2 用 SSD 结构放大到 64–256）", "过大仍会增加 SRAM 读写压力"],
                    ["纯 SSM vs 混合 Attention 比例", "吞吐 vs 精确召回", "是否每隔若干层插入一层全注意力", "纯 SSM → 极致 O(1) 显存但复杂多跳精准复制略弱", "7:1 或 10:1 混合层 → 兼顾超高吞吐与精确检索"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：误以为 Mamba 在所有任务上都已彻底淘汰 Transformer", "wrong": "在需要从十万字文档里精确逐字提取任意位置随机密钥/代码片段的任务上全盘替换成纯 SSM。", "consequence": "纯定长状态压缩在超高熵精确回忆任务上容易发生信息覆盖丢失。", "fix": "采用“Mamba + 少量 Attention 层”的混合架构。"},
                    {"title": "翻车坑 ②：用纯 PyTorch 朴素 Python 循环实现 Mamba 训练", "wrong": "未调用硬件感知的并行扫描（Selective Scan）CUDA 内核直接跑 for 循环。", "consequence": "不仅无法加速，还会因为频繁读写 HBM 显存而比普通 Transformer 更慢。", "fix": "使用官方 CUDA `selective_scan` 或 Mamba-2 的分块矩阵乘（SSD）实现。"}
                ],
                "evidence_audits": [{"title": "前沿论文审计：Gu & Dao（2023，arXiv:2312.00752）《Mamba》", "dataset_task": "【① 任务】The Pile 语料自回归语言建模（130M–2.8B）、选择性复制、诱导头（外推至 1M）以及 DNA/音频长序列。", "baseline": "【② 基线】对比 H3、Hyena、RetNet、RWKV 与强配方的 Transformer++（RoPE + SwiGLU + FlashAttention-2）。", "result": "【③ 结果】在 2.8B 规模 Pile 预训练上匹配甚至小幅超越 Transformer++，推理生成吞吐提高约 5× 且显存随长度保持恒定。", "env": "【④ 环境】A100 GPU 上使用定制 SRAM 融合并行扫描 CUDA 内核。", "limitation": "【⑤ 局限】在百亿/千亿参数以上超大规模上的精确上下文召回仍常需与少量注意力层混合使用。"}]
            }
        },
        "定长隐藏状态压缩限制了超高熵多跳精确召回能力，纯 SSM 在精细原文逐字检索任务上通常需与少量注意力层混合使用。",
        "open_source", 1, 1, [("05.04", "与 Transformer 互补的线性主干")],
        [("D1_representation_architecture", "primary", "both", "O(N²) 全局注意力与线性增长 KV Cache", "输入依赖的选择性离散状态空间 + 硬件并行扫描", "将训练复杂度降回线性 O(N) 并将自回归推理状态压缩至 O(1)。")],
        [("algorithm", "结合控制论状态空间（S4）与 FlashAttention 硬件感知算子，开启后注意力时代的混合架构浪潮。")],
        "lit_gu_2023_mamba"
    ),

    # 12. GAN (05.05)
    _make_entity(
        "algo_gan_2014", "algorithm_method", "生成对抗网络 (GAN)", ["GAN", "Generative Adversarial Networks"],
        2014, "2014-06", "05.05",
        "早期像素级似然生成模型（如标准 VAE）倾向于把多个可能轮廓平均化，生成的图像高频纹理模糊失真，且难以定义贴近人类视觉锐利感的显式损失函数。",
        "引入生成器 G 与判别器 D 的零和极小极大博弈：不再手写像素距离公式，而是训练判别器 D 区分真样本与 G 造出的假样本，再用 D 的可微判别梯度逼迫 G 学会生成以假乱真的锐利样本。",
        {
            "what_it_is": "它是深度学习时代最早实现**高清晰度照片级图像生成**的对抗博弈框架（2014 年由 Ian Goodfellow 等人提出），用“学出来的判别器”取代了死板的像素级误差。",
            "what_it_does": "生成器 G 把随机噪声 z 映射为伪造样本，判别器 D 对真样本与伪造样本输出真假概率；二者交替优化极小极大目标直至理论均衡。",
            "block2": {
                "core_question": "在 GAN 的零和博弈目标 `V(D, G)` 下，判别器给真样本打 0.8、给假样本打 0.3 时怎样算出本轮目标值，理论纳什均衡点又在哪里？",
                "diagram": "dl_gan_minimax",
                "formula_groups": [{"name": "公式组 1：GAN 极小极大博弈目标函数", "math_key": "dl_gan_game", "note": "判别器 D 试图最大化真实样本对数概率 ln D(x) 与假样本拒真概率 ln(1−D(G(z)))；生成器 G 则试图最小化同一目标。"}],
                "symbol_table": [
                    ["D(x), D(G(z))", "判别器对真实样本与生成样本给出的“为真”概率", "D 希望 D(x)→1 且 D(G(z))→0；G 希望把 D(G(z)) 推向 1"],
                    ["V(D, G)", "判别器与生成器的零和博弈价值函数", "理论上当 G 固定时最优 D 对应衡量 p_data 与 p_g 的 JS 散度"],
                    ["p_g = p_data", "理论全局最优纳什均衡点", "此时判别器完全分不清真假，对所有样本恒输出 D*(x) = 0.5"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算单对样本的 GAN 博弈目标值 V(D, G) 并验证均衡点取值",
                    "given_data": ["1 个真实样本 x 的判别器输出 D(x) = 0.8", "1 个生成样本 G(z) 的判别器输出 D(G(z)) = 0.3"],
                    "steps": [
                        "第一步（计算当前样本对的博弈目标值）：V = ln(D(x)) + ln(1 − D(G(z))) = ln(0.8) + ln(1 − 0.3) = ln(0.8) + ln(0.7) ≈ −0.2231 + (−0.3567) = −0.5798。",
                        "第二步（检验理论最优判别器 D*）：当生成分布 p_g 与真实分布 p_data 完全重合时，最优判别器 D*(x) = p_data / (p_data + p_g) = 0.5。",
                        "第三步（计算均衡点目标值）：将 D = 0.5 代入上式得 V(D*, G*) = ln(0.5) + ln(0.5) = 2 ln(0.5) = −ln(4) ≈ −1.3863。"
                    ],
                    "verification": [
                        "JS 散度对应校验：Goodfellow et al. (2014) 定理 1 证明极大化 V(D, G) 等价于 −ln(4) + 2·JSD(p_data ∥ p_g)；由于 JS 散度 ≥ 0，全局极小值严格为 −ln(4) ≈ −1.3863。",
                        "印证第一块核心思想：正是判别器自适应学出的动态梯度，绕开了像素平均模糊陷阱。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【训练动力学瓶颈】原始 GAN 目标等价于最小化 Jensen-Shannon（JS）散度；当高维真实图像流形与初始生成流形几乎无重叠时，JS 散度恒为常数 ln 2，导致判别器过于强大而生成器梯度彻底消失（促使后续 WGAN 改用 Wasserstein 距离）。此外极大极小非凸博弈极易陷入模式坍塌（Mode Collapse）。",
                    "engineering_rule": "【工程经验】在大规模文生图与通用图像合成上，纯 GAN 已被训练更稳、分布覆盖更全的扩散模型（DDPM/LDM）取代；但在“单步实时超分辨率、图像修复（如 Real-ESRGAN）、以及 VAE/扩散解码器的感知对抗微调损失”中，GAN 判别器依然作为高效高频纹理锐化组件广泛服役。",
                    "measured_bound": "【经典演进口径（Goodfellow et al., 2014; Karras et al., 2019 StyleGAN）】2014 原版在 MNIST/TFD/CIFAR-10 上验证了无显式马尔可夫链的高清晰采样；随后 StyleGAN 系列将高分辨率人脸生成推向逼真极境，但多类别开放域多样覆盖仍逊于现代扩散模型。"
                },
                "control_intro": "训练 GAN 时直接决定是否崩盘的两个关键平衡因子：",
                "control_table": [
                    ["G 与 D 更新步数比及学习率 (TTUR)", "博弈双方实力平衡", "防止 D 过快碾压 G 或 G 钻空子", "D 过强 → G 收不到有效梯度；G 过快 → 只会反复生成同一张能骗过 D 的图（模式坍塌）", "采用谱归一化（Spectral Norm）+ TTUR 双时间尺度学习率稳住博弈"],
                    ["对抗损失形态 (Minimax vs Hinge/WGAN)", "无重叠流形梯度保障", "替换容易饱和的原始 log 损失", "原始 JS 散度在分布不重叠时梯度为零", "WGAN-GP / Hinge Loss 提供几乎处处非零平滑梯度"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：只看生成器损失下降却不知早已发生“模式坍塌”（Mode Collapse）", "wrong": "只监控训练 Loss 曲线就上线，未检查生成样本多样性。", "consequence": "生成器发现只画“同一张最像真猫的图”就能稳骗判别器，于是对所有输入噪声 z 都输出几乎相同的图，多样性归零。", "fix": "引入 Minibatch Discrimination、Feature Matching 或切换至更稳健的扩散模型（DDPM）。"},
                    {"title": "翻车坑 ②：用不带约束的硬零和损失让判别器迅速达到 100% 准确率", "wrong": "判别器容量远大于生成器且不加谱归一化或正则化。", "consequence": "判别器秒辨真假后梯度瞬间趋近于零，生成器永远学不会。", "fix": "对判别器施加 Spectral Normalization、梯度惩罚（R1/GP）或非饱和生成器损失 `−ln D(G(z))`。"}
                ],
                "evidence_audits": [{"title": "奠基论文审计：Goodfellow 等（2014，NIPS / arXiv:1406.2661）《Generative Adversarial Nets》", "dataset_task": "【① 任务】在 MNIST、Toronto Face Database (TFD) 与 CIFAR-10 上验证无推理网络与无马尔可夫链的对抗生成建模。", "baseline": "【② 基线】对比 DBN、Stacked CAE 与 Deep GSN 的 Parzen 窗对数似然估计与视觉锐利度。", "result": "【③ 结果】在无需显式近似概率密度的情况下生成显著更锐利样本，并在理论定理 1–2 中证明了极大极小均衡与 JS 散度等价性。", "env": "【④ 形式】2014 年 NIPS 经典论文（MLP/卷积原型）。", "limitation": "【⑤ 局限】极小极大交替优化极不稳定，易发生模式坍塌与梯度消失，且缺乏内置的对数似然精确评估指标。"}]
            }
        },
        "极小极大博弈训练极其敏感，易出现模式坍塌与振荡不收敛，多类别开放域分布覆盖率逊于扩散模型。",
        "production", 1, 1, [("09.01", "图像增强与感知对抗损失底座")],
        [("D2_task_objective_constraint", "primary", "training", "依赖像素级 MSE/伯努利显式重构似然", "引入可学习的判别器网络构建极小极大零和博弈损失", "跳过难以手工定义的视觉保真公式，直接逼出高频锐利纹理。")],
        [("algorithm", "2014 年 Ian Goodfellow 在酒吧灵感闪现后提出，开启了 2014–2020 年深度图像生成的黄金十年。")],
        "lit_goodfellow_2014_gan"
    ),

    # 13. DDPM (05.05)
    _make_entity(
        "algo_ddpm_2020", "algorithm_method", "去噪扩散概率模型 (DDPM)", ["DDPM", "Diffusion Model"],
        2020, "2020-06", "05.05",
        "GAN 虽能生成锐利图像，但极易模式坍塌、训练极不稳定；而 VAE 直接单步生成又难以避免模糊。人们需要一种既能覆盖全部数据分布、又能稳定训练出超高画质的生成机理。",
        "把生成过程拆成反向逐步去噪的马尔可夫链：前向按固定高斯调度逐步把清晰图像淹没成纯噪声（支持闭式一步跳到任意时刻 t），训练 U-Net/DiT 网络直接回归所加噪声 ε，推理时从纯高斯噪声出发多步迭代去噪还原图像。",
        {
            "what_it_is": "它是引爆现代 AI 绘画、视频与三维生成浪潮的**核心概率生成框架**（2020 年由 Ho, Jain & Abbeel 在 DDPM 中定型简化目标），兼具稳定性与极高分布覆盖度。",
            "what_it_does": "训练时对真实样本一步加噪至随机时刻 t 并最小化预测噪声误差 `‖ε − ε_θ(x_t, t)‖²`；推理时从标准正态纯噪声 x_T 起步，迭代执行去噪步生成高清样本。",
            "block2": {
                "core_question": "为什么 DDPM 前向加噪经过几百步却不需要循环计算，能一步跳到任意时刻 x_t，且训练目标可以直接简化成“预测刚才加了多少噪声 ε”？",
                "diagram": "dl_ddpm_reverse",
                "formula_groups": [{"name": "公式组 1：前向闭式加噪与噪声预测简化损失", "math_key": "dl_ddpm_noise", "note": "利用高斯分布叠加封闭性，任意 t 步结果直接由原图 x₀ 与单次噪声 ε 按 √ᾱ_t 权重线性混合得到。"}],
                "symbol_table": [
                    ["ᾱ_t ∈ (0, 1)", "第 t 步累计保留的原图信号能量比例", "t=0 时 ᾱ₀≈1（清晰原图）；t=T 时 ᾱ_T≈0（近似纯高斯噪声）"],
                    ["ε ~ N(0, I)", "本步注入的标准高斯噪声真值", "正是去噪网络 ε_θ(x_t, t) 在训练时要预测回归的监督标签"],
                    ["L_simple", "预测噪声与真实噪声的均方误差", "Ho et al. (2020) 发现忽略复杂变分权重、直接用纯 MSE 预测噪声画质最优"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 DDPM 一步前向加噪 x_t、预测噪声损失 L_simple 与单步估计 x̂₀",
                    "given_data": ["清晰像素值 x₀ = 2.0，采样时刻 t 的累计信号保留系数 ᾱ_t = 0.64（即 √ᾱ_t = 0.8，√(1−ᾱ_t) = 0.6）", "注入真实噪声 ε = −1.0；去噪网络当前预测噪声 ε_θ(x_t, t) = −0.8"],
                    "steps": [
                        "第一步（计算前向闭式加噪样本 x_t）：x_t = 0.8 × 2.0 + 0.6 × (−1.0) = 1.6 − 0.6 = 1.0。",
                        "第二步（计算简化去噪训练损失 L_simple）：L_simple = (ε − ε_θ)² = (−1.0 − (−0.8))² = (−0.2)² = 0.04。",
                        "第三步（反推预测的干净图像估计 x̂₀）：x̂₀ = (x_t − √(1−ᾱ_t)·ε_θ) / √ᾱ_t = (1.0 − 0.6 × (−0.8)) / 0.8 = 1.48 / 0.8 = 1.85（已逼近真实 x₀ = 2.0）。"
                    ],
                    "verification": [
                        "能量守恒校验：(√ᾱ_t)² + (√(1−ᾱ_t))² = 0.8² + 0.6² = 0.64 + 0.36 = 1.00，保证加噪过程中信号方差平稳过渡到标准正态。",
                        "印证第一块核心思想：正是“闭式一步跳步训练 + 多步平滑去噪推理”的分工，彻底摆脱了 GAN 的脆弱博弈。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【生成质量与推理代价权衡】DDPM 将生成难度均摊到 T 个微步（原生 T=1,000 步），每步只需预测接近高斯的微弱增量，极大提升了训练稳定性与模式覆盖率；但原生推理需串联调用数百上千次神经网络，生成延迟远高于单步 GAN，直接催生了 DDIM、DPM-Solver 与 Flow Matching / Rectified Flow。",
                    "engineering_rule": "【工程经验】工业级图像/视频生成（如 Stable Diffusion、SDXL、Flux、Sora）普遍采用“VAE 隐空间压缩 + DiT/U-Net 扩散 + 少步 ODE/Flow 采样器（20–50 步）+ 无分类器引导（CFG）”组合，避免直接在百万像素空间跑千步推理。",
                    "measured_bound": "【经典实测口径（Ho, Jain & Abbeel, 2020, NeurIPS）】在无条件 CIFAR-10 上取得当时最佳 FID 3.17（Inception Score 9.46），并生成高画质 256×256 CelebA-HQ 与 LSUN 图像，首次证明扩散模型画质可追平乃至超越顶尖 GAN。"
                },
                "control_intro": "使用扩散模型时直接决定画质、多样性与推理速度的核心控制项：",
                "control_table": [
                    ["采样步数与调度器 (DDPM vs DDIM/Flow)", "画质 vs 推理延迟", "从纯噪声还原图像所需的迭代步数", "原生 DDPM 1000 步 → 极慢但分布严谨", "确定性 ODE 采样器（DDIM/DPM-Solver）→ 20–30 步即可出高清图"],
                    ["Classifier-Free Guidance (CFG) 尺度", "文本遵循度 vs 多样性", "放大条件预测与无条件预测的差值方向", "CFG 过小 → 图像不贴合提示词", "CFG 过大 → 色彩过饱和、线条僵硬、多样性下降"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接在千万像素原图空间跑 1,000 步原生 DDPM", "wrong": "未经过隐空间压缩（Latent Diffusion）也未换用快速采样器直接全像素扩散。", "consequence": "单张大图生成耗时数分钟且显存彻底溢出。", "fix": "在 VAE 压缩的隐空间（如 8× 下采样）跑扩散，并配合 20–50 步快速 ODE 采样器或蒸馏一致性模型。"},
                    {"title": "翻车坑 ②：加噪调度终点 SNR 未归零导致生成画面总是偏灰偏亮", "wrong": "线性 β 调度在最后一步 t=T 时 ᾱ_T 仍保留微弱低频均值信号，推理却从纯零均值正态起步。", "consequence": "模型永远无法生成纯黑或纯白极暗极亮场景（总偏向中等灰度）。", "fix": "采用 Zero Terminal SNR（余弦调度或 v-prediction / Flow Matching）修正终点信噪比。"}
                ],
                "evidence_audits": [{"title": "奠基论文审计：Ho, Jain & Abbeel（2020，NeurIPS / arXiv:2006.11239）《DDPM》", "dataset_task": "【① 任务】CIFAR-10 (32×32)、CelebA-HQ (256×256)、LSUN 图像生成质量（FID/IS）与对数似然评测。", "baseline": "【② 基线】对比 StyleGAN2、SNGAN、PixelCNN++ 与 NCSN (Score-based)。", "result": "【③ 结果】无条件 CIFAR-10 取得 SOTA FID 3.17 与 IS 9.46；提出简化噪声预测损失 L_simple 成为行业标准。", "env": "【④ 环境】U-Net 主干 + 1,000 步线性噪声调度。", "limitation": "【⑤ 局限】原生 1,000 步推理极慢，后续由 DDIM、Latent Diffusion (Rombach et al. 2022) 与 DiT/Flow Matching 全面提速。"}]
            }
        },
        "原生多步迭代采样导致推理延迟显著高于单步生成器（GAN），需配合快速 ODE 采样器、隐空间压缩或步数蒸馏。",
        "production", 1, 1, [("09.01", "文生图与视频生成统一机理")],
        [("D2_task_objective_constraint", "primary", "both", "单步对抗博弈或单步高斯解码", "闭式多级加噪 + 简化噪声预测回归 + 多步渐进迭代去噪", "彻底摆脱对抗博弈崩溃，兼顾高画质锐度与全分布覆盖率。")],
        [("algorithm", "在 Sohl-Dickstein (2015) 非平衡热力学启发之上简化定型，成为 AIGC 图像与视频生成核心引擎。")],
        "lit_ho_2020_ddpm"
    ),

    # 14. Scaling Laws (05.06.01)
    _make_entity(
        "paradigm_scaling_pretrain_2020", "concept_theory", "自监督预训练与 Scaling Laws", ["Scaling Laws", "Pretraining", "Chinchilla"],
        2020, "2020-01", "05.06.01",
        "早期深度学习每换一个任务就得重新收集昂贵的人工标注数据并凭直觉拍脑袋定模型大小，无法预测投入十倍百倍算力后模型性能到底能不能继续提升。",
        "通过海量无标注文本的自监督下一个词预测（CLM）或掩码预测（MLM）获得近乎无限的监督信号，并利用“计算量 C、参数量 N、数据量 D”之间的经验幂律（Power-law），在训练前精确规划最优算力配比。",
        {
            "what_it_is": "它是把大语言模型从“手工作坊试错”推向**可预测工业化算力工程**的经验幂律法则（2020 年 Kaplan 等人提出，2022 年 DeepMind Chinchilla 修正最优数据配比）。",
            "what_it_does": "自监督阶段通过遮蔽词元（MLM）或预测下一个词元（CLM）直接从无标注文本构造监督信号；在给定总计算预算 C 时，利用 `C ≈ 6ND` 与经验幂律指导参数规模 N 与训练 Token 数 D 的分配（如 Chinchilla 设置下的 D ≈ 20N 经验配比）。",
            "block2": {
                "core_question": "当手里有固定训练算力预算 C = 6×10²⁰ FLOPs 时，按 Chinchilla 经验等比配比规律（D ≈ 20N）应当训练多大参数量、喂多少数据？",
                "diagram": "dl_scaling_chinchilla",
                "formula_groups": [{"name": "公式组 1：稠密 Transformer 训练算力近似与幂律损失", "math_key": "dl_scaling_cnd", "note": "稠密自回归 Transformer 每训练 1 个 Token 约需 6N 次浮点运算（前向 2N + 反向 4N）；交叉熵损失随 N, D 呈平滑幂律下降直至不可约熵底 E。"}],
                "symbol_table": [
                    ["C ≈ 6 N D", "稠密 Transformer 训练总浮点运算量近似", "N 为非嵌入参数量，D 为训练总 Token 数"],
                    ["D ≈ 20 N", "Chinchilla (2022) 训练最优经验配比", "注意：这是针对“单次训练最低损失”的经验律，若考虑后续海量推理成本常会故意超训小模型"],
                    ["E (不可约损失)", "自然语言本身的固有随机熵下界", "即使参数与数据趋近无穷，文本预测交叉熵也无法降到 0"]
                ],
                "worked_problem": {
                    "problem_title": "完整规划计算题：在固定训练预算 C = 6×10²⁰ FLOPs 下按 Chinchilla 20:1 经验律求最优 N 与 D",
                    "given_data": ["可用总训练计算预算 C = 6 × 10²⁰ FLOPs", "采用经验公式 C ≈ 6 N D 与 Chinchilla 训练最优比例 D ≈ 20 N"],
                    "steps": [
                        "第一步（建立参数 N 的方程）：将 D = 20 N 代入 C = 6 N D，得 6 N (20 N) = 120 N² = 6 × 10²⁰。",
                        "第二步（求解最优参数量 N）：N² = (6 × 10²⁰) / 120 = 5 × 10¹⁸ ⇒ N = √5 × 10⁹ ≈ 2.236 × 10⁹（约 22.4 亿参数）。",
                        "第三步（求解配套训练数据量 D）：D = 20 × 2.236 × 10⁹ ≈ 4.472 × 10¹⁰（约 447 亿 Token）。"
                    ],
                    "verification": [
                        "算力预算回代校验：6 × (2.236 × 10⁹) × (4.472 × 10¹⁰) ≈ 6.00 × 10²⁰ FLOPs，预算严丝合缝。",
                        "工程视角补充校验：若该模型上线后要服务上亿次推理请求（如 LLaMA-3 8B），工业界往往会把 D 故意超训到 15T Token（远超 20:1），以换取推理期更低部署成本。"
                    ]
                }
            },
            "block3": {
                "is_theory": True,
                "boundary": {
                    "theory_scope": "【经验律适用范围】Scaling Laws 描述的是在相同数据分布、架构与优化器超参调度下，**预训练交叉熵损失**随算力/参数/数据平滑下降的宏观规律；具体下游复杂推理或编程能力在特定阈值附近仍可能呈现非线性跃升或受评测指标离散度影响。",
                    "engineering_rule": "【工程经验】用小规模模型（如 100M–1B）做密集网格实验拟合幂律，再外推指导百亿/千亿级大集群唯一一次主训的 LR、Batch Size 与数据配比，避免昂贵的百亿级盲目试错；同时需在训练最优（20:1）与推理最优（Over-training）间做业务权衡。",
                    "measured_bound": "【经典演进口径（Kaplan et al., 2020; Hoffmann et al., 2022 Chinchilla）】Kaplan (2020) 率先跨越 7 个数量级算力验证幂律并误以为参数比数据更重要；Chinchilla (2022) 修正学习率余弦周期后证明：参数 N 与数据 D 应等比例缩放（70B 参数配 1.4T Token 的 Chinchilla 显著击败 280B 参数仅训 300B Token 的 Gopher）。"
                },
                "control_intro": "应用 Scaling Laws 规划预训练集群的两个核心决策杠杆：",
                "control_table": [
                    ["训练最优 vs 推理最优 (Over-training)", "全生命周期总算力分配", "是否把小模型喂入远超 20N 的海量 Token", "严格按 20:1 → 训练最省钱，但大模型线上推理单价极高", "超训小模型（如 8B 训 15T Token）→ 训练变贵但线上高并发推理极大降本"],
                    ["数据质量与去重比例", "幂律斜率 α, β 决定因素", "重复低质数据会快速拉平甚至折断幂律曲线", "盲目堆重复网页 → 算力白烧、损失提前触顶", "高质量合成/去重筛选数据 → 同等算力下等效于放大数倍数据量"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：沿用早期固定衰减长度，用短学习率调度拟合出错误的 Scaling 外推", "wrong": "所有大小模型强行跑同样固定步数而非完整余弦周期终点。", "consequence": "像 Kaplan (2020) 早期那样低估了数据量 D 的权重，造出严重“参数过大、数据喂不饱”的欠训巨兽。", "fix": "采用 Chinchilla 等算力预算对齐的完整学习率衰减周期（或 WSD 梯形调度）来拟合规律。"},
                    {"title": "翻车坑 ②：忽视高质量公共互联网文本的枯竭上限，盲目外推无限数据缩放", "wrong": "以为只要买够 GPU，互联网文本永远取之不尽。", "consequence": "重复同一批语料超过 4–5 个 Epoch 后边际收益急剧衰减（Muennighoff et al. 数据受限缩放律）。", "fix": "转向多模态数据、合成推理数据与代码/教材等高信息密度语料，并转向推理时计算扩展。"}
                ],
                "evidence_audits": [{"title": "奠基论文审计：Kaplan 等（2020，arXiv:2001.08361）《Scaling Laws》", "dataset_task": "【① 任务】WebText2 自回归语言建模跨 7 个数量级算力/参数/数据交叉熵损失拟合。", "baseline": "【② 对比】对比不同深宽比架构、LSTM 与 Transformer 随规模扩大的衰减斜率。", "result": "【③ 结果】发现交叉熵损失与 N, D, C 呈跨越数个数量级的精确幂律关系，且 Transformer 显著比 LSTM 更具扩展效率。", "env": "【④ 形式】2020 年 OpenAI 大规模实证定律论文（随后由 DeepMind Hoffmann et al. 2022 修正学习率调度得出 20:1 Chinchilla 法则）。", "limitation": "【⑤ 局限】幂律直接预测的是测试交叉熵损失，不能直接等价于特定复杂推理任务的零样本准确率曲线。"}]
            }
        },
        "预训练幂律受限于高质量人类文本的存量上限，且纯自回归预测损失的下降并不自动保证模型遵循人类指令与安全偏好。",
        "production", 1, 1, [("06.01", "大模型预训练指导法则")],
        [("D5_data_compute_eval", "primary", "training", "依赖小样本经验拍脑袋定参数与数据量", "C≈6ND 与幂律损失曲线量化指导算力、参数与数据配比", "把千亿级大模型预训练转化为可事先预测预算回报的规模化工程。")],
        [("compute", "2020 年 OpenAI 发现幂律与 2022 年 Chinchilla 修正，直接推动了全球万卡集群预训练竞赛。")],
        "lit_kaplan_2020_scaling"
    ),

    # 15. SFT (05.06.02)
    _make_entity(
        "paradigm_sft_instruct_2022", "algorithm_method", "指令微调 (SFT / InstructGPT)", ["SFT", "Instruction Tuning"],
        2022, "2022-03", "05.06.02",
        "刚做完自监督预训练的基座模型（Base Model）只学会了“顺着网文往下续写”——问它一个问题，它可能会接着编出三个类似问题而不是直接回答，根本不听人类指令。",
        "用精心编写或筛选的高质量（指令 Prompt，示范回答 Response）成对数据继续做有监督训练，并在计算交叉熵损失时**掩码屏蔽掉指令部分**，只让模型学习在给定指令下生成高水准回答的格式与规范。",
        {
            "what_it_is": "它是连接“预训练文字续写基座”与“可用 AI 助手”的**第一道关键后训练对齐桥梁**（2022 年在 InstructGPT 与 FLAN 中全面确立标准范式）。",
            "what_it_does": "输入多轮对话或任务指令示范集，通过掩码交叉熵仅对示范回答 Token 计算梯度，激活基座模型潜在知识并塑造成稳健的问答交互格式。",
            "block2": {
                "core_question": "指令微调（SFT）怎样通过在损失函数中对提问 Prompt 掩码归零、只对示范回答 Response 求交叉熵平均，把续写机器改造成听懂指令的助手？",
                "diagram": "dl_sft_mask",
                "formula_groups": [{"name": "公式组 1：仅针对回答序列 Y 的掩码交叉熵损失", "math_key": "dl_sft_ce", "note": "模型仍像预训练一样看到完整前缀 (x, y_{<t})，但梯度只从回答 Token 集合 Y 产生，防止模型死记硬背用户提问方式。"}],
                "symbol_table": [
                    ["x (Prompt 掩码区)", "用户输入的系统设定、问题与上下文", "前向作为条件输入，计算损失时权重置为 0"],
                    ["Y (Response 监督区)", "人类标注员或强模型编写的示范回答序列", "仅在此区间逐词计算 −ln π_θ(y_t | x, y_{<t}) 损失"],
                    ["|Y|", "示范回答的 Token 总数", "归一化平均，避免损失偏向超长回答样本"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：在“仅对回答计损失”的常见 SFT 配置下计算样本交叉熵",
                    "given_data": ["输入序列共 4 个 Token：前 2 个为指令词（掩码权重 = 0），后 2 个为示范回答词 y₁, y₂", "模型对回答词预测出的条件概率：π_θ(y₁|x) = 0.50，π_θ(y₂|x,y₁) = 0.80"],
                    "steps": [
                        "第一步（屏蔽指令损失）：前 2 个指令 Token 虽然参与前向注意力计算，但损失贡献强制为 0。",
                        "第二步（计算回答区负对数似然）：−ln(0.50) ≈ 0.6931；−ln(0.80) ≈ 0.2231。",
                        "第三步（对有效回答 Token 数 |Y|=2 求平均）：L_SFT = (0.6931 + 0.2231) / 2 = 0.9162 / 2 = 0.4581。"
                    ],
                    "verification": [
                        "概率提升方向校验：当模型把 y₁ 概率从 0.50 提升到 0.90 时，−ln(0.90) ≈ 0.1054，L_SFT 随之降至 0.1643，梯度直接推动模型更准确地生成示范回答。",
                        "印证第一块核心思想：SFT 并非靠几万条数据灌输全新世界知识（知识主要在预训练里），而是用极小代价教会模型“以助手口吻组织并释放已有知识”。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【表面对齐假说（Zhou et al., 2023 LIMA）】实验表明，哪怕仅用 1,000 条高质量多样化示范做 SFT 就能激发出极强的指令遵循能力——说明 SFT 主要学的是回答风格、结构与格式规范，知识本身仍源自预训练阶段。",
                    "engineering_rule": "【工程经验】SFT 数据遵循**“质量与多样性远重于数量”**原则；通常只需训 1–3 个 Epoch 配合较低学习率（如 1e-5 至 2e-5），训多极易过拟合模板并破坏基座原有泛化能力（灾难性遗忘）。",
                    "measured_bound": "【经典实测口径（Ouyang et al., 2022 InstructGPT）】经完整 InstructGPT（SFT + 奖励模型 + PPO RLHF）对齐后的 1.3B 模型，在人类评估员盲评中回答偏好度反超未对齐的 175B GPT-3 基座模型。"
                },
                "control_intro": "执行 SFT 时决定效果上限的两个核心控制点：",
                "control_table": [
                    ["数据去重、格式多样性与真实性", "知识幻觉与模板化控制", "避免全是用同一个 AI 生成的死板排比句式", "低质爬虫问答 → 学出一堆啰嗦套话与幻觉", "精挑覆盖代码、推理、拒答边界的高质量示范 → 少量数据即显著见效"],
                    ["训练轮数 (Epoch) 与学习率", "防止灾难性遗忘", "控制对预训练权重分布的扰动幅度", "Epoch 过多（如 >5 轮）→ 背诵训练答案、通用知识与代码能力退化", "1–3 轮 + 低学习率（且可混入少量预训练回放数据）→ 稳健激发"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：忘记把用户提问 Prompt 部分的 Loss 掩码归零", "wrong": "直接把整段对话拼起来按普通语言模型算全序列交叉熵。", "consequence": "模型把大量容量花在背诵“用户怎么提问”上，甚至在推理时自己替用户接着提问。", "fix": "在 DataCollator 中将 Prompt 部分标签设为 `-100`（PyTorch CrossEntropyLoss 默认忽略索引）。"},
                    {"title": "翻车坑 ②：指望靠 SFT 灌输大量预训练没见过的新事实或超难推理能力", "wrong": "企图用几千条私有冷门知识问答 SFT 让模型凭空记住全部新事实并零幻觉。", "consequence": "SFT 强迫背诵未见过的新事实往往反而诱导模型在遇到相关问法时自信地编造幻觉（Gekhman et al., 2024）。", "fix": "新事实知识应通过预训练注入或外挂检索增强生成（RAG），SFT 专注格式、工作流与边界行为示范。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Ouyang 等（2022，NeurIPS / arXiv:2203.02155）《InstructGPT》", "dataset_task": "【① 任务】在 OpenAI API 真实用户提交的开放指令分布（生成、问答、摘要、改写、代码等）上评测有用性、真实性与无害性。", "baseline": "【② 基线】对比同架构但未经微调的 GPT-3 基座模型（1.3B / 6B / 175B）及少样本提示（Prompting）基线。", "result": "【③ 结果】仅用约 1.3 万条人工示范做 SFT 就已大幅超越未对齐基座；再接 RLHF 后，1.3B InstructGPT 人类偏好胜过 175B GPT-3。", "env": "【④ 环境】GPT-3 系列解码器 + 专业雇佣标注团队与质量一致性审核（IAA ~73%）。", "limitation": "【⑤ 局限】纯 SFT 模仿学习（Behavior Cloning）只能教“好答案长什么样”，无法明确告诉模型“哪种错误/有害回答绝对不能选”，需后续 RLHF/DPO 补齐负反馈。"}]
            }
        },
        "纯模仿学习（SFT）只有正样本示范而缺乏显式负样本惩罚对比，且过度微调易损伤基座模型的通用推理分布。",
        "production", 1, 1, [("06.02", "大模型对齐第一阶段标准工艺")],
        [("D2_task_objective_constraint", "primary", "training", "无区分地预测全部文本下一个词", "对提问掩码、仅在高质量示范回答上计算交叉熵", "以极低数据代价将通用文本续写基座转化为听懂指令的交互助手。")],
        [("algorithm", "2022 年 InstructGPT 与 FLAN 系列奠定了“预训练 + SFT”的大模型标准两阶段范式。")],
        "lit_ouyang_2022_instruct"
    ),

    # 16. RLHF / DPO (05.06.03)
    _make_entity(
        "paradigm_rlhf_dpo_2023", "algorithm_method", "偏好对齐 (RLHF / DPO)", ["RLHF", "DPO", "Preference Alignment"],
        2023, "2023-05", "05.06.03",
        "SFT 只有“好答案示范”，无法利用“两个回答里哪个更好、哪个绝对不能说”的成对比较负反馈；而传统 RLHF 必须额外训练一个独立奖励模型（RM）再跑超参极其敏感的 PPO 强化学习，显存翻倍且训练极易崩溃。",
        "利用 Bradley-Terry 偏好模型与 KL 约束策略最优解之间的解析闭式对偶关系，直接用待优化策略与参考策略的对数概率比充当“隐式奖励”，将三阶段 RLHF 化简为一条纯有监督二元对比损失（DPO）。",
        {
            "what_it_is": "它是现代大模型后训练对齐阶段最具影响力的**离线偏好优化算法**（2023 年由斯坦福 Rafailov 等人提出 DPO），免去了独立的奖励模型与在线强化学习采样。",
            "what_it_does": "包含两条代表路线：① 传统 RLHF 先拟合奖励模型再用 PPO 强化微调；② DPO 跳过奖励模型与 RL 采样，直接输入成对偏好数据（y_w, y_l）用对数概率比拉大好坏回答差距。",
            "block2": {
                "core_question": "DPO 怎样在不训练外部奖励模型也不跑 PPO 的情况下，只靠对比胜出回答 y_w 与落败回答 y_l 的对数概率比，就完成带 KL 约束的偏好对齐？",
                "diagram": "dl_dpo_align",
                "formula_groups": [{"name": "公式组 1：DPO 直接偏好优化目标函数", "math_key": "dl_dpo_loss", "note": "括号内即“胜出回答相对参考模型的隐式奖励”减去“落败回答的隐式奖励”，乘以温度系数 β 后送入逻辑斯蒂二元交叉熵。"}],
                "symbol_table": [
                    ["ln(π_θ / π_ref)", "待训策略相对冻结 SFT 参考模型的对数概率比", "充当每条回答的“隐式奖励 r̂(x, y) / β”"],
                    ["β (KL 惩罚系数)", "控制策略偏离参考模型 π_ref 的保守程度", "β 越大越保守、紧贴原始 SFT 模型；β 过小容易跑偏退化"],
                    ["y_w, y_l", "人类或裁判选出的胜出回答（Chosen）与落败回答（Rejected）", "首次同时利用正反馈推高 y_w 与负反馈压低 y_l"]
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演（本例演示 DPO）：计算单个偏好对 (y_w, y_l) 上的隐式奖励边距与损失值",
                    "given_data": ["KL 约束系数 β = 0.1", "当前策略相对参考模型的对数概率比：胜出回答 ln(π_θ(y_w|x)/π_ref(y_w|x)) = +10.0；落败回答 ln(π_θ(y_l|x)/π_ref(y_l|x)) = −5.0"],
                    "steps": [
                        "第一步（计算带 β 缩放的隐式奖励边距 u）：u = β × [(+10.0) − (−5.0)] = 0.1 × 15.0 = 1.5。",
                        "第二步（计算 Sigmoid 胜率预测 σ(u)）：σ(1.5) = 1 / (1 + e⁻¹·⁵) = 1 / (1 + 0.2231) ≈ 0.8176。",
                        "第三步（计算 DPO 二元对数损失）：L_DPO = −ln(0.8176) ≈ 0.2014。"
                    ],
                    "verification": [
                        "梯度权重直观校验：DPO 梯度权重正比于 (1 − σ(u)) = 0.1824——当模型把好坏回答差距拉得还不够开时（u 小），惩罚权重更大；拉开后权重自动平滑衰减。",
                        "印证第一块核心思想：正是这个闭式换元，让偏好对齐从复杂的 4 模型在线 PPO 简化为 2 模型（策略+参考）的稳定离线训练。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【离线 DPO vs 在线 RLHF/PPO 边界（Xu et al., 2024）】DPO 推导基于当前数据集分布下的解析最优，属于**离线（Off-policy）**偏好对比：如果偏好数据由旧模型生成且与当前训练中模型分布差距过大（分布偏移），或出现两方同时概率一起下降的“概率坍塌”现象，在线探索型 RL（如 PPO / GRPO，尤其是数学代码可验证奖励任务）上限往往更高。",
                    "engineering_rule": "【工程经验】在通用对话风格、安全拒答与摘要偏好对齐上，DPO（及 SimPO/ORPO/迭代式 Online DPO）因极简稳定成为中小团队首选；而在奥数推理、代码生成等可自动判分任务上，结合在线采样与验证器的 **RLVR / GRPO** 成为新一代主力。",
                    "measured_bound": "【经典实测口径（Rafailov et al., 2023, NeurIPS）】在情感控制（IMDb）、TL;DR 摘要（最高 6B）与 Anthropic HH 对话安全对齐任务上，DPO 取得比基于 PPO 的 RLHF 更高的奖励-KL 帕累托前沿，且超参数极其稳定、训练显存与代码复杂度大幅降低。"
                },
                "control_intro": "执行 DPO 偏好对齐最关键的两个工程控制点：",
                "control_table": [
                    ["β 系数与参考模型", "对齐强度 vs 能力保留", "控制偏离 SFT 参考模型的幅度", "β 过小（<0.05）→ 易过拟合偏好对长度偏见、通用知识退化", "β 过大（>0.5）→ 模型几乎不敢改动，对齐效果微弱"],
                    ["偏好对数据来源 (Offline vs On-policy)", "分布一致性", "y_w, y_l 是由别人模型生成的还是当前 SFT 模型自己采样的", "完全离线的他模型数据 → 容易产生分布外奖励作弊", "由当前 SFT 模型采样再打分构造偏好对 → 对齐最稳健"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接拿网上下载的其他模型生成的离线偏好对硬训 DPO", "wrong": "待对齐的是 Qwen/Llama 基座，偏好对里的回答却全由 GPT-4 写成且差距巨大。", "consequence": "因为 y_w, y_l 都不是当前模型自身分布下的采样，DPO 往往会把两者概率同时压低只求相对差增大，导致生成崩溃重复。", "fix": "尽量用待训 SFT 模型自身采样多条回答，经裁判筛选后构成同分布（On-policy）偏好对。"},
                    {"title": "翻车坑 ②：忽略偏好数据里的“长度偏见”（Length Bias）", "wrong": "标注数据中胜出回答普遍比落败回答长 3 倍。", "consequence": "模型迅速学会“只要往死里凑字数就能拿高隐式奖励”，变得极其啰嗦空洞。", "fix": "在长度相当的样本间对比，或改用长度归一化的 SimPO / RPO 损失。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Rafailov 等（2023，NeurIPS / arXiv:2305.18290）《DPO》", "dataset_task": "【① 任务】IMDb 情感可控生成、Reddit TL;DR 文本摘要与 Anthropic Helpful & Harmless 单轮对话对齐。", "baseline": "【② 基线】对比 SFT、Unlikelihood 与两阶段奖励模型 + PPO（RLHF）基线。", "result": "【③ 结果】在摘要和对话任务上以 GPT-4/人类盲评胜率持平甚至超越 PPO，同时免去独立奖励模型与在线 RL 采样调参。", "env": "【④ 环境】Pythia-2.8B 与 GPT-J 6B 规模实验。", "limitation": "【⑤ 局限】纯离线训练在策略分布剧烈偏移或需要长程多步自探索推理（如数学竞赛）时上限不如在线验证器 RL。"}]
            }
        },
        "离线偏好对齐在分布偏移较大或需要多步自主试错探索的复杂推理任务上，上限仍受限于固定静态偏好数据集。",
        "production", 1, 1, [("06.03", "大模型对齐标准方法")],
        [("D2_task_objective_constraint", "primary", "training", "三阶段（RM + 采样 + 脆弱 PPO）在线强化对齐", "用策略与参考模型的对数比作隐式奖励，化简为单步离线对比损失", "消除独立奖励模型与不稳定 PPO 调参，大幅降低偏好对齐工程门槛。")],
        [("algorithm", "2023 年 DPO 提出后迅速普及，随后与在线 RLVR（GRPO）共同构成现代大模型后训练双支柱。")],
        "lit_rafailov_2023_dpo"
    ),

    # 17. Test-Time Compute (05.06.04)
    _make_entity(
        "paradigm_test_time_compute_2024", "concept_theory", "推理时计算扩展 (Test-Time Compute)", ["Test-Time Compute", "CoT Search", "o1-like"],
        2024, "2024-08", "05.06.04",
        "随着高质量互联网预训练语料接近见底，单纯靠堆大训练期参数量 N 与数据量 D（Train-time Scaling）的边际成本越来越高；对于复杂数学、编程和规划难题，模型只用单次前向直觉作答（System 1）极易一步算错全盘皆输。",
        "将算力扩展维度从“训练前参数规模”转移到“推理阶段思考预算”：允许模型在作答前消耗更多思考 Token、多路径并行采样或借助过程奖励验证器（PRM）执行树搜索与自我修正（System 2），用推理时长换取高难度推理上限跃升。",
        {
            "what_it_is": "它是继预训练 Scaling Laws 之后开启大模型第二条增长曲线的**推理端算力扩展范式**（2024 年由 Snell 等人系统量化，并在 OpenAI o1 / DeepSeek-R1 中实现工业爆发）。",
            "what_it_does": "面对不同难度问题动态分配推理计算预算：简单题直接秒答，难题则触发长思维链自我反思、并行 Best-of-N 采样或过程验证器引导的束搜索。",
            "block2": {
                "core_question": "当小模型单次解答一道复杂数学题的准确率只有 p = 0.40 时，如果允许在推理期并行探索 N = 4 条独立思路并由理想验证器挑出正确解，求解成功率上限能跳升到多少？",
                "diagram": "dl_ttc_search",
                "formula_groups": [{"name": "公式组 1：独立多路采样命中上界（Pass@N 理想模型）", "math_key": "dl_ttc_bon", "note": "在理想独立同分布假设下，只要 N 条采样路径中不是全部同时犯错，理想验证器就能捕获正确答案；真实工程中受路径相关性与验证器精度制约。"}],
                "symbol_table": [
                    ["p ∈ (0, 1)", "模型单次直接作答的成功概率", "反映基座模型在单次推理预算下的基础能力"],
                    ["N (推理采样预算)", "允许生成的独立候选推理路径条数", "代表推理阶段多投入的并行计算倍数"],
                    ["Pass@N", "至少有一条路径给出正确答案的概率上界", "对应“有理想验证器”下的理论上限；实际需靠 PRM 或多数投票逼近"]
                ],
                "worked_problem": {
                    "problem_title": "完整对比计算：计算 p = 0.40 在 N = 4 路推理采样下的 Pass@4 上界（含独立性条件说明）",
                    "given_data": ["某小参数推理模型单次解答某中等难度竞赛题的正确率 p = 0.40", "推理阶段放宽预算至 N = 4 条候选思考路径（教学上暂按近似独立采样计算上限）"],
                    "steps": [
                        "第一步（计算单条路径失败概率）：1 − p = 1 − 0.40 = 0.60。",
                        "第二步（计算 4 条路径全部同时失败的概率）：(1 − p)⁴ = 0.60⁴ = 0.1296（12.96%）。",
                        "第三步（计算至少命中 1 条正确解的 Pass@4 上界）：Pass@4 = 1 − 0.1296 = 0.8704（87.04%，相对单次 40% 翻倍以上）。"
                    ],
                    "verification": [
                        "真实工程边界校验：注意 87.04% 依赖“近似独立采样”与“理想验证器（Oracle）”两个强前提——实际生成路径之间存在相关性（同一思维误区可能重复出现），且必须依赖过程奖励模型（PRM）或代码单元测试等真实信号来准确挑出对的那一条。",
                        "印证第一块核心思想：正是这种把单次失误率通过并行验证指数压低的能力，使小模型在推理期配足算力后得以反超参数大数倍的直觉模型。"
                    ]
                }
            },
            "block3": {
                "is_theory": True,
                "boundary": {
                    "theory_scope": "【推理算力 vs 参数规模权衡（Snell et al., 2024）】研究发现推理时计算扩展的效果**高度依赖问题难度**：在极简单或模型完全不懂的极端难题上硬加推理预算收益有限；而在“模型有一定基础但一步易算错”的中高难度问题上，最优分配推理算力（PRM 树搜索 + 自我修正）可让 14× 更小参数的模型反超只做单次前向的大模型。",
                    "engineering_rule": "【工程经验】并非所有请求都要拉满长思考！生产系统应根据提示词难度先做路由（Difficulty Routing）：日常闲聊与简单提取直出（低延迟低成本），数学、架构设计、代码排错才触发长 CoT 或多路验证；且代码与数学优先结合沙盒执行器（Compiler/Unit Test）提供可执行验证信号。",
                    "measured_bound": "【经典实测口径（Snell et al., 2024, arXiv:2408.03314）】在 MATH 数学竞赛基准上，针对 PaLM-2/Llama 系列验证：当使用过程奖励模型（PRM）配合 Lookahead Search 树搜索或迭代修正，在相同总 FLOPs 预算下，把算力投向推理期搜索在约 4× 算力优势区间超越“参数扩大 14× 的单次推理模型”。"
                },
                "control_intro": "部署推理时计算扩展系统时的核心权衡点：",
                "control_table": [
                    ["Parallel (Best-of-N/树搜索) vs Sequential (长 CoT 反思)", "两种推理算力分配", "并行多路挑优 vs 单路长链自我验算纠错", "简单/中等题多路并行挑优更稳", "高难多步问题结合长链自我验证与回溯收益更大"],
                    ["外部验证器可靠性 (ORM/PRM vs 沙盒)", "防多数错误共振", "靠语言打分模型还是靠代码编译器/数学证明器筛选", "纯语言投票 → 若模型普遍有同一误解会投出一致错答案", "接入单元测试或形式化验证器 → 零幻觉精准锁死正确解"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：对所有日常简单问答无差别开启超长思考链（Overthinking）", "wrong": "问“今天星期几”或“翻译这句话”也强制模型生成几千字思考过程再回答。", "consequence": "首字/全句延迟飙升至数十秒、推理 Token 账单翻十倍，有时过度思考反而把本来会的简单常识绕晕。", "fix": "引入轻量难度分类器或自适应思考预算控制（Reasoning Effort）。"},
                    {"title": "翻车坑 ②：缺乏可靠验证器时误以为 Pass@N 就等于实际准确率", "wrong": "看到 64 次采样里有 1 次做对了（Pass@64 高），就以为系统已经具备该能力。", "consequence": "实际单次上线时，如果多数投票或打分器挑不出那对的 1 条，真实用户拿到手的依然是错的 63 条之一。", "fix": "结合可验证环境反馈（代码运行/形式化校验）或经过强化学习训练出自带内化反思能力的长 CoT 模型（如 R1 范式）。"}
                ],
                "evidence_audits": [{"title": "前沿论文审计：Snell 等（2024，arXiv:2408.03314）《Scaling LLM Test-Time Compute Optimally》", "dataset_task": "【① 任务】在 MATH 竞赛数学数据集上按题目难度分档（Level 1–5）系统对比不同推理算力分配策略。", "baseline": "【② 基线】对比单次贪心/Majority Voting 基线以及参数规模更大但仅用单次推理（14× 参数）的大模型。", "result": "【③ 结果】按题型难度自适应分配 PRM 树搜索与迭代修正，使小模型在等价总算力下于部分难度区间显著反超 14× 参数基座模型。", "env": "【④ 形式】2024 年 UC Berkeley / Google DeepMind 系统实证论文。", "limitation": "【⑤ 局限】依赖高质量过程奖励模型（PRM）或外部验证环境，且长思考会显著增加交互首字外延迟与推理成本。"}]
            }
        },
        "显著增加交互推理延迟与 Token 成本，且无客观外部验证器（如代码/数学测试）时，开放域主观问题较难稳健放大收益。",
        "production", 1, 1, [("06.04", "新一代推理大模型核心范式")],
        [("D5_data_compute_eval", "primary", "runtime", "算力全部押注在训练期堆参数、推理期仅单次前向", "在推理阶段动态分配长链思考、多路径搜索与验证算力", "在训练语料趋紧后开辟出以“推理时间换取推理智力上限”的新缩放维度。")],
        [("compute", "2024 年起与强化学习内化推理（o1 / DeepSeek-R1）结合，成为突破复杂数理与编程天花板的新引擎。")],
        "lit_snell_2024_ttc"
    ),

    # 18. LoRA & Quantization (05.07)
    _make_entity(
        "algo_lora_quant_2021", "algorithm_method", "低秩适配与权重量化 (LoRA & Quantization)", ["LoRA", "QLoRA", "Quantization"],
        2021, "2021-06", "05.07",
        "千亿参数大模型全量微调需要保存完整 FP32 优化器状态与梯度，动辄耗费数百 GB 多卡显存；每为新业务微调一个专属模型就得存一套完整百 GB 权重副本，存储与部署成本极高。",
        "基于“微调权重改变量具有极低内在秩”的洞察，冻结原模型全部庞大权重 W₀（并可进一步量化为 4-bit 压缩存储），仅在旁路串联两个极窄的低秩分解矩阵 B·A 进行训练，推理时再将 B·A 无损合并回 W₀ 实现零额外延迟。",
        {
            "what_it_is": "它是让大模型走向**单卡微调、多租户轻量化部署**的工业标准参数高效微调与压缩技术（2021 年微软 Hu 等人提出 LoRA，2023 年 Dettmers 等人结合 4-bit 量化扩展为 QLoRA）。",
            "what_it_does": "训练期冻结主干矩阵 W₀（仅做前向只读），只更新极小的低秩旁路矩阵 A 和 B 从而压低 99% 以上的优化器状态显存；推理期把 ΔW = (α/r)BA 加回 W₀ 做到零额外计算开销。",
            "block2": {
                "core_question": "面对一个 4096×4096 的 Transformer 线性层矩阵，秩 r = 8 的 LoRA 旁路怎样把可训练参数压低到原来的 0.39%，再结合 4-bit 量化能省下多少主权重显存？",
                "diagram": "dl_lora_lowrank",
                "formula_groups": [{"name": "公式组 1：LoRA 低秩旁路分解与参数量公式", "math_key": "dl_lora_upd", "note": "初始化时令 A 为高斯随机、B 为全零，确保训练起步第 0 步时 ΔW = B·A = 0 完全不破坏原模型行为；矩阵分解把 d×k 参数降为 r(d+k)。"}],
                "symbol_table": [
                    ["W₀ ∈ ℝ^(d×k)", "完全冻结的预训练主干权重矩阵", "训练时不求梯度、不存 Adam 状态，还可安全量化为 4-bit (QLoRA)"],
                    ["r (LoRA 秩)", "低秩瓶颈宽度（通常取 4, 8, 16, 64）", "远小于矩阵原维度 d, k（如 8 ≪ 4096），直接决定可训练参数量与拟合容量"],
                    ["α / r", "旁路输出固定缩放常数", "调整 rank r 时保持学习率稳定，避免重新大调超参"]
                ],
                "worked_problem": {
                    "problem_title": "完整对比计算：在 4096×4096 线性层上计算全量微调 vs r=8 LoRA 参数量及 4-bit 主权重显存节省",
                    "given_data": ["Transformer 单层投影矩阵维度 d = 4096，k = 4096", "全量微调使用 FP16 存储（2 字节/参数）；LoRA 设秩 r = 8；4-bit 量化主权重按 0.5 字节/参数计（忽略少量量化缩放元数据）"],
                    "steps": [
                        "第一步（计算全量微调矩阵参数与 FP16 权重显存）：Params_full = 4096 × 4096 = 16,777,216（约 16.78M）；FP16 权重占 16,777,216 × 2B ≈ 33.55 MB（若算上全量 Adam 优化器状态还将再翻数倍）。",
                        "第二步（计算 r = 8 LoRA 旁路可训练参数与压缩比）：A 为 4096×8，B 为 8×4096，Params_LoRA = 8 × (4096 + 4096) = 65,536；占比仅为 65,536 / 16,777,216 = 0.00390625（0.39%，参数直降 256×！）。",
                        "第三步（计算单矩阵纯 4-bit 权重估算）：仅看该单矩阵纯 4-bit 存储约为 16,777,216 × 0.5B ≈ 8.39 MB（相比 FP16 约 33.55 MB 节省 75%）；注意这是单矩阵纯权重估算，完整训练显存还需计入量化缩放元数据、前向激活与优化器状态。"
                    ],
                    "verification": [
                        "推理零开销校验：在非量化合并部署中，推理前直接预先算出 W_merged = W₀ + (α/r)BA，前向计算量与原模型 100% 一致，没有任何额外延迟。",
                        "印证第一块核心思想：正是低秩适配砍掉了 99.6% 的优化器状态、量化砍掉了 75% 的只读基座显存，才让百亿大模型得以飞入单张消费级显卡微调。"
                    ]
                }
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【低秩适配容量边界（Biderman et al., 2024 LoRA Learns Less and Forgets Less）】LoRA 极其擅长风格调整、格式遵循与特定领域任务适配，且对基座原有知识遗忘极少；但在需要注入大量全新知识或跨语言连续预训练等“高秩全面重写”场景下，极低秩（如 r=4/8）拟合能力上限仍不如全量微调（需调大秩 r 并覆盖全部 MLP 线性层）。",
                    "engineering_rule": "【工程经验】实际微调切忌只给 Attention 的 `q_proj, v_proj` 加 LoRA——现代实践（如 QLoRA 论文验证）强烈建议将 LoRA 挂载到**所有线性投影层（Q/K/V/O + MLP Gate/Up/Down）**以逼近全量微调效果；推理端则广泛结合 AWQ / GPTQ / FP8 权重量化降低显存带宽瓶颈。",
                    "measured_bound": "【经典实测口径（Hu et al., 2021; Dettmers et al., 2023 QLoRA）】Hu et al. (2021) 在 GPT-3 175B 上用 LoRA 将可训练参数减少 10,000×（GPU 显存降 3×），在 WikiSQL 与 MNLI 等任务上达到持平甚至略优全量微调的准确率；QLoRA (2023) 进一步借助 4-bit NF4 量化使 65B 大模型微调首次塞进单张 48GB GPU。"
                },
                "control_intro": "应用 LoRA 与权重量化时的两个核心控制杆：",
                "control_table": [
                    ["挂载层范围与秩 r", "拟合容量 vs 显存", "只挂注意力 Q/V 还是全挂含 MLP 全部线性层", "仅挂 Q/V → 复杂指令与代码能力上限明显掉点", "全线性层挂载 + r=16~64 → 几乎追平全量微调"],
                    ["量化精度 (FP8 / INT4) 与激活保护", "压缩率 vs 离群值掉点", "大模型线性层存在少数极大激活离群通道（Outliers）", "粗糙全局 INT4 量化 → 离群值压垮其余普通权重精度崩盘", "分组量化 (Group-wise) / AWQ 保护显著通道 → 4-bit 几乎无损"]
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：微调时只给 Q 和 V 两个矩阵加 LoRA，遗漏占比最大的 MLP 层", "wrong": "直接套用 2021 年老代码默认配置 `target_modules=['q_proj', 'v_proj']` 微调现代 Llama/Qwen。", "consequence": "MLP 层（FFN）占模型总参数约 2/3，完全不更新导致复杂领域推理微调效果远不如全量微调。", "fix": "在现代架构中将 LoRA 应用到所有线性层（含 `k_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`）。"},
                    {"title": "翻车坑 ②：对极小模型（< 1B）或复杂数学推理任务施加强 INT4 权重量化", "wrong": "不经精度校准直接把 0.5B 小模型或高精度数学长链模型压成 INT4。", "consequence": "小模型本身冗余度极低，4-bit 量化噪声会严重破坏长程多步推理稳定性（数学准确率暴跌）。", "fix": "小模型尽量保持 FP16/BF16 或 FP8；必须 INT4 部署时采用 AWQ/GPTQ 校准集保护关键激活通道。"}
                ],
                "evidence_audits": [{"title": "经典论文审计：Hu 等（2022，ICLR / arXiv:2106.09685）《LoRA》", "dataset_task": "【① 任务】在 RoBERTa、DeBERTa、GPT-2 与 GPT-3 175B 上评测 GLUE、WikiSQL、MNLI 与摘要微调。", "baseline": "【② 基线】对比全量微调（Full Fine-tuning）、Prefix-Tuning、Adapter 层（串联引入推理延迟）与 BitFit。", "result": "【③ 结果】GPT-3 175B 可训练参数减少 10,000 倍，显存降为 1/3，效果持平或略超全量微调且合并后推理零延迟。", "env": "【④ 环境】微软大规模语言模型微调实验。", "limitation": "【⑤ 局限】在需要注入海量新事实的持续预训练场景中拟合容量仍受秩限制；随后 Dettmers et al. (2023) 用 4-bit QLoRA 进一步压低基座只读显存。"}]
            }
        },
        "极低秩更新在需要大面积注入全新知识的任务上拟合上限仍逊于全量微调，且激进低比特量化对小模型及精密推理存在精度损失风险。",
        "production", 1, 1, [("06.02", "大模型低成本定制与端侧部署底座")],
        [("D5_data_compute_eval", "primary", "both", "更新并存储整套 FP32/FP16 参数与优化器状态", "冻结/量化基座主干 W₀ + 仅更新极窄低秩旁路 B·A（推理可合并）", "将百亿模型微调门槛从多机多卡拉低至单卡消费级显存，实现零延迟多租户切换。")],
        [("economy", "2021 年 LoRA 与 2023 年 QLoRA 共同引爆了开源大模型微调生态的全面普及。")],
        "lit_hu_2021_lora"
    ),

]

RELATIONS = [
    ("rel_perceptron_to_bp", "algo_perceptron_1958", "algo_backprop_1986", "evolves_to", 1,
     "突破单层 XOR 局限走向多层训练", "单层感知机画不出 XOR 非线性边界，多层隐藏层又怎么分配误差？",
     "单层感知机证明了样本纠错学习的可行性，但受限于单超平面；反向传播沿计算图链式传递梯度，打通了多层隐藏层训练。", "{}"),
    ("rel_bp_to_bn", "algo_backprop_1986", "algo_batchnorm_2015", "improves", 1,
     "稳定深层梯度分布", "深层激活尺度漂移导致训练慢怎么办？",
     "BatchNorm 在反向传播主干上标准化层间激活并平滑优化地形，允许更大学习率。", "{}"),
    ("rel_bp_to_adam", "algo_backprop_1986", "algo_adam_2014", "improves", 1,
     "分参数自适应更新", "统一学习率在稀疏与深层网络震荡怎么办？",
     "Adam 为 BP 算出的梯度引入一阶动量与二阶矩缩放，实现分参数自适应步长。", "{}"),
    ("rel_bp_to_cnn", "algo_backprop_1986", "arch_cnn_lenet_1998", "depends_on", 1,
     "端到端梯度训练", "如何自动学出共享卷积核参数？",
     "LeNet-5 通过端到端反向传播自动联合学习卷积核权重与分类器参数。", "{}"),
    ("rel_cnn_to_resnet", "arch_cnn_lenet_1998", "arch_resnet_2015", "evolves_to", 1,
     "突破深度退化壁垒", "为什么卷积堆到 50+ 层反而变差？",
     "ResNet 在卷积主干之上引入恒等残差跳跃连接，改善百层以上网络优化。", "{}"),
    ("rel_bp_to_rnn", "algo_backprop_1986", "arch_rnn_bptt_1990", "depends_on", 1,
     "时间展开反向传播", "如何把梯度传向任意长度的时间序列？",
     "Elman RNN 沿时间轴展开循环隐藏态，利用 BPTT 训练序列依赖。", "{}"),
    ("rel_rnn_to_lstm", "arch_rnn_bptt_1990", "arch_lstm_1997", "improves", 1,
     "细胞传送带防衰减", "普通 RNN 跨十几步梯度就消失怎么破？",
     "LSTM 在普通 RNN 基础上引入加法细胞态传送带与门控，缓解长程梯度衰减。", "{}"),
    ("rel_lstm_to_seq2seq", "arch_lstm_1997", "arch_seq2seq_bahdanau_2014", "evolves_to", 1,
     "软对齐打破定长瓶颈", "整句压成一个向量导致长句失真怎么办？",
     "Bahdanau 在循环编解码间引入软对齐注意力，按需检索源端全部隐藏态。", "{}"),
    ("rel_seq2seq_to_transformer", "arch_seq2seq_bahdanau_2014", "arch_transformer_2017", "evolves_to", 1,
     "全并行自注意力取代循环", "怎么彻底摆脱时间步串行训练瓶颈？",
     "Transformer 抛弃循环主干，只用全局缩放点积自注意力实现训练全序列并行。", "{}"),
    ("rel_resnet_to_transformer", "arch_resnet_2015", "arch_transformer_2017", "composes", 0,
     "复用残差直通骨架", "深层注意力堆叠如何稳住梯度？",
     "Transformer 编码器与解码器的每个子层均直接复用 ResNet 奠定的残差连接（x + Sublayer(x)）。", "{}"),
    ("rel_transformer_to_mamba", "arch_transformer_2017", "arch_mamba_ssm_2023", "contrasts_with", 1,
     "线性复杂度新探索", "全注意力 O(N²) 显存墙和 KV Cache 怎么破？",
     "Mamba 用输入选择性离散状态空间实现 O(N) 线性扫描训练与 O(1) 状态推理。", "{}"),
    ("rel_bp_to_vae", "algo_backprop_1986", "algo_vae_2013", "depends_on", 1,
     "重参数化打通梯度", "普通采样无法直接提供路径梯度怎么训？",
     "VAE 借助重参数化技巧使随机采样过程可微，沿用反向传播优化 ELBO。", "{}"),
    ("rel_vae_vs_gan", "algo_vae_2013", "algo_gan_2014", "contrasts_with", 1,
     "对抗博弈解决模糊", "像素级重构似然图像偏模糊怎么破？",
     "GAN 放弃显式似然，改用判别器对抗博弈逼出锐利纹理，但更易模式坍塌。", "{}"),
    ("rel_vae_to_ddpm", "algo_vae_2013", "algo_ddpm_2020", "contrasts_with", 1,
     "变分目标联系与扩散路线", "如何兼顾训练稳定性、全分布覆盖与高清画质？",
     "DDPM 与 VAE 同享变分下界思想联系，但源自非平衡热力学扩散前史（Sohl-Dickstein 2015），通过多步去噪稳定生成高画质样本。", "{}"),
    ("rel_transformer_to_scaling", "arch_transformer_2017", "paradigm_scaling_pretrain_2020", "evolves_to", 1,
     "算力与数据幂律缩放", "Transformer 底座上怎样科学规划百亿级训练？",
     "Scaling Laws 发现 Transformer 预训练损失随算力、参数与数据呈平滑幂律下降。", "{}"),
    ("rel_scaling_to_sft", "paradigm_scaling_pretrain_2020", "paradigm_sft_instruct_2022", "evolves_to", 1,
     "从续写转为听懂指令", "预训练基座只会续写网文不直接回答怎么办？",
     "SFT 通过对提问掩码、仅监督示范回答的微调，把续写基座塑造成助手。", "{}"),
    ("rel_sft_to_dpo", "paradigm_sft_instruct_2022", "paradigm_rlhf_dpo_2023", "improves", 1,
     "引入成对偏好负反馈", "只有正样本示范不知道哪些坏回答不能说怎么破？",
     "RLHF/DPO 利用成对偏好对比与 KL 约束，同时推高好回答、压低坏回答。", "{}"),
    ("rel_dpo_to_ttc", "paradigm_rlhf_dpo_2023", "paradigm_test_time_compute_2024", "contrasts_with", 1,
     "训练对齐 vs 推理期预算对照", "后训练改写模型权重，与推理期增加思考预算有何不同？",
     "RLHF/DPO 在训练阶段重塑策略权重分布；Test-Time Compute 则在推理阶段动态分配长思考与验证搜索预算。", "{}"),
    ("rel_transformer_to_lora", "arch_transformer_2017", "algo_lora_quant_2021", "improves", 1,
     "单卡低秩微调与压缩", "百亿参数模型全量微调显存爆炸怎么办？",
     "LoRA 冻结并可量化主干权重，只训极窄低秩旁路 B·A 并将优化器显存压降百倍。", "{}"),
]

BENCHMARKS = [
    ("arch_cnn_lenet_1998", "lit_lecun_1998_lenet", "MNIST 手写数字识别（60k 训练 / 10k 测试）", "Test Error (%)",
     "线性分类器 / 全连接 MLP", "~4.5%–12%", "0.95%（无畸变）/ 0.8%（加畸变）", "1998 CPU 20 轮迭代", "benchmark", "Proc. IEEE 1998 第 IV-B 节实测"),
    ("arch_resnet_2015", "lit_he_2016_resnet", "ImageNet-1k 图像分类（1000 类）", "Top-5 Error (%)",
     "Plain-34 / VGG-16", "VGG-16: 6.8%+", "ResNet-152 验证集 10-crop 5.71%（表3）/ 验证集 4.49%（表4）/ 测试集集成 3.57%（表5）", "8 GPUs", "benchmark", "CVPR 2016 表 3–5"),
    ("arch_transformer_2017", "lit_vaswani_2017_transformer", "WMT 2014 英译德 / 英译法", "BLEU",
     "ConvS2S / GNMT+RL 集成", "26.36 (EN-DE)", "28.4 (EN-DE) / 41.8 (EN-FR)", "8×NVIDIA P100 3.5 天", "benchmark", "NIPS 2017 表 2"),
    ("algo_ddpm_2020", "lit_ho_2020_ddpm", "CIFAR-10 无条件图像生成", "FID (越低越好)",
     "StyleGAN2 / NCSN", "NCSN: 25.32", "DDPM: 3.17 (IS 9.46)", "1,000 步扩散", "benchmark", "NeurIPS 2020 表 1"),
    ("arch_mamba_ssm_2023", "lit_gu_2023_mamba", "The Pile 预训练语言建模（2.8B）", "Perplexity / 吞吐",
     "Transformer++ (2.8B)", "持平基线", "匹配甚至略优 Transformer++，生成吞吐约 5×", "A100 集群", "benchmark", "arXiv:2312.00752 第 4 节"),
    ("algo_lora_quant_2021", "lit_hu_2021_lora", "GPT-3 175B 下游任务微调", "可训练参数 / 显存",
     "Full Fine-Tuning", "175B 参数 / 1.2TB 显存", "参数降 10,000× / 显存降 3×，WikiSQL/MNLI 持平或略优", "单机多卡", "benchmark", "ICLR 2022 表 2–4"),
]

GLOSSARY = [
    ("term_vanishing_grad", "梯度消失与爆炸 (Vanishing/Exploding Gradients)", "optimization",
     "深层或长序列反向传播时因导数连乘导致梯度指数衰减归零或发散的现象。",
     "促使 ReLU、BatchNorm、LSTM 细胞传送带与 ResNet 恒等跳跃连接相继诞生。", "none"),
    ("term_inductive_bias", "归纳偏置 (Inductive Bias)", "architecture",
     "模型架构预先内置的关于数据结构的先验假设（如 CNN 的局部平移等变性）。",
     "决定模型在有限数据下的泛化效率与适用边界。", "none"),
    ("term_self_attention", "自注意力 (Self-Attention)", "architecture",
     "让序列中每个位置直接计算与所有其他位置相关性并加权聚合的并行算子。",
     "是 Transformer 替代循环与卷积成为大模型通用底座的核心。", "none"),
    ("term_reparameterization", "重参数化技巧 (Reparameterization Trick)", "generative",
     "把随机采样改写为“确定性参数 + 外部独立噪声”的等价变换，以提供低方差路径梯度。",
     "2013 年 VAE 论文的关键突破，让概率生成模型也能直接用 SGD 端到端训练。", "none"),
]

ENTITY_GLOSSARY = [
    ("algo_backprop_1986", "term_vanishing_grad"),
    ("arch_rnn_bptt_1990", "term_vanishing_grad"),
    ("arch_resnet_2015", "term_vanishing_grad"),
    ("arch_lstm_1997", "term_vanishing_grad"),
    ("arch_cnn_lenet_1998", "term_inductive_bias"),
    ("arch_transformer_2017", "term_self_attention"),
    ("algo_vae_2013", "term_reparameterization"),
]

DL_PLANET_STORY = {
    "title": "深度学习与神经架构演进史：从神经元逻辑模型到基础模型缩放与推理扩展",
    "guide": {
        "problem": "如何从数据中学出有效的层级表征，并使深层与长序列网络的训练优化、泛化能力与计算规模变得可控？",
        "routes": "神经元与多层起源（1943–1986）→ 路线分化（优化稳态 / 深层残差 / 门控序列 / 并行演进的生成模型）→ 注意力与规模化（Transformer / Scaling / 对齐 / LoRA）→ 长上下文与推理预算（Mamba / TTC）",
        "start_hint": "已全面补齐 05.01–05.07 全分支共 18 个 V1.0 节点。导语与第一章先交代神经网络从何而来，随后沿四章主线展开并配备两个实时实验室。"
    },
    "lead": "导语（神经网络是怎么被提出来的）：20 世纪 40 年代，神经生理学已经观察到生物神经元具有“全有或全无”（all-or-none）的脉冲发放特性——当上游突触传来的兴奋信号叠加超过一定阈值（且未被抑制性突触阻断）时，神经元就会被激活并向下游传递信号。1943 年，神经生理学家 Warren McCulloch 与逻辑学家 Walter Pitts 提出了一个跨学科设想：既然大脑是靠无数这样的神经元协作思考的，能不能把单个神经元抽象成一个数学“阈值逻辑单元”，再把一个单元的输出接成另一个单元的输入？他们证明，只要把这些简化单元按特定结构连成“网络”，就能实现任意命题逻辑运算——这就是人工神经网络最初的由来：它不是凭空发明的数学技巧，而是试图用形式逻辑解释大脑神经活动如何产生计算与推理的产物。\n\n不过，McCulloch–Pitts 模型有一个致命限制：它的连接结构是固定写死的，必须靠人手工设计连线才能算出特定逻辑。1955 年，McCarthy、Minsky 等人在达特茅斯人工智能研究提案中正式把“神经元网络（Neuron Nets）”列入早期 AI 核心议程，追问“如何组织一组假想神经元来形成概念”。随后在 1958 年，心理学家 Frank Rosenblatt 吸收大脑突触可塑性与概率组织思想，提出了“感知机（Perceptron）”：不再把连接写死，而是给每条输入连线配上可调节的实数权重，并设计了纠错学习规则——每当模型判错样例，就自动微调权重，让网络第一次真正具备了“从经验中学习”的能力。\n\n但单层感知机很快撞上了表达能力的边界。设想一个正方形四个顶点交错着两类颜色的点（即异或 XOR 问题）：单层感知机本质上只是在空间里画一条直线（超平面）来做切分，无论怎么调权重，单条直线永远分不开对角线同色的四点；只有把多个简单判断叠成多层网络——先由中间层提取组合特征，再由输出层汇总判决——才能刻画复杂的非线性边界。然而多层结构立刻引出了更棘手的“信用分配难题”：当多层网络最后答错时，误差究竟是由前面哪一层、哪一条连接造成的？每一层的权重又该朝哪个方向调？这一难题直到 1986 年才随着反向传播的推广迎来突破。",
    "chapters": [
        {
            "id": "ch1_dl_origin_bias",
            "refs": [
                {"title": "McCulloch & Pitts (1943) A Logical Calculus of Nervous Activity", "url": "https://www.cs.cmu.edu/~./epxing/Class/10715/reading/McCulloch.and.Pitts.pdf"},
                {"title": "McCarthy et al. (1955) Dartmouth AI Proposal", "url": "https://www-formal.stanford.edu/jmc/history/dartmouth/dartmouth.html"},
                {"title": "Rosenblatt (1958) The Perceptron", "url": "https://www.semanticscholar.org/paper/The-perceptron%3A-a-probabilistic-model-for-storage-Rosenblatt/5d11aad09f65431b5d3cb1d85328743c9e53ba96"},
                {"title": "Rumelhart, Hinton & Williams (1986, Nature) Backpropagation", "url": "https://www.semanticscholar.org/paper/Learning-representations-by-back-propagating-errors-Rumelhart-Hinton/052b1d8ce63b07fec3de9dbb583772d860b7c769"},
                {"title": "Elman (1990, Cognitive Science) Finding Structure in Time", "url": "https://papers.baulab.info/papers/Elman-1990.pdf"},
                {"title": "LeCun et al. (1998, Proc. IEEE) LeNet-5", "url": "https://hal.science/hal-03926082/document"}
            ],
            "era": "第一章 · 从神经元模型到可训练的多层网络（1943—1998）",
            "title": "反向传播让隐藏层参与学习，卷积与循环分别锚定空间与时间归纳偏置",
            "paragraphs": [
                "接住感知机的多层困境，1986 年 Rumelhart、Hinton 与 Williams 推广了反向传播在多层网络学习中的应用。这里必须明确区分两件事：反向传播负责沿计算图用链式法则“计算梯度”，而优化器则根据算出的梯度来“更新参数”。两层协同终于让中间隐藏层也能参与端到端表征学习。",
                "然而单纯堆叠全连接层在真实任务上依然低效。围绕数据结构，1990 年代演化出两种基础归纳偏置：LeCun 等人 (1998) 在 LeNet-5 中利用图像局部结构与权重共享把视觉参数压缩数万倍；Elman (1990) 则用跨时间步自循环隐藏态编码序列依赖。但随着网络变深、序列变长，训练震荡与梯度衰减很快卡住了规模上限。"
            ],
            "math_key": "dl_bp_chain",
            "turn_changed": "这一阶段解决了什么：打通了多层网络的梯度计算与端到端学习，并为视觉网格（CNN）与时间序列（RNN）建起基础归纳偏置。",
            "turn_unsolved": "还有什么问题留给下一章：深层激活分布漂移、残差优化退化、RNN 长程梯度衰减，以及如何生成新样本而非仅做判别。",
            "audit_note": "【史实与边界审计】严格对齐 McCulloch-Pitts 逻辑网、Rosenblatt 感知机、LeNet-5 C1 层 156 参数及 0.95%/0.8% 实测口径。",
            "lab_type": "dl_perceptron_lab",
            "linked_nodes": [
                {"id": "algo_perceptron_1958", "name": "感知机 (Perceptron)"},
                {"id": "algo_backprop_1986", "name": "反向传播 (BP)"},
                {"id": "arch_cnn_lenet_1998", "name": "CNN / LeNet-5"},
                {"id": "arch_rnn_bptt_1990", "name": "Elman RNN"}
            ]
        },
        {
            "id": "ch2_dl_routes_diverge",
            "refs": [
                {"title": "Ioffe & Szegedy (2015, ICML) Batch Normalization", "url": "https://arxiv.org/abs/1502.03167"},
                {"title": "Kingma & Ba (2015, ICLR) Adam", "url": "https://arxiv.org/abs/1412.6980"},
                {"title": "He et al. (2016, CVPR) ResNet", "url": "https://arxiv.org/abs/1512.03385"},
                {"title": "Hochreiter & Schmidhuber (1997) LSTM", "url": "https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory"},
                {"title": "Bahdanau et al. (2015, ICLR) Soft Alignment", "url": "https://arxiv.org/abs/1409.0473"},
                {"title": "Kingma & Welling (2014) VAE", "url": "https://arxiv.org/abs/1312.6114"},
                {"title": "Goodfellow et al. (2014) GAN", "url": "https://arxiv.org/pdf/1406.2661"},
                {"title": "Ho et al. (2020) DDPM", "url": "https://arxiv.org/abs/2006.11239"}
            ],
            "era": "第二章 · 训练、记忆与生成走向不同路线（1997—2020）",
            "title": "优化稳态与深层/序列通路突破，与并行演进的三大概率生成范式",
            "paragraphs": [
                "在优化与深层结构线：Adam 为每个参数维护一阶动量与梯度平方移动平均来自适应更新；BatchNorm 标准化批内激活、平滑损失地形；ResNet 通过 y = F(x) + x 提供额外恒等梯度路径，在所研究设置中显著改善百层网络优化。在序列线：LSTM（及 Gers 1999 加入的遗忘门）用细胞态加法支路缓解长程衰减，Bahdanau (2015) 则用软对齐打破了 Seq2Seq 编解码的定长向量瓶颈。",
                "与此同时，一条并行的“概率生成”路线也在回答共同问题——“如何学会数据分布并生成新样本”：VAE (2013) 用重参数化优化变分下界；GAN (2014) 用判别器对抗博弈换取锐利画质；DDPM (2020) 结合变分目标与非平衡热力学扩散前史（Sohl-Dickstein 2015），用多步渐进去噪兼顾稳定训练与高清分布覆盖。"
            ],
            "math_key": "dl_resnet_grad",
            "lab_type": "dl_grad_flow_lab",
            "turn_changed": "这一阶段解决了什么：攻克了百层视觉与长程序列的训练难题，并在图像/信号生成上确立了变分、对抗与扩散三条互补路径。",
            "turn_unsolved": "还有什么问题留给下一章：只要序列主干仍依赖时间步串行递推，就无法释放 GPU 集群的全序列并行算力。",
            "audit_note": "【史实与边界审计】分列 ResNet 表 3 (5.71%)、表 4 (4.49%)、表 5 (3.57%)；注明 BatchNorm 4.82% 测试集成与 BN-x5 步数口径、Bahdanau 26.75 vs 28.45 BLEU。",
            "linked_nodes": [
                {"id": "algo_adam_2014", "name": "Adam"},
                {"id": "algo_batchnorm_2015", "name": "BatchNorm"},
                {"id": "arch_resnet_2015", "name": "ResNet"},
                {"id": "arch_lstm_1997", "name": "LSTM"},
                {"id": "arch_seq2seq_bahdanau_2014", "name": "Seq2Seq+软对齐"},
                {"id": "algo_vae_2013", "name": "VAE"},
                {"id": "algo_gan_2014", "name": "GAN"},
                {"id": "algo_ddpm_2020", "name": "DDPM"}
            ]
        },
        {
            "id": "ch3_dl_scale_align",
            "refs": [
                {"title": "Vaswani et al. (2017, NIPS) Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762"},
                {"title": "Kaplan et al. (2020) Scaling Laws", "url": "https://arxiv.org/abs/2001.08361"},
                {"title": "Hoffmann et al. (2022) Chinchilla", "url": "https://arxiv.org/abs/2203.15556"},
                {"title": "Ouyang et al. (2022) InstructGPT", "url": "https://arxiv.org/abs/2203.02155"},
                {"title": "Rafailov et al. (2023) DPO", "url": "https://arxiv.org/abs/2305.18290"},
                {"title": "Hu et al. (2021) LoRA", "url": "https://arxiv.org/abs/2106.09685"},
                {"title": "Dettmers et al. (2023) QLoRA", "url": "https://arxiv.org/abs/2305.14314"}
            ],
            "era": "第三章 · 从注意力架构走向规模化训练（2017—2023）",
            "title": "注意力成为统一主干，Scaling Laws 与 SFT/DPO/LoRA 塑造基础模型工业范式",
            "paragraphs": [
                "早期软对齐让解码器按需读取源句，而 2017 年原版 Transformer 在保留编码器—解码器交叉注意力的同时，用“自注意力”彻底替换了主干里的循环层，在训练与预填充阶段实现了高度并行（自回归生成仍逐词进行）。在此底座上，Scaling Laws（及 Chinchilla 20:1 经验配比）让海量无标注文本的自监督预训练成为可提前规划预算的算力工程。",
                "为了让续写基座真正成为听懂指令的助手，后训练阶段引入了 SFT 指令微调与 RLHF/DPO 偏好对齐；配合冻结主干矩阵、仅训练低秩旁路的 LoRA 与权重量化，百亿模型也得以走向低成本定制。本行星聚焦上述通用架构与训练机理，语言模型的具体预训练演进将在「语言与预训练大模型」行星接入同一 Transformer 节点继续展开。"
            ],
            "math_key": "dl_scaled_attn",
            "lab_type": "dl_attn_scale_lab",
            "turn_changed": "这一阶段解决了什么：建立了“通用并行注意力底座 + 规模化自监督预训练 + 轻量对齐与低秩适配”的基础模型工业范式。",
            "turn_unsolved": "还有什么问题留给下一章：全注意力随上下文长度呈 O(N²) 增长的显存成本，以及高质量预训练文本见底后如何在推理端继续突破。",
            "audit_note": "【史实与边界审计】明确 Transformer 架构原理与语言大模型行星的分工；区分 SFT 与完整 InstructGPT 流程、DPO 离线对比与在线 RL。",
            "linked_nodes": [
                {"id": "arch_transformer_2017", "name": "Transformer"},
                {"id": "paradigm_scaling_pretrain_2020", "name": "Scaling Laws"},
                {"id": "paradigm_sft_instruct_2022", "name": "指令微调 SFT"},
                {"id": "paradigm_rlhf_dpo_2023", "name": "RLHF / DPO"},
                {"id": "algo_lora_quant_2021", "name": "LoRA & 量化"}
            ]
        },
        {
            "id": "ch4_dl_frontier",
            "refs": [
                {"title": "Gu & Dao (2023) Mamba", "url": "https://arxiv.org/abs/2312.00752"},
                {"title": "Snell et al. (2024) Scaling Test-Time Compute", "url": "https://arxiv.org/abs/2408.03314"}
            ],
            "era": "第四章 · 长上下文与推理预算（2023—至今）",
            "title": "降低长序列成本（Mamba）与按需分配推理验证预算（Test-Time Compute）",
            "paragraphs": [
                "围绕长上下文瓶颈，Mamba 等选择性状态空间模型回答了“怎样降低处理长序列的成本”：通过输入依赖离散化与硬件并行扫描，将训练压回 O(N) 线性时间并将推理状态固定为 O(1)，但受限于定长压缩状态在超高熵精确回忆上的损耗，工程上常与少量注意力层混合。",
                "与训练期改写权重相对照，Test-Time Compute 回答了“给一道题增加尝试与验证预算，何时值得”：在模型有一定基础但单步易错的中高难度数理/代码题上，分配多路采样或过程验证搜索能显著抬升上限；代价则是显著增加推理延迟与 Token 开销，且在缺乏可靠外部验证器时收益受限。"
            ],
            "math_key": "dl_ttc_bon",
            "turn_changed": "这一阶段正在改变什么：分别从序列复杂度下限和推理期计算预算分配两个维度，拓展了基础模型的能力边界。",
            "turn_unsolved": "开放挑战：如何在混合线性架构中兼顾极致吞吐与精确召回，以及如何在更广的开放任务中自动判断何时值得投入长思考。",
            "audit_note": "【史实与边界审计】明确 Pass@N 上界依赖近似独立与理想验证器前提，并与训练期对齐（DPO）作阶段对照。",
            "linked_nodes": [
                {"id": "arch_mamba_ssm_2023", "name": "Mamba / SSM"},
                {"id": "paradigm_test_time_compute_2024", "name": "Test-Time Compute"}
            ]
        }
    ]
}

def seed_dl_planet(db_path: Path) -> None:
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
            ("rel_lit_scaling_chinchilla", "paradigm_scaling_pretrain_2020", "lit_hoffmann_2022_chinchilla"),
            ("rel_lit_lora_qlora", "algo_lora_quant_2021", "lit_dettmers_2023_qlora"),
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
            "UPDATE planets SET story_json = ? WHERE id = 'p3_dl_arch'",
            (json.dumps(DL_PLANET_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 深度学习与神经架构行星 (p3_dl_arch) 全分支共 {len(TECH_ENTITIES)} 个 V1.0 节点灌库完成。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    args = parser.parse_args()
    seed_dl_planet(Path(args.db))
