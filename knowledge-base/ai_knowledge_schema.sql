PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS planets (
    id              TEXT PRIMARY KEY,
    slug            TEXT NOT NULL UNIQUE,
    name            TEXT NOT NULL,
    subtitle        TEXT,
    orbit_order     INTEGER NOT NULL UNIQUE,
    color_hex       TEXT NOT NULL DEFAULT '#60A5FA',
    summary         TEXT,
    story_json      TEXT
);

CREATE TABLE IF NOT EXISTS domains (
    code              TEXT PRIMARY KEY,
    parent_code       TEXT REFERENCES domains(code) ON UPDATE CASCADE,
    level             INTEGER NOT NULL CHECK (level IN (1, 2, 3)),
    name              TEXT NOT NULL,
    definition        TEXT,
    scope_include     TEXT,
    scope_exclude     TEXT,
    primary_planet_id TEXT REFERENCES planets(id) ON UPDATE CASCADE,
    status            TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'deprecated')),
    replaced_by_code  TEXT REFERENCES domains(code) ON UPDATE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_domains_parent ON domains(parent_code);
CREATE INDEX IF NOT EXISTS idx_domains_planet ON domains(primary_planet_id);

CREATE TABLE IF NOT EXISTS entities (
    id                  TEXT PRIMARY KEY,
    entity_type         TEXT NOT NULL CHECK (entity_type IN (
                            'concept_theory',
                            'algorithm_method',
                            'model_architecture',
                            'system_tool',
                            'protocol_standard',
                            'dataset_eval',
                            'literature',
                            'person_org_event'
                        )),
    is_technical        INTEGER GENERATED ALWAYS AS (
                            CASE WHEN entity_type IN ('literature', 'person_org_event') THEN 0 ELSE 1 END
                        ) STORED,
    name                TEXT NOT NULL,
    aliases_json        TEXT NOT NULL DEFAULT '[]',
    year_start          INTEGER,
    year_end            INTEGER,
    display_date        TEXT,
    primary_domain_code TEXT NOT NULL REFERENCES domains(code) ON UPDATE CASCADE,
    problem_origin      TEXT,
    core_mechanism      TEXT,
    worked_example_json TEXT,
    known_bottlenecks   TEXT,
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

CREATE TABLE IF NOT EXISTS entity_tech_dimensions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    dimension       TEXT NOT NULL CHECK (dimension IN (
                        'D1_representation_architecture',
                        'D2_task_objective_constraint',
                        'D3_learning_reasoning_planning',
                        'D4_perception_memory_control',
                        'D5_data_compute_eval'
                    )),
    role_weight     TEXT NOT NULL DEFAULT 'primary' CHECK (role_weight IN ('primary', 'secondary')),
    lifecycle_phase TEXT NOT NULL DEFAULT 'na' CHECK (lifecycle_phase IN ('training', 'runtime', 'both', 'na')),
    compared_to     TEXT,
    change_direction TEXT,
    change_reason   TEXT,
    change_summary  TEXT NOT NULL,
    UNIQUE (entity_id, dimension, lifecycle_phase)
);

CREATE INDEX IF NOT EXISTS idx_tech_dim_entity ON entity_tech_dimensions(entity_id);
CREATE INDEX IF NOT EXISTS idx_tech_dim_name ON entity_tech_dimensions(dimension);

CREATE TABLE IF NOT EXISTS entity_historical_context (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    driver_dim      TEXT NOT NULL CHECK (driver_dim IN (
                        'algorithm', 'data', 'compute', 'economy', 'society', 'institution'
                    )),
    context_note    TEXT NOT NULL,
    source_url      TEXT
);

CREATE TABLE IF NOT EXISTS entity_meta_tags (
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    tag_group       TEXT NOT NULL CHECK (tag_group IN ('paradigm', 'modality', 'lifecycle', 'other')),
    tag_value       TEXT NOT NULL,
    PRIMARY KEY (entity_id, tag_group, tag_value)
);

CREATE TABLE IF NOT EXISTS entity_relations (
    id                  TEXT PRIMARY KEY,
    source_id           TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    target_id           TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    relation_type       TEXT NOT NULL CHECK (relation_type IN (
                            'evolves_to',
                            'improves',
                            'replaces',
                            'depends_on',
                            'composes',
                            'proposed_in',
                            'evaluates',
                            'competes_with',
                            'contrasts_with',
                            'funded_by'
                        )),
    is_tech_tree_edge   INTEGER NOT NULL DEFAULT 0 CHECK (is_tech_tree_edge IN (0, 1)),
    edge_title          TEXT,
    problem_transition  TEXT,
    narrative_md        TEXT,
    interactive_json    TEXT,
    UNIQUE (source_id, target_id, relation_type)
);

CREATE INDEX IF NOT EXISTS idx_rel_source ON entity_relations(source_id);
CREATE INDEX IF NOT EXISTS idx_rel_target ON entity_relations(target_id);
CREATE INDEX IF NOT EXISTS idx_rel_tree ON entity_relations(is_tech_tree_edge);

CREATE TABLE IF NOT EXISTS evidence_benchmarks (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id        TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    literature_id    TEXT REFERENCES entities(id) ON DELETE SET NULL,
    dataset_or_env   TEXT NOT NULL,
    metric_name      TEXT NOT NULL,
    baseline_label   TEXT,
    baseline_value   TEXT,
    reported_value   TEXT NOT NULL,
    compute_budget   TEXT,
    scope_type       TEXT NOT NULL CHECK (scope_type IN (
                         'simulation', 'benchmark', 'field_study', 'production'
                     )),
    uncertainty_note TEXT
);

CREATE INDEX IF NOT EXISTS idx_evid_entity ON evidence_benchmarks(entity_id);

CREATE TABLE IF NOT EXISTS glossary_terms (
    id                    TEXT PRIMARY KEY,
    term                  TEXT NOT NULL UNIQUE,
    category              TEXT NOT NULL,
    short_tooltip         TEXT NOT NULL,
    origin_story_md       TEXT NOT NULL,
    interactive_demo_type TEXT
);

CREATE TABLE IF NOT EXISTS entity_glossary_links (
    entity_id       TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    term_id         TEXT NOT NULL REFERENCES glossary_terms(id) ON DELETE CASCADE,
    PRIMARY KEY (entity_id, term_id)
);

CREATE TABLE IF NOT EXISTS hypotheses (
    id              TEXT PRIMARY KEY,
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
    captured_date     TEXT NOT NULL,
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
