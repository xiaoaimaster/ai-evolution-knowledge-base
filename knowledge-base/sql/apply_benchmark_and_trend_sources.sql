-- 同步档案、长文与结构化证据。前沿快照在 SQL 阶段之后导入。

BEGIN IMMEDIATE;

-- 限定校准：工业视觉基准、Whisper 分任务评测和趋势指标逐项溯源。

-- PatchCore：方法结果引用原论文；MVTec AD 数据集引文继续作为材料出处。

UPDATE entities
SET source_url = 'https://www.mvtec.com/research-teaching/datasets/mvtec-ad'
WHERE id = 'lit_bergmann_2019_mvtec';

INSERT INTO entities (id, entity_type, name, primary_domain_code, year_start, display_date, source_url, citation_text)
VALUES ('lit_roth_2022_patchcore', 'literature', 'Roth et al. (CVPR 2022) Towards Total Recall in Industrial Anomaly Detection', '07.02', 2022, '2022-06', 'https://openaccess.thecvf.com/content/CVPR2022/html/Roth_Towards_Total_Recall_in_Industrial_Anomaly_Detection_CVPR_2022_paper.html', '§4.2 表 1（图像级）和表 2（像素级）；耗时的独立口径见 §4.3。');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_app_industrial_vision_mvtec_2021_lit_roth_2022_patchcore', 'app_industrial_vision_mvtec_2021', 'lit_roth_2022_patchcore', 'proposed_in');

UPDATE entities
SET name = '工业视觉表面缺陷检测：MVTec AD 基准与 PatchCore',
    maturity_stage = 'experimental',
    display_date = '2019–2022',
    core_mechanism = 'MVTec AD 把缺陷样本不足的问题做成可复现的公开评测：训练集只提供良品，测试集包含良品和带像素标注的缺陷图像。PatchCore 从预训练视觉网络提取局部特征，抽样保留代表性的正常特征作为记忆库。新图像中的局部区域若与正常特征距离大，就得到较高异常分；将分数放回图像位置可形成异常热图。',
    known_bottlenecks = '迁移到具体工位时，需要用本地样本验证材质、照明、视角或批次变化对分数的影响。生产验收关注实际漏检、误剔、复检负担与端到端节拍。'
WHERE id = 'app_industrial_vision_mvtec_2021';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.what_it_is', '以公开的 MVTec AD 数据集和 PatchCore 论文为例，介绍如何用正常品图像学习工业缺陷检测。',
    '$.what_it_does', '给未见图像做异常评分，并用异常热图指出可疑位置。图像级和像素级指标分别评价这两个任务。',
    '$.block2.core_question', '为什么一个模型可以在公开缺陷基准上很准，部署前还要用目标工位的数据重新试阈值？',
    '$.block2.symbol_table', json('[["公开基准（MVTec AD）","15 类物体与纹理，训练集为无缺陷图像，测试集另含有缺陷图像","用统一数据拆分比较方法"],["正常特征记忆库","PatchCore 从正常图像提取局部特征并保留有代表性的子集","用与近邻的距离判断区域是否异常"],["分流阈值（教学）","分数低于下阈值放行，高于上阈值拦截，中间复检","观察漏检、误剔与人工工作量怎样随阈值变化"]]'),
    '$.block2.worked_problem', json('{"problem_title":"教学推演：用 100 件虚构样品理解质检阈值","given_data":["检验员事后确认这批样品有 95 件正常、5 件缺陷。假设分数高于上阈值的有 3 件缺陷和 1 件正常，落在灰区的有 2 件缺陷和 7 件正常，其他样品都低于下阈值。"],"steps":["若只拦截高分样品，会拦下 3 件缺陷和 1 件正常品，2 件缺陷随其余样品放行。","若增设灰区复检，需额外检查 9 件。在示意假设中，复检员正确认出其中 2 件缺陷并放行 7 件正常品。"],"verification":["这个例子的数量和复检准确度是教学设定。真实工位上应另测误剔、漏检和复检耗时。公开基准实测见下一栏。"]}'),
    '$.block3.boundary.theory_scope', '图像级 AUROC 衡量缺陷图像在评分排序中和正常图像的区分度。像素级 AUROC 衡量异常分对缺陷像素与正常像素的区分度。',
    '$.block3.boundary.engineering_rule', '生产阈值需要结合本地缺陷样本、漏检代价和复检能力。对比延迟时还要记下成像、数据传输、模型和复检是否计入。',
    '$.block3.boundary.measured_bound', 'PatchCore 公开实验采用 MVTec AD。表 1、表 2 中的 PatchCore−25% 分别达到图像级 AUROC 99.1% 与像素级 AUROC 98.1%。当前档案的产线分流使用教学示例。',
    '$.block3.evidence_audits', json('[]'),
    '$.block3.show_structured_evidence', json('true'))
WHERE id = 'app_industrial_vision_mvtec_2021';

UPDATE evidence_benchmarks
SET literature_id = 'lit_roth_2022_patchcore',
    dataset_or_env = 'MVTec AD 15 类物体与纹理，公开数据集（论文表 1）',
    metric_name = '图像级异常检测 AUROC（%）',
    baseline_label = 'PaDiM*（论文表 1 的特定主干配置）',
    baseline_value = '97.9%',
    reported_value = 'PatchCore−25%：99.1%',
    compute_budget = '正常图像训练；25% 正常特征子集',
    scope_type = 'benchmark',
    uncertainty_note = '用于对照公开基准的图像排序表现。产线工作阈值与现场节拍需要另测。'
WHERE id = 86 AND entity_id = 'app_industrial_vision_mvtec_2021';

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('app_industrial_vision_mvtec_2021', 'lit_roth_2022_patchcore', 'MVTec AD 公开数据集的像素标注（论文表 2）', '像素级异常定位 AUROC（%）', 'PaDiM', '97.5%', 'PatchCore−25%：98.1%', '正常图像训练；25% 正常特征子集', 'benchmark', '以像素为评价单位。像素 AUROC 与图像 AUROC 属于不同任务。');

-- Whisper：使用 ICML 会议版的表 1 和 §3.6，转写与语种识别分行。

UPDATE entities
SET source_url = 'https://proceedings.mlr.press/v202/radford23a/radford23a.pdf',
    display_date = '2023-07',
    citation_text = 'Radford et al. (ICML 2023), PMLR 202:28492–28518. 会议版 §3.3 表 1、§3.6；预印本 arXiv:2212.04356。'
WHERE id = 'lit_radford_2022_whisper';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.block2.core_question', '如何把同一段音频输入编码器，再通过任务标记选择输出转写文字、英文翻译或语种标签？',
    '$.block2.worked_problem.steps[2]', '第三步（核对转写结果）：ICML 版表 1 中，Whisper Large-v2 在 Fleurs 英语转写的词错误率为 4.4%，同一表的无语言模型 wav2vec 2.0 Large 为 14.6%。',
    '$.block3.boundary.measured_bound', '转写以词错误率衡量，猜测语种以分类准确率衡量。会议版表 1 列出跨语料的英语转写结果，§3.6 给出 Fleurs 的语种识别结果。',
    '$.block3.evidence_audits', json('[]'),
    '$.block3.show_structured_evidence', json('true'))
WHERE id = 'model_whisper_2022';

UPDATE evidence_benchmarks
SET literature_id = 'lit_radford_2022_whisper',
    dataset_or_env = '零样本英语转写，ICML 2023 表 1 所列语料',
    metric_name = '平均词错误率（WER）与相对降幅',
    baseline_label = 'wav2vec 2.0 Large，LibriSpeech 监督微调、无语言模型',
    baseline_value = '表中平均 WER 29.3%；LibriSpeech Clean 2.7%',
    reported_value = 'Whisper Large-v2 平均 WER 12.8%，表中报告的平均相对错误降幅为 55.2%',
    compute_budget = '论文用同一文本规范化方法计算 WER',
    scope_type = 'benchmark',
    uncertainty_note = '两个模型在 LibriSpeech Clean 的 WER 均为 2.7%。平均相对降幅按原表列示。'
WHERE id = 32 AND entity_id = 'model_whisper_2022';

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('model_whisper_2022', 'lit_radford_2022_whisper', 'Fleurs 英语子集，ICML 2023 表 1', '英语转写词错误率（WER，越低越好）', 'wav2vec 2.0 Large（无语言模型）', '14.6%', 'Whisper Large-v2：4.4% WER', '零样本英语转写；文本规范化后计分', 'benchmark', '只比较该英语子集；多语种语种识别另行记录。');

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('model_whisper_2022', 'lit_radford_2022_whisper', 'Fleurs 语种识别，ICML 2023 §3.6', '语种分类准确率（%）', NULL, NULL, '全部 102 种语言上为 64.5%；仅看训练数据与 Fleurs 重叠的 82 种语言时，最佳 Whisper 模型为 80.3%。', '零样本语种分类；论文分别报告全量与重叠子集', 'benchmark', '筛掉 20 种训练中未见语言会改变评测范围。比较外部模型时应匹配语言集合。');

-- 四机构趋势：每条指标独立绑定报告、测量口径与统计时点。

INSERT INTO entities (id, entity_type, name, primary_domain_code, year_start, display_date, source_url, citation_text)
VALUES ('lit_stanford_ai_index_2025_rd', 'literature', 'Stanford AI Index Report 2025 · Research and Development', '15.01.03', 2025, '2025-04', 'https://hai.stanford.edu/ai-index/2025-ai-index-report/research-and-development', '第 1 章，第 6 条摘要：按 MMLU 能力阈值对照推理价格。');

INSERT INTO entities (id, entity_type, name, primary_domain_code, year_start, display_date, source_url, citation_text)
VALUES ('lit_stanford_ai_index_2026_rd', 'literature', 'Stanford AI Index Report 2026 · Research and Development', '15.01.03', 2026, '2026-04', 'https://hai.stanford.edu/assets/files/ai_index_report_2026_chapter_1_research_development.pdf#page=19', '第 1.2 节，图 1.2.3、脚注 12。全球计算容量样本基于 Epoch AI 的主要芯片设计商估计。');

INSERT INTO entities (id, entity_type, name, primary_domain_code, year_start, display_date, source_url, citation_text)
VALUES ('lit_epoch_frontier_training_compute_2024', 'literature', 'Sevilla & Roldán (Epoch AI, 2024) Training compute of frontier AI models grows by 4–5x per year', '15.01.03', 2024, '2024-05-28', 'https://epoch.ai/publications/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year', '固定日期分析：不同前沿模型样本的 FLOP 拟合与敏感性。');

UPDATE entities
SET source_url = 'https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai',
    display_date = '2025-04-10',
    citation_text = 'IEA (2025) Energy and AI, Chapter 3: Energy demand from AI，2025-04-10。'
WHERE id = 'lit_iea_2025_energy_ai';

UPDATE entity_relations
SET target_id = 'lit_metr_field_2025'
WHERE id = 'rel_lit_eval_ai_trends_2025_2026' AND source_id = 'eval_ai_trends_2025_2026';

UPDATE entities
SET name = 'METR (2025-07-10) Early-2025 AI developer productivity study（旧引用 ID）'
WHERE id = 'lit_eval_ai_trends_2025_2026';

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_eval_ai_trends_2025_2026_lit_stanford_ai_index_2025_rd', 'eval_ai_trends_2025_2026', 'lit_stanford_ai_index_2025_rd', 'proposed_in');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_eval_ai_trends_2025_2026_lit_stanford_ai_index_2026_rd', 'eval_ai_trends_2025_2026', 'lit_stanford_ai_index_2026_rd', 'proposed_in');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_eval_ai_trends_2025_2026_lit_epoch_frontier_training_compute_2024', 'eval_ai_trends_2025_2026', 'lit_epoch_frontier_training_compute_2024', 'proposed_in');

INSERT INTO entity_relations (id, source_id, target_id, relation_type)
VALUES ('rel_evidence_eval_ai_trends_2025_2026_lit_iea_2025_energy_ai', 'eval_ai_trends_2025_2026', 'lit_iea_2025_energy_ai', 'proposed_in');

UPDATE evidence_benchmarks
SET literature_id = 'lit_metr_field_2025',
    dataset_or_env = '2025 年初，16 位资深开源开发者在熟悉仓库处理 246 个任务',
    metric_name = '现场随机对照实测 · 实现耗时（相对差）',
    baseline_label = '随机分配为禁止生成式 AI 的任务',
    baseline_value = '无 AI 条件作为参照',
    reported_value = '允许使用 AI 的任务耗时增加 19%',
    compute_budget = '主要使用 Cursor Pro 与 Claude 3.5／3.7 Sonnet；任务随机分配',
    scope_type = 'field_study',
    uncertainty_note = '2025-07-10 发布。结果对应当时工具与所招募的开发者，不能直接外推到其他项目、角色或工具。'
WHERE id = 74 AND entity_id = 'eval_ai_trends_2025_2026';

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('eval_ai_trends_2025_2026', 'lit_stanford_ai_index_2025_rd', '2022-11 至 2024-10，达到 MMLU 64.8 水平的模型 API', '历史报价对照 · 美元／百万词元', '2022-11 报告所列起点', '20.00 美元／百万词元', '2024-10：0.07 美元／百万词元，报告概括为下降超过 280 倍', '按单一 MMLU 能力阈值核对报告所列 API 报价', 'field_study', '2025 年 4 月版。匹配的是 MMLU 水平；特定模型和能力阈值有其适用边界。');

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('eval_ai_trends_2025_2026', 'lit_stanford_ai_index_2026_rd', '2022Q1—2025Q4，报告纳入的主要 AI 芯片设计商', '基于公开资料估算 · 累计 AI 计算容量（H100e）', '图 1.2.3 的 2022—2025 序列', NULL, '2025Q4 约 1,707 万 H100 等效单位；报告估计自 2022 年以来年均约 3.3 倍。', '按芯片性能折算，基于收入、企业披露与分析师估算', 'field_study', '2026 年 4 月报告图 1.2.3。厂商覆盖起始时间不同。2025 年版价格记录与这项容量估算分别阅读。');

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('eval_ai_trends_2025_2026', 'lit_epoch_frontier_training_compute_2024', '2010—2024 年 5 月，Epoch AI 库中纳入的代表性与前沿模型训练', '历史样本拟合 · 训练 FLOP 年增长倍数', '分组估计与时间窗敏感性', NULL, '原分析综合概括约 4–5 倍／年；自 2018 年以来的一组前沿样本更接近 4 倍／年。', '从模型资料估算训练 FLOP，并按样本和起点拟合趋势', 'field_study', '2024-05-28 发布，数值适用于历史样本。取样或改变起点会影响估计。');

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('eval_ai_trends_2025_2026', 'lit_iea_2025_energy_ai', '2024 年，全球数据中心设施用电', '统计建模估算 · 年用电量（TWh）', NULL, NULL, '约 415 TWh，占当年全球用电约 1.5%。', 'IEA 的全球与地区数据、行业资料与模型', 'field_study', '2025-04-10 发布。范围包含服务器、冷却及其他数据中心用电。');

INSERT INTO evidence_benchmarks (entity_id, literature_id, dataset_or_env, metric_name, baseline_label, baseline_value, reported_value, compute_budget, scope_type, uncertainty_note)
VALUES ('eval_ai_trends_2025_2026', 'lit_iea_2025_energy_ai', '2030 年，全球数据中心基准情景', '情景预测 · 年用电量（TWh）', 'IEA 对 2024 年的基线估计', '约 415 TWh', '2030 年约 945 TWh（基准情景）。', '对服务器出货、采用与能效等输入做情景建模', 'simulation', '2025-04-10 发布。数值随采用、能效与电网约束假设变化，报告同时给出敏感性情景。');

UPDATE entities
SET core_mechanism = '四套来源分别追踪不同问题。Stanford AI Index 2025 记录达到指定能力阈值的 API 报价，2026 版记录主要芯片设计商的累计计算容量。Epoch AI 从公开模型样本拟合训练 FLOP 的历史增长，METR 在真实仓库做随机对照实验，IEA 分别给出 2024 全球数据中心用电估算和 2030 基准情景。每条证据附统计窗口、方法、发布日期及可点击的报告。',
    known_bottlenecks = '报价、单次训练 FLOP、累计芯片算力、开发耗时和设施用电回答不同问题。跨时段比较应先核对技术阈值、样本和统计方法。'
WHERE id = 'eval_ai_trends_2025_2026';

UPDATE entities
SET worked_example_json = json_set(worked_example_json,
    '$.what_it_is', '将 Stanford AI Index、Epoch AI、METR 和 IEA 的原始指标并列阅读的证据档案。',
    '$.what_it_does', '把每条数字与其来源、统计期、样本、方法和适用范围绑定。',
    '$.block2.core_question', '推理报价、芯片累计容量、单次训练 FLOP、现场开发耗时和数据中心用电分别说明什么？',
    '$.block2.formula_groups[0].note', '可把一次开发任务的净耗时理解为实施、交互等待、审查与返工等时间之和。METR 随机对照测的是总实现时间，具体环节的贡献需看该报告的因素分析。',
    '$.block2.symbol_table', json('[["Stanford AI Index 2025","MMLU 64.8 能力阈值，美元／百万词元","历史市场报价，统计期至 2024-10"],["Stanford AI Index 2026","主要芯片设计商累计容量，H100 等效单位","由公开资料推算，图 1.2.3 统计至 2025Q4"],["Epoch AI","公开模型样本的训练 FLOP","历史拟合速度随样本和起点改变"],["METR","同类真实仓库任务在允许／禁止 AI 条件下的实现时间","早期 2025 年工具现场随机对照"],["IEA","全球数据中心年用电（TWh）","2024 年历史估计与 2030 年情景预测分别入库"]]'),
    '$.block2.worked_problem', json('{"problem_title":"读数练习：一个价格数字和一个容量数字能否拼成时间序列？","given_data":["Stanford AI Index 2025 追踪达到 MMLU 64.8 的报价，表述为每百万词元的美元价格。","Stanford AI Index 2026 研发篇图 1.2.3 以 H100 等效单位汇总主要厂商计算容量。"],"steps":["先对齐指标单位：前者是 API 价格，后者是累计硬件容量估计；应各自与同口径的历史数据比较。","再对齐统计期：2025 报告的报价终点是 2024 年 10 月，2026 报告的容量终点是 2025 年第 4 季度。报告年和数据年应分别记录。","类似地，把 IEA 的 2024 历史估计与 2030 年基准情景放在不同记录。将 METR 的现场耗时按参加者、任务与工具版本阅读。"],"verification":["网页边界页逐条链接原文，可查到这几类指标的单位、适用范围和报告发布日期。"]}'),
    '$.block3.boundary.theory_scope', '各机构采用不同模型样本、估算假设和实验条件。趋势只能在匹配定义和时间窗后直接比较。',
    '$.block3.boundary.engineering_rule', '读单项指标时先核对来源和采样条件，再看是否可以用于新的任务或时间区间。',
    '$.block3.boundary.measured_bound', '下方各项直接引用对应报告。开发耗时是随机对照结果，推理价格是历史市场观察，容量和训练 FLOP 是估算，2030 年用电是情景预测。',
    '$.block3.evidence_audits', json('[]'),
    '$.block3.show_structured_evidence', json('true'))
WHERE id = 'eval_ai_trends_2025_2026';

UPDATE planets
SET story_json = (
    SELECT json_set(planets.story_json,
    '$.chapters[' || idx.key || '].paragraphs[0]', '在听觉理解端，Whisper 用约 68 万小时弱监督音频训练编码器—解码器 Transformer。ICML 会议版表 1 的英语转写对照中，Whisper Large-v2 相对无语言模型的 wav2vec 2.0 Large 在所列测试集的平均相对词错误率下降 55.2%；Fleurs 英语转写分别是 4.4% 与 14.6% WER。该论文 §3.6 另测语种识别，在与训练数据重叠的 82 种语言上，最佳 Whisper 模型准确率达到 80.3%。',
    '$.chapters[' || idx.key || '].refs', json('[{"title":"Radford et al. (2022/2023) Whisper","url":"https://proceedings.mlr.press/v202/radford23a/radford23a.pdf"},{"title":"Shen et al. (2018) Tacotron 2","url":"https://arxiv.org/abs/1712.05884"},{"title":"Défossez et al. (2022) EnCodec","url":"https://arxiv.org/abs/2210.13438"}]'))
    FROM json_each(planets.story_json, '$.chapters') AS idx
    WHERE json_extract(idx.value, '$.id') = 'ch4_audio_speech_codec'
)
WHERE id = 'p5_vision_audio'
  AND EXISTS (
    SELECT 1 FROM json_each(planets.story_json, '$.chapters')
    WHERE json_extract(value, '$.id') = 'ch4_audio_speech_codec'
  );

UPDATE planets
SET story_json = (
    SELECT json_set(planets.story_json,
    '$.chapters[' || idx.key || '].paragraphs[2]', '2025 年前后，评测开始同时回答多种问题。LongMemEval 区分跨会话记忆的提取、更新和时间推理。METR 用早期 2025 年的工具在资深开发者的真实仓库做随机对照，记录到允许使用 AI 的任务耗时增加 19%。趋势档案另外收录 Stanford AI Index 的 2025 版等能力报价观察与 2026 版芯片容量估计、Epoch AI 的训练 FLOP 历史拟合，以及 IEA 的 2024 用电估算和 2030 用电情景。每项按自己的统计窗口和来源阅读。',
    '$.chapters[' || idx.key || '].refs', json('[{"title":"Xie et al. (2024, NeurIPS) OSWorld","url":"https://arxiv.org/abs/2404.07972"},{"title":"Bricken et al. (2023) Towards Monosemanticity","url":"https://transformer-circuits.pub/2023/monosemantic-features"},{"title":"Wu et al. (2024 / ICLR 2025) LongMemEval","url":"https://arxiv.org/abs/2410.10813"},{"title":"Stanford HAI (2025-04) AI Index / Epoch AI / IEA Energy and AI","url":"https://hai.stanford.edu/ai-index"},{"title":"Stanford AI Index 2025：推理价格","url":"https://hai.stanford.edu/ai-index/2025-ai-index-report/research-and-development"},{"title":"Stanford AI Index 2026：全球 AI 芯片累计计算容量","url":"https://hai.stanford.edu/assets/files/ai_index_report_2026_chapter_1_research_development.pdf#page=19"},{"title":"Epoch AI：训练 FLOP 的历史趋势","url":"https://epoch.ai/publications/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year"},{"title":"METR：早期 2025 年开发者随机对照实验","url":"https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/"},{"title":"IEA：全球数据中心用电估算与情景","url":"https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai"}]'))
    FROM json_each(planets.story_json, '$.chapters') AS idx
    WHERE json_extract(idx.value, '$.id') = 'ch2_eval_interp'
)
WHERE id = 'p9_infra_eval_gov'
  AND EXISTS (
    SELECT 1 FROM json_each(planets.story_json, '$.chapters')
    WHERE json_extract(value, '$.id') = 'ch2_eval_interp'
  );

COMMIT;
