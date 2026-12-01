#!/usr/bin/env python3
"""
种子数据脚本（机器学习主线）：
将“PAC 学习理论 → CART 决策树 → 随机森林 → GBDT → XGBoost”主线的
技术实体、分离文献实体、5 维正交标签、历史背景、实验证据、科普术语与演化连线
幂等灌入 SQLite 数据库。

用法:
    python3 seed_ml_tree_family.py --db ai_knowledge.db
"""

import argparse
import json
import sqlite3
from pathlib import Path


# 1. 文献实体（背景实体，is_technical = 0）
LITERATURES = [
    {
        "id": "lit_valiant_1984",
        "entity_type": "literature",
        "name": "A Theory of the Learnable",
        "year_start": 1984,
        "display_date": "1984-11",
        "primary_domain_code": "04.01.01",
        "source_url": "https://dl.acm.org/doi/10.1145/1968.1972",
        "citation_text": "Valiant, L. G. (1984). A theory of the learnable. Communications of the ACM, 27(11), 1134–1142.",
    },
    {
        "id": "lit_breiman_1984",
        "entity_type": "literature",
        "name": "Classification and Regression Trees (CART)",
        "year_start": 1984,
        "display_date": "1984",
        "primary_domain_code": "04.03.01",
        "source_url": "https://www.taylorfrancis.com/books/mono/10.1201/9781315139470/classification-regression-trees-leo-breiman",
        "citation_text": "Breiman, L., Friedman, J., Stone, C. J., & Olshen, R. A. (1984). Classification and Regression Trees. Wadsworth.",
    },
    {
        "id": "lit_breiman_2001_rf",
        "entity_type": "literature",
        "name": "Random Forests",
        "year_start": 2001,
        "display_date": "2001-10",
        "primary_domain_code": "04.03.02",
        "source_url": "https://link.springer.com/article/10.1023/A:1010933404324",
        "citation_text": "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32.",
    },
    {
        "id": "lit_friedman_2001_gbdt",
        "entity_type": "literature",
        "name": "Greedy Function Approximation: A Gradient Boosting Machine",
        "year_start": 2001,
        "display_date": "2001-10",
        "primary_domain_code": "04.03.03",
        "source_url": "https://projecteuclid.org/journals/annals-of-statistics/volume-29/issue-5/Greedy-function-approximation-A-gradient-boosting-machine/10.1214/aos/1013203451.full",
        "citation_text": "Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. The Annals of Statistics, 29(5), 1189–1232.",
    },
    {
        "id": "lit_chen_2016_xgb",
        "entity_type": "literature",
        "name": "XGBoost: A Scalable Tree Boosting System",
        "year_start": 2016,
        "display_date": "2016-08",
        "primary_domain_code": "04.03.03",
        "source_url": "https://arxiv.org/abs/1603.02754",
        "citation_text": "Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. KDD 2016.",
    },
]

# 2. 技术实体（6 类技术实体，is_technical = 1）
TECH_ENTITIES = [
    {
        "id": "theory_pac_1984",
        "entity_type": "concept_theory",
        "name": "PAC 可学习性理论",
        "aliases_json": json.dumps(["Probably Approximately Correct", "可能近似正确学习"], ensure_ascii=False),
        "year_start": 1984,
        "display_date": "1984",
        "primary_domain_code": "04.01.01",
        "problem_origin": "早期机器学习缺乏严格的数学标准：面对未知数据分布，怎么知道一个算法“学得够不够好”以及需要多少样本才算学得会？",
        "core_mechanism": "不要求模型 100% 绝对正确，而是用两个容忍度定义“学会”：以至少 1-δ 的概率（Probably），使泛化误差不超过 ε（Approximately Correct），且所需样本数与计算时间随 1/ε、1/δ 多项式增长。",
        "worked_example_json": json.dumps({
            "type": "step_by_step_intuition",
            "title": "用“猜矩形范围”理解 ε 和 δ",
            "steps": [
                "假设真实规则是二维平面上的一个矩形（矩形内为正例），我们从样本里画一个紧贴正例的最小矩形。",
                "如果四条边各自漏掉的概率面积不超过 ε/4，那么总误差就控制在 ε 以内。",
                "只要独立采样足够多样本（与 1/ε 和 ln(1/δ) 成正比），就能以 1-δ 的把握把大概率区域覆盖住。"
            ]
        }, ensure_ascii=False),
        "known_bottlenecks": "强依赖独立同分布（i.i.d.）与无分布漂移假设；在深层神经网络等高度过参数化模型上，经典 PAC/VC 维界往往过于宽松，难以直接解释泛化。",
        "maturity_stage": "conceptual",
        "is_l1_satellite": 1,
        "is_tech_tree_node": 1,
        "secondary_domains": [("01.01", "依赖计算复杂性与概率论基础")],
        "tech_dimensions": [
            ("D2_task_objective_constraint", "primary", "na", "用 (ε, δ) 容忍度严格定义什么是“可学习”的泛化目标与置信边界"),
            ("D3_learning_reasoning_planning", "secondary", "training", "刻画达到 (ε, δ) 目标所需的训练样本复杂度与多项式时间上界"),
        ],
        "historical_context": [
            ("algorithm", "1980 年代计算机科学理论与统计学交汇，Valiant 将计算复杂性视角引入归纳学习。")
        ],
        "literature_id": "lit_valiant_1984",
    },
    {
        "id": "algo_cart_1984",
        "entity_type": "algorithm_method",
        "name": "CART 决策树",
        "aliases_json": json.dumps(["Classification and Regression Trees", "分类与回归树"], ensure_ascii=False),
        "year_start": 1984,
        "display_date": "1984",
        "primary_domain_code": "04.03.01",
        "problem_origin": "ID3 等早期决策树只能处理离散特征且容易偏向取值多的属性，也无法直接做连续数值回归，树长太大还容易死记硬背。",
        "core_mechanism": "统一采用二叉树结构递归切分特征空间：分类用基尼不纯度（Gini）最小化、回归用平方误差最小化，并引入代价复杂度剪枝（CCP）在建树后裁掉收益不大的分支。",
        "worked_example_json": json.dumps({
            "type": "split_comparison",
            "title": "用“贷款审批 6 条样本”算一次基尼分裂",
            "example_data": "样本：3 批准 / 3 拒绝（初始基尼 = 1 - 0.5^2 - 0.5^2 = 0.50）。按“月收入 >= 8000”切分后，左支(2拒)基尼=0，右支(3批1拒)基尼=0.375，加权基尼降至 0.25。"
        }, ensure_ascii=False),
        "known_bottlenecks": "单棵树方差极高，训练数据微调就会长出完全不同的树；轴对齐垂直切割难以高效拟合斜线或平滑非线性边界。",
        "maturity_stage": "production",
        "is_l1_satellite": 1,
        "is_tech_tree_node": 1,
        "secondary_domains": [],
        "tech_dimensions": [
            ("D1_representation_architecture", "primary", "both", "用轴对齐的二叉树划分规则表示分段常数预测函数"),
            ("D3_learning_reasoning_planning", "primary", "training", "通过贪心枚举特征阈值并最小化基尼/平方误差构建树，配合后剪枝控制复杂度"),
            ("D2_task_objective_constraint", "secondary", "training", "在经验风险与叶子节点数惩罚（代价复杂度）之间做权衡"),
        ],
        "historical_context": [
            ("economy", "医疗诊断、金融风控与社会科学调查急需可解释、能处理混合表格特征的统计工具。")
        ],
        "literature_id": "lit_breiman_1984",
    },
    {
        "id": "algo_random_forest_2001",
        "entity_type": "algorithm_method",
        "name": "随机森林",
        "aliases_json": json.dumps(["Random Forest", "RF"], ensure_ascii=False),
        "year_start": 2001,
        "display_date": "2001",
        "primary_domain_code": "04.03.02",
        "problem_origin": "单棵 CART 决策树方差大易过拟合；单纯做 Bootstrap 自助采样（Bagging）时，如果某几个强特征占主导，每棵树依然长得高度相似，平均效果受限。",
        "core_mechanism": "引入“双重随机”：样本层面做有放回重采样（Bagging），树节点分裂层面只从随机抽取的特征子集中选最优切分，强迫各棵树去相关性，最后投票或平均大幅降低方差。",
        "worked_example_json": json.dumps({
            "type": "ensemble_voting",
            "title": "为什么随机丢掉强特征反而更准？",
            "steps": [
                "如果第 1 号特征极强，Bagging 造出的 100 棵树都会用它当根节点，大家犯同样的错。",
                "随机森林在每次分裂时只看随机 m 个特征（如 sqrt(M)），迫使部分树去挖掘第 2、3 梯队的辅助线索。",
                "多棵低相关性强分类器投票，随机误差互相抵消。"
            ]
        }, ensure_ascii=False),
        "known_bottlenecks": "以并行降低方差为主，难以像 Boosting 那样持续压低单棵浅树的系统性偏差（Bias）；树数量多时推理内存与延迟上升，且不擅长高维稀疏或非结构化原始数据。",
        "maturity_stage": "production",
        "is_l1_satellite": 1,
        "is_tech_tree_node": 0,
        "secondary_domains": [],
        "tech_dimensions": [
            ("D3_learning_reasoning_planning", "primary", "training", "训练期通过样本 Bagging + 特征随机子空间并行训练多棵去相关决策树"),
            ("D1_representation_architecture", "secondary", "runtime", "推理期聚合多棵决策树的投票/均值输出，平滑轴对齐阶梯边界"),
        ],
        "historical_context": [
            ("algorithm", "Leo Breiman 将 Bagging 与 Amit & Geman 的随机特征选择思想统一，并给出袋外误差（OOB）无偏估计。")
        ],
        "literature_id": "lit_breiman_2001_rf",
    },
    {
        "id": "algo_gbdt_2001",
        "entity_type": "algorithm_method",
        "name": "梯度提升决策树 (GBDT)",
        "aliases_json": json.dumps(["Gradient Boosting Machine", "GBM", "GBDT"], ensure_ascii=False),
        "year_start": 2001,
        "display_date": "2001",
        "primary_domain_code": "04.03.03",
        "problem_origin": "随机森林主要在“降方差”，对于复杂拟合残差缺乏针对性修正；而早期 AdaBoost 只针对二分类指数损失，难以推广到任意可微损失函数。",
        "core_mechanism": "把函数优化搬到函数空间里做“梯度下降”：不再直接改参数，而是每一轮训练一棵新的浅层决策树，专门去拟合当前损失函数对已有模型预测值的负梯度（回归平方损失下就是残差），通过步长累加逼近最优函数。",
        "worked_example_json": json.dumps({
            "type": "residual_fitting",
            "title": "用“猜房价”走一遍 3 轮残差累加",
            "steps": [
                "真实房价 300 万：初始模型先猜均值 200 万，残差 = +100 万。",
                "第 1 棵树专门学着预测这个 +100 万残差（比如输出 +80 万），乘学习率 0.5 加进总预测，变成 240 万。",
                "第 2 棵树再去拟合剩下的 +60 万残差，步步逼近真实值。"
            ]
        }, ensure_ascii=False),
        "known_bottlenecks": "树与树之间必须严格串行训练，原始实现缺乏对稀疏缺失值和特征分桶的高效系统优化，百万级以上大样本训练极慢；容易在噪音样本上过拟合。",
        "maturity_stage": "production",
        "is_l1_satellite": 1,
        "is_tech_tree_node": 1,
        "secondary_domains": [],
        "tech_dimensions": [
            ("D3_learning_reasoning_planning", "primary", "training", "在函数空间执行串行梯度下降，每轮用弱树拟合负梯度（伪残差）"),
            ("D2_task_objective_constraint", "secondary", "training", "将 Boosting 泛化到任意可微损失函数（平方、逻辑、Huber 等）"),
        ],
        "historical_context": [
            ("algorithm", "Jerome Friedman 将统计学里的梯度优化思想与加法树模型统一，成为工业界表格预测的核心引擎。")
        ],
        "literature_id": "lit_friedman_2001_gbdt",
    },
    {
        "id": "sys_xgboost_2016",
        "entity_type": "system_tool",
        "name": "XGBoost",
        "aliases_json": json.dumps(["Extreme Gradient Boosting"], ensure_ascii=False),
        "year_start": 2016,
        "display_date": "2016-08",
        "primary_domain_code": "04.03.03",
        "problem_origin": "传统 GBDT 只用一阶导数且缺乏显式树复杂度正则化，同时面对互联网千万级稀疏表格数据时，按特征全量排序找切分点极其耗时，内存也装不下。",
        "core_mechanism": "算法与系统工程双重突破：算法上把目标函数做二阶泰勒展开（同时利用一阶梯度 g 和二阶海森矩阵 h）并直接把叶子数和权重 L2 范数写进分裂增益；系统上设计列块压缩存储、直方图/分位数近似切分、缺失值默认方向学习与核外块计算。",
        "worked_example_json": json.dumps({
            "type": "gain_formula_demo",
            "title": "二阶信息为什么让切分更稳？",
            "steps": [
                "记录每个样本的一阶梯度 <m>g_i</m> 与二阶导 <m>h_i</m>，叶子节点最优权重直接有闭式解：<mathbox>w_star</mathbox>",
                "切分后的净分裂收益公式如下：<mathbox>xgb_gain</mathbox>",
                "只有当 <m>Gain > 0</m>（即结构增益超过惩罚阈值 <m>gamma</m>）时才允许分裂，天然内置剪枝与正则约束。"
            ]
        }, ensure_ascii=False),
        "known_bottlenecks": "仍局限于结构化表格特征，缺乏对图像、音频、自然语言等非结构化原始模态的端到端表征学习能力；精确贪心树构建在超大规模样本下仍需直方图（LightGBM）进一步提速。",
        "maturity_stage": "production",
        "is_l1_satellite": 1,
        "is_tech_tree_node": 1,
        "secondary_domains": [("14.03", "包含列块缓存、稀疏感知与核外计算等系统工程优化")],
        "tech_dimensions": [
            ("D3_learning_reasoning_planning", "primary", "training", "利用二阶泰勒近似同时引入一阶梯度与二阶曲率求解树结构与叶子权重"),
            ("D5_data_compute_eval", "primary", "training", "通过预排序列块存储、稀疏感知默认分支与核外计算将训练吞吐提升数个量级"),
            ("D2_task_objective_constraint", "secondary", "training", "将叶子数量 γ 与权重 L2 范数 λ 直接纳入目标函数惩罚"),
        ],
        "historical_context": [
            ("economy", "2014–2016 年 Kaggle 数据科学竞赛与工业广告点击率预估需求爆发，推动表格梯度提升系统工程化。")
        ],
        "literature_id": "lit_chen_2016_xgb",
    },
]

# 3. 演进关系与科技树连线
RELATIONS = [
    ("rel_pac_to_cart", "algo_cart_1984", "theory_pac_1984", "depends_on", 0, None, None, None, None),
    (
        "edge_cart_to_rf", "algo_cart_1984", "algo_random_forest_2001", "improves", 0,
        "从单棵 CART 到随机森林",
        "通过样本 Bootstrap 与随机特征子空间降低单树高方差",
        None, None,
    ),
    (
        "edge_cart_to_gbdt", "algo_cart_1984", "algo_gbdt_2001", "evolves_to", 1,
        "从单棵决策树到梯度提升 (CART → GBDT)",
        "从一次性贪心建树演进为函数空间内多轮迭代拟合负梯度残差",
        "单棵 CART 受限于轴对齐切割与深度限制，表达力不足；GBDT 将树作为弱学习器在函数空间做梯度下降，每棵新树专注修补前序模型的误差。",
        None,
    ),
    (
        "rel_rf_vs_gbdt", "algo_random_forest_2001", "algo_gbdt_2001", "competes_with", 0,
        None, "并行降方差（Bagging）与串行降偏差（Boosting）两条集成路线对照", None, None,
    ),
    (
        "edge_gbdt_to_xgboost", "algo_gbdt_2001", "sys_xgboost_2016", "improves", 1,
        "梯度提升怎样走到 XGBoost？",
        "引入二阶泰勒近似、显式正则项与稀疏感知列块系统工程",
        "传统 GBDT 仅用一阶梯度且面对千万级稀疏表格训练缓慢。XGBoost 在目标函数中引入二阶海森信息并内置正则惩罚，同时通过列块存储、分位数近似切分与稀疏默认方向学习，把树提升算法打磨成工业级可扩展系统。",
        json.dumps({"type": "split_gain_slider", "params": ["lambda", "gamma"]}, ensure_ascii=False),
    ),
]

# 4. 实验对比证据（严格标注来源与测试口径）
BENCHMARKS = [
    {
        "entity_id": "sys_xgboost_2016",
        "literature_id": "lit_chen_2016_xgb",
        "dataset_or_env": "Higgs Boson (1,000 万样本, 28 特征)",
        "metric_name": "单棵树构建耗时 / Test AUC",
        "baseline_label": "scikit-learn GBDT / R gbm",
        "baseline_value": "scikit-learn 28.51s/树 (仅 exact)",
        "reported_value": "XGBoost Exact 0.68s/树, Approx 0.34s/树 (500 树 AUC ~0.830)",
        "compute_budget": "单机多核 CPU (16-core Xeon E5-2698 v3)",
        "scope_type": "benchmark",
        "uncertainty_note": "来自 Chen & Guestrin (2016) KDD 论文表 2；不同树深与分桶精度下耗时与 AUC 存在权衡",
    },
    {
        "entity_id": "algo_random_forest_2001",
        "literature_id": "lit_breiman_2001_rf",
        "dataset_or_env": "UCI 20 个经典分类数据集 (Breiman 2001)",
        "metric_name": "测试集误分率对比",
        "baseline_label": "Adaboost (单树/集成)",
        "baseline_value": "约半数数据集略优或持平",
        "reported_value": "在噪音标签注入条件下显著优于 Adaboost 抗噪表现",
        "compute_budget": "100 棵树并行投票 (2001 年工作站)",
        "scope_type": "benchmark",
        "uncertainty_note": "来自 Breiman (2001) 表 1 与表 5；中小规模表格数据集，未涵盖高维稀疏特征",
    },
]

# 5. 科普术语与悬停弹窗
GLOSSARY = [
    (
        "term_pac_learning", "PAC 可学习性", "统计学习理论",
        "不追求 100% 绝对正确，而要求以大概率（Probably）把误差控制在很小的范围（Approximately Correct）内。",
        "1984 年 Leslie Valiant 提出 PAC 框架，把“机器怎样才算学会了”变成一个可用样本量和计算步数衡量的数学问题。",
        None,
    ),
    (
        "term_gini_impurity", "基尼不纯度", "树模型",
        "衡量一个节点里混合了多少不同类别的指标：越纯（全是一类）越接近 0，对半混杂时最大。",
        "CART 决策树在每次切分时都会寻找让左右子节点加权基尼不纯度下降最多的特征与阈值。",
        None,
    ),
    (
        "term_bias_variance", "偏差-方差权衡", "统计学习理论",
        "偏差是模型“学得不够深”导致的系统性跑偏，方差是模型“太敏感”导致换批数据就剧烈波动。",
        "随机森林主要通过并行平均来压低方差，而 GBDT 主要通过串行拟合残差来压低偏差。",
        None,
    ),
    (
        "term_gradient_boosting", "梯度提升", "集成学习",
        "每一轮都新建一棵小树，专门去预测前面所有树加起来还剩多少误差（负梯度）。",
        "2001 年 Jerome Friedman 将优化里的梯度下降搬到函数空间，让弱学习器能一步步接力逼近复杂函数。",
        None,
    ),
    (
        "term_second_order_taylor", "二阶泰勒近似", "优化与算法",
        "不仅看误差下降的斜率（一阶导），还看斜率变化的弯曲程度（二阶导），让每一步更新更准。",
        "XGBoost 用二阶泰勒展开近似损失函数，从而能直接写出每个叶子节点的最优权重闭式解。",
        None,
    ),
]

ENTITY_GLOSSARY_LINKS = [
    ("theory_pac_1984", "term_pac_learning"),
    ("theory_pac_1984", "term_bias_variance"),
    ("algo_cart_1984", "term_gini_impurity"),
    ("algo_cart_1984", "term_bias_variance"),
    ("algo_random_forest_2001", "term_bias_variance"),
    ("algo_gbdt_2001", "term_gradient_boosting"),
    ("algo_gbdt_2001", "term_bias_variance"),
    ("sys_xgboost_2016", "term_gradient_boosting"),
    ("sys_xgboost_2016", "term_second_order_taylor"),
]


def seed_database(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")

        # 1. 插入分离的文献实体
        for lit in LITERATURES:
            conn.execute(
                """
                INSERT INTO entities (
                    id, entity_type, name, year_start, display_date,
                    primary_domain_code, source_url, citation_text, maturity_stage
                )
                VALUES (
                    :id, :entity_type, :name, :year_start, :display_date,
                    :primary_domain_code, :source_url, :citation_text, 'historical'
                )
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    source_url = excluded.source_url,
                    citation_text = excluded.citation_text,
                    updated_at = datetime('now')
                """,
                lit,
            )

        # 2. 插入 5 个技术实体及其 5 维标签、辅归属、历史背景与文献关联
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

            # 辅归属目录
            for sec_code, note in ent["secondary_domains"]:
                conn.execute(
                    """
                    INSERT INTO entity_secondary_domains (entity_id, domain_code, relation_note)
                    VALUES (?, ?, ?)
                    ON CONFLICT(entity_id, domain_code) DO UPDATE SET relation_note = excluded.relation_note
                    """,
                    (ent["id"], sec_code, note),
                )

            # 5 维正交标签
            for dim, role, phase, summary in ent["tech_dimensions"]:
                conn.execute(
                    """
                    INSERT INTO entity_tech_dimensions (
                        entity_id, dimension, role_weight, lifecycle_phase, change_summary
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(entity_id, dimension, lifecycle_phase) DO UPDATE SET
                        role_weight = excluded.role_weight,
                        change_summary = excluded.change_summary
                    """,
                    (ent["id"], dim, role, phase, summary),
                )

            # 历史背景（先清后插保持幂等）
            conn.execute("DELETE FROM entity_historical_context WHERE entity_id = ?", (ent["id"],))
            for driver, note in ent["historical_context"]:
                conn.execute(
                    "INSERT INTO entity_historical_context (entity_id, driver_dim, context_note) VALUES (?, ?, ?)",
                    (ent["id"], driver, note),
                )

            # 关联文献实体
            conn.execute(
                """
                INSERT OR IGNORE INTO entity_relations (id, source_id, target_id, relation_type, is_tech_tree_edge)
                VALUES (?, ?, ?, 'proposed_in', 0)
                """,
                (f"rel_prop_{ent['id']}", ent["id"], ent["literature_id"]),
            )

        # 3. 插入演化与竞争关系（含科技树连线）
        for rel_id, src, tgt, rtype, is_tree, title, trans, narr, inter in RELATIONS:
            conn.execute(
                """
                INSERT INTO entity_relations (
                    id, source_id, target_id, relation_type, is_tech_tree_edge,
                    edge_title, problem_transition, narrative_md, interactive_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    edge_title = excluded.edge_title,
                    problem_transition = excluded.problem_transition,
                    narrative_md = excluded.narrative_md,
                    interactive_json = excluded.interactive_json
                """,
                (rel_id, src, tgt, rtype, is_tree, title, trans, narr, inter),
            )

        # 4. 插入实验对比证据（按 entity_id 清理重插保证幂等）
        seeded_ids = [e["id"] for e in TECH_ENTITIES]
        placeholders = ",".join("?" for _ in seeded_ids)
        conn.execute(f"DELETE FROM evidence_benchmarks WHERE entity_id IN ({placeholders})", seeded_ids)
        for bm in BENCHMARKS:
            conn.execute(
                """
                INSERT INTO evidence_benchmarks (
                    entity_id, literature_id, dataset_or_env, metric_name,
                    baseline_label, baseline_value, reported_value,
                    compute_budget, scope_type, uncertainty_note
                )
                VALUES (
                    :entity_id, :literature_id, :dataset_or_env, :metric_name,
                    :baseline_label, :baseline_value, :reported_value,
                    :compute_budget, :scope_type, :uncertainty_note
                )
                """,
                bm,
            )

        # 5. 插入科普术语并绑定
        for tid, term, cat, tip, story, demo in GLOSSARY:
            conn.execute(
                """
                INSERT INTO glossary_terms (id, term, category, short_tooltip, origin_story_md, interactive_demo_type)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    short_tooltip = excluded.short_tooltip,
                    origin_story_md = excluded.origin_story_md
                """,
                (tid, term, cat, tip, story, demo),
            )

        for eid, tid in ENTITY_GLOSSARY_LINKS:
            conn.execute(
                "INSERT OR IGNORE INTO entity_glossary_links (entity_id, term_id) VALUES (?, ?)",
                (eid, tid),
            )

        conn.commit()

        # 质量审计视图校验
        audit_rows = conn.execute("SELECT id, name, dim_count, has_bottleneck FROM v_technical_entities_audit").fetchall()
        print("[OK] 机器学习决策树家族种子数据灌入完成:")
        for row in audit_rows:
            print(f"     - {row[0]} ({row[1]}): 5维标注={row[2]}, 遗留瓶颈={row[3]}")
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="灌入 PAC → CART → 随机森林 → GBDT → XGBoost 种子数据")
    parser.add_argument("--db", type=Path, default=Path("ai_knowledge.db"))
    args = parser.parse_args()
    seed_database(args.db)


if __name__ == "__main__":
    main()