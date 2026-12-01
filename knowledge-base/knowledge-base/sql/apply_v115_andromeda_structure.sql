-- Preserve the Andromeda article and claims. Attach stable navigation and citation metadata.
BEGIN IMMEDIATE;

WITH chapter AS (
    SELECT planets.id AS planet_id, '$.chapters[' || entry.key || '].presentation' AS path
    FROM planets, json_each(planets.story_json, '$.chapters') AS entry
    WHERE planets.id = 'p7_agent_rag'
      AND json_extract(entry.value, '$.id') = 'ch_andromeda_evolution'
)
UPDATE planets
SET story_json = json_set(story_json, (SELECT path FROM chapter), json('{
    "sections": {
        "1": "launch-2024",
        "2": "retrieval-moe-2026",
        "3": "co-location"
    },
    "entry_points": {
        "sys_recsys_andromeda_2024": "launch-2024",
        "sys_recsys_andromeda_2026": "retrieval-moe-2026",
        "rel_andromeda_2024_to_2026": "co-location"
    },
    "evidence_refs": {
        "模型推理 QPS 提升超过 3 倍": "ev_andromeda_2024_qps",
        "门控内核吞吐提升 5.3 倍": "ev_andromeda_2024_kernel_tput",
        "每秒处理超过 10 亿条广告": "ev_andromeda_2026_pipeline_tput",
        "Facebook 转化增加 2.4%": "ev_andromeda_2024_roas",
        "召回流水线 P99 延迟": "ev_andromeda_2026_pipeline_p99"
    },
    "simulation": {
        "section_id": "co-location",
        "relation_id": "rel_andromeda_2024_to_2026"
    },
    "evidence_literature": {
        "ev_andromeda_2024_qps": "lit_meta_andromeda_2024",
        "ev_andromeda_2024_kernel_tput": "lit_meta_andromeda_2026",
        "ev_andromeda_2026_pipeline_tput": "lit_meta_andromeda_2026",
        "ev_andromeda_2024_roas": "lit_meta_andromeda_2026",
        "ev_andromeda_2026_pipeline_p99": "lit_meta_andromeda_2026"
    }
}'))
WHERE id IN (SELECT planet_id FROM chapter);

-- Keep the historical relationship in SQLite and show the detailed successor in the technology tree.
UPDATE entity_relations
SET is_tech_tree_edge = 0
WHERE id = 'rel_hnsw_to_andromeda'
  AND EXISTS (
      SELECT 1 FROM entity_relations
      WHERE id = 'rel_andromeda_vs_twotower' AND is_tech_tree_edge = 1
  );

COMMIT;
