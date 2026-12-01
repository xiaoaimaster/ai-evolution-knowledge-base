-- ============================================================================
-- 人工智能技术演化知识库 (1950—2035) SQLite 数据库表结构 (DDL v0.2)
-- 对齐规范：《AI领域知识分类总目录_v0.2.md》
-- 特性：
--   1. 支持前台 9 主行星 ↔ 后台 17 一级领域（1-3 级固定编号）映射
--   2. 严格区分 8 类独立实体（6 类技术实体强制 5 维标签，2 类背景实体走 6 维历史背景）
--   3. 技术概念实体与文献实体分离，支持多对多演化连线与 L4 连线深度档案
--   4. 预留 known_bottlenecks 与 frontier_updates 接口，支撑未来探查器对比挂载
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. 目录与导航层（L1 行星 + L2 后台 17 领域树状目录）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS planets (
    id              TEXT PRIMARY KEY,              -- 如 'p3_dl_arch'
    slug            TEXT NOT NULL UNIQUE,          -- URL/JSON 标识，如 'deep-learning-architecture'
    name            TEXT NOT NULL,                 -- 如 '深度学习与神经架构'
    subtitle        TEXT,                          -- 副标题/核心问题
    orbit_order     INTEGER NOT NULL UNIQUE,       -- 星空轨道顺序 1..9
    color_hex       TEXT NOT NULL DEFAULT '#60A5FA',
    summary         TEXT,
    story_json      TEXT
);

CREATE TABLE IF NOT EXISTS domains (
    code              TEXT PRIMARY KEY,            -- 固定编号，如 '05', '05.03', '05.03.02'
    parent_code       TEXT REFERENCES domains(code) ON UPDATE CASCADE,
    level             INTEGER NOT NULL CHECK (level IN (1, 2, 3)),
    name              TEXT NOT NULL,
    definition        TEXT,
    scope_include     TEXT,                        -- 覆盖范围
    scope_exclude     TEXT,                        -- 排除边界
    primary_planet_id TEXT REFERENCES planets(id) ON UPDATE CASCADE,
    status            TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'deprecated')),
    replaced_by_code  TEXT REFERENCES domains(code) ON UPDATE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_domains_parent ON domains(parent_code);
CREATE INDEX IF NOT EXISTS idx_domains_planet ON domains(primary_planet_id);

-- ----------------------------------------------------------------------------
-- 2. 知识实体核心层（8 类独立实体 + 辅归属映射）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS entities (
    id                  TEXT PRIMARY KEY,          -- 如 'arch_transformer_2017', 'lit_vaswani_2017'
    entity_type         TEXT NOT NULL CHECK (entity_type IN (
                            'concept_theory',      -- 1. 概念与理论
                            'algorithm_method',    -- 2. 算法与方法
                            'model_architecture',  -- 3. 模型与架构
                            'system_tool',         -- 4. 系统与工具
                            'protocol_standard',   -- 5. 协议与标准
                            'dataset_eval',        -- 6. 数据集与评测
                            'literature',          -- 7. 文献与研究成果（背景实体）
                            'person_org_event'     -- 8. 人物、机构与历史事件（背景实体）
                        )),
    -- 仅前 6 类技术实体为 1，后 2 类背景实体为 0
    is_technical        INTEGER GENERATED ALWAYS AS (
                            CASE WHEN entity_type IN ('literature', 'person_org_event') THEN 0 ELSE 1 END
                        ) STORED,
    name                TEXT NOT NULL,
    aliases_json        TEXT NOT NULL DEFAULT '[]', -- JSON 数组，如 '["XCON", "R1"]'
    year_start          INTEGER,
    year_end            INTEGER,
    display_date        TEXT,                      -- 如 '2017-06' 或 '1966–1972'
    primary_domain_code TEXT NOT NULL REFERENCES domains(code) ON UPDATE CASCADE,
    
    -- 公共内核叙事字段（主要服务 6 类技术实体）
    problem_origin      TEXT,                      -- 逼出它的问题（前置痛点）
    core_mechanism      TEXT,                      -- 核心机制（人话版）
    worked_example_json TEXT,                      -- 旁栏同例推演与交互动画配置 JSON
    known_bottlenecks   TEXT,                      -- 遗留瓶颈/代价（未来探查器对比锚点）
    
    -- 文献/事件专属元信息（当 entity_type 为 7/8 时使用）
    source_url          TEXT,
    citation_text       TEXT,
    
    maturity_stage      TEXT CHECK (maturity_stage IN (
                            'conceptual', 'experimental', 'open_source', 'production', 'historical', 'canonical', 'frontier_probe'
                        )),
    is_l1_satellite     INTEGER NOT NULL DEFAULT 0 CHECK (is_l1_satellite IN (0, 1)),
    is_tech_tree_node   INTEGER NOT NULL DEFAULT 0 CHECK (is_tech_tree_node IN (0, 1)),
    evidence_cutoff     TEXT DEFAULT '2026-11-03',
    created_at          TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at          TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(entity_type);
CREATE INDEX IF NOT EXISTS idx_entities_domain ON entities(primary_domain_code);
CREATE INDEX IF NOT EXISTS idx_entities_year ON entities(year_start);

CREATE TABLE IF NOT EXISTS entity_secondary_domains (
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    domain_code     TEXT NOT NULL REFERENCES domains(code) ON UPDATE CASCADE,
    relation_note   TEXT,
    PRIMARY KEY (entity_id, domain_code)
);

-- ----------------------------------------------------------------------------
-- 3. 正交标签与历史背景层（5 维技术标签 vs 6 维历史背景）
-- ----------------------------------------------------------------------------

-- 仅 6 类技术实体填写：标注该技术改了 AI 系统的哪几个维度
CREATE TABLE IF NOT EXISTS entity_tech_dimensions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    dimension       TEXT NOT NULL CHECK (dimension IN (
                        'D1_representation_architecture',  -- 1. 表示与架构
                        'D2_task_objective_constraint',    -- 2. 任务、目标与约束
                        'D3_learning_reasoning_planning',  -- 3. 学习、推理与规划
                        'D4_perception_memory_control',    -- 4. 感知、记忆与系统控制
                        'D5_data_compute_eval'             -- 5. 数据、算力与评测
                    )),
    role_weight     TEXT NOT NULL DEFAULT 'primary' CHECK (role_weight IN ('primary', 'secondary')),
    -- 落实 D3 及通用阶段区分：训练期 vs 运行/推理期
    lifecycle_phase TEXT NOT NULL DEFAULT 'na' CHECK (lifecycle_phase IN ('training', 'runtime', 'both', 'na')),
    compared_to     TEXT,                          -- 对比对象（相对于谁进行的改造）
    change_direction TEXT,                         -- 改进方向（从什么 -> 改成什么）
    change_reason   TEXT,                          -- 改进原因（为什么非改不可）
    change_summary  TEXT NOT NULL,                 -- 兼容摘要
    UNIQUE (entity_id, dimension, lifecycle_phase)
);

CREATE INDEX IF NOT EXISTS idx_tech_dim_entity ON entity_tech_dimensions(entity_id);
CREATE INDEX IF NOT EXISTS idx_tech_dim_name ON entity_tech_dimensions(dimension);

-- 外层六维历史背景：解释“为什么当时能发生”（机构、经费、社会、制度等）
CREATE TABLE IF NOT EXISTS entity_historical_context (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    driver_dim      TEXT NOT NULL CHECK (driver_dim IN (
                        'algorithm', 'data', 'compute', 'economy', 'society', 'institution'
                    )),
    context_note    TEXT NOT NULL,
    source_url      TEXT
);

-- 通用扩展标签（技术范式、模态、生命周期等）
CREATE TABLE IF NOT EXISTS entity_meta_tags (
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    tag_group       TEXT NOT NULL CHECK (tag_group IN ('paradigm', 'modality', 'lifecycle', 'other')),
    tag_value       TEXT NOT NULL,
    PRIMARY KEY (entity_id, tag_group, tag_value)
);

-- ----------------------------------------------------------------------------
-- 4. 演进连线与实体关系层（L1 科技树主干 + L4 连线深度档案）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS entity_relations (
    id                  TEXT PRIMARY KEY,          -- 如 'edge_dl_to_transformer'
    source_id           TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    target_id           TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    relation_type       TEXT NOT NULL CHECK (relation_type IN (
                            'evolves_to',          -- 演化至（时间序列演进）
                            'improves',            -- 改进了
                            'replaces',            -- 替代了
                            'depends_on',          -- 依赖于
                            'composes',            -- 组合构成（多组件拼装）
                            'proposed_in',         -- 提出于（概念 -> 文献）
                            'evaluates',           -- 用于评测（评测 -> 数据集/模型）
                            'competes_with',       -- 同代竞争路线
                            'contrasts_with',      -- 框架／路线对照
                            'funded_by'            -- 资助/发起于（技术/事件 -> 机构）
                        )),
    is_tech_tree_edge   INTEGER NOT NULL DEFAULT 0 CHECK (is_tech_tree_edge IN (0, 1)),
    edge_title          TEXT,                      -- 如 '机器翻译怎样走到 Transformer？'
    problem_transition  TEXT,                      -- 中间试错摘要
    narrative_md        TEXT,                      -- L4 连线深度档案完整正文
    interactive_json    TEXT,                      -- 连线专属交互演示配置
    UNIQUE (source_id, target_id, relation_type)
);

CREATE INDEX IF NOT EXISTS idx_rel_source ON entity_relations(source_id);
CREATE INDEX IF NOT EXISTS idx_rel_target ON entity_relations(target_id);
CREATE INDEX IF NOT EXISTS idx_rel_tree ON entity_relations(is_tech_tree_edge);

-- ----------------------------------------------------------------------------
-- 5. 实验证据与术语科普层
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS evidence_benchmarks (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id        TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    literature_id    TEXT REFERENCES entities(id) ON DELETE SET NULL,
    dataset_or_env   TEXT NOT NULL,                -- 如 'WMT14 En-De', 'ILSVRC-2012', 'OSWorld'
    metric_name      TEXT NOT NULL,                -- 如 'BLEU', 'Top-5 Error', 'Task Success Rate'
    baseline_label   TEXT,                         -- 同期对比基线，如 'GNMT+RL'
    baseline_value   TEXT,
    reported_value   TEXT NOT NULL,
    compute_budget   TEXT,                         -- 算力/硬件口径
    scope_type       TEXT NOT NULL CHECK (scope_type IN (
                         'simulation', 'benchmark', 'field_study', 'production'
                     )),
    uncertainty_note TEXT                          -- 口径差异或局限说明
);

CREATE INDEX IF NOT EXISTS idx_evid_entity ON evidence_benchmarks(entity_id);

CREATE TABLE IF NOT EXISTS glossary_terms (
    id                    TEXT PRIMARY KEY,        -- 如 'term_heuristic'
    term                  TEXT NOT NULL UNIQUE,
    category              TEXT NOT NULL,           -- 如 '搜索与规划', '深度学习基础'
    short_tooltip         TEXT NOT NULL,           -- 鼠标悬停浮现的简短解释
    origin_story_md       TEXT NOT NULL,           -- 名称来历与零基础科普长文
    interactive_demo_type TEXT                     -- 如 'backprop', 'svm', 'astar', NULL
);

CREATE TABLE IF NOT EXISTS entity_glossary_links (
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    term_id         TEXT NOT NULL REFERENCES glossary_terms(id) ON DELETE CASCADE,
    PRIMARY KEY (entity_id, term_id)
);

-- ----------------------------------------------------------------------------
-- 6. 未来扩展接口层（2027—2035 假说 + 每日探查器增量挂载）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS hypotheses (
    id              TEXT PRIMARY KEY,              -- 如 'H1_model_capability'
    title           TEXT NOT NULL,
    description     TEXT NOT NULL,
    support_signals TEXT NOT NULL,
    downgrade_rules TEXT NOT NULL,
    current_status  TEXT NOT NULL DEFAULT 'active',
    dimension       TEXT,
    content         TEXT,
    target_years    TEXT,
    falsifiability_criteria TEXT
);

CREATE TABLE IF NOT EXISTS frontier_updates (
    id                TEXT PRIMARY KEY,
    captured_date     TEXT NOT NULL,               -- YYYY-MM-DD
    published_date    TEXT,
    version_tag       TEXT,
    evidence_grade    TEXT,
    verification_boundary TEXT,
    source_type       TEXT NOT NULL CHECK (source_type IN (
                          'company_release', 'paper', 'practitioner_post', 'independent_eval', 'governance'
                      )),
    source_url        TEXT NOT NULL,
    title             TEXT NOT NULL,
    target_entity_id  TEXT REFERENCES entities(id) ON DELETE SET NULL,
    dimension         TEXT CHECK (dimension IN (
                          'D1_representation_architecture', 'D2_task_objective_constraint',
                          'D3_learning_reasoning_planning', 'D4_perception_memory_control',
                          'D5_data_compute_eval'
                      )),
    delta_type        TEXT NOT NULL CHECK (delta_type IN (
                          'incremental_gain', 'new_composition', 'counter_example', 'paradigm_shift'
                      )),
    components_json   TEXT DEFAULT '[]',
    delta_summary     TEXT NOT NULL,
    eval_condition    TEXT,
    hypothesis_id     TEXT REFERENCES hypotheses(id) ON DELETE SET NULL,
    review_status     TEXT NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending', 'verified', 'rejected'))
);

CREATE INDEX IF NOT EXISTS idx_frontier_entity ON frontier_updates(target_entity_id);
CREATE INDEX IF NOT EXISTS idx_frontier_status ON frontier_updates(review_status);

-- ----------------------------------------------------------------------------
-- 7. 常用视图：快速检查技术实体是否漏标 5 维标签
-- ----------------------------------------------------------------------------


CREATE TABLE IF NOT EXISTS hypothesis_logs (
    id                    TEXT PRIMARY KEY,
    hypothesis_id         TEXT NOT NULL REFERENCES hypotheses(id) ON DELETE CASCADE,
    logged_date           TEXT NOT NULL,
    new_evidence          TEXT NOT NULL,
    judgment_effect       TEXT NOT NULL CHECK (judgment_effect IN ('supports', 'weakens', 'mixed')),
    discriminating_signal TEXT NOT NULL,
    source_url            TEXT,
    evidence_grade        TEXT
);

CREATE TABLE IF NOT EXISTS radar_runs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    run_timestamp   TEXT NOT NULL,
    sources_count   INTEGER NOT NULL DEFAULT 0,
    fetched_count   INTEGER NOT NULL DEFAULT 0,
    inserted_count  INTEGER NOT NULL DEFAULT 0,
    merged_count    INTEGER NOT NULL DEFAULT 0,
    pending_count   INTEGER NOT NULL DEFAULT 0,
    status          TEXT NOT NULL DEFAULT 'ok'
);


CREATE TABLE IF NOT EXISTS evidence_records (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    measurement_target TEXT NOT NULL,
    baseline_comparison TEXT NOT NULL,
    application_scope TEXT NOT NULL,
    source_citation TEXT NOT NULL,
    value_text TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'verified' CHECK (status IN ('verified', 'pending', 'deprecated'))
);

CREATE TABLE IF NOT EXISTS relation_evidence_links (
    relation_id TEXT NOT NULL REFERENCES entity_relations(id) ON DELETE CASCADE,
    evidence_id TEXT NOT NULL REFERENCES evidence_records(id) ON DELETE CASCADE,
    PRIMARY KEY (relation_id, evidence_id)
);

CREATE TABLE IF NOT EXISTS entity_evidence_links (
    entity_id TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    evidence_id TEXT NOT NULL REFERENCES evidence_records(id) ON DELETE CASCADE,
    PRIMARY KEY (entity_id, evidence_id)
);

CREATE VIEW IF NOT EXISTS v_technical_entities_audit AS
SELECT
    e.id,
    e.name,
    e.entity_type,
    e.primary_domain_code,
    COUNT(d.id) AS dim_count,
    CASE WHEN e.known_bottlenecks IS NULL OR trim(e.known_bottlenecks) = '' THEN 0 ELSE 1 END AS has_bottleneck
FROM entities e
LEFT JOIN entity_tech_dimensions d ON e.id = d.entity_id
WHERE e.is_technical = 1
GROUP BY e.id;
