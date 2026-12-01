#!/usr/bin/env python3
"""
Seed Vision & Audio Perception Planet (p5_vision_audio) into SQLite.
Covers 07.01-07.04 (Computer Vision) and 08.01-08.03 (Audio & Speech):
13 V1.0 nodes + 12 relations + benchmarks + 4-chapter PERCEPTION_PLANET_STORY.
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
        "lit_lowe_2004_sift",
        "Lowe (2004, IJCV) Distinctive Image Features from Scale-Invariant Keypoints",
        2004, "2004-11", "07.01",
        "https://www.cs.ubc.ca/~lowe/papers/ijcv04.pdf",
        "Lowe, D. G. (2004). Distinctive Image Features from Scale-Invariant Keypoints. IJCV, 60(2), 91–110.",
    ),
    (
        "lit_lowe_1999_sift",
        "Lowe (1999, ICCV) Object Recognition from Local Scale-Invariant Features",
        1999, "1999-09", "07.01",
        "https://www.cs.ubc.ca/~lowe/papers/iccv99.pdf",
        "Lowe, D. G. (1999). Object Recognition from Local Scale-Invariant Features. ICCV, 1150–1157.",
    ),
    (
        "lit_dalal_2005_hog",
        "Dalal & Triggs (2005, CVPR) Histograms of Oriented Gradients for Human Detection",
        2005, "2005-06", "07.01",
        "https://lear.inrialpes.fr/people/triggs/pubs/Dalal-cvpr05.pdf",
        "Dalal, N., & Triggs, B. (2005). Histograms of Oriented Gradients for Human Detection. CVPR, 886–893.",
    ),
    (
        "lit_krizhevsky_2012_alexnet",
        "Krizhevsky, Sutskever & Hinton (2012, NeurIPS) ImageNet Classification with Deep CNNs",
        2012, "2012-12", "07.02",
        "https://proceedings.neurips.cc/paper/4824-imagenet-classification-with-deep-convolutional-neural-networks.pdf",
        "Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet Classification with Deep Convolutional Neural Networks. NeurIPS, 1106–1114.",
    ),
    (
        "lit_ren_2015_faster_rcnn",
        "Ren et al. (2015, NeurIPS) Faster R-CNN: Towards Real-Time Object Detection with RPN",
        2015, "2015-06", "07.02",
        "https://arxiv.org/abs/1506.01497",
        "Ren, S., He, K., Girshick, R., & Sun, J. (2015). Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks. NeurIPS.",
    ),
    (
        "lit_redmon_2016_yolo",
        "Redmon et al. (2016, CVPR) You Only Look Once: Unified, Real-Time Object Detection",
        2016, "2016-06", "07.02",
        "https://arxiv.org/abs/1506.02640",
        "Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. CVPR.",
    ),
    (
        "lit_ronneberger_2015_unet",
        "Ronneberger, Fischer & Brox (2015, MICCAI) U-Net: Convolutional Networks for Biomedical Image Segmentation",
        2015, "2015-05", "07.02",
        "https://arxiv.org/abs/1505.04597",
        "Ronneberger, O., Fischer, P., & Brox, T. (2015). U-Net: Convolutional Networks for Biomedical Image Segmentation. MICCAI, 234–241.",
    ),
    (
        "lit_dosovitskiy_2020_vit",
        "Dosovitskiy et al. (2021, ICLR) An Image is Worth 16x16 Words: Vision Transformer (ViT)",
        2020, "2020-10", "07.02",
        "https://arxiv.org/abs/2010.11929",
        "Dosovitskiy, A., et al. (2021). An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale. ICLR.",
    ),
    (
        "lit_mildenhall_2020_nerf",
        "Mildenhall et al. (2020, ECCV) NeRF: Representing Scenes as Neural Radiance Fields",
        2020, "2020-03", "07.03",
        "https://arxiv.org/abs/2003.08934",
        "Mildenhall, B., et al. (2020). NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis. ECCV.",
    ),
    (
        "lit_kerbl_2023_3dgs",
        "Kerbl et al. (2023, SIGGRAPH) 3D Gaussian Splatting for Real-Time Radiance Field Rendering",
        2023, "2023-08", "07.03",
        "https://arxiv.org/abs/2308.04079",
        "Kerbl, B., Kopanas, G., Leimkuehler, T., & Drettakis, G. (2023). 3D Gaussian Splatting for Real-Time Radiance Field Rendering. ACM TOG (SIGGRAPH), 42(4).",
    ),
    (
        "lit_rombach_2022_ldm",
        "Rombach et al. (2022, CVPR) High-Resolution Image Synthesis with Latent Diffusion Models",
        2022, "2022-04", "07.04",
        "https://arxiv.org/abs/2112.10752",
        "Rombach, R., Blattmann, A., Lorenz, D., Esser, P., & Ommer, B. (2022). High-Resolution Image Synthesis with Latent Diffusion Models. CVPR.",
    ),
    (
        "lit_radford_2022_whisper",
        "Radford et al. (2022/2023, ICML) Robust Speech Recognition via Large-Scale Weak Supervision (Whisper)",
        2022, "2022-12", "08.01",
        "https://arxiv.org/abs/2212.04356",
        "Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., & Sutskever, I. (2023). Robust Speech Recognition via Large-Scale Weak Supervision. ICML.",
    ),
    (
        "lit_shen_2018_tacotron2",
        "Shen et al. (2018, ICASSP) Natural TTS Synthesis by Conditioning WaveNet on Mel Spectrogram Predictions",
        2018, "2018-02", "08.02",
        "https://arxiv.org/abs/1712.05884",
        "Shen, J., et al. (2018). Natural TTS Synthesis by Conditioning WaveNet on Mel Spectrogram Predictions. ICASSP.",
    ),
    (
        "lit_defossez_2022_encodec",
        "Défossez et al. (2022, TMLR) High Fidelity Neural Audio Compression (EnCodec)",
        2022, "2022-10", "08.03",
        "https://arxiv.org/abs/2210.13438",
        "Défossez, A., Copet, J., Synnaeve, G., & Adi, Y. (2022). High Fidelity Neural Audio Compression. TMLR.",
    ),
]

TECH_ENTITIES = [
    # 1. SIFT (07.01)
    _make_entity(
        "algo_sift_2004", "algorithm_method",
        "SIFT 尺度不变特征变换 (Scale-Invariant Feature Transform)",
        ["SIFT", "DoG Keypoint", "128D Descriptor"],
        2004, "2004-11", "07.01",
        "直接比较原始像素块在图像缩放、平面旋转、亮度变化或部分遮挡下会立刻失效；早期角点检测器（如 Harris）虽对旋转稳定，却不具备尺度不变性，无法跨远近焦距稳定匹配同一物体。",
        "先用高斯差分（DoG）金字塔在空间与尺度三维邻域中寻找稳定极值点，过滤低对比度与边缘伪响应；再按局部梯度直方图主峰对齐旋转方向，最后在 16×16 邻域划分 4×4 子块统计 8 方向梯度，生成 L2 归一化的 128 维局部描述符并用最近邻距离比值筛选可靠匹配。",
        {
            "what_it_is": "它是深度学习兴起前计算机视觉领域最具代表性的**手工局部特征工程巅峰之作**（David Lowe 1999 ICCV 首提，2004 IJCV 完整定型）。",
            "what_it_does": "从单张图像中稳定提取兼具尺度不变性与旋转不变性的关键点及 128 维局部描述符，支撑跨视角图像拼接、三维重建（SfM）与遮挡环境下的物体识别。",
            "block2": {
                "core_question": "SIFT 怎样用高斯差分（DoG）找到跨尺度稳定的关键点，又怎样通过 4×4×8 梯度直方图与 0.8 距离比值滤除误匹配？",
                "diagram": "vis_sift_pipeline",
                "formula_groups": [{"name": "公式组 1：高斯差分（DoG）尺度空间近似高斯拉普拉斯", "math_key": "vis_sift_dog", "note": "相邻尺度高斯模糊图像 L(x,y,kσ) 与 L(x,y,σ) 相减即可高效逼近尺度归一化 LoG（σ²∇²G），每个采样点需与同层 8 邻域及上下相邻两层各 9 邻域共 26 个点比较极值。"}],
                "symbol_table": [
                    ["D(x, y, σ)", "高斯差分尺度空间响应", "相邻高斯模糊层相减，用于高效检测跨尺度局部极值"],
                    ["4 × 4 × 8 = 128D", "关键点局部梯度方向直方图向量", "以主方向为基准旋转对齐后，在 16×16 窗口划分 16 子块各统计 8 方向"],
                    ["d₁ / d₂ < 0.8", "最近邻与次近邻距离比值检验（Ratio Test）", "仅当最佳匹配显著优于次佳匹配时保留，大幅剔除重复纹理误匹配"],
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算 SIFT 描述符维度并执行 0.8 最近邻比值检验",
                    "given_data": [
                        "关键点采样窗口为 16×16 像素，划分为 4×4 个子区域，每个子区域统计 8 个梯度方向 bin",
                        "待匹配描述符 Q 在特征库中的最近邻距离 d₁ = 0.24、次近邻距离 d₂ = 0.40；另一模糊重复纹理点 R 的 d₁' = 0.35、d₂' = 0.38",
                    ],
                    "steps": [
                        "第一步（计算 SIFT 描述符总维度）：总维度 = 4 × 4 × 8 = 128 维（经 L2 归一化并截断大于 0.2 的分量后再归一化，抑制非线性光照突变）。",
                        "第二步（检验清晰特征点 Q 的比值）：Ratio(Q) = d₁ / d₂ = 0.24 / 0.40 = 0.60 < 0.80，最佳匹配明显拉开差距，判定为**有效匹配**。",
                        "第三步（检验重复纹理点 R 的比值）：Ratio(R) = d₁' / d₂' = 0.35 / 0.38 ≈ 0.921 > 0.80，两个候选同样像，说明落入重复/模糊区域，**果断剔除**。",
                    ],
                    "verification": [
                        "三线性插值与边界稳定性：每个梯度采样按距离权重 (1 − d) 分配到相邻子块与方向 bin，避免关键点轻微偏移导致向量跳变。",
                        "几何与检索意义：正是 128 维高区分度描述符配合 0.8 比值过滤，使 SIFT 能够在数万特征点库中高精度匹配目标局部。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【几何局部不变性强 vs 语义抽象缺失】SIFT 对缩放、旋转、小幅仿射视角变化与线性光照极度稳健，但它本质上只统计局部边缘梯度分布，面对纯色无纹理表面、剧烈非刚性形变以及“猫 vs 狗”这类类内外观差异巨大的高层语义分类任务无能为力。",
                    "engineering_rule": "【工程经验】在需要**亚像素级几何精确对应**的场景（如多视角三维重建 SfM、全景图像拼接、视觉 SLAM 闭环与传统工业定位）中，SIFT（及其轻量替代 ORB/RootSIFT）至今仍是高可靠基准；而高层图像分类、目标检测与语义分割已全面转向 CNN 与 Vision Transformer。",
                    "measured_bound": "【经典实测口径（Lowe, 1999 ICCV & 2004 IJCV）】Lowe (2004) 采用 4×4×8=128 维描述符配合 0.8 最近邻比值阈值，在显著压低误匹配率的同时保留绝大多数正确匹配；Lowe (1999) 早前原型已可在杂乱部分遮挡场景下实现 2 秒内鲁棒物体识别。",
                },
                "control_intro": "工程部署 SIFT 特征提取与匹配时的两个核心控制旋钮：",
                "control_table": [
                    ["对比度阈值 & 边缘主曲率比 r", "关键点筛选纯度", "过滤平坦噪声点与单边高响应边缘点（默认 r=10）", "阈值过低 → 纹理噪声淹没特征库，匹配变慢", "阈值过高 → 弱纹理物体提取不到足够匹配点"],
                    ["最近邻比值阈值 (Ratio Test)", "查准率 vs 召回率", "控制 d₁ / d₂ 的接收上限（Lowe 2004 默认 0.8）", "比值放宽（如 0.95）→ 误匹配暴增，RANSAC 难以收敛", "比值收严（如 0.6）→ 极少误匹配但对称纹理召回下降"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：在纯白墙、光滑金属等低纹理表面强行用 SIFT 做匹配", "wrong": "对缺乏局部梯度的工业素面零件或纯色墙面直接提取 SIFT 关键点。", "consequence": "可提取的关键点极少且大多是随机传感器噪点，导致相机位姿估计彻底漂移。", "fix": "改用结构光主动纹理投影、边缘直线特征或基于深度学习的稠密匹配方法。"},
                    {"title": "翻车坑 ②：只做单向最近邻匹配而跳过 0.8 Ratio Test 与几何校验", "wrong": "直接取描述符欧氏距离最小的 Top-1 作为最终匹配对。", "consequence": "建筑窗格、树叶等重复纹理会产生大量高置信度错误匹配，直接破坏单应矩阵估计。", "fix": "严格执行 Lowe 0.8 Ratio Test，并在下游叠加 RANSAC / Hough 投票做几何一致性验证。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：David G. Lowe（2004，IJCV 60(2): 91–110；初版 1999 ICCV）", "dataset_task": "【① 任务】跨尺度、跨平面旋转、3D 视角变化及杂乱遮挡场景下的局部关键点匹配与物体识别。", "baseline": "【② 基线】对比不同空间网格配置、梯度方向 bin 数（4×4×8 vs 其他划分）及早期 Harris/单一尺度梯度匹配。", "result": "【③ 结果】4×4×8=128 维描述符配合 0.8 Ratio Test 在鲁棒性与区分度间取得最佳平衡，在存在大量遮挡与背景杂波时仍能高概率正确匹配。", "env": "【④ 形式】2004 年 IJCV 完整定型论文（曾受专利保护至 2020 年到期，现已合入 OpenCV 主库）。", "limitation": "【⑤ 局限】计算开销高于二进制特征（如 ORB），且手工梯度直方图无法直接端到端学习高层类别语义。"}],
            },
        },
        "依赖局部灰度梯度统计，面对无纹理区域、极端视角畸变与高层类别语义泛化存在固有天花板，且浮点计算开销高于二进制特征。",
        "production", 1, 1, [("07.03", "多视角三维重建 SfM 与相机位姿匹配的经典局部特征底座")],
        [("D1_representation_architecture", "primary", "both", "原始像素块模板或单尺度角点（如 Harris）", "DoG 尺度空间极值 + 主方向对齐 + 128 维局部梯度方向直方图", "首次在传统视觉中同时攻克尺度、旋转与部分遮挡下的稳定局部点对应难题。")],
        [("algorithm", "统治计算机视觉局部特征与三维重建十余年，至今仍是几何精确匹配的重要基准。")],
        "lit_lowe_2004_sift",
    ),

    # 2. HOG (07.01)
    _make_entity(
        "algo_hog_2005", "algorithm_method",
        "HOG 方向梯度直方图 (Histogram of Oriented Gradients)",
        ["HOG", "HOG+SVM", "Dalal-Triggs"],
        2005, "2005-06", "07.01",
        "行人检测面临衣着颜色千变万化、光照剧烈波动与背景杂乱干扰，SIFT 式稀疏关键点难以稳定覆盖完整人体轮廓。",
        "将检测窗口均匀划分为密集网格单元（8×8 像素 Cell），在每个 Cell 内统计 0°–180° 无符号梯度 9 方向直方图；再将相邻 2×2 个 Cell 组成重叠的 Block 做局部 L2 对比度归一化，拼接全窗口特征喂入线性 SVM 分类器。",
        {
            "what_it_is": "它是深度学习前时代**密集网格轮廓检测与行人识别的标准手工特征**（Dalal & Triggs, CVPR 2005）。",
            "what_it_does": "用密集重叠的归一化梯度直方图捕获人体与刚体轮廓形状，同时对局部光照变化与衣着纹理差异保持高度不敏感。",
            "block2": {
                "core_question": "HOG 为什么要在 64×128 检测窗口上做“8×8 Cell + 重叠 16×16 Block 归一化”，最后得到多少维特征向量？",
                "diagram": "vis_hog_grid",
                "formula_groups": [{"name": "公式组 1：HOG Block 局部 L2-Hys 对比度归一化", "math_key": "vis_hog_norm", "note": "将相邻 2×2 个 Cell 的 36 维向量拼成 Block 向量 v，按 L2 范数归一化消除局部阴影与曝光差异（随后截断并二次归一化）。"}],
                "symbol_table": [
                    ["8×8 Cell (9 bins)", "最小局部梯度统计单元", "覆盖 0°–180° 无符号梯度，对衣着明暗反转不敏感"],
                    ["16×16 Block (2×2 Cells)", "重叠归一化窗口（步长 8）", "每次滑动 1 个 Cell，相邻 Block 重叠共享以压制光照突变"],
                    ["3,780 维特征向量", "64×128 标准行人窗口输出", "送入线性 SVM 即可实现快速滑动窗口行人检测"],
                ],
                "worked_problem": {
                    "problem_title": "完整维数推演：计算 64×128 行人窗口的标准 HOG 特征总维数",
                    "given_data": ["检测窗口 64×128 像素，Cell 尺寸 8×8 像素，Block 为 2×2 个 Cell（步长 1 个 Cell = 8 像素），每个 Cell 统计 9 个方向 bin"],
                    "steps": [
                        "第一步（计算 Cell 网格数）：水平方向 64 / 8 = 8 个 Cell，垂直方向 128 / 8 = 16 个 Cell。",
                        "第二步（计算滑动 Block 数量）：水平可滑动 8 − 2 + 1 = 7 个 Block，垂直可滑动 16 − 2 + 1 = 15 个 Block，共 7 × 15 = 105 个 Block。",
                        "第三步（计算总特征维数）：每个 Block 含 2 × 2 = 4 个 Cell，每 Cell 9 维 → 105 × 4 × 9 = 3,780 维。",
                    ],
                    "verification": [
                        "无符号梯度校验：人体穿深衣配浅背景或浅衣配深背景时梯度方向恰好差 180°，采用 0°–180° 无符号统计使两种情况落入同一 bin。",
                        "重叠归一化作用：虽然维数因重叠增至 3,780 维，但每个 Cell 在不同 Block 中被多次归一化，显著提升了复杂光照下的检测稳定性。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【固定模板轮廓强 vs 遮挡与姿态变化弱】HOG+SVM 依赖刚性滑动窗口对整个人体轮廓打分，一旦行人被大幅遮挡或出现大幅弯曲姿态，固定网格权重便会迅速失效；此外多尺度图像金字塔滑动窗口计算开销较大。",
                    "engineering_rule": "【工程经验】现代通用目标检测已全面转向 YOLO / Faster R-CNN 等端到端深度网络；仅在极低算力嵌入式单片机或特定工业固定视角轮廓初筛中偶有使用。",
                    "measured_bound": "【经典实测口径（Dalal & Triggs, 2005 CVPR）】在 MIT 行人数据集与更具挑战性的 INRIA 行人数据集上，密集网格 HOG+线性 SVM 在 10⁻⁴ 误报率（FPPW）下显著超越此前小波与边缘模板基线，奠定 DPM（可变形部件模型）等后续传统检测器基础。",
                },
                "control_intro": "构建 HOG 描述符时的两个关键参数选择：",
                "control_table": [
                    ["方向区间范围 (0°–180° vs 0°–360°)", "前景/背景极性敏感度", "是否区分梯度正负方向", "行人检测用 0°–360° → 衣服颜色反转导致误漏检", "行人检测用 0°–180°（9 bin）→ 仅看边缘轮廓更稳"],
                    ["Block 归一化方式 (L2-Hys vs 无归一)", "光照鲁棒性", "是否对相邻 2×2 Cell 联合归一化", "不做归一化 → 强阴影下误报暴增", "L2-Hys 重叠归一化 → 显著压低误检率"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：在行人与车辆混合场景中直接套用单一宽高比 HOG 窗口", "wrong": "只用 64×128 竖长窗口检测横置车辆或蹲姿行人。", "consequence": "刚性模板无法对齐目标长宽比，召回率断崖下跌。", "fix": "采用多宽高比部件模型（DPM）或直接升级为端到端深度检测器。"},
                    {"title": "翻车坑 ②：用 0°–360° 有符号梯度做行人检测", "wrong": "照搬边缘方向极性区分浅色衣服与深色衣服。", "consequence": "训练集偏浅色衣时，测试集深色衣行人梯度反向 180° 导致特征完全错位。", "fix": "行人检测一律使用 0°–180° 无符号梯度。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Dalal & Triggs（2005，CVPR pp. 886–893）", "dataset_task": "【① 任务】MIT 与 INRIA 行人数据集滑动窗口人体检测。", "baseline": "【② 基线】对比 Haar 小波、PCA-SIFT 与不同梯度归一化方案。", "result": "【③ 结果】密集 8×8 Cell + 重叠 16×16 Block L2-Hys 归一化 + 线性 SVM 在 10⁻⁴ FPPW 下取得当时最佳检测率。", "env": "【④ 形式】2005 年 CVPR 经典论文（直接启发后续 DPM 与现代视觉特征直方图设计）。", "limitation": "【⑤ 局限】刚性窗口对大尺度遮挡与非刚性形变敏感，且多尺度金字塔滑窗较慢。"}],
            },
        },
        "依赖固定尺寸刚性滑动窗口，难以应对大幅遮挡、多姿态形变及复杂语义类别泛化。",
        "historical", 1, 0, [("07.02", "目标检测前深度学习时代的经典滑动窗口特征底座")],
        [("D1_representation_architecture", "primary", "both", "稀疏关键点（SIFT）或全局 Haar 小波", "密集网格 8×8 Cell + 重叠 Block 归一化梯度直方图 + 线性 SVM", "把手工梯度直方图从局部匹配推广到密集网格物体检测。")],
        [("algorithm", "确立了 2005–2012 年目标检测（HOG → DPM）的标准特征流水线。")],
        "lit_dalal_2005_hog",
    ),

    # 3. AlexNet (07.02)
    _make_entity(
        "model_alexnet_2012", "model_architecture",
        "AlexNet 与深度卷积视觉革命",
        ["AlexNet", "ILSVRC-2012", "Deep CNN"],
        2012, "2012-12", "07.02",
        "以 SIFT/HOG 为代表的手工视觉特征在百万级 ImageNet 千类复杂物体识别上遭遇精度瓶颈，而早期深层 CNN 受限于 Sigmoid 梯度消失与单 CPU 算力无法在百万大图上训练。",
        "构建 8 层可训练权重网络（5 层卷积 + 3 层全连接），首次在大规模视觉任务中组合 ReLU 非饱和激活、Dropout 抑制全连接层过拟合、数据增强与双 GPU 并行训练，用端到端学出的层级视觉表征一举超越手工特征工程。",
        {
            "what_it_is": "它是**引爆现代深度学习与计算机视觉革命的里程碑网络**（Krizhevsky, Sutskever & Hinton, NeurIPS 2012）。",
            "what_it_does": "在 ImageNet ILSVRC-2012 百万图像千类识别竞赛中以断层优势夺冠，宣告“端到端学特征”全面取代“手工设计特征”。",
            "block2": {
                "core_question": "AlexNet 凭哪几项关键设计把深层卷积网络真正训起来，又是怎样打破手工特征十余年的精度天花板？",
                "diagram": "vis_alexnet_conv",
                "formula_groups": [{"name": "公式组 1：全连接层参数量计算（含偏置）", "math_key": "vis_alexnet_fc", "note": "输入展平维数 N_in 与输出神经元数 N_out 之间全连接权重加上偏置项，是 AlexNet 参数高度集中的根源。"}],
                "symbol_table": [
                    ["ReLU: max(0, x)", "非饱和分段线性激活函数", "缓解深层反向传播梯度消失，加速多倍收敛"],
                    ["Dropout (p = 0.5)", "训练期随机失活正则化", "迫使全连接层学出冗余稳健表征，压低 60M 参数过拟合"],
                    ["11×11 → 3×3 卷积核", "层级感受野提取", "底层学边缘/颜色 Gabor 滤波器，高层学物体部件"],
                ],
                "worked_problem": {
                    "problem_title": "完整对比推演：理解 AlexNet 在 ILSVRC-2012 上的断层优势与参数分布",
                    "given_data": ["ImageNet ILSVRC-2012 约 120 万张训练图像、1000 类；AlexNet 约 60M（6000 万）参数，Top-5 错误率对比第二名（基于手工特征+Fisher Vector）"],
                    "steps": [
                        "第一步（对比错误率断层）：在 ILSVRC-2012 测试集上，第二名传统手工特征方案 Top-5 错误率为 26.2%，AlexNet 7 模型集成降至 15.3%；其单模型在验证集上取得 18.2% Top-5 错误率（表 2）。",
                        "第二步（精确手算首层全连接参数量）：将卷积末层 6×6×256 = 9,216 维特征接入 4,096 维全连接层，参数量为 (9,216 + 1) × 4,096 = 37,752,832（约 37.75M），仅这一层就占全网约 60M 参数的六成以上。",
                        "第三步（理解历史启示）：这一结构特征直接启发了后续 VGG（全用 3×3 小卷积）与 ResNet（用全局平均池化取代巨型全连接层）。",
                    ],
                    "verification": [
                        "验证集与测试集口径区分：18.2% 为单模型验证集 Top-5 错误率，15.3%（7 模型集成）与 26.2%（亚军）为比赛测试集结果（表 2）。",
                        "范式转折印证：此后短短三年内，CV 顶会几乎全面转向端到端 CNN 特征表示。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【层级局部表征强 vs 全连接参数臃肿】AlexNet 证明了大规模数据 + GPU + ReLU 深度卷积的威力，但其首层 11×11 大卷积核与末尾巨型全连接层（约 60M 参数）效率远不如后续 ResNet/ConvNeXt，且原生仅做整图单标签分类。",
                    "engineering_rule": "【工程经验】实际工程已不再直接使用 AlexNet 主干，而是选用 ResNet、ConvNeXt 或 ViT；但 AlexNet 确立的“ReLU + Dropout + 数据增强 + GPU 端到端预训练”模板至今仍是视觉训练标配。",
                    "measured_bound": "【经典实测口径（Krizhevsky et al., 2012 NeurIPS 表 2）】ILSVRC-2012 比赛测试集上，AlexNet 7 模型集成取得 15.3% Top-5 错误率，大幅领先亚军传统方法（26.2%）；单模型在验证集上取得 18.2% Top-5 错误率。",
                },
                "control_intro": "复现或理解 AlexNet 训练稳定性的两个核心机制：",
                "control_table": [
                    ["激活函数选择 (ReLU vs Tanh)", "深层梯度畅通性", "正区间导数是否饱和衰减", "Tanh → 8 层深网极易梯度衰减、训练极慢", "ReLU → 正区间导数恒 1，训练收敛快数倍"],
                    ["数据增强 + Dropout", "百万级样本防过拟合", "随机裁剪/水平翻转/PCA 色彩抖动 + p=0.5 失活", "无正则化 → 60M 参数迅速死记训练集", "组合使用 → 验证集 Top-1/Top-5 泛化显著提升"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把 AlexNet 的 15.3% 错误率当成单模型结果", "wrong": "忽略论文中“5 模型+2 预训练微调共 7 模型集成”的说明。", "consequence": "复现单模型只跑到 ~18.2% 时误以为代码有 Bug。", "fix": "明确区分单模型（18.2%）与 7 模型集成（15.3%）口径。"},
                    {"title": "翻车坑 ②：在新任务上沿用巨型全连接层导致小数据集过拟合", "wrong": "保留 4096→4096 巨型 FC 层做只有几千张图的微调。", "consequence": "参数量过大且缺乏空间位置保留。", "fix": "改用 Global Average Pooling（如 ResNet）替代巨型全连接层。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Krizhevsky, Sutskever & Hinton（2012，NeurIPS pp. 1106–1114）", "dataset_task": "【① 任务】ImageNet ILSVRC-2012 1000 类大规模图像分类（120 万训练图像）。", "baseline": "【② 基线】对比基于 SIFT/LBP/Fisher Vector 的传统手工特征分类流水线（26.2% Top-5 错误率）。", "result": "【③ 结果】单模型验证集 Top-5 错误率 18.2%，7 模型集成比赛测试集降至 15.3%（表 2），开启深度学习视觉浪潮。", "env": "【④ 环境】2 块 NVIDIA GTX 580 (3GB 显存) 模型并行训练 5–6 天。", "limitation": "【⑤ 局限】首层 11×11 大卷积核与末尾巨型全连接层参数冗余，且未引入残差连接限制了更深层扩展。"}],
            },
        },
        "巨型全连接层参数高度冗余，且未引入残差恒等映射，网络深度难以继续大幅扩展。",
        "historical", 1, 0, [("05.03.01", "CNN 在百万级 ImageNet 上的决定性突破")],
        [("D1_representation_architecture", "primary", "both", "SIFT/HOG 等手工梯度直方图 + 浅层 SVM", "8 层端到端 CNN（ReLU + Dropout + 双 GPU 训练）", "使计算机视觉从手工特征工程全面转向端到端深度表示学习。")],
        [("algorithm", "2012 年引爆现代深度学习浪潮，重塑整个计算机视觉研究与产业格局。")],
        "lit_krizhevsky_2012_alexnet",
    ),

    # 4. Faster R-CNN (07.02)
    _make_entity(
        "model_faster_rcnn_2015", "model_architecture",
        "Faster R-CNN 与两阶段区域提议检测",
        ["Faster R-CNN", "RPN", "Two-Stage Detector"],
        2015, "2015-06", "07.02",
        "早期 Fast R-CNN 依赖运行在 CPU 上的 Selective Search 算法生成候选框，单提议阶段就耗时约 1.51 秒（整套检测基线达 1.83 秒/图），成为目标检测端到端加速的最大瓶颈。",
        "在共享主干卷积特征图之上引入全卷积的区域提议网络（RPN），在每个特征点预设多尺度多长宽比锚框（Anchors）并行预测前景概率与边框回归偏移，再用 RoI Pooling 提取固定尺度特征送入分类与精修头，实现全 GPU 端到端两阶段检测。",
        {
            "what_it_is": "它是**两阶段高精度目标检测的奠基标准架构**（Ren, He, Girshick & Sun, NeurIPS 2015）。",
            "what_it_does": "用神经网络 RPN 彻底取代耗时手工候选框算法，在共享特征图上实现“候选框生成 + 精分类回归”联合训练与推理。",
            "block2": {
                "core_question": "RPN 怎样通过多尺度锚框（Anchors）在共享特征图上取代 Selective Search，两阶段检测又是如何分工的？",
                "diagram": "vis_det_two_vs_one",
                "formula_groups": [{"name": "公式组 1：共享特征图多尺度锚框计数公式", "math_key": "vis_frcnn_anchor", "note": "在分辨率为 H_f × W_f 的共享卷积特征图上，每个特征点预设 k 个多尺度多长宽比锚框（k=9）并行打分回归。"}],
                "symbol_table": [
                    ["Anchor (锚框)", "特征图每个位置预设 k=9 个先验框", "覆盖 3 种尺度 × 3 种长宽比，避免重复缩放图像金字塔"],
                    ["RPN (区域提议网络)", "全卷积轻量第一阶段", "负责从数万锚框中筛出约 300 个高质量前景候选区"],
                    ["RoI Pooling", "区域特征对齐层", "把不同大小候选框特征统一池化为固定 7×7 送入第二阶段"],
                ],
                "worked_problem": {
                    "problem_title": "完整算量推演：计算共享特征图上的锚框总数与 RPN 筛选压缩比",
                    "given_data": ["输入图像经 VGG-16 主干下采样 16 倍后得到 60 × 40 特征图，每个特征点预设 3 尺度 × 3 长宽比 = 9 个锚框；RPN 后经 NMS 保留 Top-300 候选框"],
                    "steps": [
                        "第一步（计算特征图总锚框数）：60 × 40 × 9 = 21,600 个候选锚框。",
                        "第二步（理解两阶段过滤比）：RPN 在 GPU 上一次性并行打分并回归偏移，经非极大值抑制（NMS）只保留 300 个最可能含物体的提议框（压缩至约 1.4%）。",
                        "第三步（第二阶段精修）：后续检测头仅需对这 300 个提议做精细分类与二次边框回归，从而兼顾高精度与约 5 FPS（VGG-16）的 GPU 端到端推理。",
                    ],
                    "verification": [
                        "速度瓶颈突破校验（表 5，K40 GPU）：Fast R-CNN 仅 Selective Search 提议就占 1.51s（整套 1.83s）；Faster R-CNN 用 RPN 将提议缩至 10ms，整套检测达 5 FPS。",
                        "与单阶段对比：两阶段在密集小目标和精细定位上通常更稳，但吞吐低于单阶段 YOLO。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【定位精度高 vs 两次特征截取开销】两阶段先粗筛候选框再二次精修，对小目标、遮挡和精细框回归非常友好；但 RoI 逐框前向计算带来额外延迟，在移动端超实时场景不如单阶段 YOLO 轻量。",
                    "engineering_rule": "【工程经验】在医疗病灶检测、遥感小目标、高精工业质检等“精度优先于极限帧率”的场景，两阶段及其衍生 Mask R-CNN（实例分割）仍是经典基石。",
                    "measured_bound": "【经典实测口径（Ren et al., 2015 NeurIPS）】采用 VGG-16 主干在 PASCAL VOC 2007 达 73.2% mAP、VOC 2012 达 70.4% mAP（表 5：基线 Fast R-CNN 的 Selective Search 单独在 CPU 上耗时 1.51s / 整套检测 1.83s；Faster R-CNN 在 NVIDIA K40 GPU 上 RPN 提议仅 10ms，整套检测达 5 FPS）。",
                },
                "control_intro": "调优两阶段检测器的两个关键参数：",
                "control_table": [
                    ["锚框尺度与长宽比配置", "目标形状覆盖度", "预设先验框与真实目标的 IoU 匹配度", "目标极细长（如电线杆）却只用 1:1/1:2 锚框 → 漏检严重", "按数据集统计聚类定制锚框长宽比 → 召回大涨"],
                    ["RPN 后 NMS 保留数量 (Top-N)", "精度 vs 推理耗时", "送入第二阶段精修的候选框上限（如 300 vs 2000）", "N 过大 → 第二阶段串行耗时飙升", "密集场景 N 过小 → 遮挡小目标在第一阶段被提前丢弃"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接拿默认 ImageNet 锚框尺寸去检测超小遥感/显微目标", "wrong": "未修改最小锚框面积（默认 128²），直接训 10×10 像素小目标。", "consequence": "所有锚框与小目标 IoU 过低，正样本匹配失败导致召回接近零。", "fix": "引入 FPN 多尺度特征金字塔并调小底层锚框尺度。"},
                    {"title": "翻车坑 ②：混淆训练期与推理期的 NMS 阈值导致漏检", "wrong": "把推理置信度阈值或 NMS IoU 设得过于激进。", "consequence": "重叠站立的行人只剩一个框。", "fix": "针对拥挤场景采用 Soft-NMS 或合理调优 IoU 阈值。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Ren, He, Girshick & Sun（2015，NeurIPS / arXiv:1506.01497）", "dataset_task": "【① 任务】PASCAL VOC 2007/2012 与 MS COCO 通用目标检测。", "baseline": "【② 基线】对比依赖 CPU Selective Search 的 R-CNN 与 Fast R-CNN。", "result": "【③ 结果】VGG-16 主干在 VOC 2007 达 73.2% mAP、VOC 2012 达 70.4% mAP，同时速度提至 5 FPS（消除手工提议瓶颈）。", "env": "【④ 形式】2015 年 NeurIPS 经典论文（后续 Mask R-CNN 将其直接扩展至实例分割）。", "limitation": "【⑤ 局限】单尺度末层特征图对极小目标不友好（后由 FPN 解决），且 5 FPS 尚难满足 30+ FPS 实时视频流。"}],
            },
        },
        "第二阶段逐 RoI 头部计算带来固定开销，原始单层特征图对极小目标分辨率不足，帧率低于单阶段实时检测器。",
        "production", 1, 0, [("07.02", "实例分割 Mask R-CNN 的直接前身")],
        [("D1_representation_architecture", "primary", "both", "CPU 手工 Selective Search 候选框 + 独立 CNN 特征提取", "共享特征图 + 全卷积 RPN 锚框提议 + RoI 对齐精修", "首次实现全 GPU 端到端两阶段目标检测。")],
        [("algorithm", "确立了长达数年的高精度目标检测与实例分割标准范式。")],
        "lit_ren_2015_faster_rcnn",
    ),

    # 5. YOLO (07.02)
    _make_entity(
        "model_yolo_2016", "model_architecture",
        "YOLO 单阶段实时目标检测",
        ["YOLO", "One-Stage Detector", "Real-Time Detection"],
        2016, "2016-06", "07.02",
        "两阶段检测器（如 Faster R-CNN）虽精度高，但先生成候选区域再逐框分类的流水线只有约 5 FPS，无法满足自动驾驶、视频监控和机器人毫秒级实时推理需求。",
        "彻底取消“先找候选框、再分类”的两阶段流水线，将目标检测直接建模为单次前向回归问题：把整张图划成 S×S 网格，单个卷积网络在一次评估中同时预测所有网格的边框坐标、置信度与类别概率。",
        {
            "what_it_is": "它是**开启毫秒级实时目标检测时代**的单阶段代表作（Redmon, Divvala, Girshick & Farhadi, CVPR 2016）。",
            "what_it_does": "整图只看一眼（一次前向传播）即直接回归全图所有物体边框与类别，将检测速度从几帧每秒推升至 45–155 FPS。",
            "block2": {
                "core_question": "YOLO v1 怎样把整张图的检测压缩成一次 7×7×30 的张量回归，又为此付出了什么定位代价？",
                "diagram": "vis_det_two_vs_one",
                "formula_groups": [{"name": "公式组 1：YOLO 网格单次回归输出张量维度", "math_key": "vis_yolo_tensor", "note": "对 S×S 网格（S=7），每个格子预测 B=2 个框的 (x, y, w, h, conf) 与 C=20 类条件概率，直接构成全图单次回归目标。"}],
                "symbol_table": [
                    ["S × S 网格 (7×7)", "全图空间划分", "物体中心落入哪个格子，就由该格子负责预测它"],
                    ["B 个预测框 (2)", "每格预测的候选边框数", "包含中心偏移、宽高与存在物体的置信度"],
                    ["45 FPS / 155 FPS", "实时推理吞吐", "基础版达 45 FPS，轻量 Fast YOLO 高达 155 FPS"],
                ],
                "worked_problem": {
                    "problem_title": "完整张量推演：验证 YOLO v1 在 VOC 20 类上的输出维度与单格瓶颈",
                    "given_data": ["PASCAL VOC 共 C = 20 个类别，YOLO v1 设网格 S = 7，每格预测 B = 2 个边界框（每框 5 个数值：x, y, w, h, confidence）"],
                    "steps": [
                        "第一步（计算单格输出长度）：每格预测 B × 5 + C = 2 × 5 + 20 = 30 个数值。",
                        "第二步（计算全图输出张量大小）：7 × 7 × 30 = 1,470 个预测值，一次前向直接出结果。",
                        "第三步（定位架构瓶颈）：因为每个格子在 v1 中只输出一组 C=20 类概率，若一群小鸟密集飞过同一个格子，该格只能预测一类，导致早期 YOLO 漏检密集小目标且定位误差偏高。",
                    ],
                    "verification": [
                        "速度-精度权衡印证：YOLO v1 在 VOC 2007 达 63.4% mAP 与 45 FPS（Fast YOLO 达 52.7% mAP 与 155 FPS），背景误检率反而低于 Fast R-CNN，但定位误差更高。",
                        "后续演进脉络：正是为了解决单格多目标与定位精度问题，后续 YOLOv2/v3 引入了锚框、多尺度特征预测并一直演进至今。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【全局视野实时快 vs 密集小目标定位偏弱】YOLO 看整张图做回归，极少把背景误判成物体且速度极快；但早期单尺度网格对成群小目标和极细长目标定位不如两阶段精细。",
                    "engineering_rule": "【工程经验】在视频流实时分析、自动驾驶感知、移动端与工业在线分拣场景中，现代 YOLO 系列（及实时 DETR）是绝对主力。",
                    "measured_bound": "【经典实测口径（Redmon et al., 2016 CVPR）】在 PASCAL VOC 2007 上（表 1，Titan X GPU 测速），基础版 YOLO 达到 63.4% mAP 与 45 FPS，Fast YOLO 达到 52.7% mAP 与 155 FPS（对比 Faster R-CNN VGG-16 在 K40 上为 5 FPS），且在艺术画作上跨域泛化显著优于 DPM 与 R-CNN。",
                },
                "control_intro": "部署单阶段检测器时的两个核心控制项：",
                "control_table": [
                    ["输入分辨率与骨干缩放", "FPS vs 小目标召回", "增大输入分辨率（如 448→640/1280）", "分辨率过小 → 远距离小物体在网格中直接消失", "分辨率翻倍 → 小目标召回大涨但算力平方级上升"],
                    ["置信度与 NMS 阈值", "漏检 vs 重复框", "过滤低分预测并合并重叠框", "置信度过低 → 满屏杂乱假阳性框", "NMS IoU 过低 → 拥挤重叠目标被误删"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：在高精度医疗/显微小目标任务中直接用低分辨率轻量 YOLO", "wrong": "把 2000×2000 病理切片强行缩成 416×416 喂给轻量模型。", "consequence": "微小病灶被下采样成 1–2 个像素，信息物理丢失。", "fix": "采用切片滑窗推理（SAHI）或保留高分辨率特征金字塔。"},
                    {"title": "翻车坑 ②：混淆不同 YOLO 代际（v1 无锚框 vs v3 多尺度锚框 vs 现代无锚头）", "wrong": "把 v1 的 7×7 单类限制误套用到现代 YOLOv8/v11 上。", "consequence": "对当前单阶段检测器的密集小目标能力产生误判。", "fix": "明确区分 2016 原版 v1 历史局限与现代多尺度 FPN/解耦头演进。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Redmon, Divvala, Girshick & Farhadi（2016，CVPR / arXiv:1506.02640）", "dataset_task": "【① 任务】PASCAL VOC 2007/2012 实时目标检测及 Picasso/People-Art 跨域检测。", "baseline": "【② 基线】对比两阶段 R-CNN / Fast R-CNN / Faster R-CNN 及传统 DPM。", "result": "【③ 结果】YOLO 达 63.4% mAP @ 45 FPS，Fast YOLO 达 52.7% mAP @ 155 FPS，且背景误报远少于 Fast R-CNN。", "env": "【④ 形式】2016 年 CVPR 经典论文（开启单阶段实时检测长青家族）。", "limitation": "【⑤ 局限】原版 v1 对密集小目标和精细边界框定位误差高于 Faster R-CNN。"}],
            },
        },
        "原版单尺度网格对密集紧挨的小目标召回受限，且定位边界精度略逊于两阶段精细回归。",
        "production", 1, 0, [("08.01", "实时端侧视觉感知的工程底座")],
        [("D1_representation_architecture", "primary", "both", "两阶段先生成候选区域再逐框分类", "全图单次前向回归网格边框与类别概率", "将目标检测速度推入 45–155 FPS 实时时代，背景误检率大幅下降。")],
        [("economy", "成为工业界实时视频分析、安防与机器人感知应用最广泛的检测架构家族。")],
        "lit_redmon_2016_yolo",
    ),

    # 6. U-Net (07.02)
    _make_entity(
        "model_unet_2015", "model_architecture",
        "U-Net 编解码跳跃连接与像素级分割",
        ["U-Net", "Skip Connection", "Image Segmentation"],
        2015, "2015-05", "07.02",
        "分类网络不断池化下采样虽然抓住了“图里有什么”的全局语义，却丢失了“边界精确在哪里”的像素空间坐标；而对每个像素周围开滑动窗口又存在海量重复计算。",
        "设计对称的 U 形编码器—解码器：左半收缩路径逐级下采样捕获全局语义，右半扩展路径逐级上采样恢复空间分辨率，并通过同尺度“跳跃连接（Skip Connection）”把编码器保留的高分辨率边缘特征直接拼接到解码器对应层。",
        {
            "what_it_is": "它是**像素级语义分割与现代扩散模型去噪主干的通用 U 形底座**（Ronneberger, Fischer & Brox, MICCAI 2015）。",
            "what_it_does": "用少量标注样本即可实现细胞级高精度像素分割，并在几年后意外成为 DDPM 与 Stable Diffusion 去噪网络的标准主干。",
            "block2": {
                "core_question": "U-Net 为什么必须把编码器浅层特征通过跳跃连接直接“抄近道”拼到解码器，只靠最底层瓶颈特征还原不行吗？",
                "diagram": "vis_unet_u",
                "formula_groups": [{"name": "公式组 1：U-Net 裁切对齐后沿通道拼接", "math_key": "vis_unet_skip", "note": "将收缩路径高分辨率特征图 F_enc 裁切对齐后，沿通道维度与上采样特征图 F_dec 拼接（延伸损失公式为带负号的加权像素交叉熵 E = −∑ w(x) log p_{ℓ(x)}(x)）。"}],
                "symbol_table": [
                    ["收缩路径 (Encoder)", "下采样提取语义特征", "分辨率减半、通道加倍，回答“这是什么物体”"],
                    ["扩展路径 (Decoder)", "上采样恢复像素坐标", "分辨率加倍、通道减半，回答“边界在哪里”"],
                    ["跳跃连接 (Concat)", "跨层高分辨率特征拼接", "把浅层精准空间边缘补回解码器，防止上采样糊成一团"],
                ],
                "worked_problem": {
                    "problem_title": "完整特征尺寸推演：追踪 U-Net 跳跃连接通道拼接与边界权重作用",
                    "given_data": ["（已裁切对齐的简化示例）编码器同尺度特征图尺寸为 128 × 128 × 128 通道；解码器上采样至此尺度后同样为 128 × 128 × 128 通道"],
                    "steps": [
                        "第一步（执行跳跃拼接）：不同于 ResNet 的逐元素相加，U-Net 沿通道维直接拼接（Concat），得到 128 × 128 × (128 + 128) = 128 × 128 × 256 通道。",
                        "第二步（融合局部与全局）：紧接着的 3×3 卷积同时读取来自编码器的“精准像素边缘”和来自深层的“全局物体语义”，输出 128 个融合通道。",
                        "第三步（理解跨界复用）：同一套“多尺度下采样 + 跳跃拼接恢复全分辨率像素输出”机制，与扩散模型每一步预测全图噪声的需求完全同构，因此直接成为扩散模型主干。",
                    ],
                    "verification": [
                        "无全连接层优势：全卷积结构让 U-Net 可接受任意尺度图像（或通过镜像填充无缝分块推理大图）。",
                        "小样本医学突破：配合弹性形变数据增强，U-Net 仅用约 30 张标注电镜切片即在 ISBI 细胞分割挑战赛夺冠。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【局部精细定位极强 vs 纯卷积全局感受野受限】U-Net 在医学细胞、遥感道路等精细边界分割上表现极佳；但纯卷积主干跨半张图的长距离依赖建模仍不如自注意力（因此后续出现了 TransUNet 与带 Cross-Attention 的扩散 U-Net）。",
                    "engineering_rule": "【工程经验】凡是需要“输入一张图、输出一张同分辨率逐像素预测/去噪图”的任务，U-Net（或结合 Transformer 的混合 U-Net / DiT）是首选结构。",
                    "measured_bound": "【经典实测口径（Ronneberger et al., 2015 MICCAI）】在 ISBI 神经元电镜切片分割挑战赛中超越此前滑动窗口 CNN 最佳方法，并在 2015 ISBI 细胞追踪挑战赛（PhC-U373 与 DIC-HeLa 两个最难光学显微组别，IoU 达 92.03% 与 77.56%）以大幅优势夺冠。",
                },
                "control_intro": "训练 U-Net 分割或去噪网络时的两个核心控制点：",
                "control_table": [
                    ["边界加权损失 / Dice Loss", "防粘连与类别不平衡", "背景占 95% 像素时前景梯度被淹没", "只用普通交叉熵 → 粘连细胞融成一团或小病灶全漏", "加边界权重或 Dice+CE 联合损失 → 边缘锐利分离"],
                    ["数据增强与弹性形变", "小样本医学泛化", "标注切片极少时扩充几何形变不变性", "不做弹性增强 → 几十张切片迅速过拟合", "弹性形变增强 → 极少标注即可稳定泛化"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：医疗小目标分割只用普通 Pixel Cross-Entropy 损失", "wrong": "病灶只占全图 1% 像素时直接用等权交叉熵训练。", "consequence": "模型全部预测成背景也能拿 99% 像素准确率，但病灶召回率为 0。", "fix": "搭配 Dice Loss、Focal Loss 或空间边界加权图。"},
                    {"title": "翻车坑 ②：图像尺寸不能被 2^4=16 整除导致跳跃拼接报错", "wrong": "输入奇偶任意尺寸图像经 4 次池化再上采样。", "consequence": "解码器尺寸与编码器差 1 个像素，Concat 直接维度不匹配崩溃。", "fix": "输入前填充至 16/32 的整数倍，或在拼接前做中心裁剪/双线性插值对齐。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Ronneberger, Fischer & Brox（2015，MICCAI / arXiv:1505.04597）", "dataset_task": "【① 任务】ISBI 神经元电镜切片分割与 PhC-U373 / DIC-HeLa 细胞追踪分割。", "baseline": "【② 基线】对比滑动窗口卷积网络（Ciresan 等）及传统医学图像分割方案。", "result": "【③ 结果】全面刷新电镜与细胞追踪榜单（PhC-U373 IoU 92.03%、DIC-HeLa IoU 77.56%），用极少标注样本实现像素级精准分割。", "env": "【④ 形式】2015 年 MICCAI 经典论文（后亦广泛用作扩散模型去噪主干）。", "limitation": "【⑤ 局限】纯卷积编码器全局长距交互较弱（后常融入自注意力或被 DiT 替代）。"}],
            },
        },
        "纯卷积局部感受野难以直接建模超长距全局语义关联（后续扩散主干通过嵌入自注意力加以弥补）。",
        "production", 1, 0, [("07.04", "Latent Diffusion / Stable Diffusion 的核心去噪主干")],
        [("D1_representation_architecture", "primary", "both", "逐像素滑动窗口 CNN 或无跳跃连接的粗暴上采样", "对称 U 形编码-解码 + 同尺度高分辨率特征跳跃拼接", "兼顾全局语义与亚像素边界定位，并成为图像分割与扩散去噪通用底座。")],
        [("algorithm", "横跨医学影像分割、遥感测绘与生成式扩散模型三大领域的核心架构。")],
        "lit_ronneberger_2015_unet",
    ),

    # 7. ViT (07.02)
    _make_entity(
        "model_vit_2020", "model_architecture",
        "Vision Transformer (ViT) 与视觉注意力统一",
        ["ViT", "Vision Transformer", "Patch Embedding"],
        2020, "2020-10", "07.02",
        "NLP 已经靠标准 Transformer 实现大一统，而计算机视觉长期认为图像必须依赖卷积的局部平移不变性归纳偏置，导致视觉与语言架构割裂，难以直接统一成多模态大模型。",
        "直接把图像切分为固定大小的 16×16 图像块（Patch），线性投影成一维 Patch Token 序列并加上位置编码与 `[CLS]` 标记，原封不动送入标准 Transformer 编码器执行全局自注意力，证明在海量数据预训练下纯注意力完全可以取代卷积。",
        {
            "what_it_is": "它是**打破 CNN 在视觉领域绝对统治、实现“视觉-语言”架构大一统的关键桥梁**（Dosovitskiy et al., ICLR 2021）。",
            "what_it_does": "把二维图像转化为 1D Patch Token 序列交给标准 Transformer 处理，让视觉骨干从此可以直接接入 CLIP、VLM 与多模态大模型。",
            "block2": {
                "core_question": "ViT 怎样把一张 224×224 的二维图像变成 Transformer 能读懂的序列，为什么小数据集上反而比 ResNet 弱？",
                "diagram": "vis_vit_patch",
                "formula_groups": [{"name": "公式组 1：图像分块数量与线性投影嵌入", "math_key": "vis_vit_patch", "note": "将 H×W 图像拆成 N = (H×W)/P² 个 P×P 图像块，经线性投影 E 映射为 D 维 Token 并拼接 [CLS] 与可学习位置编码 E_pos。"}],
                "symbol_table": [
                    ["P × P Patch (16×16)", "视觉“词元”基本切片", "替代像素级注意力，把 224×224 从 50,176 降到 196 个 Token"],
                    ["N = 196 + 1 ([CLS])", "送入编码器的总序列长度", "全局自注意力在第一层就能让左上角与右下角直接对话"],
                    ["归纳偏置权衡", "缺乏 CNN 局部平移先验", "小数据易过拟合，但 JFT-300M 大数据预训练后反超 CNN"],
                ],
                "worked_problem": {
                    "problem_title": "完整序列与计算推演：计算 ViT-Base/16 的 Patch Token 数与首层嵌入维度",
                    "given_data": ["输入 RGB 图像 224 × 224 × 3，Patch 大小 P = 16，Transformer 隐藏维度 D = 768"],
                    "steps": [
                        "第一步（计算图像块数量）：N = (224 / 16) × (224 / 16) = 14 × 14 = 196 个图像 Patch Token。",
                        "第二步（加上分类头标记）：总输入序列长度为 196 + 1 = 197 个 Token（若直接对像素做自注意力，序列长 50,176，注意力矩阵将大 65,000 倍！）。",
                        "第三步（计算单个 Patch 展平与投影）：每块含 16 × 16 × 3 = 768 个原始像素值，经线性矩阵 768 × 768 投影并加位置编码，即与 NLP 词嵌入完全同构。",
                    ],
                    "verification": [
                        "数据规模门槛印证：原论文图 3 显示，仅在 ImageNet-1k（130 万图）从头训时 ViT 弱于同算力 ResNet；但预训练至 ImageNet-21k（1400 万）或 JFT-300M（3 亿图）后，ViT-Huge/14 在 ImageNet 达 88.55% 反超 BiT ResNet。",
                        "生态统一意义：正因为图像被表示成了与文字完全同构的 Token 序列，才直接催生了后续 CLIP、LLaVA 与 DiT（Diffusion Transformer）。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【全局缩放上限高 vs 小数据样本效率低】ViT 放弃了卷积的局部性先验，必须靠海量数据或强力蒸馏/数据增强（DeiT）才能学会空间拓扑；此外固定 16×16 分块对超精细像素级边缘任务需配合层级设计（如 Swin）或高分微调。",
                    "engineering_rule": "【工程经验】当前多模态大模型（VLM）的视觉编码器几乎统一采用 ViT（如 CLIP-ViT / SigLIP / DINOv2）；而在纯端侧极小数据集快速训练时，现代卷积（ConvNeXt）或混合架构仍有训练便捷优势。",
                    "measured_bound": "【经典实测口径（Dosovitskiy et al., 2021 ICLR / arXiv:2010.11929）】经 JFT-300M 大规模预训练后，ViT-H/14 在 ImageNet 达 88.55% Top-1、CIFAR-100 达 94.55%、VTAB 达 77.63%，同时预训练计算成本低于对比的高性能卷积网络 BiT。",
                },
                "control_intro": "使用或微调 ViT 时的两个核心控制点：",
                "control_table": [
                    ["Patch 大小 (32 vs 16 vs 14)", "计算复杂度 vs 空间粒度", "控制 Token 数 N = (H/P)²", "P=32 → 速度极快但丢失细小文字/边缘细节", "P=14/16 → 细节饱满但自注意力计算量显著增大"],
                    ["预训练数据量与强正则 (DeiT)", "克服无卷积先验", "仅 1M 样本从头训时如何防过拟合", "ImageNet-1k 无强增强直接训 ViT → 精度低于 ResNet", "大规模预训练或强蒸馏/Mixup/RandAug → 反超 CNN"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：在几千张私有小数据集上从头随机初始化训练 ViT", "wrong": "不加载预训练权重，直接从零训练 ViT-Base。", "consequence": "缺乏局部平移先验，极易过拟合且空间结构学不出来。", "fix": "一律加载 CLIP / DINOv2 / ImageNet-21k 预训练权重微调，或选用带强正则的轻量模型。"},
                    {"title": "翻车坑 ②：高分辨率推理时忘记对位置编码做 2D 插值", "wrong": "224 预训练的 ViT 直接输入 448×448 图像却不插值位置编码。", "consequence": "Token 数从 196 变成 784，位置编码维度直接报错或空间错乱。", "fix": "对 2D 网格位置编码执行双三次（Bicubic）插值适配新网格。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Dosovitskiy 等（2021，ICLR / arXiv:2010.11929）", "dataset_task": "【① 任务】ImageNet、CIFAR-10/100、Oxford-IIIT Pets 及 VTAB 19 项视觉迁移基准。", "baseline": "【② 基线】对比大规模卷积基线 BiT（Big Transfer ResNet）与 Noisy Student EfficientNet。", "result": "【③ 结果】JFT-300M 预训练的 ViT-H/14 在 ImageNet 达 88.55%、CIFAR-100 达 94.55%，以更少预训练算力超越顶尖 CNN。", "env": "【④ 形式】2021 年 ICLR 经典论文（确立视觉与多模态通用编码器底座）。", "limitation": "【⑤ 局限】中等以下数据规模从头训练效率不如 CNN，且原生单尺度 Token 序列对高分辨密集预测需做二次适配。"}],
            },
        },
        "缺乏原生局部归纳偏置导致小样本从头训练容易过拟合，高分辨率下全局自注意力复杂度随 Patch 数呈平方级增长。",
        "production", 1, 1, [("05.04", "Transformer 向视觉领域的跨模态架构统一")],
        [("D1_representation_architecture", "primary", "both", "以局部滑动卷积核与层级池化为主导的 CNN", "16×16 图像块切片 + 纯标准 Transformer 全局自注意力", "彻底打通视觉与语言模型的架构壁垒，奠定现代 VLM 视觉编码器统一标准。")],
        [("algorithm", "引发视觉主干从 CNN 向 Transformer 迁移，直接催生 CLIP、DINOv2 与多模态大模型。")],
        "lit_dosovitskiy_2020_vit",
    ),

    # 8. NeRF (07.03)
    _make_entity(
        "model_nerf_2020", "model_architecture",
        "NeRF 神经辐射场与可微体渲染",
        ["NeRF", "Neural Radiance Fields", "Volume Rendering"],
        2020, "2020-03", "07.03",
        "传统多视角三维重建（如 SfM+MVS 网格/点云）在遇到反光表面、半透明物体、毛发或稀疏视角时，几何重建极易出现空洞与伪影，难以合成照片级真实感新视角。",
        "放弃显式三角网格，直接用一个全连接神经网络（MLP）隐式表示连续三维场景：输入空间 3D 坐标与 2D 观察方向 (x, y, z, θ, φ)，输出体密度 σ 与视角相关颜色 c，再沿每条相机光线积分体渲染成像素，通过多视角真值图像反向传播端到端优化场景。",
        {
            "what_it_is": "它是**掀起神经渲染与隐式三维重建浪潮的开创性范式**（Mildenhall et al., ECCV 2020）。",
            "what_it_does": "仅凭一组带已知相机位姿的稀疏照片，就能学出带有真实光影反射、遮挡关系与细腻几何的连续三维场景，并从任意未见过的新角度渲染照片级视图。",
            "block2": {
                "core_question": "NeRF 怎样把二维照片的像素误差反向传播进连续三维空间，为什么非要给坐标加上高频位置编码（Positional Encoding）？",
                "diagram": "vis_nerf_ray",
                "formula_groups": [{"name": "公式组 1：可微体积渲染光线颜色积分离散公式", "math_key": "vis_nerf_render", "note": "沿相机射线采样 N 个点，累积透射率 T_i = exp(-∑ σ_j δ_j) 与不透明度 α_i = 1 - exp(-σ_i δ_i) 相乘后加权求和各点颜色 c_i，全程可微。"}],
                "symbol_table": [
                    ["5D 输入 (x,y,z,θ,φ)", "空间位置 + 观察视角方向", "密度 σ 只依赖位置保证多视角几何一致，颜色 c 依赖视角刻画高光"],
                    ["高频位置编码 γ(p)", "多频 sin/cos 升维映射", "打破 MLP 天然偏向低频平滑的“谱偏置”，渲染出锐利高频纹理"],
                    ["可微体渲染 C(r)", "沿射线的软透明加权求和", "无需真实 3D 几何监督，仅靠 2D 照片重建损失即可端到端反传"],
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算一条射线 2 个采样点的体积渲染合成像素颜色",
                    "given_data": ["某射线经由近到远 2 个采样点：点 1 步长 δ₁=1.0、密度 σ₁=0.5、颜色 c₁=0.8（灰白）；点 2 步长 δ₂=1.0、密度 σ₂=1.0、颜色 c₂=0.2（深色）"],
                    "steps": [
                        "第一步（计算各点不透明度 α_i = 1 − e^(−σ_i δ_i)）：α₁ = 1 − e^(−0.5) ≈ 0.3935；α₂ = 1 − e^(−1.0) ≈ 0.6321。",
                        "第二步（计算累积透射率 T_i）：到达点 1 未被遮挡，T₁ = 1.0；到达点 2 前只经过点 1，T₂ = e^(−0.5) ≈ 0.6065。",
                        "第三步（加权合成最终像素颜色）：C(r) = T₁α₁c₁ + T₂α₂c₂ = 1.0×0.3935×0.8 + 0.6065×0.6321×0.2 ≈ 0.3148 + 0.0767 = 0.3915。",
                    ],
                    "verification": [
                        "权重物理校验：总吸收权重 T₁α₁ + T₂α₂ = 0.3935 + 0.3834 = 0.7769 < 1，剩余约 0.2231 透过背景（若加背景色则恰补全为 1）。",
                        "算力瓶颈暴露：每渲染 1 个像素都要沿着射线查询几十到上百次 MLP，一张 800×800 图像需查询上亿次，导致原版 NeRF 渲染一张图需数十秒！",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【新视角合成画质极佳 vs 训练/渲染极慢】NeRF 把整座场景压缩在一个仅几 MB 的 MLP 权重里，画质细腻；但每像素上百次神经网络前向查询导致实时渲染极其困难（直到 Instant-NGP 哈希网格与 3DGS 才彻底提速）。",
                    "engineering_rule": "【工程经验】若目标是**静态场景极高帧率实时漫游**（如数字孪生、VR、游戏资产），优先选用 3D Gaussian Splatting；NeRF 及其变体则在需要隐式连续场约束或少量视角补全中仍有研究价值。",
                    "measured_bound": "【经典实测口径（Mildenhall et al., 2020 ECCV）】在 NeRF Synthetic 合成集上 NeRF 的 PSNR/SSIM/LPIPS 均领先对比基线；在 LLFF 真实前向场景上 NeRF 的 PSNR 与 SSIM 较好，但越低越好的 LPIPS 为 NeRF 0.250 对 LLFF 0.212（表 1），但原版在单卡上优化单个场景需数小时至十余小时，渲染单帧亦需数十秒。",
                },
                "control_intro": "优化 NeRF 场景质量时的两个关键控制项：",
                "control_table": [
                    ["位置编码最高频率 L", "纹理锐度 vs 过拟合噪点", "映射 sin/cos 的最高倍频（位置 L=10, 方向 L=4）", "不加位置编码 → 画面模糊像糊了一层油画", "频率过高且视角极稀疏 → 产生漂浮噪点"],
                    ["粗-精两级分层采样 (Hierarchical)", "采样算力分配", "先粗采 64 点再用体密度权重精采 128 点", "均匀死采 → 大量算力浪费在透明空气里", "分层采样 → 把算力集中到物体真实表面附近"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：输入照片的相机位姿（COLMAP）不准或存在动态物体", "wrong": "手机随手拍有运动行人且未标定准确位姿直接喂给 NeRF。", "consequence": "射线交点无法在三维空间对齐，整片场景变成重影“鬼影云”。", "fix": "确保静态场景拍摄、特征点丰富以保证 COLMAP 位姿收敛，或使用位姿联合优化变体。"},
                    {"title": "翻车坑 ②：忘记对 5D 坐标做高频位置编码直接喂入标准 MLP", "wrong": "把原始 (x, y, z) 直接输入 ReLU MLP。", "consequence": "由于神经网络的谱偏置（Spectral Bias），高频细节全部丢失。", "fix": "必须加上多频正余弦位置编码或哈希特征网格（Instant-NGP）。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Mildenhall 等（2020，ECCV / arXiv:2003.08934）", "dataset_task": "【① 任务】Synthetic 合成物体与 LLFF 真实复杂场景的稀疏视角新视角合成。", "baseline": "【② 基线】对比体素神经渲染（NV）、SRN 与多平面图像（LLFF）。", "result": "【③ 结果】合成集全面领先；真实前向场景 PSNR/SSIM 领先，但 LPIPS 为 NeRF 0.250 vs LLFF 0.212（表 1）。", "env": "【④ 形式】2020 年 ECCV 最佳论文荣誉提名（开启神经辐射场爆发时代）。", "limitation": "【⑤ 局限】逐射线密集 MLP 查询导致训练与渲染极慢，且隐式权重难以直接做局部几何编辑。"}],
            },
        },
        "每像素需沿射线密集采样上百次 MLP 前向计算，导致训练耗时数小时、渲染帧率远低于实时要求，且隐式场难以直接编辑。",
        "historical", 1, 0, [("07.01", "依赖 SIFT+SfM 提供的精确多视角相机位姿先验")],
        [("D1_representation_architecture", "primary", "both", "显式离散三角网格 / 体素栅格 + 纹理贴图", "连续 5D MLP 隐式辐射场 + 可微体渲染", "摆脱离散网格拓扑限制，仅靠 2D 照片监督即可重建照片级连续 3D 场景。")],
        [("algorithm", "引爆 2020–2023 神经渲染研究热潮，并直接推动后续 3D Gaussian Splatting 的实时化革命。")],
        "lit_mildenhall_2020_nerf",
    ),

    # 9. 3D Gaussian Splatting (07.03)
    _make_entity(
        "model_3dgs_2023", "model_architecture",
        "3D Gaussian Splatting 与实时辐射场光栅化",
        ["3DGS", "Gaussian Splatting", "Real-Time 3D"],
        2023, "2023-08", "07.03",
        "NeRF 虽然画质惊艳，但每条光线逐点查询神经网络的体积渲染在算力上天然缓慢，难以在消费级显卡上跑出 1080p 实时高帧率，同时隐式权重难以直观裁剪编辑。",
        "用数百万个显式可微的各向异性 3D 高斯椭球（包含位置、协方差旋转缩放、不透明度与球谐颜色）直接表达三维场景；渲染时彻底抛弃逐像素光线步进，改用基于 GPU 瓦片（Tile-based）排序的极速可微光栅化（Splatting）投影到屏幕。",
        {
            "what_it_is": "它是**将辐射场画质与游戏级 100+ FPS 实时渲染统一到一起的革命性 3D 表征**（Kerbl et al., SIGGRAPH 2023）。",
            "what_it_does": "从多视角照片 + SfM 稀疏点云出发，在几分钟至半小时内重建出可实时交互漫游、画质追平甚至超越顶尖 NeRF 的显式三维场景。",
            "block2": {
                "core_question": "3DGS 为什么能比 NeRF 快上百倍？显式 3D 高斯椭球配合瓦片光栅化到底省掉了什么计算？",
                "diagram": "vis_3dgs_splat",
                "formula_groups": [{"name": "公式组 1：前向到后向 Alpha 混合光栅化公式", "math_key": "vis_3dgs_alpha", "note": "将投影到屏幕瓦片内的 3D 高斯按深度从前到后排序，按 α-blending 逐个累积颜色与透射率（§4），全程无需神经网络采样。"}],
                "symbol_table": [
                    ["3D 高斯椭球 (μ, Σ)", "显式空间基元（位置+旋转+缩放）", "类似可拉伸旋转的半透明彩色椭圆云，自适应贴合物体表面"],
                    ["球谐函数 (SH)", "视角相关颜色系数", "不跑神经网络即可用轻量多项式拟合金属反光与高光"],
                    ["Tile 光栅化 (16×16)", "GPU 共享内存排序混合", "只把落入当前屏幕瓦片的高斯按深度排序叠加，跳过所有空白空间"],
                ],
                "worked_problem": {
                    "problem_title": "完整数值推演：计算两个前后遮挡投影高斯的 Alpha 混合像素颜色",
                    "given_data": ["某屏幕像素上按深度从前到后重叠 2 个投影高斯：前高斯 G₁ 不透明度 α₁ = 0.60、颜色 c₁ = 0.90；后高斯 G₂ 不透明度 α₂ = 0.80、颜色 c₂ = 0.20"],
                    "steps": [
                        "第一步（计算前高斯 G₁ 的颜色贡献）：T₁ = 1.0，贡献 = 1.0 × 0.60 × 0.90 = 0.540。",
                        "第二步（计算穿过 G₁ 后的剩余透射率 T₂）：T₂ = 1 − α₁ = 1 − 0.60 = 0.40。",
                        "第三步（累加后高斯 G₂ 的贡献与最终像素颜色）：G₂ 贡献 = 0.40 × 0.80 × 0.20 = 0.064；最终颜色 C = 0.540 + 0.064 = 0.604（剩余 0.40 × 0.20 = 0.080 透射至背景）。",
                    ],
                    "verification": [
                        "密度自适应控制（§5.2）：训练中自动对重建欠拟合的大高斯执行分裂或克隆，对几乎全透明的高斯执行剪枝。",
                        "与 NeRF 算力对比：该混合在 GPU 16×16 瓦片内完成，全程零 MLP 查询，从而在 A6000 上实现 100+ FPS 实时渲染（表 1）。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【实时高画质显式表征 vs 点云存储体积大】3DGS 渲染极快且可局部编辑，但数百万个高斯椭球（每个含位置、四元数、缩放、不透明度及 48 个球谐系数）存储文件往往达数百 MB，远大于几 MB 的隐式 NeRF 权重，且在未见视角外推时容易露出扁平“片状伪影”。",
                    "engineering_rule": "【工程经验】当前三维重建与实时空间渲染首选 3DGS（配合压缩量化减小文件体积）；在动态视频 4D 重建与具身机器人场景仿真中正加速普及。",
                    "measured_bound": "【经典实测口径（Kerbl et al., 2023 SIGGRAPH / arXiv:2308.04079）】在 Mip-NeRF 360、Tanks & Temples 与 Deep Blending 等基准上，3DGS 在保持与此前最优隐式方法（如 Mip-NeRF 360）相当甚至更优画质的同时，实现首个高画质 1080p 实时新视角渲染（30+ 至 100+ FPS），且训练时间缩至几分钟至半小时级（与最快方法 Instant-NGP 同级）。",
                },
                "control_intro": "训练与优化 3DGS 场景时的两个核心控制点：",
                "control_table": [
                    ["致密化梯度阈值 & 剪枝频率", "细节锐度 vs 显存膨胀", "决定何时克隆/分裂高斯与清理透明噪点", "阈值过低 → 高斯数量暴涨至千万级爆显存", "阈值过高 → 远处树叶/细枝模糊欠重建"],
                    ["球谐阶数 (SH Degree 0–3)", "高光表现 vs 存储大小", "每个高斯用多少阶球谐表达视角颜色", "阶数=0 → 只剩漫反射没有反光，但省 ~75% 空间", "阶数=3 → 真实玻璃金属高光，但单高斯占 59 浮点数"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接把 3DGS 重建结果当成精确物理碰撞网格使用", "wrong": "未做表面提取（如 SuGaR/2DGS），直接拿 3D 高斯中心做机器人抓取碰撞。", "consequence": "3D 高斯常漂浮在表面外层或呈扁平针状，表面法线与真实几何存在偏差。", "fix": "采用 2DGS / 表面正则化或 TSDF 融合提取水密三角网格。"},
                    {"title": "翻车坑 ②：相机远近跨度极大时未限制大高斯产生“针状伪影”", "wrong": "稀疏视角下允许高斯在屏幕外无限拉长。", "consequence": "换到极端新视角时出现刺眼的“长针/飞片”伪影。", "fix": "引入多尺度抗锯齿（Mip-Splatting）或限制最大协方差尺度。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Kerbl, Kopanas, Leimkuehler & Drettakis（2023，SIGGRAPH / arXiv:2308.04079）", "dataset_task": "【① 任务】Mip-NeRF 360、Tanks & Temples、Deep Blending 多视角 1080p 新视角合成。", "baseline": "【② 基线】对比 Mip-NeRF 360（顶尖画质）与 Instant-NGP / Plenoxels（最快训练）。", "result": "【③ 结果】画质追平或超越 Mip-NeRF 360，训练速度与 Instant-NGP 同级，并首次实现高质量 1080p 实时（≥30–100+ FPS）渲染。", "env": "【④ 形式】2023 年 SIGGRAPH 经典论文（开源 CUDA 光栅化管线成为行业标准）。", "limitation": "【⑤ 局限】模型文件体积远大于隐式 NeRF，且原生非水密表面需额外正则化才能导出优质网格。"}],
            },
        },
        "数百万高斯椭球带来数百 MB 级别存储与显存占用，且原生为离散半透明基元而非水密物理表面网格。",
        "production", 1, 1, [("07.01", "依赖 SIFT/COLMAP 初始化的稀疏 SfM 点云与相机位姿")],
        [("D1_representation_architecture", "primary", "both", "NeRF 隐式 MLP 权重 + 逐光线神经网络采样", "显式各向异性 3D 高斯椭球 + 可微瓦片 GPU 光栅化", "在保持辐射场照片级画质的同时，实现 1080p 游戏级实时交互渲染。")],
        [("algorithm", "迅速取代传统 NeRF 成为 3D 重建、空间计算与虚拟制片的主流实时渲染底座。")],
        "lit_kerbl_2023_3dgs",
    ),

    # 10. Latent Diffusion / Stable Diffusion (07.04)
    _make_entity(
        "model_ldm_sd_2022", "model_architecture",
        "Latent Diffusion / Stable Diffusion 潜空间扩散生成",
        ["LDM", "Stable Diffusion", "Latent Diffusion"],
        2022, "2022-04", "07.04",
        "原始像素空间扩散模型（如 DDPM）虽然生成质量稳定且无 GAN 模式坍塌，但在 512×512 或更高分辨率像素空间直接跑几十步去噪，训练需数百 GPU 天、推理极慢，普通研究者与创作者根本用不起。",
        "将视觉生成拆成两阶段解耦：先用预训练自编码器（VAE）把高维图像尽量保留感知质量地有损压缩进低维潜空间（如 8 倍空间下采样）；再在紧凑潜空间中用带 Cross-Attention 条件注入的 U-Net 执行扩散去噪，最后由解码器一键还原为高清图像。",
        {
            "what_it_is": "它是**引爆全球 AI 绘画与可控视觉生成生态的开源扩散架构**（Rombach et al., CVPR 2022，直接催生 Stable Diffusion）。",
            "what_it_does": "把扩散去噪计算量压缩数十倍，并通过交叉注意力灵活接入文本、边界框与语义图条件，使消费级单卡也能生成高分辨率图像。",
            "block2": {
                "core_question": "Latent Diffusion 为什么不在像素空间直接去噪，而是要先经 VAE 压进潜空间？计算量到底省在哪里？",
                "diagram": "vis_ldm_latent",
                "formula_groups": [{"name": "公式组 1：潜空间条件扩散去噪目标", "math_key": "vis_ldm_loss", "note": "编码器先将图像 x 压成潜特征 z = E(x)，去噪网络 ε_θ(z_t, t, τ_θ(y)) 在潜空间预测噪声，文本/条件编码 τ_θ(y) 通过 Cross-Attention 注入 U-Net 中间层。"}],
                "symbol_table": [
                    ["z = E(x) (潜空间压缩)", "如 512×512×3 → 64×64×4", "空间分辨率降 8 倍、像素总量降 64 倍，保留感知细节"],
                    ["Cross-Attention (Q, K, V)", "多模态条件注入桥梁", "图像空间特征做 Q，文本编码器（CLIP/T5）输出做 K, V"],
                    ["感知压缩 vs 语义生成", "两阶段职责解耦", "VAE 管高频像素细节还原，扩散模型专注低维语义结构生成"],
                ],
                "worked_problem": {
                    "problem_title": "完整维度与算力推演：计算 512×512 图像进入 LDM-8 潜空间后的张量压缩比",
                    "given_data": ["以基于 LDM 的 Stable Diffusion v1 配置为例：原始 RGB 图像为 512 × 512 × 3，采用下采样因子 f = 8 的自编码器（潜空间通道数 C_z = 4）"],
                    "steps": [
                        "第一步（计算原始像素空间元素总数）：512 × 512 × 3 = 786,432 个浮点数。",
                        "第二步（计算 f=8 潜空间张量尺寸与元素总数）：空间高宽各除以 8 得 64 × 64，总元素数为 64 × 64 × 4 = 16,384 个浮点数。",
                        "第三步（计算空间与张量压缩比）：空间像素格点缩小为 1/64，总张量元素数由 786,432 压缩至 16,384（48 倍元素压缩）；同条件下若对比全分辨率自注意力矩阵格子数，则由 262,144² 降至 4,096²（缩小 4,096 倍）。",
                    ],
                    "verification": [
                        "两阶段解耦校验：VAE 的重建质量上限决定了生成图的纹理清晰度天花板（SD v1 与 SDXL 均沿用 4 通道潜空间 VAE，直到后续 SD3 与 FLUX 才升级至 16 通道 VAE 修复小字/细节糊化）。",
                        "生态影响：这一“潜空间去噪 + 文本交叉注意力”框架迅速延展到 Sora/Wan 等潜空间视频生成模型（把 U-Net 换成 DiT）。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【潜空间高效高质 vs VAE 细节损失与多步采样延迟】LDM 在单卡推理与开源微调（LoRA/ControlNet）上极为友好，但极小文字、远景人脸仍受限于 f=8 潜空间有损压缩，且多步迭代去噪慢于单步生成（需靠 LCM/Flow Matching/蒸馏缩减步数）。",
                    "engineering_rule": "【工程经验】当前图像与视频生成主流均沿用 LDM 范式（“VAE 压缩进潜空间 + 扩散/流匹配去噪”），主干正从 U-Net 全面演进至 DiT（Diffusion Transformer）。",
                    "measured_bound": "【经典实测口径（Rombach et al., 2022 CVPR / arXiv:2112.10752）】相比像素空间扩散模型大幅削减训练与推理算力；在图像修复、类条件 ImageNet 合成及文本生图上取得当时领先 FID，50–200 步 DDIM 采样即可稳定出图。",
                },
                "control_intro": "使用潜空间扩散生成时的两个核心控制旋钮：",
                "control_table": [
                    ["无分类器引导系数 (CFG Scale)", "文本遵循度 vs 画面自然度", "放大条件预测与无条件预测的差值", "CFG 过低（如 1.5）→ 忽略提示词乱画", "CFG 过高（如 15+）→ 色彩过饱和、边缘锐化失真"],
                    ["潜空间下采样率 f (4 vs 8 vs 16)", "计算速度 vs 高频细节保留", "控制 VAE 空间压缩倍率", "f 过大 → 小字与手指细节在潜空间丢失", "f 过小 → 去噪计算量反弹接近像素扩散"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：试图在潜空间扩散里只靠加大去噪步数修复 VAE 本身的模糊", "wrong": "用 4 通道 f=8 VAE 生成极小密排文字，指望把采样步数从 20 加到 200 变清晰。", "consequence": "高频文字信息在 VAE 编码阶段已被压损，去噪步数再多也无法突破解码器重建上限。", "fix": "升级至 16 通道 VAE（如 SD3 / FLUX）或提高生成分辨率（注：SDXL 仍使用 4 通道 VAE）。"},
                    {"title": "翻车坑 ②：CFG 系数拉得过高导致画面“烧焦”过曝", "wrong": "为了强迫模型听话把 CFG 设到 20 以上。", "consequence": "梯度引导过冲，画面出现高对比度伪影和塑料感。", "fix": "通常将 CFG 控制在 5.0–8.5（或采用动态阈值缩放）。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Rombach, Blattmann, Lorenz, Esser & Ommer（2022，CVPR / arXiv:2112.10752）", "dataset_task": "【① 任务】无条件图像合成、图像修复（Inpainting）、语义布局生图与文本条件高分辨率生图。", "baseline": "【② 基线】对比像素空间扩散模型（ADM/DDPM）、自回归 VQGAN-Transformer 及 GAN 模型。", "result": "【③ 结果】在大幅降低训练 GPU 天数与采样耗时的前提下，刷新图像修复与多类条件生成 FID 纪录。", "env": "【④ 形式】2022 年 CVPR 经典论文（开源代码与权重直接催生 Stable Diffusion 社区）。", "limitation": "【⑤ 局限】受限于第一阶段 VAE 压缩重构误差，且多步迭代采样仍慢于单步模型。"}],
            },
        },
        "第一阶段 VAE 压缩决定高频小字与微小人脸的清晰度上限，且多步迭代去噪仍慢于单步前向模型。",
        "production", 1, 0, [("05.03.04", "DDPM 扩散模型走向高分辨率实用的潜空间工程化"), ("07.02", "复用 U-Net 作为潜空间去噪主干")],
        [("D1_representation_architecture", "primary", "both", "直接在高维像素空间逐像素迭代去噪（DDPM）", "VAE 潜空间压缩 + Cross-Attention 条件 U-Net 去噪", "把高分辨率扩散生成的算力门槛从数百 GPU 天拉进消费级单卡可用区间。")],
        [("economy", "引爆 Stable Diffusion 开源生态、ControlNet 可控生成与后续视频扩散模型革命。")],
        "lit_rombach_2022_ldm",
    ),

    # 11. Whisper (08.01)
    _make_entity(
        "model_whisper_2022", "model_architecture",
        "Whisper 大规模弱监督零样本语音识别",
        ["Whisper", "Weakly-Supervised ASR", "Zero-Shot Speech"],
        2022, "2022-12", "08.01",
        "传统语音识别模型即使在干净基准（如 LibriSpeech）上把词错误率刷到极低，一旦放到真实噪声、口音、专业术语或多语种混合场景中，未经目标域微调就会性能剧降。",
        "放弃小规模精标数据集 + 微调范式，直接收集互联网 68 万小时（680,000 小时）多语种多任务弱监督音频-文本对，用标准 Encoder-Decoder Transformer 将 80 通道对数梅尔频谱统一映射为带任务特殊标记的文本序列（同时承担多语种转录、外语语音译成英语 X→en 与语种识别，图 1）。",
        {
            "what_it_is": "它是**用超大规模弱监督数据打破 ASR 跨领域泛化死结的通用语音底座**（Radford et al., 2022 / ICML 2023）。",
            "what_it_does": "不经任何下游数据集微调（Zero-Shot），即可在强噪声、口音、多语种转录与 X→英语语音翻译任务上直接取得接近或追平专业监督系统的鲁棒表现。",
            "block2": {
                "core_question": "Whisper 在模型架构上几乎没改标准 Transformer，为什么单靠“68 万小时弱监督 + 多任务提示标记”就能横扫零样本泛化？",
                "diagram": "vis_whisper_arch",
                "formula_groups": [{"name": "公式组 1：Encoder-Decoder 语音序列条件交叉熵", "math_key": "vis_whisper_asr", "note": "编码器先将 30 秒 80-bin 梅尔频谱经 2 层 stride 卷积压缩为 50Hz 隐序列，解码器根据 <|lang|>、<|transcribe|> 等控制 Token 自回归生成标点与大小写完整文本。"}],
                "symbol_table": [
                    ["680,000 小时音频", "438k 英语 + 117k 其他 96 语种 + 125k 翻译", "数据多样性远超 LibriSpeech (1k 小时)，覆盖真实噪声与口音"],
                    ["80-bin Log-Mel 频谱", "25ms 窗长 / 10ms 步长声学前端", "30 秒固定切片经两层 1D 卷积降至每帧 20ms 送入编码器"],
                    ["任务控制 Token", "解码器前缀序列条件", "用特殊标记在单一模型内无缝切换转录、翻译、时间戳与语种"],
                ],
                "worked_problem": {
                    "problem_title": "完整时间步推演：计算 Whisper 编码器处理 30 秒音频后的序列长度与跨库降错率",
                    "given_data": ["输入为 30 秒（30,000 ms）单声道 16kHz 音频；声学特征每 10ms 提取一帧梅尔频谱；编码器前端包含一层 stride=1 卷积与一层 stride=2 卷积"],
                    "steps": [
                        "第一步（计算梅尔频谱帧数）：30,000 ms / 10 ms = 3,000 帧（输入张量为 80 × 3,000）。",
                        "第二步（计算编码器输入序列长度）：经过 stride=2 下采样卷积后，帧率减半为每帧 20ms → 3,000 / 2 = 1,500 个声学隐向量 Token 送入 Transformer 编码器。",
                        "第三步（核对零样本泛化收益）：与在 LibriSpeech 上取得相近 test-clean 精度的监督模型 wav2vec 2.0 Large 相比，Whisper Large-v2 在表 2 指定的跨数据集语音评测集上零样本平均相对 WER 降幅达 55.2%。",
                    ],
                    "verification": [
                        "真实噪声耐受校验：在信噪比 SNR < 10 dB 的强噪声环境中，Whisper 凭借海量真实互联网带噪语料反超传统干净语料微调的监督系统（图 5）。",
                        "标点与大小写直出：打破传统 ASR 需外接逆文本正则化（ITN）模块才能加标点的割裂流水线。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【零样本跨领域极强 vs 幻觉复读与 30 秒窗口限制】在安静无声段或低信噪比下，自回归解码器偶尔会产生重复文本“幻觉”（如重复输出“谢谢观看”）；且原生 30 秒固定切片需要长音频分段拼接（VAD/时间戳对齐）才能处理小时级会议。",
                    "engineering_rule": "【工程经验】工业界通用离线/准实时转录首选 Whisper（配合 Faster-Whisper CTranslate2 加速与 Silero VAD 切分静音段防幻觉）；垂直领域专业术语可通过 Prompt 前缀词或轻量微调（LoRA）注入。",
                    "measured_bound": "【经典实测口径（Radford et al., 2022/2023, arXiv:2212.04356）】使用 680,000 小时多语种多任务弱监督训练；Whisper Large-v2 对比在 LibriSpeech test-clean 精度相近的监督模型 wav2vec 2.0 Large，在表 2 指定的跨域语音测试集上实现平均相对 WER 下降 55.2%，并在强噪声（SNR < 10 dB）下超越对比监督模型。",
                },
                "control_intro": "工程部署 Whisper 转录管线时的两个核心控制点：",
                "control_table": [
                    ["前置 VAD 静音切除", "防自回归幻觉重复", "在送入 Whisper 前过滤无人声纯背景噪音段", "直接喂长达数分钟的纯静音/音乐 → 解码器开始反复幻觉输出字幕", "先用 VAD 切出有效人声段 → 幻觉率大幅归零"],
                    ["模型规格与推理量化 (Turbo / CTranslate2)", "延迟 vs 多语种精度", "选择 Tiny(39M) 至 Large-v3(1.5B) 及 INT8 量化", "CPU 跑 FP32 Large → 实时率极慢", "GPU/Faster-Whisper FP16/INT8 → 实现十倍以上超实时转录"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把未做 VAD 切分的纯噪声视频直接整段喂给 Whisper", "wrong": "长视频背景只有音乐或静默时直接跑 30 秒滑窗转录。", "consequence": "自回归解码器倾向于输出字幕组常见片尾套话（如“感谢收看”）。", "fix": "务必前置 Silero VAD 过滤非人声片段，并开启压缩比/对数概率幻觉检测阈值。"},
                    {"title": "翻车坑 ②：用传统 LibriSpeech 单一干净数据集 WER 评判 Whisper 优劣", "wrong": "只看干净朗读集得分认为 Whisper 不如小众微调模型。", "consequence": "忽略了真实场景口音、背景杂音与跨领域鲁棒性的巨大差距。", "fix": "在真实带噪和多领域测试集上做零样本对比评测。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Radford 等（2022/2023，ICML / arXiv:2212.04356）", "dataset_task": "【① 任务】多语种零样本 ASR、X→en 语音翻译、语种识别与长音频转录（覆盖 Fleurs、MLS 等十余数据集）。", "baseline": "【② 基线】对比在 LibriSpeech 上微调的监督/自监督模型（如 wav2vec 2.0）与商业/开源 NVIDIA STT。", "result": "【③ 结果】跨数据集零样本平均相对错误率下降 55.2%（表 2），强噪声下超越监督模型，Fleurs 82 重叠语种语种识别达 80.3%。", "env": "【④ 形式】2022 年末开源权重与代码（成为全球最主流开源语音识别底座）。", "limitation": "【⑤ 局限】自回归解码在静音段易出现重复幻觉，且原生 30 秒滑窗不支持流式逐字超低延迟输出。"}],
            },
        },
        "自回归解码在静音段易产生重复字幕幻觉，且原生 30 秒固定编码窗口不直接支持超低延迟全双工流式。",
        "production", 1, 0, [("05.04", "Encoder-Decoder Transformer 在语音弱监督上的规模验证")],
        [("D2_task_objective_constraint", "primary", "training", "小规模精标语料微调或自监督对比预训练（wav2vec 2.0）", "68 万小时多语种多任务弱监督端到端序列预测", "用规模化弱监督与多任务提示标记实现无需微调的跨领域零样本语音识别。")],
        [("economy", "重塑开源语音识别生态，成为音频转录、字幕生成与语音 Agent 听觉入口事实标准。")],
        "lit_radford_2022_whisper",
    ),

    # 12. Tacotron 2 (08.02)
    _make_entity(
        "model_tacotron2_2018", "model_architecture",
        "Tacotron 2 与神经端到端语音合成",
        ["Tacotron 2", "Mel-Spectrogram TTS", "Neural Vocoder"],
        2018, "2018-02", "08.02",
        "传统拼接式或参数式语音合成（TTS）依赖繁琐的语言学前端规则、音素切分与手工声学特征，合成音色生硬机械；而纯波形自回归模型（WaveNet）直接预测每秒上万个采样点又极难捕捉长句韵律。",
        "将端到端 TTS 拆解为“文本到声学特征 + 神经声码器”两段式黄金管线：先用带位置敏感注意力的 Seq2Seq 循环网络把字符序列映射为紧凑平滑的 80 维梅尔频谱图，再用条件 WaveNet（或后续 HiFi-GAN）将梅尔频谱合成为高自然度时域波形。",
        {
            "what_it_is": "它是**首次让机器合成语音自然度逼近专业真人录音的两段式神经 TTS 里程碑**（Shen et al., ICASSP 2018）。",
            "what_it_does": "用 80 维梅尔频谱作为中间声学桥梁，彻底抛弃繁琐手工语言学特征，实现自然流畅的端到端文本转语音。",
            "block2": {
                "core_question": "Tacotron 2 为什么不直接从文字端到端生成 24kHz 原始音频波形，而是非要先预测“梅尔频谱图”？",
                "diagram": "vis_tacotron2_mel",
                "formula_groups": [{"name": "公式组 1：梅尔频谱帧率与帧移换算公式", "math_key": "vis_tacotron2_mel", "note": "将连续语音按帧移 Δt_hop = 12.5 ms 切分为声学帧，大幅缩短声学 Seq2Seq 模型的输出时间步数（后续 WaveNet 声码器仍需生成时域波形采样点）。"}],
                "symbol_table": [
                    ["80 维梅尔频谱", "人耳感知尺度的紧凑声学中间表示", "把每秒 24,000 个波形采样点压缩到约 80 帧频谱，平滑易学"],
                    ["位置敏感注意力", "带累计历史权重的单调对齐机制", "保证朗读严格按字序从左到右推进，减少漏词和死循环"],
                    ["神经声码器 (Vocoder)", "频谱转波形逆变换器", "把 80 维频谱还原成高保真时域波形（原版用改良 WaveNet）"],
                ],
                "worked_problem": {
                    "problem_title": "完整时间尺度推演：对比直接波形生成与梅尔频谱中间桥梁的序列压缩比",
                    "given_data": ["合成 1 秒钟 24 kHz 语音音频；Tacotron 2 梅尔频谱帧移为 12.5 ms（即每秒 80 帧），每帧 80 维梅尔特征"],
                    "steps": [
                        "第一步（看直接生成原始波形的步数）：每秒需要自回归预测 24,000 个离散采样点，序列长度动辄数万步，Seq2Seq 注意力极难对齐整句韵律。",
                        "第二步（看声学模型输出步数之比）：每秒仅需预测 1,000 ms / 12.5 ms = 80 帧梅尔频谱，声学模型输出时间步数比原始波形采样点少 **300 倍**（注意：后续 WaveNet 声码器仍需逐点生成时域波形）。",
                        "第三步（看合成自然度实测）：由 Seq2Seq 专攻“80 帧/秒的句法停顿与韵律”，再由 WaveNet 声码器专攻“从频谱恢复高频波形细节”，最终 MOS 主观自然度达到 4.526（逼近专业真人录音 4.582）。",
                    ],
                    "verification": [
                        "Pre-net 信息瓶颈作用：解码器输入先经过 2 层含 Dropout 的 256 维 ReLU Pre-net，强迫网络依赖注意力对齐而非只靠上一帧频谱盲目延续。",
                        "历史演进路径：该“声学模型 + 声码器”两段式结构一直延续至 FastSpeech 2 + HiFi-GAN 时代。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【音质自然度极高 vs 自回归对齐偶发跳词与慢推理】Tacotron 2 的循环自回归解码与原版 WaveNet 声码器推理较慢，且遇到超长难句或生僻缩写时，软注意力偶尔会丢失对齐导致漏词、卡顿重复。",
                    "engineering_rule": "【工程经验】现代高并发 TTS 通常采用非自回归声学模型（如 FastSpeech / Flow Matching）配合极速 GAN 声码器（HiFi-GAN），或者采用基于离散音频 Token 的零样本克隆大模型（VALL-E / CosyVoice）。",
                    "measured_bound": "【经典实测口径（Shen et al., 2018 ICASSP / arXiv:1712.05884）】在美式英语单说话人评估集上，Tacotron 2 取得 MOS 平均主观评分 4.526 ± 0.066，显著超越 Griffin-Lim 声码器版 Tacotron (4.001)、传统拼接系统 (4.166) 与参数系统 (3.492)，与专业真人录音真值 (4.582 ± 0.053) 几乎难分伯仲。",
                },
                "control_intro": "部署两段式神经 TTS 时的两个核心控制点：",
                "control_table": [
                    ["对齐单调性约束 (Location-Sensitive)", "防跳词与复读卡顿", "在注意力中引入累计历史权重引导前移", "普通加性注意力 → 长句容易跳读或陷入死循环", "位置敏感或持续时间预测 → 稳定推进不漏字"],
                    ["声码器选型 (WaveNet vs HiFi-GAN)", "音质 vs 实时率 RTF", "把梅尔频谱还原为波形的计算速度", "自回归 WaveNet → 音质好但逐采样点生成极慢", "并行 GAN 声码器 → 音质相当但速度快上百倍"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：直接输入未规范化的数字、缩写和混合符号", "wrong": "把“2026年11月21日 USD $100”未经文本正则化（TN）直接喂给字符级模型。", "consequence": "模型不知道该读“二零二六”还是“两千零二十六”，导致错读或静音。", "fix": "前置完善的文本正则化（Text Normalization）管线，或转成音素序列输入。"},
                    {"title": "翻车坑 ②：拿自回归软注意力直接读超长 200 字整段文章", "wrong": "不按标点断句，整段 200 字一次性送入 Tacotron 2。", "consequence": "长序列注意力极易漂移崩坏，后半段出现怪声。", "fix": "按句号/逗号切分短句合成后再平滑拼接。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Shen 等（2018，ICASSP / arXiv:1712.05884）", "dataset_task": "【① 任务】单说话人英文高自然度端到端文本转语音（MOS 听觉自然度盲测）。", "baseline": "【② 基线】对比传统拼接式 (4.166)、参数式 (3.492)、Tacotron+Griffin-Lim (4.001) 与语言学特征 WaveNet (4.341)。", "result": "【③ 结果】Tacotron 2 取得 4.526 ± 0.066 MOS，与专业人类录音 (4.582 ± 0.053) 接近持平。", "env": "【④ 形式】2018 年 ICASSP 经典论文（确立“梅尔频谱 + 神经声码器”行业标准架构）。", "limitation": "【⑤ 局限】自回归声学预测与 WaveNet 声码器推理速度慢，且软注意力在极端长句上存在对齐不稳风险。"}],
            },
        },
        "自回归字符注意力在超长文本上偶发跳词/复读失稳，且原版 WaveNet 声码器逐采样点自回归推理延迟高。",
        "historical", 1, 0, [("05.03.03", "Seq2Seq 软对齐向语音声学合成领域的经典迁移")],
        [("D1_representation_architecture", "primary", "both", "繁琐手工语言学特征 + 拼接/参数合成", "Seq2Seq 预测 80 维梅尔频谱 + 条件神经声码器", "首次让端到端神经合成语音的自然度逼近专业真人录音。")],
        [("economy", "奠定了 2018–2022 年语音合成系统标准两段式范式。")],
        "lit_shen_2018_tacotron2",
    ),

    # 13. EnCodec (08.03)
    _make_entity(
        "model_encodec_2022", "model_architecture",
        "EnCodec 神经音频压缩与离散音频 Token 化",
        ["EnCodec", "RVQ Audio Codec", "Neural Audio Tokenizer"],
        2022, "2022-10", "08.03",
        "传统语音与音乐编解码器（如 MP3、Opus）在超低比特率（如 3–6 kbps）下会出现明显金属失真；更重要的是，连续音频波形无法像文字词元（Token）一样直接接入自回归大模型做统一语音/音乐生成。",
        "采用流式卷积 SEANet 编码器—解码器，在瓶颈层引入残差矢量量化（RVQ）将连续音频压缩成多层离散码本 Token 序列，并配合多尺度 STFT 判别器（MS-STFT）与梯度归一化损失平衡器端到端对抗训练，同时实现高保真压缩与通用“音频分词器”能力。",
        {
            "what_it_is": "它是**打通“连续声学波形”与“离散大语言模型”的现代神经音频分词器（Tokenizer）标杆**（Défossez et al., 2022）。",
            "what_it_does": "不仅在极低码率下用神经网络重建高保真语音与音乐，还把连续声音切成类似 BPE 词元的离散整数 ID 矩阵，直接赋能 VALL-E、AudioLM、MusicGen 等音频大模型。",
            "block2": {
                "core_question": "EnCodec 怎样用残差矢量量化（RVQ）把连续声音变成离散整数 Token，为什么不能只用单个码本？",
                "diagram": "vis_encodec_rvq",
                "formula_groups": [{"name": "公式组 1：RVQ 离散音频码率计算公式", "math_key": "vis_encodec_rvq", "note": "总比特率 R 等于潜帧率 f_s、激活码本层数 N_q 与每索引比特数 log₂K 的乘积（如 75×8×10 = 6,000 bps）。"}],
                "symbol_table": [
                    ["SEANet 编解码器", "带步长卷积降采样 (2,4,5,8)", "将 24kHz 波形每秒压缩成 75 个潜时间步（总步幅 320）"],
                    ["RVQ (残差矢量量化)", "N_q 层级联离散码本", "第 1 层抓音色/内容大纲，后续层逐级修补高频谐波残差"],
                    ["MS-STFT 判别器", "多尺度频谱对抗监督", "在多种频窗下逼真还原清脆齿音与音乐泛音，消除金属感"],
                ],
                "worked_problem": {
                    "problem_title": "完整码率推演：计算 24kHz EnCodec 在不同 RVQ 码本层数下的输出比特率",
                    "given_data": ["输入为 24 kHz 音频，编码器下采样步幅乘积 2 × 4 × 5 × 8 = 320（每秒输出 24,000 / 320 = 75 帧）；每层码本大小 K = 1,024（即每个索引占 log₂(1024) = 10 bits）"],
                    "steps": [
                        "第一步（计算单层码本的每秒码率）：75 帧/秒 × 10 bits/帧 = 750 bps（0.75 kbps）。",
                        "第二步（计算 8 层 RVQ 码本在 6 kbps 下的结构）：8 层 × 750 bps = 6,000 bps = 6.0 kbps（同理 2 层为 1.5 kbps，4 层为 3.0 kbps，16 层为 12.0 kbps）。",
                        "第三步（理解大模型接入方式）：原始 24kHz/16-bit PCM 音频码率高达 384 kbps；EnCodec 在 6 kbps 下即实现 **64 倍压缩**，且输出的 75 帧/秒 × 8 个整数 ID 矩阵可直接作为 Transformer 的自回归预测目标。",
                    ],
                    "verification": [
                        "层级语义分工校验：RVQ 第 1 层（最粗）往往编码语义与主基频，越往后的残差层越偏重细微声学纹理与环境音（因此 VALL-E 等模型常区分自回归预测第 1 层 + 非自回归并行预测后续层）。",
                        "流式实时性校验：支持因果卷积与轻量 Transformer 熵编码，保持比实时更快（>1× real-time）的端到端编解码。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【极低码率高保真 + 离散 Token 桥梁 vs 多层码本预测负担】EnCodec 通过 RVQ 解决了单码本维数爆炸问题，但一个时间步产生 N_q 个并发 Token（如 8 个），迫使下游音频语言模型必须设计延迟模式（Delay Pattern）或层级解码器来处理二维 Token 矩阵。",
                    "engineering_rule": "【工程经验】当前语音克隆（VALL-E）、音乐生成（MusicGen）及原生多模态语音对话大模型（GPT-4o 式原生音频流）均依赖神经音频编解码器作为离散化/潜空间前端（如 EnCodec、DAC、Mimi）。",
                    "measured_bound": "【经典实测口径（Défossez et al., 2022, arXiv:2210.13438）】在 MUSHRA 主观听觉评测中，覆盖 24 kHz 单声道与 48 kHz 立体声的语音、带噪混响语音及音乐领域，EnCodec 在多档带宽下优于对比基线（例如表 A.2 在 3 kbps 下的主观评测：EnCodec RVQ 取得 76.8 MUSHRA，高于同码率 SoundStream 的 71.8 MUSHRA），并可用轻量语言模型再无损压缩高达 40%。",
                },
                "control_intro": "配置神经音频编解码器时的两个核心控制点：",
                "control_table": [
                    ["激活 RVQ 码本层数 N_q", "比特率 vs 重建保真度", "推理时截取前多少层码本相加", "仅取 1–2 层（1.5 kbps）→ 语音可懂但音乐泛音有粗糙感", "取 8–16 层（6–12 kbps）→ 音乐与立体声高度逼真"],
                    ["流式因果卷积 vs 非流式", "端到端延迟 vs 重建质量", "卷积核是否屏蔽未来帧", "非流式双侧卷积 → 音质略高但无法实时通话", "因果流式模式 → 支持低延迟实时语音流通信"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：训练时不用损失平衡器（Loss Balancer）导致多判别器梯度失衡", "wrong": "直接把时域 L1、频域重建与对抗损失固定权重硬相加。", "consequence": "对抗判别器梯度尺度远超重建损失，训练迅速震荡崩溃或出现高频啸叫。", "fix": "采用 EnCodec 提出的梯度比例归一化 Loss Balancer 稳定多目标训练。"},
                    {"title": "翻车坑 ②：把 8 层 RVQ 当成普通一维文本序列直接拉平预测", "wrong": "将 75 帧 × 8 层直接展平成每秒 600 个自回归步骤。", "consequence": "序列暴涨 8 倍导致生成极慢且内存爆炸。", "fix": "采用 MusicGen 式延迟模式（Delay Pattern）或层级并行预测头。"},
                ],
                "evidence_audits": [{"title": "经典论文审计：Défossez, Copet, Synnaeve & Adi（2022，TMLR / arXiv:2210.13438）", "dataset_task": "【① 任务】24 kHz 单声道与 48 kHz 立体声语音、带噪语音及音乐神经压缩与重建（MUSHRA 主观盲测）。", "baseline": "【② 基线】对比传统 DSP 编解码器（Opus、EVS、64 kbps MP3）与神经编解码器 SoundStream。", "result": "【③ 结果】在表 A.2 的 3 kbps 主观评测中 EnCodec RVQ 取得 76.8 MUSHRA 分，高于同码率 SoundStream 的 71.8 MUSHRA；且 EnCodec 12 kbps 即可达到与 24 kbps 相当的听感质量。", "env": "【④ 形式】2022 年 Meta AI 论文（AudioCraft / MusicGen 核心音频 Tokenizer 底座）。", "limitation": "【⑤ 局限】多层 RVQ 产生二维离散 Token 矩阵，增加了下游自回归音频语言模型的并行解码设计复杂度。"}],
            },
        },
        "多层 RVQ 产生二维离散码本矩阵，需要下游生成模型设计专门的延迟或层级预测结构，且极低码率下复杂多乐器音乐仍有轻微失真。",
        "production", 1, 1, [("08.02", "离散音频 Token 为 VALL-E 等现代语音克隆大模型提供表示底座")],
        [("D1_representation_architecture", "primary", "both", "手工心理声学滤波器组（MP3/Opus）或连续波形直接预测", "流式卷积 SEANet + 多级残差矢量量化（RVQ）离散码本 + MS-STFT 判别器", "首次统一实现超低码率高保真压缩与面向大语言模型的离散音频分词。")],
        [("algorithm", "成为继 BPE 文本分词之后，音频/音乐生成大模型不可或缺的基础离散表示基础设施。")],
        "lit_defossez_2022_encodec",
    ),
]

RELATIONS = [
    ("rel_sift_to_hog", "algo_sift_2004", "algo_hog_2005", "evolves_to", 1,
     "从稀疏关键点走向密集网格", "稀疏关键点覆盖不了完整人体轮廓怎么办？",
     "HOG 沿用梯度方向直方图思想，但从稀疏关键点改为密集重叠网格归一化，支撑滑动窗口检测。", "{}"),
    ("rel_sift_to_alexnet", "algo_sift_2004", "model_alexnet_2012", "contrasts_with", 1,
     "手工局部特征 vs 端到端深层卷积", "百万级千类识别中手工特征遇瓶颈怎么办？",
     "AlexNet 用 8 层端到端 CNN 学出层级特征，在 ImageNet 以 15.3% vs 26.2% 全面超越手工特征工程。", "{}"),
    ("rel_hog_to_alexnet", "algo_hog_2005", "model_alexnet_2012", "evolves_to", 1,
     "固定梯度直方图走向可学习卷积滤波器", "人工设计的 9 方向梯度能否由数据自动学出来？",
     "CNN 底层卷积核自动学出类似 Gabor 与色彩边缘滤波器，并在高层逐级抽象语义。", "{}"),
    ("rel_alexnet_to_faster_rcnn", "model_alexnet_2012", "model_faster_rcnn_2015", "evolves_to", 1,
     "从整图分类走向区域定位检测", "不仅要知道图里有什么，还要框出物体在哪怎么办？",
     "Faster R-CNN 在共享卷积主干上加装 RPN 区域提议网络，实现全 GPU 两阶段目标检测。", "{}"),
    ("rel_faster_rcnn_vs_yolo", "model_faster_rcnn_2015", "model_yolo_2016", "contrasts_with", 1,
     "两阶段精修 vs 单阶段实时回归", "如何打破两阶段约 5 FPS 瓶颈实现实时视频检测？",
     "YOLO 取消候选提议阶段，用单次全图网格回归直接跑出 45–155 FPS 实时吞吐。", "{}"),
    ("rel_alexnet_to_unet", "model_alexnet_2012", "model_unet_2015", "evolves_to", 1,
     "从图像级标签走向像素级精确分割", "池化下采样丢掉了像素位置坐标怎么办？",
     "U-Net 用对称编码-解码配合同尺度跳跃连接，把浅层精准边缘传回解码器。", "{}"),
    ("rel_alexnet_to_vit", "model_alexnet_2012", "model_vit_2020", "contrasts_with", 1,
     "卷积局部先验 vs 全局自注意力", "图像一定要靠局部卷积核处理吗？",
     "ViT 将图像切成 16×16 Patch 序列送入标准 Transformer，在大规模预训练下实现视觉-语言架构大一统。", "{}"),
    ("rel_sift_to_nerf", "algo_sift_2004", "model_nerf_2020", "depends_on", 1,
     "经 SfM 提供位姿", "NeRF 如何获取真实多视角照片的三维相机位姿与内参？",
     "NeRF 原论文 §5.3 对真实场景先经 COLMAP/SfM（常用 SIFT 匹配）估计相机位姿与内参，合成数据则直接使用已知相机参数。", "{}"),
    ("rel_nerf_to_3dgs", "model_nerf_2020", "model_3dgs_2023", "improves", 1,
     "从慢速隐式射线采样走向实时显式光栅化", "NeRF 逐像素查询 MLP 太慢难以实时漫游怎么办？",
     "3DGS 用显式 3D 高斯椭球配合可微瓦片光栅化跳过神经网络采样，实现 1080p 实时渲染。", "{}"),
    ("rel_unet_to_ldm", "model_unet_2015", "model_ldm_sd_2022", "depends_on", 1,
     "像素分割 U-Net 复用为潜空间去噪主干", "高分辨率扩散生成算力太重怎么办？",
     "LDM 先用 VAE 压缩至潜空间，再以带 Cross-Attention 的 U-Net 作为去噪主干实现单卡高清生成。", "{}"),
    ("rel_whisper_to_tacotron2", "model_whisper_2022", "model_tacotron2_2018", "contrasts_with", 1,
     "听觉理解 (ASR) vs 语音合成 (TTS)", "梅尔频谱如何双向连接“听懂语音”与“合成语音”？",
     "Whisper 把梅尔频谱编码映射为文本序列，Tacotron 2 则反向将文本映射为梅尔频谱再交由声码器合成波形。", "{}"),
    ("rel_tacotron2_to_encodec", "model_tacotron2_2018", "model_encodec_2022", "contrasts_with", 1,
     "语音合成与音频编码的路线对照", "梅尔频谱声学合成与离散音频编码如何各司其职？",
     "Tacotron 2 以 80 维梅尔频谱服务文本转语音，EnCodec 则用 RVQ 把连续音频压缩为多层离散整数 Token，赋能音频压缩与生成大模型。", "{}"),
]

BENCHMARKS = [
    ("algo_sift_2004", "lit_lowe_2004_sift", "杂乱遮挡物体识别与跨视角局部特征匹配", "匹配准确率 / 识别耗时",
     "单尺度梯度相关性匹配 (3D 深度旋转 20°)", "35%（Lowe 2004 §6 引述）", "4×4×8=128D + 0.8 Ratio Test 高鲁棒匹配；1999 原型 <2 秒识别", "DoG + 128D", "benchmark", "IJCV 2004; ICCV 1999"),
    ("algo_hog_2005", "lit_dalal_2005_hog", "INRIA / MIT 行人检测", "10⁻⁴ FPPW 漏检率",
     "Haar 小波 / PCA-SIFT", "显著高于 HOG 基线", "密集 8×8 Cell + 重叠 Block L2-Hys + 线性 SVM 刷新最佳", "3,780 维特征", "benchmark", "CVPR 2005"),
    ("model_alexnet_2012", "lit_krizhevsky_2012_alexnet", "ImageNet ILSVRC-2012 (1000 类)", "Top-5 Error (%)",
     "传统手工特征 + Fisher Vector", "26.2%", "单模型验证集 18.2% / 7 模型集成测试集 15.3% (表 2)", "2× GTX 580", "benchmark", "NeurIPS 2012"),
    ("model_faster_rcnn_2015", "lit_ren_2015_faster_rcnn", "PASCAL VOC 2007 / 2012 目标检测", "mAP (%) / FPS",
     "Fast R-CNN (CPU Selective Search)", "~0.5 FPS (~2s 提议)", "VOC 2007 73.2% mAP / 5 FPS (VGG-16)", "GPU 端到端 RPN", "benchmark", "NeurIPS 2015"),
    ("model_yolo_2016", "lit_redmon_2016_yolo", "PASCAL VOC 2007 实时目标检测", "mAP (%) / FPS",
     "DPM / Fast R-CNN", "实时 DPM ~30% mAP", "YOLO 63.4% mAP @ 45 FPS / Fast YOLO 52.7% @ 155 FPS", "单阶段全图回归", "benchmark", "CVPR 2016"),
    ("model_unet_2015", "lit_ronneberger_2015_unet", "ISBI 2015 细胞追踪分割挑战赛", "IoU (%)",
     "此前最佳光学显微分割方案", "大幅落后 U-Net", "PhC-U373 92.03% IoU / DIC-HeLa 77.56% IoU", "弹性增强小样本", "benchmark", "MICCAI 2015"),
    ("model_vit_2020", "lit_dosovitskiy_2020_vit", "ImageNet / CIFAR-100 / VTAB 迁移", "Top-1 Acc (%)",
     "BiT ResNet / Noisy Student", "BiT ResNet-152x4 87.54%", "ViT-H/14 (JFT-300M 预训练): ImageNet 88.55% / CIFAR-100 94.55%", "TPUv3 预训练", "benchmark", "ICLR 2021"),
    ("model_nerf_2020", "lit_mildenhall_2020_nerf", "Synthetic / LLFF 新视角合成", "PSNR / SSIM / LPIPS",
     "SRN / NV / LLFF", "显著低于 NeRF", "合成集全面领先；LLFF 真实场景 PSNR/SSIM 领先，LPIPS 0.250 vs LLFF 0.212", "每场景 MLP 优化", "benchmark", "ECCV 2020"),
    ("model_3dgs_2023", "lit_kerbl_2023_3dgs", "Mip-NeRF 360 / Tanks & Temples", "PSNR / FPS (1080p)",
     "Mip-NeRF 360 / Instant-NGP", "Mip-NeRF360 非实时", "画质追平/超越 Mip-NeRF 360，首个 1080p 实时 (≥30–100+ FPS)", "瓦片光栅化", "benchmark", "SIGGRAPH 2023"),
    ("model_ldm_sd_2022", "lit_rombach_2022_ldm", "图像修复 / 类条件 ImageNet / 文生图", "FID / 算力开销",
     "像素空间扩散模型 (ADM/DDPM)", "数百 GPU 天训练", "潜空间 f=8 大幅降算力，50–200 步 DDIM 刷新多项 FID", "VAE + U-Net", "benchmark", "CVPR 2022"),
    ("model_whisper_2022", "lit_radford_2022_whisper", "多基准零样本语音识别 (Zero-Shot)", "相对错误率下降 (RER)",
     "LibriSpeech 监督模型跨域评测", "域外性能骤降", "Large-v2 对比 wav2vec 2.0 Large 跨指定测试集平均相对 WER 降 55.2% (表 2)；Fleurs 80.3%", "680k 小时弱监督", "benchmark", "ICML 2023"),
    ("model_tacotron2_2018", "lit_shen_2018_tacotron2", "美式英语单说话人 TTS 盲测", "MOS (1–5)",
     "Tacotron+GL (4.001) / 拼接 (4.166)", "人类录音真值 4.582", "Tacotron 2: 4.526 ± 0.066 MOS", "Seq2Seq+WaveNet", "benchmark", "ICASSP 2018"),
    ("model_encodec_2022", "lit_defossez_2022_encodec", "24kHz/48kHz 语音与音乐压缩", "MUSHRA 主观分",
     "Opus / EVS / SoundStream / MP3", "低码率失真明显", "表 A.2 3 kbps: EnCodec RVQ 76.8 vs SoundStream 71.8 MUSHRA", "RVQ + MS-STFT", "benchmark", "TMLR 2022"),
]

PERCEPTION_PLANET_STORY = {
    "title": "视觉与听觉感知演进史：从手工局部特征，到空间重建、潜空间生成与离散音频底座",
    "guide": {
        "problem": "如何让机器从混乱的像素矩阵与连续声波中稳定提取抗变换特征、定位三维几何空间，并最终打通高保真视觉与听觉的统一生成表示？",
        "routes": "手工视觉特征（SIFT / HOG）→ 端到端深度视觉（AlexNet / Faster R-CNN / YOLO / U-Net / ViT）→ 三维空间与潜空间生成（NeRF / 3DGS / LDM）→ 语音与离散音频（Whisper / Tacotron 2 / EnCodec）",
        "start_hint": "七个分支已收录代表节点（共 13 个 V1.0 节点与 2 个实时实验室；其中 07.04 现阶段收录图像生成，视频理解仍在目录范围中）。"
    },
    "lead": "母问题：人类只需扫一眼就能认出远近旋转的物体、感知房间立体纵深，并在嘈杂餐厅里听清对话；而计算机面对的却是随光照、视角与噪声剧烈跳变的二维像素阵列和一维连续声波。视觉与听觉感知的核心挑战，正是在高维传感器信号中寻找既抗干扰、又能精确刻画空间与时间结构的表示方法。",
    "chapters": [
        {
            "id": "ch1_vis_handcrafted",
            "refs": [
                {"title": "Lowe (2004, IJCV) SIFT", "url": "https://www.cs.ubc.ca/~lowe/papers/ijcv04.pdf"},
                {"title": "Dalal & Triggs (2005, CVPR) HOG", "url": "https://lear.inrialpes.fr/people/triggs/pubs/Dalal-cvpr05.pdf"}
            ],
            "era": "第一章 · 手工局部特征工程的巅峰（1999—2011）",
            "title": "从 SIFT 尺度旋转不变点，到 HOG 密集网格轮廓检测",
            "paragraphs": [
                "在深度学习统治视觉之前，研究者尝试用精巧的数学先验直接抵抗成像变换：2004 年 Lowe 在 IJCV 定型的 SIFT，先用高斯差分（DoG）金字塔跨尺度寻找稳定关键点，再对齐主方向并统计 4×4×8=128 维梯度直方图，配合 0.8 最近邻比值检验，一举攻克了缩放、旋转与部分遮挡下的局部点匹配难题。",
                "而面向行人等整类目标检测，2005 年 Dalal 与 Triggs 提出 HOG：不再只找稀疏角点，而是在 64×128 窗口上用密集 8×8 Cell 统计 9 方向无符号梯度，再经重叠 16×16 Block L2-Hys 归一化生成 3,780 维特征送入线性 SVM。虽然手工梯度直方图统治了近十年视觉检测与三维 SfM，但面对 ImageNet 上千类外观千差万别的物体时，人工设计特征终于撞上了表达天花板。"
            ],
            "math_key": "vis_sift_dog",
            "lab_type": "vis_hog_sift_lab",
            "turn_changed": "这一阶段解决了什么：建立了尺度/旋转不变局部对应（支撑 SfM 三维重建）与密集网格轮廓检测标准。",
            "turn_unsolved": "还有什么问题留给下一章：手工梯度直方图无法分辨“猫和狗”的高层语义，深度神经网络怎样接管特征学习？",
            "audit_note": "【史实与边界审计】严格对齐 SIFT 128D 与 0.8 Ratio Test 口径，以及 HOG 64×128 窗口 3,780 维计算。",
            "linked_nodes": [
                {"id": "algo_sift_2004", "name": "SIFT 局部特征"},
                {"id": "algo_hog_2005", "name": "HOG 行人特征"}
            ]
        },
        {
            "id": "ch2_vis_deep_cnn_vit",
            "refs": [
                {"title": "Krizhevsky et al. (2012) AlexNet", "url": "https://proceedings.neurips.cc/paper/4824-imagenet-classification-with-deep-convolutional-neural-networks.pdf"},
                {"title": "Ren et al. (2015) Faster R-CNN", "url": "https://arxiv.org/abs/1506.01497"},
                {"title": "Redmon et al. (2016) YOLO", "url": "https://arxiv.org/abs/1506.02640"},
                {"title": "Ronneberger et al. (2015) U-Net", "url": "https://arxiv.org/abs/1505.04597"},
                {"title": "Dosovitskiy et al. (2021) ViT", "url": "https://arxiv.org/abs/2010.11929"}
            ],
            "era": "第二章 · 端到端深度视觉与架构大一统（2012—2021）",
            "title": "AlexNet 引爆分类，检测分割分化出两阶段、单阶段与 U-Net，直到 ViT 统一底座",
            "paragraphs": [
                "2012 年 AlexNet 凭借 ReLU、Dropout 与双 GPU 训练在 ILSVRC-2012 比赛测试集上将 Top-5 错误率从亚军传统特征的 26.2% 一举砸至 15.3%（单模型验证集 18.2%，表 2），宣告端到端学习全面取代手工特征。随后视觉任务迅速围绕输出粒度分化：物体检测走出了 Faster R-CNN（K40 GPU 上 RPN 仅 10ms、整套 5 FPS，取代约 1.51s 的 Selective Search）与 YOLO（Titan X 上单次全图回归达 45–155 FPS）两条路线；像素级分割则由 U-Net 凭借对称编解码与同尺度跳跃连接确立了至今仍在扩散模型中复用的 U 形底座。",
                "到了 2020 年，Dosovitskiy 等人提出 Vision Transformer（ViT）：直接把 224×224 图像切成 196 个 16×16 Patch Token 送入标准 Transformer 编码器，在 JFT-300M 大规模预训练下以 88.55% 反超顶尖 CNN。这一突破彻底拆除了视觉与语言之间的架构高墙，让多模态统一大模型成为可能。"
            ],
            "math_key": "vis_vit_patch",
            "turn_changed": "这一阶段解决了什么：实现了从整图分类、框级实时检测到像素级分割的全链条端到端视觉能力，并用 ViT 统一了底层表示。",
            "turn_unsolved": "还有什么问题留给下一章：2D 图像框与分割掩码仍停留在平面上，机器怎样重建真实连续的 3D 空间，又怎样低成本生成高清图像？",
            "audit_note": "【史实与边界审计】区分 AlexNet 单模型(18.2%)与 7 模型集成(15.3%)；明确 ViT 在小样本 vs 大数据预训练下的归纳偏置权衡。",
            "linked_nodes": [
                {"id": "model_alexnet_2012", "name": "AlexNet"},
                {"id": "model_faster_rcnn_2015", "name": "Faster R-CNN"},
                {"id": "model_yolo_2016", "name": "YOLO"},
                {"id": "model_unet_2015", "name": "U-Net"},
                {"id": "model_vit_2020", "name": "Vision Transformer (ViT)"}
            ]
        },
        {
            "id": "ch3_vis_3d_latent_gen",
            "refs": [
                {"title": "Mildenhall et al. (2020) NeRF", "url": "https://arxiv.org/abs/2003.08934"},
                {"title": "Kerbl et al. (2023) 3D Gaussian Splatting", "url": "https://arxiv.org/abs/2308.04079"},
                {"title": "Rombach et al. (2022) Latent Diffusion", "url": "https://arxiv.org/abs/2112.10752"}
            ],
            "era": "第三章 · 三维神经渲染与潜空间高清生成（2020—2023）",
            "title": "从 NeRF 慢速隐式射线到 3DGS 实时光栅化，以及 LDM 把扩散带进消费级显卡",
            "paragraphs": [
                "离开二维识别与分割后，计算瓶颈转向三维重建与高清图像生成——前者解决同一 3D 场景的新视角渲染，后者解决条件图像生成，它们的共同点都是通过改变空间表示来控制计算成本。在三维重建领域，2020 年 NeRF 仅凭一组带已知或 SfM 位姿的稀疏照片，就用 5D 坐标输入 MLP 配合可微体渲染学出了带真实高光与遮挡的连续三维场景；但每像素沿射线查询上百次神经网络导致渲染极慢。2023 年 3D Gaussian Splatting（3DGS）改用数百万个显式 3D 高斯椭球配合可微瓦片光栅化跳过神经网络采样，首次在同等高画质下实现 1080p 实时漫游。",
                "与此同时在二维视觉生成上，2022 年 Rombach 等人提出的 Latent Diffusion（LDM / Stable Diffusion）（以 Stable Diffusion v1 为例）先用 VAE 把 512×512×3 图像按元素数压缩 48 倍至 64×64×4 潜空间，再复用带 Cross-Attention 的 U-Net 在潜空间高效去噪，显著降低了论文对照中的训练与采样计算成本；而基于该框架的 Stable Diffusion v1 公开模型可在符合显存要求的消费级单卡上执行推理。"
            ],
            "math_key": "vis_nerf_render",
            "lab_type": "vis_3d_render_lab",
            "turn_changed": "这一阶段解决了什么：打通了稀疏照片到实时逼真 3D 空间渲染，以及文本条件可控高清图像生成。",
            "turn_unsolved": "还有什么问题留给下一章：看懂和画出世界之后，机器的“听觉”与“发声”又如何走向零样本泛化与大模型统一表示？",
            "audit_note": "【史实与边界审计】对比 NeRF 逐射线 MLP 与 3DGS 瓦片光栅化算力差异；验证 LDM f=8 潜空间 48 倍元素压缩比。",
            "linked_nodes": [
                {"id": "model_nerf_2020", "name": "NeRF 神经辐射场"},
                {"id": "model_3dgs_2023", "name": "3D Gaussian Splatting"},
                {"id": "model_ldm_sd_2022", "name": "Latent Diffusion / SD"}
            ]
        },
        {
            "id": "ch4_audio_speech_codec",
            "refs": [
                {"title": "Radford et al. (2022/2023) Whisper", "url": "https://arxiv.org/abs/2212.04356"},
                {"title": "Shen et al. (2018) Tacotron 2", "url": "https://arxiv.org/abs/1712.05884"},
                {"title": "Défossez et al. (2022) EnCodec", "url": "https://arxiv.org/abs/2210.13438"}
            ],
            "era": "第四章 · 听觉感知、语音合成与离散音频分词（2018—2023）",
            "title": "Whisper 弱监督横扫零样本听觉，Tacotron 2 与 EnCodec 连接频谱与离散 Token",
            "paragraphs": [
                "在听觉理解端，2022 年 Whisper 证明：无需复杂自监督预训练，直接用 68 万小时互联网多语种多任务弱监督音频训练标准 Encoder-Decoder Transformer，就能让 Whisper Large-v2 相对监督模型 wav2vec 2.0 Large 在指定跨域语音测试集上实现平均相对 WER 下降 55.2%（表 2），在强噪声下稳健执行多语种转录以及外语语音译成英语（X→en）。",
                "在声音合成与表示端，2018 年 Tacotron 2 先用 80 维梅尔频谱作为中间桥梁（把声学模型每秒输出步数从 24,000 个波形采样点压缩 300 倍至 80 帧梅尔频谱（仍由 WaveNet 声码器生成波形））配合 WaveNet 声码器将合成自然度推至 4.526 MOS；而 2022 年 EnCodec 更进一步，用流式卷积与残差矢量量化（RVQ）把连续声音切成每秒 75 帧的多层离散整数码本 Token，让声音从此能像 BPE 文字词元一样直接接入统一的多模态大模型。"
            ],
            "math_key": "vis_whisper_asr",
            "turn_changed": "这一阶段解决了什么：确立了通用零样本语音识别、自然神经语音合成与离散音频 Token 化全链条。",
            "turn_unsolved": "后续延伸方向：视觉 ViT Patch、文本 BPE 与音频 RVQ Token 在表示层已经彻底同构，下一颗「多模态与生成世界」行星将展示它们如何融合为统一原生多模态模型。",
            "audit_note": "【史实与边界审计】严格对齐 Whisper 680k 小时与 55.2% RER、Tacotron 2 4.526 vs 4.582 MOS、EnCodec 75fps×8×10bit=6kbps 口径。",
            "linked_nodes": [
                {"id": "model_whisper_2022", "name": "Whisper 语音识别"},
                {"id": "model_tacotron2_2018", "name": "Tacotron 2 语音合成"},
                {"id": "model_encodec_2022", "name": "EnCodec 音频分词器"}
            ]
        }
    ]
}


def seed_perception_planet(db_path: Path):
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

        conn.execute(
            """
            INSERT INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge)
            VALUES ('rel_lit_sift_1999', 'algo_sift_2004', 'lit_lowe_1999_sift', 'proposed_in', 0)
            ON CONFLICT(id) DO UPDATE SET target_id = excluded.target_id
            """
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
            "UPDATE planets SET story_json = ? WHERE id = 'p5_vision_audio'",
            (json.dumps(PERCEPTION_PLANET_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 视觉与听觉感知行星 (p5_vision_audio) 灌库完成，共 {len(TECH_ENTITIES)} 个 V1.0 节点与 {len(RELATIONS)} 条演进关系。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    seed_perception_planet(args.db)
