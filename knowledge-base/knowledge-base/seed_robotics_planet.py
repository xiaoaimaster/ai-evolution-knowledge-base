#!/usr/bin/env python3
"""
Seed Robotics & Embodied AI Planet (p8_robotics_embodied) into SQLite.
Covers 12.01 (Shakey Sense-Plan-Act & PLANEX, Brooks Subsumption),
12.02 (Probabilistic SLAM), and 12.03 (RT-2 Vision-Language-Action),
linking cross-planet to p1_origins_symbolic's A* (algo_astar_1968) and STRIPS (algo_strips_1971).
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
        "lit_nilsson_1984_shakey",
        "Nilsson (1984, SRI Technical Note 323) Shakey the Robot",
        1984, "1984-04", "12.01",
        "https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/shakey-the-robot.pdf",
        "Nilsson, N. J. (Ed.). (1984). Shakey the Robot (Technical Note 323). SRI International.",
    ),
    (
        "lit_fikes_1972_macrop",
        "Fikes, Hart & Nilsson (1972, AIJ) Learning and Executing Generalized Robot Plans (Triangle Tables / PLANEX)",
        1972, "1972-01", "12.01",
        "https://stacks.stanford.edu/file/druid:cb684hc9514/cb684hc9514.pdf",
        "Fikes, R. E., Hart, P. E., & Nilsson, N. J. (1972). Learning and Executing Generalized Robot Plans. Artificial Intelligence, 3, 251–288.",
    ),
    (
        "lit_brooks_1986_subsumption",
        "Brooks (1986, IEEE JRA) A Robust Layered Control System for a Mobile Robot (Subsumption Architecture)",
        1986, "1986-03", "12.01",
        "https://people.csail.mit.edu/brooks/papers/AIM-864.pdf",
        "Brooks, R. A. (1986). A Robust Layered Control System for a Mobile Robot. IEEE Journal of Robotics and Automation, 2(1), 14–23.",
    ),
    (
        "lit_durrant_whyte_2006_slam",
        "Durrant-Whyte & Bailey (2006, IEEE RAM) Simultaneous Localization and Mapping: Part I",
        2006, "2006-06", "12.02",
        "https://www.doc.ic.ac.uk/~ajd/Robotics/RoboticsResources/SLAMTutorial1.pdf",
        "Durrant-Whyte, H., & Bailey, T. (2006). Simultaneous Localization and Mapping: Part I. IEEE Robotics & Automation Magazine, 13(2), 99–110.",
    ),
    (
        "lit_brohan_2023_rt2",
        "Brohan et al. (2023, CoRL / arXiv:2307.15818) RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control",
        2023, "2023-07", "12.03",
        "https://arxiv.org/abs/2307.15818",
        "Brohan, A., Brown, N., Carbajal, J., et al. (2023). RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control. CoRL 2023 / arXiv:2307.15818.",
    ),
]

TECH_ENTITIES = [
    _make_entity(
        "sys_shakey_1969", "system_tool",
        "Shakey 的感知—规划—执行闭环 (Sense–Plan–Act & PLANEX)",
        ["Shakey", "PLANEX", "Triangle Table"],
        1969, "1969-04", "12.01",
        "早期机械臂只能按固定写死的开环坐标指令盲目动作，一旦房间里的箱子位置被人为挪动、门被关上或轮子打滑，机器就会撞墙或抓空；如何在真实物理不确定性中把“传感器观察、符号规划与执行监控恢复”闭环连接起来？",
        "构建五层分层控制闭环：① **感知与状态更新**：利用电视摄像头、光学测距仪与触须开关（Cat-whiskers）识别地标与门框，将原始信号同化并更新为约 170 条一阶逻辑世界公理；② **规划**：调用 A*（底层导航）与 STRIPS（符号任务规划，见符号行星档案）生成动作序列并存入三角表（Triangle Table / MACROP）；③ **PLANEX 执行监控与失败恢复**：每执行一步前，扫描三角表各行前置条件核（Kernel）是否与最新观察状态匹配，优先跳步执行或局部重跑，若全部失效则触发 STRIPS 重规划。",
        {
            "what_it_is": "它是**历史上第一个把视觉感知、逻辑规划与物理执行监控连成闭环的通用移动机器人**（SRI 1966–1972 研制，Nilsson 1984 总结）。",
            "what_it_does": "不仅催生了 A* 搜索与 STRIPS 规划器，更确立了机器人“感知更新世界模型 → 规划 → 执行监控与异常恢复”的经典范式。",
            "block2": {
                "core_question": "当真实世界没有按计划发生（轮子打滑、箱子被推偏）时，PLANEX 怎样用三角表（Triangle Table）从观察状态中定位当前进度并恢复执行？",
                "diagram": "rob_shakey_loop",
                "formula_groups": [{"name": "公式组 1：PLANEX 三角表执行监控决策规则", "math_key": "rob_shakey_planex", "note": "三角表第 i 行的核 K_i（Kernel）是包含左下角与第 i 行的矩形子表条件，用于证明从第 i 步起的剩余计划均可执行。每次循环从高到低检查：若目标核 K_goal 满足则停止结束；否则选最大满足行 i* 继续或跳步/回退执行；若全部失效则触发 STRIPS 重规划。"}],
                "symbol_table": [
                    ["S_obs (观察世界状态)", "传感器更新后的逻辑谓词集合", "由摄像头地标识别与触须开关实时刷新（如 INROOM、AT、ON）"],
                    ["Triangle Table (三角表)", "记录每步动作前置与后效的矩阵", "同时支持“跳步加速”与“失败回退重做”的通用宏算子结构"],
                    ["PLANEX 执行器", "顶层执行监控与异常处理程序", "持续比对“预期后效”与“实际观察”，决定续跑、回退还是重规划"],
                ],
                "worked_problem": {
                    "problem_title": "简化的执行监控推演：Shakey 推箱任务遭遇外部干扰与目标完成时的 PLANEX 决策",
                    "given_data": [
                        "任务“把平台上的积木推下来”经 STRIPS 拆解为 4 步及目标行（简化核表示剩余计划可执行条件）：行 1 `Goto(ramp)`（K₁）、行 2 `Push(ramp, platform)`（K₂）、行 3 `Climb(ramp)`（K₃）、行 4 `Push(block, off)`（K₄）、行 5 `Goal`（目标核 K₅: BLOCK_OFF）",
                        "正常推进到行 2 准备推斜坡时，轮子打滑且有人把机器人推离了斜坡，传感器重新识别地标后更新 S_obs = {INROOM(R1)}（AT(ramp) 变为 False）"
                    ],
                    "steps": [
                        "第一步（先检查目标行 K₅，再从后往前扫描行 4 → 1）：目标核 K₅ (BLOCK_OFF) ∈ S_obs？False（目标未完成，不能停止）；接着检查行 4 核 K₄ (ON_PLAT)？False；行 3 核 K₃ (RAMP_AT_PLAT)？False；行 2 核 K₂ (AT(ramp))？**False**（发现执行偏离！）。",
                        "第二步（定位最大可恢复行 i*）：继续向下检查行 1 核 K₁ (INROOM(R1)) ∈ S_obs？**True**！故 PLANEX 选定 i* = 1。",
                        "第三步（局部恢复而非盲目全盘推倒）：PLANEX 无需重新运行昂贵的 STRIPS 搜索，直接重新调用行 1 动作 `Goto(ramp)` 驶回斜坡旁，随后继续推进至完成推箱（若连 K₁ 都失效才会触发 STRIPS 重规划）。",
                    ],
                    "verification": [
                        "目标完成与跳步同理：若积木已被推下使目标核 K₅ 为 True，PLANEX 立即停止执行；若斜坡已推到位使 K₃ 为 True，则直接跳到行 3。",
                        "与符号行星分工：A* 路径搜索与 STRIPS 算子推导详见「起源、符号与搜索规划」行星对应档案；本节点聚焦物理世界的观察同化与执行监控。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【显式可解释闭环 vs 感知慢、世界易过期】Shakey 的 Sense–Plan–Act 串行流水线每走几步就要停下来拍照、更新 170 条逻辑公理并搜索规划，在动态真实房间里经常“停下来想半天”，且手工视觉与离散符号难以刻画连续物理摩擦与非刚性物体。",
                    "engineering_rule": "【工程经验】现代移动机器人与具身系统通常采用**分层异步控制**：底层高频控制（100–1000Hz PID/MPC）保证防撞与平衡，中层 SLAM/局部规划实时避障，高层任务规划（STRIPS/行为树/VLM）负责长程目标与异常重规划。",
                    "measured_bound": "【经典实测口径（Nilsson 1984 TN 323; Fikes et al. 1972）】Shakey 运行于双机互联架构（PDP-10 负责 STRIPS/PLANEX 逻辑规划，PDP-15 负责 120×120 / 240×240 灰度图像与底层驱动控制），在 SRI 多房间走廊、门、斜坡与积木环境中成功验证了跨房间自主导航、推斜坡上台推积木与外部干扰恢复。",
                },
                "control_intro": "设计物理机器人 Sense–Plan–Act 执行监控闭环时的两个核心控制点：",
                "control_table": [
                    ["状态重传感频率 vs 动作粒度", "闭环鲁棒性 vs 停顿耗时", "每执行几步重新拍照/测距校准世界模型", "只在开局拍一次 → 轮子打滑后全程盲走撞墙", "关键前置条件校验 + 触须/力觉中断 → 及时止损恢复"],
                    ["重规划触发阈值", "局部修复 vs 全局重搜", "三角表/行为树局部回退失败后何时重跑 STRIPS", "一丁点误差就全局重规划 → 机器人频频卡死思考", "优先局部宏表恢复，彻底失配再全局重规划 → 流畅稳健"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：把开环离线规划当成真实物理执行", "wrong": "假定底盘移动 1 米就一定精确到达 1.00 米处，从不用传感器回读状态。", "consequence": "地面打滑、轮径误差或障碍物微移会迅速累积成厘米至米级偏移。", "fix": "在每步动作前后执行里程计/视觉地标闭环校验（Execution Monitoring）。"},
                    {"title": "翻车坑 ②：用单一高延迟符号/大模型直接控制底层高频电机", "wrong": "让耗时数百毫秒至数秒的规划器直接输出每 10ms 轮速指令。", "consequence": "控制延迟导致剧烈震荡或来不及刹车撞障。", "fix": "采用快慢双系统分层：高频局部反应层兜底安全，低频高层负责任务与恢复。"},
                ],
                "evidence_audits": [{"title": "经典系统审计：Nilsson（1984，SRI TN 323）& Fikes, Hart & Nilsson（1972，AIJ）", "dataset_task": "【① 任务】SRI 多房间走廊、开关灯、推斜坡与推积木物理闭环任务。", "baseline": "【② 基线】对比无感知反馈的固定程序机械臂与无执行监控的开环规划。", "result": "【③ 结果】实现首个融合视觉感知、A*/STRIPS 规划与 PLANEX 三角表异常恢复的自主移动机器人。", "env": "【④ 形式】1966–1972 SRI 历史项目（获 IEEE Milestone 荣誉，直接催生 A* 与 STRIPS，并在视觉线检测中推广改进了 Hough 变换）。", "limitation": "【⑤ 局限】离散符号世界模型难以表达复杂连续物理世界，且串行感知—规划周期较长。"}],
            },
        },
        "串行感知—符号建模—规划周期较长，面对连续动态环境时离散符号世界模型容易过期失配。",
        "historical", 1, 1, [("12.02", "早期视觉地标定位与 A* 导航的物理原型")],
        [("D4_perception_memory_control", "primary", "runtime", "固定坐标开环盲目执行机械动作", "视觉/触觉状态更新 + STRIPS 三角表 + PLANEX 监控恢复", "首次在真实物理环境中跑通“感知—规划—执行—异常恢复”自主闭环。")],
        [("algorithm", "确立了现代机器人分层架构与执行监控基础，并催生了 A* 与 STRIPS 两大基石算法。")],
        "lit_nilsson_1984_shakey",
    ),
    _make_entity(
        "arch_subsumption_1986", "system_tool",
        "包容架构 (Subsumption Architecture)",
        ["Subsumption", "Behavior-Based Robotics", "Brooks 1986"],
        1986, "1986-03", "12.01",
        "Shakey 式的“感知 → 重建中央符号世界模型 → 规划 → 执行”串行流水线在动态环境中反应极慢，只要感知或符号推理卡住，整台机器人就会瘫痪撞墙；能否完全抛弃中央世界模型，直接从传感器到执行器建立多条并行反应通路？",
        "将机器人能力按“由低到高”的独立行为层垂直切分（如第 0 层：避障防撞；第 1 层：随机漫游；第 2 层：探索远方目标）：① 每层由一组**异步有限状态机（AFSM）**组成，直接读取传感器并输出电机控制信号；② 无需中央全局符号表征，各层并行独立运行；③ **包容仲裁（Inhibit / Suppress）**：高层输出可以通过抑制门（Inhibit）阻断或通过覆盖门（Suppress）临时接管低层输入，但即便高层失效或未就绪，第 0 层避障反射依然照常保底运行。",
        {
            "what_it_is": "它是 Rodney Brooks（1986）提出的**无中央世界模型、按行为能力分层的异步反应式机器人控制架构**。",
            "what_it_does": "把“高延迟串行思考”改造成“低延迟并行反射叠加”，直接催生了以 Roomba 扫地机器人与火星微小型探测车为代表的反应式/行为主义机器人浪潮。",
            "block2": {
                "core_question": "当多个并行行为层（避障、漫游、探索）同时发出不同电机指令时，包容架构如何通过 Suppress/Inhibit 门控完成无锁实时仲裁？",
                "diagram": "rob_subsumption_layers",
                "formula_groups": [{"name": "公式组 1：包容覆盖（Suppress）与抑制（Inhibit）门控仲裁规则", "math_key": "rob_subsumption_suppress", "note": "原论文按连线定义输入覆盖（Suppress）与输出抑制（Inhibit）。下式中的 d < d_safe (0.40 m) 硬抢占为本教学实验自设的安全仲裁规则，用于直观演示 L0 对 L1/L2 的优先接管。"}],
                "symbol_table": [
                    ["Layer 0..k (能力层)", "并行运行的异步有限状态机（AFSM）", "低层（如避障）独立存在，高层增量叠加而不重写底层"],
                    ["Suppress (S 覆盖门)", "用高层信号替换低层连线输入", "一旦触发，在时间窗 τ_sup 内强制采用高层指令"],
                    ["Inhibit (I 抑制门)", "在激活期间直接阻断低层输出", "防止多个行为层同时争抢电机执行器"],
                ],
                "worked_problem": {
                    "problem_title": "并行反射仲裁推演：3 层包容机器人在遇到突发障碍时的实时接管过程",
                    "given_data": [
                        "机器人部署 3 个并行 AFSM 层：L0（避障反射，声呐距离 d < 0.40m 时触发停转指令 u₀ = TurnLeft）、L1（漫游，周期性输出直行/微弧 u₁ = Forward(0.5m/s)）、L2（探索，发现门道时触发 u₂ = HeadToDoor）",
                        "t = 0.0s 时通道畅通（d = 1.80m），L2 处于激活态并通过 S 门覆盖 L1；t = 0.5s 时前方突然走过行人，声呐测得 d = 0.25m < 0.40m"
                    ],
                    "steps": [
                        "第一步（t = 0.0s 正常探索）：L0 静默不输出；L2 激活并在 S 门时间窗 τ_sup 内覆盖 L1 的漫游指令，电机直接执行 u_out = u₂（HeadToDoor）。",
                        "第二步（t = 0.5s 突发避障）：L0 声呐瞬间检测到 d = 0.25m，无需等待 L2 完成视觉门道识别或任何符号重规划，L0 直接通过最高优先级抑制门切断上层路径。",
                        "第三步（输出仲裁结果）：执行器在单个硬件采样周期内切换为 u_out = u₀（TurnLeft），待 d 恢复安全 (> 0.40m) 后抑制解除，L1/L2 自动无缝恢复控制。",
                    ],
                    "verification": [
                        "渐进可退化性（Graceful Degradation）：即使关闭或移除 L1 与 L2，L0 避障反射依然可以独立运行。",
                        "与现代系统对照：现代自动驾驶的“AEB 自动紧急制动”与机械臂“力控急停”本质上仍是 L0 包容安全层思想的工程延续。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【极致实时鲁棒 vs 长程规划与语义泛化盲区】纯包容架构刻意拒绝显式符号记忆与全局地图，因此极难完成“穿过三间屋子去拿特定水杯”这类需要长程状态记忆与跨房间推理的复杂任务。",
                    "engineering_rule": "【工程经验】实际复杂机器人几乎不再二选一，而是采用**三层混合架构（Hybrid Deliberative-Reactive）**：底层用包容/高频反应层保安全，中层用状态机/行为树做协调，顶层用符号规划或 VLM 负责语义任务拆解。",
                    "measured_bound": "【论文实测口径（Brooks 1986 IEEE JRA / MIT AI Memo 864）】Brooks 在模拟及 MIT 移动机器人平台（搭载声呐与早期板载/无线通信计算单元）上验证了 3 层异步 AFSM（Avoid、Wander、Explore）可在无中央世界模型的情况下实现动态走廊实时避障与探索。",
                },
                "control_intro": "实现多行为层包容仲裁时的两个关键工程参数：",
                "control_table": [
                    ["覆盖时间窗 τ_sup", "动作连贯性 vs 响应迟钝", "高层覆盖低层指令后保持接管的持续时间", "τ_sup 过长 → 障碍已出现仍按旧高层指令撞上去", "避障 L0 设为无条件瞬时抢占，L2→L1 设合理 τ_sup"],
                    ["行为层数量上限", "增量扩展 vs 耦合调试爆炸", "通过 S/I 连线叠加的行为模块数目", "数十层互相交叉抑制 → 连线逻辑不可预测", "超过 3–5 个高层目标时引入行为树或分层状态机"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：让高层规划器去“审批”底层避障", "wrong": "要求避障指令必须先上报给高层规划模块确认后再下发电机。", "consequence": "高层一卡顿或超时，底层安全反射同时失效导致物理碰撞。", "fix": "保证 L0 安全反射在硬件/RTOS 层面直接拥有最高不可屏蔽抢占权。"},
                    {"title": "翻车坑 ②：把包容架构硬套到长程多步语义任务上", "wrong": "试图只靠纯局部反应连线完成“先去厨房拿杯子再回客厅倒水”。", "consequence": "缺乏全局空间地图与任务状态记忆，机器人在走廊里反复局部兜圈。", "fix": "在反应层之上叠加 SLAM 地图与任务级规划（行为树/STRIPS/VLA）。"},
                ],
                "evidence_audits": [{"title": "论文架构审计：Brooks（1986，IEEE JRA / MIT AI Memo 864）", "dataset_task": "【① 任务】动态室内走廊漫游、实时避障与门道探索任务。", "baseline": "【② 基线】对比 Shakey 式“感知→中央世界模型→规划→执行”串行流水线。", "result": "【③ 结果】完整实现了 L0（避障）与 L1（漫游）两层异步 AFSM（L2 探索当时部分实现），验证了无中央世界模型下的并行反应控制。", "env": "【④ 形式】MIT AI Lab 移动机器人物理原型与行为级仿真验证。", "limitation": "【⑤ 局限】缺乏显式全局地图与长程符号推理能力，难以直接扩展到复杂多步骤语义任务。"}],
            },
        },
        "拒绝显式全局地图与符号记忆，难以独立完成长程多步骤语义任务，且层数过多时 S/I 连线调试复杂度急剧上升。",
        "historical", 0, 1, [("12.03", "现代混合分层控制中底层安全反射层的思想源头")],
        [("D4_perception_memory_control", "primary", "runtime", "Shakey 单一串行感知—世界模型—规划流水线", "无中央世界模型的并行异步行为层 + Suppress/Inhibit 优先级仲裁", "将机器人安全避障响应从秒级符号重规划压缩到毫秒级硬件实时反射。")],
        [("algorithm", "引发 1980–1990 年代机器人学“行为主义 vs 符号主义”大辩论，奠定现代混合分层控制底座。")],
        "lit_brooks_1986_subsumption",
    ),
    _make_entity(
        "algo_slam_2006", "algorithm_method",
        "同时定位与建图 (SLAM)",
        ["SLAM", "EKF-SLAM", "GraphSLAM", "FastSLAM"],
        2006, "2006-06", "12.02",
        "无论 Shakey 的地标识别还是反应式漫游，都假设要嘛提前知道房间地图、要嘛根本不用记地图。如果把机器人放进一个完全陌生的大楼里，轮子里程计会不断累积漂移，可没建好地图又拿什么校准位置？没有准确位置又怎么把新看到的墙画进地图？",
        "用概率状态估计破解“先有位置还是先有地图”的鸡生蛋问题（Durrant-Whyte & Bailey 2006 综述）：① **联合后验建模**：不再分开算位姿和地图，而是联合估计机器人当前位姿 x_k 与路标地图 m 的联合概率分布 P(x_k, m | z_{0:k}, u_{0:k}, x_0)；② **预测—观测两步闭环**：移动时用里程计/IMU 控制输入 u_k 做运动预测（不确定性椭圆随步数膨胀），看到路标 z_k 时用卡尔曼增益/粒子滤波/图优化同时修正位姿与路标坐标；③ **回环检测（Loop Closure）**：再次认出曾经路过的地标时，回环提供额外几何约束，帮助修正一路累积的漂移误差。",
        {
            "what_it_is": "它是让移动机器人在**未知环境中边走边画地图、同时用刚画出的地图反过来校准自己位置**的概率状态估计框架。",
            "what_it_does": "解决了里程计漂移导致的“迷路与地图重影”难题，成为扫地机器人、无人仓库 AGV、无人机与自动驾驶空间感知的核心基座。",
            "block2": {
                "core_question": "当里程计走偏带来位姿不确定性膨胀时，一次精确的路标观测如何通过卡尔曼增益（Kalman Gain）同时修正位姿并压缩方差？",
                "diagram": "rob_slam_loop",
                "formula_groups": [{"name": "公式组 1：SLAM 联合后验与卡尔曼增益修正方程", "math_key": "rob_slam_bayes", "note": "SLAM 在预测步累积运动噪声 Q，在观测步按预测方差与观测噪声之比 K = P_pred / (P_pred + R) 加权融合，实现误差收敛。"}],
                "symbol_table": [
                    ["x_k, m", "k 时刻机器人位姿与路标地图向量", "两者存在强相关性，联合估计才能通过回环一并纠偏"],
                    ["u_k, Q (里程计输入与噪声)", "轮速计/IMU 推算的位移及过程噪声方差", "连续盲走会导致预测位置方差 P_pred 不断膨胀"],
                    ["z_k, R (传感器观测与噪声)", "激光雷达/相机测得的路标距离与观测方差", "方差 R 越小，观测越可信，卡尔曼增益 K 越接近 1"],
                ],
                "worked_problem": {
                    "problem_title": "已知路标下的一维定位更新手算：一次观测如何把位置估计方差降低 80%",
                    "given_data": [
                        "机器人从原点 x₀ = 0 出发，控制指令向前行驶 10.0m，里程计累积过程噪声方差 P_pred = Q = 0.40 m²，故预测位置 x̂_pred = 10.0m",
                        "此时激光雷达测得前方已知路标（真实坐标 m = 10.0m）相对读数提示当前位置为 z = 9.7m，激光观测噪声方差 R = 0.10 m²"
                    ],
                    "steps": [
                        "第一步（计算卡尔曼增益 K）：K = P_pred / (P_pred + R) = 0.40 / (0.40 + 0.10) = 0.40 / 0.50 = **0.80**（因传感器比里程计更准，系统决定 80% 采信观测残差）。",
                        "第二步（更新最优估计位姿 x̂）：x̂ = x̂_pred + K × (z - x̂_pred) = 10.0 + 0.80 × (9.7 - 10.0) = 10.0 - 0.24 = **9.76 m**。",
                        "第三步（更新后验方差 P_post）：P_post = (1 - K) × P_pred = (1 - 0.80) × 0.40 = 0.20 × 0.40 = **0.08 m²**（位置估计方差相比预测值降低了 **80%**！）。",
                    ],
                    "verification": [
                        "极限检验：若传感器极其糟糕（R → ∞），K → 0，系统退化为纯靠里程计盲走；若传感器绝对精确（R → 0），K → 1，直接采信观测。",
                        "与完整 SLAM 的界线：本题路标 m=10.0m 已知，属于一维定位更新；完整 SLAM 会联合估计位姿与未知路标坐标（含协方差交叉项），并通过回环约束辅助修正累积漂移。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【显式几何高精度 vs 动态物体与语义缺失】经典 SLAM 擅长构建毫米到厘米级几何地图，但默认环境主要为静态刚体；若走廊里挤满走动的人或缺乏纹理的白墙，特征匹配与回环极易失效，且几何点云本身不含“这是可坐的椅子”等语义。",
                    "engineering_rule": "【工程经验】工业部署通常区分**前端里程计（VIO/LIO 高频追踪）与后端图优化（Pose Graph / BA 低频回环）**；在动态场景需加入语义掩码过滤行人车辆，并用 IMU 紧耦合防止纯视觉在快速旋转或暗光下跟丢。",
                    "measured_bound": "【经典综述口径（Durrant-Whyte & Bailey 2006 IEEE RAM）】Part I 系统梳理了 EKF-SLAM 的 O(N²) 路标协方差计算复杂度瓶颈，以及 FastSLAM（粒子滤波分解）与信息滤波（Sparse Graph/Information）向大规模实时建图演进的理论边界。",
                },
                "control_intro": "工程落地 SLAM 系统时的两个关键权衡参数：",
                "control_table": [
                    ["路标/关键帧密度", "建图精度 vs O(N²) 计算爆炸", "后端参与联合优化的地图路标与关键帧数量", "每帧每点全塞进 EKF → 地图稍大即算力崩溃", "滑动窗口局部优化 + 关键帧稀疏化 + 因子图后端"],
                    ["回环检测严格度", "消除累积漂移 vs 误回环撕裂地图", "判别“回到曾经去过的地方”的几何/外观阈值", "阈值过松 → 把两条相似走廊当成同一条直接拉歪整张图", "几何 RANSAC 校验 + 多帧时序一致性验证后才加回环边"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：误回环（False Loop Closure）导致全图瞬间扭曲", "wrong": "只要两处走廊视觉特征长得像，就直接添加强约束边把整张地图拉到一起。", "consequence": "原本笔直的大楼走廊在地图上被强行折弯甚至折叠。", "fix": "在前端外观匹配后必须经过 3D 几何一致性验证与鲁棒核函数（Huber/Cauchy）过滤异常值。"},
                    {"title": "翻车坑 ②：把动态物体特征点当作静态路标写进地图", "wrong": "对行驶中的公交车或行走的行人提取角点并用于自车位姿求解。", "consequence": "机器人把自己算成“跟着公交车一起倒退”，位姿剧烈跳变。", "fix": "引入光流一致性剔除、RANSAC 外点过滤或语义分割屏蔽动态类别。"},
                ],
                "evidence_audits": [{"title": "综述基石审计：Durrant-Whyte & Bailey（2006，IEEE RAM Part I）", "dataset_task": "【① 任务】未知环境移动机器人在线联合位姿估计与路标地图构建。", "baseline": "【② 基线】对比开环航迹推算（Dead Reckoning）与已知地图下的纯定位。", "result": "【③ 结果】确立了贝叶斯联合后验框架，论证了回环与路标互相关性可使位置与地图误差收敛至受传感器精度限制的下界。", "env": "【④ 形式】IEEE 机器人与自动化杂志经典教程综述（涵盖 EKF-SLAM 与粒子滤波核心推导）。", "limitation": "【⑤ 局限】标准 EKF-SLAM 随路标数 N 呈平方级 O(N²) 增长，大场景需依赖稀疏图优化或子图分解。"}],
            },
        },
        "传统几何 SLAM 假设环境以静态刚体为主，缺乏高级物体语义理解，且在无纹理白墙、强动态干扰下易跟踪丢失。",
        "production", 1, 1, [("12.01", "为规划与控制层提供实时无漂移的空间位姿反馈")],
        [("D4_perception_memory_control", "primary", "runtime", "依赖预先测绘已知地图或纯开环里程计盲走", "位姿与路标的贝叶斯联合后验估计 + 回环误差分摊", "让机器人在未知物理空间中首次具备长期稳定的自主定位与建图能力。")],
        [("algorithm", "成为过去二十年移动机器人、无人机与自动驾驶空间感知的标准底座。")],
        "lit_durrant_whyte_2006_slam",
    ),
    _make_entity(
        "model_rt2_vla_2023", "model_architecture",
        "RT-2 视觉—语言—动作模型 (VLA)",
        ["RT-2", "Vision-Language-Action", "VLA"],
        2023, "2023-07", "12.03",
        "经典机器人把“看懂场景、理解人类指令、规划机械臂轨迹”拆成独立模块，一旦遇到训练集中没见过的新物体（如用石头权当锤子）或复杂语义指令，专用小策略就会彻底失效；能否让机器人直接继承互联网百亿级图文多模态大模型的常识推理能力来输出物理动作？",
        "开创性地将机器人低层连续动作直接编码为文本词表中的离散动作 Token（Action Token），实现视觉—语言—动作端到端统一微调（Brohan et al. 2023）：① **动作文本化编码**：将机器人动作表示为 8 个离散符号：**7 个连续分量**（6 维末端位移/姿态增量 + 1 维夹爪开合）各自均匀量化为 256 个分箱，**另有 1 个离散终止命令**；在词元映射上，PaLI-X 直接使用词表中已有的整数数字词元（&lt;1000），PaLM-E 则覆写词表中最少使用的 256 个词元；② **互联网图文 + 机器人轨迹联合微调**：机器人控制被统一成“看图 + 读指令 → 自回归生成 8 个动作 Token”；③ **链式推理动作（CoT）**：在额外微调的 CoT（思维链）变体中，模型先生成中间语言推理步骤再输出动作 Token，将 Web 语义知识迁移到物理操控。",
        {
            "what_it_is": "它是 Google DeepMind（2023）提出的**首个将大规模视觉语言模型（VLM）直接微调为端到端机器人策略的 Vision-Language-Action（VLA）模型**。",
            "what_it_does": "打破了机器人策略只在封闭小数据集上从零训练的困局，让机械臂在 **6,000 次真实机器人评测**中展现出面对未见物体、新背景与语义推理指令的涌现泛化能力。",
            "block2": {
                "core_question": "VLA 模型怎样把机械臂末端连续的 6-DoF 增量与夹爪指令“伪装”成普通语言 Token，从而无需大改 VLM 架构就能直接输出控制命令？",
                "diagram": "rob_rt2_vla",
                "formula_groups": [{"name": "公式组 1：256 分箱连续动作离散化与 Token 映射", "math_key": "rob_rt2_action_tok", "note": "7 个连续动作分量线性映射到 [0, 255] 整数分箱（另有 1 个离散终止命令），PaLI-X 直接复用数字词元、PaLM-E 覆写低频词元，使网页 VQA 与机器人轨迹共享自回归交叉熵损失。"}],
                "symbol_table": [
                    ["a_j ∈ [a_min, a_max]", "第 j 维连续末端控制量（共 7 维）", "6 维位置/姿态增量 + 1 维夹爪开合（另有 1 维离散终止命令）"],
                    ["b_j ∈ {0, ..., 255}", "256 级均匀量化后的离散动作分箱", "PaLI-X 直接使用已有数字词元；PaLM-E 覆写最少使用的 256 个词元"],
                    ["55B / 5B VLM 底座", "RT-2-PaLI-X 视觉语言主干", "PaLI-X 55B 运行于约 1–3 Hz，PaLI-X 5B 运行于约 5 Hz"],
                ],
                "worked_problem": {
                    "problem_title": "动作 Token 化手算：从机械臂物理增量到 VLM 文本输出序列的编码与解码",
                    "given_data": [
                        "机械臂 X 轴单步末端位移允许范围为 [-0.050, +0.050] m，均匀划分为 256 个分箱（编号 0 到 255）",
                        "某步演示轨迹要求末端向前移动 Δx = +0.025 m；以 PaLI-X 为例，分箱编号直接对应词表中的整数词元"
                    ],
                    "steps": [
                        "第一步（归一化比例计算）：计算 Δx 在区间内的相对位置比例 r = (0.025 - (-0.050)) / (0.050 - (-0.050)) = 0.075 / 0.100 = **0.75**。",
                        "第二步（256 分箱取整映射）：b = round(0.75 × 255) = round(191.25) = **191**，在 PaLI-X 中直接对应整数词元 `191`。",
                        "第三步（还原验证与量化误差）：推理解码时反算 Δx_rec = -0.050 + (191 / 255) × 0.100 ≈ **+0.024902 m**（教学量化误差约 **0.098 mm**）；7 维连续动作加 1 维终止命令共生成 **8 个 Token** 驱动一次物理步进。",
                    ],
                    "verification": [
                        "联合训练零阻力：由于输出格式就是标准 Token 序列，RT-2 可直接把机器人轨迹与海量互联网图文 VQA 混合批训练，防止遗忘开放世界语义。",
                        "频率边界提醒：RT-2-PaLI-X 55B 云端推理频率约为 1–3 Hz，5B 版本约为 5 Hz，适合桌面语义操控，但无法直接替代千赫兹级高频力控。",
                    ],
                },
            },
            "block3": {
                "is_theory": False,
                "boundary": {
                    "theory_scope": "【强语义泛化 vs 低控制频率与物理灵巧度上限】把动作编成自回归语言 Token 虽然无缝继承了 VLM 的语义常识，但也受限于大模型单步数毫秒至数百毫秒的自回归延迟（55B 仅 1–3 Hz），难以直接胜任高动态接球、高速插拔或精细双臂触觉柔顺控制。",
                    "engineering_rule": "【工程经验】前沿具身系统常将 VLA 与高频连续动作头（如 Action Chunking / 扩散策略 Diffusion Policy）或底层阻抗/力矩控制器结合，由大模型负责 1–10 Hz 语义子目标与粗动作，高频策略负责 50–500 Hz 平滑轨迹插值与防撞。",
                    "measured_bound": "【论文实测口径（Brohan et al. 2023 CoRL / arXiv:2307.15818 表 6）】在跨越 **6,000 次真实机器人评估测试**中，6 个未见场景（新物体/新背景/新环境）平均成功率 **RT-2-PaLI-X-55B 与 RT-2-PaLM-E-12B 均达 62%，显著高于 RT-1 的 32%**；额外微调的思维链（CoT）变体则演示了“挑石头当临时锤子”“给疲惫的人递能量饮料”等涌现语义推理。",
                },
                "control_intro": "部署与设计 VLA 具身大模型时的两个核心系统控制点：",
                "control_table": [
                    ["动作离散化粒度 vs 控制频率", "高精度操控 vs 推理延迟", "每步预测动作维数与 VLM 参数规模（5B vs 55B）", "55B 模型直接做 100Hz 闭环 → 严重超时卡顿", "VLA 负责低频语义决策/Action Chunk，底层配合高频平滑控制器"],
                    ["Web 数据与机器人数据配比", "开放语义保持 vs 动作分布拟合", "联合微调时互联网图文 VQA 与真机轨迹的采样比例", "100% 只用真机数据微调 → VLM 快速灾难性遗忘世界常识", "保持高比例 Web 图文混合 co-training → 守住开放语义泛化力"],
                ],
                "pitfalls": [
                    {"title": "翻车坑 ①：拿大模型直接裸跑无物理安全兜底的高速机械臂", "wrong": "把 VLA 输出的 8 维动作直接不经限幅、不设力矩/工作空间边界发给工业机械臂。", "consequence": "一旦视觉产生幻觉或坐标预测跳变，机械臂可能高速砸向桌面或撞击周围人员。", "fix": "在 VLA 与电机之间强制加入工作空间电子围栏、速度/加速度限幅与力觉急停保护层。"},
                    {"title": "翻车坑 ②：只微调机器人轨迹而丢掉互联网多模态数据", "wrong": "以为微调阶段不需要网页图文数据，直接全量只在小规模机械臂数据集上微调。", "consequence": "模型迅速过拟合实验室背景，丧失对未见物体的常识推理能力。", "fix": "采用 Web VQA + 机器人轨迹混合协同微调（Co-fine-tuning）。"},
                ],
                "evidence_audits": [{"title": "论文实测审计：Brohan et al.（2023，CoRL / arXiv:2307.15818）", "dataset_task": "【① 任务】真实桌面机械臂在已知技能与未见物体/背景/语义指令下的泛化操控（共 6,000 次真机评估）。", "baseline": "【② 基线】对比未接入 Web VLM 联合训练的专用机器人策略（RT-1、VC-1 等）。", "result": "【③ 结果】6 项未见场景平均成功率达 **62%**（基线 RT-1 为 **32%**），额外微调的 CoT 变体进一步展示道具替代与语义推理演示。", "env": "【④ 形式】Google DeepMind 真机移动操作平台（云端多 TPU 推理：PaLI-X 55B 约 1–3 Hz，PaLI-X 5B 约 5 Hz）。", "limitation": "【⑤ 局限】受限于大模型自回归推理延迟与 256 级均匀量化精度，难以直接处理高动态、强接触力控灵巧任务。"}],
            },
        },
        "受限于大模型自回归推理延迟（1–5 Hz）与离散分箱量化精度，尚未解决高动态、强力觉反馈的精细双臂灵巧操作，且真机物理安全边界仍依赖底层护栏。",
        "experimental", 1, 1, [("09.02", "多模态视觉语言大模型向物理动作空间延伸"), ("12.01", "高层语义决策与底层安全反射分层协同")],
        [("D1_representation_architecture", "primary", "both", "专用小规模视觉运动策略（仅靠机器人轨迹从零训练）", "将 7 维连续动作（256 分箱）与 1 维离散终止命令编为词元序列，并与 Web 图文数据联合微调 VLM", "首次打通互联网开放世界多模态常识向物理机械臂操控的直接迁移。")],
        [("data", "依托互联网亿级图文预训练与大规模真机遥操作轨迹库，推动具身智能迈向通用视觉—语言—动作基础模型。")],
        "lit_brohan_2023_rt2",
    ),
]

RELATIONS = [
    (
        "rel_shakey_to_subsumption",
        "sys_shakey_1969",
        "arch_subsumption_1986",
        "contrasts_with",
        1,
        "集中符号规划 vs 异步分层反应",
        "从“必须先更新中央世界模型再慢速规划”转向“无中央模型的多层并行实时反射”",
        "Shakey 确立了感知—规划—执行闭环，但串行符号重建模在动态环境中停顿过久；Brooks（1986）提出包容架构，用底层优先抑制/覆盖门控实现毫秒级避障。",
        None,
    ),
    (
        "rel_shakey_to_slam",
        "sys_shakey_1969",
        "algo_slam_2006",
        "evolves_to",
        1,
        "已知静态地标 → 未知环境同步定位与建图",
        "从“人工预先标注房间逻辑地图”演进到“未知空间中位姿与地图的概率联合估计”",
        "Shakey 依赖人工设定房间与地标公理；SLAM（Durrant-Whyte & Bailey 2006）用贝叶斯联合后验与回环消除漂移，使机器人在完全未知物理空间中自主建图定位。",
        None,
    ),
    (
        "rel_slam_to_rt2",
        "algo_slam_2006",
        "model_rt2_vla_2023",
        "contrasts_with",
        1,
        "显式几何建图规划 vs 端到端 VLA 常识操控",
        "从“精确几何状态估计 + 独立模块拼接”迈向“直接继承互联网多模态常识的端到端动作生成”",
        "经典几何 SLAM 与规划擅长毫米级导航但缺乏开放物体语义常识；RT-2（2023）把机械臂动作编成文本 Token，让 VLM 直接把网页常识迁移到物理操控。",
        None,
    ),
]

BENCHMARKS = [
    (
        "sys_shakey_1969", "lit_nilsson_1984_shakey",
        "SRI 多房间走廊、斜坡与积木物理环境",
        "自主闭环任务完成率与异常恢复",
        "无感知反馈开环程序机械臂", "仅限固定坐标盲动",
        "首次打通视觉感知 + A*/STRIPS + PLANEX 干扰恢复",
        "PDP-10 (规划) + PDP-15 (图像/控制) 双机架构",
        "field_study",
        "历史上首次在真实移动机器人上验证感知—规划—执行监控闭环（Nilsson 1984 TN 323）。",
    ),
    (
        "arch_subsumption_1986", "lit_brooks_1986_subsumption",
        "MIT 动态走廊避障与探索原型",
        "动态避障响应与局部故障容错",
        "Shakey 式串行感知—符号规划", "感知/规划卡顿时整机停滞",
        "完整实现 L0 避障与 L1 漫游（L2 探索部分实现）",
        "板载微处理器并行状态机网络",
        "field_study",
        "证明反应式行为层无需中央符号世界模型即可稳定运行并具备渐进可退化性。",
    ),
    (
        "algo_slam_2006", "lit_durrant_whyte_2006_slam",
        "未知环境移动机器人路标建图",
        "联合定位与地图误差收敛性",
        "纯开环航迹推算 (Dead Reckoning)", "误差随里程单调发散",
        "通过回环与路标互相关收敛至传感器精度下界",
        "O(N²) 协方差（EKF）→ 稀疏图优化",
        "benchmark",
        "Durrant-Whyte & Bailey (2006) Part I 系统综述确立了概率 SLAM 收敛定理与复杂度边界。",
    ),
    (
        "model_rt2_vla_2023", "lit_brohan_2023_rt2",
        "真实桌面机器人（6,000 次泛化操控评测）",
        "未见物体/背景/语义指令成功率",
        "仅靠机器人轨迹训练的专用策略 (RT-1)", "开放语义与未见物体泛化有限",
        "未见场景平均成功率 62%（RT-1 为 32%），CoT 变体演示语义推理",
        "PaLI-X 55B (1–3 Hz) / PaLI-X 5B (~5 Hz)",
        "benchmark",
        "Brohan et al. (2023) 实测表明 Web 图文协同微调可向物理操控传递开放世界语义常识。",
    ),
]

ROBOTICS_PLANET_STORY = {
    "title": "机器人与具身智能演进史：从 Shakey 闭环与包容反应，到 SLAM 建图与 VLA 操控",
    "guide": {
        "problem": "当智能体从虚拟屏幕走入存在摩擦、滑移与未知障碍的真实三维物理世界时，如何实时更新状态、构建空间地图、规划动作并从执行失败中恢复？",
        "routes": "经典闭环与反应架构（12.01 Shakey / 包容架构，跨星复用 A* & STRIPS ↗）→ 未知环境定位建图（12.02 SLAM）→ 视觉—语言—动作大模型（12.03 RT-2 VLA）",
        "start_hint": "三个分支（12.01–12.03）已收录代表节点并配齐 2 个交互实验；底层 A* 与 STRIPS 算法原理可从第一章一键直达「起源、符号与搜索规划」行星查看再返回。"
    },
    "lead": "母问题：在纯文本和纯图像世界里，模型答错了最多只是一句废话；但在真实物理世界里，轮子打滑一厘米、门突然关上或抓偏一次，就会直接撞墙甚至损坏设备。机器人与具身智能的核心挑战，正是怎样在充满噪声、延迟与未知障碍的物理环境中，把“感知、建图、决策、安全反射与灵巧操控”拧成可靠闭环。",
    "chapters": [
        {
            "id": "ch1_rob_shakey_subsumption",
            "refs": [
                {"title": "Nilsson (1984, SRI TN 323) Shakey the Robot", "url": "https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/shakey-the-robot.pdf"},
                {"title": "Fikes, Hart & Nilsson (1972) Triangle Tables / PLANEX", "url": "https://stacks.stanford.edu/file/druid:cb684hc9514/cb684hc9514.pdf"},
                {"title": "Brooks (1986) A Robust Layered Control System for a Mobile Robot", "url": "https://people.csail.mit.edu/brooks/papers/AIM-864.pdf"}
            ],
            "era": "第一章 · 符号规划闭环 vs 行为主义实时反应（1966—1986）",
            "title": "Shakey 用 PLANEX 监控符号计划，Brooks 用包容架构砍掉中央世界模型",
            "paragraphs": [
                "1966 至 1972 年间 SRI 研制的 Shakey 首次打通了“视觉/触须感知 → 约 170 条一阶逻辑状态更新 → A*/STRIPS 规划 → PLANEX 三角表执行监控”闭环（A* 与 STRIPS 完整推导可点击下方按钮直达「起源、符号与搜索规划」行星查看，再一键返回此处）。只要轮子打滑或箱子被推偏，PLANEX 就会用最新观察 S_obs 从后往前核对三角表核 K_i（证明剩余计划可执行的一组条件）：若目标行满足则停止结束，否则自动回退或跳步到仍被满足的最大行继续执行，全部失效时再触发重规划。",
                "然而在真实走廊里，每走几步就停下来拍照、重建符号世界模型实在太慢。1986 年 Rodney Brooks 针锋相对地提出包容架构（Subsumption）：完全放弃中央符号模型，把避障（L0）、漫游（L1）、探索（L2）拆成直接连向传感器的并行异步有限状态机，高层通过 Suppress/Inhibit 门控接管低层，而一旦突发障碍，底层安全反射（L0）可抑制或覆盖上层输出以优先避障（论文撰写时 L0、L1 已完整实现，L2 仅部分实现）。这场大辩论最终沉淀为现代机器人的三层混合架构共识：底层高频反应保安全，高层负责长程规划。"
            ],
            "math_key": "rob_shakey_planex",
            "lab_type": "rob_subsumption_lab",
            "turn_changed": "这一阶段解决了什么：先打通了“观察—规划—失败恢复”闭环，又用并行反应分层突破了串行符号思考的实时性瓶颈。",
            "turn_unsolved": "还有什么问题留给下一章：无论是 Shakey 依赖人工预先画好房间公理，还是包容架构根本不记地图，机器人在完全陌生的大楼里如何自己边走边画图并消除里程计漂移？",
            "audit_note": "【史实与边界审计】明确区分 Shakey（显式符号三角表恢复）与 Subsumption（无中央世界模型并行 AFSM）的路线对立与后续融合。",
            "linked_nodes": [
                {"id": "sys_shakey_1969", "name": "Shakey 感知—规划—执行闭环"},
                {"id": "arch_subsumption_1986", "name": "包容架构 (Subsumption)"}
            ],
            "cross_planet_links": [
                {"planet_id": "p1_origins_symbolic", "id": "algo_astar_1968", "name": "A* 启发式路径搜索"},
                {"planet_id": "p1_origins_symbolic", "id": "algo_strips_1971", "name": "STRIPS 规划表示"}
            ]
        },
        {
            "id": "ch2_rob_slam_nav",
            "refs": [
                {"title": "Durrant-Whyte & Bailey (2006, IEEE RAM) SLAM: Part I", "url": "https://www.doc.ic.ac.uk/~ajd/Robotics/RoboticsResources/SLAMTutorial1.pdf"}
            ],
            "era": "第二章 · 未知环境中的概率空间感知（1990s—2010s）",
            "title": "SLAM 用贝叶斯联合后验与回环检测，破解“先有位置还是先有地图”困局",
            "paragraphs": [
                "如果把机器人空降到一个从未测绘过的陌生建筑，只靠轮子里程计推算位置，打滑和微小角度偏差会在几十米后滚雪球成数米漂移；可如果连自己在哪儿都算不准，新扫描到的墙面坐标自然也是歪的。SLAM（同时定位与建图）用概率论给出优雅解法：把机器人位姿 x_k 与路标地图 m 放进同一个联合后验分布 P(x_k, m | z_{0:k}, u_{0:k}, x_0) 中同步估计。",
                "正如 Durrant-Whyte & Bailey（2006）系统总结的那样，每次移动时里程计噪声会让位置不确定性膨胀，而每次激光或相机观测到已知路标，卡尔曼增益（或粒子滤波/因子图优化）就会把高精度传感器信息注入系统，同时拉正位置与路标；当机器人绕一圈回到曾经去过的走廊触发“回环检测（Loop Closure）”时，回环提供额外几何约束，帮助沿轨迹分摊修正一路累积的漂移误差。这使扫地机器人、AGV 与自动驾驶具备了稳定的几何空间底座。"
            ],
            "math_key": "rob_slam_bayes",
            "lab_type": "rob_slam_drift_lab",
            "turn_changed": "这一阶段解决了什么：让机器人在未知物理空间中不靠预先测绘即可实时构建几何地图并收敛定位漂移。",
            "turn_unsolved": "还有什么问题留给下一章：几何点云能告诉机器人“前方 1.2 米有障碍”，却回答不了“帮我挑一个能当临时锤子用的石头”——开放世界语义理解与灵巧操控如何突破？",
            "audit_note": "【史实与边界审计】严格对齐 EKF-SLAM 的 O(N²) 路标复杂度瓶颈、误回环扭曲风险与动态物体干扰限制。",
            "linked_nodes": [
                {"id": "algo_slam_2006", "name": "同时定位与建图 (SLAM)"}
            ]
        },
        {
            "id": "ch3_rob_vla_embodied",
            "refs": [
                {"title": "Brohan et al. (2023) RT-2: Vision-Language-Action Models", "url": "https://arxiv.org/abs/2307.15818"},
                {"title": "CoRL 2023 Proceedings (RT-2)", "url": "https://proceedings.mlr.press/v229/zitkovich23a/zitkovich23a.pdf"}
            ],
            "era": "第三章 · 多模态基础模型赋能物理操控（2022—2025）",
            "title": "RT-2 把机械臂动作编成文本 Token，让互联网常识直接驱动物理世界",
            "paragraphs": [
                "传统机器人策略只在实验室有限几百条轨迹上从零训练，换个桌子颜色或新物体就“不认识”。2023 年 Google DeepMind 提出的 RT-2 开创了 Vision-Language-Action（VLA）范式：把机械臂动作编为 8 个离散符号——**7 维连续控制量（6 维末端增量 + 1 维夹爪开合）各自均匀量化为 256 档，另有 1 个离散终止命令**，其中 PaLI-X 直接使用词表中的整数词元，PaLM-E 则覆写最少使用的 256 个词元。",
                "这一精巧设计让互联网海量图文 VQA 数据与真实机器人操控轨迹得以共享同一套自回归训练目标。在跨越 6,000 次真实机器人评估中，RT-2 在 6 项未见场景的平均成功率达 **62%**（基线 RT-1 为 **32%**），而额外微调的 Chain-of-Thought（CoT）变体更演示了“找临时锤子”选中石头或给“疲惫的人”递能量饮料等语义推理。不过受限于大模型 1–5 Hz 的推理速度与离散量化精度，当前前沿正将 VLA 与高频连续动作头及底层力控安全护栏紧耦合。"
            ],
            "math_key": "rob_rt2_action_tok",
            "turn_changed": "这一阶段解决了什么：打通了互联网多模态大模型语义常识向物理机械臂操控的直接迁移通道。",
            "turn_unsolved": "后续延伸方向：当具备视觉—语言—动作能力的大模型走进家庭与工厂，算力底座如何支撑、真实复杂场景如何客观评测、物理安全与社会治理边界又该由谁守护？这将在最后一颗「底座、评测与社会治理」行星收官。",
            "audit_note": "【史实与边界审计】精确标明 RT-2 6,000 次真机评测（未见平均 62% vs RT-1 32%）、PaLI-X 55B (1–3 Hz) / 5B (~5 Hz) 频率限制及底层物理安全围栏的必要性。",
            "linked_nodes": [
                {"id": "model_rt2_vla_2023", "name": "RT-2 视觉—语言—动作模型 (VLA)"}
            ]
        }
    ]
}


def seed_robotics_planet(db_path: Path):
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
            VALUES ('rel_lit_shakey_macrop', 'sys_shakey_1969', 'lit_fikes_1972_macrop', 'proposed_in', 0)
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
            "UPDATE planets SET story_json = ? WHERE id = 'p8_robotics_embodied'",
            (json.dumps(ROBOTICS_PLANET_STORY, ensure_ascii=False),),
        )

        conn.commit()
        print(f"[OK] 机器人与具身智能行星 (p8_robotics_embodied) 灌库完成，共 {len(TECH_ENTITIES)} 个 V1.0 节点与 {len(RELATIONS)} 条演进关系。")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    seed_robotics_planet(args.db)
