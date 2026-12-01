# 知识库 v114 修订记录（第一步证据校准 + 第二步历史起点与工程主线）

## 一、第一步：六组证据校准与 7 条前沿观测重构

### 1. Meta Andromeda 两代记录
* **原有问题**：2024 年首发与 2026 年工程更新混用同一记录，且 2026 观测条目错误链接至 2024 首发报告 URL。
* **改了什么**：拆分为 `sys_recsys_andromeda_2024`（2024-12 首发：解决生成式广告候选规模与双塔浅层召回瓶颈）与 `sys_recsys_andromeda_2026`（2026-10 更新：聚焦推理内核算子融合与 HBM 内存带宽优化），在 `frontier_updates` 中同步拆分两代观测并修正 2026 链接。
* **依据在哪里**：Meta Engineering 2024-12-02 首发报告与 2026-10 工程更新报告。
* **还有什么待核实**：2026 更新中不同业务线的细分线上转化增益百分比（厂商未全量披露明细）。

### 2. DAgger 模仿学习记录
* **原有问题**：有条件的理论误差界 $O(\epsilon T^2)$ vs $O(\epsilon T)$ 与实测结果未充分隔离，且缺少原论文具体实验任务对照。
* **改了什么**：将有条件理论误差上界明确归入原理部分（注明无悔在线学习与有界单步损失前提）；在实测档案中补入原论文第 5 节的 Super Tux Kart 3D 赛车（图 2，指标为“每圈掉落赛道次数 / Falls per lap”）、Super Mario Bros 与手写识别（OCR）任务；保留网页滑块并显式标注为“教学模拟”。
* **依据在哪里**：Ross, Gordon & Bagnell (2011, AISTATS) 原论文第 2 节定理 2.1 与第 5 节图 2。
* **还有什么待核实**：后续可在图表库中补绘原论文图 2 多轮迭代掉落次数折线对照图。

### 3. 世界模型与控制论文链
* **原有问题**：技术卡将 World Models (2018)、初代 Dreamer (2019/2020) 与 DreamerV3 (2023) 合并概述，未按独立年份、任务和评测指标拆分。
* **改了什么**：拆分为 `model_world_models_2018`（CarRacing-v0 906±21 分）、`algo_dreamer_v1_2019`（DMC 20 项任务 5M 步 823 分）与 `algo_dreamerv3_2023`（8 领域 150+ 任务统一超参及 Minecraft 零示范挖钻石）三个可分别引用的节点，并在专题中明确区分“训练期用想象轨迹更新策略”与“执行期用模型规划（MPC）”及画面逼真度与控制可用性的评测差异。
* **依据在哪里**：Ha & Schmidhuber (2018)、Hafner et al. (ICLR 2020)、Hafner et al. (2023) 三篇原始论文。
* **还有什么待核实**：DreamerV3 在真实物理机器人高频接触控制中的延迟边界。

### 4. Anthropic Dreaming 日期与证据拆分
* **原有问题**：原有观测记录使用无来源依据的 `2026-03-15` 日期，且将产品文档与后台原文回溯纠错实验报告合并为一条。
* **改了什么**：正式废弃无依据的 `2026-03-15` 日期并记录于本修订日志；拆分为 `sys_dreaming_preview_2026_05`（2026-05-06 研究预览，证据类型为产品文档，界定托管智能体开放范围）与 `sys_dreaming_memory_2026`（2026-11-06 工程实验报告，记录后台回查原始会话日志纠正误提取笔记的案例，与网页语言偏好教学模拟分开展示）。
* **依据在哪里**：Claude 2026-05-06 发布日志与 Anthropic 2026-11-06 工程实验报告。
* **还有什么待核实**：跨多领域长程会话中后台回查整理的平均 Token 开销分布。

### 5. Uber Michelangelo 历史版本校准
* **原有问题**：将后续演进或通用讲解中的 Flink、Redis 混入 2017 年首发架构描述中，且未区分架构设计描述与实测延迟指标。
* **改了什么**：退回 2017 年 9 月首发工程原文校准技术栈为 **Kafka + Samza + Cassandra**，特征窗口校准为**过去七天**与**过去一小时**；注明 2017 原文阐述架构与特征一致性，未公布该 ETA 服务端到端 P99 延迟基准。
* **依据在哪里**：Uber Engineering (2017-09) *Meet Michelangelo: Uber's Machine Learning Platform*。
* **还有什么待核实**：后续版本的部署差异和吞吐对比，需要对应版本原文。

### 6. METR 两类研究拆分
* **原有问题**：2026 年前沿观测错误指向 2025 年资深开发者生产力现场实验博客，混淆了两类完全不同的研究问题与评测方法。
* **改了什么**：拆分为 `eval_metr_field_2025`（2025-07-10 资深开源开发者 RCT 现场实验：16 名维护者、246 项真实仓库任务、early-2025 工具，实测耗时 +19%）与 `eval_metr_frontier_2026`（2026-11 前沿模型自主任务时长地平线能力测量更新），并在 `frontier_updates` 中同步拆为两条已核验观测。
* **依据在哪里**：METR 2025-07-10 现场实验报告与 METR 2026-11 能力测量更新。
* **还有什么待核实**：2026 年 11 月更新中不同子任务域（软件工程 vs 安全任务）的细分 50% 成功率时长曲线。

---

## 二、第二步：历史起点、三条占位转正文与工程主线增量

1. **达特茅斯历史专题（`01.03.01`）与总览双日期入口**：在总览页接入**「1955 年研究提案」**和**「1956 年暑期研讨」**两个日期入口，直达 `p1_origins_symbolic` 长文对应段落；补入 `concept_dartmouth_proposal_1955` 与独立归年的 `sys_logic_theorist_1956`（1956-09 原始报告），并与图灵测试、归结原理、感知机建立连线。
2. **三条占位转正文**：补齐 `01.03.03`（`paradigm_shifts_history` 历次范式转移导读）、`02.01`（`fo_logic_formal` 一阶谓词逻辑，以「小林住在巴黎，巴黎位于法国 → 小林住在法国」贯穿）与 `02.05`（`ntp_neurosymbolic` 可微定理证明 NTP，复用同一例子演示规则步与向量相似度步，并支持双向跳转）。
3. **「数据准备 → 集群训练 → 上线运维」主线**：在 `p9_infra_eval_gov` 补入 `data_datacomp_2023`、`sys_distbelief_2012`、`sys_megatron_lm_2019`、`sys_deepseek_v3_pipeline_2024` 节点、组合/演进连线及连续长文专题，并与 `sys_michelangelo_eta_2017` 生产运维闭环衔接。

## 2026-11-23 证据修复

- Dreaming 接入 [5 月发布日志](https://platform.claude.com/docs/en/release-notes/overview#may-6-2026)、[11 月工程报告](https://www.anthropic.com/research/components-of-agent-memory)和[产品文档](https://platform.claude.com/docs/en/managed-agents/dreams)。将《宝可梦》受控实验写入结构化评测，标明周报语言偏好是教学推演。假说日志同步调整了对系统稳定性的判断。
- DAgger 按[原论文 `5.1、图 2](https://proceedings.mlr.press/v15/ross11a/ross11a.pdf)校准赛车实验的轮次和对照，移除错误的飞行避障评测记录。
- Uber Eats 的报告所述平台组件、特征窗口和部署链路已同步到档案、长文、连线与结构化记录。ETA 数字推演使用虚构输入。[Uber 工程原文](https://www.uber.com/us/en/blog/michelangelo-machine-learning-platform/)
- 范式转移、一阶谓词逻辑和可微定理证明补上可点击文献；NTP 的基线和两组结果以[原论文表 1](https://proceedings.neurips.cc/paper_files/paper/2017/file/b2ab001909a8a6f04b51920306046ce5-Paper.pdf)为准。
- Genie 4 使用[10 月 27 日原始发布](https://deepmind.google/blog/genie-4-a-new-generation-of-world-simulation/)。LongMemEval 和 OSWorld 的特定独立复测、步级形式化验证器这三条保留为待核实线索，显示背景资料与证据缺口。

## 复核入口与评测来源修订

- 新增可重放的前沿观测复核文件。记录决定编号、状态变化、理由及时间。普通候选仅能为已复核条目追加来源；被拒绝的观测保留在库中供维护，从读者页面下架。
- [PatchCore 原论文](https://openaccess.thecvf.com/content/CVPR2022/html/Roth_Towards_Total_Recall_in_Industrial_Anomaly_Detection_CVPR_2022_paper.html)表 1、表 2 各入库一条公开数据集评测，删除没有直接依据的工位时延，标明复检示例使用虚构数据。
- [Whisper 会议版](https://proceedings.mlr.press/v202/radford23a/radford23a.pdf)使用表 1 核对跨语料和 Fleurs 英语转写，用 `3.6 独立记录语种识别。
- 将复合趋势评测拆为六条。Stanford AI Index 2025 追踪固定能力水平的历史 API 报价，2026 版追踪芯片累计计算容量。Epoch AI 的训练 FLOP 估计、METR 的现场试验和 IEA 的历史用电估计及基准情景各自链接原文。
