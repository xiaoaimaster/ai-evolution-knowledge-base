
BEGIN IMMEDIATE;
PRAGMA defer_foreign_keys = ON;

-- Ensure evidence records exist before updating (some might have been wiped out by cascade delete in earlier versions if they were improperly managed, although this baseline zip might have them)
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2024_qps', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2024_kernel_tput', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2026_pipeline_tput', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2024_roas', '', '', '', '', '', '', 'verified');
INSERT OR IGNORE INTO evidence_records (id, name, measurement_target, baseline_comparison, application_scope, source_citation, value_text, status) 
VALUES ('ev_andromeda_2026_pipeline_p99', '', '', '', '', '', '', 'pending');

-- 1. 2024 年模型推理 QPS 提升
UPDATE evidence_records SET 
  name='模型推理 QPS 提升超过 3 倍', measurement_target='端到端模型推理的每秒查询数', 
  baseline_comparison='较此前模型推理实现，首发报告未披露完整基线配置', application_scope='首发报告的端到端模型推理 QPS。报告描述了 Grace Hopper 检索优化，未单列这项指标的单机测量配置', 
  source_citation='Meta 2024-12 首发报告，An optimized retrieval model 小节', value_text='端到端模型推理 QPS 提升超过 3 倍' 
WHERE id='ev_andromeda_2024_qps';

-- 2. 2026 年门控内核吞吐提升
UPDATE evidence_records SET 
  name='门控内核吞吐提升 5.3 倍', measurement_target='Meta 与 NVIDIA 优化的检索 MoE 门控内核', 
  baseline_comparison='该门控内核优化前的实现', application_scope='Meta 与 NVIDIA 在 Hopper 平台上的门控内核吞吐测试', 
  source_citation='Meta 2026-10 工程报告，Interaction Network 小节', value_text='提速 5.3 倍' 
WHERE id='ev_andromeda_2024_kernel_tput';

-- 3. 生产召回流水线吞吐
UPDATE evidence_records SET 
  name='每秒处理超过 10 亿条广告', measurement_target='单台 GPU 服务器上的完整召回流水线（含匹配、打分和 Top-K）', 
  baseline_comparison='每秒超过 10 亿条为绝对值。报告摘要以 2024 年 Andromeda 系统作为相对比较基线', application_scope='单台 GPU 服务器上的完整生产召回流水线', 
  source_citation='Meta 2026-10 工程报告，A Single GPU Pipeline 小节', value_text='每秒处理超过 10 亿条广告' 
WHERE id='ev_andromeda_2026_pipeline_tput';

-- 4. Facebook 业务转化
UPDATE evidence_records SET 
  name='Facebook 转化增加 2.4%', measurement_target='Meta 披露的 Facebook 业务结果', 
  baseline_comparison='具体比较基线未披露', application_scope='自 2025 年以来', 
  source_citation='Meta 2026-10 工程报告', value_text='增加 2.4%' 
WHERE id='ev_andromeda_2024_roas';

-- 5. 召回流水线 P99 尾延迟
UPDATE evidence_records SET 
  name='召回流水线 P99 尾延迟', measurement_target='整条流水线的端到端尾延迟', 
  baseline_comparison='公开报告缺少具体 P99 数值和测量条件', application_scope='未披露', 
  source_citation='Meta 2026-10 工程报告', value_text='待验证', status='pending' 
WHERE id='ev_andromeda_2026_pipeline_p99';

COMMIT;
