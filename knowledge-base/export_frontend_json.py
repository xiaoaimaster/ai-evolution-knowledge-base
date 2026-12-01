#!/usr/bin/env python3
"""
从 SQLite 知识库编译导出前端按需加载的 L1–L4 静态 JSON 文件：
  - l1_universe.json          首页星空（9 行星 + 卫星）与横向科技树骨架
  - l2_planet_<slug>.json     各行星内部 1-3 级目录树与挂接实体摘要
  - l3_entity_<id>.json       每个技术实体的深度卡片（五维/背景/文献/实验/术语/前沿）
  - l4_edge_<id>.json         每条科技树主干连线的因果演化档案

用法:
    python3 export_frontend_json.py --db ai_knowledge.db --out-dir dist_data
"""

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def dump_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_l1_universe(conn: sqlite3.Connection) -> Dict[str, Any]:
    planets_rows = conn.execute(
        "SELECT id, slug, name, subtitle, orbit_order, color_hex, summary FROM planets ORDER BY orbit_order"
    ).fetchall()

    planets_out = []
    for p in planets_rows:
        # 查询挂在当前行星下、标记为 L1 卫星的实体
        sats = conn.execute(
            """
            SELECT e.id, e.name, e.year_start, e.primary_domain_code
            FROM entities e
            JOIN domains d ON e.primary_domain_code = d.code
            WHERE d.primary_planet_id = ? AND e.is_l1_satellite = 1
            ORDER BY COALESCE(e.year_start, 9999), e.name
            """,
            (p["id"],),
        ).fetchall()

        # 统计该行星近 7 天或已核实的未读前沿更新数
        pulse_count = conn.execute(
            """
            SELECT COUNT(f.id)
            FROM frontier_updates f
            JOIN entities e ON f.target_entity_id = e.id
            JOIN domains d ON e.primary_domain_code = d.code
            WHERE d.primary_planet_id = ? AND f.review_status = 'verified'
            """,
            (p["id"],),
        ).fetchone()[0]

        planets_out.append({
            "id": p["id"],
            "slug": p["slug"],
            "name": p["name"],
            "subtitle": p["subtitle"],
            "orbit_order": p["orbit_order"],
            "color_hex": p["color_hex"],
            "summary": p["summary"],
            "recent_pulse_count": pulse_count,
            "satellites": [
                {
                    "entity_id": s["id"],
                    "name": s["name"],
                    "year": s["year_start"],
                    "primary_domain_code": s["primary_domain_code"],
                }
                for s in sats
            ],
        })

    # 横向科技树节点
    tree_nodes = conn.execute(
        """
        SELECT e.id, e.name, e.year_start, d.primary_planet_id, e.primary_domain_code, e.core_mechanism
        FROM entities e
        JOIN domains d ON e.primary_domain_code = d.code
        WHERE e.is_tech_tree_node = 1
        ORDER BY COALESCE(e.year_start, 9999), e.name
        """
    ).fetchall()

    # 横向科技树连线
    tree_edges = conn.execute(
        """
        SELECT id, source_id, target_id, edge_title, problem_transition
        FROM entity_relations
        WHERE is_tech_tree_edge = 1
        ORDER BY id
        """
    ).fetchall()

    return {
        "meta": {
            "version": "0.2",
            "evidence_cutoff": "2026-11-03",
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        },
        "planets": planets_out,
        "tech_tree": {
            "nodes": [
                {
                    "entity_id": n["id"],
                    "name": n["name"],
                    "year": n["year_start"],
                    "planet_id": n["primary_planet_id"],
                    "primary_domain_code": n["primary_domain_code"],
                    "short_summary": n["core_mechanism"] or "",
                }
                for n in tree_nodes
            ],
            "edges": [
                {
                    "edge_id": e["id"],
                    "source_id": e["source_id"],
                    "target_id": e["target_id"],
                    "title": e["edge_title"] or "",
                    "summary": e["problem_transition"] or "",
                }
                for e in tree_edges
            ],
        },
    }


def fetch_l2_planet(conn: sqlite3.Connection, planet_row: sqlite3.Row) -> Dict[str, Any]:
    domain_rows = conn.execute(
        """
        SELECT code, parent_code, level, name, definition, scope_include, scope_exclude
        FROM domains
        WHERE primary_planet_id = ? AND status = 'active'
        ORDER BY level, code
        """,
        (planet_row["id"],),
    ).fetchall()

    # 按 domain_code 聚合挂接的实体摘要（含主归属与辅归属）
    entities_by_domain: Dict[str, List[Dict[str, Any]]] = {}
    ent_rows = conn.execute(
        """
        SELECT e.id, e.name, e.entity_type, e.year_start, e.primary_domain_code,
               EXISTS(
                   SELECT 1 FROM frontier_updates f
                   WHERE f.target_entity_id = e.id AND f.review_status = 'verified'
               ) AS has_frontier_updates
        FROM entities e
        JOIN domains d ON e.primary_domain_code = d.code
        WHERE d.primary_planet_id = ?
        ORDER BY COALESCE(e.year_start, 9999), e.name
        """,
        (planet_row["id"],),
    ).fetchall()

    for er in ent_rows:
        dims = [
            r["dimension"]
            for r in conn.execute(
                "SELECT dimension FROM entity_tech_dimensions WHERE entity_id = ? AND role_weight = 'primary'",
                (er["id"],),
            ).fetchall()
        ]
        entities_by_domain.setdefault(er["primary_domain_code"], []).append({
            "id": er["id"],
            "name": er["name"],
            "entity_type": er["entity_type"],
            "year_start": er["year_start"],
            "primary_dimensions": dims,
            "has_frontier_updates": bool(er["has_frontier_updates"]),
        })

    # 组装嵌套目录树（L1 -> L2 -> L3）
    node_map: Dict[str, Dict[str, Any]] = {}
    roots: List[Dict[str, Any]] = []
    mapped_l1_codes: List[str] = []

    for dr in domain_rows:
        node = {
            "code": dr["code"],
            "level": dr["level"],
            "name": dr["name"],
            "definition": dr["definition"],
            "scope_include": dr["scope_include"],
            "scope_exclude": dr["scope_exclude"],
            "entities": entities_by_domain.get(dr["code"], []),
            "children": [],
        }
        node_map[dr["code"]] = node
        if dr["level"] == 1:
            roots.append(node)
            mapped_l1_codes.append(dr["code"])
        elif dr["parent_code"] in node_map:
            node_map[dr["parent_code"]]["children"].append(node)

    return {
        "planet": {
            "id": planet_row["id"],
            "slug": planet_row["slug"],
            "name": planet_row["name"],
            "subtitle": planet_row["subtitle"],
            "mapped_domains": mapped_l1_codes,
        },
        "domain_tree": roots,
    }


def fetch_l3_entity(conn: sqlite3.Connection, entity_row: sqlite3.Row) -> Dict[str, Any]:
    eid = entity_row["id"]
    primary_dom = conn.execute(
        "SELECT code, name FROM domains WHERE code = ?", (entity_row["primary_domain_code"],)
    ).fetchone()

    sec_doms = conn.execute(
        """
        SELECT d.code, d.name, s.relation_note
        FROM entity_secondary_domains s
        JOIN domains d ON s.domain_code = d.code
        WHERE s.entity_id = ?
        """,
        (eid,),
    ).fetchall()

    tech_dims = conn.execute(
        """
        SELECT dimension, role_weight, lifecycle_phase, change_summary
        FROM entity_tech_dimensions
        WHERE entity_id = ?
        ORDER BY CASE role_weight WHEN 'primary' THEN 0 ELSE 1 END, dimension
        """,
        (eid,),
    ).fetchall()

    hist_ctx = conn.execute(
        "SELECT driver_dim, context_note, source_url FROM entity_historical_context WHERE entity_id = ?",
        (eid,),
    ).fetchall()

    # 关联文献实体（proposed_in 或 depends_on literature）
    lit_rows = conn.execute(
        """
        SELECT lit.id, lit.name, lit.year_start, lit.source_url, lit.citation_text
        FROM entity_relations r
        JOIN entities lit ON r.target_id = lit.id
        WHERE r.source_id = ? AND lit.entity_type = 'literature'
        """,
        (eid,),
    ).fetchall()

    benchmarks = conn.execute(
        """
        SELECT dataset_or_env, metric_name, baseline_label, baseline_value,
               reported_value, compute_budget, scope_type, uncertainty_note
        FROM evidence_benchmarks
        WHERE entity_id = ?
        """,
        (eid,),
    ).fetchall()

    glossary = conn.execute(
        """
        SELECT g.id, g.term, g.category, g.short_tooltip, g.interactive_demo_type
        FROM entity_glossary_links l
        JOIN glossary_terms g ON l.term_id = g.id
        WHERE l.entity_id = ?
        """,
        (eid,),
    ).fetchall()

    frontier = conn.execute(
        """
        SELECT *
        FROM frontier_updates
        WHERE target_entity_id = ? AND review_status = 'verified'
        ORDER BY captured_date DESC
        """,
        (eid,),
    ).fetchall()

    worked_example = None
    if entity_row["worked_example_json"]:
        try:
            worked_example = json.loads(entity_row["worked_example_json"])
        except json.JSONDecodeError:
            worked_example = entity_row["worked_example_json"]

    return {
        "id": eid,
        "entity_type": entity_row["entity_type"],
        "is_technical": bool(entity_row["is_technical"]),
        "name": entity_row["name"],
        "aliases": json.loads(entity_row["aliases_json"] or "[]"),
        "display_date": entity_row["display_date"],
        "primary_domain": {"code": primary_dom["code"], "name": primary_dom["name"]} if primary_dom else None,
        "secondary_domains": [
            {"code": sd["code"], "name": sd["name"], "note": sd["relation_note"]} for sd in sec_doms
        ],
        "core_narrative": {
            "problem_origin": entity_row["problem_origin"],
            "core_mechanism": entity_row["core_mechanism"],
            "worked_example": worked_example,
            "known_bottlenecks": entity_row["known_bottlenecks"],
        },
        "tech_dimensions": [dict(r) for r in tech_dims],
        "historical_context": [dict(r) for r in hist_ctx],
        "literature": [
            {
                "id": lr["id"],
                "title": lr["name"],
                "year": lr["year_start"],
                "source_url": lr["source_url"],
                "citation_text": lr["citation_text"],
            }
            for lr in lit_rows
        ],
        "benchmarks": [dict(r) for r in benchmarks],
        "glossary_terms": [dict(r) for r in glossary],
        "frontier_updates": [
            {key: r[key] for key in (
                "id", "captured_date", "source_type", "source_url", "title", "dimension",
                "delta_type", "delta_summary", "eval_condition", "published_date", "version_tag",
                "evidence_grade", "verification_boundary"
            ) if key in r.keys()}
            for r in frontier
        ],
    }


def fetch_l4_edge(conn: sqlite3.Connection, edge_row: sqlite3.Row) -> Dict[str, Any]:
    src = conn.execute("SELECT id, name, year_start FROM entities WHERE id = ?", (edge_row["source_id"],)).fetchone()
    tgt = conn.execute("SELECT id, name, year_start FROM entities WHERE id = ?", (edge_row["target_id"],)).fetchone()

    interactive_cfg = None
    if edge_row["interactive_json"]:
        try:
            interactive_cfg = json.loads(edge_row["interactive_json"])
        except json.JSONDecodeError:
            interactive_cfg = edge_row["interactive_json"]

    return {
        "edge_id": edge_row["id"],
        "title": edge_row["edge_title"],
        "relation_type": edge_row["relation_type"],
        "source": dict(src) if src else None,
        "target": dict(tgt) if tgt else None,
        "problem_transition": edge_row["problem_transition"],
        "narrative_md": edge_row["narrative_md"],
        "interactive_config": interactive_cfg,
    }


def export_all(db_path: Path, out_dir: Path) -> None:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        # 1. L1 Universe
        l1_data = fetch_l1_universe(conn)
        dump_json(out_dir / "l1_universe.json", l1_data)

        hypotheses = [dict(row) for row in conn.execute("SELECT * FROM hypotheses ORDER BY id")]
        dump_json(out_dir / "hypotheses.json", hypotheses)

        # 2. L2 Planets
        planets = conn.execute("SELECT * FROM planets ORDER BY orbit_order").fetchall()
        for p in planets:
            l2_data = fetch_l2_planet(conn, p)
            dump_json(out_dir / "planets" / f"l2_planet_{p['slug']}.json", l2_data)

        # 3. L3 Entities（仅导出技术实体；文献与事件实体内嵌引用）
        entities = conn.execute("SELECT * FROM entities WHERE is_technical = 1").fetchall()
        for e in entities:
            l3_data = fetch_l3_entity(conn, e)
            dump_json(out_dir / "entities" / f"l3_entity_{e['id']}.json", l3_data)

        # 4. L4 Tech Tree Edges
        edges = conn.execute("SELECT * FROM entity_relations WHERE is_tech_tree_edge = 1").fetchall()
        for ed in edges:
            l4_data = fetch_l4_edge(conn, ed)
            dump_json(out_dir / "edges" / f"l4_edge_{ed['id']}.json", l4_data)

        print(
            f"[OK] JSON 导出完成 -> {out_dir}\n"
            f"     l1_universe: 1 | l2_planets: {len(planets)} | "
            f"l3_entities: {len(entities)} | l4_edges: {len(edges)}"
        )
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="从 SQLite 知识库导出前端 L1-L4 JSON 文件")
    parser.add_argument("--db", type=Path, default=Path("ai_knowledge.db"))
    parser.add_argument("--out-dir", type=Path, default=Path("dist_data"))
    args = parser.parse_args()

    export_all(args.db, args.out_dir)


if __name__ == "__main__":
    main()
