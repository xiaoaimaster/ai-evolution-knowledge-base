# 最末级目录全覆盖核验报告（v114 第三步最终版）

- **活跃目录总数**：123 个（一级 17 个、二级 70 个、三级 36 个）
- **最末级目录（Leaf Domains）总数**：94 个
- **已挂接主归属技术实体的最末级目录数**：**94 / 94（100% 全覆盖，缺口为 0）**
- **数据库统计汇总**：技术实体 151 条 · 独立文献 155 条 · 演化/对照/组合连线 313 条 · 前沿观测 15 条 · 竞争性假说 6 条 · 假说验证日志 6 条

| 目录编号 | 目录名称 | 所属行星 | 主归属技术实体数 | 代表技术档案 |
| :--- | :--- | :--- | :---: | :--- |
| `01.01` | 数学与信息论基础 | `p1_origins_symbolic` | 1 | 信息论与符号计算数学基础 (Shannon 信息熵, 1948) (`theory_info_shannon_1948`) |
| `01.02` | 认知科学与人工智能哲学 | `p1_origins_symbolic` | 1 | 图灵测试与模仿游戏 (`concept_turing_test_1950`) |
| `01.03.01` | 1950s 孕育与达特茅斯提案 | `p1_origins_symbolic` | 1 | 达特茅斯提案与 AI 学科创立 (1955–1956) (`concept_dartmouth_proposal_1955`) |
| `01.03.02` | 两次研究低谷与评估报告 | `p1_origins_symbolic` | 1 | 两次 AI 研究低谷与评估报告 (Lighthill 报告 1973 & 专家系统退潮 1988) (`event_ai_winters_1973_1988`) |
| `01.03.03` | 历次范式转移拐点记录 | `p1_origins_symbolic` | 1 | 历次范式转移拐点 (`paradigm_shifts_history`) |
| `01.04` | 学派演变与机构史 | `p1_origins_symbolic` | 1 | AI 三大学派演变与核心研究机构史（符号 · 连接 · 行为主义） (`theory_three_schools_history`) |
| `02.01` | 逻辑与形式化表示 | `p1_origins_symbolic` | 1 | 一阶谓词逻辑与形式化表示 (`fo_logic_formal`) |
| `02.02.01` | 推理引擎与前向/后向链 | `p1_origins_symbolic` | 1 | MYCIN 与不确定性产生式规则 (`sys_mycin_1976`) |
| `02.02.02` | 生产级规则系统与维护演化 | `p1_origins_symbolic` | 1 | R1 / XCON 生产级专家系统 (`sys_r1_xcon_1982`) |
| `02.03` | 本体论与知识图谱 | `p1_origins_symbolic` | 1 | 语义网与知识图谱 (RDF → Knowledge Graph) (`proto_rdf_kg_2012`) |
| `02.04` | 自动定理证明与符号推理 | `p1_origins_symbolic` | 2 | 逻辑理论机 (Logic Theory Machine, 1956) (`sys_logic_theorist_1956`)；归结原理 (Robinson Resolution) (`algo_resolution_1965`) |
| `02.05` | 神经符号融合 | `p1_origins_symbolic` | 1 | 可微定理证明 NTP (`ntp_neurosymbolic`) |
| `03.01.01` | 盲目搜索 | `p1_origins_symbolic` | 1 | 盲目搜索算法族（BFS · DFS · 迭代加深 IDDFS） (`algo_uninformed_search_bfs_dfs`) |
| `03.01.02` | 启发式搜索 | `p1_origins_symbolic` | 1 | A* 启发式搜索 (`algo_astar_1968`) |
| `03.02` | 对抗与博弈搜索 | `p1_origins_symbolic` | 2 | Minimax 与 Alpha-Beta 剪枝 (`algo_minimax_alphabeta_1958`)；蒙特卡洛树搜索 (MCTS / UCT) (`algo_mcts_uct_2006`) |
| `03.03` | 约束满足与逻辑求解 | `p1_origins_symbolic` | 1 | SAT 求解器 (DPLL → CDCL) (`algo_dpll_cdcl_1999`) |
| `03.04` | 自动规划与调度 | `p1_origins_symbolic` | 1 | STRIPS 自动规划 (`algo_strips_1971`) |
| `03.05` | 进化计算与启发式全局优化 | `p1_origins_symbolic` | 1 | 进化计算与多目标全局优化（遗传算法 GA & NSGA-II） (`algo_nsga2_evolutionary_2002`) |
| `04.01.01` | PAC（可能近似正确）可学习性理论 | `p2_ml_statistical` | 1 | PAC 可学习性理论 (`theory_pac_1984`) |
| `04.01.02` | VC 维、Rademacher 复杂度与泛化界 | `p2_ml_statistical` | 1 | VC 维与结构风险最小化 (`theory_vc_1971`) |
| `04.01.03` | 偏差-方差权衡、经验/结构风险最小化与正则化 | `p2_ml_statistical` | 1 | 偏差—方差权衡、风险最小化与正则化（L1 / L2 / 验证集） (`theory_bias_variance_reg`) |
| `04.02` | 线性模型与核方法 | `p2_ml_statistical` | 1 | 支持向量机 (SVM) 与核技巧 (`algo_svm_1995`) |
| `04.03.01` | 单树分裂准则 | `p2_ml_statistical` | 1 | CART 决策树 (`algo_cart_1984`) |
| `04.03.02` | Bagging 与随机森林 | `p2_ml_statistical` | 1 | 随机森林 (`algo_random_forest_2001`) |
| `04.03.03` | Boosting 演化与工程实现 | `p2_ml_statistical` | 3 | 梯度提升决策树 (GBDT) (`algo_gbdt_2001`)；XGBoost (`sys_xgboost_2016`)；LightGBM (`sys_lightgbm_2017`) |
| `04.04` | 概率图与贝叶斯学习 | `p2_ml_statistical` | 2 | 隐马尔可夫模型 (HMM) (`algo_hmm_1989`)；条件随机场 (CRF) (`algo_crf_2001`) |
| `04.05` | 无监督、降维与度量学习 | `p2_ml_statistical` | 1 | t-SNE 流形降维 (`algo_tsne_2008`) |
| `04.06` | 强化学习 | `p2_ml_statistical` | 2 | Q-Learning (`algo_qlearning_1992`)；近端策略优化 (PPO) (`algo_ppo_2017`) |
| `04.07` | 因果学习、迁移学习与在线学习 | `p2_ml_statistical` | 1 | 结构因果模型 (SCM) 与 do-算子 (`theory_scm_2000`) |
| `05.01` | 优化基础与正则化机制 | `p3_dl_arch` | 4 | 感知机与纠错权重学习律 (Perceptron) (`algo_perceptron_1958`)；反向传播与链式法则 (Backpropagation) (`algo_backprop_1986`)；批归一化 (Batch Normalization) (`algo_batchnorm_2015`)；Adam 自适应优化器 (`algo_adam_2014`) |
| `05.02` | 空间与局部归纳偏置架构 | `p3_dl_arch` | 2 | 卷积神经网络 (CNN / LeNet-5) (`arch_cnn_lenet_1998`)；残差网络 (ResNet) (`arch_resnet_2015`) |
| `05.03.01` | RNN 循环隐藏状态与长程依赖/梯度消失困境 | `p3_dl_arch` | 1 | 循环神经网络与 BPTT (Elman RNN) (`arch_rnn_bptt_1990`) |
| `05.03.02` | 门控记忆网络 | `p3_dl_arch` | 1 | 长短期记忆网络 (LSTM) (`arch_lstm_1997`) |
| `05.03.03` | 编解码（Seq2Seq）定长向量瓶颈与 Bahdanau 软对齐 | `p3_dl_arch` | 1 | Seq2Seq 编解码与 Bahdanau 软对齐 (`arch_seq2seq_bahdanau_2014`) |
| `05.03.04` | 状态空间模型与线性注意力 | `p3_dl_arch` | 1 | 选择性状态空间模型 (Mamba / SSM) (`arch_mamba_ssm_2023`) |
| `05.04` | 注意力机制与 Transformer 架构 | `p3_dl_arch` | 3 | Transformer 与缩放点积注意力 (`arch_transformer_2017`)；多头潜在注意力 (MLA) 与原生稀疏注意力 (NSA) (`arch_mla_nsa_2024`)；NSA 原生可训练硬件对齐稀疏注意力 (2025) (`arch_nsa_2025`) |
| `05.05` | 生成模型机理 | `p3_dl_arch` | 4 | 变分自编码器 (VAE) (`algo_vae_2013`)；生成对抗网络 (GAN) (`algo_gan_2014`)；去噪扩散概率模型 (DDPM) (`algo_ddpm_2020`)；流匹配与整流流 (Flow Matching / Rectified Flow) (`algo_flow_matching_2023`) |
| `05.06.01` | 自监督预训练（掩码预测 MLM vs 自回归 CLM）与 Scaling Laws | `p3_dl_arch` | 1 | 自监督预训练与 Scaling Laws (`paradigm_scaling_pretrain_2020`) |
| `05.06.02` | 指令微调 | `p3_dl_arch` | 1 | 指令微调 (SFT / InstructGPT) (`paradigm_sft_instruct_2022`) |
| `05.06.03` | 偏好对齐 | `p3_dl_arch` | 1 | 偏好对齐 (RLHF / DPO) (`paradigm_rlhf_dpo_2023`) |
| `05.06.04` | 推理时计算与测试时扩展 | `p3_dl_arch` | 1 | 推理时计算扩展 (Test-Time Compute) (`paradigm_test_time_compute_2024`) |
| `05.07` | 模型压缩与轻量化 | `p3_dl_arch` | 1 | 低秩适配与权重量化 (LoRA & Quantization) (`algo_lora_quant_2021`) |
| `06.01` | 语言表示演进 | `p4_language_llm` | 2 | Word2Vec 与分布式词向量 (`algo_word2vec_2013`)；子词切分与 BPE 分词器 (`algo_bpe_tokenizer_2016`) |
| `06.02` | 机器翻译演进脉络 | `p4_language_llm` | 1 | 短语式统计机器翻译 (Phrase-Based SMT) (`algo_smt_phrase_2003`) |
| `06.03` | 经典语言理解与信息抽取 | `p4_language_llm` | 1 | BERT 与双向掩码预训练 (MLM) (`model_bert_2018`) |
| `06.04` | 大语言模型 | `p4_language_llm` | 5 | GPT 系列与自回归上下文学习 (CLM / ICL) (`model_gpt3_2020`)；LLaMA 与开放权重现代解码器 (`model_llama_2023`)；稀疏混合专家模型 (Sparse MoE / Mixtral) (`model_moe_mixtral_2024`)；RLVR 与可验证奖励推理范式 (o1 / DeepSeek-R1 / GRPO) (`paradigm_rlvr_reasoning_2024`)；DeepSeek-R1 开源可验证奖励推理模型 (2025) (`model_deepseek_r1_2025`) |
| `06.05` | 自然语言推理任务与提示策略 | `p4_language_llm` | 1 | 思维链提示与多步推理 (Chain-of-Thought) (`paradigm_cot_prompt_2022`) |
| `06.06` | 代码智能与程序合成 | `p4_language_llm` | 1 | 代码大模型与程序合成 (Codex / HumanEval) (`model_codex_2021`) |
| `07.01` | 传统手工特征与底层视觉 | `p5_vision_audio` | 2 | SIFT 尺度不变特征变换 (Scale-Invariant Feature Transform) (`algo_sift_2004`)；HOG 方向梯度直方图 (Histogram of Oriented Gradients) (`algo_hog_2005`) |
| `07.02` | 图像识别与检测分割 | `p5_vision_audio` | 6 | AlexNet 与深度卷积视觉革命 (`model_alexnet_2012`)；Faster R-CNN 与两阶段区域提议检测 (`model_faster_rcnn_2015`)；U-Net 编解码跳跃连接与像素级分割 (`model_unet_2015`)；YOLO 单阶段实时目标检测 (`model_yolo_2016`)；Vision Transformer (ViT) 与视觉注意力统一 (`model_vit_2020`)；工业视觉表面缺陷检测与产线复检闭环（MVTec AD 与精密制造质检） (`app_industrial_vision_mvtec_2021`) |
| `07.03` | 三维视觉与空间重建 | `p5_vision_audio` | 2 | NeRF 神经辐射场与可微体渲染 (`model_nerf_2020`)；3D Gaussian Splatting 与实时辐射场光栅化 (`model_3dgs_2023`) |
| `07.04` | 视频理解与视觉生成 | `p5_vision_audio` | 1 | Latent Diffusion / Stable Diffusion 潜空间扩散生成 (`model_ldm_sd_2022`) |
| `08.01` | 自动语音识别 ASR | `p5_vision_audio` | 1 | Whisper 大规模弱监督零样本语音识别 (`model_whisper_2022`) |
| `08.02` | 语音合成与克隆 TTS | `p5_vision_audio` | 1 | Tacotron 2 与神经端到端语音合成 (`model_tacotron2_2018`) |
| `08.03` | 音频理解、分离与音乐生成 | `p5_vision_audio` | 2 | EnCodec 神经音频压缩与离散音频 Token 化 (`model_encodec_2022`)；端到端实时语音交互架构（GPT-4o Realtime / Moshi, 2024） (`sys_realtime_voice_2024`) |
| `09.01` | 跨模态表示与对齐 | `p6_multimodal_world` | 1 | CLIP 对比语言-图像预训练 (Contrastive Language-Image Pre-training) (`model_clip_2021`) |
| `09.02` | 视觉语言模型 VLM | `p6_multimodal_world` | 2 | BLIP-2 与 Q-Former 轻量跨模态桥接 (`model_blip2_2023`)；LLaVA 与视觉指令微调 (Visual Instruction Tuning) (`model_llava_2023`) |
| `09.03` | 全模态原生交互与世界模型初探 | `p6_multimodal_world` | 3 | DiT 扩散变换器与时空世界模型底座 (`model_dit_2022`)；原生统一多模态架构 (Native Omni / 早期融合) (`model_native_omni_2024`)；时空视频世界模型 (Video World Models) (`model_video_world_2024`) |
| `10.01` | 传统检索与排序系统 | `p7_agent_rag` | 3 | Okapi BM25 概率词法检索 (`algo_bm25_1994`)；Meta Andromeda 个性化检索引擎 (2024 首发) (`sys_recsys_andromeda_2024`)；Meta Andromeda 算子融合与吞吐升级 (2026 更新) (`sys_recsys_andromeda_2026`) |
| `10.02` | 向量检索与混合索引 | `p7_agent_rag` | 1 | HNSW 分层可导航小世界图向量索引 (`algo_hnsw_2018`) |
| `10.03.01` | 文档解析、分块策略（Chunking）与元数据过滤 | `p7_agent_rag` | 1 | RAG 文档解析、语义分块（Chunking）与元数据过滤工程 (`sys_rag_chunking_filtering`) |
| `10.03.02` | GraphRAG 与结构化知识库检索 | `p7_agent_rag` | 1 | 图结构增强检索 (GraphRAG) (`algo_graphrag_2024`) |
| `10.03.03` | 检索幻觉抑制与引文溯源 | `p7_agent_rag` | 1 | 检索幻觉抑制、证据不足拒答与带引文生成（ALCE 基准, 2023） (`eval_alce_citation_rag_2023`) |
| `11.01` | Agent 核心推理与规划范式 | `p7_agent_rag` | 3 | ReAct 推理与行动交错范式 (Reason + Act) (`paradigm_react_2022`)；端到端 GUI 交互智能体 (Computer-Use) (`agent_computer_use_2024`)；UI-TARS 原生端到端 GUI 智能体模型 (2025) (`agent_uitars_2025`) |
| `11.02.01` | 上下文工程 | `p7_agent_rag` | 1 | 智能体上下文工程（Context Engineering：写入、筛选、压缩与隔离） (`arch_context_engineering_2025`) |
| `11.02.02` | 沙盒执行隔离、权限分级与确认门控 | `p7_agent_rag` | 1 | 沙盒执行隔离、权限分级与人类确认门控（Approval Gates） (`sys_agent_sandbox_permissions`) |
| `11.02.03` | 错误重试、超时回退与护栏控制 | `p7_agent_rag` | 1 | 智能体错误重试、超时回退与护栏控制（Failure → Recovery → Retest） (`sys_agent_recovery_guardrails`) |
| `11.03.01` | Function Calling 与结构化工具编排 | `p7_agent_rag` | 1 | Function Calling 与 JSON Schema 结构化工具编排（2023） (`proto_function_calling_2023`) |
| `11.03.02` | MCP（Model Context Protocol）标准协议与生态 | `p7_agent_rag` | 1 | MCP 模型上下文协议 (Model Context Protocol) (`proto_mcp_2024`) |
| `11.03.03` | Agent Skills 模块化能力封装与按需加载 | `p7_agent_rag` | 1 | Agent Skills 模块化能力封装与渐进式按需加载（2025–2026） (`arch_agent_skills_2025`) |
| `11.04.01` | 短期工作记忆与状态追踪 | `p7_agent_rag` | 1 | 智能体短期工作记忆与结构化状态追踪（Thread / Turn / Scratchpad） (`arch_short_term_working_memory`) |
| `11.04.02` | 跨会话长期记忆 | `p7_agent_rag` | 1 | 跨会话长期记忆存储、时间感知检索与后台整合架构 (`sys_cross_session_memory_arch`) |
| `11.04.03` | 记忆整理、反思与纠错机制 | `p7_agent_rag` | 3 | Sleep-time Compute 交互间离线上下文预计算 (`algo_sleeptime_compute_2025`)；Anthropic Dreaming 后台记忆整理与原文纠错 (2026-11 工程实验) (`sys_dreaming_memory_2026`)；Anthropic Dreams 自动记忆整理 (2026-05 研究预览) (`sys_dreaming_preview_2026_05`) |
| `11.05` | 多智能体协作与调度 | `p7_agent_rag` | 1 | 多智能体协作与编排 (Orchestrator-Worker) (`arch_multi_agent_2024`) |
| `12.01` | 经典机器人系统与规划 | `p8_robotics_embodied` | 2 | Shakey 的感知—规划—执行闭环 (Sense–Plan–Act & PLANEX) (`sys_shakey_1969`)；包容架构 (Subsumption Architecture) (`arch_subsumption_1986`) |
| `12.02` | 感知、定位与导航 | `p8_robotics_embodied` | 1 | 同时定位与建图 (SLAM) (`algo_slam_2006`) |
| `12.03` | 具身学习与操控 | `p8_robotics_embodied` | 9 | 模仿学习：从行为克隆 (BC) 到 DAgger 聚合纠偏 (`algo_imitation_dagger_2011`)；World Models 潜空间梦境控制 (2018) (`model_world_models_2018`)；Dreamer v1 潜空间价值梯度策略学习 (2019) (`algo_dreamer_v1_2019`)；世界模型与潜空间控制：从想象推演到动作规划 (`algo_world_model_control_2020`)；RT-2 视觉—语言—动作模型 (VLA) (`model_rt2_vla_2023`)；DreamerV3 跨领域通用世界模型 (2023) (`algo_dreamerv3_2023`)；端到端通用视觉-语言-动作模型 (OpenVLA / π₀) (`model_vla_generalist_2024`)；具名具身智能产线试点：BMW 斯帕坦堡工厂 Figure 02 测试（2024） (`app_bmw_figure_humanoid_pilot_2024`)；π₀.₅ 开放世界跨环境泛化 VLA 模型 (`model_pi05_vla_2025`) |
| `13.01` | 里程碑训练数据集 | `p9_infra_eval_gov` | 1 | ImageNet 大规模层级图像库 (`data_imagenet_2009`) |
| `13.02` | 数据采集、清洗与配比工程 | `p9_infra_eval_gov` | 1 | DataComp 可控数据筛选与配比基准 (2023) (`data_datacomp_2023`) |
| `13.03` | 人工标注与合成数据 | `p9_infra_eval_gov` | 1 | 合成数据闭环与模型坍塌边界 (Synthetic Data & Model Collapse) (`paradigm_synthetic_collapse_2024`) |
| `14.01` | AI 硬件与算力拐点 | `p9_infra_eval_gov` | 1 | AI 硬件与算力拐点（GPU 张量核 · TPU 脉动阵列 · HBM 互联） (`hw_ai_compute_inflections`) |
| `14.02` | 深度学习框架与分布式训练 | `p9_infra_eval_gov` | 4 | DistBelief 参数服务器与大规模分布式训练 (2012) (`sys_distbelief_2012`)；Megatron-LM 三维并行训练架构 (DP / TP / PP) (`sys_megatron_lm_2019`)；FlashAttention IO 感知精确注意力 (`sys_flashattention_2022`)；DeepSeek-V3 全栈工程主线：数据、集群训练与两阶段部署 (2024) (`sys_deepseek_v3_pipeline_2024`) |
| `14.03` | 高性能推理与服务优化 | `p9_infra_eval_gov` | 2 | 分页注意力与高吞吐推理引擎 (PagedAttention / vLLM) (`sys_paged_attention_vllm_2023`)；投机采样 (Speculative Decoding) (`algo_speculative_decoding_2023`) |
| `14.04` | 算力经济学与能源约束 | `p9_infra_eval_gov` | 1 | 算力经济学、训练成本扩展与数据中心能源约束（Epoch AI & IEA） (`econ_compute_energy_iea`) |
| `15.01.01` | 静态知识与理解基准 | `p9_infra_eval_gov` | 1 | 静态知识与理解基准（GLUE / MMLU / Stanford HELM） (`eval_static_benchmarks_helm`) |
| `15.01.02` | 真实环境与长程 Agent 评测 | `p9_infra_eval_gov` | 2 | OSWorld 真实桌面环境智能体评测 (`eval_osworld_2024`)；LongMemEval 长程跨会话记忆五维评测基准 (`eval_longmemeval_2025`) |
| `15.01.03` | 现场生产力对照试验（如 METR 开发者耗时实测）与数据污染审计 | `p9_infra_eval_gov` | 3 | 2025—2026 前沿 AI 算力、推理成本与真实生产力实证指标 (`eval_ai_trends_2025_2026`)；METR 开发者生产力随机对照现场实验 (2025) (`eval_metr_field_2025`)；METR 前沿模型自主能力与任务时长测量 (2026) (`eval_metr_frontier_2026`) |
| `15.02` | 可解释性与机制可解释性 | `p9_infra_eval_gov` | 1 | 稀疏自编码器机制可解释性 (SAE) (`interp_sae_2023`) |
| `15.03` | 鲁棒性、幻觉抑制与对抗防御 | `p9_infra_eval_gov` | 1 | 模型鲁棒性、幻觉抑制与提示注入/对抗防御 (`sec_robustness_hallucination_defense`) |
| `16.01` | 伦理准则与社会经济影响 | `p9_infra_eval_gov` | 1 | AI 伦理准则、算法偏见审计与劳动力社会经济影响实证 (`gov_ethics_socioeconomic_impact`) |
| `16.02` | 产业标准与制度治理 | `p9_infra_eval_gov` | 1 | NIST AI 风险管理框架 (AI RMF 1.0) (`gov_nist_rmf_2023`) |
| `16.03` | 人机协同与信任机制 | `p9_infra_eval_gov` | 1 | 人机协同界面规范、校准信任与人类接管机制（Human-in-the-Loop） (`hci_human_ai_collaboration`) |
| `17.01` | AI for Science | `p9_infra_eval_gov` | 1 | AlphaFold 2 蛋白质结构预测 (AI for Science) (`app_alphafold2_2021`) |
| `17.02` | 产业落地与部署维护案例 | `p9_infra_eval_gov` | 1 | 端到端机器学习平台与 Uber Eats 送达时间预测 (`sys_michelangelo_eta_2017`) |
