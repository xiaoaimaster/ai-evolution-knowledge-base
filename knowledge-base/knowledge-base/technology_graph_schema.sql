
-- Shared, normalized history used by the reader and the frontier importer.
CREATE TABLE IF NOT EXISTS technology_routes (
    id TEXT PRIMARY KEY,
    planet_id TEXT NOT NULL REFERENCES planets(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    metadata_json TEXT NOT NULL DEFAULT '{}',
    UNIQUE (planet_id, position)
);

CREATE TABLE IF NOT EXISTS technology_route_stages (
    route_id TEXT NOT NULL REFERENCES technology_routes(id) ON DELETE CASCADE,
    id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    stage_type TEXT NOT NULL CHECK (stage_type IN ('historical', 'engineering', 'comparison')),
    body_json TEXT NOT NULL,
    PRIMARY KEY (route_id, id),
    UNIQUE (route_id, position)
);

CREATE TABLE IF NOT EXISTS technology_stage_entities (
    route_id TEXT NOT NULL,
    stage_id TEXT NOT NULL,
    entity_id TEXT NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    PRIMARY KEY (route_id, stage_id, entity_id),
    FOREIGN KEY (route_id, stage_id) REFERENCES technology_route_stages(route_id, id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS technology_stage_evidence (
    route_id TEXT NOT NULL,
    stage_id TEXT NOT NULL,
    evidence_id TEXT NOT NULL REFERENCES evidence_records(id) ON DELETE CASCADE,
    PRIMARY KEY (route_id, stage_id, evidence_id),
    FOREIGN KEY (route_id, stage_id) REFERENCES technology_route_stages(route_id, id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS frontier_graph_actions (
    observation_id TEXT NOT NULL REFERENCES frontier_updates(id) ON DELETE CASCADE,
    action_key TEXT NOT NULL,
    action_type TEXT NOT NULL,
    object_id TEXT NOT NULL,
    PRIMARY KEY (observation_id, action_key)
);
