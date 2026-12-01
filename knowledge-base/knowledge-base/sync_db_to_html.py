#!/usr/bin/env python3
"""
将 SQLite 知识库 (ai_knowledge.db) 编译链接到原版《AI技术演化_星空与技术树.html》，
在不修改原网页任何视觉样式、星空轨道与科技树交互效果的前提下：
  1. 单击行星：保持原版聚焦居中、虚化背景与右侧档案抽屉；
  2. 再次点击已聚焦行星（或点击抽屉内入口）：进入全屏「行星详细介绍界面」，
     内部采用“按 v0.2 二级目录分泳道 × 按年份横向展开”的可点击节点与连线技术树，
     并在右侧面板联动展示 L3 原子档案、L4 跃迁连线与交互推演。

用法:
    python3 sync_db_to_html.py \
        --db ai_knowledge.db \
        --template AI技术演化_星空与技术树.html \
        --out AI技术演化_星空与技术树_linked.html
"""

import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from technology_graph import project_technology_routes


NODE_TO_KB_MAP = {
    "树与集成学习": {"domain_prefixes": ["04.03"], "entity_ids": []},
    "统计机器学习": {"domain_prefixes": ["04"], "entity_ids": ["theory_bias_variance_reg"]},
    "深度学习革命": {"domain_prefixes": ["05.01", "05.02"], "entity_ids": []},
    "循环网络／LSTM": {"domain_prefixes": ["05.03"], "entity_ids": []},
    "Transformer": {"domain_prefixes": ["05.04"], "entity_ids": ["arch_transformer_2017", "arch_mla_nsa_2024"]},
    "强化学习": {"domain_prefixes": ["04.06"], "entity_ids": ["algo_qlearning_1992", "algo_ppo_2017"]},
    "智能体与工具": {"domain_prefixes": ["11.01", "11.02", "11.03"], "entity_ids": ["paradigm_react_2022", "arch_agent_harness_2024", "arch_context_engineering_2025", "sys_agent_sandbox_permissions", "sys_agent_recovery_guardrails", "proto_function_calling_2023", "proto_mcp_2024", "arch_agent_skills_2025", "sys_codex_app_server_2026", "agent_computer_use_2024"]},
    "跨会话记忆": {"domain_prefixes": ["11.04"], "entity_ids": ["arch_short_term_working_memory", "sys_cross_session_memory_arch", "sys_dreaming_preview_2026_05", "sys_dreaming_memory_2026"]},
    "检索增强生成": {"domain_prefixes": ["10.03"], "entity_ids": ["sys_rag_chunking_filtering", "model_rag_2020", "algo_graphrag_2024", "eval_alce_citation_rag_2023"]},
    "多模态学习": {"domain_prefixes": ["09"], "entity_ids": ["model_clip_2021", "model_llava_2023", "model_native_omni_2024"]},
    "现场任务评测": {"domain_prefixes": ["15.01"], "entity_ids": ["eval_static_benchmarks_helm", "eval_metr_field_2025", "eval_metr_frontier_2026"]},
    "底座、评测与社会治理": {"domain_prefixes": ["13", "14", "15", "16", "17"], "entity_ids": []},
    "学科议程": {"domain_prefixes": ["01.01", "01.02", "01.03", "01.04"], "entity_ids": ["theory_info_shannon_1948", "concept_turing_test_1950", "concept_dartmouth_proposal_1955", "event_ai_winters_1973_1988", "theory_three_schools_history", "paradigm_shifts_history", "sys_logic_theorist_1956"]},
    "启发式搜索": {"domain_prefixes": ["03.01", "03.02", "03.05"], "entity_ids": ["algo_uninformed_search_bfs_dfs", "algo_astar_1968", "algo_minimax_alphabeta_1958", "algo_nsga2_evolutionary_2002"]},
    "不确定性推理": {"domain_prefixes": ["02.02.01"], "entity_ids": ["sys_mycin_1976"]},
    "自动规划": {"domain_prefixes": ["03.04"], "entity_ids": ["algo_strips_1971"]},
    "知识图谱": {"domain_prefixes": ["02.03"], "entity_ids": ["proto_rdf_kg_2012"]},
    "专家系统": {"domain_prefixes": ["02.02"], "entity_ids": ["sys_mycin_1976", "sys_r1_xcon_1982"]},
    "概率图模型": {"domain_prefixes": ["04.04"], "entity_ids": ["algo_hmm_1989", "algo_crf_2001"]},
    "支持向量机": {"domain_prefixes": ["04.02"], "entity_ids": ["algo_svm_1995"]},
    "统计机器翻译": {"domain_prefixes": ["06.02"], "entity_ids": ["algo_smt_phrase_2003"]},
    "因果学习": {"domain_prefixes": ["04.07"], "entity_ids": ["theory_scm_2000"]},
    "感知机": {"domain_prefixes": [], "entity_ids": ["algo_perceptron_1958"]},
    "反向传播": {"domain_prefixes": ["05.01"], "entity_ids": ["algo_backprop_1986"]},
    "优化与正则化": {"domain_prefixes": ["05.01"], "entity_ids": ["algo_adam_2014", "algo_batchnorm_2015"]},
    "卷积神经网络": {"domain_prefixes": ["05.02"], "entity_ids": ["arch_cnn_lenet_1998", "arch_resnet_2015"]},
    "词向量与嵌入": {"domain_prefixes": ["06.01"], "entity_ids": ["algo_word2vec_2013", "algo_bpe_tokenizer_2016"]},
    "语音识别与合成": {"domain_prefixes": ["08.01", "08.02", "08.03"], "entity_ids": ["sys_realtime_voice_2024"]},
    "生成对抗网络": {"domain_prefixes": [], "entity_ids": ["algo_gan_2014", "algo_ddpm_2020"]},
    "扩散生成": {"domain_prefixes": ["05.05", "07.04"], "entity_ids": ["algo_ddpm_2020", "model_ldm_sd_2022", "algo_flow_matching_2023"]},
    "学习与树搜索": {"domain_prefixes": ["03.02"], "entity_ids": ["algo_mcts_uct_2006"]},
    "多智能体系统": {"domain_prefixes": ["11.05"], "entity_ids": ["arch_multi_agent_2024"]},
    "后训练与人类反馈": {"domain_prefixes": ["05.06.02", "05.06.03"], "entity_ids": ["paradigm_sft_instruct_2022", "paradigm_rlhf_dpo_2023", "paradigm_rlvr_reasoning_2024"]},
    "半监督与自监督": {"domain_prefixes": ["05.06.01"], "entity_ids": ["paradigm_scaling_pretrain_2020"]},
    "GPU 与分布式训练": {"domain_prefixes": ["14.01", "14.02", "14.04"], "entity_ids": ["hw_ai_compute_inflections", "sys_flashattention_2022", "sys_distbelief_2012", "sys_megatron_lm_2019", "sys_deepseek_v3_pipeline_2024", "econ_compute_energy_iea"]},
    "数据集与基准": {"domain_prefixes": ["13"], "entity_ids": ["data_imagenet_2009", "data_datacomp_2023", "paradigm_synthetic_collapse_2024"]},
    "推荐系统": {"domain_prefixes": [], "entity_ids": ["sys_recsys_andromeda_2024", "sys_recsys_andromeda_2026"]},
    "模仿学习": {"domain_prefixes": [], "entity_ids": ["algo_imitation_dagger_2011"]},
    "世界模型与控制": {"domain_prefixes": [], "entity_ids": ["algo_world_model_control_2020", "model_world_models_2018", "algo_dreamer_v1_2019", "algo_dreamerv3_2023", "model_video_world_2024"]},
    "解释性与安全": {"domain_prefixes": ["15.02", "15.03", "16"], "entity_ids": ["sec_robustness_hallucination_defense", "gov_ethics_socioeconomic_impact", "hci_human_ai_collaboration"]},
    "具身智能": {"domain_prefixes": ["12"], "entity_ids": ["model_rt2_vla_2023", "model_vla_generalist_2024", "app_bmw_figure_humanoid_pilot_2024"]},
}

PLANET_NAME_TO_ID = {
    "符号推理与搜索": "p1_origins_symbolic",
    "统计机器学习": "p2_ml_statistical",
    "深度学习革命": "p3_dl_arch",
    "视觉与听觉": "p5_vision_audio",
    "具身智能": "p8_robotics_embodied",
    "语言与大模型": "p4_language_llm",
    "智能体与工具": "p7_agent_rag",
    "多模态学习": "p6_multimodal_world",
    "GPU 与分布式训练": "p9_infra_eval_gov",
    "数据集与基准": "p9_infra_eval_gov",
    "解释性与安全": "p9_infra_eval_gov",
    "现场任务评测": "p9_infra_eval_gov",
    "底座、评测与社会治理": "p9_infra_eval_gov",
}


def extract_kb_payload(db_path: Path) -> Dict[str, Any]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        planets = [dict(r) for r in conn.execute("SELECT * FROM planets ORDER BY orbit_order").fetchall()]
        project_technology_routes(conn, planets)
        domains = [
            dict(r)
            for r in conn.execute(
                "SELECT code, parent_code, level, name, definition, scope_include, scope_exclude, primary_planet_id FROM domains WHERE status = 'active' ORDER BY level, code"
            ).fetchall()
        ]

        entities_rows = conn.execute(
            """
            SELECT e.*, d.name AS domain_name, d.primary_planet_id
            FROM entities e
            JOIN domains d ON e.primary_domain_code = d.code
            WHERE e.is_technical = 1
            ORDER BY COALESCE(e.year_start, 9999), e.name
            """
        ).fetchall()

        entities_out: List[Dict[str, Any]] = []
        for er in entities_rows:
            eid = er["id"]
            dims = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT dimension, role_weight, lifecycle_phase, compared_to, change_direction, change_reason, change_summary
                    FROM entity_tech_dimensions
                    WHERE entity_id = ?
                    ORDER BY CASE role_weight WHEN 'primary' THEN 0 ELSE 1 END
                    """,
                    (eid,),
                ).fetchall()
            ]
            lits = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT lit.name AS title, lit.year_start AS year, lit.source_url, lit.citation_text
                    FROM entity_relations r
                    JOIN entities lit ON r.target_id = lit.id
                    WHERE r.source_id = ? AND lit.entity_type = 'literature'
                    """,
                    (eid,),
                ).fetchall()
            ]
            bms = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT b.dataset_or_env, b.metric_name, b.baseline_label, b.baseline_value,
                           b.reported_value, b.compute_budget, b.uncertainty_note, b.scope_type,
                           lit.name AS source_title, lit.source_url, lit.display_date AS source_date
                    FROM evidence_benchmarks b
                    LEFT JOIN entities lit ON lit.id = b.literature_id
                    WHERE b.entity_id = ?
                    ORDER BY b.id
                    """,
                    (eid,),
                ).fetchall()
            ]
            glossary = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT g.term, g.short_tooltip, g.origin_story_md
                    FROM entity_glossary_links l
                    JOIN glossary_terms g ON l.term_id = g.id
                    WHERE l.entity_id = ?
                    """,
                    (eid,),
                ).fetchall()
            ]
            worked_example = None
            if er["worked_example_json"]:
                try:
                    worked_example = json.loads(er["worked_example_json"])
                except json.JSONDecodeError:
                    worked_example = None

            entities_out.append({
                "id": eid,
                "name": er["name"],
                "entity_type": er["entity_type"],
                "year": er["year_start"],
                "domain_code": er["primary_domain_code"],
                "domain_name": er["domain_name"],
                "planet_id": er["primary_planet_id"],
                "problem_origin": er["problem_origin"],
                "core_mechanism": er["core_mechanism"],
                "worked_example": worked_example,
                "known_bottlenecks": er["known_bottlenecks"],
                "dimensions": dims,
                "literature": lits,
                "benchmarks": bms,
                "glossary": glossary,
            })
            if er["maturity_stage"] in ("canonical", "frontier_probe"):
                entities_out[-1]["maturity_stage"] = er["maturity_stage"]
            if er["maturity_stage"] == "conceptual" and not (
                er["year_start"] or er["problem_origin"] or er["core_mechanism"] or worked_example or lits
            ):
                entities_out[-1]["is_placeholder"] = True

        relations = [
            dict(r)
            for r in conn.execute(
                """
                SELECT r.id, r.source_id, r.target_id, r.is_tech_tree_edge, r.relation_type, r.edge_title,
                       r.problem_transition, r.narrative_md, r.interactive_json,
                       s.name AS source_name, s.year_start AS source_year,
                       t.name AS target_name, t.year_start AS target_year
                FROM entity_relations r
                JOIN entities s ON r.source_id = s.id
                JOIN entities t ON r.target_id = t.id
                WHERE r.relation_type != 'proposed_in'
                  AND (r.id != 'rel_hnsw_to_andromeda' OR r.is_tech_tree_edge = 1)
                """
            ).fetchall()
        ]

        frontier_updates = [
            dict(r)
            for r in conn.execute(
                """
                SELECT f.*, e.name AS target_name, d.primary_planet_id AS planet_id
                FROM frontier_updates f
                LEFT JOIN entities e ON f.target_entity_id = e.id
                LEFT JOIN domains d ON e.primary_domain_code = d.code
                WHERE f.review_status IN ('verified', 'pending')
                ORDER BY COALESCE(f.published_date, f.captured_date) DESC, f.id
                """
            ).fetchall()
        ]

        has_reviews = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='frontier_review_decisions'"
        ).fetchone()
        if has_reviews:
            reasons = dict(conn.execute(
                """SELECT r.frontier_update_id, r.reason
                   FROM frontier_review_decisions r
                   WHERE r.seq = (SELECT MAX(latest.seq) FROM frontier_review_decisions latest
                                  WHERE latest.frontier_update_id = r.frontier_update_id)"""
            ))
            for item in frontier_updates:
                if item["id"] in reasons:
                    item["review_reason"] = reasons[item["id"]]

        hypotheses = [dict(r) for r in conn.execute("SELECT * FROM hypotheses ORDER BY id")]
        has_hlogs = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='hypothesis_logs'").fetchone()
        hypothesis_logs = [dict(r) for r in conn.execute("SELECT * FROM hypothesis_logs ORDER BY logged_date DESC, id")] if has_hlogs else []

        story_targets = {}
        graph_story_entries = {}
        citation_literature = {}
        for planet in planets:
            story = json.loads(planet["story_json"] or "{}")
            for chapter in story.get("chapters", []):
                presentation = chapter.get("presentation", {})
                for owner, section in presentation.get("entry_points", {}).items():
                    story_targets[owner] = {
                        "planet_id": planet["id"], "chapter_id": chapter["id"], "section_id": section,
                    }
                    label = presentation.get("entry_labels", {}).get(owner)
                    if label:
                        story_targets[owner]["label"] = label
                for owner, section in chapter.get("graph_entry_points", {}).items():
                    target_id = f"{owner}/{chapter['id']}"
                    graph_story_entries.setdefault(owner, []).append(target_id)
                    story_targets[target_id] = {
                        "planet_id": planet["id"], "chapter_id": chapter["id"], "section_id": section,
                        "label": f"阅读：{chapter['title']}",
                    }
                citation_literature.update(presentation.get("evidence_literature", {}))

        has_ev = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='evidence_records'").fetchone()
        evidence_records = [dict(r) for r in conn.execute("SELECT * FROM evidence_records")] if has_ev else []
        if citation_literature:
            literature = dict(conn.execute("SELECT id, source_url FROM entities WHERE source_url IS NOT NULL"))
            for evidence in evidence_records:
                evidence["source_url"] = literature.get(citation_literature.get(evidence["id"]))
        rel_ev_links = [dict(r) for r in conn.execute("SELECT * FROM relation_evidence_links")] if has_ev else []
        ent_ev_links = [dict(r) for r in conn.execute("SELECT * FROM entity_evidence_links")] if has_ev else []
        
        graph_provenance = {}
        if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='frontier_graph_actions'").fetchone():
            for kind, key, title, source in conn.execute("""SELECT DISTINCT a.action_type,a.object_id,f.title,f.source_url
                FROM frontier_graph_actions a JOIN frontier_updates f ON f.id=a.observation_id
                WHERE f.review_status='verified' ORDER BY a.action_type,a.object_id,f.title,f.source_url"""):
                graph_provenance.setdefault(f"{kind}/{key}", []).append({"title": title, "source_url": source})
        return {
            "node_map": NODE_TO_KB_MAP,
            "planet_name_map": PLANET_NAME_TO_ID,
            "planets": planets,
            "domains": domains,
            "entities": entities_out,
            "relations": relations,
            "frontier_updates": frontier_updates,
            "hypotheses": hypotheses,
            "hypothesis_logs": hypothesis_logs,
            "story_targets": story_targets,
            "graph_story_entries": graph_story_entries,
            "graph_provenance": graph_provenance,
            "evidence_records": evidence_records,
            "rel_ev_links": rel_ev_links,
            "ent_ev_links": ent_ev_links,
        }

    finally:
        conn.close()


BRIDGE_HTML_AND_JS = r"""
<style id="kb-planet-view-style">
.kb-planet-overlay{position:fixed;inset:0;z-index:50;background:radial-gradient(ellipse at 20% 10%,#122548 0%,#070e1e 60%);color:#f4f4fa;overflow:auto;display:flex;flex-direction:column}
.kb-planet-overlay[hidden]{display:none!important}
.kb-pv-header{position:sticky;top:0;z-index:10;background:#0a1428eb;backdrop-filter:blur(10px);border-bottom:1px solid #2d3b57;padding:14px clamp(16px,3vw,40px);display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}
.kb-pv-back{border:1px solid #4d6387;background:#172844;color:#f4f4fa;border-radius:7px;padding:6px 12px;font-size:13px;cursor:pointer}
.kb-pv-back:hover{background:#274775;border-color:#83a6e0}
.kb-pv-tabs{display:flex;gap:8px;flex-wrap:wrap}
.kb-pv-tab{border:1px solid #334664;background:#101c34;color:#b4c1d9;border-radius:7px;padding:6px 13px;font-size:13px;cursor:pointer}
.kb-pv-tab.active{background:#1d355e;border-color:#82c4ff;color:#fff;font-weight:600}
.kb-pv-main{max-width:1380px;width:100%;margin:0 auto;padding:18px clamp(12px,3vw,40px) 48px;display:flex;flex-direction:column;gap:18px}
.kb-pv-hero{border:1px solid #2d3f5e;border-radius:12px;background:#0d182ef2;padding:16px 20px}
.kb-pv-hero h2{margin:4px 0 6px;font-size:clamp(22px,2.5vw,30px);line-height:1.2}
.kb-pv-meta{font-size:12px;color:#a9ccff;letter-spacing:.04em}
.kb-pv-grid{display:grid;grid-template-columns:1fr;gap:18px;align-items:start}
.kb-pv-grid.has-detail{grid-template-columns:minmax(0,1.35fr) minmax(340px,1fr)}
.kb-pv-grid.wide-detail{grid-template-columns:1fr!important}
.kb-pv-grid.wide-detail #kb-pv-tree{display:none}
.kb-pv-grid.wide-detail #kb-pv-detail{position:static!important;max-width:980px;width:100%;margin:0 auto}
.kb-hero-guide{margin-top:10px;padding:10px 12px;border-radius:8px;background:#0a1428;border:1px solid #263959;font-size:12.5px;line-height:1.6;color:#cbd5e1;display:grid;gap:4px}
.kb-hero-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}
.kb-hero-btn-primary{border:1px solid #82c4ff;background:#1b355e;color:#fff;border-radius:7px;padding:6px 13px;font-size:12.5px;font-weight:600;cursor:pointer}
.kb-hero-btn-primary:hover{background:#274a82}
.kb-hero-btn-secondary{border:1px solid #4d6387;background:#12223d;color:#dbeafe;border-radius:7px;padding:6px 13px;font-size:12.5px;cursor:pointer}
.kb-hero-btn-secondary:hover{background:#1c3359;border-color:#82c4ff}
.kb-prereq-btn{display:inline-flex;align-items:center;gap:4px;margin:6px 6px 4px 0;padding:3px 9px;border-radius:5px;border:1px solid #3c6299;background:#102242;color:#a9ccff;font-size:11.5px;cursor:pointer}
.kb-prereq-btn:hover{background:#1c396b;color:#fff;border-color:#82c4ff}
.kb-prune-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;align-items:center}
@media(max-width:1020px){
  .kb-pv-grid,.kb-pv-grid.has-detail{grid-template-columns:1fr!important}
  #kb-pv-detail{position:static!important}
}
@media(max-width:640px){
  .kb-prune-grid{grid-template-columns:1fr!important}
}
.kb-panel{border:1px solid #2d3f5e;border-radius:12px;background:#0c172c;padding:16px;min-width:0}
.kb-panel h3{margin:0 0 10px;font-size:15px;color:#c5dcff}
/* 行星内部横向技术树样式（保留清晰键盘焦点环，与选中态区分） */
.kb-tree-scroll{overflow-x:auto;border:1px solid #233350;border-radius:10px;background:radial-gradient(circle at 30% 30%,#101f3d,#081122);position:relative}
.kb-tree-stage{position:relative;min-width:680px}
.kb-lane-band{position:absolute;left:0;right:0;border-bottom:1px dashed #2d3f5e88;pointer-events:none}
.kb-lane-label{position:absolute;left:12px;top:10px;font-size:11.5px;color:#8fb4e8;font-weight:600;background:#0c172ce6;padding:2px 8px;border-radius:5px;border:1px solid #283b5c}
.kb-year-tick{position:absolute;top:0;bottom:0;border-left:1px dashed #33466466;pointer-events:none}
.kb-year-tick span{position:absolute;top:6px;transform:translateX(-50%);font-size:11px;color:#9eb5d9;background:#0b1529;padding:1px 6px;border-radius:4px;font-family:ui-monospace,monospace}
.kb-tree-svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.kb-l2-edge-g{cursor:pointer;pointer-events:auto}
.kb-l2-edge-g:focus{outline:none}
.kb-l2-edge-g:focus-visible .kb-l2-edge-vis{opacity:1;stroke-width:3.6;filter:drop-shadow(0 0 4px #8fe9c7)}
.kb-l2-edge-vis{fill:none;stroke-width:2;opacity:.75;transition:opacity .2s,stroke-width .2s;pointer-events:none}
.kb-l2-edge-g:hover .kb-l2-edge-vis,.kb-l2-edge-g.active .kb-l2-edge-vis{opacity:1;stroke-width:3.2}
.kb-l2-edge-hit{fill:none;stroke:transparent;stroke-width:18;pointer-events:stroke;cursor:pointer}
.kb-l2-node{position:absolute;transform:translate(-50%,-50%);width:154px;border:1px solid #3f5880;border-radius:9px;background:linear-gradient(155deg,#162847,#0d1930);padding:8px 10px;text-align:left;color:#f4f4fa;cursor:pointer;transition:border-color .2s,background .2s;box-shadow:0 4px 14px #03081690}
.kb-l2-node:hover{border-color:#82c4ff;background:#1b3158}
.kb-l2-node.active{border-color:#ffcf99;background:linear-gradient(155deg,#1e3761,#132240);box-shadow:0 0 0 1px #ffcf99}
.kb-l2-node:focus-visible{outline:2px solid #8fe9c7;outline-offset:3px}
.kb-l2-node-year{font-size:10.5px;font-family:ui-monospace,monospace;color:#82c4ff;display:flex;justify-content:space-between;align-items:center}
.kb-l2-node-name{font-size:12.5px;font-weight:700;color:#fff;margin-top:2px;line-height:1.25}
.kb-l2-node-sub{font-size:10.5px;color:#9fb4d6;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kb-tree-legend{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:11.5px;color:#9fb4d6;margin-top:10px}
.kb-legend-line{display:inline-block;width:16px;vertical-align:middle;margin-right:4px}
.kb-rel-bar{margin-top:10px;padding-top:10px;border-top:1px solid #22324f}
.kb-rel-chip{border:1px solid #3c547a;background:#101e38;color:#d6e4ff;border-radius:6px;padding:4px 9px;font-size:11.5px;cursor:pointer;margin:3px 5px 3px 0}
.kb-rel-chip:hover,.kb-rel-chip.active{border-color:#ffcf99;background:#1e335c;color:#fff}
.kb-empty-dirs{margin-top:10px;padding-top:8px;border-top:1px solid #22324f;font-size:11.5px;color:#8aa0c4}
.kb-code{font-family:ui-monospace,monospace;font-size:11px;padding:1px 6px;border-radius:4px;background:#172844;color:#a9ccff}
.kb-dim-bar-wrap{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-top:8px}
.kb-dim-item{background:#101d36;border:1px solid #283a59;border-radius:8px;padding:9px 11px;font-size:12px}
.kb-bar-bg{height:6px;background:#1c2d4a;border-radius:99px;overflow:hidden;margin-top:6px}
.kb-bar-fill{height:100%;background:linear-gradient(90deg,#60a5fa,#8fe9c7)}
.kb-term{border-bottom:1px dashed #82c4ff;color:#a9ccff;cursor:pointer;position:relative;display:inline-block;margin-right:10px;border-radius:2px}
.kb-term:focus-visible{outline:2px solid #ffcf99;outline-offset:2px}
.kb-term-tip{display:none;position:absolute;bottom:calc(100% + 6px);left:0;width:240px;padding:8px 10px;background:#081122;border:1px solid #4d6387;border-radius:7px;font-size:11.5px;color:#e2e8f0;z-index:30;box-shadow:0 8px 24px #0008}
.kb-term:hover .kb-term-tip,.kb-term:focus .kb-term-tip,.kb-term:focus-within .kb-term-tip{display:block}
.kb-enter-btn{display:inline-block;margin:4px 0 10px;border:1px solid #82c4ff!important;background:#1b335c!important;color:#fff!important;border-radius:7px;padding:6px 11px!important;font-size:12.5px;font-weight:600}
.kb-enter-btn:hover{background:#274775!important}
.kb-story-sec{border-left:3px solid #82c4ff;padding-left:14px;margin:16px 0;scroll-margin-top:84px}
.kb-lab-box{border:1px solid #2e6b5e;background:#0a1f24;border-radius:10px;padding:14px;margin-top:12px}
.kb-math-box{margin:10px 0;padding:4px 0;border:0;background:transparent;display:flex;justify-content:center;align-items:center;overflow-x:auto;font-family:'Cambria Math','STIX Two Math','Times New Roman',serif;font-size:16px;color:#f8fafc}
.kb-math-inline{font-family:'Cambria Math','STIX Two Math','Times New Roman',serif;font-style:italic;color:#e2e8f0;padding:0 2px}
.kb-math-box math{font-size:17px}
.kb-subtabs{display:flex;gap:6px;margin:10px 0 12px;border-bottom:1px solid #263858;padding-bottom:8px;flex-wrap:wrap}
.kb-subtab{border:1px solid #334664;background:#0e1a30;color:#9eb5d9;border-radius:6px;padding:4px 10px;font-size:12px;cursor:pointer}
.kb-subtab.active{background:#1b355e;border-color:#82c4ff;color:#fff;font-weight:600}
.kb-subpane[hidden]{display:none!important}
.kb-detail-card{margin:8px 0;padding:10px 12px;border:1px solid #283c5e;border-radius:8px;background:#0f1d36;font-size:12.5px;line-height:1.65}
.kb-diagram-box{margin:8px 0 12px;padding:10px;border:1px solid #2c4369;border-radius:8px;background:#081224;text-align:center}
.kb-diagram-box svg{max-width:100%;height:auto;display:block;margin:0 auto}
.kb-diagram-cap{font-size:11.5px;color:#9eb5d9;margin-top:6px}
.kb-jump-node-btn{display:inline-flex;align-items:center;gap:4px;margin:4px 6px 4px 0;padding:4px 10px;border-radius:6px;border:1px solid #3c6299;background:#13274a;color:#a9ccff;font-size:12px;cursor:pointer;transition:background .2s,border-color .2s}
.kb-jump-node-btn:hover{background:#1f3d70;border-color:#82c4ff;color:#fff}
.kb-back-story-btn{display:inline-flex;align-items:center;gap:4px;margin:6px 0 4px;padding:3px 9px;border-radius:5px;border:1px dashed #4d6b99;background:#101f3b;color:#93c5fd;font-size:11.5px;cursor:pointer}
.kb-back-story-btn:hover{background:#1a315c;border-style:solid;color:#fff}
.kb-sim-tag{display:inline-block;padding:1px 7px;border-radius:4px;background:#163832;border:1px solid #2e6b5e;color:#8fe9c7;font-size:11px;font-weight:600;margin-right:6px}
.kb-status-badge{display:inline-block;padding:1px 6px;border-radius:4px;font-size:10.5px;font-weight:600}
.kb-status-full{background:#13382c;color:#8fe9c7;border:1px solid #2e6b5e}
.kb-status-ready{background:#152c4a;color:#93c5fd;border:1px solid #3b6ea5}
.kb-status-part{background:#1e293b;color:#cbd5e1;border:1px solid #475569}
.kb-chapter-flash{animation:kb-flash 1.6s ease}
@keyframes kb-flash{0%{background:#1e3a6666}100%{background:transparent}}
@media(prefers-reduced-motion:reduce){
  .kb-chapter-flash{animation:none!important}
}
  .kb-evidence-btn,.kb-evidence-close {
    font: inherit; color: #b5ddff; background: #142944; border: 1px solid #557aa4;
    border-radius: 5px; padding: 1px 6px; cursor: pointer;
  }
  .kb-evidence-btn:focus-visible,.kb-evidence-close:focus-visible,.kb-evidence-panel a:focus-visible {
    outline: 2px solid #ffd099; outline-offset: 3px;
  }
  .kb-evidence-panel {
    display: grid; gap: 5px; max-width: 42rem; margin: 8px 0; padding: 12px;
    border: 1px solid #557aa4; border-radius: 8px; background: #0f2036; color: #e4edf7;
  }
  .kb-evidence-panel[hidden] { display: none; }
  .kb-evidence-panel a { color: #b5ddff; }
  .kb-evidence-close { justify-self: start; margin-top: 4px; }
  .kb-story-sec p[tabindex="-1"]:focus { outline: 2px solid #82c4ff; outline-offset: 4px; }
  .kb-transfer-fold { margin: 12px 0 20px; color: #ace0fb; }
  .kb-transfer-fold > summary { cursor: pointer; font-weight: 700; }
  .kb-transfer {
    margin: 12px 0; padding: 16px; border: 1px solid #405b75;
    border-radius: 10px; background: #0c192b; color: #e5ecf7;
  }
  .kb-transfer h4 { margin: 3px 0 9px; font-size: 1.1rem; color: #fff; }
  .kb-transfer-kicker { color: #88d7c2; font-size: .77rem; }
  .kb-transfer-params { color: #b2c2d7; font-size: .78rem; line-height: 1.6; }
  .kb-transfer-modes { display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0; }
  .kb-transfer-modes button {
    border: 1px solid #567497; border-radius: 6px; background: #14243a;
    color: #deecff; padding: 5px 9px; cursor: pointer; font: inherit; font-size: .85rem;
  }
  .kb-transfer-modes button[aria-pressed="true"] { background: #22506a; border-color: #8dd2ee; }
  .kb-transfer :is(button,input):focus-visible { outline: 2px solid #ffd099; outline-offset: 3px; }
  .kb-transfer-range { display: grid; grid-template-columns: auto 1fr; gap: 2px 8px; align-items: center; font-size: .88rem; }
  .kb-transfer-range output { color: #9be3cd; font-variant-numeric: tabular-nums; }
  .kb-transfer-range input { grid-column: 1 / -1; width: 100%; accent-color: #8adbc4; }
  .kb-transfer-pipeline { display: flex; align-items: center; justify-content: space-between; gap: 5px; margin: 14px 0 6px; }
  .kb-transfer-pipeline span { border: 1px solid #486682; border-radius: 5px; padding: 3px 8px; font-size: .84rem; }
  .kb-transfer-pipeline b { color: #8adbc4; transition: color .25s ease; }
  .kb-transfer-pipeline .cross-host { color: #ffb978; }
  .kb-transfer-status { min-height: 2.6em; color: #cddbf0; font-size: .84rem; }
  .kb-transfer-metrics { display: grid; gap: 8px; }
  .kb-transfer-metrics > div {
    display: grid; grid-template-columns: 1fr auto; gap: 4px 8px; align-items: baseline;
    background: #122238; padding: 7px 9px; border-radius: 6px; font-size: .82rem;
  }
  .kb-transfer-metrics output { color: #ecfaff; font-weight: 700; font-variant-numeric: tabular-nums; }
  .kb-transfer-bar { grid-column: 1 / -1; width: 100%; height: 3px; background: #263d58; }
  .kb-transfer-bar i { display: block; height: 100%; border-radius: 3px; background: #8adbc4; transition: width .25s ease; }
  .kb-transfer-bar [data-bar="network"] { background: #ffb978; }
  @media (prefers-reduced-motion: reduce) {
    .kb-transfer-bar i,.kb-transfer-pipeline b { transition: none; }
  }
  .kb-symbol-workshop [data-exercise-panel][hidden] { display: none; }
  .kb-symbol-workshop button:disabled { opacity: .5; cursor: default; }
  .kb-symbol-table { width: 100%; border-collapse: collapse; text-align: left; font-size: .85rem; }
  .kb-symbol-table :is(th,td) { border-bottom: 1px solid #304962; padding: 6px; }
  .kb-next-candidate { background: #19394b; color: #bef1e2; }
  .kb-symbol-facts { display: flex; flex-wrap: wrap; gap: 6px; }
  .kb-symbol-facts span { padding: 3px 7px; border-radius: 4px; background: #203850; }
</style>

<section id="kb-planet-view" class="kb-planet-overlay" hidden aria-label="行星内部详细介绍界面">
  <header class="kb-pv-header">
    <div style="display:flex;align-items:center;gap:12px;">
      <button type="button" id="kb-pv-back" class="kb-pv-back">← 返回技术星空 (Esc)</button>
      <span id="kb-pv-crumb" class="kb-pv-meta"></span>
    </div>
    <div class="kb-pv-tabs" role="tablist" aria-label="行星内容视图切换">
      <button type="button" id="kb-tab-map" role="tab" aria-selected="true" aria-controls="kb-pv-content-map" class="kb-pv-tab active">内部横向技术树</button>
      <button type="button" id="kb-tab-story" role="tab" aria-selected="false" aria-controls="kb-pv-content-story" class="kb-pv-tab">技术史长文与交互实验室</button>
    </div>
  </header>
  <div class="kb-pv-main">
    <div id="kb-pv-hero" class="kb-pv-hero"></div>
    <div id="kb-pv-content-map" class="kb-pv-grid">
      <div class="kb-panel" id="kb-pv-tree"></div>
      <div class="kb-panel" id="kb-pv-detail" style="position:sticky;top:74px;" hidden></div>
    </div>
    <div id="kb-pv-content-story" class="kb-panel" hidden></div>
    <div style="display:flex;justify-content:flex-end;">
      <button type="button" id="kb-toggle-radar" class="kb-pv-tab" style="font-size:12px;">展开本行星五维分布与遗留瓶颈汇总</button>
    </div>
    <div class="kb-pv-grid has-detail" id="kb-pv-radar-row" hidden>
      <div class="kb-panel" id="kb-pv-dims"></div>
      <div class="kb-panel" id="kb-pv-bottlenecks"></div>
    </div>
  </div>
</section>


<section id="kb-general-history-view" class="kb-planet-overlay" hidden aria-label="1950—2026 总体技术史与证据索引">
  <header class="kb-pv-header">
    <div style="display:flex;align-items:center;gap:12px;">
      <button type="button" id="kb-gh-back" class="kb-pv-back">← 返回技术星空 (Esc)</button>
      <span class="kb-pv-meta">总体研究报告 · 1950—2026 总体技术史与可复核证据索引（第一阶段资料截止：2026-11-03）</span>
    </div>
  </header>
  <div class="kb-pv-main" style="max-width:980px;">
    <div class="kb-pv-hero">
      <div class="kb-pv-meta">第一阶段资料截止日期：2026-11-03（截止日之后的进展均按各自原始发布日期进入增量观测）</div>
      <h2>人工智能技术演化总体研究（1950—2026）：总体技术史与证据索引</h2>
      <p style="margin:6px 0 0;color:#cbd5e1;font-size:13.5px;line-height:1.7;">
        本报告以<strong>1955—1956 达特茅斯提案与研讨</strong>为起点，以<strong>「数据准备 → 集群训练 → 上线运维」</strong>解释现代系统形成，并用一条贯穿主线回答：<strong>“机器怎样把复杂任务拆成可检查、可执行、失败后可恢复的步骤？”</strong> 点击文内任意节点按钮可直接跳入图谱查看原始文献与实验口径。
      </p>
    </div>

    <div class="kb-panel">
      <h3>一、六大历史转折（每次转折回答五项核心问题）</h3>

      <article class="kb-story-sec">
        <h4>转折一：形式化智能设想与早期符号推理破冰（1950—1965）</h4>
        <p style="font-size:13.5px;line-height:1.75;color:#dbe7fa;">
          <strong>1. 当时能做什么与卡在哪里：</strong>IBM 701/704 与 JOHNNIAC 已能执行数值计算与命题逻辑搜索，但面对带全称量词的一阶逻辑与组合状态空间时穷举迅速爆炸。<br>
          <strong>2. 试过哪些不同做法：</strong>1950 年图灵提出“模仿游戏”与“儿童机器”；1955 年 8 月 31 日麦卡锡等提交达特茅斯提案；1956 年暑期研讨会上 Newell 与 Simon 演示 <strong>Logic Theory Machine</strong>（证明《数学原理》第 2 章前 52 条定理中的 38 条）；同期 Rosenblatt（1958）提出可学习权重的感知机，但单层线性超平面无法求解异或（XOR）。<br>
          <strong>3. 六维驱动变化：</strong>信息论（Shannon 1948）、表处理语言（IPL → LISP）与早期主机科研资助使非数值符号计算成为可能。<br>
          <strong>4. 支撑文献与节点：</strong>Turing (1950), McCarthy et al. (1955), Newell &amp; Simon (1956-09), Robinson (1965), Rosenblatt (1958)。<br>
          <strong>5. 旧方法边界与新代价：</strong>一阶谓词逻辑与归结原理在数学证明与形式验证中至今可靠，但依赖字面硬匹配且在开放常识中易组合爆炸。
        </p>
        <div>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p1_origins_symbolic','concept_dartmouth_proposal_1955');">达特茅斯提案 (1955–1956) →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p1_origins_symbolic','sys_logic_theorist_1956');">逻辑理论机 LT (1956) →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p1_origins_symbolic','fo_logic_formal');">一阶谓词逻辑 (02.01) →</button>
        </div>
      </article>

      <article class="kb-story-sec">
        <h4>转折二：启发式搜索、知识工程商业辉煌与两次研究低谷（1966—1988）</h4>
        <p style="font-size:13.5px;line-height:1.75;color:#dbe7fa;">
          <strong>1. 当时能做什么与卡在哪里：</strong>状态图寻路与棋类博弈已可求解，但机器人行动中的“框架问题”与专家模糊经验表示开始卡住。<br>
          <strong>2. 试过哪些不同做法：</strong>SRI 提出 <strong>A*</strong>（1968）与 <strong>STRIPS</strong>（1971），博弈采用 <strong>Alpha-Beta 剪枝</strong>（1975）；知识工程转向产生式规则，诞生医疗系统 <strong>MYCIN</strong>（1976）与商业投产的 <strong>R1/XCON</strong>（1982）。但 1973 年 <strong>Lighthill 报告</strong>指出组合爆炸引发第一次低谷，1987—1988 年 LISP 机崩盘与 XCON 每年近 50% 规则需人工重写引发第二次低谷。<br>
          <strong>3. 六维驱动变化：</strong>企业订单配置降本需求推动 R1 商用，随后通用微处理器（x86/Unix）性价比碾压专用 LISP 机，迫使行业转向数据驱动方法。<br>
          <strong>4. 支撑文献与节点：</strong>Hart et al. (1968), Fikes &amp; Nilsson (1971), Lighthill (1973), Shortliffe (1976), McDermott (1982)。<br>
          <strong>5. 旧方法边界与新代价：</strong>A*、STRIPS 与 Alpha-Beta 至今是规划与游戏 AI 底座；专家系统可审计但手工维护规则库成本过高。
        </p>
        <div>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p1_origins_symbolic','event_ai_winters_1973_1988');">两次研究低谷与 Lighthill 报告 →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p1_origins_symbolic','sys_r1_xcon_1982');">R1 / XCON 专家系统 →</button>
        </div>
      </article>

      <article class="kb-story-sec">
        <h4>转折三：统计机器学习崛起与工业级特征存储闭环（1989—2011）</h4>
        <p style="font-size:13.5px;line-height:1.75;color:#dbe7fa;">
          <strong>1. 当时能做什么与卡在哪里：</strong>垃圾邮件过滤、信贷风控与排序已可商用，但手工视觉特征（SIFT/HOG）与短语翻译表在开放场景遭遇表达上限。<br>
          <strong>2. 试过哪些不同做法：</strong>PAC 与 VC 维确立泛化尺子，<strong>SVM</strong>、<strong>随机森林</strong>与 <strong>GBDT</strong>（XGBoost/LightGBM）统治表格任务；Uber Michelangelo（2017）用 Palette 特征存储整合离线 7 天窗口与 Kafka + Samza 1 小时流窗口写入 Cassandra 消除训练-推理偏差。<br>
          <strong>3. 六维驱动变化：</strong>互联网与企业数据库积累海量带标签样本，CIFAR 长期基础研究资助保留了连接主义火种。<br>
          <strong>4. 支撑文献与节点：</strong>Valiant (1984), Cortes &amp; Vapnik (1995), Friedman (2001), Rumelhart et al. (1986), Uber Engineering (2017-09)。<br>
          <strong>5. 旧方法边界与新代价：</strong>GBDT + 特征存储在表格预测与低延迟推荐中至今性价比极高，但重度依赖特征工程。
        </p>
        <div>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p2_ml_statistical','theory_bias_variance_reg');">偏差—方差与正则化 →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p9_infra_eval_gov','sys_michelangelo_eta_2017');">Uber Michelangelo 生产闭环 →</button>
        </div>
      </article>

      <article class="kb-story-sec">
        <h4>转折四：大规模数据、GPU 并行与端到端深度学习革命（2012—2016）</h4>
        <p style="font-size:13.5px;line-height:1.75;color:#dbe7fa;">
          <strong>1. 当时能做什么与卡在哪里：</strong>百万级图像分类与语音识别取得突破，但 LSTM 沿时间步串行推进无法吃满大规模 GPU 集群。<br>
          <strong>2. 试过哪些不同做法：</strong>ImageNet（2009，320 万图像）+ AlexNet（2012）+ ResNet（2015）横扫视觉；DistBelief（2012）探索万核异步参数服务器；Seq2Seq + Bahdanau 软对齐在机器翻译中架起通向注意力的桥梁。<br>
          <strong>3. 六维驱动变化：</strong>NVIDIA CUDA 通用 GPU 计算与众包标注平台大幅降低表示学习门槛。<br>
          <strong>4. 支撑文献与节点：</strong>Deng et al. (2009), Krizhevsky et al. (2012), He et al. (2015), Dean et al. (2012)。<br>
          <strong>5. 旧方法边界与新代价：</strong>MVTec AD 提供工业质检的公开数据集，PatchCore 展示了如何用已有视觉特征定位缺陷。具体产线的延迟和误检需单独验证。
        </p>
        <div>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p1_origins_symbolic','paradigm_shifts_history');">历次范式转移导读 →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p9_infra_eval_gov','sys_distbelief_2012');">DistBelief 分布式训练 →</button>
        </div>
      </article>

      <article class="kb-story-sec">
        <h4>转折五：注意力大一统、Scaling Laws 与全栈集群工程（2017—2023）</h4>
        <p style="font-size:13.5px;line-height:1.75;color:#dbe7fa;">
          <strong>1. 当时能做什么与卡在哪里：</strong>预训练基础模型展现强泛化能力，但单卡显存墙、跨节点通信阻塞与静态榜单污染开始卡住扩展。<br>
          <strong>2. 试过哪些不同做法：</strong>Transformer（2017）替代循环主干；DataComp（2023）验证固定算力下清洗去重配比把 ImageNet 零样本从 72.3% 提至 79.2%；Megatron-LM 确立 DP/TP/PP 三维并行；FlashAttention 与 PagedAttention 击穿显存带宽与碎片瓶颈。<br>
          <strong>3. 六维驱动变化：</strong>Tensor Core GPU、Google TPU 脉动阵列与百兆瓦集群资本开支推动工业化训练，同时触发区域电网能耗约束（IEA）。<br>
          <strong>4. 支撑文献与节点：</strong>Vaswani et al. (2017), Gadre et al. (2023), Shoeybi et al. (2019), Dao et al. (2022), Jouppi et al. (2017)。<br>
          <strong>5. 旧方法边界与新代价：</strong>小模型在毫秒级检索精排中仍具成本优势；超大模型带来推理能耗与幻觉成本。
        </p>
        <div>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p9_infra_eval_gov','data_datacomp_2023');">DataComp 数据工程 →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p9_infra_eval_gov','sys_megatron_lm_2019');">Megatron-LM 三维并行 →</button>
        </div>
      </article>

      <article class="kb-story-sec">
        <h4>转折六：推理扩展、智能体运行脚手架与真实环境实证审计（2024—2026）</h4>
        <p style="font-size:13.5px;line-height:1.75;color:#dbe7fa;">
          <strong>1. 当时能做什么与卡在哪里：</strong>可验证奖励推理（RLVR）与亚秒级全双工语音（Realtime API ~320ms）落地，但长程任务中的 Context Rot、跨会话记忆污染、提示注入风险与代码审查返工耗时成为核心矛盾。<br>
          <strong>2. 试过哪些不同做法：</strong>DeepSeek-V3 打通 14.8T 语料、2,048 H800 FP8/DualPipe 训练与 Prefill/Decode 两阶段分离部署；智能体从 ReAct 演进出 Codex App Server 统一运行时、MCP 协议、Agent Skills 按需加载、沙盒确认门控、错误熔断回滚与 Anthropic Dreaming 原文回溯记忆纠错。<br>
          <strong>3. 六维驱动变化：</strong>真实职场现场对照（客服 +14% vs METR 资深开发者 +19% 耗时）、OSWorld 沙盒执行评测与 NIST AI RMF 风险治理推动系统走向可审计、人机共治。<br>
          <strong>4. 支撑文献与节点：</strong>DeepSeek-AI (2024-12), OpenAI (2026-02), Anthropic (2025-09 / 2026-11), METR (2025-07 / 2026-11), NIST (2023)。<br>
          <strong>5. 旧方法边界与新代价：</strong>显式状态机、最小权限隔离与确定性自动化测试在现代 Harness 中全面复兴；系统编排复杂度与审查治理成为新重点。
        </p>
        <div>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p9_infra_eval_gov','sys_deepseek_v3_pipeline_2024');">DeepSeek-V3 全栈主线 →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p7_agent_rag','sys_agent_recovery_guardrails');">智能体失败恢复与复测 →</button>
          <button type="button" class="kb-jump-node-btn" onclick="document.getElementById('kb-general-history-view').hidden=true;window.kbOpenCrossPlanetNode('p9_infra_eval_gov','eval_metr_field_2025');">METR 现场实验 vs 能力测量 →</button>
        </div>
      </article>
    </div>

    <div class="kb-panel">
      <h3>二、贯穿主线：机器怎样把任务拆成可检查、可执行、失败后可恢复的步骤？</h3>
      <div style="overflow-x:auto;">
        <table style="width:100%;border-collapse:collapse;font-size:12.5px;line-height:1.6;">
          <thead>
            <tr style="border-bottom:1px solid #334664;color:#82c4ff;text-align:left;">
              <th style="padding:8px;">历史阶段</th>
              <th style="padding:8px;">任务拆分机制</th>
              <th style="padding:8px;">可检查与执行隔离</th>
              <th style="padding:8px;">失败后如何恢复 / 接管</th>
            </tr>
          </thead>
          <tbody>
            <tr style="border-bottom:1px solid #1e2d4a;">
              <td style="padding:8px;"><strong>符号规划与规则 (1956–1982)</strong></td>
              <td style="padding:8px;">逆向子目标树（LT）、动作“前提-添加-删除”表（STRIPS）</td>
              <td style="padding:8px;">逻辑前件精确匹配与形式一致性校验</td>
              <td style="padding:8px;">搜索树回溯（Backtracking）或人工修改规则库</td>
            </tr>
            <tr style="border-bottom:1px solid #1e2d4a;">
              <td style="padding:8px;"><strong>统计与深度决策 (1992–2021)</strong></td>
              <td style="padding:8px;">价值/策略网络单步决策，或世界模型潜空间多步推演</td>
              <td style="padding:8px;">奖励信号与线下验证集/漂移监控</td>
              <td style="padding:8px;">DAgger 在走偏状态请求人类补标纠偏；生产流水线漂移告警重训</td>
            </tr>
            <tr>
              <td style="padding:8px;"><strong>现代智能体运行时 (2022–2026)</strong></td>
              <td style="padding:8px;">Thread/Turn/Item 状态原语 + Function Calling / MCP / Agent Skills</td>
              <td style="padding:8px;">OS/容器沙盒隔离 + 最小权限分级 + 高危动作人类确认门控</td>
              <td style="padding:8px;">捕获 stderr 有界重试 → 连续失败熔断并回滚检查点 → 自动化测试复测或人工接管</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="kb-panel">
      <h3>三、可复核证据索引（事实 · 解释 · 预测分层）</h3>
      <ul style="margin:0;padding-left:18px;font-size:12.5px;line-height:1.75;color:#dbe7fa;">
        <li><strong>[E-01 原始档案事实]</strong> 1955-08-31 达特茅斯提案提出“精确描述即可模拟”假设；1956-09 Logic Theory Machine 报告实测证明《数学原理》第 2 章前 52 条定理中的 38 条。</li>
        <li><strong>[E-02 论文实测事实]</strong> 一阶谓词逻辑提供精确演绎但对词面不一致零容忍；NTP（NeurIPS 2017）通过向量软合一将 Countries S3 多跳推理 AUC-PR 从 53.17% 提至 77.26%。</li>
        <li><strong>[E-03 受控基准事实]</strong> DataComp-XL（NeurIPS 2023）在固定 ViT-L/14 模型与 12.8B seen samples 预算下，过滤去重将 ImageNet 零样本准确率从 72.3% 提至 79.2%。</li>
        <li><strong>[E-04 系统实测事实]</strong> Megatron-LM 在 512 V100 上训练 8.3B 达 15.1 PFLOPs（76% 扩展效率）；DeepSeek-V3（2024-12 表 1）在 2,048 H800 上以 2.788M GPU 小时（按 $2/hr 租用假设约 $5.576M）完成正式训练并采用 Prefill/Decode 分离部署。</li>
        <li><strong>[E-05 厂商架构披露]</strong> Uber Michelangelo（2017-09）采用 Palette 特征存储整合离线 7 天窗口与 Kafka + Samza 1 小时流窗口写入 Cassandra。</li>
        <li><strong>[E-06 独立现场实验事实]</strong> 标准化客服现场研究（NBER w31161, N=5,179）平均解决率 +14%（新手 +34%）；METR 2025 RCT（16 名资深开源维护者、246 项任务）实测使用 early-2025 工具耗时 +19%。</li>
        <li><strong>[E-07 统计与预测分层]</strong> IEA（2025-04）统计 2024 全球数据中心用电 ~415 TWh（统计实绩），2030 基准情景 ~945 TWh（预测情景）；完整 2027—2035 竞争性假说验证日志见「底座、评测与社会治理」行星底部面板及 <code>docs/2027_2035_假说验证日志.md</code>。</li>
      </ul>
    </div>
  </div>
</section>

<script id="kb-sqlite-bridge">
(function () {
  const KB = __KB_PAYLOAD__;
  const DIM_NAMES = {
    D1_representation_architecture: '① 表示与架构',
    D2_task_objective_constraint: '② 任务、目标与约束',
    D3_learning_reasoning_planning: '③ 学习、推理与规划',
    D4_perception_memory_control: '④ 感知、记忆与系统控制',
    D5_data_compute_eval: '⑤ 数据、算力与评测'
  };
  const PHASE_NAMES = { training: '训练期', runtime: '运行期', both: '训练+运行', na: '通用' };
  const REL_LABELS = {
    evolves_to: '演进至',
    improves: '改进了',
    replaces: '替代了',
    depends_on: '理论/前置依赖',
    composes: '组合构成',
    competes_with: '同代竞争路线',
    contrasts_with: '框架／路线对照'
  };

  function resolvePlanetIdForNode(nodeName) {
    return KB.planet_name_map[nodeName] || null;
  }

  function matchEntitiesForNode(nodeName) {
    const rule = KB.node_map[nodeName];
    return KB.entities.filter(e => {
      if (e.name === nodeName) return true;
      if (!rule) return false;
      if (rule.entity_ids && rule.entity_ids.includes(e.id)) return true;
      return (rule.domain_prefixes || []).some(p => e.domain_code.startsWith(p));
    });
  }

  const DIAGRAMS = {
    pac_interval_error: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="PAC 一维单侧阈值分类器误差危险带与样本采样示意图">
          <text x="200" y="18" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">一维阈值规则：真实正类为 x ≥ c*，算法取最小正样本作为估计阈值 ĉ</text>
          <!-- 数轴 -->
          <line x1="25" y1="88" x2="375" y2="88" stroke="#64748b" stroke-width="1.5"/>
          <!-- 真实阈值 c* 与估计阈值 c_hat 之间的误差带 [c*, c_hat) -->
          <rect x="115" y="64" width="110" height="48" rx="4" fill="#ef4444" fill-opacity="0.16" stroke="#f87171" stroke-dasharray="4 3"/>
          <text x="170" y="54" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="600">误差区 [c*, ĉ)：真实为 + 却被判为 −</text>
          <!-- 前缘概率恰好为 ε 的危险带 E_ε = [c*, c_ε] -->
          <rect x="115" y="74" width="76" height="28" rx="3" fill="#f59e0b" fill-opacity="0.28" stroke="#ffcf99"/>
          <text x="153" y="92" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">前缘危险区 E_ε (P≥ε)</text>
          <!-- 阈值竖线 c* 与 c_hat -->
          <line x1="115" y1="45" x2="115" y2="122" stroke="#8fe9c7" stroke-width="2.2"/>
          <text x="115" y="136" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">真实阈值 c*</text>
          <line x1="225" y1="45" x2="225" y2="122" stroke="#82c4ff" stroke-width="2.2"/>
          <text x="225" y="136" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">估计阈值 ĉ (最小正例)</text>
          <!-- 负样本点与正样本点 -->
          <circle cx="55" cy="88" r="5" fill="#94a3b8"/><circle cx="88" cy="88" r="5" fill="#94a3b8"/>
          <circle cx="225" cy="88" r="6" fill="#60a5fa" stroke="#fff" stroke-width="1.2"/>
          <circle cx="275" cy="88" r="5" fill="#60a5fa"/><circle cx="330" cy="88" r="5" fill="#60a5fa"/>
          <text x="200" y="156" text-anchor="middle" fill="#93c5fd" font-size="10">若误差超过 ε，n 次采样必全漏掉前缘区 E_ε（失败概率 ≤ (1−ε)ⁿ ≤ e^(−εn)）</text>
        </svg>
        <div class="kb-diagram-cap">图解：只要令漏掉危险带 E_ε 的概率上界 e^(−εn) ≤ δ，即可解出所需样本量 n ≥ (1/ε)·ln(1/δ)。</div>
      </div>
    `,
    cart_split_tree: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 185" aria-label="CART 决策树 6 条贷款样本基尼切分对比示意图">
          <!-- 根节点 D -->
          <rect x="115" y="10" width="170" height="46" rx="7" fill="#132544" stroke="#82c4ff" stroke-width="1.5"/>
          <text x="200" y="28" text-anchor="middle" fill="#fff" font-size="11" font-weight="700">根节点 D (6人：3批 / 3拒)</text>
          <text x="200" y="45" text-anchor="middle" fill="#ffcf99" font-size="10.5">初始 Gini(D) = 1 − (0.5²+0.5²) = 0.500</text>
          <!-- 分裂箭头 -->
          <line x1="160" y1="56" x2="95" y2="96" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="240" y1="56" x2="305" y2="96" stroke="#8fe9c7" stroke-width="1.8"/>
          <text x="106" y="78" fill="#8fe9c7" font-size="10" font-weight="600">月收入 &lt; 8k</text>
          <text x="248" y="78" fill="#8fe9c7" font-size="10" font-weight="600">月收入 ≥ 8k</text>
          <!-- 左子节点 D_L -->
          <rect x="16" y="96" width="158" height="52" rx="7" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.5"/>
          <text x="95" y="114" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">左叶 D_L (2人：0批 / 2拒)</text>
          <text x="95" y="130" text-anchor="middle" fill="#cbd5e1" font-size="10">[4k拒, 6k拒] → 100% 纯净</text>
          <text x="95" y="143" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="600">Gini(D_L) = 0.000</text>
          <!-- 右子节点 D_R -->
          <rect x="226" y="96" width="158" height="52" rx="7" fill="#162846" stroke="#60a5fa" stroke-width="1.5"/>
          <text x="305" y="114" text-anchor="middle" fill="#93c5fd" font-size="11" font-weight="700">右叶 D_R (4人：3批 / 1拒)</text>
          <text x="305" y="130" text-anchor="middle" fill="#cbd5e1" font-size="10">[8k批, 9k拒, 11k批, 14k批]</text>
          <text x="305" y="143" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="600">Gini(D_R) = 1−(0.75²+0.25²) = 0.375</text>
          <!-- 底部汇总 -->
          <text x="200" y="172" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">加权 Gini_split = (2/6)×0 + (4/6)×0.375 = 0.250（较根节点大幅下降 ΔGini = 0.250）</text>
        </svg>
        <div class="kb-diagram-cap">图解：CART 枚举候选切分阈值，挑选使左右子叶加权基尼不纯度最小的切分点。</div>
      </div>
    `,
    rf_oob_voting: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 182" aria-label="随机森林双重随机去相关与方差底线对比示意图">
          <!-- 左侧：普通 Bagging (高相关 ρ=0.80) -->
          <rect x="14" y="14" width="176" height="145" rx="7" fill="#1a1626" stroke="#f87171" stroke-opacity="0.6"/>
          <text x="102" y="32" text-anchor="middle" fill="#fca5a5" font-size="11" font-weight="700">普通 Bagging (每次看全特征 M)</text>
          <text x="102" y="50" text-anchor="middle" fill="#cbd5e1" font-size="10">强特征垄断所有树的根节点</text>
          <circle cx="52" cy="76" r="13" fill="#3b1d2e" stroke="#f87171"/><text x="52" y="80" text-anchor="middle" fill="#fff" font-size="9.5">树1</text>
          <circle cx="102" cy="76" r="13" fill="#3b1d2e" stroke="#f87171"/><text x="102" y="80" text-anchor="middle" fill="#fff" font-size="9.5">树2</text>
          <circle cx="152" cy="76" r="13" fill="#3b1d2e" stroke="#f87171"/><text x="152" y="80" text-anchor="middle" fill="#fff" font-size="9.5">树B</text>
          <text x="102" y="108" text-anchor="middle" fill="#ffcf99" font-size="10.5" font-weight="600">树间高度雷同：相关系数 ρ = 0.80</text>
          <text x="102" y="126" text-anchor="middle" fill="#fca5a5" font-size="10.5">100 棵树总方差 = 0.80 + 0.20/100</text>
          <text x="102" y="144" text-anchor="middle" fill="#fff" font-size="11" font-weight="700">Var = 0.8020 (卡在底线 0.80)</text>

          <!-- 右侧：随机森林 (低相关 ρ=0.25) -->
          <rect x="210" y="14" width="176" height="145" rx="7" fill="#0d2629" stroke="#8fe9c7" stroke-opacity="0.8"/>
          <text x="298" y="32" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">随机森林 (每次仅抽 m=√M 特征)</text>
          <text x="298" y="50" text-anchor="middle" fill="#cbd5e1" font-size="10">迫使不同树从不同特征切分</text>
          <circle cx="248" cy="76" r="13" fill="#13382c" stroke="#8fe9c7"/><text x="248" y="80" text-anchor="middle" fill="#fff" font-size="9.5">树1</text>
          <circle cx="298" cy="76" r="13" fill="#1e3a66" stroke="#82c4ff"/><text x="298" y="80" text-anchor="middle" fill="#fff" font-size="9.5">树2</text>
          <circle cx="348" cy="76" r="13" fill="#312e59" stroke="#c4b5fd"/><text x="348" y="80" text-anchor="middle" fill="#fff" font-size="9.5">树B</text>
          <text x="298" y="108" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="600">各树去相关：相关系数 ρ = 0.25</text>
          <text x="298" y="126" text-anchor="middle" fill="#93c5fd" font-size="10.5">100 棵树总方差 = 0.25 + 0.75/100</text>
          <text x="298" y="144" text-anchor="middle" fill="#fff" font-size="11" font-weight="700">Var = 0.2575 (方差压低 74%)</text>
          <text x="200" y="174" text-anchor="middle" fill="#cbd5e1" font-size="10">方差公式 Var = ρ·σ² + (1−ρ)σ²/B：只有降低相关性 ρ，才能压低第一项不可约底线</text>
        </svg>
        <div class="kb-diagram-cap">图解：随机特征子空间通过打散各树根节点特征，大幅降低树间相关性 ρ，突破了单纯 Bagging 的方差瓶颈。</div>
      </div>
    `,
    gbdt_residual_step: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 180" aria-label="GBDT 函数空间残差拟合与步长收缩递推示意图">
          <text x="200" y="17" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">3 套房产样本：#1(50㎡, y=10) · #2(80㎡, y=20) · #3(120㎡, y=30)</text>
          <!-- 第 0 轮 F0 -->
          <rect x="14" y="30" width="110" height="118" rx="7" fill="#13223b" stroke="#60a5fa"/>
          <text x="69" y="48" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">① 初始模型 F₀</text>
          <text x="69" y="66" text-anchor="middle" fill="#fff" font-size="10.5">全猜均值 20.0</text>
          <text x="69" y="88" text-anchor="middle" fill="#fca5a5" font-size="10">残差 r₁ = −10.0</text>
          <text x="69" y="104" text-anchor="middle" fill="#cbd5e1" font-size="10">残差 r₂ = 0.0</text>
          <text x="69" y="120" text-anchor="middle" fill="#8fe9c7" font-size="10">残差 r₃ = +10.0</text>
          <text x="69" y="139" text-anchor="middle" fill="#ffcf99" font-size="10" font-weight="600">总损失 L₀ = 100.0</text>

          <text x="135" y="92" text-anchor="middle" fill="#82c4ff" font-size="13" font-weight="700">→</text>

          <!-- 第 1 棵残差树 h1 -->
          <rect x="146" y="30" width="114" height="118" rx="7" fill="#162846" stroke="#ffcf99"/>
          <text x="203" y="48" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">② 新树 h₁ 拟合残差</text>
          <text x="203" y="66" text-anchor="middle" fill="#cbd5e1" font-size="10">按 x ≥ 100㎡ 二分</text>
          <text x="203" y="88" text-anchor="middle" fill="#fff" font-size="10">左叶(&lt;100): 均值 −5.0</text>
          <text x="203" y="106" text-anchor="middle" fill="#fff" font-size="10">右叶(≥100): 均值 +10.0</text>
          <text x="203" y="132" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="600">乘学习率 ν = 0.5</text>

          <text x="270" y="92" text-anchor="middle" fill="#8fe9c7" font-size="13" font-weight="700">→</text>

          <!-- 更新后模型 F1 -->
          <rect x="280" y="30" width="106" height="118" rx="7" fill="#0d2922" stroke="#8fe9c7"/>
          <text x="333" y="48" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">③ 更新 F₁ = F₀+0.5h₁</text>
          <text x="333" y="72" text-anchor="middle" fill="#fff" font-size="10">#1 预测: 17.5 (真10)</text>
          <text x="333" y="90" text-anchor="middle" fill="#fff" font-size="10">#2 预测: 17.5 (真20)</text>
          <text x="333" y="108" text-anchor="middle" fill="#fff" font-size="10">#3 预测: 25.0 (真30)</text>
          <text x="333" y="139" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">总损失 L₁ = 43.75</text>

          <text x="200" y="168" text-anchor="middle" fill="#93c5fd" font-size="10">一轮浅树累加后总平方误差下降 56.25%，剩余残差 (−7.5, +2.5, +5.0) 交由第 2 棵树继续修补</text>
        </svg>
        <div class="kb-diagram-cap">图解：GBDT 每棵新树只负责拟合前面模型留下的负梯度（残差），再以小步长 ν 累加逼近真值。</div>
      </div>
    `,
    xgb_second_order: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 186" aria-label="XGBoost 二阶泰勒最优叶权重与分裂净收益计算示意图">
          <!-- 父节点 -->
          <rect x="105" y="8" width="190" height="48" rx="7" fill="#132544" stroke="#82c4ff" stroke-width="1.5"/>
          <text x="200" y="25" text-anchor="middle" fill="#fff" font-size="11" font-weight="700">父节点 (G = 4.0, H = 8.0) ｜ λ = 1.0</text>
          <text x="200" y="43" text-anchor="middle" fill="#93c5fd" font-size="10">不分裂叶权重 w* = −4/(8+1) = −0.444 ｜ 质量分 S_父 = 16/9 ≈ 1.778</text>
          <!-- 分裂连线 -->
          <line x1="160" y1="56" x2="95" y2="92" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="240" y1="56" x2="305" y2="92" stroke="#8fe9c7" stroke-width="1.8"/>
          <!-- 左子叶 -->
          <rect x="14" y="92" width="162" height="52" rx="7" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.5"/>
          <text x="95" y="109" text-anchor="middle" fill="#8fe9c7" font-size="10.8" font-weight="700">左子叶 (G_L = 6.0, H_L = 4.0)</text>
          <text x="95" y="124" text-anchor="middle" fill="#fff" font-size="10">最优权重 w_L* = −6/(4+1) = −1.20</text>
          <text x="95" y="138" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="600">质量分 S_L = 36/5 = 7.200</text>
          <!-- 右子叶 -->
          <rect x="224" y="92" width="162" height="52" rx="7" fill="#162846" stroke="#60a5fa" stroke-width="1.5"/>
          <text x="305" y="109" text-anchor="middle" fill="#93c5fd" font-size="10.8" font-weight="700">右子叶 (G_R = −2.0, H_R = 4.0)</text>
          <text x="305" y="124" text-anchor="middle" fill="#fff" font-size="10">最优权重 w_R* = +2/(4+1) = +0.40</text>
          <text x="305" y="138" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="600">质量分 S_R = 4/5 = 0.800</text>
          <!-- 底部净收益判定 -->
          <rect x="24" y="152" width="352" height="26" rx="5" fill="#17233b" stroke="#ffcf99"/>
          <text x="200" y="169" text-anchor="middle" fill="#8fe9c7" font-size="10.8" font-weight="700">净分裂收益 Gain = 0.5×(7.200 + 0.800 − 1.778) − γ(2.0) = +1.111 &gt; 0 ⇒ 允许分裂</text>
        </svg>
        <div class="kb-diagram-cap">图解：XGBoost 用一阶梯度 G 和二阶导 H 直接写出叶权重闭式解与结构质量分，扣除新增叶子成本 γ 后一步判定分裂收益。</div>
      </div>
    `,
    svm_margin: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 225" aria-label="硬间隔线性 SVM 三个样本点最大间隔分界线与支持向量示意图">
          <defs>
            <marker id="arr-svm" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
              <path d="M0,0 L6,3 L0,6 Z" fill="#64748b"/>
            </marker>
          </defs>
          <!-- 坐标轴：原点 (40,190)，每单位 40px -->
          <line x1="40" y1="190" x2="355" y2="190" stroke="#475569" stroke-width="1.2" marker-end="url(#arr-svm)"/>
          <line x1="40" y1="190" x2="40" y2="16" stroke="#475569" stroke-width="1.2" marker-end="url(#arr-svm)"/>
          <text x="360" y="194" fill="#94a3b8" font-size="11">x₁</text>
          <text x="24" y="20" fill="#94a3b8" font-size="11">x₂</text>
          <!-- 刻度 1..5 -->
          <text x="80" y="204" fill="#64748b" font-size="10" text-anchor="middle">1</text>
          <text x="120" y="204" fill="#64748b" font-size="10" text-anchor="middle">2</text>
          <text x="160" y="204" fill="#64748b" font-size="10" text-anchor="middle">3</text>
          <text x="200" y="204" fill="#64748b" font-size="10" text-anchor="middle">4</text>
          <text x="30" y="154" fill="#64748b" font-size="10" text-anchor="end">1</text>
          <text x="30" y="114" fill="#64748b" font-size="10" text-anchor="end">2</text>
          <text x="30" y="74" fill="#64748b" font-size="10" text-anchor="end">3</text>
          <!-- 间隔缓冲带阴影 (x1+x2=2 到 x1+x2=6) -->
          <polygon points="40,110 120,190 265,190 95,20 40,20" fill="#38bdf8" fill-opacity="0.08"/>
          <!-- 负类间隔边界 f(x)=-1 (x1+x2=2): (0,2)->(40,110) 到 (2,0)->(120,190) -->
          <line x1="40" y1="110" x2="120" y2="190" stroke="#ffcf99" stroke-width="1.4" stroke-dasharray="5 4"/>
          <text x="124" y="182" fill="#ffcf99" font-size="10">f(x) = −1</text>
          <!-- 正类间隔边界 f(x)=+1 (x1+x2=6): (1.75,4.25)->(110,20) 到 (4.5,1.5)->(220,130) -->
          <line x1="110" y1="20" x2="250" y2="160" stroke="#82c4ff" stroke-width="1.4" stroke-dasharray="5 4"/>
          <text x="232" y="140" fill="#82c4ff" font-size="10">f(x) = +1</text>
          <!-- 最优分界超平面 f(x)=0 (x1+x2=4): (0,4)->(40,30) 到 (4,0)->(200,190) -->
          <line x1="40" y1="30" x2="200" y2="190" stroke="#8fe9c7" stroke-width="2.4"/>
          <text x="168" y="176" fill="#8fe9c7" font-size="11" font-weight="600">f(x)=0 (x₁+x₂=4)</text>
          <!-- AB 连线与中点 M(2,2)->(120,110) -->
          <line x1="80" y1="150" x2="160" y2="70" stroke="#e2e8f0" stroke-width="1.2" stroke-dasharray="2 2"/>
          <circle cx="120" cy="110" r="3" fill="#8fe9c7"/>
          <text x="126" y="114" fill="#8fe9c7" font-size="10">中点 M(2,2) · 总间隔 2√2</text>
          <!-- 负类支持向量 B(1,1)->(80,150) -->
          <circle cx="80" cy="150" r="9" fill="none" stroke="#ffcf99" stroke-width="1.6"/>
          <circle cx="80" cy="150" r="4.5" fill="#ffcf99"/>
          <text x="52" y="169" fill="#ffcf99" font-size="10.5" font-weight="600">B(1,1) [负类支持向量]</text>
          <!-- 正类支持向量 A(3,3)->(160,70) -->
          <circle cx="160" cy="70" r="9" fill="none" stroke="#82c4ff" stroke-width="1.6"/>
          <circle cx="160" cy="70" r="4.5" fill="#82c4ff"/>
          <text x="135" y="54" fill="#82c4ff" font-size="10.5" font-weight="600">A(3,3) [正类支持向量]</text>
          <!-- 正类非支持向量 D(4,3)->(200,70) -->
          <circle cx="200" cy="70" r="4.5" fill="#60a5fa" opacity="0.85"/>
          <text x="210" y="74" fill="#cbd5e1" font-size="10.5">D(4,3) [f=+1.5，边界外]</text>
        </svg>
        <div class="kb-diagram-cap">图解：分界线 x₁+x₂=4 垂直平分最近异类点连线 AB，A(3,3) 与 B(1,1) 恰踩在 f(x)=±1 虚线边界上；D(4,3) 位于边界外侧，不参与决定分界线。</div>
      </div>
    `,
    lgbm_goss_flow: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 410 198" aria-label="LightGBM GOSS 10样本单边梯度采样与权重放大流程图">
          <!-- 顶部：10条按 |g| 排序样本 -->
          <text x="205" y="16" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">第 1 步：10 条样本按梯度绝对值 |g_i| 从大到小排序（真实总和 G_true = 11.6）</text>
          <!-- 前 2 条高梯度 A -->
          <rect x="14" y="25" width="36" height="32" rx="4" fill="#1e3a66" stroke="#82c4ff" stroke-width="1.5"/>
          <text x="32" y="38" text-anchor="middle" fill="#82c4ff" font-size="9.5" font-weight="700">#1</text>
          <text x="32" y="51" text-anchor="middle" fill="#fff" font-size="10">5.0</text>
          <rect x="53" y="25" width="36" height="32" rx="4" fill="#1e3a66" stroke="#82c4ff" stroke-width="1.5"/>
          <text x="71" y="38" text-anchor="middle" fill="#82c4ff" font-size="9.5" font-weight="700">#2</text>
          <text x="71" y="51" text-anchor="middle" fill="#fff" font-size="10">4.0</text>
          <!-- 后 8 条低梯度 (其中 #5, #8 被抽中) -->
          <rect x="96" y="25" width="34" height="32" rx="4" fill="#111c30" stroke="#334664" stroke-dasharray="2 2"/>
          <text x="113" y="38" text-anchor="middle" fill="#64748b" font-size="9">#3</text>
          <text x="113" y="51" text-anchor="middle" fill="#64748b" font-size="9.5">0.5</text>
          <rect x="133" y="25" width="34" height="32" rx="4" fill="#111c30" stroke="#334664" stroke-dasharray="2 2"/>
          <text x="150" y="38" text-anchor="middle" fill="#64748b" font-size="9">#4</text>
          <text x="150" y="51" text-anchor="middle" fill="#64748b" font-size="9.5">0.5</text>
          <rect x="170" y="25" width="36" height="32" rx="4" fill="#13382c" stroke="#8fe9c7" stroke-width="1.5"/>
          <text x="188" y="38" text-anchor="middle" fill="#8fe9c7" font-size="9.5" font-weight="700">#5 抽</text>
          <text x="188" y="51" text-anchor="middle" fill="#fff" font-size="10">0.4</text>
          <rect x="209" y="25" width="34" height="32" rx="4" fill="#111c30" stroke="#334664" stroke-dasharray="2 2"/>
          <text x="226" y="38" text-anchor="middle" fill="#64748b" font-size="9">#6</text>
          <text x="226" y="51" text-anchor="middle" fill="#64748b" font-size="9.5">0.4</text>
          <rect x="246" y="25" width="34" height="32" rx="4" fill="#111c30" stroke="#334664" stroke-dasharray="2 2"/>
          <text x="263" y="38" text-anchor="middle" fill="#64748b" font-size="9">#7</text>
          <text x="263" y="51" text-anchor="middle" fill="#64748b" font-size="9.5">0.3</text>
          <rect x="283" y="25" width="36" height="32" rx="4" fill="#13382c" stroke="#8fe9c7" stroke-width="1.5"/>
          <text x="301" y="38" text-anchor="middle" fill="#8fe9c7" font-size="9.5" font-weight="700">#8 抽</text>
          <text x="301" y="51" text-anchor="middle" fill="#fff" font-size="10">0.2</text>
          <rect x="322" y="25" width="34" height="32" rx="4" fill="#111c30" stroke="#334664" stroke-dasharray="2 2"/>
          <text x="339" y="38" text-anchor="middle" fill="#64748b" font-size="9">#9</text>
          <text x="339" y="51" text-anchor="middle" fill="#64748b" font-size="9.5">0.2</text>
          <rect x="359" y="25" width="36" height="32" rx="4" fill="#111c30" stroke="#334664" stroke-dasharray="2 2"/>
          <text x="377" y="38" text-anchor="middle" fill="#64748b" font-size="9">#10</text>
          <text x="377" y="51" text-anchor="middle" fill="#64748b" font-size="9.5">0.1</text>

          <!-- 第 2 步分流框 -->
          <rect x="14" y="76" width="155" height="50" rx="6" fill="#102240" stroke="#82c4ff"/>
          <text x="91" y="95" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="600">高梯度集 A (前 a=20%，2条)</text>
          <text x="91" y="114" text-anchor="middle" fill="#fff" font-size="11">原样保留：5.0 + 4.0 = 9.0</text>

          <rect x="185" y="76" width="210" height="50" rx="6" fill="#0d2922" stroke="#8fe9c7"/>
          <text x="290" y="95" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="600">低梯度抽样集 B (抽 b=20%，2条)</text>
          <text x="290" y="114" text-anchor="middle" fill="#fff" font-size="11">乘补偿权重 (1−0.2)/0.2=4：(0.4+0.2)×4 = 2.4</text>

          <!-- 第 3 步汇总框 -->
          <rect x="45" y="142" width="320" height="42" rx="7" fill="#17233b" stroke="#ffcf99"/>
          <text x="205" y="160" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">仅扫描 4 条样本的 GOSS 估计总和：G_tilde = 9.0 + 2.4 = 11.4</text>
          <text x="205" y="176" text-anchor="middle" fill="#cbd5e1" font-size="10">对比全量 10 条样本真值 G_true = 11.6（省去 60% 扫描，误差仅 0.2）</text>
        </svg>
        <div class="kb-diagram-cap">图解：高梯度样本 #1、#2 全留锁住主要误差；后 8 条低梯度样本仅抽 #5、#8 并乘补偿系数 4，即可还原整体梯度统计。</div>
      </div>
    `,
    vc_interval_1d: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 185" aria-label="一维单区间分类器 VC 维等于 2 的打散与不可打散证明图">
          <!-- 左栏：m=2 全部 4 种均可被单区间 [a,b] 打散 -->
          <text x="102" y="17" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="600">m = 2 个点 (x₁=1, x₂=3)：4 种标签全可打散</text>
          <!-- (1) (-, -) -->
          <line x1="20" y1="42" x2="184" y2="42" stroke="#475569"/>
          <circle cx="65" cy="42" r="5" fill="#f87171"/><circle cx="135" cy="42" r="5" fill="#f87171"/>
          <rect x="155" y="34" width="22" height="16" rx="3" fill="#8fe9c7" fill-opacity="0.22" stroke="#8fe9c7"/>
          <text x="22" y="37" fill="#94a3b8" font-size="9.5">(−, −)</text>
          <!-- (2) (+, -) -->
          <line x1="20" y1="78" x2="184" y2="78" stroke="#475569"/>
          <rect x="48" y="70" width="36" height="16" rx="3" fill="#8fe9c7" fill-opacity="0.22" stroke="#8fe9c7"/>
          <circle cx="65" cy="78" r="5" fill="#60a5fa"/><circle cx="135" cy="78" r="5" fill="#f87171"/>
          <text x="22" y="73" fill="#94a3b8" font-size="9.5">(+, −)</text>
          <!-- (3) (-, +) -->
          <line x1="20" y1="114" x2="184" y2="114" stroke="#475569"/>
          <rect x="118" y="106" width="36" height="16" rx="3" fill="#8fe9c7" fill-opacity="0.22" stroke="#8fe9c7"/>
          <circle cx="65" cy="114" r="5" fill="#f87171"/><circle cx="135" cy="114" r="5" fill="#60a5fa"/>
          <text x="22" y="109" fill="#94a3b8" font-size="9.5">(−, +)</text>
          <!-- (4) (+, +) -->
          <line x1="20" y1="150" x2="184" y2="150" stroke="#475569"/>
          <rect x="48" y="142" width="106" height="16" rx="3" fill="#8fe9c7" fill-opacity="0.22" stroke="#8fe9c7"/>
          <circle cx="65" cy="150" r="5" fill="#60a5fa"/><circle cx="135" cy="150" r="5" fill="#60a5fa"/>
          <text x="22" y="145" fill="#94a3b8" font-size="9.5">(+, +)</text>
          <text x="102" y="175" text-anchor="middle" fill="#8fe9c7" font-size="10">Π_H(2) = 4 = 2² ⇒ VC 维 h ≥ 2</text>

          <line x1="200" y1="12" x2="200" y2="176" stroke="#1e293b" stroke-dasharray="3 3"/>

          <!-- 右栏：m=3 面对 (+, -, +) 无法实现 -->
          <text x="302" y="17" text-anchor="middle" fill="#ffcf99" font-size="11" font-weight="600">m = 3 个有序点 (x₁ &lt; x₂ &lt; x₃)：无法打散</text>
          <line x1="218" y1="92" x2="386" y2="92" stroke="#475569" stroke-width="1.3"/>
          <!-- 试图包住 x1 和 x3 的连续区间 [a, b] -->
          <rect x="234" y="74" width="136" height="36" rx="5" fill="#ef4444" fill-opacity="0.15" stroke="#f87171" stroke-width="1.5" stroke-dasharray="4 3"/>
          <text x="302" y="66" text-anchor="middle" fill="#fca5a5" font-size="10">任何包住 x₁、x₃ 的连续区间 [a, b]</text>
          <circle cx="252" cy="92" r="6" fill="#60a5fa"/>
          <text x="252" y="122" text-anchor="middle" fill="#82c4ff" font-size="10.5">x₁ (+)</text>
          <circle cx="302" cy="92" r="6" fill="#f87171" stroke="#fff" stroke-width="1.2"/>
          <text x="302" y="122" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="700">x₂ (要求 −，必被误包为 +)</text>
          <circle cx="352" cy="92" r="6" fill="#60a5fa"/>
          <text x="352" y="122" text-anchor="middle" fill="#82c4ff" font-size="10.5">x₃ (+)</text>
          <text x="302" y="152" text-anchor="middle" fill="#cbd5e1" font-size="10">因 a ≤ x₁ &lt; x₂ &lt; x₃ ≤ b，(+ , − , +) 永不可实现</text>
          <text x="302" y="175" text-anchor="middle" fill="#ffcf99" font-size="10">Π_H(3) = 7 &lt; 2³ ⇒ VC 维 h = 2</text>
        </svg>
        <div class="kb-diagram-cap">图解：单区间 [a,b] 能实现 2 个点的全部 4 种正负组合，但面对任意 3 个有序点都无法实现“两头正、中间负”，故 VC 维严格等于 2。</div>
      </div>
    `,
    hmm_viterbi_grid: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="HMM 2天观测序列 Viterbi 动态规划最优路径示意图">
          <text x="200" y="16" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">观测序列：t=1「散步」 → t=2「打扫」 ｜ 隐藏状态：晴 / 雨</text>
          <!-- t=1 晴 -->
          <rect x="28" y="34" width="128" height="44" rx="7" fill="#132544" stroke="#82c4ff" stroke-width="1.5"/>
          <text x="92" y="52" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">t=1 晴 (δ₁=0.36)</text>
          <text x="92" y="68" text-anchor="middle" fill="#cbd5e1" font-size="10">π(0.6) × B(晴→散步 0.6)</text>
          <!-- t=1 雨 -->
          <rect x="28" y="102" width="128" height="44" rx="7" fill="#13223b" stroke="#64748b"/>
          <text x="92" y="120" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">t=1 雨 (δ₁=0.04)</text>
          <text x="92" y="136" text-anchor="middle" fill="#94a3b8" font-size="10">π(0.4) × B(雨→散步 0.1)</text>
          <!-- 转移连线 -->
          <line x1="156" y1="56" x2="238" y2="56" stroke="#475569" stroke-dasharray="3 3"/>
          <line x1="156" y1="56" x2="238" y2="124" stroke="#8fe9c7" stroke-width="2.4"/>
          <line x1="156" y1="124" x2="238" y2="124" stroke="#475569" stroke-dasharray="3 3"/>
          <text x="197" y="48" text-anchor="middle" fill="#64748b" font-size="9.5">0.36×0.7×0.1</text>
          <text x="206" y="85" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">0.36×0.3×0.5</text>
          <!-- t=2 晴 -->
          <rect x="238" y="34" width="136" height="44" rx="7" fill="#13223b" stroke="#64748b"/>
          <text x="306" y="52" text-anchor="middle" fill="#94a3b8" font-size="11">t=2 晴 (δ₂=0.0252)</text>
          <text x="306" y="68" text-anchor="middle" fill="#64748b" font-size="10">来自晴：0.0252 &gt; 雨0.0016</text>
          <!-- t=2 雨 (胜出) -->
          <rect x="238" y="102" width="136" height="44" rx="7" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.8"/>
          <text x="306" y="120" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">t=2 雨 (δ₂=0.0540 ★)</text>
          <text x="306" y="136" text-anchor="middle" fill="#d1fae5" font-size="10">回溯最优路径：晴 → 雨</text>
          <text x="200" y="165" text-anchor="middle" fill="#ffdfae" font-size="10">每步只保留到达各状态的最大局部得分与前驱指针，复杂度从 O(Nᵀ) 降至 O(T·N²)</text>
        </svg>
        <div class="kb-diagram-cap">图解：Viterbi 算法按时间步递推记录到达每个状态的最大概率与回溯指针，最终从终点倒推出全局最优隐藏路径。</div>
      </div>
    `,
    crf_global_norm: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="CRF 线性链全局打分与配分函数归一化示意图">
          <text x="200" y="16" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">输入观测序列 x = [x₁, x₂] ｜ 枚举全部 4 条标签路径计算非负势函数 exp(Score)</text>
          <rect x="20" y="30" width="84" height="30" rx="5" fill="#132544" stroke="#82c4ff"/><text x="62" y="49" text-anchor="middle" fill="#fff" font-size="10.5">(N, N): e⁰ = 1.00</text>
          <rect x="112" y="30" width="88" height="30" rx="5" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.8"/><text x="156" y="49" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">(N, V): e³ = 20.09</text>
          <rect x="208" y="30" width="84" height="30" rx="5" fill="#132544" stroke="#64748b"/><text x="250" y="49" text-anchor="middle" fill="#cbd5e1" font-size="10.5">(V, N): e¹ = 2.72</text>
          <rect x="300" y="30" width="82" height="30" rx="5" fill="#132544" stroke="#64748b"/><text x="341" y="49" text-anchor="middle" fill="#cbd5e1" font-size="10.5">(V, V): e⁰ = 1.00</text>
          <!-- 配分函数汇总 -->
          <line x1="62" y1="60" x2="200" y2="88" stroke="#475569"/>
          <line x1="156" y1="60" x2="200" y2="88" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="250" y1="60" x2="200" y2="88" stroke="#475569"/>
          <line x1="341" y1="60" x2="200" y2="88" stroke="#475569"/>
          <rect x="75" y="88" width="250" height="32" rx="6" fill="#17233b" stroke="#ffcf99"/>
          <text x="200" y="108" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">全局配分函数 Z(x) = 1.00 + 20.09 + 2.72 + 1.00 = 24.81</text>
          <!-- 输出结果 -->
          <rect x="45" y="132" width="310" height="30" rx="6" fill="#0d2922" stroke="#8fe9c7"/>
          <text x="200" y="151" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">条件概率 P((N, V) | x) = 20.09 / 24.81 ≈ 81.0%（消除局部标记偏置）</text>
        </svg>
        <div class="kb-diagram-cap">图解：CRF 把整条序列的节点特征与边转移得分累加后在所有路径上做一次全局指数归一化，避免了局部转移概率偏置。</div>
      </div>
    `,
    tsne_t_tail: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="t-SNE 低维长尾 Student-t 分布与高斯分布衰减对比示意图">
          <text x="200" y="16" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">为什么低维改用 Student-t 分布能缓解“拥挤问题”？（比较 d=1 与 d=3）</text>
          <!-- 高斯 SNE 栏 -->
          <rect x="14" y="28" width="176" height="114" rx="7" fill="#1a1626" stroke="#f87171" stroke-opacity="0.7"/>
          <text x="102" y="46" text-anchor="middle" fill="#fca5a5" font-size="11" font-weight="700">高斯内核 exp(−d²)</text>
          <text x="102" y="68" text-anchor="middle" fill="#fff" font-size="10.5">近距离 d=1：e⁻¹ ≈ 0.3679</text>
          <text x="102" y="88" text-anchor="middle" fill="#fff" font-size="10.5">中远距离 d=3：e⁻⁹ ≈ 0.000123</text>
          <text x="102" y="114" text-anchor="middle" fill="#ffcf99" font-size="11" font-weight="700">衰减倍比：约 2,981 倍</text>
          <text x="102" y="131" text-anchor="middle" fill="#fca5a5" font-size="9.5">中等距离点全被压到极小相似度</text>
          <!-- Student-t 栏 -->
          <rect x="210" y="28" width="176" height="114" rx="7" fill="#0d2629" stroke="#8fe9c7" stroke-opacity="0.8"/>
          <text x="298" y="46" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">Student-t 长尾 (1+d²)⁻¹</text>
          <text x="298" y="68" text-anchor="middle" fill="#fff" font-size="10.5">近距离 d=1：1/(1+1) = 0.500</text>
          <text x="298" y="88" text-anchor="middle" fill="#fff" font-size="10.5">中远距离 d=3：1/(1+9) = 0.100</text>
          <text x="298" y="114" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">衰减倍比：仅 5 倍</text>
          <text x="298" y="131" text-anchor="middle" fill="#d1fae5" font-size="9.5">允许远点放得更远、不挤撞中心</text>
          <text x="200" y="164" text-anchor="middle" fill="#93c5fd" font-size="10">用二维的“更大几何间距”去匹配高维中等相似度，自动把不同类簇推开</text>
        </svg>
        <div class="kb-diagram-cap">图解：Student-t 分布的平方反比长尾在高维与低维维度失配时提供了充足的排斥缓冲空间，使不同簇在 2D 平面清晰分离。</div>
      </div>
    `,
    ql_td_step: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="Q-Learning 时序差分单步离策略更新示意图">
          <rect x="18" y="40" width="94" height="58" rx="7" fill="#132544" stroke="#82c4ff" stroke-width="1.5"/>
          <text x="65" y="62" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">当前状态 s₀</text>
          <text x="65" y="82" text-anchor="middle" fill="#fff" font-size="10.5">旧 Q(s₀,a₁) = 4.0</text>
          <line x1="112" y1="69" x2="210" y2="69" stroke="#8fe9c7" stroke-width="2"/>
          <text x="161" y="56" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">动作 a₁ · 奖励 r = 2</text>
          <rect x="210" y="30" width="170" height="78" rx="7" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.5"/>
          <text x="295" y="50" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">下一状态 s₁</text>
          <text x="295" y="69" text-anchor="middle" fill="#cbd5e1" font-size="10">可选动作：Q(s₁,b₁)=6, Q(s₁,b₂)=10</text>
          <text x="295" y="90" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="700">离策略贪心取 max = 10.0</text>
          <rect x="24" y="120" width="352" height="36" rx="6" fill="#17233b" stroke="#ffcf99"/>
          <text x="200" y="136" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">TD 目标 = r + γ·max Q = 2 + 0.9×10 = 11.0 ｜ TD 误差 = 11.0 − 4.0 = +7.0</text>
          <text x="200" y="151" text-anchor="middle" fill="#8fe9c7" font-size="10.5">按 α = 0.5 原地修正：新 Q(s₀,a₁) = 4.0 + 0.5 × 7.0 = 7.5</text>
        </svg>
        <div class="kb-diagram-cap">图解：Q-Learning 无需等整局结束，单步交互后即用下一状态最大 Q 值构成 TD 目标，向最优贝尔曼方程逼近。</div>
      </div>
    `,
    ppo_clip_curve: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="PPO 裁剪代理目标函数在正优势与负优势下的截断区间示意图">
          <text x="200" y="16" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">裁剪阈值 ε = 0.2（安全概率比区间 [0.8, 1.2]）时的梯度截断机制</text>
          <!-- 左栏：好动作 A > 0 -->
          <rect x="14" y="28" width="180" height="114" rx="7" fill="#0d2629" stroke="#8fe9c7"/>
          <text x="104" y="46" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">好动作 (Â = +2.0 &gt; 0)</text>
          <text x="104" y="67" text-anchor="middle" fill="#fff" font-size="10">鼓励提高概率，但上限锁死在 1+ε = 1.2</text>
          <text x="104" y="88" text-anchor="middle" fill="#ffcf99" font-size="10.5">若 r_t = 1.5（已超 1.2）：</text>
          <text x="104" y="106" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">min(3.0, 2.4) = 2.4（常数平台）</text>
          <text x="104" y="128" text-anchor="middle" fill="#cbd5e1" font-size="9.5">梯度归零：不再继续推高该动作概率</text>
          <!-- 右栏：坏动作 A < 0 -->
          <rect x="206" y="28" width="180" height="114" rx="7" fill="#1e1726" stroke="#fca5a5"/>
          <text x="296" y="46" text-anchor="middle" fill="#fca5a5" font-size="11" font-weight="700">坏动作 (Â = −2.0 &lt; 0)</text>
          <text x="296" y="67" text-anchor="middle" fill="#fff" font-size="10">鼓励压低概率，但下限锁死在 1−ε = 0.8</text>
          <text x="296" y="88" text-anchor="middle" fill="#ffcf99" font-size="10.5">若 r_t = 0.5（已低于 0.8）：</text>
          <text x="296" y="106" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="700">min(−1.0, −1.6) = −1.6（常数平台）</text>
          <text x="296" y="128" text-anchor="middle" fill="#cbd5e1" font-size="9.5">梯度归零：不再一脚把概率踩到 0</text>
          <text x="200" y="164" text-anchor="middle" fill="#93c5fd" font-size="10">一阶裁剪移除过大更新的激励，使同一批轨迹可执行多轮 minibatch 更新</text>
        </svg>
        <div class="kb-diagram-cap">图解：当概率比超出 [1−ε, 1+ε] 时，min 取到被裁剪的常数平台，从而在无需二阶 KL 求解的条件下抑制策略剧烈跳变。</div>
      </div>
    `,
    scm_do_surgery: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="结构因果模型看到 P(Y|X) 与主动干预图手术 P(Y|do(X)) 对比示意图">
          <!-- 左栏：被动观测图 -->
          <rect x="14" y="16" width="176" height="142" rx="7" fill="#1a1626" stroke="#ffcf99" stroke-opacity="0.7"/>
          <text x="102" y="34" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">被动看到 P(Y=1 | X=1)</text>
          <circle cx="102" cy="60" r="14" fill="#312e59" stroke="#c4b5fd"/><text x="102" y="64" text-anchor="middle" fill="#fff" font-size="10">Z 季节</text>
          <circle cx="54" cy="108" r="14" fill="#1e3a66" stroke="#82c4ff"/><text x="54" y="112" text-anchor="middle" fill="#fff" font-size="10">X 短袖</text>
          <circle cx="150" cy="108" r="14" fill="#13382c" stroke="#8fe9c7"/><text x="150" y="112" text-anchor="middle" fill="#fff" font-size="10">Y 冰棒</text>
          <line x1="92" y1="71" x2="64" y2="96" stroke="#ffcf99" stroke-width="1.8"/>
          <line x1="112" y1="71" x2="140" y2="96" stroke="#ffcf99" stroke-width="1.8"/>
          <text x="102" y="142" text-anchor="middle" fill="#fca5a5" font-size="10">混杂后门路径：P(Y=1|X=1) = 0.725</text>
          <!-- 右栏：主动干预图手术 -->
          <rect x="210" y="16" width="176" height="142" rx="7" fill="#0d2629" stroke="#8fe9c7"/>
          <text x="298" y="34" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">主动干预 P(Y=1 | do(X=1))</text>
          <circle cx="298" cy="60" r="14" fill="#312e59" stroke="#c4b5fd"/><text x="298" y="64" text-anchor="middle" fill="#fff" font-size="10">Z 季节</text>
          <circle cx="250" cy="108" r="14" fill="#1e3a66" stroke="#8fe9c7" stroke-width="1.8"/><text x="250" y="112" text-anchor="middle" fill="#fff" font-size="10">do(X=1)</text>
          <circle cx="346" cy="108" r="14" fill="#13382c" stroke="#8fe9c7"/><text x="346" y="112" text-anchor="middle" fill="#fff" font-size="10">Y 冰棒</text>
          <line x1="288" y1="71" x2="260" y2="96" stroke="#ef4444" stroke-dasharray="3 3"/>
          <text x="270" y="84" text-anchor="middle" fill="#f87171" font-size="12" font-weight="700">✕</text>
          <line x1="308" y1="71" x2="336" y2="96" stroke="#8fe9c7" stroke-width="1.8"/>
          <text x="298" y="142" text-anchor="middle" fill="#8fe9c7" font-size="10">后门调整：P(Y=1|do(X=1)) = 0.450</text>
        </svg>
        <div class="kb-diagram-cap">图解：do(X=1) 在因果图上实施“图手术”切断父节点 Z→X 的箭头，从而剥离季节混杂、算出真正的干预后销量期望。</div>
      </div>
    `,
    turing_imitation_game: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="图灵测试三方电传隔离盲测与统计误判率评估示意图">
          <rect x="18" y="22" width="110" height="48" rx="7" fill="#132544" stroke="#82c4ff"/><text x="73" y="43" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">A：机器选手</text><text x="73" y="59" text-anchor="middle" fill="#cbd5e1" font-size="9.5">纯文本应答终端</text>
          <rect x="18" y="96" width="110" height="48" rx="7" fill="#13382c" stroke="#8fe9c7"/><text x="73" y="117" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">B：人类助手</text><text x="73" y="133" text-anchor="middle" fill="#cbd5e1" font-size="9.5">纯文本应答终端</text>
          <line x1="128" y1="46" x2="214" y2="78" stroke="#82c4ff" stroke-dasharray="4 3"/>
          <line x1="128" y1="120" x2="214" y2="88" stroke="#8fe9c7" stroke-dasharray="4 3"/>
          <rect x="160" y="20" width="8" height="126" rx="3" fill="#334664"/>
          <text x="164" y="158" text-anchor="middle" fill="#ffcf99" font-size="9.5">物理隔离墙（仅传字符）</text>
          <rect x="214" y="52" width="168" height="62" rx="7" fill="#17233b" stroke="#ffcf99"/>
          <text x="298" y="72" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">C：人类裁判盲测</text>
          <text x="298" y="90" text-anchor="middle" fill="#cbd5e1" font-size="10">5 分钟自由文本问答</text>
          <text x="298" y="105" text-anchor="middle" fill="#8fe9c7" font-size="9.5" font-weight="600">与图灵历史预测数字比较</text>
        </svg>
        <div class="kb-diagram-cap">图解：图灵用隔离电传终端剥离外貌与声音干扰，把“机器能否思考”转化为可重复的纯行为盲测统计问题。</div>
      </div>
    `,
    resolution_refutation: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="Robinson 一阶归结反演与最一般合一示意图">
          <rect x="14" y="14" width="176" height="36" rx="6" fill="#132544" stroke="#82c4ff"/><text x="102" y="36" text-anchor="middle" fill="#fff" font-size="10.5">子句 C₁：¬Human(x) ∨ Mortal(x)</text>
          <rect x="210" y="14" width="176" height="36" rx="6" fill="#132544" stroke="#82c4ff"/><text x="298" y="36" text-anchor="middle" fill="#fff" font-size="10.5">子句 C₂：Human(Socrates)</text>
          <line x1="102" y1="50" x2="178" y2="82" stroke="#8fe9c7" stroke-width="1.6"/>
          <line x1="298" y1="50" x2="222" y2="82" stroke="#8fe9c7" stroke-width="1.6"/>
          <rect x="108" y="82" width="184" height="34" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="103" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">合一 σ={x/Socrates} ⇒ Mortal(Socrates)</text>
          <rect x="14" y="128" width="150" height="32" rx="6" fill="#1e1726" stroke="#fca5a5"/><text x="89" y="148" text-anchor="middle" fill="#fca5a5" font-size="10.5">否定结论：¬Mortal(Socrates)</text>
          <line x1="200" y1="116" x2="255" y2="128" stroke="#ffcf99" stroke-width="1.6"/>
          <line x1="164" y1="144" x2="210" y2="144" stroke="#ffcf99" stroke-width="1.6"/>
          <rect x="210" y="128" width="176" height="32" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="298" y="148" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">归结导出空子句 □ ⇒ 原命题成立</text>
        </svg>
        <div class="kb-diagram-cap">图解：先将结论取反加入子句集，再通过“合一替换 + 互补文字消去”一步步归结出空子句 □ 完成反证。</div>
      </div>
    `,
    mycin_cf_combine: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="MYCIN 确定性因子同向证据叠加与目标驱动后向链示意图">
          <rect x="16" y="18" width="166" height="44" rx="6" fill="#132544" stroke="#82c4ff"/><text x="99" y="37" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">证据规则 1 (CF₁ = +0.60)</text><text x="99" y="53" text-anchor="middle" fill="#cbd5e1" font-size="9.5">革兰氏染色呈阴性支持感染 H</text>
          <rect x="218" y="18" width="166" height="44" rx="6" fill="#132544" stroke="#82c4ff"/><text x="301" y="37" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">证据规则 2 (CF₂ = +0.50)</text><text x="301" y="53" text-anchor="middle" fill="#cbd5e1" font-size="9.5">培养形态符合杆菌支持感染 H</text>
          <line x1="99" y1="62" x2="200" y2="96" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="301" y1="62" x2="200" y2="96" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="50" y="96" width="300" height="54" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="116" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">同向证据合并：CF = 0.60 + 0.50 × (1 − 0.60) = +0.80</text><text x="200" y="136" text-anchor="middle" fill="#d1fae5" font-size="10">越逼近 +1 增量越平缓，且结果永远锁在 [−1, +1] 区间不溢出</text>
        </svg>
        <div class="kb-diagram-cap">图解：MYCIN 在缺乏完整联合概率分布时，用确定性因子 CF 合并多条不完全可靠医学规则并支持反向追溯解释。</div>
      </div>
    `,
    r1_match_cycle: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="R1/XCON OPS5 产生式系统识别-冲突消解-执行前向链循环示意图">
          <rect x="16" y="24" width="108" height="54" rx="7" fill="#132544" stroke="#82c4ff"/><text x="70" y="45" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">① 模式匹配</text><text x="70" y="63" text-anchor="middle" fill="#cbd5e1" font-size="9.5">Rete 网找出可触发规则</text>
          <line x1="124" y1="51" x2="146" y2="51" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="146" y="24" width="110" height="54" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="201" y="45" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">② 冲突消解</text><text x="201" y="63" text-anchor="middle" fill="#cbd5e1" font-size="9.5">MEA/LEX 挑特异度最高者</text>
          <line x1="256" y1="51" x2="278" y2="51" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="278" y="24" width="106" height="54" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="331" y="45" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">③ 执行更新</text><text x="331" y="63" text-anchor="middle" fill="#cbd5e1" font-size="9.5">改写工作内存部件槽位</text>
          <rect x="34" y="104" width="332" height="46" rx="7" fill="#101e38" stroke="#334664"/><text x="200" y="123" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="600">工作内存（VAX 机柜、电源、背板当前状态）触发下一轮匹配</text><text x="200" y="140" text-anchor="middle" fill="#93c5fd" font-size="9.5">用前向数据驱动 + 特异度优先解决工业级千条规则冲突，但后期维护成本极高</text>
        </svg>
        <div class="kb-diagram-cap">图解：R1/XCON 采用前向链 Match-Resolve-Act 循环驱动数千条 OPS5 规则，无回溯即可完成 VAX 计算机配置。</div>
      </div>
    `,
    kg_triple_hop: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="RDF 知识图谱三元组表示与两跳推理查询示意图">
          <rect x="18" y="48" width="96" height="36" rx="18" fill="#132544" stroke="#82c4ff"/><text x="66" y="70" text-anchor="middle" fill="#fff" font-size="11" font-weight="700">:图灵</text>
          <line x1="114" y1="66" x2="158" y2="66" stroke="#8fe9c7" stroke-width="2"/><text x="136" y="56" text-anchor="middle" fill="#8fe9c7" font-size="9.5">毕业于</text>
          <rect x="158" y="48" width="96" height="36" rx="18" fill="#17233b" stroke="#ffcf99"/><text x="206" y="70" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">:剑桥大学</text>
          <line x1="254" y1="66" x2="296" y2="66" stroke="#8fe9c7" stroke-width="2"/><text x="275" y="56" text-anchor="middle" fill="#8fe9c7" font-size="9.5">位于</text>
          <rect x="296" y="48" width="88" height="36" rx="18" fill="#0d2922" stroke="#8fe9c7"/><text x="340" y="70" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">:英国</text>
          <rect x="34" y="108" width="332" height="38" rx="6" fill="#0a1628" stroke="#334664"/><text x="200" y="131" text-anchor="middle" fill="#cbd5e1" font-size="10.5">语义三元组 (主语, 谓语, 宾语) 拼接成有向多关系图，支持精确多跳子图匹配</text>
        </svg>
        <div class="kb-diagram-cap">图解：知识图谱用 URI 实体替代歧义字符串（Things, not strings），把碎片文本变成可多跳链接的结构化图网络。</div>
      </div>
    `,
    astar_grid_search: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="A* 启发式搜索评估函数 f(n)=g(n)+h(n) 优先扩展示意图">
          <rect x="20" y="54" width="76" height="44" rx="7" fill="#132544" stroke="#82c4ff"/><text x="58" y="73" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">起点 S</text><text x="58" y="89" text-anchor="middle" fill="#cbd5e1" font-size="9.5">g=0, h=4</text>
          <line x1="96" y1="64" x2="152" y2="34" stroke="#8fe9c7" stroke-width="2"/>
          <line x1="96" y1="88" x2="152" y2="118" stroke="#64748b" stroke-dasharray="4 3"/>
          <rect x="152" y="14" width="112" height="44" rx="7" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.8"/><text x="208" y="33" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">节点 A (f=5 ★)</text><text x="208" y="49" text-anchor="middle" fill="#d1fae5" font-size="9.5">g=2 + h=3 = 5（先扩展）</text>
          <rect x="152" y="96" width="112" height="44" rx="7" fill="#1a1626" stroke="#64748b"/><text x="208" y="115" text-anchor="middle" fill="#94a3b8" font-size="11">节点 B (f=7)</text><text x="208" y="131" text-anchor="middle" fill="#94a3b8" font-size="9.5">g=1 + h=6 = 7（暂搁置）</text>
          <line x1="264" y1="36" x2="314" y2="66" stroke="#8fe9c7" stroke-width="2"/>
          <rect x="314" y="54" width="70" height="44" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="349" y="73" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">终点 G</text><text x="349" y="89" text-anchor="middle" fill="#cbd5e1" font-size="9.5">总代价 5</text>
          <text x="200" y="162" text-anchor="middle" fill="#93c5fd" font-size="10">只要启发估计 h(n) ≤ 真实剩余代价 h*(n)（可采纳），首次出队的终点必为全局最短路</text>
        </svg>
        <div class="kb-diagram-cap">图解：A* 同时考虑已走代价 g(n) 与乐观预估 h(n)，既避开了盲目搜遍全图，又严格保住了最短路径最优性。</div>
      </div>
    `,
    minimax_ab_prune: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 175" aria-label="Minimax 博弈树与 Alpha-Beta 剪枝截断示意图">
          <rect x="148" y="10" width="104" height="32" rx="6" fill="#132544" stroke="#82c4ff"/><text x="200" y="30" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">MAX 根 (α=3)</text>
          <line x1="175" y1="42" x2="100" y2="74" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="225" y1="42" x2="300" y2="74" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="42" y="74" width="116" height="32" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="100" y="94" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">MIN₁ = min(3, 5) = 3</text>
          <rect x="242" y="74" width="116" height="32" rx="6" fill="#1e1726" stroke="#fca5a5"/><text x="300" y="94" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="700">MIN₂ (β ≤ 2 &lt; α=3)</text>
          <line x1="280" y1="106" x2="250" y2="134" stroke="#fca5a5"/>
          <line x1="320" y1="106" x2="350" y2="134" stroke="#ef4444" stroke-dasharray="3 3"/>
          <rect x="220" y="134" width="58" height="24" rx="4" fill="#17233b"/><text x="249" y="150" text-anchor="middle" fill="#fff" font-size="10">叶=2</text>
          <rect x="316" y="134" width="66" height="24" rx="4" fill="#3b1d2e" stroke="#f87171"/><text x="349" y="150" text-anchor="middle" fill="#fca5a5" font-size="10">✂ α 截断跳过</text>
          <text x="112" y="150" text-anchor="middle" fill="#93c5fd" font-size="10">MIN₂ 处 α=3 ≥ β=2 触发 α 截断，跳过右叶</text>
        </svg>
        <div class="kb-diagram-cap">图解：Alpha-Beta 剪枝在不改变最终 Minimax 决策值的前提下，在 MIN₂ 处因上层保底 α=3 ≥ β=2 发生 α 截断，直接砍掉右叶。</div>
      </div>
    `,
    mcts_uct_loop: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="蒙特卡洛树搜索 MCTS 四步迭代循环示意图">
          <rect x="14" y="24" width="84" height="58" rx="7" fill="#132544" stroke="#82c4ff"/><text x="56" y="45" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">① 选择</text><text x="56" y="64" text-anchor="middle" fill="#cbd5e1" font-size="9.5">按 UCT 挑最大分</text>
          <line x1="98" y1="53" x2="112" y2="53" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="112" y="24" width="84" height="58" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="154" y="45" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">② 扩展</text><text x="154" y="64" text-anchor="middle" fill="#cbd5e1" font-size="9.5">长出一个新子叶</text>
          <line x1="196" y1="53" x2="210" y2="53" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="210" y="24" width="84" height="58" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="252" y="45" text-anchor="middle" fill="#ffdfae" font-size="11" font-weight="700">③ 模拟</text><text x="252" y="64" text-anchor="middle" fill="#cbd5e1" font-size="9.5">随机走完看胜负</text>
          <line x1="294" y1="53" x2="308" y2="53" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="308" y="24" width="78" height="58" rx="7" fill="#312e59" stroke="#c4b5fd"/><text x="347" y="45" text-anchor="middle" fill="#ddd6fe" font-size="11" font-weight="700">④ 回传</text><text x="347" y="64" text-anchor="middle" fill="#cbd5e1" font-size="9.5">更新沿途 w 与 n</text>
          <rect x="24" y="102" width="352" height="46" rx="7" fill="#0a1628" stroke="#334664"/><text x="200" y="122" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="600">UCT = (w_i / n_i) + c · √(ln N / n_i) ｜ 利用高胜率 + 探索少访问分支</text><text x="200" y="139" text-anchor="middle" fill="#8fe9c7" font-size="9.5">无需全局估值函数与全宽度展开，成功攻克围棋 19×19 超大分支因子难题</text>
        </svg>
        <div class="kb-diagram-cap">图解：MCTS 用“非对称生长 + UCT 置信上界”把算力集中到更有希望的博弈变化上，随时中断都可给出当前最优落子。</div>
      </div>
    `,
    cdcl_implication_graph: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="CDCL SAT 求解器冲突蕴含图与学习子句非时序回跳示意图">
          <rect x="14" y="18" width="118" height="40" rx="6" fill="#132544" stroke="#82c4ff"/><text x="73" y="34" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">层1：x₁=1</text><text x="73" y="50" text-anchor="middle" fill="#cbd5e1" font-size="9.5">传播 ⇒ x₄=1</text>
          <rect x="14" y="76" width="118" height="36" rx="6" fill="#132544" stroke="#64748b"/><text x="73" y="98" text-anchor="middle" fill="#cbd5e1" font-size="10">层2：x₂=0 (无关)</text>
          <rect x="148" y="18" width="118" height="40" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="207" y="34" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">层3：x₃=1</text><text x="207" y="50" text-anchor="middle" fill="#cbd5e1" font-size="9.5">传播 ⇒ x₅=1</text>
          <line x1="132" y1="45" x2="282" y2="68" stroke="#f87171" stroke-width="1.6"/>
          <line x1="266" y1="45" x2="282" y2="68" stroke="#f87171" stroke-width="1.6"/>
          <rect x="282" y="46" width="104" height="46" rx="7" fill="#3b1d2e" stroke="#f87171"/><text x="334" y="66" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="700">发生冲突 κ</text><text x="334" y="83" text-anchor="middle" fill="#fecaca" font-size="9.5">x₆=1 与 x₆=0 矛盾</text>
          <rect x="24" y="128" width="352" height="30" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="147" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">学出新子句 (¬x₁ ∨ ¬x₃) 并直接非时序回跳至决策层 1（跳过无关层 2）</text>
        </svg>
        <div class="kb-diagram-cap">图解：CDCL 沿着蕴含图回溯冲突根因、把死胡同写成学习子句永久记住，并直接跳过无关决策层大幅剪枝。</div>
      </div>
    `,
    strips_goal_stack: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="STRIPS 动作算子前提添加删除表与状态转移示意图">
          <rect x="12" y="22" width="114" height="88" rx="7" fill="#132544" stroke="#82c4ff"/><text x="69" y="40" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">当前状态 S</text><text x="69" y="58" text-anchor="middle" fill="#fff" font-size="9.5">Holding(A), Clear(B)</text><text x="69" y="75" text-anchor="middle" fill="#cbd5e1" font-size="9">On(C, Table)</text><text x="69" y="91" text-anchor="middle" fill="#cbd5e1" font-size="9">Clear(C), Red(C)</text>
          <line x1="126" y1="66" x2="142" y2="66" stroke="#8fe9c7" stroke-width="2"/>
          <rect x="142" y="16" width="122" height="100" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="203" y="34" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">动作 Stack(A, B)</text><text x="203" y="53" text-anchor="middle" fill="#cbd5e1" font-size="9">Pre: Holding(A) ∧ Clear(B)</text><text x="203" y="74" text-anchor="middle" fill="#fca5a5" font-size="9">−Del: Holding(A), Clear(B)</text><text x="203" y="95" text-anchor="middle" fill="#8fe9c7" font-size="8.8">+Add: On(A,B),Clear(A),HandEmpty</text>
          <line x1="264" y1="66" x2="280" y2="66" stroke="#8fe9c7" stroke-width="2"/>
          <rect x="280" y="22" width="108" height="88" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="334" y="40" text-anchor="middle" fill="#8fe9c7" font-size="11" font-weight="700">新状态 S'</text><text x="334" y="58" text-anchor="middle" fill="#fff" font-size="9.2">On(A,B), Clear(A)</text><text x="334" y="74" text-anchor="middle" fill="#fff" font-size="9.2">HandEmpty</text><text x="334" y="93" text-anchor="middle" fill="#8fe9c7" font-size="9">C 的事实原封保留</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="10">通过 Add/Del 局部更新避免对未受影响事实重做一阶逻辑推导（规避框架问题）</text>
        </svg>
        <div class="kb-diagram-cap">图解：STRIPS 用“前提-添加-删除”三张表精确描述动作的局部状态变更，使机器人多步规划变得可计算。</div>
      </div>
    `,
    dl_backprop_chain: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="反向传播前向计算与链式法则梯度回传示意图">
          <rect x="16" y="34" width="66" height="44" rx="6" fill="#132544" stroke="#82c4ff"/><text x="49" y="53" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">x = 2.0</text><text x="49" y="69" text-anchor="middle" fill="#cbd5e1" font-size="9">w₁ = 0.5</text>
          <line x1="82" y1="56" x2="122" y2="56" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="122" y="34" width="84" height="44" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="164" y="53" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">h = ReLU(1.0)</text><text x="164" y="69" text-anchor="middle" fill="#cbd5e1" font-size="9">h = 1.0, w₂ = 0.4</text>
          <line x1="206" y1="56" x2="246" y2="56" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="246" y="34" width="66" height="44" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="279" y="53" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">ŷ = 0.4</text><text x="279" y="69" text-anchor="middle" fill="#cbd5e1" font-size="9">y = 1.0</text>
          <line x1="312" y1="56" x2="334" y2="56" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="334" y="34" width="52" height="44" rx="6" fill="#3b1d2e" stroke="#f87171"/><text x="360" y="53" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="700">L = 0.18</text><text x="360" y="69" text-anchor="middle" fill="#fecaca" font-size="9">误差</text>
          <path d="M 350 92 C 260 124, 150 124, 52 92" fill="none" stroke="#f87171" stroke-width="1.8" stroke-dasharray="4 3"/>
          <text x="200" y="136" text-anchor="middle" fill="#fca5a5" font-size="10" font-weight="700">反向链式回传：∂L/∂ŷ = −0.6 → ∂L/∂w₂ = −0.6 → ∂L/∂w₁ = −0.48</text>
          <text x="200" y="154" text-anchor="middle" fill="#93c5fd" font-size="9.5">一次前向算预测与激活，一次反向复用中间导数同步更新全部层权重</text>
        </svg>
        <div class="kb-diagram-cap">图解：反向传播把输出端误差按链式法则逐层分摊回隐藏层权重，解决多层网络信用分配难题。</div>
      </div>
    `,
    dl_cnn_conv_share: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="CNN 局部感受野与卷积核权重共享示意图">
          <rect x="20" y="24" width="96" height="96" rx="6" fill="#132544" stroke="#82c4ff"/><text x="68" y="42" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">输入 32×32×1</text>
          <rect x="34" y="52" width="32" height="32" rx="3" fill="#1e3a66" stroke="#ffcf99" stroke-width="1.5"/><text x="50" y="72" text-anchor="middle" fill="#ffdfae" font-size="9.5">5×5 核</text>
          <line x1="66" y1="68" x2="152" y2="68" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="152" y="34" width="96" height="68" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="200" y="56" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">6 个共享卷积核</text><text x="200" y="74" text-anchor="middle" fill="#cbd5e1" font-size="9.5">每核仅 25+1 = 26 参数</text><text x="200" y="90" text-anchor="middle" fill="#8fe9c7" font-size="9.5" font-weight="700">合计仅 156 参数</text>
          <line x1="248" y1="68" x2="278" y2="68" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="278" y="24" width="106" height="96" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="331" y="46" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">特征图 28×28×6</text><text x="331" y="68" text-anchor="middle" fill="#fff" font-size="9.5">4,704 输出神经元</text><text x="331" y="88" text-anchor="middle" fill="#cbd5e1" font-size="9">等价全连接需 482 万参数</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="10">局部感受野 + 权重共享：参数量与图像尺寸解耦，并天生具备平移等变性</text>
        </svg>
        <div class="kb-diagram-cap">图解：LeNet-5 C1 层用 6 个 5×5 共享卷积核在 32×32 图像上滑动，仅用 156 个参数替代数百万全连接参数。</div>
      </div>
    `,
    dl_resnet_skip: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="ResNet 残差块恒等跳跃连接与梯度直通示意图">
          <rect x="20" y="62" width="66" height="38" rx="6" fill="#132544" stroke="#82c4ff"/><text x="53" y="85" text-anchor="middle" fill="#82c4ff" font-size="11" font-weight="700">输入 x</text>
          <line x1="86" y1="81" x2="128" y2="81" stroke="#cbd5e1" stroke-width="1.6"/>
          <rect x="128" y="54" width="116" height="54" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="186" y="76" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">残差分支 F(x)</text><text x="186" y="95" text-anchor="middle" fill="#cbd5e1" font-size="9.5">Conv-BN-ReLU-Conv</text>
          <path d="M 106 81 L 106 26 L 296 26 L 296 63" fill="none" stroke="#8fe9c7" stroke-width="2.2"/>
          <text x="201" y="20" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">恒等跳跃捷径 x（反向导数贡献常数项 1）</text>
          <line x1="244" y1="81" x2="278" y2="81" stroke="#cbd5e1" stroke-width="1.6"/>
          <circle cx="296" cy="81" r="18" fill="#0d2922" stroke="#8fe9c7" stroke-width="1.8"/><text x="296" y="85" text-anchor="middle" fill="#8fe9c7" font-size="13" font-weight="700">+</text>
          <line x1="314" y1="81" x2="334" y2="81" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="334" y="62" width="52" height="38" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="360" y="85" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="700">F(x)+x</text>
          <text x="200" y="142" text-anchor="middle" fill="#93c5fd" font-size="9.5">单层导数 ∂y/∂x = 1 + F'(x)：提供额外梯度路径（0.75¹⁰≈0.056 仍衰减但远缓于 9.5×10⁻⁷）</text>
        </svg>
        <div class="kb-diagram-cap">图解：恒等跳跃连接提供额外的梯度路径，通常显著改善深层网络优化，但不保证梯度恒定不变。</div>
      </div>
    `,
    dl_lstm_cell: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="LSTM 细胞状态加法传送带与三门控示意图">
          <rect x="14" y="22" width="76" height="34" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="52" y="43" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">c_{t-1} = 2.0</text>
          <line x1="90" y1="39" x2="310" y2="39" stroke="#8fe9c7" stroke-width="2.4"/>
          <rect x="112" y="24" width="62" height="30" rx="5" fill="#17233b" stroke="#ffcf99"/><text x="143" y="43" text-anchor="middle" fill="#ffdfae" font-size="9.5" font-weight="700">× 遗忘 f=0.9</text>
          <rect x="204" y="24" width="56" height="30" rx="5" fill="#132544" stroke="#82c4ff"/><text x="232" y="43" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">+ 写入 0.2</text>
          <rect x="310" y="22" width="76" height="34" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="348" y="43" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">c_t = 2.0</text>
          <line x1="232" y1="86" x2="232" y2="54" stroke="#82c4ff" stroke-width="1.6"/>
          <rect x="166" y="86" width="132" height="34" rx="6" fill="#132544" stroke="#82c4ff"/><text x="232" y="107" text-anchor="middle" fill="#cbd5e1" font-size="9.5">输入门 i=0.2 · 候选 c̃_t=1.0</text>
          <line x1="348" y1="56" x2="348" y2="86" stroke="#ffcf99" stroke-width="1.6"/>
          <rect x="306" y="86" width="82" height="34" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="347" y="101" text-anchor="middle" fill="#ffdfae" font-size="9">o=0.5·tanh(c_t)</text><text x="347" y="114" text-anchor="middle" fill="#fff" font-size="9.5" font-weight="700">h_t ≈ 0.482</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="9.2">带遗忘门现代版（1997 原版无 f_t）：门值给定时直接支路局部导数为 f_t，10 步留存 0.9¹⁰ ≈ 0.349</text>
        </svg>
        <div class="kb-diagram-cap">图解：LSTM 用顶部线性加法传送带（CEC）配合三扇门控，在时间维度上打通长程记忆与梯度通路。</div>
      </div>
    `,
    dl_transformer_attn: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="Transformer 缩放点积自注意力机制示意图">
          <rect x="16" y="26" width="88" height="44" rx="6" fill="#132544" stroke="#82c4ff"/><text x="60" y="45" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">Query q₁</text><text x="60" y="61" text-anchor="middle" fill="#cbd5e1" font-size="9">[2, 0, 2, 0]</text>
          <rect x="16" y="88" width="88" height="52" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="60" y="106" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">Keys K (d_k=4)</text><text x="60" y="121" text-anchor="middle" fill="#cbd5e1" font-size="8.8">k₁:[1,0,1,0] k₂:[0,1,1,0]</text><text x="60" y="134" text-anchor="middle" fill="#8fe9c7" font-size="8.8">缩放 ÷ √4 = 2</text>
          <line x1="104" y1="48" x2="146" y2="74" stroke="#82c4ff" stroke-width="1.6"/>
          <line x1="104" y1="114" x2="146" y2="86" stroke="#ffcf99" stroke-width="1.6"/>
          <rect x="146" y="54" width="108" height="52" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="74" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">Softmax([2.0, 1.0])</text><text x="200" y="92" text-anchor="middle" fill="#fff" font-size="9.5">α₁=0.731, α₂=0.269</text>
          <line x1="254" y1="80" x2="282" y2="80" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="282" y="48" width="104" height="64" rx="7" fill="#312e59" stroke="#c4b5fd"/><text x="334" y="68" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">加权求和 V</text><text x="334" y="85" text-anchor="middle" fill="#fff" font-size="9.5">0.731v₁ + 0.269v₂</text><text x="334" y="102" text-anchor="middle" fill="#8fe9c7" font-size="9.5" font-weight="700">[0.731, 0.807]</text>
          <text x="200" y="156" text-anchor="middle" fill="#93c5fd" font-size="9.8">全序列任意两词 O(1) 路径直连且完全矩阵并行，除以 √d_k 防止高维点积饱和</text>
        </svg>
        <div class="kb-diagram-cap">图解：Transformer 用 QKᵀ/√d_k 的全局并行交互取代逐词串行循环，成为现代大模型的统一主干。</div>
      </div>
    `,
    dl_vae_reparam: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 170" aria-label="VAE 重参数化技巧与 KL 隐空间规整示意图">
          <rect x="14" y="42" width="76" height="56" rx="6" fill="#132544" stroke="#82c4ff"/><text x="52" y="63" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">编码器</text><text x="52" y="81" text-anchor="middle" fill="#fff" font-size="9.5">μ=1.0, σ=0.5</text>
          <line x1="90" y1="70" x2="128" y2="70" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="128" y="34" width="134" height="72" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="195" y="54" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">重参数化 z = μ + σ·ε</text><text x="195" y="72" text-anchor="middle" fill="#fff" font-size="9.5">z = 1.0 + 0.5×0.4 = 1.2</text><text x="195" y="92" text-anchor="middle" fill="#ffdfae" font-size="9">∂z/∂μ = 1.0, ∂z/∂σ = 0.4</text>
          <rect x="150" y="118" width="90" height="26" rx="5" fill="#17233b" stroke="#ffcf99"/><text x="195" y="135" text-anchor="middle" fill="#ffdfae" font-size="9.5">外部噪声 ε=0.4</text>
          <line x1="195" y1="118" x2="195" y2="106" stroke="#ffcf99" stroke-width="1.5"/>
          <line x1="262" y1="70" x2="294" y2="70" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="294" y="42" width="92" height="56" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="340" y="63" text-anchor="middle" fill="#ddd6fe" font-size="10.5" font-weight="700">解码器重构</text><text x="340" y="81" text-anchor="middle" fill="#cbd5e1" font-size="9">D_KL ≈ 0.818</text>
          <text x="200" y="161" text-anchor="middle" fill="#93c5fd" font-size="9.5">随机性外包给 ε 打通梯度流；KL 散度把隐分布拉向标准正态先验消除空洞</text>
        </svg>
        <div class="kb-diagram-cap">图解：VAE 通过“确定性 μ + σ·ε 重参数化”让反向传播顺利穿过随机采样节点，同时用 KL 散度规整隐流形。</div>
      </div>
    `,
    dl_batchnorm_flow: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Batch Normalization 批归一化流程示意图">
          <rect x="14" y="34" width="84" height="62" rx="6" fill="#132544" stroke="#82c4ff"/><text x="56" y="56" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">小批量输入</text><text x="56" y="75" text-anchor="middle" fill="#fff" font-size="9.5">[1.0, 3.0, 5.0]</text>
          <line x1="98" y1="65" x2="120" y2="65" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="120" y="28" width="136" height="74" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="188" y="48" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">批内减均值除标准差</text><text x="188" y="67" text-anchor="middle" fill="#fff" font-size="9.2">μ_B=3.0, σ_B≈1.633</text><text x="188" y="85" text-anchor="middle" fill="#cbd5e1" font-size="9">x̂=[−1.225, 0, +1.225]</text>
          <line x1="256" y1="65" x2="278" y2="65" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="278" y="34" width="108" height="62" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="332" y="55" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">可学仿射 γx̂+β</text><text x="332" y="75" text-anchor="middle" fill="#fff" font-size="9.2">γ=2, β=1 ⇒ [−1.45,1,3.45]</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">训练用当前批统计量并滑动更新均值/方差；推理期切换为冻结全局统计量</text>
        </svg>
        <div class="kb-diagram-cap">图解：BatchNorm 稳定各层输入尺度、平滑损失地形，同时保留可学缩放平移参数不损失表达能力。</div>
      </div>
    `,
    dl_adam_momentum: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Adam 一阶动量与二阶自适应步长示意图">
          <rect x="14" y="44" width="72" height="48" rx="6" fill="#132544" stroke="#82c4ff"/><text x="50" y="64" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">梯度 g_t</text><text x="50" y="81" text-anchor="middle" fill="#fff" font-size="9.5">g₁ = 2.0</text>
          <line x1="86" y1="58" x2="122" y2="38" stroke="#8fe9c7" stroke-width="1.6"/>
          <line x1="86" y1="78" x2="122" y2="98" stroke="#ffcf99" stroke-width="1.6"/>
          <rect x="122" y="16" width="136" height="44" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="190" y="34" text-anchor="middle" fill="#8fe9c7" font-size="9.8" font-weight="700">一阶动量 m̂_t (方向)</text><text x="190" y="50" text-anchor="middle" fill="#fff" font-size="9">m₁=0.2 → 纠偏 m̂₁=2.0</text>
          <rect x="122" y="76" width="136" height="44" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="190" y="94" text-anchor="middle" fill="#ffdfae" font-size="9.8" font-weight="700">二阶矩 v̂_t (尺度)</text><text x="190" y="110" text-anchor="middle" fill="#fff" font-size="9">v₁=0.004 → 纠偏 v̂₁=4.0</text>
          <line x1="258" y1="38" x2="288" y2="62" stroke="#8fe9c7" stroke-width="1.6"/>
          <line x1="258" y1="98" x2="288" y2="74" stroke="#ffcf99" stroke-width="1.6"/>
          <rect x="288" y="42" width="98" height="52" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="337" y="63" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">自适应更新</text><text x="337" y="81" text-anchor="middle" fill="#fff" font-size="9.5">Δθ ≈ −0.100</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="9.2">同时追踪梯度一阶矩与梯度平方的指数移动平均并做零偏置校正，分配自适应步长</text>
        </svg>
        <div class="kb-diagram-cap">图解：Adam 结合动量平滑（m̂_t）与 RMSProp 尺度归一化（√v̂_t），成为深度训练默认优化器。</div>
      </div>
    `,
    dl_rnn_bptt_unroll: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="RNN 按时间展开与 BPTT 梯度衰减示意图">
          <rect x="16" y="40" width="72" height="46" rx="6" fill="#132544" stroke="#82c4ff"/><text x="52" y="60" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">t = 1</text><text x="52" y="77" text-anchor="middle" fill="#fff" font-size="9.5">h₁ = 1.00</text>
          <line x1="88" y1="63" x2="146" y2="63" stroke="#ffcf99" stroke-width="1.8"/><text x="117" y="55" text-anchor="middle" fill="#ffdfae" font-size="9">× w=0.4</text>
          <rect x="146" y="40" width="72" height="46" rx="6" fill="#132544" stroke="#82c4ff"/><text x="182" y="60" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">t = 2</text><text x="182" y="77" text-anchor="middle" fill="#fff" font-size="9.5">h₂ = 0.40</text>
          <line x1="218" y1="63" x2="276" y2="63" stroke="#ffcf99" stroke-width="1.8"/><text x="247" y="55" text-anchor="middle" fill="#ffdfae" font-size="9">× w=0.4</text>
          <rect x="276" y="40" width="108" height="46" rx="6" fill="#3b1d2e" stroke="#f87171"/><text x="330" y="60" text-anchor="middle" fill="#fca5a5" font-size="10.5" font-weight="700">t = 3 (∂h₃/∂h₁)</text><text x="330" y="77" text-anchor="middle" fill="#fff" font-size="9.5">h₃=0.16 | w²=0.16</text>
          <path d="M 330 94 C 240 122, 130 122, 52 94" fill="none" stroke="#f87171" stroke-width="1.8" stroke-dasharray="4 3"/>
          <text x="200" y="138" text-anchor="middle" fill="#fca5a5" font-size="9.8" font-weight="700">连乘 10 步后：|w|&lt;1 缩至 0.4¹⁰ ≈ 1.05×10⁻⁴（消失）；|w|&gt;1 飙至 1.5¹⁰ ≈ 57.7（爆炸）</text>
        </svg>
        <div class="kb-diagram-cap">图解：普通 RNN 沿时间反复乘以同一权重矩阵 W，使长程反向传播极易遭遇梯度消失或爆炸。</div>
      </div>
    `,
    dl_seq2seq_bahdanau: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Seq2Seq 定长瓶颈与 Bahdanau 软对齐示意图">
          <rect x="16" y="24" width="110" height="38" rx="6" fill="#132544" stroke="#82c4ff"/><text x="71" y="42" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">源端状态 h₁=[1,0]</text><text x="71" y="56" text-anchor="middle" fill="#cbd5e1" font-size="9">得分 e₁=1.0 → α₁=0.119</text>
          <rect x="16" y="76" width="110" height="38" rx="6" fill="#132544" stroke="#82c4ff"/><text x="71" y="94" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">源端状态 h₂=[0,2]</text><text x="71" y="108" text-anchor="middle" fill="#8fe9c7" font-size="9">得分 e₂=3.0 → α₂=0.881</text>
          <line x1="126" y1="43" x2="176" y2="66" stroke="#82c4ff" stroke-width="1.5"/>
          <line x1="126" y1="95" x2="176" y2="72" stroke="#8fe9c7" stroke-width="2.4"/>
          <rect x="176" y="42" width="114" height="54" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="233" y="63" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">软对齐上下文 c_t</text><text x="233" y="82" text-anchor="middle" fill="#fff" font-size="9.5">[0.119, 1.762]</text>
          <line x1="290" y1="69" x2="314" y2="69" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="314" y="44" width="72" height="50" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="350" y="66" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">解码器 s_t</text><text x="350" y="82" text-anchor="middle" fill="#cbd5e1" font-size="9">生成目标词</text>
          <text x="200" y="144" text-anchor="middle" fill="#93c5fd" font-size="9.5">解码每步动态回看全源句各位置隐藏态加权组合，打破单一定长向量瓶颈</text>
        </svg>
        <div class="kb-diagram-cap">图解：Bahdanau 软对齐让解码器每一步按相关性权重动态检索源端所有隐藏状态。</div>
      </div>
    `,
    dl_mamba_selective: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Mamba 选择性状态空间模型线性递推示意图">
          <rect x="14" y="34" width="84" height="56" rx="6" fill="#132544" stroke="#82c4ff"/><text x="56" y="54" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">输入 x_t=1.0</text><text x="56" y="72" text-anchor="middle" fill="#ffdfae" font-size="9.2">生成 Δ_t=0.5</text>
          <line x1="98" y1="62" x2="128" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="128" y="26" width="142" height="72" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="199" y="46" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">离散化状态更新</text><text x="199" y="64" text-anchor="middle" fill="#fff" font-size="9.2">Ā = e⁻¹ ≈ 0.368, B̄ = 0.5</text><text x="199" y="82" text-anchor="middle" fill="#cbd5e1" font-size="9">h_t = 0.368×2.0 + 0.5 = 1.236</text>
          <line x1="270" y1="62" x2="296" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="296" y="34" width="90" height="56" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="341" y="54" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">O(N) 线性扩展</text><text x="341" y="72" text-anchor="middle" fill="#fff" font-size="9">O(1) 步进显存</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">训练用硬件感知并行扫描；推理每步仅维护定长状态 h_t，无需随长度膨胀的 KV Cache</text>
        </svg>
        <div class="kb-diagram-cap">图解：Mamba 让离散步长 Δ_t 随当前输入动态变化，实现选择性记忆与 O(N) 线性时间推理。</div>
      </div>
    `,
    dl_gan_minimax: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="GAN 生成器与判别器极小极大博弈示意图">
          <rect x="14" y="74" width="94" height="48" rx="6" fill="#132544" stroke="#82c4ff"/><text x="61" y="94" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">生成器 G(z)</text><text x="61" y="110" text-anchor="middle" fill="#cbd5e1" font-size="9">噪声 z → 假样本</text>
          <rect x="14" y="16" width="94" height="44" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="61" y="42" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">真实数据 x</text>
          <line x1="108" y1="38" x2="152" y2="56" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="108" y1="98" x2="152" y2="76" stroke="#fca5a5" stroke-width="1.8"/>
          <rect x="152" y="34" width="114" height="64" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="209" y="55" text-anchor="middle" fill="#ffdfae" font-size="10.5" font-weight="700">判别器 D</text><text x="209" y="72" text-anchor="middle" fill="#8fe9c7" font-size="9">D(x) = 0.8 (判真)</text><text x="209" y="88" text-anchor="middle" fill="#fca5a5" font-size="9">D(G(z)) = 0.3 (识破)</text>
          <line x1="266" y1="66" x2="290" y2="66" stroke="#f87171" stroke-width="1.8"/>
          <rect x="290" y="38" width="96" height="56" rx="6" fill="#3b1d2e" stroke="#f87171"/><text x="338" y="58" text-anchor="middle" fill="#fca5a5" font-size="10" font-weight="700">V = −0.580</text><text x="338" y="76" text-anchor="middle" fill="#fff" font-size="9">均衡 D* = 0.5</text>
          <text x="200" y="146" text-anchor="middle" fill="#93c5fd" font-size="9.5">G 试图骗过 D、D 努力识破 G；无需显式密度公式即可学出锐利样本分布</text>
        </svg>
        <div class="kb-diagram-cap">图解：GAN 通过判别器与生成器的零和博弈梯度信号替代像素级均方误差，解决图像生成模糊问题。</div>
      </div>
    `,
    dl_ddpm_reverse: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="DDPM 前向加噪与反向逐步去噪示意图">
          <rect x="14" y="36" width="84" height="54" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="56" y="57" text-anchor="middle" fill="#8fe9c7" font-size="10.5" font-weight="700">原图 x₀=2.0</text><text x="56" y="75" text-anchor="middle" fill="#cbd5e1" font-size="9">干净信号</text>
          <line x1="98" y1="54" x2="146" y2="54" stroke="#ffcf99" stroke-width="1.8"/><text x="122" y="46" text-anchor="middle" fill="#ffdfae" font-size="8.8">√ᾱ=0.8</text>
          <rect x="146" y="32" width="112" height="62" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="202" y="52" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">加噪 x_t = 1.0</text><text x="202" y="69" text-anchor="middle" fill="#fff" font-size="9">0.8×2.0 + 0.6×(−1)</text><text x="202" y="84" text-anchor="middle" fill="#cbd5e1" font-size="8.8">真实噪声 ε = −1.0</text>
          <line x1="258" y1="63" x2="286" y2="63" stroke="#82c4ff" stroke-width="1.8"/>
          <rect x="286" y="36" width="100" height="54" rx="6" fill="#132544" stroke="#82c4ff"/><text x="336" y="55" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">预测 ε_θ = −0.8</text><text x="336" y="73" text-anchor="middle" fill="#8fe9c7" font-size="9">L=0.04, x̂₀=1.85</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">训练用闭式一步加噪直接回归噪声 ε；生成时从纯高斯噪声出发多步迭代去噪</text>
        </svg>
        <div class="kb-diagram-cap">图解：DDPM 将复杂的单步生成拆解为平滑渐进的多步去噪，兼顾训练稳定性与高画质覆盖率。</div>
      </div>
    `,
    dl_scaling_chinchilla: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Scaling Laws 算力预算与参数数据等比例分配示意图">
          <rect x="16" y="34" width="104" height="56" rx="6" fill="#132544" stroke="#82c4ff"/><text x="68" y="56" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">固定算力 C</text><text x="68" y="75" text-anchor="middle" fill="#fff" font-size="9.5">6×10²⁰ FLOPs</text>
          <line x1="120" y1="62" x2="146" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="146" y="28" width="128" height="68" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="210" y="48" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">C ≈ 6ND &amp; D ≈ 20N</text><text x="210" y="66" text-anchor="middle" fill="#fff" font-size="9.2">N ≈ 2.24B 参数</text><text x="210" y="83" text-anchor="middle" fill="#ffdfae" font-size="9.2">D ≈ 44.7B Token</text>
          <line x1="274" y1="62" x2="296" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="296" y="34" width="90" height="56" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="341" y="56" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">幂律预判</text><text x="341" y="74" text-anchor="middle" fill="#cbd5e1" font-size="9">损失可预期下降</text>
          <text x="200" y="138" text-anchor="middle" fill="#93c5fd" font-size="9.5">大算力不再靠盲目试错：Chinchilla 经验律指出参数 N 与数据 D 应同步等比缩放</text>
        </svg>
        <div class="kb-diagram-cap">图解：Scaling Laws 使千亿级模型训练前的参数规模、数据量与预期损失变得可量化规划。</div>
      </div>
    `,
    dl_sft_mask: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="指令微调 SFT 掩码交叉熵损失示意图">
          <rect x="16" y="34" width="124" height="54" rx="6" fill="#1e293b" stroke="#64748b"/><text x="78" y="56" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">用户指令 Prompt (2词)</text><text x="78" y="74" text-anchor="middle" fill="#fca5a5" font-size="9.2">损失权重 = 0 (掩码忽略)</text>
          <line x1="140" y1="61" x2="162" y2="61" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="162" y="34" width="120" height="54" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="222" y="56" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">示范回答 Response</text><text x="222" y="74" text-anchor="middle" fill="#fff" font-size="9.2">p₁=0.5, p₂=0.8</text>
          <line x1="282" y1="61" x2="304" y2="61" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="304" y="34" width="82" height="54" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="345" y="56" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">L_SFT</text><text x="345" y="74" text-anchor="middle" fill="#fff" font-size="9.5">0.4581</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">只对示范回答部分计算交叉熵梯度，把预训练的通用续写能力对齐到“听懂指令作答”</text>
        </svg>
        <div class="kb-diagram-cap">图解：SFT 用高质量（指令, 回答）示范对并掩码掉提问词损失，激发基座模型的对话遵循格式。</div>
      </div>
    `,
    dl_dpo_align: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="DPO 直接偏好优化隐式奖励对比示意图">
          <rect x="14" y="24" width="128" height="44" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="78" y="43" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">胜出回答 y_w</text><text x="78" y="58" text-anchor="middle" fill="#fff" font-size="9">ln(π_θ/π_ref) = +10.0</text>
          <rect x="14" y="80" width="128" height="44" rx="6" fill="#3b1d2e" stroke="#f87171"/><text x="78" y="99" text-anchor="middle" fill="#fca5a5" font-size="10" font-weight="700">落败回答 y_l</text><text x="78" y="114" text-anchor="middle" fill="#fff" font-size="9">ln(π_θ/π_ref) = −5.0</text>
          <line x1="142" y1="46" x2="176" y2="66" stroke="#8fe9c7" stroke-width="1.6"/>
          <line x1="142" y1="102" x2="176" y2="80" stroke="#f87171" stroke-width="1.6"/>
          <rect x="176" y="42" width="114" height="58" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="233" y="62" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">边距 u = β·Δ = 1.5</text><text x="233" y="81" text-anchor="middle" fill="#fff" font-size="9.2">σ(1.5) ≈ 0.818</text>
          <line x1="290" y1="71" x2="310" y2="71" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="310" y="46" width="76" height="50" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="348" y="67" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">L_DPO</text><text x="348" y="84" text-anchor="middle" fill="#fff" font-size="9.5">0.2014</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="9.5">无需单独训练奖励模型与跑不稳定 PPO，直接用策略相对参考模型的对数比值拉大胜负差距</text>
        </svg>
        <div class="kb-diagram-cap">图解：DPO 把 RLHF 的奖励建模与策略优化合并为单一二元分类损失，大幅简化偏好对齐。</div>
      </div>
    `,
    dl_ttc_search: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="推理时计算扩展 Best-of-N 与验证器筛选示意图">
          <rect x="14" y="44" width="84" height="50" rx="6" fill="#132544" stroke="#82c4ff"/><text x="56" y="64" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">难题 Prompt</text><text x="56" y="81" text-anchor="middle" fill="#fff" font-size="9">单次正确率 0.40</text>
          <line x1="98" y1="69" x2="132" y2="69" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="132" y="24" width="136" height="90" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="45" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">多路推理采样 (N=4)</text><text x="200" y="64" text-anchor="middle" fill="#fff" font-size="9">路径1 · 路径2 · 路径3 · 路径4</text><text x="200" y="83" text-anchor="middle" fill="#ffdfae" font-size="9">全错概率 (1−0.4)⁴ = 0.1296</text><text x="200" y="100" text-anchor="middle" fill="#8fe9c7" font-size="9.2" font-weight="700">至少对一条上界 87.04%</text>
          <line x1="268" y1="69" x2="294" y2="69" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="294" y="42" width="92" height="54" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="340" y="63" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">PRM / 投票筛选</text><text x="340" y="81" text-anchor="middle" fill="#cbd5e1" font-size="9">挑出正确路径</text>
          <text x="200" y="142" text-anchor="middle" fill="#93c5fd" font-size="9.5">用推理阶段的额外思考 Token 与多路径验证搜索，换取固定参数量下的解题上限跃升</text>
        </svg>
        <div class="kb-diagram-cap">图解：Test-Time Compute 把算力重心从纯粹堆大训练参数，扩展到推理时的多路搜索与过程验证。</div>
      </div>
    `,
    dl_lora_lowrank: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="LoRA 低秩旁路适配与主权重冻结示意图">
          <rect x="16" y="24" width="136" height="54" rx="6" fill="#1e293b" stroke="#64748b"/><text x="84" y="46" text-anchor="middle" fill="#cbd5e1" font-size="10" font-weight="700">冻结主权重 W₀ (4096×4096)</text><text x="84" y="64" text-anchor="middle" fill="#94a3b8" font-size="9">16.78M 参数（可 4-bit 量化）</text>
          <rect x="16" y="92" width="136" height="44" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="84" y="111" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">低秩旁路 B·A (r=8)</text><text x="84" y="126" text-anchor="middle" fill="#fff" font-size="9">仅 65,536 可训练参数 (0.39%)</text>
          <line x1="152" y1="51" x2="196" y2="72" stroke="#94a3b8" stroke-width="1.6"/>
          <line x1="152" y1="114" x2="196" y2="86" stroke="#8fe9c7" stroke-width="2"/>
          <circle cx="212" cy="79" r="16" fill="#17233b" stroke="#ffcf99" stroke-width="1.8"/><text x="212" y="83" text-anchor="middle" fill="#ffdfae" font-size="13" font-weight="700">+</text>
          <line x1="228" y1="79" x2="258" y2="79" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="258" y="48" width="128" height="62" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="322" y="70" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">W₀x + (B·A)x</text><text x="322" y="89" text-anchor="middle" fill="#fff" font-size="9">推理前可合并，零额外延迟</text>
          <text x="200" y="154" text-anchor="middle" fill="#93c5fd" font-size="9">冻结整个基座矩阵，额外训练约 0.39% 参数量的适配器（可结合 4-bit 基座压缩）</text>
        </svg>
        <div class="kb-diagram-cap">图解：LoRA 用极小秩分解旁路替代全量矩阵更新，配合量化大幅压低大模型微调与部署门槛。</div>
      </div>
    `,
    lang_word2vec_sgns: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Word2Vec Skip-gram 负采样示意图">
          <rect x="16" y="46" width="88" height="48" rx="6" fill="#132544" stroke="#82c4ff"/><text x="60" y="67" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">中心词 v_c</text><text x="60" y="84" text-anchor="middle" fill="#fff" font-size="9.5">"king"</text>
          <line x1="104" y1="60" x2="146" y2="38" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="104" y1="80" x2="146" y2="100" stroke="#f87171" stroke-width="1.8" stroke-dasharray="4 3"/>
          <rect x="146" y="16" width="128" height="44" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="210" y="34" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">正上下文 "crown"</text><text x="210" y="50" text-anchor="middle" fill="#fff" font-size="9">点积 +2.0 → σ=0.881 (拉近)</text>
          <rect x="146" y="78" width="128" height="44" rx="6" fill="#3b1d2e" stroke="#f87171"/><text x="210" y="96" text-anchor="middle" fill="#fca5a5" font-size="10" font-weight="700">负样本 "apple"</text><text x="210" y="112" text-anchor="middle" fill="#fff" font-size="9">点积 −1.0 → σ(1)=0.731 (推远)</text>
          <line x1="274" y1="38" x2="298" y2="62" stroke="#8fe9c7" stroke-width="1.6"/>
          <line x1="274" y1="100" x2="298" y2="76" stroke="#f87171" stroke-width="1.6"/>
          <rect x="298" y="44" width="88" height="50" rx="6" fill="#17233b" stroke="#ffcf99"/><text x="342" y="64" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">L_SGNS</text><text x="342" y="82" text-anchor="middle" fill="#fff" font-size="9.5">0.4401</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="9.5">跳过十万词表全局 Softmax，每步仅更新 1 个正样本与 k 个随机负样本向量</text>
        </svg>
        <div class="kb-diagram-cap">图解：Skip-gram 负采样通过局部共现正负对比，高效学出连续稠密词义向量。</div>
      </div>
    `,
    lang_bpe_merge: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="BPE 子词贪心合并压缩示意图">
          <rect x="14" y="28" width="114" height="64" rx="6" fill="#132544" stroke="#82c4ff"/><text x="71" y="48" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">初始字符切分</text><text x="71" y="65" text-anchor="middle" fill="#fff" font-size="9">n e w e r (×6)</text><text x="71" y="81" text-anchor="middle" fill="#cbd5e1" font-size="9">总计 88 Tokens</text>
          <line x1="128" y1="60" x2="152" y2="60" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="152" y="24" width="116" height="72" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="210" y="45" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">最高频相邻对</text><text x="210" y="64" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">('e', 'r') 频次=9</text><text x="210" y="82" text-anchor="middle" fill="#cbd5e1" font-size="9">合并入词表 ⇒ 'er'</text>
          <line x1="268" y1="60" x2="292" y2="60" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="292" y="28" width="94" height="64" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="339" y="48" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">合并后序列</text><text x="339" y="65" text-anchor="middle" fill="#fff" font-size="9">n e w er (×6)</text><text x="339" y="81" text-anchor="middle" fill="#8fe9c7" font-size="9" font-weight="700">降至 79 Tokens</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">高频词根迅速成块缩短序列，低频词退化为子词组合而不产生 &lt;UNK&gt;</text>
        </svg>
        <div class="kb-diagram-cap">图解：BPE 迭代合并语料中最高频相邻字符/字节对，在零未知词与紧凑序列间取得平衡。</div>
      </div>
    `,
    lang_bert_mlm: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="BERT 双向掩码预训练 MLM 示意图">
          <rect x="16" y="24" width="368" height="44" rx="6" fill="#132544" stroke="#82c4ff"/><text x="200" y="44" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">双向全连接自注意力（20 词互相可见左右完整语境）</text><text x="200" y="60" text-anchor="middle" fill="#cbd5e1" font-size="9">选中 15% (3个位置)：80% [MASK] / 10% 随机词 / 10% 保持原词</text>
          <line x1="120" y1="68" x2="120" y2="90" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="200" y1="68" x2="200" y2="90" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="280" y1="68" x2="280" y2="90" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="44" y="90" width="312" height="36" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="112" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">仅在选中 3 处算交叉熵：L_MLM ≈ 0.6108</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="9.5">主攻双侧语境理解（分类、抽取、检索编码），微调阶段只需接轻量输出头</text>
        </svg>
        <div class="kb-diagram-cap">图解：BERT 用双向注意力融合左右语境并按 80/10/10 掩码，缩小预训练与无掩码微调之间的差距。</div>
      </div>
    `,
    lang_gpt_clm: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="GPT 因果自回归下一词预测示意图">
          <rect x="16" y="28" width="110" height="58" rx="6" fill="#132544" stroke="#82c4ff"/><text x="71" y="49" text-anchor="middle" fill="#82c4ff" font-size="10.5" font-weight="700">因果下三角掩码</text><text x="71" y="66" text-anchor="middle" fill="#fff" font-size="9">仅看左侧 w_&lt;t</text><text x="71" y="80" text-anchor="middle" fill="#cbd5e1" font-size="8.8">100% 位置皆有监督</text>
          <line x1="126" y1="57" x2="152" y2="57" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="152" y="24" width="122" height="66" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="213" y="44" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">条件概率链乘</text><text x="213" y="61" text-anchor="middle" fill="#fff" font-size="9">0.20 × 0.50 × 0.80 = 0.08</text><text x="213" y="77" text-anchor="middle" fill="#ffdfae" font-size="9">NLL=0.842 | PPL=2.321</text>
          <line x1="274" y1="57" x2="296" y2="57" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="296" y="28" width="90" height="58" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="341" y="49" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">规模涌现 ICL</text><text x="341" y="68" text-anchor="middle" fill="#fff" font-size="9">Few-Shot 零微调</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">极简“预测下一词”目标随千亿规模化涌现出无需梯度更新的上下文学习</text>
        </svg>
        <div class="kb-diagram-cap">图解：GPT 通过因果掩码统一理解与生成，并用困惑度 PPL 衡量整句自回归概率拟合优度。</div>
      </div>
    `,
    lang_cot_scratchpad: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="思维链 CoT 多步草稿纸推理示意图">
          <rect x="14" y="20" width="170" height="44" rx="6" fill="#3b1d2e" stroke="#f87171"/><text x="99" y="39" text-anchor="middle" fill="#fca5a5" font-size="10" font-weight="700">直接作答：问题 → 答案</text><text x="99" y="55" text-anchor="middle" fill="#fff" font-size="9">单次前向装不下多跳心算 (20%)</text>
          <rect x="14" y="76" width="372" height="52" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="96" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">思维链 CoT：先写步骤 1 (12+8=20, 0.9) → 步骤 2 (20×3=60, 0.9)</text><text x="200" y="115" text-anchor="middle" fill="#fff" font-size="9.5">每生成一个词元执行一次解码计算（一步可含多词元）⇒ 两步条件串联 0.9×0.9 = 81%</text>
          <text x="200" y="150" text-anchor="middle" fill="#93c5fd" font-size="9.5">中间推理文本充当自回归模型的可读写工作记忆草稿纸</text>
        </svg>
        <div class="kb-diagram-cap">图解：CoT 把复杂多步逻辑分摊到多个生成步中，在足够大规模模型上显著提升推理准确率。</div>
      </div>
    `,
    lang_codex_passk: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="Codex 代码合成与无偏 pass@k 单元测试示意图">
          <rect x="14" y="34" width="96" height="56" rx="6" fill="#132544" stroke="#82c4ff"/><text x="62" y="54" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">采样 n=10 份</text><text x="62" y="72" text-anchor="middle" fill="#fff" font-size="9">函数签名 + 注释</text>
          <line x1="110" y1="62" x2="136" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="136" y="28" width="128" height="68" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="200" y="48" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">隔离沙盒单元测试</text><text x="200" y="66" text-anchor="middle" fill="#8fe9c7" font-size="9.5">c = 3 份全部通过</text><text x="200" y="83" text-anchor="middle" fill="#fca5a5" font-size="9">n − c = 7 份失败</text>
          <line x1="264" y1="62" x2="290" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="290" y="34" width="96" height="56" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="338" y="54" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">无偏 pass@2</text><text x="338" y="72" text-anchor="middle" fill="#fff" font-size="9.2">1 − 21/45 = 53.3%</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">以沙盒真实运行功能等价性替代 BLEU 文本匹配，奠定 AI 编程评测标准</text>
        </svg>
        <div class="kb-diagram-cap">图解：Codex 用组合数无偏估计 pass@k，准确衡量代码生成模型的功能正确率。</div>
      </div>
    `,
    lang_smt_phrase: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="短语式统计机器翻译对数线性解码示意图">
          <rect x="14" y="32" width="106" height="56" rx="6" fill="#132544" stroke="#82c4ff"/><text x="67" y="52" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">源句短语切分</text><text x="67" y="70" text-anchor="middle" fill="#fff" font-size="9">"morgen" · "früh"</text>
          <line x1="120" y1="60" x2="146" y2="60" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="146" y="24" width="132" height="72" rx="7" fill="#17233b" stroke="#ffcf99"/><text x="212" y="45" text-anchor="middle" fill="#ffdfae" font-size="10" font-weight="700">对数线性特征打分</text><text x="212" y="63" text-anchor="middle" fill="#fff" font-size="9">短语翻译 φ = −1.2</text><text x="212" y="80" text-anchor="middle" fill="#8fe9c7" font-size="9">目标语言模型 LM = −0.8</text>
          <line x1="278" y1="60" x2="300" y2="60" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="300" y="32" width="86" height="56" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="343" y="52" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">Beam 搜索</text><text x="343" y="70" text-anchor="middle" fill="#fff" font-size="9">总分 = −2.0</text>
          <text x="200" y="136" text-anchor="middle" fill="#93c5fd" font-size="9.5">拼装短语表、重排模型与 n-gram 语言模型，推动了向端到端 Seq2Seq 的演进</text>
        </svg>
        <div class="kb-diagram-cap">图解：短语式 SMT 把翻译拆成短语对齐概率与目标语言流畅度多项对数线性打分，需复杂多模块调优。</div>
      </div>
    `,
    lang_llama_arch: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="LLaMA 现代开放权重解码器配方示意图">
          <rect x="14" y="28" width="118" height="64" rx="6" fill="#132544" stroke="#82c4ff"/><text x="73" y="48" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">Pre-RMSNorm</text><text x="73" y="66" text-anchor="middle" fill="#fff" font-size="9">x = [3.0, 4.0]</text><text x="73" y="82" text-anchor="middle" fill="#cbd5e1" font-size="9">RMS ≈ 3.536</text>
          <line x1="132" y1="60" x2="156" y2="60" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="156" y="24" width="122" height="72" rx="7" fill="#0d2922" stroke="#8fe9c7"/><text x="217" y="45" text-anchor="middle" fill="#8fe9c7" font-size="10" font-weight="700">RoPE + SwiGLU</text><text x="217" y="64" text-anchor="middle" fill="#fff" font-size="9">x̂ ≈ [0.849, 1.131]</text><text x="217" y="81" text-anchor="middle" fill="#ffdfae" font-size="9">仅除均方根，省去均值</text>
          <line x1="278" y1="60" x2="298" y2="60" stroke="#ffcf99" stroke-width="1.8"/>
          <rect x="298" y="28" width="88" height="64" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="342" y="48" text-anchor="middle" fill="#ddd6fe" font-size="10" font-weight="700">超训推理友好</text><text x="342" y="66" text-anchor="middle" fill="#fff" font-size="9">7B 训 1T Token</text><text x="342" y="82" text-anchor="middle" fill="#8fe9c7" font-size="8.8">13B 匹敌 175B</text>
          <text x="200" y="138" text-anchor="middle" fill="#93c5fd" font-size="9.5">以公开权重与推理友好超训配方确立现代开源大模型标准结构</text>
        </svg>
        <div class="kb-diagram-cap">图解：LLaMA 采用 Pre-RMSNorm、RoPE 与 SwiGLU，并用足量语料超训中小参数模型。</div>
      </div>
    `,
    vis_hog_grid: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='24' y='20' width='80' height='115' rx='5' fill='#0c1a33' stroke='#60a5fa'/><text x='64' y='40' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>64×128 窗口</text><rect x='36' y='50' width='24' height='24' fill='none' stroke='#8fe9c7' stroke-width='1.5'/><rect x='48' y='62' width='24' height='24' fill='none' stroke='#fbbf24' stroke-dasharray='3,2' stroke-width='1.5'/><text x='64' y='118' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>8×8 Cell 密集网格</text><line x1='104' y1='78' x2='140' y2='78' stroke='#94a3b8' stroke-width='2'/><rect x='140' y='24' width='145' height='105' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='212' y='44' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>0°–180° 无符号 9 bin</text><text x='212' y='68' fill='#cbd5e1' font-size='10' text-anchor='middle'>每个 Cell 统计 9 个方向</text><text x='212' y='88' fill='#cbd5e1' font-size='10' text-anchor='middle'>2×2 Cell = 1 个 Block</text><text x='212' y='108' fill='#fde68a' font-size='9.5' text-anchor='middle'>L2-Hys 重叠对比度归一</text><line x1='285' y1='78' x2='320' y2='78' stroke='#94a3b8' stroke-width='2'/><rect x='320' y='24' width='255' height='105' rx='6' fill='#0c1a33' stroke='#c4b5fd'/><text x='447' y='46' fill='#ddd6fe' font-size='11' text-anchor='middle' font-weight='bold'>7×15×4×9 = 3,780 维 → 线性 SVM</text><text x='447' y='74' fill='#cbd5e1' font-size='10' text-anchor='middle'>105 个重叠 Block 拼接特征</text><text x='447' y='96' fill='#8fe9c7' font-size='10' text-anchor='middle'>抗局部光照与衣着明暗反转，捕捉人体轮廓</text></svg>`,
    vis_alexnet_conv: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='28' width='90' height='92' rx='5' fill='#0c1a33' stroke='#60a5fa'/><text x='63' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>224×224×3</text><text x='63' y='76' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>数据增强裁剪</text><text x='63' y='94' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>11×11 首层卷积</text><line x1='108' y1='74' x2='132' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='132' y='28' width='160' height='92' rx='5' fill='#0c1a33' stroke='#8fe9c7'/><text x='212' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>5 层 Conv + ReLU</text><text x='212' y='74' fill='#cbd5e1' font-size='10' text-anchor='middle'>非饱和 max(0,x) 加速收敛</text><text x='212' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>双 GTX 580 模型并行</text><line x1='292' y1='74' x2='316' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='316' y='28' width='135' height='92' rx='5' fill='#0c1a33' stroke='#f59e0b'/><text x='383' y='52' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>3 层 FC + Dropout</text><text x='383' y='74' fill='#cbd5e1' font-size='10' text-anchor='middle'>4096 → 4096 → 1000</text><text x='383' y='94' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>p=0.5 抑制过拟合</text><line x1='451' y1='74' x2='472' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='472' y='34' width='112' height='80' rx='5' fill='#1e1b4b' stroke='#c4b5fd'/><text x='528' y='64' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>15.3% Top-5</text><text x='528' y='84' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>7 模型集成 (单 18.2%)</text><text x='528' y='100' fill='#94a3b8' font-size='9' text-anchor='middle'>对比传统 26.2%</text></svg>`,
    vis_det_two_vs_one: `<svg viewBox='0 0 600 160' style='width:100%;max-height:160px;background:#071122;border-radius:7px;'><rect x='16' y='16' width='275' height='128' rx='7' fill='#0c1a33' stroke='#60a5fa'/><text x='153' y='38' fill='#93c5fd' font-size='11' text-anchor='middle' font-weight='bold'>两阶段 Faster R-CNN (高精度 ~5 FPS)</text><text x='153' y='64' fill='#cbd5e1' font-size='10' text-anchor='middle'>共享特征图 → RPN 锚框筛选 ~300 提议</text><text x='153' y='86' fill='#cbd5e1' font-size='10' text-anchor='middle'>→ RoI Pooling → 逐框精细分类与回归</text><text x='153' y='116' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>VOC 2007: 73.2% mAP (小目标/精定位稳)</text><rect x='308' y='16' width='276' height='128' rx='7' fill='#0c1a33' stroke='#f59e0b'/><text x='446' y='38' fill='#fde68a' font-size='11' text-anchor='middle' font-weight='bold'>单阶段 YOLO (实时 45–155 FPS)</text><text x='446' y='64' fill='#cbd5e1' font-size='10' text-anchor='middle'>整图划为 S×S (7×7) 网格</text><text x='446' y='86' fill='#cbd5e1' font-size='10' text-anchor='middle'>→ 单个网络一次前向直接输出 7×7×30</text><text x='446' y='116' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>VOC 2007: 63.4% mAP @ 45 FPS (Fast 155 FPS)</text></svg>`,
    vis_unet_u: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='24' y='20' width='80' height='26' rx='4' fill='#1e3a8a' stroke='#60a5fa'/><text x='64' y='37' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>浅层高分编码</text><rect x='90' y='62' width='80' height='26' rx='4' fill='#1d4ed8' stroke='#60a5fa'/><text x='130' y='79' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>下采样减半</text><rect x='255' y='108' width='90' height='26' rx='4' fill='#312e81' stroke='#c4b5fd'/><text x='300' y='125' fill='#ddd6fe' font-size='9.5' text-anchor='middle'>底层语义瓶颈</text><rect x='430' y='62' width='80' height='26' rx='4' fill='#065f46' stroke='#8fe9c7'/><text x='470' y='79' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>上采样恢复</text><rect x='496' y='20' width='80' height='26' rx='4' fill='#047857' stroke='#8fe9c7'/><text x='536' y='37' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>像素级分割图</text><line x1='104' y1='33' x2='496' y2='33' stroke='#fbbf24' stroke-width='2' stroke-dasharray='5,3'/><text x='300' y='26' fill='#fde68a' font-size='10' text-anchor='middle' font-weight='bold'>跳跃连接 (Skip Concat)：直接把精准空间边缘拼回解码器</text><line x1='170' y1='75' x2='430' y2='75' stroke='#fbbf24' stroke-width='1.5' stroke-dasharray='4,3'/></svg>`,
    vis_vit_patch: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='20' y='24' width='100' height='100' rx='5' fill='#0c1a33' stroke='#60a5fa'/><line x1='53' y1='24' x2='53' y2='124' stroke='#334155'/><line x1='86' y1='24' x2='86' y2='124' stroke='#334155'/><line x1='20' y1='57' x2='120' y2='57' stroke='#334155'/><line x1='20' y1='90' x2='120' y2='90' stroke='#334155'/><text x='70' y='140' fill='#93c5fd' font-size='9.5' text-anchor='middle'>224×224 → 16×16 切块</text><line x1='120' y1='74' x2='155' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='155' y='32' width='155' height='84' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='232' y='56' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>196 Patch + [CLS] + Pos</text><text x='232' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>线性投影 768D 序列</text><text x='232' y='98' fill='#fde68a' font-size='9.5' text-anchor='middle'>与 NLP 词嵌入完全同构</text><line x1='310' y1='74' x2='340' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='340' y='28' width='240' height='92' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='460' y='56' fill='#ddd6fe' font-size='11' text-anchor='middle' font-weight='bold'>标准 Transformer Encoder</text><text x='460' y='78' fill='#cbd5e1' font-size='10' text-anchor='middle'>全局自注意力打通视觉与语言架构</text><text x='460' y='100' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>JFT-300M 预训练达 88.55% ImageNet</text></svg>`,
    vis_nerf_ray: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='20' y='26' width='125' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='82' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>相机射线采样点</text><text x='82' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>(x,y,z,θ,φ) + γ(p)</text><text x='82' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>高频 sin/cos 编码</text><line x1='145' y1='76' x2='175' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='175' y='26' width='165' height='100' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='257' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>全连接 MLP 隐式场</text><text x='257' y='74' fill='#cbd5e1' font-size='10' text-anchor='middle'>输出体密度 σ 与颜色 c</text><text x='257' y='96' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>每像素需查询 ~128 次</text><line x1='340' y1='76' x2='370' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='370' y='26' width='210' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='475' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>可微体渲染积分 C(r)</text><text x='475' y='74' fill='#cbd5e1' font-size='10' text-anchor='middle'>仅凭 2D 照片像素误差反传</text><text x='475' y='96' fill='#fbbf24' font-size='9.5' text-anchor='middle'>画质细腻，但原版渲染单帧数十秒</text></svg>`,
    vis_3dgs_splat: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='20' y='24' width='165' height='104' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='102' y='48' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>显式 3D 高斯椭球</text><ellipse cx='102' cy='82' rx='42' ry='18' transform='rotate(-15 102 82)' fill='rgba(96,165,250,0.28)' stroke='#93c5fd'/><text x='102' y='115' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>(μ, Σ, α, 球谐 SH)</text><line x1='185' y1='76' x2='215' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='215' y='24' width='175' height='104' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='302' y='48' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>Tile 瓦片光栅化 (16×16)</text><text x='302' y='74' fill='#cbd5e1' font-size='10' text-anchor='middle'>直接 3D→2D 椭圆投影排序</text><text x='302' y='96' fill='#fde68a' font-size='9.5' text-anchor='middle'>全程零神经网络前向推理</text><line x1='390' y1='76' x2='420' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='420' y='24' width='160' height='104' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='500' y='54' fill='#8fe9c7' font-size='11' text-anchor='middle' font-weight='bold'>1080p 实时漫游</text><text x='500' y='78' fill='#e2e8f0' font-size='10' text-anchor='middle'>30–100+ FPS 交互帧率</text><text x='500' y='100' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>支持直接删改局部物体</text></svg>`,
    vis_ldm_latent: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='26' width='125' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='78' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>VAE 压缩进潜空间</text><text x='78' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>512×512×3 → 64×64×4</text><text x='78' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>张量体积压缩 48 倍</text><line x1='141' y1='76' x2='168' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='168' y='26' width='220' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='278' y='50' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>潜空间 U-Net + Cross-Attention</text><text x='278' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>注入 CLIP/文本条件 τ_θ(y)</text><text x='278' y='96' fill='#fde68a' font-size='9.5' text-anchor='middle'>50–200 步 DDIM 迭代去噪</text><line x1='388' y1='76' x2='415' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='415' y='26' width='168' height='100' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='499' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>VAE 解码还原高清图</text><text x='499' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>单卡消费级显存即可出图</text><text x='499' y='96' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>催生 Stable Diffusion 生态</text></svg>`,
    vis_whisper_arch: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='140' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='88' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>30s 80-bin 梅尔频谱</text><text x='88' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>3,000 帧 → stride 2 卷积</text><text x='88' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>压缩为 1,500 声学步</text><line x1='158' y1='74' x2='186' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='186' y='26' width='175' height='96' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='273' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>Transformer Encoder-Decoder</text><text x='273' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>68 万小时多语种弱监督</text><text x='273' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>带 &lt;|lang|&gt; 任务控制符</text><line x1='361' y1='74' x2='388' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='388' y='26' width='194' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='485' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>零样本多任务输出</text><text x='485' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>标点转录 / X→en 翻译 / 语种</text><text x='485' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>跨数据集平均 RER 降 55.2%</text></svg>`,
    vis_tacotron2_mel: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='175' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='105' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>Seq2Seq + 位置敏感注意力</text><text x='105' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>字符序列 → 80 维梅尔频谱</text><text x='105' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>时间步压缩 300 倍 (80 帧/秒)</text><line x1='193' y1='74' x2='222' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='222' y='26' width='175' height='96' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='309' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>条件 WaveNet 声码器</text><text x='309' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>频谱条件还原 24kHz 波形</text><text x='309' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>省略繁琐手工语言学特征</text><line x1='397' y1='74' x2='424' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='424' y='26' width='158' height='96' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='503' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>MOS 4.526 自然度</text><text x='503' y='74' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>逼近人类录音 4.582</text><text x='503' y='94' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>奠定两段式 TTS 标准</text></svg>`,
    vis_encodec_rvq: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='155' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='95' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>SEANet 流式编码器</text><text x='95' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>24kHz 降采样 320 倍</text><text x='95' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>输出 75 潜步 / 秒</text><line x1='173' y1='74' x2='200' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='200' y='26' width='185' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='292' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>N_q 层残差矢量量化 RVQ</text><text x='292' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>逐层量化残差 (K=1024, 10bit)</text><text x='292' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>8 层 = 6.0 kbps (64× 压缩)</text><line x1='385' y1='74' x2='412' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='412' y='26' width='170' height='96' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='497' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>MS-STFT 对抗解码</text><text x='497' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>还原高保真语音与音乐</text><text x='497' y='94' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>赋能音频大模型离散 Token</text></svg>`,
    rob_shakey_loop: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='135' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='83' y='50' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>1. Sense 感知同化</text><text x='83' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>摄像头/测距/触须开关</text><text x='83' y='92' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>更新逻辑状态 S_obs</text><line x1='151' y1='72' x2='176' y2='72' stroke='#94a3b8' stroke-width='2'/><rect x='176' y='24' width='145' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='248' y='50' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>2. Plan 三角表</text><text x='248' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>A* + STRIPS 宏算子</text><text x='248' y='92' fill='#fde68a' font-size='9.5' text-anchor='middle'>每行记录前置核 K_i</text><line x1='321' y1='72' x2='346' y2='72' stroke='#94a3b8' stroke-width='2'/><rect x='346' y='24' width='236' height='96' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='464' y='50' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>3. PLANEX 执行监控与恢复</text><text x='464' y='72' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>选最大满足 K_i ⊆ S_obs 执行</text><text x='464' y='92' fill='#fca5a5' font-size='9.5' text-anchor='middle'>失败→局部回退行 i* 或触发重规划</text><path d='M 464 120 Q 275 148 83 120' fill='none' stroke='#60a5fa' stroke-width='1.5' stroke-dasharray='4,3'/></svg>`,
    rob_subsumption_layers: `<svg viewBox='0 0 600 165' style='width:100%;max-height:165px;background:#071122;border-radius:7px;'><rect x='18' y='18' width='85' height='128' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='60' y='78' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>传感器</text><text x='60' y='96' fill='#cbd5e1' font-size='9' text-anchor='middle'>声呐/触须/视觉</text><rect x='150' y='18' width='270' height='34' rx='5' fill='#1e1b4b' stroke='#c4b5fd'/><text x='285' y='39' fill='#ddd6fe' font-size='10' text-anchor='middle'>L2 探索目标 (Explore AFSM)</text><rect x='150' y='65' width='270' height='34' rx='5' fill='#0c1a33' stroke='#82c4ff'/><text x='285' y='86' fill='#93c5fd' font-size='10' text-anchor='middle'>L1 随机漫游 (Wander AFSM)</text><rect x='150' y='112' width='270' height='34' rx='5' fill='#064e3b' stroke='#8fe9c7'/><text x='285' y='133' fill='#8fe9c7' font-size='10' text-anchor='middle' font-weight='bold'>L0 避障反射 (Avoid AFSM · 最高硬抢占)</text><line x1='103' y1='35' x2='150' y2='35' stroke='#94a3b8' stroke-width='1.5'/><line x1='103' y1='82' x2='150' y2='82' stroke='#94a3b8' stroke-width='1.5'/><line x1='103' y1='129' x2='150' y2='129' stroke='#8fe9c7' stroke-width='2'/><line x1='285' y1='52' x2='285' y2='65' stroke='#fde68a' stroke-width='1.5'/><circle cx='285' cy='58' r='7' fill='#fde68a'/><text x='285' y='61' fill='#071122' font-size='8.5' text-anchor='middle' font-weight='bold'>S</text><line x1='420' y1='35' x2='475' y2='72' stroke='#94a3b8' stroke-width='1.5'/><line x1='420' y1='82' x2='475' y2='82' stroke='#94a3b8' stroke-width='1.5'/><line x1='420' y1='129' x2='475' y2='92' stroke='#8fe9c7' stroke-width='2'/><rect x='475' y='42' width='106' height='80' rx='6' fill='#0c1a33' stroke='#fca5a5'/><text x='528' y='76' fill='#fca5a5' font-size='10.5' text-anchor='middle' font-weight='bold'>电机执行器</text><text x='528' y='96' fill='#cbd5e1' font-size='9' text-anchor='middle'>硬件实时仲裁</text></svg>`,
    rob_slam_loop: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='150' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='91' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>1. 运动预测 (u_k)</text><text x='91' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>轮速计 / IMU 积分</text><text x='91' y='94' fill='#fca5a5' font-size='9.5' text-anchor='middle'>漂移与方差 P_pred 膨胀</text><line x1='166' y1='72' x2='202' y2='72' stroke='#94a3b8' stroke-width='2'/><rect x='202' y='24' width='175' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='289' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>2. 路标观测更新 (z_k)</text><text x='289' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>K = P_pred / (P_pred + R)</text><text x='289' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>联合修正位姿 x_k 与地图 m</text><line x1='377' y1='72' x2='413' y2='72' stroke='#94a3b8' stroke-width='2'/><rect x='413' y='24' width='170' height='96' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='498' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>3. 回环全局平差</text><text x='498' y='74' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>重访旧地标识别回环</text><text x='498' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>沿整条轨迹反向分摊误差</text><path d='M 498 120 Q 295 148 91 120' fill='none' stroke='#8fe9c7' stroke-width='1.5' stroke-dasharray='4,3'/></svg>`,
    rob_rt2_vla: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='20' width='145' height='46' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='88' y='41' fill='#93c5fd' font-size='9.5' text-anchor='middle' font-weight='bold'>Web 图文 VQA 数据</text><text x='88' y='56' fill='#cbd5e1' font-size='8.5' text-anchor='middle'>开放世界常识与推理</text><rect x='16' y='84' width='145' height='46' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='88' y='105' fill='#8fe9c7' font-size='9.5' text-anchor='middle' font-weight='bold'>机器人轨迹演示</text><text x='88' y='120' fill='#cbd5e1' font-size='8.5' text-anchor='middle'>视觉观测 + 7维连续+1终止</text><line x1='161' y1='43' x2='206' y2='68' stroke='#60a5fa' stroke-width='1.8'/><line x1='161' y1='107' x2='206' y2='84' stroke='#8fe9c7' stroke-width='1.8'/><rect x='206' y='34' width='160' height='82' rx='7' fill='#1e1b4b' stroke='#c4b5fd'/><text x='286' y='64' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>统一 VLM 主干 (至55B)</text><text x='286' y='84' fill='#cbd5e1' font-size='9' text-anchor='middle'>CoT 联合微调与自回归解码</text><text x='286' y='102' fill='#fde68a' font-size='9' text-anchor='middle'>55B: 1–3Hz | 5B: ~5Hz</text><line x1='366' y1='75' x2='406' y2='75' stroke='#94a3b8' stroke-width='2'/><rect x='406' y='34' width='176' height='82' rx='7' fill='#0c1a33' stroke='#fca5a5'/><text x='494' y='62' fill='#fca5a5' font-size='10' text-anchor='middle' font-weight='bold'>8 个 256 级动作 Token</text><text x='494' y='82' fill='#cbd5e1' font-size='9' text-anchor='middle'>反量化 → 6-DoF + 夹爪 + 终止</text><text x='494' y='102' fill='#8fe9c7' font-size='9' text-anchor='middle'>底层力控/围栏保护执行</text></svg>`,
    infra_data_flywheel: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='28' width='145' height='92' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='88' y='56' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>WordNet 语义树</text><text x='88' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>5,247+ 同义词集抓取</text><text x='88' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>原始候选含噪放大</text><line x1='161' y1='74' x2='196' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='196' y='28' width='180' height='92' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='286' y='56' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>众包多轮投票清洗</text><text x='286' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>k_vote 独立标注共识</text><text x='286' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>去噪 + 去重 + 质量筛选</text><line x1='376' y1='74' x2='411' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='411' y='28' width='172' height='92' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='497' y='56' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>百万级基准底座</text><text x='497' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>320万(09)→1400万+图</text><text x='497' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>催化 AlexNet 深度拐点</text></svg>`,
    infra_hbm_sram: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='150' height='100' rx='6' fill='#0c1a33' stroke='#fca5a5'/><text x='91' y='50' fill='#fca5a5' font-size='10.5' text-anchor='middle' font-weight='bold'>慢速大显存 HBM</text><text x='91' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>仅存 Q, K, V, O 与</text><text x='91' y='90' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>O(N) 统计量 (无 N×N)</text><line x1='166' y1='74' x2='206' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='206' y='24' width='200' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='306' y='50' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>高速片上 SRAM 分块融合</text><text x='306' y='72' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>Tiling Q_i, K_j, V_j</text><text x='306' y='92' fill='#fde68a' font-size='9.5' text-anchor='middle'>Online Softmax 原地归约</text><line x1='406' y1='74' x2='442' y2='74' stroke='#60a5fa' stroke-width='2'/><rect x='442' y='24' width='142' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='513' y='50' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>数学完全等价</text><text x='513' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>显存省至 20×</text><text x='513' y='92' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>GPT-2 达 7.6× 加速</text></svg>`,
    infra_osworld_loop: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='26' width='150' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='91' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>确定性 OS 快照</text><text x='91' y='76' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>Ubuntu(369)/Win(43)</text><text x='91' y='96' fill='#fde68a' font-size='9' text-anchor='middle'>真实跨应用与文件 I/O</text><line x1='166' y1='74' x2='200' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='200' y='26' width='175' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='287' y='54' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>多步 GUI/Bash 交互</text><text x='287' y='76' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>截图/无障碍树 → 动作</text><text x='287' y='96' fill='#fca5a5' font-size='9' text-anchor='middle'>防口头欺骗与数据污染</text><line x1='375' y1='74' x2='409' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='409' y='26' width='175' height='96' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='496' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>最终状态断言脚本</text><text x='496' y='76' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>直接核验文件/配置结果</text><text x='496' y='96' fill='#fde68a' font-size='9' text-anchor='middle'>人类 >72.36% vs 模型 12.24%</text></svg>`,
    infra_sae_dict: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='28' width='145' height='92' rx='6' fill='#0c1a33' stroke='#fca5a5'/><text x='88' y='56' fill='#fca5a5' font-size='10.5' text-anchor='middle' font-weight='bold'>多义混叠激活 x</text><text x='88' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>低维叠加态 (Superposition)</text><text x='88' y='98' fill='#cbd5e1' font-size='9' text-anchor='middle'>单神经元混叠多概念</text><line x1='161' y1='74' x2='196' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='196' y='20' width='185' height='108' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='288' y='48' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>过完备稀疏字典 f</text><text x='288' y='70' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>M ≫ d + L1 稀疏惩罚</text><text x='288' y='90' fill='#cbd5e1' font-size='9' text-anchor='middle'>每次仅少数单义特征激活</text><text x='288' y='110' fill='#fde68a' font-size='9' text-anchor='middle'>支持白盒审计与钳制干预</text><line x1='381' y1='74' x2='416' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='416' y='28' width='168' height='92' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='500' y='56' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>线性保真重构 x̂</text><text x='500' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>||x − x̂||² + λ||f||₁</text><text x='500' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>留意残差与字典不完备性</text></svg>`,
    infra_nist_rmf: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='18' y='14' width='564' height='36' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='300' y='36' fill='#ddd6fe' font-size='11' text-anchor='middle' font-weight='bold'>GOVERN 治理（贯穿全生命周期的制度、权责与风险文化）</text><rect x='18' y='64' width='172' height='74' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='104' y='90' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>1. MAP 语境映射</text><text x='104' y='114' fill='#cbd5e1' font-size='9' text-anchor='middle'>界定用途、危害与影响范围</text><line x1='190' y1='101' x2='214' y2='101' stroke='#94a3b8' stroke-width='2'/><rect x='214' y='64' width='172' height='74' rx='6' fill='#0c1a33' stroke='#fde68a'/><text x='300' y='90' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>2. MEASURE 定量度量</text><text x='300' y='114' fill='#cbd5e1' font-size='9' text-anchor='middle'>基准测试、红队与偏置审计</text><line x1='386' y1='101' x2='410' y2='101' stroke='#94a3b8' stroke-width='2'/><rect x='410' y='64' width='172' height='74' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='496' y='90' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>3. MANAGE 缓解管控</text><text x='496' y='114' fill='#e2e8f0' font-size='9' text-anchor='middle'>人工复核、护栏门禁与熔断</text></svg>`,
    infra_af2_pipe: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='28' width='145' height='92' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='88' y='56' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>MSA + Pair 输入</text><text x='88' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>共演化序列 + 残基对</text><text x='88' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>三角几何一致性先验</text><line x1='161' y1='74' x2='196' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='196' y='28' width='185' height='92' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='288' y='56' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>48 Evoformer × 4 轮</text><text x='288' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>双轨注意力协同精炼</text><text x='288' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>4 次前向执行</text><line x1='381' y1='74' x2='416' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='416' y='28' width='168' height='92' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='500' y='56' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>SE(3) 3D 原子坐标</text><text x='500' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>Cα 0.96 Å / 全原子 1.5 Å</text><text x='500' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>附带 pLDDT 置信度</text></svg>`,
    rag_bm25_curve: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='24' width='170' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='103' y='48' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>词频 TF 饱和控制 (k₁)</text><text x='103' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>tf=3 → 1.571｜tf=30 → 2.115</text><text x='103' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>封顶上限 1+k₁ = 2.2</text><line x1='188' y1='74' x2='214' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='214' y='24' width='170' height='100' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='299' y='48' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>文档长度归一 (b=0.75)</text><text x='299' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>压制超长手册天然占优</text><text x='299' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>精准守住型号与报错码</text><line x1='384' y1='74' x2='410' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='410' y='24' width='172' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='496' y='48' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>混合检索另一极</text><text x='496' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>BM25 (词法) + HNSW (语义)</text><text x='496' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>经 RRF 融合送入重排</text></svg>`,
    rag_hnsw_layers: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='24' y='18' width='552' height='34' rx='5' fill='#1e1b4b' stroke='#c4b5fd'/><text x='300' y='39' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>Layer 2 (最稀疏高速路)：少量枢纽节点长距跳跃粗定位</text><rect x='24' y='60' width='552' height='34' rx='5' fill='#0c1a33' stroke='#60a5fa'/><text x='300' y='81' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>Layer 1 (中层近邻图)：中等跨度缩小搜索半径</text><rect x='24' y='102' width='552' height='36' rx='5' fill='#064e3b' stroke='#8fe9c7'/><text x='300' y='124' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>Layer 0 (全量向量层)：密集近邻精细锁定 Top-K ｜ 复杂度 O(log N)</text></svg>`,
    rag_pipeline_arch: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='16' y='26' width='135' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='83' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>非参数外部知识库</text><text x='83' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>分块 Chunking + 索引</text><text x='83' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>随时热更新免重训</text><line x1='151' y1='74' x2='178' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='178' y='26' width='165' height='96' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='260' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>检索 + Reranker 精排</text><text x='260' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>召回 Top-K 证据片段</text><text x='260' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>低相关性拦截防瞎编</text><line x1='343' y1='74' x2='370' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='370' y='26' width='212' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='476' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>参数化生成器 (LLM)</text><text x='476' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>依据证据作答 + 引文溯源</text><text x='476' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>大幅压低事实幻觉</text></svg>`,
    agent_react_loop: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='20' y='28' width='155' height='92' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='97' y='54' fill='#ddd6fe' font-size='11' text-anchor='middle' font-weight='bold'>1. Thought (思考)</text><text x='97' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>拆解子目标、决定工具</text><line x1='175' y1='74' x2='210' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='210' y='28' width='155' height='92' rx='6' fill='#0c1a33' stroke='#f59e0b'/><text x='287' y='54' fill='#fde68a' font-size='11' text-anchor='middle' font-weight='bold'>2. Action (行动)</text><text x='287' y='78' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>调用外部搜索/API/代码</text><line x1='365' y1='74' x2='400' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='400' y='28' width='180' height='92' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='490' y='54' fill='#8fe9c7' font-size='11' text-anchor='middle' font-weight='bold'>3. Observation (观察)</text><text x='490' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>真实环境结果写回上下文</text><path d='M 490 120 Q 300 145 97 120' fill='none' stroke='#60a5fa' stroke-width='1.5' stroke-dasharray='4,3'/></svg>`,
    agent_harness_layers: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='18' y='24' width='175' height='104' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='105' y='48' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>11.02.01 上下文工程</text><text x='105' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>工具返回裁剪与历史压缩</text><text x='105' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>防止 32K 窗口 4 轮爆仓</text><rect x='212' y='24' width='175' height='104' rx='6' fill='#0c1a33' stroke='#f59e0b'/><text x='299' y='48' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>11.02.02 沙盒与门控</text><text x='299' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>容器隔离执行代码</text><text x='299' y='94' fill='#fca5a5' font-size='9.5' text-anchor='middle'>外部写操作弹确认卡</text><rect x='406' y='24' width='176' height='104' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='494' y='48' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>11.02.03 重试与熔断</text><text x='494' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>超时指数退避重试</text><text x='494' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>连续报错强制切换回退</text></svg>`,
    agent_mcp_usbc: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='145' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='90' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>M 个 AI 宿主 (Client)</text><text x='90' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>IDE / 桌面端 / Agent</text><line x1='163' y1='74' x2='210' y2='74' stroke='#fbbf24' stroke-width='2.5'/><rect x='210' y='26' width='180' height='96' rx='6' fill='#1e1b4b' stroke='#fbbf24'/><text x='300' y='50' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>MCP 标准总线 (JSON-RPC)</text><text x='300' y='74' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>Tools / Resources / Prompts</text><text x='300' y='96' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>M×N 降至 M+N 即插即用</text><line x1='390' y1='74' x2='437' y2='74' stroke='#fbbf24' stroke-width='2.5'/><rect x='437' y='26' width='145' height='96' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='509' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>N 个 MCP Server</text><text x='509' y='74' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>Git / DB / Slack / 网盘</text></svg>`,
    agent_memgpt_os: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='20' y='24' width='255' height='106' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='147' y='46' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>主存上下文窗口 (RAM)</text><text x='147' y='70' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>核心记忆块 Core Memory (常驻)</text><text x='147' y='92' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>FIFO 对话队列 (超 70% 触发分页)</text><line x1='275' y1='64' x2='335' y2='64' stroke='#fbbf24' stroke-width='2'/><text x='305' y='54' fill='#fde68a' font-size='9' text-anchor='middle'>写入</text><line x1='335' y1='90' x2='275' y2='90' stroke='#8fe9c7' stroke-width='2'/><text x='305' y='108' fill='#8fe9c7' font-size='9' text-anchor='middle'>换回</text><rect x='335' y='24' width='245' height='106' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='457' y='46' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>外部持久存储 (Disk)</text><text x='457' y='72' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>Recall Storage (完整流水历史)</text><text x='457' y='94' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>Archival Storage (向量知识归档)</text></svg>`,
    agent_multi_orch: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='200' y='16' width='200' height='40' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='300' y='40' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>Orchestrator 主控 (4K 精简窗)</text><line x1='240' y1='56' x2='100' y2='86' stroke='#94a3b8' stroke-width='1.5'/><line x1='300' y1='56' x2='300' y2='86' stroke='#94a3b8' stroke-width='1.5'/><line x1='360' y1='56' x2='500' y2='86' stroke='#94a3b8' stroke-width='1.5'/><rect x='22' y='86' width='156' height='46' rx='5' fill='#0c1a33' stroke='#60a5fa'/><text x='100' y='108' fill='#93c5fd' font-size='9.5' text-anchor='middle' font-weight='bold'>Worker 1 (洁净 25K)</text><text x='100' y='124' fill='#cbd5e1' font-size='9' text-anchor='middle'>返回带 URL 摘要</text><rect x='222' y='86' width='156' height='46' rx='5' fill='#0c1a33' stroke='#8fe9c7'/><text x='300' y='108' fill='#8fe9c7' font-size='9.5' text-anchor='middle' font-weight='bold'>Worker 2 (洁净 25K)</text><text x='300' y='124' fill='#cbd5e1' font-size='9' text-anchor='middle'>并行独立执行</text><rect x='422' y='86' width='156' height='46' rx='5' fill='#0c1a33' stroke='#f59e0b'/><text x='500' y='108' fill='#fde68a' font-size='9.5' text-anchor='middle' font-weight='bold'>Worker k (洁净 25K)</text><text x='500' y='124' fill='#cbd5e1' font-size='9' text-anchor='middle'>耗时 max(t_i)</text></svg>`,
    mm_clip_contrast: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='18' y='24' width='135' height='46' rx='5' fill='#0c1a33' stroke='#60a5fa'/><text x='85' y='44' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>图像编码器 (ViT)</text><text x='85' y='60' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>输出 L2 归一向量 I_i</text><rect x='18' y='84' width='135' height='46' rx='5' fill='#0c1a33' stroke='#8fe9c7'/><text x='85' y='104' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>文本编码器</text><text x='85' y='120' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>输出 L2 归一向量 T_j</text><line x1='153' y1='47' x2='195' y2='72' stroke='#94a3b8' stroke-width='2'/><line x1='153' y1='107' x2='195' y2='82' stroke='#94a3b8' stroke-width='2'/><rect x='195' y='24' width='185' height='106' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='287' y='48' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>N×N 对称对比矩阵</text><text x='287' y='74' fill='#8fe9c7' font-size='10' text-anchor='middle'>对角线正样本拉近</text><text x='287' y='94' fill='#fca5a5' font-size='9.5' text-anchor='middle'>N²−N 错配负样本推远</text><text x='287' y='114' fill='#fde68a' font-size='9' text-anchor='middle'>4 亿互联网图文对 (WIT)</text><line x1='380' y1='77' x2='408' y2='77' stroke='#94a3b8' stroke-width='2'/><rect x='408' y='28' width='174' height='98' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='495' y='56' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>零样本开放词表迁移</text><text x='495' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>无需微调直接分类/检索</text><text x='495' y='98' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>ViT-L/14@336px +2.6%</text></svg>`,
    mm_blip2_qformer: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='130' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='83' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>冻结图像编码器</text><text x='83' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>输出 257 视觉特征</text><text x='83' y='94' fill='#94a3b8' font-size='9.5' text-anchor='middle'>❄️ 参数完全冻结</text><line x1='148' y1='74' x2='176' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='176' y='26' width='215' height='96' rx='6' fill='#1e1b4b' stroke='#fbbf24'/><text x='283' y='50' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>Q-Former (188M 可训)</text><text x='283' y='74' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>32 个可学习 Query 信息漏斗</text><text x='283' y='96' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>两阶段：表示对齐 → 生成引导</text><line x1='391' y1='74' x2='418' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='418' y='26' width='164' height='96' rx='6' fill='#0c1a33' stroke='#8fe9c7'/><text x='500' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>冻结大语言模型</text><text x='500' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>只接收 32 个视觉 Token</text><text x='500' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>可训参数少 54×</text></svg>`,
    mm_llava_proj: `<svg viewBox='0 0 600 150' style='width:100%;max-height:150px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='145' height='96' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='90' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>CLIP ViT 全量 Patch</text><text x='90' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>保留 256 个空间块</text><text x='90' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>不压缩局部细节</text><line x1='163' y1='74' x2='190' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='190' y='26' width='170' height='96' rx='6' fill='#0c1a33' stroke='#f59e0b'/><text x='275' y='52' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>极简投影矩阵 W</text><text x='275' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>1024→5120 (~5.25M)</text><text x='275' y='94' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>映射进 LLM 词空间</text><line x1='360' y1='74' x2='388' y2='74' stroke='#94a3b8' stroke-width='2'/><rect x='388' y='26' width='194' height='96' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='485' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>Vicuna/LLaMA 指令微调</text><text x='485' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>158K GPT-4 合成视觉对话</text><text x='485' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>ScienceQA 92.53%</text></svg>`,
    mm_dit_block: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='145' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='90' y='52' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>潜空间 Patchify</text><text x='90' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>32×32 潜图 → p=2 切块</text><text x='90' y='94' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>256 个时空扩展 Token</text><line x1='163' y1='76' x2='190' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='190' y='26' width='205' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='292' y='50' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>DiT Block (adaLN-Zero)</text><text x='292' y='74' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>时间步 t + 条件回归 (γ, β, α)</text><text x='292' y='96' fill='#fde68a' font-size='9.5' text-anchor='middle'>取代卷积 U-Net 去噪主干</text><line x1='395' y1='76' x2='422' y2='76' stroke='#94a3b8' stroke-width='2'/><rect x='422' y='26' width='160' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='502' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>Gflops 缩放律</text><text x='502' y='74' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>DiT-XL/2 FID 2.27</text><text x='502' y='96' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>直通 Sora/FLUX 时空底座</text></svg>`,
    vis_sift_pipeline: `<svg viewBox='0 0 600 168' style='width:100%;max-height:168px;background:#071122;border-radius:7px;'><rect x='14' y='24' width='125' height='108' rx='7' fill='#0c1a33' stroke='#60a5fa'/><text x='76' y='44' fill='#93c5fd' font-size='11' text-anchor='middle' font-weight='bold'>1. DoG 尺度空间</text><rect x='30' y='54' width='92' height='14' rx='3' fill='#1e3a8a'/><text x='76' y='65' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>k²σ − kσ (精细)</text><rect x='30' y='74' width='92' height='16' rx='3' fill='#1d4ed8'/><text x='76' y='86' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>kσ − σ (当前层)</text><rect x='30' y='96' width='92' height='18' rx='3' fill='#2563eb'/><text x='76' y='109' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>降采样 Octave</text><line x1='139' y1='78' x2='160' y2='78' stroke='#94a3b8' stroke-width='2'/><rect x='160' y='24' width='125' height='108' rx='7' fill='#0c1a33' stroke='#8fe9c7'/><text x='222' y='44' fill='#8fe9c7' font-size='11' text-anchor='middle' font-weight='bold'>2. 26 邻域极值过滤</text><text x='222' y='68' fill='#cbd5e1' font-size='10' text-anchor='middle'>同层 8 邻域 +</text><text x='222' y='84' fill='#cbd5e1' font-size='10' text-anchor='middle'>上下两层各 9 邻域</text><text x='222' y='106' fill='#fde68a' font-size='9.5' text-anchor='middle'>去低对比度 &amp; 边缘点</text><line x1='285' y1='78' x2='306' y2='78' stroke='#94a3b8' stroke-width='2'/><rect x='306' y='24' width='122' height='108' rx='7' fill='#0c1a33' stroke='#f59e0b'/><text x='367' y='44' fill='#fde68a' font-size='11' text-anchor='middle' font-weight='bold'>3. 主方向对齐</text><circle cx='367' cy='84' r='24' fill='none' stroke='#f59e0b' stroke-dasharray='3,2'/><line x1='367' y1='84' x2='386' y2='68' stroke='#fbbf24' stroke-width='2.5'/><text x='367' y='121' fill='#cbd5e1' font-size='9.5' text-anchor='middle'>旋转坐标系对齐主峰</text><line x1='428' y1='78' x2='448' y2='78' stroke='#94a3b8' stroke-width='2'/><rect x='448' y='24' width='138' height='108' rx='7' fill='#0c1a33' stroke='#c4b5fd'/><text x='517' y='44' fill='#ddd6fe' font-size='11' text-anchor='middle' font-weight='bold'>4. 4×4×8 = 128D 描述符</text><text x='517' y='68' fill='#cbd5e1' font-size='10' text-anchor='middle'>16 个子块 × 8 方向</text><text x='517' y='86' fill='#cbd5e1' font-size='10' text-anchor='middle'>三线性插值 + L2 归一</text><text x='517' y='108' fill='#8fe9c7' font-size='9.5' text-anchor='middle'>Ratio Test &lt; 0.8 匹配</text><text x='300' y='154' fill='#94a3b8' font-size='10.5' text-anchor='middle'>Lowe (1999/2004) SIFT：尺度空间极值检测 → 关键点过滤 → 旋转对齐 → 128 维梯度直方图</text></svg>`,
    lang_moe_routing: `
      <div class="kb-diagram-box">
        <svg viewBox="0 0 400 165" aria-label="稀疏混合专家 MoE Top-2 路由与激活参数示意图">
          <rect x="14" y="46" width="82" height="48" rx="6" fill="#132544" stroke="#82c4ff"/><text x="55" y="67" text-anchor="middle" fill="#82c4ff" font-size="10" font-weight="700">门控 Router</text><text x="55" y="83" text-anchor="middle" fill="#fff" font-size="9">Top-2 选择</text>
          <line x1="96" y1="62" x2="136" y2="38" stroke="#8fe9c7" stroke-width="2"/>
          <line x1="96" y1="78" x2="136" y2="100" stroke="#8fe9c7" stroke-width="2"/>
          <rect x="136" y="16" width="128" height="42" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="34" text-anchor="middle" fill="#8fe9c7" font-size="9.8" font-weight="700">专家 E₁ (选中 w=0.731)</text><text x="200" y="49" text-anchor="middle" fill="#fff" font-size="8.8">得分 2.0 → 参与计算</text>
          <rect x="136" y="76" width="128" height="42" rx="6" fill="#0d2922" stroke="#8fe9c7"/><text x="200" y="94" text-anchor="middle" fill="#8fe9c7" font-size="9.8" font-weight="700">专家 E₃ (选中 w=0.269)</text><text x="200" y="109" text-anchor="middle" fill="#fff" font-size="8.8">得分 1.0 → 其余 6 专家休眠</text>
          <line x1="264" y1="37" x2="294" y2="62" stroke="#8fe9c7" stroke-width="1.8"/>
          <line x1="264" y1="97" x2="294" y2="74" stroke="#8fe9c7" stroke-width="1.8"/>
          <rect x="294" y="42" width="92" height="54" rx="6" fill="#312e59" stroke="#c4b5fd"/><text x="340" y="61" text-anchor="middle" fill="#ddd6fe" font-size="9.8" font-weight="700">总参 46.7B</text><text x="340" y="79" text-anchor="middle" fill="#8fe9c7" font-size="9.5" font-weight="700">每词激活 12.9B</text>
          <text x="200" y="148" text-anchor="middle" fill="#93c5fd" font-size="9.5">将“总知识容量”与“单步前向计算量”解耦，实现大模型高吞吐推理</text>
        </svg>
        <div class="kb-diagram-cap">图解：Mixtral 8×7B 通过 Top-2 稀疏路由，以约 12.9B 激活计算量撬动 46.7B 总参数容量。</div>
      </div>
    `,
    rlvr_grpo_flow: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='14' y='24' width='145' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='86' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>组采样 G 条轨迹</text><text x='86' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>o₁, o₂, ..., o_G</text><text x='86' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>免 Critic 价值网络</text><line x1='159' y1='74' x2='205' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='205' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='292' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>客观规则验证器 (RLVR)</text><text x='292' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>数学真值 / 代码单元测试</text><text x='292' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>r_i ∈ {0, 1} 零主观作弊</text><line x1='380' y1='74' x2='422' y2='74' stroke='#fbbf24' stroke-width='2'/><rect x='422' y='24' width='162' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='503' y='54' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>GRPO 组内相对优势</text><text x='503' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>A_i = (r_i − μ) / σ</text><text x='503' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>涌现长思考与自我反思</text></svg>`,
    dl_mla_kv_compress: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='165' height='100' rx='6' fill='#0c1a33' stroke='#fca5a5'/><text x='98' y='54' fill='#fca5a5' font-size='10.5' text-anchor='middle' font-weight='bold'>标准 MHA KV Cache</text><text x='98' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>2 × n_h × d_h (32,768维)</text><text x='98' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>长上下文显存急剧膨胀</text><line x1='181' y1='74' x2='225' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='225' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='312' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>MLA 低秩联合压缩</text><text x='312' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>c_t^{KV} (512) + k_t^R (64)</text><text x='312' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>显存压缩超 93%</text><line x1='400' y1='74' x2='436' y2='74' stroke='#60a5fa' stroke-width='2'/><rect x='436' y='24' width='148' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='510' y='54' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>推理矩阵吸收</text><text x='510' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>W^{UK} 吸收进 W^{UQ}</text><text x='510' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>无需还原大 KV 矩阵</text></svg>`,
    dl_flow_straight: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='18' y='26' width='130' height='96' rx='6' fill='#0c1a33' stroke='#94a3b8'/><text x='83' y='58' fill='#cbd5e1' font-size='10.5' text-anchor='middle' font-weight='bold'>纯噪声分布 p₀</text><text x='83' y='82' fill='#94a3b8' font-size='9.5' text-anchor='middle'>t = 0, x₀ ~ N(0, I)</text><line x1='148' y1='74' x2='442' y2='74' stroke='#8fe9c7' stroke-width='2.5'/><text x='295' y='62' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>直线 ODE 速度场 v_θ(x_t, t) ≈ x₁ − x₀</text><text x='295' y='94' fill='#fde68a' font-size='9.5' text-anchor='middle'>极低离散化误差 · 支持少步快速采样</text><rect x='442' y='26' width='140' height='96' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='512' y='58' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>目标数据分布 p₁</text><text x='512' y='82' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>t = 1, x₁ ~ p_data</text></svg>`,
    mm_native_omni_arch: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='20' width='150' height='112' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='91' y='48' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>异构原始模态输入</text><text x='91' y='72' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>文本 BPE / 图像 Patch</text><text x='91' y='92' fill='#fde68a' font-size='9.5' text-anchor='middle'>音频离散帧 (含韵律)</text><line x1='166' y1='76' x2='212' y2='76' stroke='#8fe9c7' stroke-width='2'/><rect x='212' y='20' width='180' height='112' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='302' y='52' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>早期融合统一 Transformer</text><text x='302' y='76' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>QK-Norm 稳定跨模态注意</text><text x='302' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>零文本中间转录信息损失</text><line x1='392' y1='76' x2='432' y2='76' stroke='#c4b5fd' stroke-width='2'/><rect x='432' y='20' width='152' height='112' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='508' y='52' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>全双工原生流式输出</text><text x='508' y='76' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>亚秒级响应 (~320 ms)</text><text x='508' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>文字 + 语音 + 视觉生成</text></svg>`,
    mm_spacetime_patches: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='155' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='93' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>原始视频 + 动作控制</text><text x='93' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>T × H × W 时空像素流</text><text x='93' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>可选相机位姿/动作输入</text><line x1='171' y1='74' x2='212' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='212' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='299' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>3D VAE + 时空 Patch</text><text x='299' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>压缩为统一时空 Token</text><text x='299' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>DiT 全局时空去噪推演</text><line x1='387' y1='74' x2='425' y2='74' stroke='#fbbf24' stroke-width='2'/><rect x='425' y='24' width='159' height='100' rx='6' fill='#1e1b4b' stroke='#fbbf24'/><text x='504' y='54' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>潜空间物理环境模拟</text><text x='504' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>预测未来帧与交互后果</text><text x='504' y='98' fill='#fca5a5' font-size='9' text-anchor='middle'>前沿观测：物理一致性持续演进</text></svg>`,
    agent_gui_grounding: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='160' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='96' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>隔离沙盒屏幕截图</text><text x='96' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>1× 逻辑分辨率帧画面</text><text x='96' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>无需目标软件提供 API</text><line x1='176' y1='74' x2='218' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='218' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='305' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>VLM 空间定位 Grounding</text><text x='305' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>输出归一化坐标 (u, v)</text><text x='305' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>映射为逻辑像素 (x_px, y_px)</text><line x1='393' y1='74' x2='432' y2='74' stroke='#fbbf24' stroke-width='2'/><rect x='432' y='24' width='152' height='100' rx='6' fill='#1e1b4b' stroke='#fbbf24'/><text x='508' y='54' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>键鼠原语闭环执行</text><text x='508' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>Click / Type / Hotkey</text><text x='508' y='98' fill='#fca5a5' font-size='9' text-anchor='middle'>高危动作人工确认门控</text></svg>`,
    rag_graphrag_community: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='160' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='96' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>实体关系图谱构建</text><text x='96' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>LLM 抽取三元组 (V, E)</text><text x='96' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>跨文档多跳关系连通</text><line x1='176' y1='74' x2='216' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='216' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='303' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>Leiden 层级社区摘要</text><text x='303' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>预生成多粒度主题摘要</text><text x='303' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>全局语料视图高度浓缩</text><line x1='391' y1='74' x2='430' y2='74' stroke='#c4b5fd' stroke-width='2'/><rect x='430' y='24' width='154' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='507' y='54' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>Map-Reduce 全局检索</text><text x='507' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>过滤相关社区后汇总</text><text x='507' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>攻克全局归纳盲区</text></svg>`,
    infra_paged_kv: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='165' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='98' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>连续逻辑 KV 序列</text><text x='98' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>按每块 B=16 Token 切分</text><text x='98' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>随生成进度按需申请</text><line x1='181' y1='74' x2='222' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='222' y='24' width='165' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='304' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>块表映射 (Block Table)</text><text x='304' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>逻辑页 → 非连续物理页</text><text x='304' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>支持写时复制前缀共享</text><line x1='387' y1='74' x2='426' y2='74' stroke='#c4b5fd' stroke-width='2'/><rect x='426' y='24' width='158' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='505' y='54' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>非连续 HBM 物理块池</text><text x='505' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>显存浪费降至 &lt; 4%</text><text x='505' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>并发吞吐提升 2×–4×</text></svg>`,
    infra_spec_decode: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='165' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='98' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>草稿模型 / 投机头</text><text x='98' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>快速连猜 γ 个候选词</text><text x='98' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>计算开销极低</text><line x1='181' y1='74' x2='222' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='222' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='309' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>目标大模型单次并行验证</text><text x='309' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>单次权重搬运校验 γ+1 位</text><text x='309' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>打破 Memory-bound 瓶颈</text><line x1='397' y1='74' x2='434' y2='74' stroke='#c4b5fd' stroke-width='2'/><rect x='434' y='24' width='150' height='100' rx='6' fill='#1e1b4b' stroke='#c4b5fd'/><text x='509' y='54' fill='#ddd6fe' font-size='10.5' text-anchor='middle' font-weight='bold'>无损拒绝采样输出</text><text x='509' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>边缘分布 100% 严格守恒</text><text x='509' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>单请求提速 2×–3.5×</text></svg>`,
    rob_vla_flow_chunk: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='160' height='100' rx='6' fill='#0c1a33' stroke='#60a5fa'/><text x='96' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>双视角图像 + 语言指令</text><text x='96' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>第三人称 + 腕部相机</text><text x='96' y='98' fill='#94a3b8' font-size='9' text-anchor='middle'>跨本体机器人状态 q_t</text><line x1='176' y1='74' x2='218' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='218' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='305' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>VLM + 流匹配动作专家</text><text x='305' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>并行生成连续动作块 A_t</text><text x='305' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>消除 256 档离散阶梯误差</text><line x1='393' y1='74' x2='432' y2='74' stroke='#fbbf24' stroke-width='2'/><rect x='432' y='24' width='152' height='100' rx='6' fill='#1e1b4b' stroke='#fbbf24'/><text x='508' y='54' fill='#fde68a' font-size='10.5' text-anchor='middle' font-weight='bold'>50 Hz 高频闭环操控</text><text x='508' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>滚动时域重规划 + 平滑</text><text x='508' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>胜任叠衣等灵巧任务</text></svg>`,
    infra_model_collapse: `<svg viewBox='0 0 600 155' style='width:100%;max-height:155px;background:#071122;border-radius:7px;'><rect x='16' y='24' width='165' height='100' rx='6' fill='#0c1a33' stroke='#fca5a5'/><text x='98' y='54' fill='#fca5a5' font-size='10.5' text-anchor='middle' font-weight='bold'>无过滤自食递归训练</text><text x='98' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>σ_n² = ((M−1)/M)ⁿ σ₀²</text><text x='98' y='98' fill='#fca5a5' font-size='9' text-anchor='middle'>长尾知识消失 · 分布坍塌</text><line x1='181' y1='74' x2='222' y2='74' stroke='#8fe9c7' stroke-width='2'/><rect x='222' y='24' width='175' height='100' rx='6' fill='#064e3b' stroke='#8fe9c7'/><text x='309' y='54' fill='#8fe9c7' font-size='10.5' text-anchor='middle' font-weight='bold'>安全合成闭环双铁律</text><text x='309' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>① 保留真实人类数据累加</text><text x='309' y='98' fill='#fde68a' font-size='9' text-anchor='middle'>② 外部客观验证器筛选</text><line x1='397' y1='74' x2='434' y2='74' stroke='#60a5fa' stroke-width='2'/><rect x='434' y='24' width='150' height='100' rx='6' fill='#1e1b4b' stroke='#60a5fa'/><text x='509' y='54' fill='#93c5fd' font-size='10.5' text-anchor='middle' font-weight='bold'>正向能力螺旋进化</text><text x='509' y='78' fill='#e2e8f0' font-size='9.5' text-anchor='middle'>突破人类标注数量上限</text><text x='509' y='98' fill='#8fe9c7' font-size='9' text-anchor='middle'>锚定分布尾部不漂移</text></svg>`,
  };

  const MATH_BLOCKS = {
    pac_ray_fail: `<div class="kb-math-box"><math display="block"><mi>P</mi><mrow><mo>(</mo><mi>R</mi><mo>(</mo><mover><mi>c</mi><mo>^</mo></mover><mo>)</mo><mo>&gt;</mo><mi>&#x03B5;</mi><mo>)</mo></mrow><mo>&#x2264;</mo><msup><mrow><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mi>&#x03B5;</mi><mo>)</mo></mrow><mi>n</mi></msup><mo>&#x2264;</mo><msup><mi>e</mi><mrow><mo>&#x2212;</mo><mi>&#x03B5;</mi><mi>n</mi></mrow></msup><mo>&#x2264;</mo><mi>&#x03B4;</mi><mspace width="0.8em"/><mo>&#x27F9;</mo><mspace width="0.8em"/><mi>n</mi><mo>&#x2265;</mo><mfrac><mn>1</mn><mi>&#x03B5;</mi></mfrac><mi>ln</mi><mfrac><mn>1</mn><mi>&#x03B4;</mi></mfrac></math></div>`,
    pac_finite_bound: `<div class="kb-math-box"><math display="block"><mi>n</mi><mo>&#x2265;</mo><mfrac><mn>1</mn><mi>&#x03B5;</mi></mfrac><mrow><mo>(</mo><mi>ln</mi><mrow><mo>|</mo><mi>&#x210B;</mi><mo>|</mo></mrow><mo>+</mo><mi>ln</mi><mfrac><mn>1</mn><mi>&#x03B4;</mi></mfrac><mo>)</mo></mrow></math></div>`,
    cart_gini_split: `<div class="kb-math-box"><math display="block"><mi>Gini</mi><mo>(</mo><mi>D</mi><mo>)</mo><mo>=</mo><mn>1</mn><mo>&#x2212;</mo><munderover><mo>&#x2211;</mo><mrow><mi>k</mi><mo>=</mo><mn>1</mn></mrow><mi>K</mi></munderover><msubsup><mi>p</mi><mi>k</mi><mn>2</mn></msubsup><mo>,</mo><mspace width="1.2em"/><msub><mi>Gini</mi><mtext>split</mtext></msub><mo>(</mo><mi>D</mi><mo>)</mo><mo>=</mo><mfrac><mrow><mo>|</mo><msub><mi>D</mi><mi>L</mi></msub><mo>|</mo></mrow><mrow><mo>|</mo><mi>D</mi><mo>|</mo></mrow></mfrac><mi>Gini</mi><mo>(</mo><msub><mi>D</mi><mi>L</mi></msub><mo>)</mo><mo>+</mo><mfrac><mrow><mo>|</mo><msub><mi>D</mi><mi>R</mi></msub><mo>|</mo></mrow><mrow><mo>|</mo><mi>D</mi><mo>|</mo></mrow></mfrac><mi>Gini</mi><mo>(</mo><msub><mi>D</mi><mi>R</mi></msub><mo>)</mo></math></div>`,
    cart_ccp: `<div class="kb-math-box"><math display="block"><msub><mi>R</mi><mi>&#x03B1;</mi></msub><mo>(</mo><mi>T</mi><mo>)</mo><mo>=</mo><mi>R</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>+</mo><mi>&#x03B1;</mi><mrow><mo>|</mo><mi>T</mi><mo>|</mo></mrow></math></div>`,
    rf_var_decomp: `<div class="kb-math-box"><math display="block"><mi>Var</mi><mrow><mo>(</mo><mfrac><mn>1</mn><mi>B</mi></mfrac><munderover><mo>&#x2211;</mo><mrow><mi>b</mi><mo>=</mo><mn>1</mn></mrow><mi>B</mi></munderover><msub><mi>T</mi><mi>b</mi></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>)</mo></mrow><mo>=</mo><mi>&#x03C1;</mi><msup><mi>&#x03C3;</mi><mn>2</mn></msup><mo>+</mo><mfrac><mrow><mn>1</mn><mo>&#x2212;</mo><mi>&#x03C1;</mi></mrow><mi>B</mi></mfrac><msup><mi>&#x03C3;</mi><mn>2</mn></msup></math></div>`,
    rf_oob_prob: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><mi>i</mi><mo>&#x2209;</mo><msub><mi>D</mi><mi>b</mi></msub><mo>)</mo><mo>=</mo><msup><mrow><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mfrac><mn>1</mn><mi>N</mi></mfrac><mo>)</mo></mrow><mi>N</mi></msup><mspace width="0.5em"/><mo>&#x27F6;</mo><mspace width="0.5em"/><msup><mi>e</mi><mrow><mo>&#x2212;</mo><mn>1</mn></mrow></msup><mo>&#x2248;</mo><mn>0.368</mn></math></div>`,
    gbdt_pseudo_res: `<div class="kb-math-box"><math display="block"><msub><mi>r</mi><mrow><mi>i</mi><mi>m</mi></mrow></msub><mo>=</mo><mo>&#x2212;</mo><msub><mrow><mo>[</mo><mfrac><mrow><mo>&#x2202;</mo><mi>L</mi><mo>(</mo><msub><mi>y</mi><mi>i</mi></msub><mo>,</mo><mi>F</mi><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>)</mo><mo>)</mo></mrow><mrow><mo>&#x2202;</mo><mi>F</mi><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>)</mo></mrow></mfrac><mo>]</mo></mrow><mrow><mi>F</mi><mo>=</mo><msub><mi>F</mi><mrow><mi>m</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub></mrow></msub><mo>,</mo><mspace width="1.1em"/><mi>L</mi><mo>=</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><msup><mrow><mo>(</mo><msub><mi>y</mi><mi>i</mi></msub><mo>&#x2212;</mo><mi>F</mi><mo>)</mo></mrow><mn>2</mn></msup><mo>&#x27F9;</mo><msub><mi>r</mi><mrow><mi>i</mi><mi>m</mi></mrow></msub><mo>=</mo><msub><mi>y</mi><mi>i</mi></msub><mo>&#x2212;</mo><msub><mi>F</mi><mrow><mi>m</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>)</mo></math></div>`,
    gbdt_additive_upd: `<div class="kb-math-box"><math display="block"><msub><mi>F</mi><mi>m</mi></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><msub><mi>F</mi><mrow><mi>m</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>+</mo><mi>&#x03BD;</mi><mspace width="0.15em"/><msub><mi>h</mi><mi>m</mi></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>,</mo><mspace width="1.1em"/><mn>0</mn><mo>&lt;</mo><mi>&#x03BD;</mi><mo>&#x2264;</mo><mn>1</mn></math></div>`,
    xgb_obj_and_w: `<div class="kb-math-box"><math display="block"><msup><mover><mi>&#x2112;</mi><mo>~</mo></mover><mrow><mo>(</mo><mi>t</mi><mo>)</mo></mrow></msup><mo>=</mo><munderover><mo>&#x2211;</mo><mrow><mi>j</mi><mo>=</mo><mn>1</mn></mrow><mi>T</mi></munderover><mrow><mo>[</mo><msub><mi>G</mi><mi>j</mi></msub><msub><mi>w</mi><mi>j</mi></msub><mo>+</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mrow><mo>(</mo><msub><mi>H</mi><mi>j</mi></msub><mo>+</mo><mi>&#x03BB;</mi><mo>)</mo></mrow><msubsup><mi>w</mi><mi>j</mi><mn>2</mn></msubsup><mo>]</mo></mrow><mo>+</mo><mi>&#x03B3;</mi><mi>T</mi><mspace width="0.8em"/><mo>&#x27F9;</mo><mspace width="0.8em"/><msubsup><mi>w</mi><mi>j</mi><mo>*</mo></msubsup><mo>=</mo><mo>&#x2212;</mo><mfrac><msub><mi>G</mi><mi>j</mi></msub><mrow><msub><mi>H</mi><mi>j</mi></msub><mo>+</mo><mi>&#x03BB;</mi></mrow></mfrac></math></div>`,
    vc_shatter_def: `<div class="kb-math-box"><math display="block"><msub><mi>&#x03A0;</mi><mi>&#x210B;</mi></msub><mo>(</mo><mi>m</mi><mo>)</mo><mo>=</mo><msup><mn>2</mn><mi>m</mi></msup><mspace width="0.8em"/><mo>&#x27F9;</mo><mspace width="0.8em"/><mi>VC</mi><mo>(</mo><mi>&#x210B;</mi><mo>)</mo><mo>=</mo><mi>max</mi><mrow><mo>{</mo><mi>m</mi><mo>:</mo><msub><mi>&#x03A0;</mi><mi>&#x210B;</mi></msub><mo>(</mo><mi>m</mi><mo>)</mo><mo>=</mo><msup><mn>2</mn><mi>m</mi></msup><mo>}</mo></mrow></math></div>`,
    svm_hard_obj: `<div class="kb-math-box"><math display="block"><munder><mi>min</mi><mrow><mi>w</mi><mo>,</mo><mi>b</mi></mrow></munder><mspace width="0.4em"/><mfrac><mn>1</mn><mn>2</mn></mfrac><msup><mrow><mo>&#x2225;</mo><mi>w</mi><mo>&#x2225;</mo></mrow><mn>2</mn></msup><mspace width="1.2em"/><mtext>s.t.</mtext><mspace width="0.6em"/><msub><mi>y</mi><mi>i</mi></msub><mrow><mo>(</mo><msup><mi>w</mi><mo>&#x22A4;</mo></msup><msub><mi>x</mi><mi>i</mi></msub><mo>+</mo><mi>b</mi><mo>)</mo></mrow><mo>&#x2265;</mo><mn>1</mn><mo>,</mo><mspace width="0.5em"/><mo>&#x2200;</mo><mi>i</mi><mo>=</mo><mn>1</mn><mo>,</mo><mo>&#x2026;</mo><mo>,</mo><mi>n</mi></math></div>`,
    svm_geom_margin: `<div class="kb-math-box"><math display="block"><mi>f</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><msup><mi>w</mi><mo>&#x22A4;</mo></msup><mi>x</mi><mo>+</mo><mi>b</mi><mo>,</mo><mspace width="1.4em"/><msub><mi>&#x03B3;</mi><mtext>geom</mtext></msub><mo>=</mo><mfrac><mn>2</mn><mrow><mo>&#x2225;</mo><mi>w</mi><mo>&#x2225;</mo></mrow></mfrac></math></div>`,
    goss_estimate: `<div class="kb-math-box"><math display="block"><msub><mi>w</mi><mtext>small</mtext></msub><mo>=</mo><mfrac><mrow><mn>1</mn><mo>&#x2212;</mo><mi>a</mi></mrow><mi>b</mi></mfrac><mo>,</mo><mspace width="1.2em"/><mover><mi>G</mi><mo>~</mo></mover><mo>=</mo><munder><mo>&#x2211;</mo><mrow><mi>i</mi><mo>&#x2208;</mo><mi>A</mi></mrow></munder><msub><mi>g</mi><mi>i</mi></msub><mo>+</mo><mfrac><mrow><mn>1</mn><mo>&#x2212;</mo><mi>a</mi></mrow><mi>b</mi></mfrac><munder><mo>&#x2211;</mo><mrow><mi>j</mi><mo>&#x2208;</mo><mi>B</mi></mrow></munder><msub><mi>g</mi><mi>j</mi></msub></math></div>`,
    svm_dual: `<div class="kb-math-box"><math display="block"><munder><mi>max</mi><mi>&#x03B1;</mi></munder><mspace width="0.3em"/><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>&#x03B1;</mi><mi>i</mi></msub><mo>&#x2212;</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>,</mo><mi>j</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>&#x03B1;</mi><mi>i</mi></msub><msub><mi>&#x03B1;</mi><mi>j</mi></msub><msub><mi>y</mi><mi>i</mi></msub><msub><mi>y</mi><mi>j</mi></msub><mi>K</mi><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>,</mo><msub><mi>x</mi><mi>j</mi></msub><mo>)</mo></math></div>`,
    rbf_kernel: `<div class="kb-math-box"><math display="block"><mi>K</mi><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>,</mo><msub><mi>x</mi><mi>j</mi></msub><mo>)</mo><mo>=</mo><mi>exp</mi><mo>(</mo><mo>&#x2212;</mo><mi>&#x03B3;</mi><msup><mrow><mo>&#x2225;</mo><msub><mi>x</mi><mi>i</mi></msub><mo>&#x2212;</mo><msub><mi>x</mi><mi>j</mi></msub><mo>&#x2225;</mo></mrow><mn>2</mn></msup><mo>)</mo></math></div>`,
    goss_weight: `<div class="kb-math-box"><math display="block"><msub><mi>w</mi><mtext>small</mtext></msub><mo>=</mo><mfrac><mrow><mn>1</mn><mo>&#x2212;</mo><mi>a</mi></mrow><mi>b</mi></mfrac></math></div>`,
    srm_bound: `<div class="kb-math-box"><math display="block"><mi>R</mi><mo>(</mo><mi>&#x03B1;</mi><mo>)</mo><mo>&#x2264;</mo><msub><mi>R</mi><mi>emp</mi></msub><mo>(</mo><mi>&#x03B1;</mi><mo>)</mo><mo>+</mo><msqrt><mfrac><mrow><mi>h</mi><mrow><mo>(</mo><mi>ln</mi><mfrac><mrow><mn>2</mn><mi>n</mi></mrow><mi>h</mi></mfrac><mo>+</mo><mn>1</mn><mo>)</mo></mrow><mo>&#x2212;</mo><mi>ln</mi><mo>(</mo><mfrac><mi>&#x03B7;</mi><mn>4</mn></mfrac><mo>)</mo></mrow><mi>n</mi></mfrac></msqrt></math></div>`,
    svm_obj: `<div class="kb-math-box"><math display="block"><munder><mi>min</mi><mrow><mi>w</mi><mo>,</mo><mi>b</mi><mo>,</mo><mi>&#x03BE;</mi></mrow></munder><mspace width="0.4em"/><mfrac><mn>1</mn><mn>2</mn></mfrac><msup><mrow><mo>&#x2225;</mo><mi>w</mi><mo>&#x2225;</mo></mrow><mn>2</mn></msup><mo>+</mo><mi>C</mi><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>&#x03BE;</mi><mi>i</mi></msub></math></div>`,
    q_update: `<div class="kb-math-box"><math display="block"><mi>Q</mi><mo>(</mo><mi>s</mi><mo>,</mo><mi>a</mi><mo>)</mo><mo>&#x2190;</mo><mi>Q</mi><mo>(</mo><mi>s</mi><mo>,</mo><mi>a</mi><mo>)</mo><mo>+</mo><mi>&#x03B1;</mi><mrow><mo>[</mo><mi>r</mi><mo>+</mo><mi>&#x03B3;</mi><munder><mi>max</mi><msup><mi>a</mi><mo>&#x2032;</mo></msup></munder><mi>Q</mi><mo>(</mo><msup><mi>s</mi><mo>&#x2032;</mo></msup><mo>,</mo><msup><mi>a</mi><mo>&#x2032;</mo></msup><mo>)</mo><mo>&#x2212;</mo><mi>Q</mi><mo>(</mo><mi>s</mi><mo>,</mo><mi>a</mi><mo>)</mo><mo>]</mo></mrow></math></div>`,
    w_star: `<div class="kb-math-box"><math display="block"><msup><mi>w</mi><mo>*</mo></msup><mo>=</mo><mo>&#x2212;</mo><mfrac><mi>G</mi><mrow><mi>H</mi><mo>+</mo><mi>&#x03BB;</mi></mrow></mfrac></math></div>`,
    xgb_gain: `<div class="kb-math-box"><math display="block"><mi>Gain</mi><mo>=</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mrow><mo>[</mo><mfrac><msubsup><mi>G</mi><mi>L</mi><mn>2</mn></msubsup><mrow><msub><mi>H</mi><mi>L</mi></msub><mo>+</mo><mi>&#x03BB;</mi></mrow></mfrac><mo>+</mo><mfrac><msubsup><mi>G</mi><mi>R</mi><mn>2</mn></msubsup><mrow><msub><mi>H</mi><mi>R</mi></msub><mo>+</mo><mi>&#x03BB;</mi></mrow></mfrac><mo>&#x2212;</mo><mfrac><msup><mrow><mo>(</mo><msub><mi>G</mi><mi>L</mi></msub><mo>+</mo><msub><mi>G</mi><mi>R</mi></msub><mo>)</mo></mrow><mn>2</mn></msup><mrow><msub><mi>H</mi><mi>L</mi></msub><mo>+</mo><msub><mi>H</mi><mi>R</mi></msub><mo>+</mo><mi>&#x03BB;</mi></mrow></mfrac><mo>]</mo></mrow><mo>&#x2212;</mo><mi>&#x03B3;</mi></math></div>`,
    hmm_viterbi_rec: `<div class="kb-math-box"><math display="block"><msub><mi>&#x03B4;</mi><mi>t</mi></msub><mo>(</mo><mi>j</mi><mo>)</mo><mo>=</mo><munder><mi>max</mi><mi>i</mi></munder><mrow><mo>[</mo><msub><mi>&#x03B4;</mi><mrow><mi>t</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>(</mo><mi>i</mi><mo>)</mo><mspace width="0.15em"/><msub><mi>a</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><mo>]</mo></mrow><mo>&#x22C5;</mo><msub><mi>b</mi><mi>j</mi></msub><mo>(</mo><msub><mi>o</mi><mi>t</mi></msub><mo>)</mo></math></div>`,
    crf_cond_prob: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><mi>y</mi><mo>|</mo><mi>x</mi><mo>)</mo><mo>=</mo><mfrac><mrow><mi>exp</mi><mo>(</mo><mi>Score</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>)</mo><mo>)</mo></mrow><mrow><mi>Z</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></mfrac><mo>,</mo><mspace width="1.0em"/><mi>Z</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><munder><mo>&#x2211;</mo><msup><mi>y</mi><mo>&#x2032;</mo></msup></munder><mi>exp</mi><mo>(</mo><mi>Score</mi><mo>(</mo><mi>x</mi><mo>,</mo><msup><mi>y</mi><mo>&#x2032;</mo></msup><mo>)</mo><mo>)</mo></math></div>`,
    tsne_q_t: `<div class="kb-math-box"><math display="block"><msub><mi>q</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><mo>=</mo><mfrac><msup><mrow><mo>(</mo><mn>1</mn><mo>+</mo><msup><mrow><mo>&#x2225;</mo><msub><mi>y</mi><mi>i</mi></msub><mo>&#x2212;</mo><msub><mi>y</mi><mi>j</mi></msub><mo>&#x2225;</mo></mrow><mn>2</mn></msup><mo>)</mo></mrow><mrow><mo>&#x2212;</mo><mn>1</mn></mrow></msup><mrow><munder><mo>&#x2211;</mo><mrow><mi>k</mi><mo>&#x2260;</mo><mi>l</mi></mrow></munder><msup><mrow><mo>(</mo><mn>1</mn><mo>+</mo><msup><mrow><mo>&#x2225;</mo><msub><mi>y</mi><mi>k</mi></msub><mo>&#x2212;</mo><msub><mi>y</mi><mi>l</mi></msub><mo>&#x2225;</mo></mrow><mn>2</mn></msup><mo>)</mo></mrow><mrow><mo>&#x2212;</mo><mn>1</mn></mrow></msup></mrow></mfrac><mo>,</mo><mspace width="1.1em"/><mi>C</mi><mo>=</mo><mi>KL</mi><mo>(</mo><mi>P</mi><mo>&#x2225;</mo><mi>Q</mi><mo>)</mo><mo>=</mo><munder><mo>&#x2211;</mo><mrow><mi>i</mi><mo>&#x2260;</mo><mi>j</mi></mrow></munder><msub><mi>p</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><mi>ln</mi><mfrac><msub><mi>p</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><msub><mi>q</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub></mfrac></math></div>`,
    ppo_clip_obj: `<div class="kb-math-box"><math display="block"><msup><mi>L</mi><mtext>CLIP</mtext></msup><mo>(</mo><mi>&#x03B8;</mi><mo>)</mo><mo>=</mo><msub><mover><mi>&#x1D53C;</mi><mo>^</mo></mover><mi>t</mi></msub><mrow><mo>[</mo><mi>min</mi><mrow><mo>(</mo><msub><mi>r</mi><mi>t</mi></msub><mo>(</mo><mi>&#x03B8;</mi><mo>)</mo><msub><mover><mi>A</mi><mo>^</mo></mover><mi>t</mi></msub><mo>,</mo><mspace width="0.3em"/><mi>clip</mi><mo>(</mo><msub><mi>r</mi><mi>t</mi></msub><mo>(</mo><mi>&#x03B8;</mi><mo>)</mo><mo>,</mo><mn>1</mn><mo>&#x2212;</mo><mi>&#x03B5;</mi><mo>,</mo><mn>1</mn><mo>+</mo><mi>&#x03B5;</mi><mo>)</mo><msub><mover><mi>A</mi><mo>^</mo></mover><mi>t</mi></msub><mo>)</mo></mrow><mo>]</mo></mrow></math></div>`,
    scm_backdoor_do: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><mi>Y</mi><mo>=</mo><mi>y</mi><mo>&#x2223;</mo><mi>do</mi><mo>(</mo><mi>X</mi><mo>=</mo><mi>x</mi><mo>)</mo><mo>)</mo><mo>=</mo><munder><mo>&#x2211;</mo><mi>z</mi></munder><mi>P</mi><mo>(</mo><mi>Y</mi><mo>=</mo><mi>y</mi><mo>&#x2223;</mo><mi>X</mi><mo>=</mo><mi>x</mi><mo>,</mo><mi>Z</mi><mo>=</mo><mi>z</mi><mo>)</mo><mspace width="0.15em"/><mi>P</mi><mo>(</mo><mi>Z</mi><mo>=</mo><mi>z</mi><mo>)</mo></math></div>`,
    turing_err_rate: `<div class="kb-math-box"><math display="block"><msub><mi>P</mi><mtext>mis</mtext></msub><mo>=</mo><mfrac><msub><mi>N</mi><mtext>wrong</mtext></msub><msub><mi>N</mi><mtext>total</mtext></msub></mfrac><mo>&#x2265;</mo><mn>0.30</mn><mspace width="0.6em"/><mtext>（5分钟问答历史预测参考，非及格门槛）</mtext></math></div>`,
    robinson_res_rule: `<div class="kb-math-box"><math display="block"><mfrac><mrow><mi>A</mi><mo>&#x2228;</mo><msub><mi>L</mi><mn>1</mn></msub><mo>,</mo><mspace width="0.7em"/><mi>B</mi><mo>&#x2228;</mo><mo>&#xAC;</mo><msub><mi>L</mi><mn>2</mn></msub></mrow><mrow><mo>(</mo><mi>A</mi><mo>&#x2228;</mo><mi>B</mi><mo>)</mo><mi>&#x03C3;</mi></mrow></mfrac><mspace width="0.9em"/><mi>&#x03C3;</mi><mo>=</mo><mi>MGU</mi><mo>(</mo><msub><mi>L</mi><mn>1</mn></msub><mo>,</mo><msub><mi>L</mi><mn>2</mn></msub><mo>)</mo></math></div>`,
    mycin_cf_pos: `<div class="kb-math-box"><math display="block"><msub><mi>CF</mi><mtext>comb</mtext></msub><mo>(</mo><msub><mi>c</mi><mn>1</mn></msub><mo>,</mo><msub><mi>c</mi><mn>2</mn></msub><mo>)</mo><mo>=</mo><msub><mi>c</mi><mn>1</mn></msub><mo>+</mo><msub><mi>c</mi><mn>2</mn></msub><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><msub><mi>c</mi><mn>1</mn></msub><mo>)</mo><mo>,</mo><mspace width="1.0em"/><mo>(</mo><msub><mi>c</mi><mn>1</mn></msub><mo>,</mo><msub><mi>c</mi><mn>2</mn></msub><mo>&gt;</mo><mn>0</mn><mo>)</mo></math></div>`,
    r1_conflict_score: `<div class="kb-math-box"><math display="block"><mi>Select</mi><mo>(</mo><mi mathvariant="script">C</mi><mo>)</mo><mo>=</mo><mi>arg</mi><munder><mi>max</mi><mrow><mi>r</mi><mo>&#x2208;</mo><mi mathvariant="script">C</mi></mrow></munder><mrow><mo>(</mo><msub><mtext>Recency</mtext><mn>1</mn></msub><mo>(</mo><mi>r</mi><mo>)</mo><mo>,</mo><mspace width="0.4em"/><mtext>Specificity</mtext><mo>(</mo><mi>r</mi><mo>)</mo><mo>)</mo></mrow></math></div>`,
    kg_triple_rel: `<div class="kb-math-box"><math display="block"><mi mathvariant="script">G</mi><mo>&#x2286;</mo><mi mathvariant="script">E</mi><mo>&#xD7;</mo><mi mathvariant="script">R</mi><mo>&#xD7;</mo><mi mathvariant="script">E</mi><mo>,</mo><mspace width="1.0em"/><mo>(</mo><mi>h</mi><mo>,</mo><msub><mi>r</mi><mn>1</mn></msub><mo>,</mo><mi>m</mi><mo>)</mo><mo>&#x2227;</mo><mo>(</mo><mi>m</mi><mo>,</mo><msub><mi>r</mi><mn>2</mn></msub><mo>,</mo><mi>t</mi><mo>)</mo><mo>&#x21D2;</mo><mi>Path</mi><mo>(</mo><mi>h</mi><mo>&#x2192;</mo><mi>t</mi><mo>)</mo></math></div>`,
    astar_f_cost: `<div class="kb-math-box"><math display="block"><mi>f</mi><mo>(</mo><mi>n</mi><mo>)</mo><mo>=</mo><mi>g</mi><mo>(</mo><mi>n</mi><mo>)</mo><mo>+</mo><mi>h</mi><mo>(</mo><mi>n</mi><mo>)</mo><mo>,</mo><mspace width="1.1em"/><mn>0</mn><mo>&#x2264;</mo><mi>h</mi><mo>(</mo><mi>n</mi><mo>)</mo><mo>&#x2264;</mo><msup><mi>h</mi><mo>*</mo></msup><mo>(</mo><mi>n</mi><mo>)</mo></math></div>`,
    alphabeta_cutoff: `<div class="kb-math-box"><math display="block"><mi>&#x03B1;</mi><mo>=</mo><munder><mi>max</mi><mtext>MAX</mtext></munder><mi>v</mi><mo>,</mo><mspace width="0.9em"/><mi>&#x03B2;</mi><mo>=</mo><munder><mi>min</mi><mtext>MIN</mtext></munder><mi>v</mi><mo>,</mo><mspace width="1.1em"/><mi>&#x03B1;</mi><mo>&#x2265;</mo><mi>&#x03B2;</mi><mspace width="0.4em"/><mo>&#x27F9;</mo><mspace width="0.4em"/><mtext>剪枝</mtext></math></div>`,
    mcts_uct_score: `<div class="kb-math-box"><math display="block"><mi>UCT</mi><mo>(</mo><mi>i</mi><mo>)</mo><mo>=</mo><mfrac><msub><mi>w</mi><mi>i</mi></msub><msub><mi>n</mi><mi>i</mi></msub></mfrac><mo>+</mo><mi>c</mi><msqrt><mfrac><mrow><mi>ln</mi><mi>N</mi></mrow><msub><mi>n</mi><mi>i</mi></msub></mfrac></msqrt></math></div>`,
    cdcl_learn_clause: `<div class="kb-math-box"><math display="block"><mo>(</mo><mi>A</mi><mo>&#x2228;</mo><mi>l</mi><mo>)</mo><mo>&#x2227;</mo><mo>(</mo><mi>B</mi><mo>&#x2228;</mo><mo>&#xAC;</mo><mi>l</mi><mo>)</mo><mspace width="0.6em"/><mo>&#x22A2;</mo><mspace width="0.6em"/><msub><mi>C</mi><mtext>learned</mtext></msub><mo>=</mo><mo>(</mo><mi>A</mi><mo>&#x2228;</mo><mi>B</mi><mo>)</mo></math></div>`,
    strips_state_update: `<div class="kb-math-box"><math display="block"><msup><mi>S</mi><mo>&#x2032;</mo></msup><mo>=</mo><mrow><mo>(</mo><mi>S</mi><mo>&#x2216;</mo><mi>Del</mi><mo>(</mo><mi>a</mi><mo>)</mo><mo>)</mo></mrow><mo>&#x222A;</mo><mi>Add</mi><mo>(</mo><mi>a</mi><mo>)</mo><mspace width="0.8em"/><mo>(</mo><mtext>当</mtext><mspace width="0.3em"/><mi>Pre</mi><mo>(</mo><mi>a</mi><mo>)</mo><mo>&#x2286;</mo><mi>S</mi><mo>)</mo></math></div>`,
    dl_bp_chain: `<div class="kb-math-box"><math display="block"><mfrac><mrow><mo>&#x2202;</mo><mi>L</mi></mrow><mrow><mo>&#x2202;</mo><msub><mi>w</mi><mn>1</mn></msub></mrow></mfrac><mo>=</mo><mfrac><mrow><mo>&#x2202;</mo><mi>L</mi></mrow><mrow><mo>&#x2202;</mo><mover><mi>y</mi><mo>^</mo></mover></mrow></mfrac><mo>&#x22C5;</mo><mfrac><mrow><mo>&#x2202;</mo><mover><mi>y</mi><mo>^</mo></mover></mrow><mrow><mo>&#x2202;</mo><mi>h</mi></mrow></mfrac><mo>&#x22C5;</mo><mfrac><mrow><mo>&#x2202;</mo><mi>h</mi></mrow><mrow><mo>&#x2202;</mo><msub><mi>z</mi><mn>1</mn></msub></mrow></mfrac><mo>&#x22C5;</mo><mfrac><mrow><mo>&#x2202;</mo><msub><mi>z</mi><mn>1</mn></msub></mrow><mrow><mo>&#x2202;</mo><msub><mi>w</mi><mn>1</mn></msub></mrow></mfrac><mo>,</mo><mspace width="1.1em"/><mi>w</mi><mo>&#x2190;</mo><mi>w</mi><mo>&#x2212;</mo><mi>&#x03B7;</mi><mfrac><mrow><mo>&#x2202;</mo><mi>L</mi></mrow><mrow><mo>&#x2202;</mo><mi>w</mi></mrow></mfrac></math></div>`,
    dl_cnn_size: `<div class="kb-math-box"><math display="block"><msub><mi>H</mi><mtext>out</mtext></msub><mo>=</mo><mrow><mo>&#x230A;</mo><mfrac><mrow><mi>H</mi><mo>&#x2212;</mo><mi>K</mi><mo>+</mo><mn>2</mn><mi>P</mi></mrow><mi>S</mi></mfrac><mo>&#x230B;</mo></mrow><mo>+</mo><mn>1</mn><mo>,</mo><mspace width="1.1em"/><msub><mtext>Params</mtext><mtext>conv</mtext></msub><mo>=</mo><msub><mi>C</mi><mtext>out</mtext></msub><mrow><mo>(</mo><msup><mi>K</mi><mn>2</mn></msup><msub><mi>C</mi><mtext>in</mtext></msub><mo>+</mo><mn>1</mn><mo>)</mo></mrow></math></div>`,
    dl_resnet_grad: `<div class="kb-math-box"><math display="block"><mi>y</mi><mo>=</mo><mi>F</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>+</mo><mi>x</mi><mspace width="0.8em"/><mo>&#x27F9;</mo><mspace width="0.8em"/><mfrac><mrow><mo>&#x2202;</mo><mi>y</mi></mrow><mrow><mo>&#x2202;</mo><mi>x</mi></mrow></mfrac><mo>=</mo><mn>1</mn><mo>+</mo><msup><mi>F</mi><mo>&#x2032;</mo></msup><mo>(</mo><mi>x</mi><mo>)</mo></math></div>`,
    dl_lstm_update: `<div class="kb-math-box"><math display="block"><msub><mi>c</mi><mi>t</mi></msub><mo>=</mo><msub><mi>f</mi><mi>t</mi></msub><mo>&#x2299;</mo><msub><mi>c</mi><mrow><mi>t</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>+</mo><msub><mi>i</mi><mi>t</mi></msub><mo>&#x2299;</mo><msub><mover><mi>c</mi><mo>~</mo></mover><mi>t</mi></msub><mo>,</mo><mspace width="1.1em"/><msub><mi>h</mi><mi>t</mi></msub><mo>=</mo><msub><mi>o</mi><mi>t</mi></msub><mo>&#x2299;</mo><mi>tanh</mi><mo>(</mo><msub><mi>c</mi><mi>t</mi></msub><mo>)</mo></math></div>`,
    dl_scaled_attn: `<div class="kb-math-box"><math display="block"><mi>Attention</mi><mo>(</mo><mi>Q</mi><mo>,</mo><mi>K</mi><mo>,</mo><mi>V</mi><mo>)</mo><mo>=</mo><mi>softmax</mi><mrow><mo>(</mo><mfrac><mrow><mi>Q</mi><msup><mi>K</mi><mo>&#x22A4;</mo></msup></mrow><msqrt><msub><mi>d</mi><mi>k</mi></msub></msqrt></mfrac><mo>)</mo></mrow><mi>V</mi></math></div>`,
    dl_vae_elbo: `<div class="kb-math-box"><math display="block"><mi>z</mi><mo>=</mo><mi>&#x03BC;</mi><mo>+</mo><mi>&#x03C3;</mi><mo>&#x2299;</mo><mi>&#x03B5;</mi><mo>,</mo><mspace width="1.0em"/><msub><mi>D</mi><mtext>KL</mtext></msub><mo>=</mo><mo>&#x2212;</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mrow><mo>(</mo><mn>1</mn><mo>+</mo><mi>ln</mi><msup><mi>&#x03C3;</mi><mn>2</mn></msup><mo>&#x2212;</mo><msup><mi>&#x03BC;</mi><mn>2</mn></msup><mo>&#x2212;</mo><msup><mi>&#x03C3;</mi><mn>2</mn></msup><mo>)</mo></mrow></math></div>`,
    dl_bn_norm: `<div class="kb-math-box"><math display="block"><msub><mover><mi>x</mi><mo>^</mo></mover><mi>i</mi></msub><mo>=</mo><mfrac><mrow><msub><mi>x</mi><mi>i</mi></msub><mo>&#x2212;</mo><msub><mi>&#x03BC;</mi><mi>B</mi></msub></mrow><msqrt><msubsup><mi>&#x03C3;</mi><mi>B</mi><mn>2</mn></msubsup><mo>+</mo><mi>&#x03B5;</mi></msqrt></mfrac><mo>,</mo><mspace width="1.1em"/><msub><mi>y</mi><mi>i</mi></msub><mo>=</mo><mi>&#x03B3;</mi><msub><mover><mi>x</mi><mo>^</mo></mover><mi>i</mi></msub><mo>+</mo><mi>&#x03B2;</mi></math></div>`,
    dl_adam_step: `<div class="kb-math-box"><math display="block"><msub><mover><mi>m</mi><mo>^</mo></mover><mi>t</mi></msub><mo>=</mo><mfrac><msub><mi>m</mi><mi>t</mi></msub><mrow><mn>1</mn><mo>&#x2212;</mo><msubsup><mi>&#x03B2;</mi><mn>1</mn><mi>t</mi></msubsup></mrow></mfrac><mo>,</mo><mspace width="0.8em"/><msub><mover><mi>v</mi><mo>^</mo></mover><mi>t</mi></msub><mo>=</mo><mfrac><msub><mi>v</mi><mi>t</mi></msub><mrow><mn>1</mn><mo>&#x2212;</mo><msubsup><mi>&#x03B2;</mi><mn>2</mn><mi>t</mi></msubsup></mrow></mfrac><mo>,</mo><mspace width="0.8em"/><msub><mi>&#x03B8;</mi><mi>t</mi></msub><mo>=</mo><msub><mi>&#x03B8;</mi><mrow><mi>t</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>&#x2212;</mo><mfrac><mrow><mi>&#x03B7;</mi><mspace width="0.15em"/><msub><mover><mi>m</mi><mo>^</mo></mover><mi>t</mi></msub></mrow><mrow><msqrt><msub><mover><mi>v</mi><mo>^</mo></mover><mi>t</mi></msub></msqrt><mo>+</mo><mi>&#x03B5;</mi></mrow></mfrac></math></div>`,
    dl_rnn_bptt: `<div class="kb-math-box"><math display="block"><msub><mi>h</mi><mi>t</mi></msub><mo>=</mo><mi>w</mi><msub><mi>h</mi><mrow><mi>t</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>+</mo><mi>u</mi><msub><mi>x</mi><mi>t</mi></msub><mspace width="0.8em"/><mo>&#x27F9;</mo><mspace width="0.8em"/><mfrac><mrow><mo>&#x2202;</mo><msub><mi>h</mi><mi>T</mi></msub></mrow><mrow><mo>&#x2202;</mo><msub><mi>h</mi><mi>k</mi></msub></mrow></mfrac><mo>=</mo><msup><mi>w</mi><mrow><mi>T</mi><mo>&#x2212;</mo><mi>k</mi></mrow></msup></math></div>`,
    dl_bahdanau_ctx: `<div class="kb-math-box"><math display="block"><msub><mi>&#x03B1;</mi><mrow><mi>t</mi><mi>i</mi></mrow></msub><mo>=</mo><mfrac><mrow><mi>exp</mi><mo>(</mo><msub><mi>e</mi><mrow><mi>t</mi><mi>i</mi></mrow></msub><mo>)</mo></mrow><mrow><munderover><mo>&#x2211;</mo><mrow><mi>j</mi><mo>=</mo><mn>1</mn></mrow><msub><mi>T</mi><mi>x</mi></msub></munderover><mi>exp</mi><mo>(</mo><msub><mi>e</mi><mrow><mi>t</mi><mi>j</mi></mrow></msub><mo>)</mo></mrow></mfrac><mo>,</mo><mspace width="1.1em"/><msub><mi>c</mi><mi>t</mi></msub><mo>=</mo><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><msub><mi>T</mi><mi>x</mi></msub></munderover><msub><mi>&#x03B1;</mi><mrow><mi>t</mi><mi>i</mi></mrow></msub><msub><mi>h</mi><mi>i</mi></msub></math></div>`,
    dl_mamba_ssm: `<div class="kb-math-box"><math display="block"><msub><mi>h</mi><mi>t</mi></msub><mo>=</mo><msub><mover><mi>A</mi><mo>&#x00AF;</mo></mover><mi>t</mi></msub><msub><mi>h</mi><mrow><mi>t</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>+</mo><msub><mover><mi>B</mi><mo>&#x00AF;</mo></mover><mi>t</mi></msub><msub><mi>x</mi><mi>t</mi></msub><mo>,</mo><mspace width="1.0em"/><msub><mover><mi>A</mi><mo>&#x00AF;</mo></mover><mi>t</mi></msub><mo>=</mo><mi>exp</mi><mo>(</mo><msub><mi>&#x0394;</mi><mi>t</mi></msub><mi>A</mi><mo>)</mo></math></div>`,
    dl_gan_game: `<div class="kb-math-box"><math display="block"><munder><mi>min</mi><mi>G</mi></munder><munder><mi>max</mi><mi>D</mi></munder><mspace width="0.3em"/><mi>V</mi><mo>(</mo><mi>D</mi><mo>,</mo><mi>G</mi><mo>)</mo><mo>=</mo><msub><mi>&#x1D53C;</mi><mrow><mi>x</mi><mo>&#x223C;</mo><msub><mi>p</mi><mtext>data</mtext></msub></mrow></msub><mo>[</mo><mi>ln</mi><mi>D</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>]</mo><mo>+</mo><msub><mi>&#x1D53C;</mi><mrow><mi>z</mi><mo>&#x223C;</mo><msub><mi>p</mi><mi>z</mi></msub></mrow></msub><mo>[</mo><mi>ln</mi><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mi>D</mi><mo>(</mo><mi>G</mi><mo>(</mo><mi>z</mi><mo>)</mo><mo>)</mo><mo>)</mo><mo>]</mo></math></div>`,
    dl_ddpm_noise: `<div class="kb-math-box"><math display="block"><msub><mi>x</mi><mi>t</mi></msub><mo>=</mo><msqrt><msub><mover><mi>&#x03B1;</mi><mo>&#x00AF;</mo></mover><mi>t</mi></msub></msqrt><mspace width="0.15em"/><msub><mi>x</mi><mn>0</mn></msub><mo>+</mo><msqrt><mn>1</mn><mo>&#x2212;</mo><msub><mover><mi>&#x03B1;</mi><mo>&#x00AF;</mo></mover><mi>t</mi></msub></msqrt><mspace width="0.15em"/><mi>&#x03B5;</mi><mo>,</mo><mspace width="1.0em"/><msub><mi>L</mi><mtext>simple</mtext></msub><mo>=</mo><msup><mrow><mo>&#x2225;</mo><mi>&#x03B5;</mi><mo>&#x2212;</mo><msub><mi>&#x03B5;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>x</mi><mi>t</mi></msub><mo>,</mo><mi>t</mi><mo>)</mo><mo>&#x2225;</mo></mrow><mn>2</mn></msup></math></div>`,
    dl_scaling_cnd: `<div class="kb-math-box"><math display="block"><mi>C</mi><mo>&#x2248;</mo><mn>6</mn><mspace width="0.1em"/><mi>N</mi><mspace width="0.1em"/><mi>D</mi><mo>,</mo><mspace width="1.1em"/><mi>L</mi><mo>(</mo><mi>N</mi><mo>,</mo><mi>D</mi><mo>)</mo><mo>=</mo><mi>E</mi><mo>+</mo><mfrac><mi>A</mi><msup><mi>N</mi><mi>&#x03B1;</mi></msup></mfrac><mo>+</mo><mfrac><mi>B</mi><msup><mi>D</mi><mi>&#x03B2;</mi></msup></mfrac></math></div>`,
    dl_sft_ce: `<div class="kb-math-box"><math display="block"><msub><mi>L</mi><mtext>SFT</mtext></msub><mo>=</mo><mo>&#x2212;</mo><mfrac><mn>1</mn><mrow><mo>|</mo><mi>Y</mi><mo>|</mo></mrow></mfrac><munder><mo>&#x2211;</mo><mrow><mi>t</mi><mo>&#x2208;</mo><mi>Y</mi></mrow></munder><mi>ln</mi><msub><mi>&#x03C0;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>y</mi><mi>t</mi></msub><mo>&#x2223;</mo><mi>x</mi><mo>,</mo><msub><mi>y</mi><mrow><mo>&lt;</mo><mi>t</mi></mrow></msub><mo>)</mo></math></div>`,
    dl_dpo_loss: `<div class="kb-math-box"><math display="block"><msub><mi>L</mi><mtext>DPO</mtext></msub><mo>=</mo><mo>&#x2212;</mo><mi>ln</mi><mi>&#x03C3;</mi><mrow><mo>(</mo><mi>&#x03B2;</mi><mrow><mo>[</mo><mi>ln</mi><mfrac><mrow><msub><mi>&#x03C0;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>y</mi><mi>w</mi></msub><mo>|</mo><mi>x</mi><mo>)</mo></mrow><mrow><msub><mi>&#x03C0;</mi><mtext>ref</mtext></msub><mo>(</mo><msub><mi>y</mi><mi>w</mi></msub><mo>|</mo><mi>x</mi><mo>)</mo></mrow></mfrac><mo>&#x2212;</mo><mi>ln</mi><mfrac><mrow><msub><mi>&#x03C0;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>y</mi><mi>l</mi></msub><mo>|</mo><mi>x</mi><mo>)</mo></mrow><mrow><msub><mi>&#x03C0;</mi><mtext>ref</mtext></msub><mo>(</mo><msub><mi>y</mi><mi>l</mi></msub><mo>|</mo><mi>x</mi><mo>)</mo></mrow></mfrac><mo>]</mo></mrow><mo>)</mo></mrow></math></div>`,
    dl_ttc_bon: `<div class="kb-math-box"><math display="block"><msub><mi>P</mi><mrow><mtext>pass@</mtext><mi>N</mi></mrow></msub><mo>=</mo><mn>1</mn><mo>&#x2212;</mo><msup><mrow><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mi>p</mi><mo>)</mo></mrow><mi>N</mi></msup></math></div>`,
    dl_lora_upd: `<div class="kb-math-box"><math display="block"><mi>h</mi><mo>=</mo><msub><mi>W</mi><mn>0</mn></msub><mi>x</mi><mo>+</mo><mfrac><mi>&#x03B1;</mi><mi>r</mi></mfrac><mi>B</mi><mi>A</mi><mi>x</mi><mo>,</mo><mspace width="1.1em"/><mtext>Params</mtext><mo>=</mo><mi>r</mi><mo>(</mo><mi>d</mi><mo>+</mo><mi>k</mi><mo>)</mo><mo>&#x226A;</mo><mi>d</mi><mi>k</mi></math></div>`,
    lang_w2v_sgns: `<div class="kb-math-box"><math display="block"><mi>L</mi><mo>=</mo><mo>&#x2212;</mo><mi>ln</mi><mi>&#x03C3;</mi><mo>(</mo><msubsup><mi>u</mi><mi>o</mi><mo>&#x22A4;</mo></msubsup><msub><mi>v</mi><mi>c</mi></msub><mo>)</mo><mo>&#x2212;</mo><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>k</mi></munderover><mi>ln</mi><mi>&#x03C3;</mi><mo>(</mo><mo>&#x2212;</mo><msubsup><mi>u</mi><mi>i</mi><mo>&#x22A4;</mo></msubsup><msub><mi>v</mi><mi>c</mi></msub><mo>)</mo></math></div>`,
    lang_bpe_rule: `<div class="kb-math-box"><math display="block"><mo>(</mo><msup><mi>a</mi><mo>*</mo></msup><mo>,</mo><msup><mi>b</mi><mo>*</mo></msup><mo>)</mo><mo>=</mo><mi>arg</mi><munder><mi>max</mi><mrow><mo>(</mo><mi>a</mi><mo>,</mo><mi>b</mi><mo>)</mo></mrow></munder><mi>freq</mi><mo>(</mo><mi>a</mi><mo>,</mo><mi>b</mi><mo>)</mo><mo>,</mo><mspace width="1.0em"/><mi>&#x0394;</mi><msub><mi>N</mi><mtext>tokens</mtext></msub><mo>=</mo><mo>&#x2212;</mo><mi>freq</mi><mo>(</mo><msup><mi>a</mi><mo>*</mo></msup><mo>,</mo><msup><mi>b</mi><mo>*</mo></msup><mo>)</mo></math></div>`,
    lang_bert_mlm_loss: `<div class="kb-math-box"><math display="block"><msub><mi>L</mi><mtext>MLM</mtext></msub><mo>=</mo><mo>&#x2212;</mo><mfrac><mn>1</mn><mrow><mo>|</mo><mi>M</mi><mo>|</mo></mrow></mfrac><munder><mo>&#x2211;</mo><mrow><mi>t</mi><mo>&#x2208;</mo><mi>M</mi></mrow></munder><mi>ln</mi><mi>P</mi><mo>(</mo><msub><mi>w</mi><mi>t</mi></msub><mo>&#x2223;</mo><mover><mi>w</mi><mo>~</mo></mover><mo>)</mo></math></div>`,
    lang_clm_ppl: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><msub><mi>w</mi><mrow><mn>1</mn><mo>:</mo><mi>T</mi></mrow></msub><mo>)</mo><mo>=</mo><munderover><mo>&#x220F;</mo><mrow><mi>t</mi><mo>=</mo><mn>1</mn></mrow><mi>T</mi></munderover><mi>P</mi><mo>(</mo><msub><mi>w</mi><mi>t</mi></msub><mo>&#x2223;</mo><msub><mi>w</mi><mrow><mo>&lt;</mo><mi>t</mi></mrow></msub><mo>)</mo><mo>,</mo><mspace width="1.0em"/><mi>PPL</mi><mo>=</mo><mi>exp</mi><mrow><mo>(</mo><mo>&#x2212;</mo><mfrac><mn>1</mn><mi>T</mi></mfrac><munderover><mo>&#x2211;</mo><mrow><mi>t</mi><mo>=</mo><mn>1</mn></mrow><mi>T</mi></munderover><mi>ln</mi><mi>P</mi><mo>(</mo><msub><mi>w</mi><mi>t</mi></msub><mo>&#x2223;</mo><msub><mi>w</mi><mrow><mo>&lt;</mo><mi>t</mi></mrow></msub><mo>)</mo><mo>)</mo></mrow></math></div>`,
    lang_cot_prob: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><mi>a</mi><mo>&#x2223;</mo><mi>x</mi><mo>)</mo><mo>&#x2248;</mo><munder><mo>&#x2211;</mo><mi>z</mi></munder><mi>P</mi><mo>(</mo><mi>z</mi><mo>&#x2223;</mo><mi>x</mi><mo>)</mo><mspace width="0.15em"/><mi>P</mi><mo>(</mo><mi>a</mi><mo>&#x2223;</mo><mi>x</mi><mo>,</mo><mi>z</mi><mo>)</mo></math></div>`,
    lang_codex_passk_eq: `<div class="kb-math-box"><math display="block"><mtext>pass@</mtext><mi>k</mi><mo>=</mo><msub><mi>&#x1D53C;</mi><mtext>Problems</mtext></msub><mrow><mo>[</mo><mn>1</mn><mo>&#x2212;</mo><mfrac><mrow><mo>(</mo><mfrac linethickness="0"><mrow><mi>n</mi><mo>&#x2212;</mo><mi>c</mi></mrow><mi>k</mi></mfrac><mo>)</mo></mrow><mrow><mo>(</mo><mfrac linethickness="0"><mi>n</mi><mi>k</mi></mfrac><mo>)</mo></mrow></mfrac><mo>]</mo></mrow></math></div>`,
    lang_smt_noisy: `<div class="kb-math-box"><math display="block"><mover><mi>e</mi><mo>^</mo></mover><mo>=</mo><mi>arg</mi><munder><mi>max</mi><mi>e</mi></munder><mspace width="0.2em"/><munderover><mo>&#x2211;</mo><mrow><mi>m</mi><mo>=</mo><mn>1</mn></mrow><mi>M</mi></munderover><msub><mi>&#x03BB;</mi><mi>m</mi></msub><msub><mi>h</mi><mi>m</mi></msub><mo>(</mo><mi>e</mi><mo>,</mo><mi>f</mi><mo>)</mo></math></div>`,
    lang_llama_rms: `<div class="kb-math-box"><math display="block"><msub><mover><mi>x</mi><mo>&#x00AF;</mo></mover><mi>i</mi></msub><mo>=</mo><mfrac><msub><mi>x</mi><mi>i</mi></msub><mrow><mi>RMS</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></mfrac><msub><mi>g</mi><mi>i</mi></msub><mo>,</mo><mspace width="1.0em"/><mi>RMS</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><msqrt><mfrac><mn>1</mn><mi>d</mi></mfrac><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>d</mi></munderover><msubsup><mi>x</mi><mi>i</mi><mn>2</mn></msubsup><mo>+</mo><mi>&#x03B5;</mi></msqrt></math></div>`,
    vis_alexnet_fc: `<div class="kb-math-box"><math display="block"><msub><mi>P</mi><mtext>FC</mtext></msub><mo>=</mo><mo>(</mo><msub><mi>N</mi><mtext>in</mtext></msub><mo>+</mo><mn>1</mn><mo>)</mo><mo>&#x22C5;</mo><msub><mi>N</mi><mtext>out</mtext></msub></math></div>`,
    vis_frcnn_anchor: `<div class="kb-math-box"><math display="block"><msub><mi>N</mi><mtext>anchors</mtext></msub><mo>=</mo><msub><mi>H</mi><mi>f</mi></msub><mo>&#x00D7;</mo><msub><mi>W</mi><mi>f</mi></msub><mo>&#x00D7;</mo><mi>k</mi></math></div>`,
    vis_yolo_tensor: `<div class="kb-math-box"><math display="block"><msub><mtext>Dim</mtext><mtext>out</mtext></msub><mo>=</mo><msup><mi>S</mi><mn>2</mn></msup><mo>(</mo><mn>5</mn><mi>B</mi><mo>+</mo><mi>C</mi><mo>)</mo></math></div>`,
    vis_vit_patch: `<div class="kb-math-box"><math display="block"><mi>N</mi><mo>=</mo><mfrac><mrow><mi>H</mi><mo>&#x00D7;</mo><mi>W</mi></mrow><msup><mi>P</mi><mn>2</mn></msup></mfrac><mo>,</mo><mspace width="1em"/><msub><mi>z</mi><mn>0</mn></msub><mo>=</mo><mo>[</mo><msub><mi>x</mi><mtext>cls</mtext></msub><mo>;</mo><mspace width="0.3em"/><msubsup><mi>x</mi><mi>p</mi><mn>1</mn></msubsup><mi>E</mi><mo>;</mo><mo>&#x2026;</mo><mo>;</mo><msubsup><mi>x</mi><mi>p</mi><mi>N</mi></msubsup><mi>E</mi><mo>]</mo><mo>+</mo><msub><mi>E</mi><mtext>pos</mtext></msub></math></div>`,
    vis_3dgs_alpha: `<div class="kb-math-box"><math display="block"><mi>C</mi><mo>=</mo><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>&#x2208;</mo><mi mathvariant="script">N</mi></mrow><mrow></mrow></munderover><msub><mi>c</mi><mi>i</mi></msub><msub><mi>&#x03B1;</mi><mi>i</mi></msub><munderover><mo>&#x220F;</mo><mrow><mi>j</mi><mo>=</mo><mn>1</mn></mrow><mrow><mi>i</mi><mo>&#x2212;</mo><mn>1</mn></mrow></munderover><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><msub><mi>&#x03B1;</mi><mi>j</mi></msub><mo>)</mo></math></div>`,
    vis_tacotron2_mel: `<div class="kb-math-box"><math display="block"><msub><mi>F</mi><mtext>mel</mtext></msub><mo>=</mo><mfrac><mn>1000</mn><mrow><mo>&#x0394;</mo><msub><mi>t</mi><mtext>hop</mtext></msub><mspace width="0.2em"/><mo>(</mo><mtext>ms</mtext><mo>)</mo></mrow></mfrac><mspace width="0.4em"/><mo>(</mo><mtext>frames/s</mtext><mo>)</mo></math></div>`,
    vis_encodec_rvq: `<div class="kb-math-box"><math display="block"><mi>R</mi><mo>=</mo><msub><mi>f</mi><mi>s</mi></msub><mo>&#x22C5;</mo><msub><mi>N</mi><mi>q</mi></msub><mo>&#x22C5;</mo><msub><mi>log</mi><mn>2</mn></msub><mi>K</mi><mspace width="0.4em"/><mo>(</mo><mtext>bps</mtext><mo>)</mo></math></div>`,
    vis_hog_norm: `<div class="kb-math-box"><math display="block"><msub><mi>v</mi><mtext>norm</mtext></msub><mo>=</mo><mfrac><mi>v</mi><msqrt><msup><mrow><mo>&#x2016;</mo><mi>v</mi><mo>&#x2016;</mo></mrow><mn>2</mn></msup><mo>+</mo><msup><mi>&#x03B5;</mi><mn>2</mn></msup></msqrt></mfrac></math></div>`,
    vis_unet_skip: `<div class="kb-math-box"><math display="block"><msub><mi>C</mi><mtext>concat</mtext></msub><mo>=</mo><msub><mi>C</mi><mtext>enc</mtext></msub><mo>+</mo><msub><mi>C</mi><mtext>dec</mtext></msub><mo>,</mo><mspace width="1em"/><mi>E</mi><mo>=</mo><mo>&#x2212;</mo><munder><mo>&#x2211;</mo><mrow><mi>x</mi><mo>&#x2208;</mo><mi>&#x03A9;</mi></mrow></munder><mi>w</mi><mo>(</mo><mi>x</mi><mo>)</mo><mi>log</mi><mo>(</mo><msub><mi>p</mi><mrow><mi>&#x2113;</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>)</mo></math></div>`,
    vis_nerf_render: `<div class="kb-math-box"><math display="block"><mover><mi>C</mi><mo>^</mo></mover><mo>(</mo><mi>r</mi><mo>)</mo><mo>=</mo><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>N</mi></munderover><msub><mi>T</mi><mi>i</mi></msub><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mi>exp</mi><mo>(</mo><mo>&#x2212;</mo><msub><mi>&#x03C3;</mi><mi>i</mi></msub><msub><mi>&#x03B4;</mi><mi>i</mi></msub><mo>)</mo><mo>)</mo><msub><mi>c</mi><mi>i</mi></msub></math></div>`,
    vis_ldm_loss: `<div class="kb-math-box"><math display="block"><msub><mi>L</mi><mtext>LDM</mtext></msub><mo>=</mo><msub><mi>&#x1D53C;</mi><mrow><mi>&#x1D4B5;</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>,</mo><mi>&#x03B5;</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>[</mo><msup><mrow><mo>&#x2016;</mo><mi>&#x03B5;</mi><mo>&#x2212;</mo><msub><mi>&#x03B5;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>z</mi><mi>t</mi></msub><mo>,</mo><mi>t</mi><mo>,</mo><msub><mi>&#x03C4;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><mi>y</mi><mo>)</mo><mo>)</mo><mo>&#x2016;</mo></mrow><mn>2</mn></msup><mo>]</mo></math></div>`,
    vis_whisper_asr: `<div class="kb-math-box"><math display="block"><msub><mi>L</mi><mtext>ASR</mtext></msub><mo>=</mo><mo>&#x2212;</mo><munder><mo>&#x2211;</mo><mi>t</mi></munder><mi>ln</mi><mi>P</mi><mo>(</mo><msub><mi>y</mi><mi>t</mi></msub><mo>&#x2223;</mo><msub><mi>y</mi><mrow><mo>&lt;</mo><mi>t</mi></mrow></msub><mo>,</mo><mtext>Enc</mtext><mo>(</mo><mtext>Mel</mtext><mo>)</mo><mo>,</mo><mtext>Task</mtext><mo>)</mo></math></div>`,
    rob_shakey_planex: `<div class="kb-math-box"><math display="block"><msup><mi>i</mi><mo>*</mo></msup><mo>=</mo><mi>max</mi><mo>{</mo><mi>i</mi><mo>&#x2223;</mo><msub><mi>K</mi><mi>i</mi></msub><mo>&#x2286;</mo><msub><mi>S</mi><mtext>obs</mtext></msub><mo>}</mo></math></div>`,
    rob_subsumption_suppress: `<div class="kb-math-box"><math display="block"><msub><mi>u</mi><mtext>out</mtext></msub><mo>=</mo><mrow><mo>{</mo><mtable><mtr><mtd><msub><mi>u</mi><mn>0</mn></msub></mtd><mtd><mtext>if </mtext><mi>d</mi><mo>&lt;</mo><msub><mi>d</mi><mtext>safe</mtext></msub><mtext> (L0 硬抢占)</mtext></mtd></mtr><mtr><mtd><msub><mi>u</mi><mn>2</mn></msub></mtd><mtd><mtext>if </mtext><mtext>active</mtext><mo>(</mo><mtext>L2</mtext><mo>)</mo><mtext> in </mtext><msub><mi>&#x03C4;</mi><mtext>sup</mtext></msub><mtext> (S 门覆盖)</mtext></mtd></mtr><mtr><mtd><msub><mi>u</mi><mn>1</mn></msub></mtd><mtd><mtext>otherwise (L1 默认漫游)</mtext></mtd></mtr></mtable></mrow></math></div>`,
    rob_slam_bayes: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><msub><mi>x</mi><mi>k</mi></msub><mo>,</mo><mi>m</mi><mo>&#x2223;</mo><msub><mi>z</mi><mrow><mn>0</mn><mo>:</mo><mi>k</mi></mrow></msub><mo>,</mo><msub><mi>u</mi><mrow><mn>0</mn><mo>:</mo><mi>k</mi></mrow></msub><mo>,</mo><msub><mi>x</mi><mn>0</mn></msub><mo>)</mo><mo>;</mo><mspace width="1em"/><mi>K</mi><mo>=</mo><mfrac><msub><mi>P</mi><mtext>pred</mtext></msub><mrow><msub><mi>P</mi><mtext>pred</mtext></msub><mo>+</mo><mi>R</mi></mrow></mfrac><mo>,</mo><mspace width="0.8em"/><msub><mover><mi>x</mi><mo>^</mo></mover><mtext>post</mtext></msub><mo>=</mo><msub><mover><mi>x</mi><mo>^</mo></mover><mtext>pred</mtext></msub><mo>+</mo><mi>K</mi><mo>(</mo><mi>z</mi><mo>&#x2212;</mo><msub><mover><mi>x</mi><mo>^</mo></mover><mtext>pred</mtext></msub><mo>)</mo></math></div>`,
    rob_rt2_action_tok: `<div class="kb-math-box"><math display="block"><msub><mi>b</mi><mi>j</mi></msub><mo>=</mo><mtext>round</mtext><mrow><mo>(</mo><mfrac><mrow><msub><mi>a</mi><mi>j</mi></msub><mo>&#x2212;</mo><msub><mi>a</mi><mtext>min</mtext></msub></mrow><mrow><msub><mi>a</mi><mtext>max</mtext></msub><mo>&#x2212;</mo><msub><mi>a</mi><mtext>min</mtext></msub></mrow></mfrac><mo>&#x00D7;</mo><mn>255</mn><mo>)</mo></mrow><mo>&#x2208;</mo><mo>{</mo><mn>0</mn><mo>,</mo><mo>&#x2026;</mo><mo>,</mo><mn>255</mn><mo>}</mo></math></div>`,
    infra_imagenet_clean: `<div class="kb-math-box"><math display="block"><msub><mi>N</mi><mtext>raw</mtext></msub><mo>=</mo><mrow><mo>&#x2308;</mo><mfrac><msub><mi>N</mi><mtext>target</mtext></msub><msub><mi>p</mi><mtext>pass</mtext></msub></mfrac><mo>&#x2309;</mo></mrow><mo>,</mo><mspace width="1em"/><msub><mi>W</mi><mtext>votes</mtext></msub><mo>=</mo><msub><mi>k</mi><mtext>vote</mtext></msub><mo>&#x00D7;</mo><msub><mi>N</mi><mtext>raw</mtext></msub><mo>&#x00D7;</mo><mi>C</mi></math></div>`,
    infra_flash_io: `<div class="kb-math-box"><math display="block"><msub><mtext>IO</mtext><mtext>std</mtext></msub><mo>=</mo><mi>&#x0398;</mi><mo>(</mo><mi>N</mi><mi>d</mi><mo>+</mo><msup><mi>N</mi><mn>2</mn></msup><mo>)</mo><mspace width="0.8em"/><mo>&#x2192;</mo><mspace width="0.8em"/><msub><mtext>IO</mtext><mtext>Flash</mtext></msub><mo>=</mo><mi>&#x0398;</mi><mrow><mo>(</mo><mfrac><mrow><msup><mi>N</mi><mn>2</mn></msup><msup><mi>d</mi><mn>2</mn></msup></mrow><mi>M</mi></mfrac><mo>)</mo></mrow></math></div>`,
    infra_eval_exec: `<div class="kb-math-box"><math display="block"><mtext>Acc</mtext><mo>=</mo><mfrac><mn>1</mn><mi>T</mi></mfrac><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>T</mi></munderover><mi>&#x1D7D9;</mi><mo>[</mo><msub><mi>f</mi><mtext>eval</mtext></msub><mo>(</mo><msubsup><mi>S</mi><mtext>final</mtext><mrow><mo>(</mo><mi>i</mi><mo>)</mo></mrow></msubsup><mo>)</mo><mo>=</mo><mn>1</mn><mo>]</mo></math></div>`,
    infra_sae_loss: `<div class="kb-math-box"><math display="block"><mi>&#x2112;</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><msubsup><mrow><mo>&#x2225;</mo><mi>x</mi><mo>&#x2212;</mo><mover><mi>x</mi><mo>^</mo></mover><mo>&#x2225;</mo></mrow><mn>2</mn><mn>2</mn></msubsup><mo>+</mo><mi>&#x03BB;</mi><msub><mrow><mo>&#x2225;</mo><mi>f</mi><mo>&#x2225;</mo></mrow><mn>1</mn></msub><mo>,</mo><mspace width="0.8em"/><mover><mi>x</mi><mo>^</mo></mover><mo>=</mo><munder><mo>&#x2211;</mo><mi>i</mi></munder><msub><mi>f</mi><mi>i</mi></msub><msub><mi>d</mi><mi>i</mi></msub></math></div>`,
    infra_risk_matrix: `<div class="kb-math-box"><math display="block"><mi>R</mi><mo>=</mo><mi>P</mi><mo>&#x00D7;</mo><mi>S</mi><mo>&#x2264;</mo><msub><mi>R</mi><mtext>max</mtext></msub></math></div>`,
    infra_af2_evoformer: `<div class="kb-math-box"><math display="block"><msub><mi>D</mi><mtext>eff</mtext></msub><mo>=</mo><msub><mi>N</mi><mtext>blocks</mtext></msub><mo>&#x00D7;</mo><msub><mi>N</mi><mtext>cycle</mtext></msub><mo>=</mo><mn>48</mn><mo>&#x00D7;</mo><mn>4</mn><mo>=</mo><mn>192</mn><mo>,</mo><mspace width="0.8em"/><msub><mtext>RMSD</mtext><mn>95</mn></msub><mo>&lt;</mo><mn>1</mn><mspace width="0.16em"/><mtext>&#x00C5;</mtext></math></div>`,
    rag_bm25_score: `<div class="kb-math-box"><math display="block"><mtext>Score</mtext><mo>=</mo><mtext>IDF</mtext><mo>&#x22C5;</mo><mfrac><mrow><mi>t</mi><mi>f</mi><mo>(</mo><msub><mi>k</mi><mn>1</mn></msub><mo>+</mo><mn>1</mn><mo>)</mo></mrow><mrow><mi>t</mi><mi>f</mi><mo>+</mo><msub><mi>k</mi><mn>1</mn></msub><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mi>b</mi><mo>+</mo><mi>b</mi><mfrac><mrow><mo>|</mo><mi>d</mi><mo>|</mo></mrow><mtext>avgdl</mtext></mfrac><mo>)</mo></mrow></mfrac></math></div>`,
    rag_hnsw_level: `<div class="kb-math-box"><math display="block"><mi>&#x2113;</mi><mo>=</mo><mo>&#x230A;</mo><mo>&#x2212;</mo><mi>ln</mi><mo>(</mo><mtext>uniform</mtext><mo>(</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo>)</mo><mo>)</mo><mo>&#x22C5;</mo><msub><mi>m</mi><mi>L</mi></msub><mo>&#x230B;</mo></math></div>`,
    rag_marginal_prob: `<div class="kb-math-box"><math display="block"><msub><mi>P</mi><mtext>RAG-Seq</mtext></msub><mo>(</mo><mi>y</mi><mo>&#x2223;</mo><mi>x</mi><mo>)</mo><mo>&#x2248;</mo><munder><mo>&#x2211;</mo><mrow><mi>z</mi><mo>&#x2208;</mo><mtext>top-</mtext><mi>k</mi></mrow></munder><msub><mi>p</mi><mi>&#x03B7;</mi></msub><mo>(</mo><mi>z</mi><mo>&#x2223;</mo><mi>x</mi><mo>)</mo><munderover><mo>&#x220F;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>N</mi></munderover><msub><mi>p</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>y</mi><mi>i</mi></msub><mo>&#x2223;</mo><mi>x</mi><mo>,</mo><mi>z</mi><mo>,</mo><msub><mi>y</mi><mrow><mn>1</mn><mo>:</mo><mi>i</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>)</mo></math></div>`,
    agent_react_policy: `<div class="kb-math-box"><math display="block"><msub><mi>a</mi><mi>t</mi></msub><mo>&#x223C;</mo><mi>&#x03C0;</mi><mo>(</mo><msub><mi>a</mi><mi>t</mi></msub><mo>&#x2223;</mo><msub><mi>o</mi><mn>1</mn></msub><mo>,</mo><msub><mi>a</mi><mn>1</mn></msub><mo>,</mo><mo>&#x2026;</mo><mo>,</mo><msub><mi>o</mi><mi>t</mi></msub><mo>)</mo></math></div>`,
    agent_ctx_budget: `<div class="kb-math-box"><math display="block"><msub><mi>T</mi><mtext>sys</mtext></msub><mo>+</mo><msub><mi>T</mi><mtext>tools</mtext></msub><mo>+</mo><msub><mi>T</mi><mtext>mem</mtext></msub><mo>+</mo><msub><mi>T</mi><mtext>traj</mtext></msub><mo>+</mo><msub><mi>T</mi><mtext>out</mtext></msub><mo>&#x2264;</mo><msub><mi>L</mi><mtext>max</mtext></msub></math></div>`,
    agent_mcp_scale: `<div class="kb-math-box"><math display="block"><mi>M</mi><mo>&#x00D7;</mo><mi>N</mi><mspace width="0.5em"/><mover><mo>&#x2192;</mo><mtext>MCP</mtext></mover><mspace width="0.5em"/><mi>M</mi><mo>+</mo><mi>N</mi></math></div>`,
    agent_multi_speedup: `<div class="kb-math-box"><math display="block"><msub><mi>T</mi><mtext>parallel</mtext></msub><mo>&#x2248;</mo><munder><mi>max</mi><mrow><mi>i</mi><mo>=</mo><mn>1</mn><mo>&#x2026;</mo><mi>k</mi></mrow></munder><mo>(</mo><msub><mi>t</mi><mi>i</mi></msub><mo>)</mo><mo>+</mo><msub><mi>t</mi><mtext>synth</mtext></msub><mo>&#x226A;</mo><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>k</mi></munderover><msub><mi>t</mi><mi>i</mi></msub></math></div>`,
    mm_clip_sim: `<div class="kb-math-box"><math display="block"><msub><mi>S</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><mo>=</mo><mi>exp</mi><mo>(</mo><mi>t</mi><mo>)</mo><mo>&#x22C5;</mo><mfrac><mrow><msub><mi>I</mi><mi>i</mi></msub><mo>&#x22C5;</mo><msub><mi>T</mi><mi>j</mi></msub></mrow><mrow><mo>&#x2016;</mo><msub><mi>I</mi><mi>i</mi></msub><mo>&#x2016;</mo><mo>&#x2016;</mo><msub><mi>T</mi><mi>j</mi></msub><mo>&#x2016;</mo></mrow></mfrac></math></div>`,
    mm_vlm_proj: `<div class="kb-math-box"><math display="block"><msub><mi>H</mi><mi>v</mi></msub><mo>=</mo><mi>W</mi><mo>&#x22C5;</mo><msub><mi>Z</mi><mi>v</mi></msub><mo>,</mo><mspace width="1em"/><mi>X</mi><mo>=</mo><mo>[</mo><msub><mi>H</mi><mi>v</mi></msub><mo>;</mo><mspace width="0.3em"/><msub><mi>H</mi><mtext>text</mtext></msub><mo>]</mo></math></div>`,
    mm_dit_patch: `<div class="kb-math-box"><math display="block"><mi>N</mi><mo>=</mo><mfrac><mrow><msub><mi>H</mi><mi>z</mi></msub><mo>&#x00D7;</mo><msub><mi>W</mi><mi>z</mi></msub></mrow><msup><mi>p</mi><mn>2</mn></msup></mfrac><mo>,</mo><mspace width="1em"/><mi>y</mi><mo>=</mo><mi>x</mi><mo>+</mo><mi>&#x03B1;</mi><mo>&#x22C5;</mo><mtext>Attn</mtext><mo>(</mo><mi>&#x03B3;</mi><mo>&#x22C5;</mo><mtext>LN</mtext><mo>(</mo><mi>x</mi><mo>)</mo><mo>+</mo><mi>&#x03B2;</mi><mo>)</mo></math></div>`,
    vis_sift_dog: `<div class="kb-math-box"><math display="block"><mi>D</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>,</mo><mi>&#x03C3;</mi><mo>)</mo><mo>=</mo><mo>(</mo><mi>G</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>,</mo><mi>k</mi><mi>&#x03C3;</mi><mo>)</mo><mo>&#x2212;</mo><mi>G</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>,</mo><mi>&#x03C3;</mi><mo>)</mo><mo>)</mo><mo>&#x2217;</mo><mi>I</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>)</mo><mo>=</mo><mi>L</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>,</mo><mi>k</mi><mi>&#x03C3;</mi><mo>)</mo><mo>&#x2212;</mo><mi>L</mi><mo>(</mo><mi>x</mi><mo>,</mo><mi>y</mi><mo>,</mo><mi>&#x03C3;</mi><mo>)</mo></math></div>`,
    lang_moe_topk: `<div class="kb-math-box"><math display="block"><mi>y</mi><mo>=</mo><munder><mo>&#x2211;</mo><mrow><mi>i</mi><mo>&#x2208;</mo><mtext>TopK</mtext></mrow></munder><msub><mi>G</mi><mi>i</mi></msub><mo>(</mo><mi>x</mi><mo>)</mo><mspace width="0.15em"/><msub><mi>E</mi><mi>i</mi></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>,</mo><mspace width="1.0em"/><mi>G</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><mi>Softmax</mi><mo>(</mo><mtext>TopK</mtext><mo>(</mo><mi>x</mi><msub><mi>W</mi><mi>g</mi></msub><mo>)</mo><mo>)</mo></math></div>`,
    llm_grpo_adv: `<div class="kb-math-box"><math display="block"><msub><mi>A</mi><mi>i</mi></msub><mo>=</mo><mfrac><mrow><msub><mi>r</mi><mi>i</mi></msub><mo>&#x2212;</mo><mtext>mean</mtext><mo>(</mo><mo>{</mo><msub><mi>r</mi><mn>1</mn></msub><mo>,</mo><mo>&#x2026;</mo><mo>,</mo><msub><mi>r</mi><mi>G</mi></msub><mo>}</mo><mo>)</mo></mrow><mrow><mtext>std</mtext><mo>(</mo><mo>{</mo><msub><mi>r</mi><mn>1</mn></msub><mo>,</mo><mo>&#x2026;</mo><mo>,</mo><msub><mi>r</mi><mi>G</mi></msub><mo>}</mo><mo>)</mo><mo>+</mo><mi>&#x03B4;</mi></mrow></mfrac></math></div>`,
    dl_mla_compress: `<div class="kb-math-box"><math display="block"><msubsup><mi>c</mi><mi>t</mi><mrow><mi>K</mi><mi>V</mi></mrow></msubsup><mo>=</mo><msup><mi>W</mi><mrow><mi>D</mi><mi>K</mi><mi>V</mi></mrow></msup><msub><mi>h</mi><mi>t</mi></msub><mo>&#x2208;</mo><msup><mi>&#x211D;</mi><msub><mi>d</mi><mi>c</mi></msub></msup><mo>,</mo><mspace width="1.2em"/><msub><mi>d</mi><mi>c</mi></msub><mo>&#x226A;</mo><msub><mi>n</mi><mi>h</mi></msub><msub><mi>d</mi><mi>h</mi></msub></math></div>`,
    dl_flow_ode: `<div class="kb-math-box"><math display="block"><msub><mi>x</mi><mi>t</mi></msub><mo>=</mo><mo>(</mo><mn>1</mn><mo>&#x2212;</mo><mi>t</mi><mo>)</mo><msub><mi>x</mi><mn>0</mn></msub><mo>+</mo><mi>t</mi><msub><mi>x</mi><mn>1</mn></msub><mo>,</mo><mspace width="1.2em"/><msub><mi>&#x2112;</mi><mrow><mi>R</mi><mi>F</mi></mrow></msub><mo>=</mo><mi>&#x1D53C;</mi><msup><mrow><mo>&#x2016;</mo><msub><mi>v</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>x</mi><mi>t</mi></msub><mo>,</mo><mi>t</mi><mo>)</mo><mo>&#x2212;</mo><mo>(</mo><msub><mi>x</mi><mn>1</mn></msub><mo>&#x2212;</mo><msub><mi>x</mi><mn>0</mn></msub><mo>)</mo><mo>&#x2016;</mo></mrow><mn>2</mn></msup></math></div>`,
    mm_omni_joint: `<div class="kb-math-box"><math display="block"><mi>P</mi><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><munderover><mo>&#x220F;</mo><mrow><mi>t</mi><mo>=</mo><mn>1</mn></mrow><mi>T</mi></munderover><msub><mi>P</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>x</mi><mi>t</mi></msub><mo>&#x2223;</mo><msub><mi>x</mi><mrow><mo>&lt;</mo><mi>t</mi></mrow></msub><mo>)</mo><mo>,</mo><mspace width="1em"/><msub><mi>x</mi><mi>t</mi></msub><mo>&#x2208;</mo><msub><mi>V</mi><mtext>text</mtext></msub><mo>&#x222A;</mo><msub><mi>V</mi><mtext>vis</mtext></msub><mo>&#x222A;</mo><msub><mi>V</mi><mtext>aud</mtext></msub></math></div>`,
    mm_spacetime_len: `<div class="kb-math-box"><math display="block"><mi>N</mi><mo>=</mo><mfrac><mi>T</mi><mrow><msub><mi>c</mi><mi>t</mi></msub><msub><mi>p</mi><mi>t</mi></msub></mrow></mfrac><mo>&#x00D7;</mo><mfrac><mi>H</mi><mrow><msub><mi>c</mi><mi>s</mi></msub><msub><mi>p</mi><mi>h</mi></msub></mrow></mfrac><mo>&#x00D7;</mo><mfrac><mi>W</mi><mrow><msub><mi>c</mi><mi>s</mi></msub><msub><mi>p</mi><mi>w</mi></msub></mrow></mfrac></math></div>`,
    agent_gui_coord: `<div class="kb-math-box"><math display="block"><msub><mi>x</mi><mtext>px</mtext></msub><mo>=</mo><mtext>round</mtext><mrow><mo>(</mo><mfrac><mi>u</mi><mn>1000</mn></mfrac><mo>&#x00D7;</mo><msub><mi>W</mi><mtext>screen</mtext></msub><mo>)</mo></mrow><mo>,</mo><mspace width="1em"/><msub><mi>y</mi><mtext>px</mtext></msub><mo>=</mo><mtext>round</mtext><mrow><mo>(</mo><mfrac><mi>v</mi><mn>1000</mn></mfrac><mo>&#x00D7;</mo><msub><mi>H</mi><mtext>screen</mtext></msub><mo>)</mo></mrow></math></div>`,
    rag_graphrag_cost: `<div class="kb-math-box"><math display="block"><mtext>Ans</mtext><mo>=</mo><mtext>Reduce</mtext><mrow><mo>(</mo><msub><mtext>TopK</mtext><mrow><mi>s</mi><mo>&gt;</mo><mn>0</mn></mrow></msub><mrow><mo>{</mo><mtext>Map</mtext><mo>(</mo><mi>q</mi><mo>,</mo><msub><mi>C</mi><mi>i</mi></msub><mo>)</mo><mo>}</mo></mrow><mo>)</mo></mrow></math></div>`,
    infra_paged_frag: `<div class="kb-math-box"><math display="block"><msub><mtext>Waste</mtext><mtext>paged</mtext></msub><mo>=</mo><mi>B</mi><mo>&#x22C5;</mo><mrow><mo>&#x2308;</mo><mfrac><mi>L</mi><mi>B</mi></mfrac><mo>&#x2309;</mo></mrow><mo>&#x2212;</mo><mi>L</mi><mo>&lt;</mo><mi>B</mi></math></div>`,
    infra_spec_accept: `<div class="kb-math-box"><math display="block"><msub><mi>P</mi><mtext>accept</mtext></msub><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><mo>min</mo><mrow><mo>(</mo><mn>1</mn><mo>,</mo><mfrac><mrow><mi>p</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow><mrow><mi>q</mi><mo>(</mo><mi>x</mi><mo>)</mo></mrow></mfrac><mo>)</mo></mrow></math></div>`,
    rob_vla_chunk: `<div class="kb-math-box"><math display="block"><msub><mi>A</mi><mi>t</mi></msub><mo>=</mo><mo>[</mo><msub><mi>a</mi><mi>t</mi></msub><mo>,</mo><msub><mi>a</mi><mrow><mi>t</mi><mo>+</mo><mn>1</mn></mrow></msub><mo>,</mo><mo>&#x2026;</mo><mo>,</mo><msub><mi>a</mi><mrow><mi>t</mi><mo>+</mo><mi>H</mi><mo>&#x2212;</mo><mn>1</mn></mrow></msub><mo>]</mo><mo>=</mo><msub><mi>&#x03C0;</mi><mi>&#x03B8;</mi></msub><mo>(</mo><msub><mi>I</mi><mi>t</mi></msub><mo>,</mo><msub><mi>l</mi><mtext>task</mtext></msub><mo>,</mo><msub><mi>q</mi><mi>t</mi></msub><mo>)</mo></math></div>`,
    infra_collapse_var: `<div class="kb-math-box"><math display="block"><mi>&#x1D53C;</mi><mo>[</mo><msubsup><mi>&#x03C3;</mi><mi>n</mi><mn>2</mn></msubsup><mo>]</mo><mo>=</mo><msup><mrow><mo>(</mo><mfrac><mrow><mi>M</mi><mo>&#x2212;</mo><mn>1</mn></mrow><mi>M</mi></mfrac><mo>)</mo></mrow><mi>n</mi></msup><msubsup><mi>&#x03C3;</mi><mn>0</mn><mn>2</mn></msubsup><mover><mo>&#x2192;</mo><mrow><mi>n</mi><mo>&#x2192;</mo><mi>&#x221E;</mi></mrow></mover><mn>0</mn></math></div>`,
  };
  const INLINE_MATH = {
    '2/||w||': '<span class="kb-math-inline">2 / ||w||</span>',
    'alpha_i > 0': '<span class="kb-math-inline">&#x03B1;<sub>i</sub> &gt; 0</span>',
    g_i: '<span class="kb-math-inline">g<sub>i</sub></span>',
    h_i: '<span class="kb-math-inline">h<sub>i</sub></span>',
    gamma: '<span class="kb-math-inline">&#x03B3;</span>',
    'Gain > 0': '<span class="kb-math-inline">Gain &gt; 0</span>'
  };
  function formatStepMath(text) {
    return String(text || '')
      .replace(/<mathbox>(\w+)<\/mathbox>/g, (_, key) => MATH_BLOCKS[key] || '')
      .replace(/<m>([^<]+)<\/m>/g, (_, key) => INLINE_MATH[key] || key);
  }
  function renderMath() {}

  function renderRealCaseHtml(rc) {
    if (!rc) return '';
    if (rc.background || rc.data || rc.solution) {
      const dataHtml = (rc.data && rc.data.length)
        ? `<div style="margin:6px 0;padding:6px 9px;border-radius:6px;background:#0a1226;border:1px solid #2b3860;">
             <div style="font-size:11.5px;color:#93c5fd;font-weight:600;margin-bottom:3px;">给定数据：</div>
             <ul style="margin:0;padding-left:16px;font-size:12px;color:#cbd5e1;">${rc.data.map(d => `<li>${d}</li>`).join('')}</ul>
           </div>`
        : '';
      const solHtml = (rc.solution && rc.solution.length)
        ? `<div style="margin-top:6px;">
             <div style="font-size:11.5px;color:#8fe9c7;font-weight:600;margin-bottom:3px;">解答与计算过程：</div>
             <ol style="margin:0;padding-left:18px;font-size:12.5px;color:#e2e8f0;line-height:1.65;">${rc.solution.map(s => `<li style="margin-bottom:3px;">${formatStepMath(s)}</li>`).join('')}</ol>
           </div>`
        : '';
      return `<div class="kb-detail-card" style="border-color:#4b558a;background:#111936;">
        <div style="color:#c4b5fd;font-weight:700;margin-bottom:5px;">直观小例子 · ${rc.title || ''}</div>
        ${rc.background ? `<div style="font-size:12.5px;color:#dbeafe;margin-bottom:4px;"><strong>问题背景：</strong>${rc.background}</div>` : ''}
        ${dataHtml}
        ${solHtml}
      </div>`;
    }
    return `<div class="kb-detail-card" style="border-color:#4b558a;background:#111936;">
      <div style="color:#c4b5fd;font-weight:700;margin-bottom:5px;">直观小例子 · ${rc.title || ''}</div>
      <div style="color:#e2e8f0;line-height:1.68;">${rc.desc || ''}</div>
    </div>`;
  }

  let activePlanetStoryCache = null;
  let lastPlanetTriggerEl = null;

  const PREREQ_READS = {
    algo_svm_1995: [{ id: 'theory_vc_1971', name: 'VC 维与结构风险最小化' }],
    algo_random_forest_2001: [{ id: 'algo_cart_1984', name: 'CART 决策树' }],
    algo_gbdt_2001: [{ id: 'algo_cart_1984', name: 'CART 决策树' }],
    sys_xgboost_2016: [{ id: 'algo_gbdt_2001', name: '梯度提升决策树 (GBDT)' }],
    sys_lightgbm_2017: [{ id: 'sys_xgboost_2016', name: 'XGBoost' }],
    algo_crf_2001: [{ id: 'algo_hmm_1989', name: '隐马尔可夫模型 (HMM)' }],
    algo_ppo_2017: [{ id: 'algo_qlearning_1992', name: 'Q-Learning' }],
    sys_r1_xcon_1982: [{ id: 'sys_mycin_1976', name: 'MYCIN 与不确定性规则' }],
    algo_dpll_cdcl_1999: [{ id: 'algo_resolution_1965', name: '归结原理 (Resolution)' }],
    algo_strips_1971: [{ id: 'algo_resolution_1965', name: '归结原理 (Resolution)' }],
    algo_mcts_uct_2006: [{ id: 'algo_minimax_alphabeta_1958', name: 'Minimax 与 Alpha-Beta 剪枝' }],
    arch_cnn_lenet_1998: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    arch_resnet_2015: [{ id: 'arch_cnn_lenet_1998', name: 'CNN / LeNet-5' }],
    arch_lstm_1997: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    arch_transformer_2017: [{ id: 'arch_lstm_1997', name: 'LSTM' }, { id: 'arch_resnet_2015', name: 'ResNet' }],
    algo_vae_2013: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    algo_batchnorm_2015: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    algo_adam_2014: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    arch_rnn_bptt_1990: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    arch_lstm_1997: [{ id: 'arch_rnn_bptt_1990', name: 'Elman RNN 与 BPTT' }],
    arch_seq2seq_bahdanau_2014: [{ id: 'arch_lstm_1997', name: '长短期记忆网络 (LSTM)' }],
    arch_transformer_2017: [{ id: 'arch_seq2seq_bahdanau_2014', name: 'Seq2Seq 与 Bahdanau 软对齐' }, { id: 'arch_resnet_2015', name: '残差网络 (ResNet)' }],
    arch_mamba_ssm_2023: [{ id: 'arch_transformer_2017', name: 'Transformer' }],
    algo_gan_2014: [{ id: 'algo_backprop_1986', name: '反向传播 (Backprop)' }],
    algo_ddpm_2020: [{ id: 'algo_vae_2013', name: '变分自编码器 (VAE)' }],
    paradigm_scaling_pretrain_2020: [{ id: 'arch_transformer_2017', name: 'Transformer' }],
    paradigm_sft_instruct_2022: [{ id: 'paradigm_scaling_pretrain_2020', name: '自监督预训练与 Scaling Laws' }],
    paradigm_rlhf_dpo_2023: [{ id: 'paradigm_sft_instruct_2022', name: '指令微调 (SFT)' }],
    paradigm_test_time_compute_2024: [{ id: 'paradigm_rlhf_dpo_2023', name: '偏好对齐 (RLHF / DPO)' }],
    algo_lora_quant_2021: [{ id: 'arch_transformer_2017', name: 'Transformer' }],
    algo_bpe_tokenizer_2016: [{ id: 'algo_word2vec_2013', name: 'Word2Vec' }],
    paradigm_cot_prompt_2022: [{ id: 'model_gpt3_2020', name: 'GPT-3 (CLM / ICL)' }],
    model_codex_2021: [{ id: 'model_gpt3_2020', name: 'GPT-3 (CLM / ICL)' }],
    model_llama_2023: [{ id: 'model_gpt3_2020', name: 'GPT-3 (CLM / ICL)' }],
    model_moe_mixtral_2024: [{ id: 'model_llama_2023', name: 'LLaMA 开放权重解码器' }]
  };

  window._kbCrossReturnCtx = null;
  window.kbOpenCrossPlanetNode = function (planetId, entId, returnChapterId, returnRelationId) {
    if (activePlanetObj && activePlanetObj.id !== planetId) {
      const pvEl = document.getElementById('kb-planet-view');
      const isStoryTab = document.getElementById('kb-tab-story')?.classList.contains('active');
      window._kbCrossReturnCtx = {
        planetId: activePlanetObj.id,
        planetName: activePlanetObj.name || '',
        tab: isStoryTab ? 'story' : 'map',
        chapterId: returnChapterId || null,
        relationId: returnRelationId || null,
        scrollTop: pvEl ? pvEl.scrollTop : 0,
        triggerId: (document.activeElement && document.activeElement.id) ? document.activeElement.id : null
      };
    }
    const pObj = (KB.planets || []).find(p => p.id === planetId);
    openPlanetView(planetId, pObj ? pObj.name : '', null);
    window.kbFocusNodeInTree(entId);
  };
  window.kbReturnFromCrossPlanet = function () {
    const ctx = window._kbCrossReturnCtx;
    if (!ctx) return;
    window._kbCrossReturnCtx = null;
    const pObj = (KB.planets || []).find(p => p.id === ctx.planetId);
    openPlanetView(ctx.planetId, pObj ? pObj.name : ctx.planetName, null);
      if (ctx.chapterId && typeof window.kbJumpToStoryChapter === 'function') {
        window.kbJumpToStoryChapter(ctx.chapterId);
      } else {
        if (typeof switchTab === 'function') switchTab(ctx.tab || 'map');
        if (ctx.relationId) {
          const chip = document.getElementById('kb-cross-' + ctx.relationId);
          if (chip) { chip.click(); chip.focus({ preventScroll: true }); }
        }
        const pvEl = document.getElementById('kb-planet-view');
        if (pvEl) pvEl.scrollTo({ top: ctx.scrollTop || 0, behavior: 'smooth' });
      }
      if (ctx.triggerId) {
        const trig = document.getElementById(ctx.triggerId);
        if (trig && typeof trig.focus === 'function') trig.focus({ preventScroll: true });
      }
  };

  window.kbFocusNodeInTree = function (entId) {
    switchTab('map');
    selectDetailEntity(entId);
    const dEl = document.getElementById('kb-pv-detail');
    if (dEl) dEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  };

  function findChapterForEntity(entId) {
    if (!activePlanetStoryCache) return null;
    for (const ch of (activePlanetStoryCache.chapters || [])) {
      if ((ch.linked_nodes || []).some(n => n.id === entId)) {
        return ch;
      }
    }
    return null;
  }

  window.kbJumpToNodeFromStory = function (entId) {
    switchTab('map');
    selectDetailEntity(entId);
    const behavior = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
    const nodeBtn = document.querySelector(`#kb-pv-tree .kb-l2-node[data-ent-id="${entId}"]`);
    if (nodeBtn) nodeBtn.scrollIntoView({ behavior, block: 'center', inline: 'center' });
    const dHeading = document.querySelector('#kb-pv-detail h3');
    if (dHeading) { dHeading.setAttribute('tabindex', '-1'); dHeading.focus({ preventScroll: true }); }
  };

  window.kbJumpToStoryChapter = function (chapterId) {
    switchTab('story');
    const chEl = document.getElementById('kb-story-' + chapterId);
    if (chEl) {
      const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      chEl.scrollIntoView({ behavior: reduce ? 'instant' : 'smooth', block: 'start' });
      if (!reduce) {
        chEl.classList.remove('kb-chapter-flash');
        void chEl.offsetWidth;
        chEl.classList.add('kb-chapter-flash');
      }
      const h4 = chEl.querySelector('h4');
      if (h4) { h4.setAttribute('tabindex', '-1'); h4.focus({ preventScroll: true }); }
    }
  };

  const formatBold = s => String(s || '').replace(/\*\*(.+?)\*\*/g, '<strong style="color:#fff;">$1</strong>');

  function renderStructuredEvidence(ent) {
    return (ent.benchmarks || []).map(b => `
      <div class="kb-detail-card kb-structured-evidence" style="border-left:3px solid #8fe9c7;">
        <strong>${b.metric_name}</strong>
        <div>${b.dataset_or_env}</div>
        <div style="color:#8fe9c7;">${b.reported_value}</div>
        ${b.baseline_label ? `<div>对照 · ${b.baseline_label}${b.baseline_value ? `（${b.baseline_value}）` : ''}</div>` : ''}
        ${b.compute_budget ? `<div>方法与条件 · ${b.compute_budget}</div>` : ''}
        ${b.uncertainty_note ? `<div style="color:#a9bddd;">${b.uncertainty_note}</div>` : ''}
        ${b.source_url ? `<div style="margin-top:4px;"><a class="source" href="${b.source_url}" target="_blank" rel="noopener noreferrer">${b.source_title || '原始来源'} ↗</a>${b.source_date ? ` · 发布 ${b.source_date}` : ''}</div>` : ''}
      </div>
    `).join('');
  }


  function storyEntryButton(ownerId, label) {
    const target = KB.story_targets?.[ownerId];
    if (!target) return '';
    return `<button type="button" class="kb-back-story-btn" data-story-entry="${ownerId}">${escapeEvidenceText(target.label || label)}</button>`;
  }

  function jumpToStoryEntry(ownerId) {
    const destination = KB.story_targets[ownerId];
    if (!destination) return;
    if (activePlanetObj?.id !== destination.planet_id) {
      window.kbOpenCrossPlanetNode(destination.planet_id, null);
    }
    switchTab('story');
    const paragraph = document.getElementById(`kb-story-${destination.chapter_id}-${destination.section_id}`);
    if (!paragraph) return;
    paragraph.focus({ preventScroll: true });
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    paragraph.scrollIntoView({ behavior: reduce ? 'instant' : 'smooth', block: 'center' });
  }

  const evidenceById = new Map((KB.evidence_records || []).map(record => [record.id, record]));
  const htmlEntities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  const escapeEvidenceText = value => String(value ?? '').replace(/[&<>"']/g, char => htmlEntities[char]);

  function renderEvidenceReference(evidence, panelId) {
    const text = escapeEvidenceText;
    const source = /^https?:\/\//i.test(evidence.source_url || '')
      ? `<a href="${text(evidence.source_url)}" target="_blank" rel="noopener noreferrer">${text(evidence.source_citation)} ↗</a>`
      : text(evidence.source_citation);
    return `<button type="button" class="kb-evidence-btn" data-evidence-id="${text(evidence.id)}" aria-expanded="false" aria-controls="${panelId}">${text(evidence.name)}</button>` +
      `<span id="${panelId}" class="kb-evidence-panel" role="group" aria-label="${text(evidence.name)}" hidden>
        <span><strong>${text(evidence.name)}</strong></span>
        <span><strong>结果</strong> ${text(evidence.value_text)}</span>
        <span><strong>测量对象</strong> ${text(evidence.measurement_target)}</span>
        <span><strong>比较基线</strong> ${text(evidence.baseline_comparison)}</span>
        <span><strong>适用范围</strong> ${text(evidence.application_scope)}</span>
        <span><strong>原文</strong> ${source}</span>
        <button type="button" class="kb-evidence-close">关闭查证</button>
      </span>`;
  }

  function renderGraphSources(kind, key) {
    return (KB.graph_provenance?.[kind + '/' + key] || [])
      .filter(source => /^https?:\/\//i.test(source.source_url || ''))
      .map(source => '<a class="source" href="' + escapeEvidenceText(source.source_url) +
        '" target="_blank" rel="noopener noreferrer">' + escapeEvidenceText(source.title) + ' ↗</a>')
      .join(' ');
  }

  function renderGraphNotes(kind, key, links) {
    const source = renderGraphSources(kind, key);
    if (!source) return '';
    const idField = kind === 'technology' ? 'entity_id' : 'relation_id';
    const refs = links.filter(link => link[idField] === key).map(link => evidenceById.get(link.evidence_id))
      .filter(Boolean).map((evidence, index) => renderEvidenceReference(evidence, 'kb-graph-' + kind + '-' + index));
    return '<p style="font-size:12px;line-height:1.65;">' + refs.concat(source).join(' ') + '</p>';
  }

  function renderStoryParagraph(chapter, paragraph, index) {
    const presentation = chapter.presentation || {};
    const text = typeof paragraph === 'string' ? paragraph : paragraph.text;
    const section = paragraph.id || presentation.sections?.[index];
    const id = section ? ` id="kb-story-${chapter.id}-${section}" tabindex="-1"` : '';
    let referenceIndex = 0;
    let body = paragraph.plain_text ? escapeEvidenceText(text) : presentation.evidence_literature
      ? text.replace(/\[(?:证据：([a-z0-9_]+)|查证卡：([^\]]+))\]/g, (marker, evidenceId, label) => {
          const evidence = evidenceById.get(evidenceId || presentation.evidence_refs?.[label]);
          return evidence
            ? renderEvidenceReference(evidence, `kb-evidence-${chapter.id}-${index}-${referenceIndex++}`)
            : marker;
        })
      : text;
    if (paragraph.plain_text) {
      const refs = (paragraph.evidence_ids || []).map(key => evidenceById.get(key)).filter(Boolean)
        .map(evidence => renderEvidenceReference(evidence, "kb-evidence-" + chapter.id + "-" + index + "-" + referenceIndex++));
      const sources = renderGraphSources('stage', chapter.id + '/' + section);
      if (sources) refs.push(sources);
      if (refs.length) body += ' ' + refs.join(' ');
    }
    const simulation = presentation.simulation;
    const demo = simulation && simulation.section_id === section
      ? `<details class="kb-transfer-fold">
          <summary>试试中间结果怎么搬运</summary>
          <div data-transfer-relation="${simulation.relation_id}"></div>
        </details>`
      : '';
    const workshop = presentation.symbolic_workshop && presentation.symbolic_workshop.section_id === section
      ? `<details class="kb-transfer-fold"><summary>打开仓库推演</summary>
          <div data-symbol-workshop="${chapter.id}"></div></details>`
      : '';
    return `<p${id} style="font-size:14px;line-height:1.8;color:#dbe7fa;margin:0 0 12px;">${body}</p>${demo}${workshop}`;
  }

  function setEvidenceOpen(trigger, open) {
    const panel = document.getElementById(trigger.getAttribute('aria-controls'));
    if (!panel) return;
    panel.hidden = !open;
    trigger.setAttribute('aria-expanded', String(open));
  }

  function closeStoryEvidence(panel) {
    const trigger = panel.previousElementSibling;
    setEvidenceOpen(trigger, false);
    trigger.focus({ preventScroll: true });
  }

  function renderEntityDetailHtml(ent) {
    if (ent.is_placeholder) {
      return `
        <div class="kb-pv-meta">[${ent.domain_code}] ${ent.domain_name}</div>
        <h3>${ent.name}</h3>
        <p><span class="kb-status-badge kb-status-part">待补</span></p>
        <p>正文、日期与来源待整理。</p>
      `;
    }
    const isTheory = ent.entity_type === 'concept_theory';
    const isEval = ent.entity_type === 'dataset_eval';
    const mod2Title = isTheory ? '① 它定义了什么规律与怎么度量' : (isEval ? '① 它怎么检验系统' : '① 它是做什么的（输入、输出与核心操作）');

    const whatItIs = (ent.worked_example && ent.worked_example.what_it_is)
      ? ent.worked_example.what_it_is
      : '';
    const whatItDoes = (ent.worked_example && ent.worked_example.what_it_does)
      ? ent.worked_example.what_it_does
      : '<span style="color:#94a3b8;">（待补充第一块操作定义）</span>';
    const dims = (ent.dimensions || []).map(d => {
      const dLabel = DIM_NAMES[d.dimension] || d.dimension;
      const pLabel = PHASE_NAMES[d.lifecycle_phase] || d.lifecycle_phase;
      return `<div style="padding:9px 11px;border-radius:7px;border:1px solid #2b4269;background:#101e38;color:#dbe7fa;font-size:12.5px;line-height:1.62;margin-bottom:7px;">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:4px;flex-wrap:wrap;">
          <strong style="color:#82c4ff;">${dLabel}</strong>
          <span style="font-size:11px;color:#94a3b8;">${pLabel}</span>
        </div>
        ${d.compared_to ? `
          <div style="font-size:12px;color:#94a3b8;margin-bottom:2px;"><strong style="color:#cbd5e1;">旧做法：</strong>${d.compared_to}</div>
          <div style="font-size:12px;color:#e2e8f0;margin-bottom:2px;"><strong style="color:#8fe9c7;">新做法：</strong>${d.change_direction || ''}</div>
          <div style="font-size:12px;color:#cbd5e1;"><strong style="color:#a9ccff;">改进原因：</strong>${d.change_reason || ''}</div>
        ` : `<div style="color:#cbd5e1;">${d.change_summary}</div>`}
      </div>`;
    }).join('');

    const terms = (ent.glossary || []).map(g => `
      <span class="kb-term" tabindex="0" role="button" aria-label="术语：${g.term}">${g.term}<span class="kb-term-tip"><strong>${g.term}</strong><br>${g.short_tooltip}</span></span>
    `).join('');

    // 第一块：概览与五维 (V1.0：顶部一句身份定位 + ①-④ 四个固定模块)
    const paneOverview = `
      ${whatItIs ? `
        <div style="margin:0 0 10px;padding:7px 11px;border-left:3px solid #82c4ff;background:#101f3b;border-radius:0 6px 6px 0;font-size:12.5px;color:#cbd5e1;line-height:1.6;">
          ${formatBold(whatItIs)}
        </div>
      ` : ''}
      <div class="kb-detail-card" style="margin-top:0;border-color:#355687;background:#0f203d;">
        <div style="font-size:12px;color:#82c4ff;font-weight:700;margin-bottom:4px;">${mod2Title}</div>
        <div style="font-size:12.8px;color:#f1f5f9;line-height:1.68;">${formatBold(whatItDoes)}</div>
      </div>
      <div class="kb-detail-card">
        <div style="font-size:12px;color:#a9ccff;font-weight:700;margin-bottom:6px;">② 以前卡在哪 → 这次怎么破局</div>
        <div style="margin-bottom:6px;font-size:12.5px;line-height:1.65;"><strong style="color:#ffd099;">以前卡在哪：</strong><span style="color:#e2e8f0;">${formatBold(ent.problem_origin || '')}</span></div>
        <div style="font-size:12.5px;line-height:1.65;"><strong style="color:#8fe9c7;">这次怎么破局：</strong><span style="color:#e2e8f0;">${formatBold(ent.core_mechanism || '')}</span></div>
      </div>
      <div style="margin:12px 0;">
        <div style="font-size:12px;color:#a9ccff;font-weight:700;margin-bottom:6px;">③ 本节点涉及的维度</div>
        ${dims}
      </div>
      ${terms ? `<div style="margin:8px 0;font-size:12.5px;"><span style="color:#94a3b8;">关联术语（悬停查看）：</span>${terms}</div>` : ''}
      <div style="margin:10px 0 0;padding:10px 12px;border:1px solid #7d5727;border-radius:7px;background:#1d1812;font-size:12.5px;line-height:1.65;color:#ffdfae;">
        <div style="font-size:12px;color:#ffd099;font-weight:700;margin-bottom:3px;">④ 它留下的短板</div>
        <div>${formatBold(ent.known_bottlenecks || '暂无')}</div>
      </div>
    `;

    // 第二块：原理与手算推演 (V1.0 一题到底规范，兼容旧节点)
    const we = ent.worked_example;
    let paneMath = '';
    if (we && we.block2) {
      const b2 = we.block2;
      const diagHtml = (b2.diagram && DIAGRAMS[b2.diagram]) ? DIAGRAMS[b2.diagram] : '';
      const fGroups = (b2.formula_groups || []).map(fg => fg.optional ? `
        <details style="margin:8px 0 10px;padding:7px 10px;border:1px dashed #2e466e;border-radius:6px;background:#0a162b;">
          <summary style="font-size:12px;color:#93c5fd;font-weight:600;cursor:pointer;">延伸公式（不参与本题手算，点击展开）· ${fg.name}</summary>
          <div style="margin-top:6px;">
            ${MATH_BLOCKS[fg.math_key] || ''}
            ${fg.note ? `<div style="font-size:11.8px;color:#cbd5e1;line-height:1.55;">${formatBold(fg.note)}</div>` : ''}
          </div>
        </details>
      ` : `
        <div style="margin-bottom:10px;">
          <div style="font-size:12px;color:#93c5fd;font-weight:600;margin-bottom:2px;">${fg.name}</div>
          ${MATH_BLOCKS[fg.math_key] || ''}
          ${fg.note ? `<div style="font-size:11.8px;color:#cbd5e1;line-height:1.55;">${formatBold(fg.note)}</div>` : ''}
        </div>
      `).join('');
      const symRows = (b2.symbol_table || []).map(row => `
        <tr>
          <td style="padding:5px 7px;border-top:1px solid #233554;font-family:'Cambria Math',serif;color:#fff;white-space:nowrap;">${row[0]}</td>
          <td style="padding:5px 7px;border-top:1px solid #233554;color:#cbd5e1;">${row[1]}</td>
          <td style="padding:5px 7px;border-top:1px solid #233554;color:#8fe9c7;">${row[2]}</td>
        </tr>
      `).join('');
      const wp = b2.worked_problem || {};
      paneMath = `
        <div style="margin:0 0 10px;padding:9px 12px;border-radius:7px;background:#132544;border-left:3px solid #82c4ff;font-size:12.5px;color:#f1f5f9;">
          <strong style="color:#82c4ff;">贯穿本节的核心问题：</strong>${b2.core_question || ''}
        </div>
        <div style="font-size:12px;color:#a9ccff;font-weight:700;margin-bottom:4px;">① 直观原理图解</div>
        ${diagHtml}
        <div class="kb-detail-card">
          <div style="font-size:12px;color:#82c4ff;font-weight:700;margin-bottom:8px;">② 核心公式组与符号拆解</div>
          ${fGroups}
          ${symRows ? `
            <div style="overflow-x:auto;margin-top:8px;">
              <table style="width:100%;border-collapse:collapse;font-size:11.8px;text-align:left;">
                <thead>
                  <tr style="background:#162846;color:#93c5fd;">
                    <th style="padding:5px 7px;">符号</th>
                    <th style="padding:5px 7px;">数学含义</th>
                    <th style="padding:5px 7px;">对应第一块的直白动作</th>
                  </tr>
                </thead>
                <tbody>${symRows}</tbody>
              </table>
            </div>
          ` : ''}
        </div>
        <div class="kb-detail-card" style="border-color:#2e6b5e;background:#0a1f24;">
          <div style="font-size:12px;color:#8fe9c7;font-weight:700;margin-bottom:6px;">③ 一步步算一道题 · ${wp.problem_title || ''}</div>
          ${(wp.given_data && wp.given_data.length) ? `
            <div style="margin:6px 0 8px;padding:7px 9px;border-radius:6px;background:#071519;border:1px solid #1f4d43;">
              <div style="font-size:11.5px;color:#8fe9c7;font-weight:600;margin-bottom:3px;">A. 题目与已知数据</div>
              <ul style="margin:0;padding-left:16px;font-size:12px;color:#d1fae5;">${wp.given_data.map(d => `<li>${d}</li>`).join('')}</ul>
            </div>
          ` : ''}
          ${(wp.steps && wp.steps.length) ? `
            <div style="margin:8px 0;">
              <div style="font-size:11.5px;color:#93c5fd;font-weight:600;margin-bottom:4px;">B. 分步代入计算</div>
              <div style="space-y:6px;">${wp.steps.map(s => `<div style="margin-bottom:6px;color:#e2e8f0;">${formatStepMath(s)}</div>`).join('')}</div>
            </div>
          ` : ''}
          ${(wp.verification && wp.verification.length) ? `
            <div style="margin-top:8px;padding:7px 9px;border-radius:6px;background:#0e2338;border-left:3px solid #ffcf99;">
              <div style="font-size:11.5px;color:#ffdfae;font-weight:600;margin-bottom:3px;">C. 结果验证与原理印证</div>
              <ul style="margin:0;padding-left:16px;font-size:12px;color:#fef3c7;">${wp.verification.map(v => `<li style="margin-bottom:3px;">${v}</li>`).join('')}</ul>
            </div>
          ` : ''}
        </div>
      `;
    } else {
      const previewSteps = (we && we.steps && we.steps.length)
        ? `<div style="margin-top:8px;padding-top:8px;border-top:1px dashed #283c5e;color:#cbd5e1;"><strong>已录入核心推演要点：</strong>${we.steps.map((s, i) => `<div style="margin-top:4px;">${i + 1}. ${formatStepMath(s)}</div>`).join('')}</div>`
        : (we && we.example_data ? `<div style="margin-top:8px;color:#cbd5e1;">${we.example_data}</div>` : '');
      paneMath = `<div class="kb-detail-card">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
          <span class="kb-status-badge kb-status-part">○ 待扩展完整 V1.0 例题</span>
          <strong style="color:#93c5fd;">本节点已完成第一块（概览与五维），第二块「一题到底」手算推演待按 V1.0 模板扩展</strong>
        </div>
        <div style="font-size:12px;color:#94a3b8;">您可先参考本行星「VC 维」「支持向量机 (SVM)」「LightGBM」三个已完成 V1.0 完整三块推演的标杆节点。</div>
        ${previewSteps}
      </div>`;
    }

    // 第三块：边界与实验口径 (V1.0 四模块规范，区分算法/系统型与理论型)
    let paneBounds = '';
    if (we && we.block3) {
      const b3 = we.block3;
      const tMode = Boolean(b3.is_theory);
      const bnd = b3.boundary || {};
      const ctrlRows = (b3.control_table || []).map(r => `
        <tr>
          <td style="padding:5px 7px;border-top:1px solid #233554;font-weight:600;color:#fff;">${r[0]}</td>
          <td style="padding:5px 7px;border-top:1px solid #233554;color:#93c5fd;">${r[1]}</td>
          <td style="padding:5px 7px;border-top:1px solid #233554;color:#cbd5e1;">${r[2]}</td>
          <td style="padding:5px 7px;border-top:1px solid #233554;color:#fde6c4;">${r[3]}</td>
          <td style="padding:5px 7px;border-top:1px solid #233554;color:#d1fae5;">${r[4]}</td>
        </tr>
      `).join('');

      const pitHtml = (b3.pitfalls || []).map(pf => `
        <div style="margin-bottom:8px;padding:8px 10px;border-radius:6px;background:#191410;border:1px solid #6b4c23;">
          <div style="font-weight:700;color:#ffd099;margin-bottom:4px;">${pf.title}</div>
          <div style="font-size:12px;color:#fca5a5;margin-bottom:2px;"><strong>${tMode ? '失效条件 / 误用方式' : '错误操作'}：</strong>${pf.wrong}</div>
          <div style="font-size:12px;color:#fde6c4;margin-bottom:2px;"><strong>${tMode ? '理论后果 / 机制解释' : '具体后果'}：</strong>${pf.consequence}</div>
          <div style="font-size:12px;color:#8fe9c7;"><strong>${tMode ? '正确认知 / 应对方向' : '正确处理'}：</strong>${pf.fix}</div>
        </div>
      `).join('');

      const auditsHtml = (b3.evidence_audits || []).map(au => `
        <div class="kb-detail-card" style="border-left:3px solid #8fe9c7;">
          <div style="font-weight:700;color:#8fe9c7;margin-bottom:5px;">${au.title}</div>
          <div style="font-size:12px;color:#e2e8f0;margin-bottom:3px;">${au.dataset_task}</div>
          <div style="font-size:12px;color:#cbd5e1;margin-bottom:3px;">${au.baseline}</div>
          <div style="font-size:12px;color:#fff;margin-bottom:3px;">${au.result}</div>
          <div style="font-size:12px;color:#94a3b8;margin-bottom:3px;">${au.env}</div>
          <div style="font-size:12px;color:#ffd099;">${au.limitation}</div>
        </div>
      `).join('');

      const lits = (ent.literature || []).map(l =>
        l.source_url ? `<a href="${l.source_url}" target="_blank" rel="noopener noreferrer" class="source" style="display:block;margin-top:5px;font-size:12px;">来源：${l.title}${l.year ? ' (' + l.year + ')' : ''} ↗</a>` : ''
      ).join('');

      paneBounds = `
        <div class="kb-detail-card" style="margin-top:0;">
          <div style="font-size:12px;color:#82c4ff;font-weight:700;margin-bottom:6px;">${tMode ? '① 适用边界（定义对象 vs 定理前提）' : '① 适用场景与三层量化边界'}</div>
          <div style="font-size:12px;color:#e2e8f0;margin-bottom:4px;">${bnd.theory_scope || ''}</div>
          <div style="font-size:12px;color:#cbd5e1;margin-bottom:4px;">${bnd.engineering_rule || ''}</div>
          <div style="font-size:12px;color:#8fe9c7;">${bnd.measured_bound || ''}</div>
        </div>
        <div class="kb-detail-card">
          <div style="font-size:12px;color:#a9ccff;font-weight:700;margin-bottom:4px;">${tMode ? '② 关键理论边界影响因素' : '② 核心超参控制表（含适用变体）'}</div>
          ${b3.control_intro ? `<div style="font-size:11.8px;color:#94a3b8;margin-bottom:6px;">${b3.control_intro}</div>` : ''}
          <div style="overflow-x:auto;">
            <table style="width:100%;border-collapse:collapse;font-size:11.5px;text-align:left;">
              <thead>
                <tr style="background:#162846;color:#93c5fd;">
                  <th style="padding:5px 7px;">${tMode ? '理论因子' : '超参名称'}</th>
                  <th style="padding:5px 7px;">${tMode ? '数学角色' : '适用版本/变体'}</th>
                  <th style="padding:5px 7px;">控制对象</th>
                  <th style="padding:5px 7px;">${tMode ? '增大时的影响' : '调大效果与风险'}</th>
                  <th style="padding:5px 7px;">${tMode ? '减小时的影响' : '调小效果与风险'}</th>
                </tr>
              </thead>
              <tbody>${ctrlRows}</tbody>
            </table>
          </div>
        </div>
        <div class="kb-detail-card">
          <div style="font-size:12px;color:#ffd099;font-weight:700;margin-bottom:6px;">${tMode ? '③ 现实失效场景（前提失效 vs 上界过松）' : '③ 实战翻车坑（错误 → 后果 → 处理）'}</div>
          ${pitHtml}
        </div>
        <div>
          <div style="font-size:12px;color:#8fe9c7;font-weight:700;margin-bottom:6px;">${tMode ? '④ 理论与历史来源' : '④ 证据说明与引用'}</div>
          ${b3.show_structured_evidence ? renderStructuredEvidence(ent) : auditsHtml}
          <div style="margin-top:6px;">${lits}</div>
        </div>
      `;
    } else {
      const bms = (ent.benchmarks || []).map(b => `
        <div class="kb-detail-card" style="border-left:3px solid #8fe9c7;">
          <strong>${b.dataset_or_env}</strong> · <span style="color:#8fe9c7;">${b.reported_value}</span><br>
          <span style="color:#94a3b8;">对比基线：${b.baseline_value} ｜ 算力：${b.compute_budget || '原论文未报告'}</span>
          ${b.uncertainty_note ? `<div style="color:#94a3b8;font-size:11.5px;margin-top:3px;">口径说明：${b.uncertainty_note}</div>` : ''}
        </div>
      `).join('');
      const lits = (ent.literature || []).map(l =>
        l.source_url ? `<a href="${l.source_url}" target="_blank" rel="noopener noreferrer" class="source" style="display:block;margin-top:6px;font-size:12px;">原始文献：${l.title} (${l.year || ''}) ↗</a>` : ''
      ).join('');
      paneBounds = `${bms}${lits}` || `<p style="font-size:12.5px;color:#94a3b8;">暂无额外实验与边界记录。</p>`;
    }

    const linkedCh = findChapterForEntity(ent.id);
    const graphStories = (KB.graph_story_entries?.[ent.id] || []).map(key => storyEntryButton(key)).join('');
    const backToStoryBtn = (storyEntryButton(ent.id, '阅读技术史 ↗') + graphStories) || (linkedCh
      ? `<button type="button" class="kb-back-story-btn" onclick="window.kbJumpToStoryChapter('${linkedCh.id}')">历史长文位置：${(linkedCh.era || linkedCh.title).split('（')[0]} · 点击回到该章 ↗</button>`
      : '');
    const prereqBtns = (PREREQ_READS[ent.id] || []).map(p =>
      `<button type="button" class="kb-prereq-btn" onclick="window.kbFocusNodeInTree('${p.id}')">建议先读：${p.name} →</button>`
    ).join('');
    const backToStoryHtml = (backToStoryBtn || prereqBtns)
      ? `<div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px;">${backToStoryBtn}${prereqBtns}</div>`
      : '';
    return `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding-right:136px;">
        <span style="font-size:12px;color:#a9ccff;">[${ent.domain_code}] ${ent.domain_name} · ${ent.year || ''}</span>
        <span class="kb-status-badge ${(we && we.block2 && we.block3) ? (we.verified ? 'kb-status-full' : 'kb-status-ready') : 'kb-status-part'}">
          ${ent.maturity_stage === 'frontier_probe' ? '🔭 前沿观测（演进中）' : (we && we.block2 && we.block3) ? ((ent.literature && ent.literature.length) ? '◆ 档案完整 · 含来源' : '◆ 档案完整') : '○ 概览与维度已入库'}
        </span>
      </div>
      <h3 style="margin:4px 0 2px;font-size:18px;color:#fff;">${ent.name}</h3>
      ${backToStoryHtml}
      ${renderGraphNotes('technology', ent.id, KB.ent_ev_links || [])}
      <div class="kb-subtabs" role="tablist" aria-label="节点档案三维切换">
        <button type="button" role="tab" aria-selected="true" class="kb-subtab active" data-subtab="overview">概览与五维</button>
        <button type="button" role="tab" aria-selected="false" class="kb-subtab" data-subtab="math">原理与手算推演</button>
        <button type="button" role="tab" aria-selected="false" class="kb-subtab" data-subtab="bounds">边界与实验口径</button>
      </div>
      <div class="kb-subpane" role="tabpanel" data-subpane="overview">${paneOverview}</div>
      <div class="kb-subpane" role="tabpanel" data-subpane="math" hidden>${paneMath}</div>
      <div class="kb-subpane" role="tabpanel" data-subpane="bounds" hidden>${paneBounds}</div>
    `;
  }

  function mountGainSlider(container, idPrefix) {
    const sLam = document.getElementById(idPrefix + '-lam');
    const sGam = document.getElementById(idPrefix + '-gam');
    const out = document.getElementById(idPrefix + '-out');
    if (!sLam || !sGam || !out) return;
    const upd = () => {
      const lam = parseFloat(sLam.value), gam = parseFloat(sGam.value);
      document.getElementById(idPrefix + '-lam-v').textContent = lam.toFixed(1);
      document.getElementById(idPrefix + '-gam-v').textContent = gam.toFixed(1);
      const gain = 0.5 * (36 / (4 + lam) + 4 / (4 + lam) - 16 / (8 + lam)) - gam;
      const ok = gain > 0;
      out.innerHTML = `净分裂收益 Gain = <strong style="color:${ok ? '#8fe9c7' : '#ffb7d4'}">${gain.toFixed(3)}</strong> → ${ok ? '允许分裂 (Gain > 0)' : '触发预剪枝，停止分裂 (Gain ≤ 0)'}`;
    };
    sLam.addEventListener('input', upd);
    sGam.addEventListener('input', upd);
    upd();
  }

  function relationDemo(relation) {
    if (!relation?.interactive_json) return null;
    try {
      return JSON.parse(relation.interactive_json);
    } catch (error) {
      return null;
    }
  }

  function formatTransferBytes(bytes) {
    if (bytes < 1000) return `${bytes} B`;
    if (bytes < 1000000) return `${(bytes / 1000).toFixed(2)} kB`;
    return `${(bytes / 1000000).toFixed(2)} MB`;
  }

  function mountTransferDemo(container, demo) {
    if (!container || demo?.type !== 'data_transfer_sim') return;
    const { candidates, dim, element_bytes = 2, top_k = 100, id_bytes = 8 } = demo.vars;
    const text = escapeEvidenceText;
    container.innerHTML = `
      <section class="kb-transfer" aria-label="数据搬运教学演示">
        <div class="kb-transfer-kicker">教学推演</div>
        <h4>${text(demo.title)}</h4>
        <p class="kb-transfer-params">${candidates.toLocaleString('zh-CN')} 条候选 · 每个向量元素 ${element_bytes} 字节 · ${top_k} 个最终 ID · 每个 ID ${id_bytes} 字节</p>
        <div class="kb-transfer-modes" role="group" aria-label="执行方案">
          ${demo.scenarios.map((mode, index) =>
            `<button type="button" data-mode="${index}" aria-pressed="${index === 0}">${text(mode.name)}</button>`
          ).join('')}
        </div>
        <label class="kb-transfer-range">特征维度 <output data-dimension>${dim}</output>
          <input type="range" min="128" max="1024" step="128" value="${dim}">
        </label>
        <div class="kb-transfer-pipeline" aria-hidden="true">
          <span>匹配</span><b data-hop="match">→</b><span>打分</span><b data-hop="score">→</b><span>Top-K</span>
        </div>
        <p class="kb-transfer-status" data-mode-note></p>
        <div class="kb-transfer-metrics" aria-live="polite">
          <div><span>显存读写 · 示例中间向量</span><output data-bytes="memory"></output><div class="kb-transfer-bar"><i data-bar="memory"></i></div></div>
          <div><span>跨机传输 · 中间候选</span><output data-bytes="network"></output><div class="kb-transfer-bar"><i data-bar="network"></i></div></div>
          <div><span>最终候选 ID</span><output data-bytes="result"></output><div class="kb-transfer-bar"><i data-bar="result"></i></div></div>
        </div>
        <p class="kb-transfer-params">每份示例向量的大小 = 候选数 × 维度 × 元素字节数。写回显存再读出按两次搬运计算。橙色箭头表示跨主机，绿色表示本机执行。图中统计这一份向量及最终 ID。</p>
      </section>`;
    const buttons = [...container.querySelectorAll('[data-mode]')];
    const slider = container.querySelector('input[type=range]');
    const dimension = container.querySelector('[data-dimension]');
    const note = container.querySelector('[data-mode-note]');
    const match = container.querySelector('[data-hop="match"]');
    const score = container.querySelector('[data-hop="score"]');
    const outputs = [...container.querySelectorAll('[data-bytes]')];
    const bars = [...container.querySelectorAll('[data-bar]')];
    const maxBytes = 2 * candidates * Number(slider.max) * element_bytes;
    let modeIndex = 0;
    function update() {
      const mode = demo.scenarios[modeIndex];
      const width = Number(slider.value);
      const materialize = mode.materialize_vector ?? (modeIndex === 0);
      const acrossHosts = mode.send_candidates ?? (modeIndex < 2);
      const vectorBytes = candidates * width * element_bytes;
      const outputsBytes = [
        materialize ? 2 * vectorBytes : 0,
        acrossHosts ? vectorBytes : 0,
        top_k * id_bytes,
      ];
      dimension.value = width;
      note.textContent = mode.description ?? [mode.hbm, mode.network].filter(Boolean).join('；');
      match.classList.toggle('cross-host', acrossHosts);
      score.classList.toggle('cross-host', acrossHosts);
      buttons.forEach((button, index) => button.setAttribute('aria-pressed', String(index === modeIndex)));
      outputsBytes.forEach((value, index) => {
        outputs[index].value = formatTransferBytes(value);
        bars[index].style.width = value === 0 ? '0%' : `${(value / maxBytes * 100)}%`;
      });
    }
    slider.addEventListener('input', update);
    buttons.forEach(button => button.addEventListener('click', () => {
      modeIndex = Number(button.dataset.mode);
      update();
    }));
    update();
  }

  function mountSymbolWorkshop(container, { routing, planning }) {
    const text = escapeEvidenceText;
    container.innerHTML = `
      <section class="kb-transfer kb-symbol-workshop" aria-label="仓库推演">
        <div class="kb-transfer-kicker">教学推演 · 虚构仓库</div>
        <h4>找路线，还是补齐行动前提？</h4>
        <div class="kb-transfer-modes" role="group" aria-label="推演方式">
          <button type="button" data-exercise="route" aria-pressed="true">A* 找路线</button>
          <button type="button" data-exercise="plan" aria-pressed="false">STRIPS 试动作</button>
        </div>
        <div data-exercise-panel="route">
          <p class="kb-transfer-params">两条路线均可通行 · ${routing.edges.map(([from,to,cost]) => `${text(from)}→${text(to)} ${cost}`).join('，')}</p>
          <label><input type="checkbox" data-heuristic checked> 使用余程估计 h（关闭时 h = 0）</label>
          <div class="kb-transfer-modes">
            <button type="button" data-route-next>展开下一节点</button>
            <button type="button" data-route-reset>重置路径</button>
          </div>
          <table class="kb-symbol-table">
            <thead><tr><th>等待扩展</th><th>已花代价 g</th><th>剩余估计 h</th><th>合计 f</th></tr></thead>
            <tbody data-route-frontier></tbody>
          </table>
          <p data-route-trail class="kb-transfer-params"></p>
          <p data-route-status class="kb-transfer-status" aria-live="polite"></p>
        </div>
        <div data-exercise-panel="plan" hidden>
          <p class="kb-transfer-params">目标 · ${text(planning.goal)}。试着先交付，再检查缺少哪些条件。</p>
          <label><input type="checkbox" data-key checked> 初始持有钥匙（切换时重置状态）</label>
          <div class="kb-transfer-modes">
            ${planning.actions.map((action, i) => `<button type="button" data-action="${i}">${text(action.name)}</button>`).join('')}
            <button type="button" data-plan-reset>重置世界</button>
          </div>
          <div class="kb-symbol-facts" data-plan-facts></div>
          <p data-plan-change class="kb-transfer-params"></p>
          <p data-plan-status class="kb-transfer-status" aria-live="polite"></p>
        </div>
      </section>`;
    const find = selector => container.querySelector(selector);
    for (const button of container.querySelectorAll('[data-exercise]')) {
      button.addEventListener('click', () => {
        for (const panel of container.querySelectorAll('[data-exercise-panel]')) {
          panel.hidden = panel.dataset.exercisePanel !== button.dataset.exercise;
        }
        for (const mode of container.querySelectorAll('[data-exercise]')) {
          mode.setAttribute('aria-pressed', String(mode === button));
        }
      });
    }

    const routeNext = find('[data-route-next]');
    const useHeuristic = find('[data-heuristic]');
    const routeStatus = find('[data-route-status]');
    const heuristic = node => useHeuristic.checked ? routing.heuristic[node] : 0;
    const rank = candidate => candidate.cost + heuristic(candidate.node);
    let frontier;
    let expanded;
    let bestCosts;
    function showFrontier() {
      frontier.sort((a,b) => rank(a) - rank(b));
      find('[data-route-frontier]').innerHTML = frontier.map(({node,cost}, index) =>
        `<tr${index === 0 ? ' class="kb-next-candidate"' : ''}><td>${text(node)}</td><td>${cost}</td><td>${heuristic(node)}</td><td>${cost+heuristic(node)}</td></tr>`
      ).join('');
      find('[data-route-trail]').textContent = `已展开 ${expanded.length} 个节点 · ${expanded.join(' → ') || '尚未展开'}`;
    }
    function resetRoute() {
      frontier = [{node:routing.start,cost:0,path:[routing.start]}];
      expanded = [];
      bestCosts = new Map([[routing.start,0]]);
      routeNext.disabled = false;
      routeStatus.textContent = '先比较候选的 f 值，再展开第一个节点。';
      showFrontier();
    }
    routeNext.addEventListener('click', () => {
      const current = frontier.shift();
      expanded.push(current.node);
      if (current.node === routing.goal) {
        routeStatus.textContent = `抵达交付区 · ${current.path.join(' → ')} · 总代价 ${current.cost}`;
        routeNext.disabled = true;
      } else {
        const updates = [];
        for (const [from, node, edgeCost] of routing.edges) {
          if (from !== current.node) continue;
          const cost = current.cost + edgeCost;
          if (cost < (bestCosts.get(node) ?? Infinity)) {
            bestCosts.set(node,cost);
            frontier = frontier.filter(item => item.node !== node);
            frontier.push({node,cost,path:[...current.path,node]});
            updates.push(node);
          }
        }
        routeStatus.textContent = updates.length
          ? `展开${current.node}，更新候选：${updates.join('、')}。`
          : `展开${current.node}，没有更低代价的候选。`;
        if (!frontier.length) {
          routeStatus.textContent = '候选已搜完，交付区无法到达。';
          routeNext.disabled = true;
        }
      }
      showFrontier();
    });
    find('[data-route-reset]').addEventListener('click',resetRoute);
    useHeuristic.addEventListener('change',resetRoute);
    resetRoute();

    const haveKey = find('[data-key]');
    const planStatus = find('[data-plan-status]');
    const planChange = find('[data-plan-change]');
    let facts;
    function showFacts() {
      find('[data-plan-facts]').innerHTML = [...facts].map(fact => `<span>${text(fact)}</span>`).join('');
    }
    function resetPlan() {
      facts = new Set(planning.initial);
      if (!haveKey.checked) facts.delete('持有钥匙');
      planChange.textContent = '当前状态还没有发生动作。';
      planStatus.textContent = '请选择要尝试的动作。';
      showFacts();
    }
    for (const button of container.querySelectorAll('[data-action]')) {
      button.addEventListener('click', () => {
        const action = planning.actions[Number(button.dataset.action)];
        const missing = action.pre.filter(fact => !facts.has(fact));
        if (missing.length) {
          planChange.textContent = '本步没有改变状态。';
          planStatus.textContent = `无法执行${action.name} · 缺少 ${missing.join('、')}`;
          return;
        }
        for (const fact of action.remove) facts.delete(fact);
        for (const fact of action.add) facts.add(fact);
        planChange.textContent = `增加 ${action.add.join('、')}。删除 ${action.remove.join('、')}。`;
        planStatus.textContent = facts.has(planning.goal) ? '目标达成 · 箱子已送达。' : `已执行${action.name}。`;
        showFacts();
      });
    }
    find('[data-plan-reset]').addEventListener('click',resetPlan);
    haveKey.addEventListener('change',resetPlan);
    resetPlan();
  }

  function renderRelationDetail(rel) {
    const demo = relationDemo(rel);
    const hasSlider = demo?.type === 'split_gain_slider';

    const label = REL_LABELS[rel.relation_type] || rel.relation_type;
    showDetailPanel(`
      <div style="font-size:12px;color:#ffd099;">演化连线档案 · ${label}</div>
      <h3 style="margin:4px 0 8px;font-size:18px;color:#fff;">${rel.edge_title || (rel.source_name + ' → ' + rel.target_name)}</h3>
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px;font-size:12px;">
        <span style="padding:3px 8px;border-radius:5px;background:#172844;color:#fff;">${rel.source_name} (${rel.source_year || ''})</span>
        <span style="color:#82c4ff;">— ${label} →</span>
        <span style="padding:3px 8px;border-radius:5px;background:#1e3a66;color:#ffdfae;">${rel.target_name} (${rel.target_year || ''})</span>
      </div>
      <p style="font-size:13px;color:#a9ccff;margin:0 0 8px;"><strong>核心跃迁：</strong>${rel.problem_transition || '查看两端技术实体了解详情'}</p>
      <p style="font-size:13px;line-height:1.65;margin:0 0 10px;">${rel.narrative_md || ''}</p>
      ${storyEntryButton(rel.id, '读长文：为什么要同机部署 ↗')}
      ${renderGraphNotes('relation', rel.id, KB.rel_ev_links || [])}
      ${demo?.type === 'data_transfer_sim' ? '<div data-transfer-edge></div>' : ''}
      ${hasSlider ? `
        <div class="kb-lab-box" style="margin-top:10px;">
          <div style="font-size:13px;font-weight:700;color:#8fe9c7;margin-bottom:6px;">交互推演：调节 XGBoost 正则项观察分裂决策</div>
          <div style="display:flex;gap:14px;flex-wrap:wrap;font-size:12px;">
            <label>L2 正则 λ = <strong id="kb-edge-lam-v" style="color:#8fe9c7;">1.0</strong><br>
              <input id="kb-edge-lam" type="range" min="0" max="10" step="0.5" value="1" style="width:140px;">
            </label>
            <label>剪枝阈值 γ = <strong id="kb-edge-gam-v" style="color:#8fe9c7;">2.0</strong><br>
              <input id="kb-edge-gam" type="range" min="0" max="6" step="0.5" value="2" style="width:140px;">
            </label>
          </div>
          <div id="kb-edge-out" style="margin-top:8px;padding:7px 9px;background:#071217;border-radius:6px;font-family:ui-monospace,monospace;font-size:12px;"></div>
        </div>
      ` : ''}
    `);
    const panel = document.getElementById('kb-pv-detail');
    if (hasSlider) mountGainSlider(panel, 'kb-edge');
    if (demo?.type === 'data_transfer_sim') mountTransferDemo(panel.querySelector('[data-transfer-edge]'), demo);
  }

  // 构建 L2 泳道式横向技术树
  function renderL2HorizontalTree(treeEl, pDomains, pEntities, pRelations, entityIdSet) {
    treeEl.innerHTML = '<h3>内部横向技术树（点击节点或连线查看详尽档案）</h3>';
    if (!pEntities.length) {
      treeEl.innerHTML += '<p style="color:#94a3b8;font-size:13px;margin-top:8px;">该行星后台目录已就绪，等待灌入第一批细分技术实体数据。</p>';
      return;
    }

    // 找出有实体的二级目录作为泳道
    const l2All = pDomains.filter(d => d.level === 2);
    const l2WithEntities = [];
    const l2Empty = [];
    l2All.forEach(l2 => {
      const childCodes = pDomains.filter(d => d.parent_code === l2.code).map(d => d.code);
      const validCodes = new Set([l2.code, ...childCodes]);
      const ents = pEntities.filter(e => validCodes.has(e.domain_code));
      if (ents.length) l2WithEntities.push({ l2, ents });
      else l2Empty.push(l2);
    });

    // 年份排布（按唯一年份等距展开，确保不重叠且时间顺序清晰）
    const undated = '年代待补';
    const uniqueYears = Array.from(new Set(pEntities.map(e => e.year).filter(y => y != null))).sort((a, b) => a - b);
    if (pEntities.some(e => e.year == null)) uniqueYears.push(undated);
    const colWidth = 225;
    const leftPad = 120;
    const stageWidth = Math.max(700, leftPad + uniqueYears.length * colWidth + 60);

    // 计算泳道高度（同泳道同年有多个分支时上下错开）
    const laneLayouts = [];
    let curTop = 36;
    l2WithEntities.forEach(({ l2, ents }) => {
      const byYear = {};
      ents.forEach(e => {
        const y = e.year ?? undated;
        byYear[y] = byYear[y] || [];
        byYear[y].push(e);
      });
      const maxStack = Math.max(1, ...Object.values(byYear).map(arr => arr.length));
      const laneH = Math.max(118, maxStack * 86 + 34);
      laneLayouts.push({ l2, byYear, top: curTop, height: laneH });
      curTop += laneH;
    });
    const stageHeight = curTop + 14;

    const scrollBox = document.createElement('div');
    scrollBox.className = 'kb-tree-scroll';
    const stage = document.createElement('div');
    stage.className = 'kb-tree-stage';
    stage.style.width = stageWidth + 'px';
    stage.style.height = stageHeight + 'px';

    // 年份竖向参考线
    const yearX = {};
    uniqueYears.forEach((y, idx) => {
      const x = leftPad + idx * colWidth + 70;
      yearX[y] = x;
      const tick = document.createElement('div');
      tick.className = 'kb-year-tick';
      tick.style.left = x + 'px';
      tick.innerHTML = `<span>${y}</span>`;
      stage.appendChild(tick);
    });

    // 泳道背景与节点坐标计算
    const posMap = {};
    laneLayouts.forEach(lane => {
      const band = document.createElement('div');
      band.className = 'kb-lane-band';
      band.style.top = lane.top + 'px';
      band.style.height = lane.height + 'px';
      band.innerHTML = `<div class="kb-lane-label">${lane.l2.code} ${lane.l2.name}</div>`;
      stage.appendChild(band);

      Object.entries(lane.byYear).forEach(([yr, ents]) => {
        const x = yearX[yr];
        const count = ents.length;
        ents.forEach((ent, idx) => {
          const step = lane.height / (count + 1);
          const y = lane.top + step * (idx + 1) + (count === 1 ? 8 : 4);
          posMap[ent.id] = { x, y };
        });
      });
    });

    // 绘制 SVG 连线
    const svgNS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('class', 'kb-tree-svg');
    svg.setAttribute('viewBox', `0 0 ${stageWidth} ${stageHeight}`);

    pRelations.forEach(rel => {
      const a = posMap[rel.source_id];
      const b = posMap[rel.target_id];
      if (!a || !b) return;
      const isSameX = Math.abs(a.x - b.x) < 10;
      let d = '';
      if (isSameX) {
        const midX = a.x + 42;
        d = `M ${a.x} ${a.y} Q ${midX} ${(a.y + b.y) / 2} ${b.x} ${b.y}`;
      } else {
        const dir = b.x >= a.x ? 1 : -1;
        const x1 = a.x + dir * 77;
        const x2 = b.x - dir * 77;
        const mx = (x1 + x2) / 2;
        d = `M ${x1} ${a.y} C ${mx} ${a.y}, ${mx} ${b.y}, ${x2} ${b.y}`;
      }
      const isContrast = rel.relation_type === 'contrasts_with';
      const isDashed = rel.relation_type === 'competes_with' || rel.relation_type === 'depends_on' || isContrast;
      const strokeColor = isContrast ? '#d8b4fe' : rel.relation_type === 'competes_with' ? '#ffd099' : isDashed ? '#9ec1f4' : '#82c4ff';

      const g = document.createElementNS(svgNS, 'g');
      g.setAttribute('class', 'kb-l2-edge-g');
      g.dataset.relId = rel.id;
      const vis = document.createElementNS(svgNS, 'path');
      vis.setAttribute('d', d);
      vis.setAttribute('class', 'kb-l2-edge-vis');
      vis.setAttribute('stroke', strokeColor);
      if (isDashed) vis.setAttribute('stroke-dasharray', '5 4');

      const hit = document.createElementNS(svgNS, 'path');
      hit.setAttribute('d', d);
      hit.setAttribute('class', 'kb-l2-edge-hit');

      const edgeLabel = `${rel.source_name} 到 ${rel.target_name}（${REL_LABELS[rel.relation_type] || rel.relation_type}）`;
      g.setAttribute('tabindex', '0');
      g.setAttribute('role', 'button');
      g.setAttribute('aria-label', '演化连线：' + edgeLabel);
      const titleEl = document.createElementNS(svgNS, 'title');
      titleEl.textContent = edgeLabel;
      g.appendChild(titleEl);
      g.appendChild(vis);
      g.appendChild(hit);
      const activateEdge = () => {
        stage.querySelectorAll('.kb-l2-node').forEach(n => n.classList.remove('active'));
        svg.querySelectorAll('.kb-l2-edge-g').forEach(eg => eg.classList.remove('active'));
        treeEl.querySelectorAll('.kb-rel-chip').forEach(ch => ch.classList.toggle('active', ch.dataset.relId === rel.id));
        g.classList.add('active');
        renderRelationDetail(rel);
      };
      g.addEventListener('click', activateEdge);
      g.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          activateEdge();
        }
      });
      svg.appendChild(g);
    });
    stage.appendChild(svg);

    // 绘制节点卡片
    pEntities.forEach(ent => {
      const pos = posMap[ent.id];
      if (!pos) return;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'kb-l2-node';
      btn.dataset.entId = ent.id;
      btn.style.left = pos.x + 'px';
      btn.style.top = pos.y + 'px';
      const isFullV1 = Boolean(ent.worked_example && ent.worked_example.block2 && ent.worked_example.block3);
      const isVerified = Boolean(isFullV1 && ent.worked_example.verified);
      btn.innerHTML = `
        <div class="kb-l2-node-year">
          <span>${ent.year || ''}</span>
          <span style="color:${isVerified ? '#8fe9c7' : isFullV1 ? '#93c5fd' : '#94a3b8'};">${ent.is_placeholder ? '待补' : ent.maturity_stage === 'frontier_probe' ? '🔭 前沿观测' : isVerified ? ((ent.literature && ent.literature.length) ? '★ 原论文实测' : '◆ 工程/教学测算') : isFullV1 ? '◐ 内容齐全' : '○ 概览'}</span>
        </div>
        <div class="kb-l2-node-name">${ent.name}</div>
        <div class="kb-l2-node-sub">${formatBold(ent.core_mechanism || '')}</div>
      `;
      btn.addEventListener('click', () => selectDetailEntity(ent.id));
      stage.appendChild(btn);
    });

    scrollBox.appendChild(stage);
    treeEl.appendChild(scrollBox);

    // 图例 + 待填充空目录收纳条
    const legend = document.createElement('div');
    legend.className = 'kb-tree-legend';
    legend.innerHTML = `
      <span><i class="kb-legend-line" style="border-top:2px solid #82c4ff;"></i>演进与改进</span>
      <span><i class="kb-legend-line" style="border-top:2px dashed #ffd099;"></i>同代竞争路线</span>
      <span><i class="kb-legend-line" style="border-top:2px dashed #d8b4fe;"></i>框架／路线对照</span>
      <span><i class="kb-legend-line" style="border-top:2px dashed #9ec1f4;"></i>理论与前置依赖</span>
    `;
    treeEl.appendChild(legend);
    if (pRelations.length) {
      const relBar = document.createElement('div');
      relBar.className = 'kb-rel-bar';
      relBar.innerHTML = `<div style="font-size:11.5px;color:#9fb4d6;margin-bottom:5px;">演化与对照连线列表（可直接点击或按 Tab 键访问全部 ${pRelations.length} 条关系档案）：</div>`;
      pRelations.forEach(rel => {
        const rb = document.createElement('button');
        rb.type = 'button';
        rb.className = 'kb-rel-chip';
        rb.dataset.relId = rel.id;
        rb.textContent = `${rel.source_name} → ${rel.target_name}`;
        rb.addEventListener('click', () => {
          stage.querySelectorAll('.kb-l2-node').forEach(n => n.classList.remove('active'));
          svg.querySelectorAll('.kb-l2-edge-g').forEach(eg => eg.classList.toggle('active', eg.dataset.relId === rel.id));
          relBar.querySelectorAll('.kb-rel-chip').forEach(ch => ch.classList.toggle('active', ch.dataset.relId === rel.id));
          renderRelationDetail(rel);
        });
        relBar.appendChild(rb);
      });
      treeEl.appendChild(relBar);
    }

    const crossRelations = KB.relations.filter(r =>
      r.is_tech_tree_edge &&
      ((entityIdSet.has(r.source_id) && !entityIdSet.has(r.target_id)) ||
       (!entityIdSet.has(r.source_id) && entityIdSet.has(r.target_id)))
    );
    if (crossRelations.length) {
      const cBar = document.createElement('div');
      cBar.className = 'kb-rel-bar';
      cBar.style.marginTop = '8px';
      cBar.innerHTML = `<div style="font-size:11.5px;color:#c4b5fd;margin-bottom:5px;">跨行星演化联动（点击查看关系档案与跳转目标行星）：</div>`;
      crossRelations.forEach(rel => {
        const rb = document.createElement('button');
        rb.type = 'button';
        rb.className = 'kb-rel-chip';
        rb.style.borderColor = '#818cf8';
        rb.id = 'kb-cross-' + rel.id;
        rb.textContent = `↗ ${rel.source_name} → ${rel.target_name}`;
        rb.addEventListener('click', () => {
          renderRelationDetail(rel);
          const otherId = entityIdSet.has(rel.source_id) ? rel.target_id : rel.source_id;
          const otherEnt = KB.entities.find(e => e.id === otherId);
          const dEl = document.getElementById('kb-pv-detail');
          if (otherEnt && dEl) {
            const jBtn = document.createElement('button');
            jBtn.type = 'button';
            jBtn.className = 'kb-hero-btn-secondary';
            jBtn.style.cssText = 'margin-top:10px;border-color:#818cf8;color:#e0e7ff;';
            jBtn.textContent = `前往「${otherEnt.name}」所属行星并定位节点 ↗`;
            jBtn.addEventListener('click', () => window.kbOpenCrossPlanetNode(otherEnt.planet_id, otherEnt.id, null, rel.id));
            dEl.appendChild(jBtn);
          }
        });
        cBar.appendChild(rb);
      });
      treeEl.appendChild(cBar);
    }

    if (l2Empty.length) {
      const emptyBox = document.createElement('div');
      emptyBox.className = 'kb-empty-dirs';
      emptyBox.innerHTML = `待补充技术节点的 v0.2 目录：${l2Empty.map(d => `<span class="kb-code" style="margin-right:4px;">${d.code} ${d.name}</span>`).join('')}`;
      treeEl.appendChild(emptyBox);
    }
  }

  let activePlanetObj = null;
  function openPlanetView(planetId, displayTitle, triggerEl) {
    const planet = KB.planets.find(p => p.id === planetId) || { id: planetId, name: displayTitle, subtitle: '', summary: '' };
    activePlanetObj = planet;
    if (triggerEl || document.getElementById('kb-planet-view').hidden) {
      lastPlanetTriggerEl = triggerEl || document.activeElement;
    }
    activePlanetStoryCache = null;
    if (planet.story_json) {
      try { activePlanetStoryCache = JSON.parse(planet.story_json); } catch (e) {}
    }
    const pDomains = KB.domains.filter(d => d.primary_planet_id === planetId);
    const pEntities = KB.entities.filter(e => e.planet_id === planetId);
    const entityIdSet = new Set(pEntities.map(e => e.id));
    const pRelations = KB.relations.filter(r => entityIdSet.has(r.source_id) && entityIdSet.has(r.target_id));

    document.getElementById('kb-pv-crumb').textContent = `行星详情 · ${planet.name}`;
    const l1Codes = pDomains.filter(d => d.level === 1).map(d => d.code + ' ' + d.name).join(' / ');
    const guide = activePlanetStoryCache && activePlanetStoryCache.guide;
    const hasStory = Boolean(activePlanetStoryCache && activePlanetStoryCache.chapters && activePlanetStoryCache.chapters.length);
    document.getElementById('kb-pv-hero').innerHTML = `
      <div class="kb-pv-meta">对应后台目录：${l1Codes || '暂未映射'} ｜ 已入库技术实体：${pEntities.length} 条（内容齐全 ${pEntities.filter(e => e.worked_example && e.worked_example.block2 && e.worked_example.block3).length} 条 · 原论文实测 ${pEntities.filter(e => e.literature && e.literature.length).length} 条 · 工程/教学案例 ${pEntities.filter(e => !(e.literature && e.literature.length)).length} 条）｜ 内部演化连线：${pRelations.length} 条</div>
      <h2>${planet.name}</h2>
      <p style="margin:0;color:#b4c1d9;font-size:14px;">${planet.summary || planet.subtitle || ''}</p>
      ${guide ? `
        <div class="kb-hero-guide">
          <div><strong style="color:#82c4ff;">核心问题：</strong>${guide.problem}</div>
          <div><strong style="color:#8fe9c7;">主要路线：</strong>${guide.routes}</div>
          <div><strong style="color:#ffdfae;">阅读建议：</strong>${guide.start_hint}</div>
        </div>
      ` : ''}
      ${pEntities.length ? `
        <div class="kb-hero-actions">
          ${hasStory ? `<button type="button" id="kb-hero-go-story" class="kb-hero-btn-primary">按历史读懂这个领域（进入长文与实验室） →</button>` : ''}
          <button type="button" id="kb-hero-go-map" class="kb-hero-btn-secondary">查找具体技术（浏览横向技术树） ↓</button>
          ${planetId === 'p4_language_llm' ? `<button type="button" id="kb-hero-cross-transformer" class="kb-hero-btn-secondary" style="border-color:#c4b5fd;color:#ddd6fe;" onclick="window.kbOpenCrossPlanetNode('p3_dl_arch', 'arch_transformer_2017');">查看共用 Transformer 架构原理档案 ↗</button>` : ''}
          ${(window._kbCrossReturnCtx && window._kbCrossReturnCtx.planetId !== planetId) ? `<button type="button" id="kb-cross-return-btn" class="kb-hero-btn-primary" style="background:#312e81;border:1px solid #818cf8;color:#e0e7ff;" onclick="window.kbReturnFromCrossPlanet();">← 返回「${window._kbCrossReturnCtx.planetName}」${window._kbCrossReturnCtx.chapterId ? '对应章节' : ''}</button>` : ''}
        </div>
      ` : ''}
    `;
    const goStoryBtn = document.getElementById('kb-hero-go-story');
    if (goStoryBtn) goStoryBtn.addEventListener('click', () => {
      switchTab('story');
      const sEl = document.getElementById('kb-pv-content-story');
      if (sEl) sEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    const goMapBtn = document.getElementById('kb-hero-go-map');
    if (goMapBtn) goMapBtn.addEventListener('click', () => {
      switchTab('map');
      const mEl = document.getElementById('kb-pv-tree');
      if (mEl) mEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });

    // 渲染 L2 横向技术树
    const treeEl = document.getElementById('kb-pv-tree');
    renderL2HorizontalTree(treeEl, pDomains, pEntities, pRelations, entityIdSet);

    // 初始保持全宽树图，点击具体词条或连线后再弹出右侧档案
    closeDetailPanel();
    const radarRow = document.getElementById('kb-pv-radar-row');
    const radarBtn = document.getElementById('kb-toggle-radar');
    if (radarRow && radarBtn) {
      radarRow.hidden = true;
      radarBtn.textContent = '展开本行星五维分布与遗留瓶颈汇总';
    }

    // 渲染 Tab 2：连贯技术史长文与嵌入式交互实验室 (V1.0 规范)
    const storyEl = document.getElementById('kb-pv-content-story');
    const planetStory = activePlanetStoryCache;

    if (planetStory && planetStory.chapters) {
      const chaptersHtml = planetStory.chapters.map((ch) => {
        const paras = (ch.paragraphs || []).map((p, index) => renderStoryParagraph(ch, p, index)).join('');
        const mathHtml = ch.math_key && MATH_BLOCKS[ch.math_key] ? MATH_BLOCKS[ch.math_key] : '';

        // 章末双句收束卡片：这一阶段真正改变了什么 + 还留下什么关键问题没解决
        const turnCardHtml = (ch.turn_changed || ch.turn_unsolved) ? `
          <div style="margin:14px 0;padding:11px 14px;border-left:3px solid #ffcf99;background:#142038;border-radius:0 8px 8px 0;font-size:12.8px;line-height:1.65;">
            ${ch.turn_changed ? `<div style="color:#8fe9c7;margin-bottom:4px;"><strong>● ${ch.turn_changed.split('：')[0]}：</strong><span style="color:#e2e8f0;">${ch.turn_changed.split('：').slice(1).join('：')}</span></div>` : ''}
            ${ch.turn_unsolved ? `<div style="color:#ffd099;"><strong>● ${ch.turn_unsolved.split('：')[0]}：</strong><span style="color:#e2e8f0;">${ch.turn_unsolved.split('：').slice(1).join('：')}</span></div>` : ''}
          </div>
        ` : '';

        // 历史事实与教学对照审计条 + 本章直接原始文献链接
        const refsLinks = (ch.refs || []).map(r =>
          `<a href="${r.url}" target="_blank" rel="noopener noreferrer" style="display:inline-block;margin-right:12px;color:#82c4ff;font-size:11.5px;">${r.title} ↗</a>`
        ).join('');
        const auditHtml = (ch.audit_note || refsLinks) ? `
          <div style="margin:8px 0;padding:8px 11px;border-radius:6px;background:#0b1528;border:1px solid #243656;font-size:11.8px;color:#94a3b8;">
            ${ch.audit_note ? `<div>${ch.audit_note}</div>` : ''}
            ${refsLinks ? `<div style="margin-top:4px;padding-top:4px;border-top:1px solid #1e2d4a;"><strong style="color:#cbd5e1;margin-right:6px;">本章核查文献直链：</strong>${refsLinks}</div>` : ''}
          </div>
        ` : '';

        // 双向导航：本章关联技术树节点直达入口（含跨行星节点）
        const jumpBtns = (ch.linked_nodes || []).map(n =>
          `<button type="button" class="kb-jump-node-btn" onclick="window.kbJumpToNodeFromStory('${n.id}')">深入节点档案：${n.name} →</button>`
        ).join('');
        const crossBtns = (ch.cross_planet_links || []).map(cn =>
          `<button type="button" class="kb-jump-node-btn" style="border-color:#c4b5fd;color:#ddd6fe;" onclick="window.kbOpenCrossPlanetNode('${cn.planet_id}', '${cn.id}', '${ch.id}')">跨星档案：${cn.name} ↗</button>`
        ).join('');
        const jumpBarHtml = (jumpBtns || crossBtns) ? `
          <div style="margin-top:10px;padding-top:8px;border-top:1px dashed #263859;">
            <span style="font-size:11.5px;color:#94a3b8;margin-right:6px;">本章核心节点直达（点击切回技术树并打开三块详情）：</span>
            ${jumpBtns}${crossBtns}
          </div>
        ` : '';

        // 交互实验室（遵守四项规范：单一问题、图形数字决策同步、标明简化条件、规律总结 + 重置按钮）
        let labHtml = '';
        if (ch.lab_type === 'cart_gini_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">交互实验一：移动切分阈值，怎样让左右子节点的类别更“纯”？</strong></div>
                <button type="button" id="kb-gini-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">6 位贷款申请人的月收入与结果分别为：[4k 拒]、[6k 拒]、[8k 批]、[9k 拒]、[11k 批]、[14k 批]（初始混杂基尼不纯度 = 0.500）。拖动下方收入切分点，观察左右两组的混杂程度如何变化：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                候选切分阈值：月收入 ≥ <strong id="kb-gini-th-v" style="color:#82c4ff;">8</strong>k 归入右子节点
                <input id="kb-gini-th" type="range" min="5" max="13" step="1" value="8" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-gini-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="margin-top:8px;font-size:12px;color:#93c5fd;"><strong>观察规律：</strong>当切分点恰好把大部分同类样本归到同一侧（如 8k 或 10k）时，加权基尼不纯度降到最低（0.250），这就是 CART 贪心选择分裂点的依据。</div>
              <div style="font-size:11px;color:#64748b;margin-top:3px;">说明：本实验为固定 6 个一维样本的单步切分教学模拟，单步基尼切分计算与剪枝准则见「CART 决策树」节点第二块。</div>
            </div>
          `;
        } else if (ch.lab_type === 'xgb_prune_sim') {
          labHtml = `
            <div class="kb-lab-box">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#8fe9c7;">交互实验二：增加切分复杂度成本 γ，会怎样阻止一棵树过度生长？</strong></div>
                <button type="button" id="kb-prune-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">假设某个候选分裂在扣除其他固定项后，可带来 <strong>3.2 单位</strong> 的基础结构误差下降收益。拖动滑块调整每次新增叶子需要支付的复杂度惩罚代价 <strong>γ</strong>，观察树节点是否还愿意继续分裂：</p>
              <div class="kb-prune-grid">
                <div>
                  <label style="font-size:12.5px;display:block;">
                    复杂度惩罚代价 γ = <strong id="kb-prune-gam-v" style="color:#8fe9c7;">1.0</strong>
                    <div style="display:flex;align-items:center;gap:6px;margin-top:4px;font-size:11px;color:#94a3b8;">
                      <span>低惩罚(0)</span>
                      <input id="kb-prune-gam" type="range" min="0" max="5" step="0.2" value="1.0" style="flex:1;">
                      <span>高惩罚(5)</span>
                    </div>
                  </label>
                  <div id="kb-prune-out" aria-live="polite" style="margin-top:10px;padding:8px 10px;background:#071217;border-radius:6px;font-family:ui-monospace,monospace;font-size:12.5px;"></div>
                </div>
                <div style="background:#071217;border-radius:8px;padding:8px;text-align:center;">
                  <svg id="kb-prune-svg" viewBox="0 0 220 96" style="max-width:220px;height:auto;margin:0 auto;display:block;"></svg>
                </div>
              </div>
              <div style="margin-top:8px;font-size:12px;color:#8fe9c7;"><strong>观察规律：</strong>当复杂度代价 γ 达到或超过 3.2 时，分裂带来的误差下降已经抵不上新长出叶子的复杂度成本（净收益 ≤ 0），系统立即翻转决策、停止分裂。</div>
              <div style="font-size:11px;color:#64748b;margin-top:3px;">说明：本实验为固定基础结构增益（3.2）的单变量教学模拟；完整二阶泰勒分裂增益公式见「XGBoost」节点第二块。</div>
            </div>
          `;
        } else if (ch.lab_type === 'astar_h_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">交互实验一：调整启发估计权重 w，观察搜索范围与最短路保障如何权衡？</strong></div>
                <button type="button" id="kb-astar-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">在 6×5 障碍与高代价泥沼网格上实时运行加权 A* <strong>f(n) = g(n) + w·h(n)</strong>（其中 h(n) 为曼哈顿距离，真实最短路代价为 9）。拖动权重 <strong>w</strong>，实时观察扩展节点与路径变化：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                启发估计权重 w = <strong id="kb-astar-w-v" style="color:#82c4ff;">1.0</strong>
                <input id="kb-astar-w" type="range" min="0" max="2.5" step="0.5" value="1.0" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
                <div id="kb-astar-out" aria-live="polite" style="flex:1;min-width:240px;padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
                <div style="flex:0 0 auto;background:#071122;border-radius:6px;padding:6px 8px;">
                  <svg id="kb-astar-svg" viewBox="0 0 216 180" style="width:216px;height:auto;display:block;" aria-label="6x5 加权 A* 实时搜索网格图"></svg>
                </div>
              </div>
              <div style="margin-top:8px;font-size:12px;color:#93c5fd;"><strong>观察规律：</strong>w=0 退化为盲目 Dijkstra（保证最短但扩节点最多）；w=1.0 时在保证不高于真实剩余代价（可采纳）下大幅缩减搜索范围；w &gt; 1.0 后虽然更快直奔终点，但可能错过更短绕行路径。</div>
              <div style="font-size:11px;color:#64748b;margin-top:3px;">说明：本实验为固定拓扑障碍网格的单参数教学模拟，可采纳性证明与具体手算步骤见「A* 启发式搜索」节点第二块。</div>
            </div>
          `;
        } else if (ch.lab_type === 'dl_grad_flow_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">交互实验一：调节网络深度 L 与分支导数 F'，实时对比普通串联 vs 残差支路梯度幅值倍率！</strong></div>
                <button type="button" id="kb-dl-grad-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <div style="display:flex;gap:18px;flex-wrap:wrap;margin-bottom:6px;">
                <label style="font-size:12.5px;">网络深度 L = <strong id="kb-dl-l-v" style="color:#82c4ff;">10</strong> 层
                  <input id="kb-dl-l" type="range" min="2" max="24" step="2" value="10" style="width:160px;vertical-align:middle;margin-left:6px;">
                </label>
                <label style="font-size:12.5px;">单层分支导数 F' = <strong id="kb-dl-fp-v" style="color:#ffcf99;">-0.25</strong>
                  <input id="kb-dl-fp" type="range" min="-0.5" max="0.2" step="0.05" value="-0.25" style="width:160px;vertical-align:middle;margin-left:6px;">
                </label>
              </div>
              <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
                <div id="kb-dl-grad-out" aria-live="polite" style="flex:1;min-width:240px;padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
                <div style="flex:0 0 auto;background:#071122;border-radius:6px;padding:6px 8px;">
                  <svg id="kb-dl-grad-svg" viewBox="0 0 220 112" style="width:220px;height:auto;display:block;" aria-label="随深度变化的梯度留存对比曲线"></svg>
                </div>
              </div>
              <div style="margin-top:8px;font-size:12px;color:#93c5fd;"><strong>观察规律：</strong>普通串联网络的梯度随深度 L 按 |F'|ᴸ 指数归零；而残差跳跃连接引入常数项 1 后，按 |1 + F'|ᴸ 保留，甚至在 F'=0 时实现 100% 无损回传。</div>
            </div>
          `;
        } else if (ch.lab_type === 'dl_attn_scale_lab') {
          labHtml = `
            <div class="kb-lab-box">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#8fe9c7;">交互实验二：调节头维度 d_k，观察不除以 √d_k 时 Softmax 如何梯度饱和！</strong></div>
                <button type="button" id="kb-dl-attn-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;"><strong>【展示尺度效应的构造情景】</strong>在独立、零均值、单位方差分量等统计假设下，点积的标准差随 √d_k 增长。设此构造情景下缩放后得分差保持 <strong>Δs_scaled = 1.0</strong>，而不缩放的点积差随尺度放大为 <strong>Δs_raw = √d_k</strong>。拖动维度 <strong>d_k</strong> 对比 Softmax 权重：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                注意力头维数 d_k = <strong id="kb-dl-dk-v" style="color:#8fe9c7;">64</strong>
                <input id="kb-dl-dk" type="range" min="1" max="256" step="1" value="64" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
                <div id="kb-dl-attn-out" aria-live="polite" style="flex:1;min-width:240px;padding:9px 11px;background:#071217;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
                <div style="flex:0 0 auto;background:#071217;border-radius:6px;padding:6px 8px;">
                  <svg id="kb-dl-attn-svg" viewBox="0 0 220 112" style="width:220px;height:auto;display:block;" aria-label="缩放前后 Softmax 注意力权重分布条形图"></svg>
                </div>
              </div>
              <div style="margin-top:8px;font-size:12px;color:#8fe9c7;"><strong>观察规律：</strong>当 d_k 升到 64 或 256 时，不缩放的 Softmax 主权重迅速逼近 1.0000（局部梯度趋近于零）；除以 √d_k 可有效降低高维点积导致 Softmax 饱和的风险。</div>
            </div>
          `;
        } else if (ch.lab_type === 'lang_bpe_merge_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">交互实验一：步进执行 BPE 合并，实时观察子词表与序列总长度变化！</strong></div>
                <button type="button" id="kb-bpe-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">微型语料：<code>low(×5), lowest(×2), newer(×6), wider(×3)</code>。拖动合并轮数 <strong>k</strong>，实时运行 BPE 贪心合并：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                BPE 合并轮数 k = <strong id="kb-bpe-k-v" style="color:#82c4ff;">1</strong>
                <input id="kb-bpe-k" type="range" min="0" max="4" step="1" value="1" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-bpe-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
            </div>
          `;
        } else if (ch.lab_type === 'vis_hog_sift_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#60a5fa;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#93c5fd;">交互实验一：调节 SIFT 最近邻比值阈值，观察真匹配保留与误匹配过滤</strong></div>
                <button type="button" id="kb-sift-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">5 对候选关键点包含 3 对真实物理对应（比值 0.42、0.60、0.74）与 2 对重复纹理误匹配（比值 0.86、0.92）。拖动 Ratio Test 上限 T（Lowe 2004 默认 0.80）：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                接收阈值上限 d₁ / d₂ &lt; <strong id="kb-sift-th-v" style="color:#93c5fd;">0.80</strong>
                <input id="kb-sift-th" type="range" min="0.50" max="0.95" step="0.05" value="0.80" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-sift-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="font-size:11px;color:#64748b;margin-top:4px;">说明：本实验为 5 对预设关键点的教学模拟；默认 T=0.80 时恰好保留全部 3 对真匹配并剔除 2 对误匹配（Precision=100%, Recall=100%）。</div>
            </div>
          `;
        } else if (ch.lab_type === 'vis_3d_render_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#8fe9c7;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#8fe9c7;">交互实验二：分辨率如何改变射线查询数与屏幕瓦片数</strong></div>
                <button type="button" id="kb-3d-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                目标渲染分辨率：<strong id="kb-3d-res-v" style="color:#8fe9c7;">1920×1080 (1080p)</strong>
                <input id="kb-3d-res" type="range" min="1" max="3" step="1" value="2" style="width:190px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-3d-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="font-size:11px;color:#64748b;margin-top:4px;">论文实测口径（Kerbl et al., 2023 表 1、§7.2，NVIDIA A6000 GPU、30K 迭代）：3DGS 在 Mip-NeRF 360、Tanks &amp; Temples 与 Deep Blending 三个数据集各自原生测试分辨率下平均分别达到 134 / 154 / 137 FPS。</div>
            </div>
          `;
        } else if (ch.lab_type === 'rag_bm25_sat_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#60a5fa;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#93c5fd;">交互实验一：调节词频 tf，对比线性 TF 与 BM25 非线性饱和得分</strong></div>
                <button type="button" id="kb-bm25-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">固定 k₁ = 1.2, b = 0.75, |d|/avgdl = 1, IDF = 2.0。拖动文档内关键词出现次数 tf：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                关键词出现次数 tf = <strong id="kb-bm25-tf-v" style="color:#93c5fd;">3</strong>
                <input id="kb-bm25-tf" type="range" min="1" max="30" step="1" value="3" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-bm25-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="font-size:11px;color:#64748b;margin-top:4px;">说明：BM25 得分上限严格封顶在 IDF × (1 + k₁) = 4.40，防止长文档靠重复堆砌关键词刷榜。</div>
            </div>
          `;
        } else if (ch.lab_type === 'agent_ctx_budget_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#c4b5fd;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#ddd6fe;">交互实验二：调节工具单次返回长度，观察 32K 上下文可支撑轮数</strong></div>
                <button type="button" id="kb-ctx-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                每次工具返回写回 Token 数：<strong id="kb-ctx-ret-v" style="color:#ddd6fe;">6000</strong> Tokens
                <input id="kb-ctx-ret" type="range" min="500" max="8000" step="500" value="6000" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-ctx-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="font-size:11px;color:#64748b;margin-top:4px;">说明：按 32,768 总窗口扣除 4,000 系统/工具与 4,096 输出预留后（可用 24,672 Tokens）计算极限安全轮数。</div>
            </div>
          `;
        } else if (ch.lab_type === 'mm_clip_sim_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#c4b5fd;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#ddd6fe;">交互实验：固定文本提示，观察缩放如何改变概率分布</strong></div>
                <button type="button" id="kb-clip-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">某张狗照片与 3 个文本提示的原始余弦相似度分别为：<code>dog</code> = 0.28，<code>cat</code> = 0.14，<code>car</code> = 0.06。拖动 Logit 缩放因子 1/τ（原论文 §2.5 将缩放因子上限设为 100，温度初始化为 0.07）：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                Logit 缩放因子 1/τ = <strong id="kb-clip-t-v" style="color:#ddd6fe;">20</strong>
                <input id="kb-clip-t" type="range" min="1" max="50" step="1" value="20" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-clip-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="font-size:11px;color:#64748b;margin-top:4px;">说明：余弦相似度本身差值很小（0.28 vs 0.14），CLIP 通过可学习温度缩放拉大 Softmax 区分度。</div>
            </div>
          `;
        } else if (ch.lab_type === 'rob_subsumption_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#8fe9c7;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#8fe9c7;">交互实验一：调节前方障碍物距离，观察 3 层包容架构的实时硬抢占</strong></div>
                <button type="button" id="kb-sub-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">注：d_safe = 0.40 m 硬抢占为本实验自设的安全仲裁规则（原论文通过连线实现输入覆盖与输出抑制；Brooks 1986 已完整实现 L0/L1，L2 为部分实现）。切换「探索启用」开关并拖动声呐测距 d：</p>
              <div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin-bottom:6px;">
                <label style="font-size:12.5px;">
                  前方障碍物距离 d = <strong id="kb-sub-d-v" style="color:#8fe9c7;">0.80</strong> m
                  <input id="kb-sub-d" type="range" min="0.10" max="1.50" step="0.05" value="0.80" style="width:190px;vertical-align:middle;margin-left:8px;">
                </label>
                <label style="font-size:12.5px;cursor:pointer;">
                  <input id="kb-sub-l2" type="checkbox" checked style="vertical-align:middle;margin-right:4px;">探索启用 (L2)
                </label>
              </div>
              <div id="kb-sub-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
            </div>
          `;
        } else if (ch.lab_type === 'rob_slam_drift_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#c4b5fd;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#ddd6fe;">交互实验二：已知路标下的一维定位更新（调节观测噪声 R 观察方差收敛）</strong></div>
                <button type="button" id="kb-slam-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">固定里程计预测位姿 x̂_pred = 10.0 m（预测方差 P_pred = 0.40 m²），已知路标观测读数 z = 9.7 m。拖动传感器观测噪声方差 R：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                观测噪声方差 R = <strong id="kb-slam-r-v" style="color:#ddd6fe;">0.10</strong> m²
                <input id="kb-slam-r" type="range" min="0.05" max="1.00" step="0.05" value="0.10" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-slam-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
            </div>
          `;
        } else if (ch.lab_type === 'infra_flash_io_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#60a5fa;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#93c5fd;">交互实验一：调节序列长度 N，对比标准注意力与 FlashAttention 的中间矩阵 HBM 占用</strong></div>
                <button type="button" id="kb-flash-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">假设 24 GiB 显存预算，固定 FP16（2 字节/元素）、32 头、Batch = 8（标准基线仅计入 S、P 两个 N×N 中间矩阵，FlashAttention 按每行 1 个 FP32 统计量估算；输入/输出与分块搬运仍需访存）。拖动序列长度 N：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                序列长度 N = <strong id="kb-flash-n-v" style="color:#93c5fd;">4096</strong> Tokens
                <input id="kb-flash-n" type="range" min="512" max="16384" step="512" value="4096" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-flash-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
            </div>
          `;
        } else if (ch.lab_type === 'infra_sae_sparse_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#c4b5fd;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#ddd6fe;">交互实验二：调节非零特征数 k，实算固定小向量与字典的重构残差</strong></div>
                <button type="button" id="kb-sae-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">固定 4 维向量 x = [3.0, 4.0, 1.2, 0.6]^T 与单位正交字典原子 d₁..d₄（对应系数 [5.0, 1.2, 0.6, 0.0]）。拖动保留的非零特征数 k (L0)：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                非零特征数 k (L0) = <strong id="kb-sae-k-v" style="color:#ddd6fe;">2</strong>
                <input id="kb-sae-k" type="range" min="1" max="4" step="1" value="2" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-sae-out" aria-live="polite" style="padding:9px 11px;background:#071122;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="font-size:11px;color:#64748b;margin-top:4px;">说明：仅展示可复算的 L0 与重构误差 ||x − x̂||₂²；真实模型特征的可解释性须由独立特征评估支撑。</div>
            </div>
          `;
        } else if (ch.lab_type === 'lang_mlm_clm_lab') {
          labHtml = `
            <div class="kb-lab-box">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#8fe9c7;">交互实验二：切换 BERT (双向 MLM) vs GPT (因果 CLM)，观察 4×4 注意力掩码矩阵！</strong></div>
              </div>
              <div style="display:flex;gap:8px;margin-bottom:8px;">
                <button type="button" id="kb-mode-mlm" class="kb-pv-back" style="padding:4px 12px;font-size:12px;border-color:#8fe9c7;color:#8fe9c7;">BERT 双向 MLM</button>
                <button type="button" id="kb-mode-clm" class="kb-pv-back" style="padding:4px 12px;font-size:12px;">GPT 单向因果 CLM</button>
              </div>
              <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
                <div id="kb-mlm-clm-out" aria-live="polite" style="flex:1;min-width:240px;padding:9px 11px;background:#071217;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
                <div style="flex:0 0 auto;background:#071217;border-radius:6px;padding:6px 8px;">
                  <svg id="kb-mlm-clm-svg" viewBox="0 0 180 140" style="width:180px;height:auto;display:block;" aria-label="4x4 注意力掩码可见性矩阵"></svg>
                </div>
              </div>
            </div>
          `;
        } else if (ch.lab_type === 'mcts_uct_lab') {
          labHtml = `
            <div class="kb-lab-box">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#8fe9c7;">交互实验二：调节探索常数 c，观察 UCT 如何在“高胜率”与“少访问”分支间切换？</strong></div>
                <button type="button" id="kb-uct-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">父节点总访问 N = 100。候选分支甲已试 64 次（胜率 0.70）；候选分支乙仅试 4 次（胜率 0.45）。拖动探索常数 <strong>c</strong>，观察下一步优先探索哪一枝：</p>
              <label style="font-size:12.5px;display:block;margin-bottom:6px;">
                探索系数 c = <strong id="kb-uct-c-v" style="color:#8fe9c7;">0.50</strong>
                <input id="kb-uct-c" type="range" min="0" max="1.5" step="0.1" value="0.5" style="width:220px;vertical-align:middle;margin-left:8px;">
              </label>
              <div id="kb-uct-out" aria-live="polite" style="padding:9px 11px;background:#071217;border-radius:6px;font-size:12.5px;line-height:1.65;"></div>
              <div style="margin-top:8px;font-size:12px;color:#8fe9c7;"><strong>观察规律：</strong>c 较小时优先利用高胜率分支甲；当 c 超过约 0.31 时，分支乙因访问次数少获得的探索加分压过胜率差距，UCT 自动转向试探分支乙。</div>
              <div style="font-size:11px;color:#64748b;margin-top:3px;">说明：本实验为固定访问统计下的单变量教学模拟；完整 MCTS 四步循环与 UCT 计算见「蒙特卡洛树搜索 (MCTS / UCT)」节点第二块。</div>
            </div>
          `;
        } else if (ch.lab_type === 'dl_perceptron_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">感知机交互实验：步进纠错更新 vs XOR 线性不可分验证</strong></div>
                <button type="button" id="kb-perc-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">切换数据集模式并点击“单步更新”，观察感知机决策边界如何移动，以及为什么单层直线无法分开 XOR 四点：</p>
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
                <button type="button" id="kb-perc-mode-lin" class="kb-pv-back" style="padding:3px 10px;font-size:11.5px;border-color:#82c4ff;color:#fff;">线性可分点集</button>
                <button type="button" id="kb-perc-mode-xor" class="kb-pv-back" style="padding:3px 10px;font-size:11.5px;">XOR 异或四点</button>
                <button type="button" id="kb-perc-step" class="kb-enter-btn" style="padding:3px 12px;font-size:11.5px;">执行 1 步纠错更新 →</button>
              </div>
              <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;align-items:center;">
                <canvas id="kb-perc-canvas" width="240" height="180" style="background:#071224;border:1px solid #233859;border-radius:6px;max-width:100%;"></canvas>
                <div id="kb-perc-out" aria-live="polite" style="padding:9px 11px;background:#071224;border-radius:6px;font-size:12.5px;line-height:1.65;color:#e2e8f0;"></div>
              </div>
              <div style="margin-top:8px;font-size:12px;color:#93c5fd;"><strong>观察规律：</strong>线性可分数据在有限步内收敛至零误分类；XOR 数据因对角线同号约束矛盾，单层直线将持续震荡无法全对。</div>
            </div>
          `;
        } else if (ch.lab_type === 'agent_memory_timeline_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">跨会话记忆四阶段演进 lab：10月说“中文” → 11月改“日文” → 追问“上月用什么语言”</strong></div>
                <button type="button" id="kb-mem-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置阶段</button>
              </div>
              <p style="font-size:12.5px;color:#cbd5e1;margin:0 0 8px;">点击切换四个记忆机制阶段，观察同一贯穿案例下“本次写周报语言”与“上月语言追问”的响应变化：</p>
              <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
                <button type="button" class="kb-pv-back kb-mem-stage-btn" data-stage="save_only" style="padding:3px 9px;font-size:11.5px;">① 只保存 (MemGPT 存盘)</button>
                <button type="button" class="kb-pv-back kb-mem-stage-btn" data-stage="relevance" style="padding:3px 9px;font-size:11.5px;">② 按相关性检索 (LongMemEval 考题)</button>
                <button type="button" class="kb-pv-back kb-mem-stage-btn" data-stage="time_aware" style="padding:3px 9px;font-size:11.5px;">③ 按时间判断 (Sleep-time 预整理)</button>
                <button type="button" class="kb-pv-back kb-mem-stage-btn" data-stage="reconcile" style="padding:3px 9px;font-size:11.5px;">④ 回查原文纠错 (Dreaming 2026)</button>
              </div>
              <div id="kb-mem-out" aria-live="polite" style="padding:9px 11px;background:#071224;border-radius:6px;font-size:12.5px;line-height:1.65;color:#e2e8f0;"></div>
              <div style="margin-top:8px;font-size:12px;color:#93c5fd;"><strong>观察规律：</strong>单纯保存与语义检索容易新旧冲突或丢掉时间线；结合时间线状态与回溯原始会话纠错，才能兼顾“当前用对”与“历史答准”。</div>
            </div>
          `;
        } else if (ch.lab_type === 'rob_imitation_dagger_lab') {
          labHtml = `
            <div class="kb-lab-box" style="border-color:#3b6ea5;background:#0b1b33;">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
                <div><span class="kb-sim-tag">教学模拟</span><strong style="font-size:14px;color:#82c4ff;">模仿学习交互实验：调节任务步数 T 与单步误差 ε，对比行为克隆 O(εT²) vs DAgger O(εT)</strong></div>
                <button type="button" id="kb-dag-reset" class="kb-pv-back" style="padding:2px 9px;font-size:11.5px;">重置实验</button>
              </div>
              <div style="display:flex;gap:16px;flex-wrap:wrap;margin-bottom:8px;">
                <label style="font-size:12.5px;">控制步数 T = <strong id="kb-dag-t-v" style="color:#82c4ff;">20</strong> 步
                  <input id="kb-dag-t" type="range" min="5" max="50" step="5" value="20" style="width:150px;vertical-align:middle;margin-left:6px;">
                </label>
                <label style="font-size:12.5px;">单步模仿误差 ε = <strong id="kb-dag-eps-v" style="color:#fbbf24;">0.05</strong>
                  <input id="kb-dag-eps" type="range" min="0.01" max="0.15" step="0.01" value="0.05" style="width:150px;vertical-align:middle;margin-left:6px;">
                </label>
              </div>
              <div id="kb-dag-out" aria-live="polite" style="padding:9px 11px;background:#071224;border-radius:6px;font-size:12.5px;line-height:1.65;color:#e2e8f0;"></div>
              <div style="margin-top:8px;font-size:12px;color:#93c5fd;"><strong>观察规律：</strong>滑块以同一个示意系数对比 T² 与 T 的增长速度。论文中的误差界依赖状态分布和学习条件；赛车实测请看原论文图 2。</div>
            </div>
          `;
        }

        return `
          <article id="kb-story-${ch.id || ''}" class="kb-story-sec" style="margin:24px 0;padding:12px 16px;border-radius:0 10px 10px 0;background:#0e1a3266;">
            <div style="font-size:12px;color:#82c4ff;font-weight:700;letter-spacing:.04em;">${ch.era || ''}</div>
            <h4 style="margin:4px 0 12px;font-size:18px;color:#fff;">${ch.title}</h4>
            ${paras}
            ${mathHtml}
            ${labHtml}
            ${turnCardHtml}
            ${auditHtml}
            ${jumpBarHtml}
          </article>
        `;
      }).join('');

      const allUpdates = Array.isArray(KB.frontier_updates) ? KB.frontier_updates : [];
      const matchedUpdates = planetId === 'p9_infra_eval_gov'
        ? allUpdates
        : allUpdates.filter(fu => {
            if (fu.planet_id === planetId) return true;
            try {
              const comps = JSON.parse(fu.components_json || '[]');
              return comps.some(cid => entityIdSet.has(cid));
            } catch (e) { return false; }
          });

      const renderFuCard = (fu) => {
        const safeUrl = url => /^https?:\/\//i.test(url || '') ? escapeEvidenceText(url) : '#';
        const isPending = fu.review_status === 'pending';
        const isUnrouted = !fu.target_entity_id;
        let extraSrcHtml = '';
        try {
          const extras = JSON.parse(fu.extra_sources_json || '[]');
          if (extras.length) {
            extraSrcHtml = extras.map((ex, idx) => `<a href="${safeUrl(ex.url)}" target="_blank" rel="noopener noreferrer" style="color:#a9ccff;margin-left:8px;">补充来源${idx + 1} ↗</a>`).join('');
          }
        } catch (e) {}
        return `
          <div style="padding:10px 12px;margin-top:8px;border-radius:7px;background:#0d1d38;border-left:3px solid ${isPending ? '#fbbf24' : isUnrouted ? '#c084fc' : '#8fe9c7'};font-size:12.5px;line-height:1.6;">
            <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;">
              <strong style="color:#fff;">[${escapeEvidenceText(fu.published_date || '采集 ' + fu.captured_date)}] ${escapeEvidenceText(fu.title)}</strong>
              <span style="font-size:11px;color:${isPending ? '#fbbf24' : '#8fe9c7'};">
                ${isPending ? '⏳ 待核实' : isUnrouted ? '🛸 观测舱（未归线）' : '✓ 已核验'} · ${escapeEvidenceText(fu.track || fu.source_type)} · ${escapeEvidenceText(fu.delta_type)}
              </span>
            </div>
            ${fu.problem_domain ? `<div style="font-size:11.5px;color:#c4b5fd;margin-top:3px;"><strong>所解决的问题域：</strong>${escapeEvidenceText(fu.problem_domain)}</div>` : ''}
            <div style="color:#dbe7fa;margin-top:4px;">${escapeEvidenceText(fu.delta_summary)}</div>
            <div style="color:#fbbf24;font-size:11.5px;margin-top:3px;">${escapeEvidenceText(fu.eval_condition || '')}</div>
            <dl style="margin:6px 0;font-size:11.5px;color:#cbd5e1;">
              <div><dt style="display:inline;color:#94a3b8;">发布/采集日期：</dt><dd style="display:inline;margin:0;">${escapeEvidenceText(fu.published_date || '待核实')}（采集：${escapeEvidenceText(fu.captured_date)}）</dd></div>
              ${fu.version_tag ? `<div><dt style="display:inline;color:#94a3b8;">版本/阶段：</dt><dd style="display:inline;margin:0;">${escapeEvidenceText(fu.version_tag)}</dd></div>` : ''}
              ${fu.evidence_grade ? `<div><dt style="display:inline;color:#94a3b8;">证据等级：</dt><dd style="display:inline;margin:0;">${escapeEvidenceText(fu.evidence_grade)}</dd></div>` : ''}
              ${fu.verification_boundary ? `<div><dt style="display:inline;color:#94a3b8;">核实边界：</dt><dd style="display:inline;margin:0;">${escapeEvidenceText(fu.verification_boundary)}</dd></div>` : ''}
              ${fu.review_reason ? `<div><dt style="display:inline;color:#94a3b8;">复核理由：</dt><dd style="display:inline;margin:0;">${escapeEvidenceText(fu.review_reason)}</dd></div>` : ''}
            </dl>
            <div style="margin-top:4px;font-size:11.5px;">
              ${fu.target_entity_id ? `<button type="button" class="kb-jump-node-btn" style="padding:2px 8px;font-size:11px;" onclick="window.kbOpenCrossPlanetNode('${fu.planet_id || 'p9_infra_eval_gov'}', '${fu.target_entity_id}')">关联节点：${escapeEvidenceText(fu.target_name || fu.target_entity_id)} →</button>` : '<span style="color:#d8b4fe;font-size:11px;">暂未归入固定技术树分支，按日期与问题域在观测舱追踪</span>'}
              <a href="${safeUrl(fu.source_url)}" target="_blank" rel="noopener noreferrer" style="color:#82c4ff;margin-left:8px;">${isPending ? '线索参考' : '原始来源'} ↗</a>
              ${extraSrcHtml}
            </div>
          </div>
        `;
      };

      const frontierItems = matchedUpdates.length
        ? `<section style="margin:26px 0 8px;padding:14px 16px;border:1px solid #3b6ea5;border-radius:10px;background:#091529;">
             <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
               <strong style="font-size:15px;color:#82c4ff;">🔭 ${planetId === 'p9_infra_eval_gov' ? '前沿观测总览与观测舱（2024—2026 · 含已核验、待核实与未归线追踪）' : '本专题关联前沿观测增量（单源存储 · 双向挂载）'}</strong>
               <span style="font-size:11.5px;color:#94a3b8;">共 ${matchedUpdates.length} 条 · 标注发布日期、版本、证据等级与核实边界</span>
             </div>
             ${matchedUpdates.map(renderFuCard).join('')}
           </section>`
        : '';

      const hypotheses = planetId === 'p9_infra_eval_gov' ? (KB.hypotheses || []) : [];
      const hLogs = Array.isArray(KB.hypothesis_logs) ? KB.hypothesis_logs : [];
      const effLabel = { supports: '支持该假说', weakens: '削弱该假说', mixed: '混合 / 待进一步区分' };
      const hypothesisSection = hypotheses.length ? `
        <section id="kb-research-hypotheses" class="kb-panel" style="margin:24px 0;">
          <h3>2027—2035 竞争性研究假说与验证日志（每组双解释对照 · 可持续追加）</h3>
          ${hypotheses.map(h => {
            const logsForH = hLogs.filter(lg => lg.hypothesis_id === h.id);
            return `
            <article class="kb-story-sec" style="margin:14px 0;padding:12px;background:#0c1930;">
              <h4 style="margin:0 0 6px;">${h.title}</h4>
              <p class="kb-pv-meta">${[h.dimension, h.target_years].filter(Boolean).join(' · ')}</p>
              <p style="font-size:13px;line-height:1.65;white-space:pre-line;">${h.description || h.content}</p>
              ${h.falsifiability_criteria ? `<p style="font-size:12px;color:#fbbf24;"><strong>反证与观察口径：</strong>${h.falsifiability_criteria}</p>` : ''}
              ${logsForH.length ? `
                <div style="margin-top:8px;padding:8px 10px;border-radius:6px;background:#081224;border:1px solid #283c5e;">
                  <div style="font-size:11.5px;font-weight:700;color:#8fe9c7;margin-bottom:4px;">验证日志记录（${logsForH.length} 条）：</div>
                  ${logsForH.map(lg => `
                    <div style="font-size:12px;line-height:1.6;padding:5px 0;border-top:1px dashed #1e2d4a;">
                      <div><strong style="color:#ffdfae;">[${lg.logged_date}] 判定：${effLabel[lg.judgment_effect] || lg.judgment_effect}</strong>（${lg.evidence_grade || '实证记录'}）</div>
                      <div style="color:#dbe7fa;"><strong>① 新增证据：</strong>${lg.new_evidence}</div>
                      <div style="color:#93c5fd;"><strong>② 区分竞争解释的关键现象：</strong>${lg.discriminating_signal} ${lg.source_url ? `<a href="${lg.source_url}" target="_blank" rel="noopener noreferrer" style="color:#82c4ff;">来源 ↗</a>` : ''}</div>
                    </div>
                  `).join('')}
                </div>
              ` : ''}
            </article>
          `}).join('')}
        </section>
      ` : '';

      storyEl.innerHTML = `
        <div style="max-width:900px;margin:0 auto;">
          <h3 style="margin:0 0 8px;font-size:21px;color:#fff;">${planetStory.title}</h3>
          <div style="padding-bottom:14px;border-bottom:1px solid #283a59;">${String(planetStory.lead || '').split(/\n\n+|\\n\\n+/).map(p => `<p style="font-size:14.2px;color:#b4c1d9;line-height:1.72;margin:8px 0;">${p}</p>`).join('')}</div>
          ${chaptersHtml}
          ${frontierItems}
          ${hypothesisSection}
        </div>
      `;

      const dagTSlider = document.getElementById('kb-dag-t');
      const dagEpsSlider = document.getElementById('kb-dag-eps');
      if (dagTSlider && dagEpsSlider) {
        const updDag = () => {
          const T = parseInt(dagTSlider.value, 10);
          const eps = parseFloat(dagEpsSlider.value);
          document.getElementById('kb-dag-t-v').textContent = String(T);
          document.getElementById('kb-dag-eps-v').textContent = eps.toFixed(2);
          const bcErr = eps * T * T;
          const dagErr = eps * T;
          const ratio = (bcErr / Math.max(dagErr, 1e-6)).toFixed(1);
          document.getElementById('kb-dag-out').innerHTML =
            `<div>纯行为克隆 (BC) 最坏复合失误量级 O(εT²)：<strong style="color:#fca5a5;">${bcErr.toFixed(2)} 步</strong>（${bcErr >= T ? '已触及整段任务全盘崩溃上限' : '随步数平方放大'}）</div>` +
            `<div style="margin-top:4px;">DAgger 聚合纠偏最坏失误量级 O(εT)：<strong style="color:#8fe9c7;">${dagErr.toFixed(2)} 步</strong>（误差上界压低 <strong>${ratio}×</strong>）</div>`;
        };
        dagTSlider.addEventListener('input', updDag);
        dagEpsSlider.addEventListener('input', updDag);
        const rstDag = document.getElementById('kb-dag-reset');
        if (rstDag) rstDag.addEventListener('click', () => { dagTSlider.value = '20'; dagEpsSlider.value = '0.05'; updDag(); });
        updDag();
      }

      // 绑定实验一：CART 基尼滑块 + 重置按钮
      const giniSlider = document.getElementById('kb-gini-th');
      if (giniSlider) {
        const samples = [[4,0],[6,0],[8,1],[9,0],[11,1],[14,1]];
        const gini = arr => {
          if (!arr.length) return 0;
          const p1 = arr.filter(x => x[1] === 1).length / arr.length;
          return 1 - p1 * p1 - (1 - p1) * (1 - p1);
        };
        const fmtGroup = arr => arr.map(x => `<span style="display:inline-block;padding:1px 5px;margin:1px;border-radius:4px;background:${x[1] ? '#1e3a66' : '#3b1d2e'};color:${x[1] ? '#93c5fd' : '#fca5a5'};font-size:11px;">${x[0]}k:${x[1] ? '批' : '拒'}</span>`).join('');
        const updGini = () => {
          const th = Number(giniSlider.value);
          document.getElementById('kb-gini-th-v').textContent = th;
          const left = samples.filter(x => x[0] < th);
          const right = samples.filter(x => x[0] >= th);
          const gL = gini(left), gR = gini(right);
          const weighted = (left.length / samples.length) * gL + (right.length / samples.length) * gR;
          const deltaGini = 0.500 - weighted;
          document.getElementById('kb-gini-out').innerHTML =
            `<div>左子节点 (&lt;${th}k)：${fmtGroup(left)} → 基尼 = <strong>${gL.toFixed(3)}</strong></div>` +
            `<div style="margin-top:3px;">右子节点 (≥${th}k)：${fmtGroup(right)} → 基尼 = <strong>${gR.toFixed(3)}</strong></div>` +
            `<div style="margin-top:5px;padding-top:4px;border-top:1px solid #1e293b;">分裂后加权基尼 = <strong style="color:${weighted <= 0.251 ? '#8fe9c7' : '#ffcf99'}">${weighted.toFixed(3)}</strong> ｜ 相对父节点(0.500)降低量 ΔGini = <strong style="color:#8fe9c7;">−${deltaGini.toFixed(3)}</strong>` +
            (weighted <= 0.251 ? ' <span style="color:#8fe9c7;">（最优切分阈值：不纯度下降最多）</span>' : '') + `</div>`;
        };
        giniSlider.addEventListener('input', updGini);
        const rstGini = document.getElementById('kb-gini-reset');
        if (rstGini) rstGini.addEventListener('click', () => { giniSlider.value = '8'; updGini(); });
        updGini();
      }

      // 绑定实验二：单变量复杂度惩罚 γ 与树分裂图形同步翻转
      const pruneSlider = document.getElementById('kb-prune-gam');
      if (pruneSlider) {
        const baseGain = 3.2;
        const updPrune = () => {
          const gam = parseFloat(pruneSlider.value);
          document.getElementById('kb-prune-gam-v').textContent = gam.toFixed(1);
          const net = Math.round((baseGain - gam) * 10) / 10;
          const allow = net > 0;
          document.getElementById('kb-prune-out').innerHTML =
            `扣除惩罚后净收益 = 3.2 − ${gam.toFixed(1)} = <strong style="color:${allow ? '#8fe9c7' : '#fca5a5'}">${net.toFixed(1)}</strong><br>` +
            `决策结果：<strong style="color:${allow ? '#8fe9c7' : '#fca5a5'}">${allow ? '净收益为正 → 允许分裂' : '净收益 ≤ 0 → 停止分裂 (剪枝)'}</strong>`;
          const svgEl = document.getElementById('kb-prune-svg');
          if (svgEl) {
            svgEl.innerHTML = allow ? `
              <circle cx="110" cy="20" r="12" fill="#1e3a66" stroke="#82c4ff" stroke-width="1.5"/>
              <text x="110" y="24" text-anchor="middle" fill="#fff" font-size="9.5">当前节点</text>
              <line x1="100" y1="30" x2="58" y2="64" stroke="#8fe9c7" stroke-width="2"/>
              <line x1="120" y1="30" x2="162" y2="64" stroke="#8fe9c7" stroke-width="2"/>
              <rect x="26" y="64" width="64" height="24" rx="5" fill="#13382c" stroke="#8fe9c7"/>
              <text x="58" y="80" text-anchor="middle" fill="#8fe9c7" font-size="10">左子节点</text>
              <rect x="130" y="64" width="64" height="24" rx="5" fill="#13382c" stroke="#8fe9c7"/>
              <text x="162" y="80" text-anchor="middle" fill="#8fe9c7" font-size="10">右子节点</text>
            ` : `
              <circle cx="110" cy="36" r="16" fill="#3b1d2e" stroke="#f87171" stroke-width="1.8"/>
              <text x="110" y="40" text-anchor="middle" fill="#fecaca" font-size="10" font-weight="600">保持单叶</text>
              <line x1="100" y1="52" x2="62" y2="78" stroke="#475569" stroke-width="1.2" stroke-dasharray="3 3"/>
              <line x1="120" y1="52" x2="158" y2="78" stroke="#475569" stroke-width="1.2" stroke-dasharray="3 3"/>
              <text x="110" y="88" text-anchor="middle" fill="#fca5a5" font-size="10">净收益不足以抵消 γ，放弃分裂</text>
            `;
          }
        };
        pruneSlider.addEventListener('input', updPrune);
        const rstPrune = document.getElementById('kb-prune-reset');
        if (rstPrune) rstPrune.addEventListener('click', () => { pruneSlider.value = '1.0'; updPrune(); });
        updPrune();
      }

      const astarSlider = document.getElementById('kb-astar-w');
      if (astarSlider) {
        const W = 6, H = 5;
        const start = [0, 1], goal = [5, 1];
        const walls = new Set(['2,1', '2,2', '3,2']);
        const cellCosts = { '3,0': 6, '4,0': 2 };
        const keyOf = (x, y) => `${x},${y}`;
        const solveWeightedAstar = (w) => {
          const h = (x, y) => Math.abs(x - goal[0]) + Math.abs(y - goal[1]);
          const open = [{ x: start[0], y: start[1], g: 0, f: w * h(start[0], start[1]), seq: 0 }];
          const gBest = { [keyOf(start[0], start[1])]: 0 };
          const parent = {};
          const closed = new Set();
          const expanded = [];
          let seq = 1;
          while (open.length) {
            open.sort((a, b) => a.f - b.f || (b.g - a.g) || (a.seq - b.seq));
            const cur = open.shift();
            const ck = keyOf(cur.x, cur.y);
            if (closed.has(ck)) continue;
            closed.add(ck);
            expanded.push(ck);
            if (cur.x === goal[0] && cur.y === goal[1]) {
              const path = [];
              let p = ck;
              while (p) {
                const [px, py] = p.split(',').map(Number);
                path.unshift([px, py]);
                p = parent[p];
              }
              return { exp: expanded.length, cost: cur.g, opt: cur.g === 9, expanded: new Set(expanded), path };
            }
            const dirs = [[1,0],[0,1],[0,-1],[-1,0]];
            for (const [dx, dy] of dirs) {
              const nx = cur.x + dx, ny = cur.y + dy;
              if (nx < 0 || nx >= W || ny < 0 || ny >= H) continue;
              const nk = keyOf(nx, ny);
              if (walls.has(nk) || closed.has(nk)) continue;
              const stepCost = cellCosts[nk] || 1;
              const ng = cur.g + stepCost;
              if (gBest[nk] === undefined || ng < gBest[nk]) {
                gBest[nk] = ng;
                parent[nk] = ck;
                open.push({ x: nx, y: ny, g: ng, f: ng + w * h(nx, ny), seq: seq++ });
              }
            }
          }
          return { exp: expanded.length, cost: Infinity, opt: false, expanded: new Set(expanded), path: [] };
        };
        const updAstar = () => {
          const w = parseFloat(astarSlider.value);
          const k = w.toFixed(1);
          document.getElementById('kb-astar-w-v').textContent = k;
          const res = solveWeightedAstar(w);
          const mode = w === 0 ? 'w = 0（退化为 Dijkstra 等代价搜索）'
            : w < 1 ? `w = ${k}（保守低估，可采纳且保证最短路）`
            : w === 1 ? 'w = 1.0（标准 A*，可采纳且扩展大幅收敛 ★）'
            : `w = ${k}（过估计启发，直冲终点${res.opt ? '，本图恰好仍得最优' : '，误闯上方高代价泥沼丢掉最优性'}）`;
          document.getElementById('kb-astar-out').innerHTML =
            `<div>当前模式：<strong style="color:#fff;">${mode}</strong></div>` +
            `<div style="margin-top:3px;">实时扩展节点数 = <strong style="color:#82c4ff;">${res.exp} 个</strong> ｜ 找到路径代价 = <strong style="color:${res.opt ? '#8fe9c7' : '#fca5a5'}">${res.cost} ${res.opt ? '（全局最短路）' : '（非最优，穿过高代价泥沼）'}</strong></div>`;
          const svg = document.getElementById('kb-astar-svg');
          if (svg) {
            const pathSet = new Set(res.path.map(([x, y]) => keyOf(x, y)));
            let cells = '';
            for (let y = 0; y < H; y++) {
              for (let x = 0; x < W; x++) {
                const ck = keyOf(x, y);
                const isWall = walls.has(ck), isStart = x === start[0] && y === start[1], isGoal = x === goal[0] && y === goal[1];
                const isPath = pathSet.has(ck), isExp = res.expanded.has(ck);
                const cost = cellCosts[ck] || 1;
                let fill = '#0f172a', stroke = '#334155', txt = cost > 1 ? String(cost) : '';
                if (isWall) { fill = '#334155'; txt = '■'; }
                else if (isStart) { fill = '#1d4ed8'; txt = 'S'; }
                else if (isGoal) { fill = '#047857'; txt = 'G'; }
                else if (isPath) { fill = res.opt ? '#0d3b2e' : '#451a24'; stroke = res.opt ? '#8fe9c7' : '#fca5a5'; }
                else if (isExp) { fill = '#172a4a'; stroke = '#60a5fa'; }
                else if (cost > 1) { fill = '#2b1f14'; stroke = '#b45309'; }
                const px = x * 36 + 2, py = y * 36 + 2;
                cells += `<rect x="${px}" y="${py}" width="32" height="32" rx="4" fill="${fill}" stroke="${stroke}" stroke-width="1.2"/>`;
                if (txt) {
                  cells += `<text x="${px + 16}" y="${py + 20}" text-anchor="middle" fill="${isWall ? '#94a3b8' : (cost > 1 && !isStart && !isGoal ? '#fbbf24' : '#fff')}" font-size="11" font-weight="700">${txt}</text>`;
                }
              }
            }
            const pts = res.path.map(([x, y]) => `${x * 36 + 18},${y * 36 + 18}`).join(' ');
            const poly = pts ? `<polyline points="${pts}" fill="none" stroke="${res.opt ? '#8fe9c7' : '#fca5a5'}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>` : '';
            svg.innerHTML = cells + poly;
          }
        };
        astarSlider.addEventListener('input', updAstar);
        const rstAstar = document.getElementById('kb-astar-reset');
        if (rstAstar) rstAstar.addEventListener('click', () => { astarSlider.value = '1.0'; updAstar(); });
        updAstar();
      }

      const dlLSlider = document.getElementById('kb-dl-l');
      const dlFpSlider = document.getElementById('kb-dl-fp');
      if (dlLSlider && dlFpSlider) {
        const updDlGrad = () => {
          const L = parseInt(dlLSlider.value, 10);
          const fp = parseFloat(dlFpSlider.value);
          document.getElementById('kb-dl-l-v').textContent = String(L);
          document.getElementById('kb-dl-fp-v').textContent = fp.toFixed(2);
          const plainG = Math.pow(Math.abs(fp), L);
          const resG = Math.pow(Math.abs(1 + fp), L);
          const ratio = plainG > 0 ? (resG / plainG) : Infinity;
          const ratioStr = plainG === 0 ? '∞（分母严格为 0）' : (ratio >= 1e4 || ratio < 0.01 ? ratio.toExponential(2) + ' ×' : ratio.toFixed(1) + ' ×');
          const resState = resG < 0.999 ? '衰减（&lt; 1，比普通网络缓和）' : (resG <= 1.001 ? '保持（≈ 1）' : '放大（&gt; 1，正导数连乘放大）');
          document.getElementById('kb-dl-grad-out').innerHTML =
            `<div>普通串联梯度幅值倍率 |F'|<sup>${L}</sup> = <strong style="color:#fca5a5;">${plainG.toExponential(2)}</strong></div>` +
            `<div style="margin-top:3px;">ResNet 梯度幅值倍率 |1 + F'|<sup>${L}</sup> = <strong style="color:#8fe9c7;">${resG.toExponential(2)}</strong> <span style="font-size:11.5px;color:#cbd5e1;">[${resState}]</span></div>` +
            `<div style="margin-top:4px;padding-top:4px;border-top:1px solid #1e293b;">残差相对普通网络幅值比：<strong style="color:#ffdfae;">${ratioStr}</strong></div>`;
          const gSvg = document.getElementById('kb-dl-grad-svg');
          if (gSvg) {
            const x0 = 26, y0 = 12, w = 182, h = 78;
            const ptsP = [], ptsR = [];
            for (let l = 1; l <= L; l++) {
              const px = x0 + ((l - 1) / Math.max(1, L - 1)) * w;
              const vP = Math.pow(Math.abs(fp), l);
              const vR = Math.pow(Math.abs(1 + fp), l);
              const yP = y0 + h - Math.max(0, Math.min(1, (Math.log10(Math.max(vP, 1e-10)) + 10) / 11)) * h;
              const yR = y0 + h - Math.max(0, Math.min(1, (Math.log10(Math.max(vR, 1e-10)) + 10) / 11)) * h;
              ptsP.push(`${px.toFixed(1)},${yP.toFixed(1)}`);
              ptsR.push(`${px.toFixed(1)},${yR.toFixed(1)}`);
            }
            gSvg.innerHTML =
              `<line x1="${x0}" y1="${y0}" x2="${x0}" y2="${y0+h}" stroke="#475569" stroke-width="1"/>` +
              `<line x1="${x0}" y1="${y0+h}" x2="${x0+w}" y2="${y0+h}" stroke="#475569" stroke-width="1"/>` +
              `<polyline points="${ptsP.join(' ')}" fill="none" stroke="#f87171" stroke-width="2"/>` +
              `<polyline points="${ptsR.join(' ')}" fill="none" stroke="#8fe9c7" stroke-width="2"/>` +
              `<text x="${x0+4}" y="12" fill="#8fe9c7" font-size="8.5">ResNet |1+F'|ˡ</text>` +
              `<text x="${x0+104}" y="12" fill="#fca5a5" font-size="8.5">普通 |F'|ˡ</text>` +
              `<text x="115" y="106" text-anchor="middle" fill="#94a3b8" font-size="8.5">层数 l = 1 → ${L}（对数纵轴 10⁻¹⁰..10¹）</text>`;
          }
        };
        dlLSlider.addEventListener('input', updDlGrad);
        dlFpSlider.addEventListener('input', updDlGrad);
        const rstDlGrad = document.getElementById('kb-dl-grad-reset');
        if (rstDlGrad) rstDlGrad.addEventListener('click', () => { dlLSlider.value = '10'; dlFpSlider.value = '-0.25'; updDlGrad(); });
        updDlGrad();
      }

      const dlDkSlider = document.getElementById('kb-dl-dk');
      if (dlDkSlider) {
        const updDlAttn = () => {
          const dk = parseInt(dlDkSlider.value, 10);
          document.getElementById('kb-dl-dk-v').textContent = String(dk);
          const rawDiff = Math.sqrt(dk);
          const rawW1 = 1 / (1 + Math.exp(-rawDiff));
          const rawW2 = 1 - rawW1;
          const scaledW1 = 1 / (1 + Math.exp(-1.0));
          const scaledW2 = 1 - scaledW1;
          const gradRaw = rawW1 * rawW2;
          const gradScaled = scaledW1 * scaledW2;
          document.getElementById('kb-dl-attn-out').innerHTML =
            `<div>不缩放原始 Softmax（Δs = √${dk} = ${rawDiff.toFixed(2)}）：权重 = [<strong style="color:${rawW1 > 0.99 ? '#fca5a5' : '#ffcf99'}">${rawW1.toFixed(4)}</strong>, ${rawW2.toFixed(4)}] ｜ Softmax 局部梯度 ≈ <strong style="color:#fca5a5;">${gradRaw.toExponential(2)}</strong></div>` +
            `<div style="margin-top:4px;">除以 √d_k 缩放后（Δs = 1.00）：权重 = [<strong style="color:#8fe9c7;">${scaledW1.toFixed(4)}</strong>, ${scaledW2.toFixed(4)}] ｜ Softmax 局部梯度 ≈ <strong style="color:#8fe9c7;">${gradScaled.toFixed(4)}</strong></div>`;
          const aSvg = document.getElementById('kb-dl-attn-svg');
          if (aSvg) {
            const bar = (x, y, w, c, lbl) => `<rect x="${x}" y="${y}" width="${Math.max(2, w*130).toFixed(1)}" height="16" rx="3" fill="${c}"/><text x="${x + Math.max(2, w*130) + 4}" y="${y + 12}" fill="#e2e8f0" font-size="9">${lbl}</text>`;
            aSvg.innerHTML =
              `<text x="10" y="16" fill="#fca5a5" font-size="9.5" font-weight="700">未缩放 (d_k=${dk})</text>` +
              bar(10, 22, rawW1, '#f87171', 'w₁=' + rawW1.toFixed(3)) +
              bar(10, 41, rawW2, '#94a3b8', 'w₂=' + rawW2.toFixed(3)) +
              `<text x="10" y="72" fill="#8fe9c7" font-size="9.5" font-weight="700">除以 √d_k 缩放后</text>` +
              bar(10, 78, scaledW1, '#8fe9c7', 'w₁=' + scaledW1.toFixed(3)) +
              bar(10, 96, scaledW2, '#60a5fa', 'w₂=' + scaledW2.toFixed(3));
          }
        };
        dlDkSlider.addEventListener('input', updDlAttn);
        const rstDlAttn = document.getElementById('kb-dl-attn-reset');
        if (rstDlAttn) rstDlAttn.addEventListener('click', () => { dlDkSlider.value = '64'; updDlAttn(); });
        updDlAttn();
      }

      const bpeSlider = document.getElementById('kb-bpe-k');
      if (bpeSlider) {
        const baseCorpus = [
          { tokens: ['l','o','w','</w>'], freq: 5 },
          { tokens: ['l','o','w','e','s','t','</w>'], freq: 2 },
          { tokens: ['n','e','w','e','r','</w>'], freq: 6 },
          { tokens: ['w','i','d','e','r','</w>'], freq: 3 }
        ];
        const runBpe = (steps) => {
          let vocab = baseCorpus.map(x => ({ tokens: [...x.tokens], freq: x.freq }));
          const merges = [];
          for (let step = 0; step < steps; step++) {
            const counts = {};
            for (const item of vocab) {
              for (let i = 0; i < item.tokens.length - 1; i++) {
                const pair = item.tokens[i] + ' ' + item.tokens[i+1];
                counts[pair] = (counts[pair] || 0) + item.freq;
              }
            }
            let bestPair = null, bestCnt = 0;
            for (const [pair, cnt] of Object.entries(counts)) {
              if (cnt > bestCnt) { bestCnt = cnt; bestPair = pair; }
            }
            if (!bestPair) break;
            const [a, b] = bestPair.split(' ');
            const merged = a + b;
            const esc = t => String(t).replace(/</g,'&lt;').replace(/>/g,'&gt;');
            merges.push(`${esc(a)} + ${esc(b)} → <strong>${esc(merged)}</strong> (频次 ${bestCnt})`);
            vocab = vocab.map(item => {
              const out = [];
              let i = 0;
              while (i < item.tokens.length) {
                if (i < item.tokens.length - 1 && item.tokens[i] === a && item.tokens[i+1] === b) {
                  out.push(merged); i += 2;
                } else { out.push(item.tokens[i]); i += 1; }
              }
              return { tokens: out, freq: item.freq };
            });
          }
          const totalTokens = vocab.reduce((acc, x) => acc + x.tokens.length * x.freq, 0);
          return { vocab, merges, totalTokens };
        };
        const updBpe = () => {
          const k = parseInt(bpeSlider.value, 10);
          document.getElementById('kb-bpe-k-v').textContent = String(k);
          const res = runBpe(k);
          document.getElementById('kb-bpe-out').innerHTML =
            `<div>当前语料总 Token 数 = <strong style="color:#8fe9c7;">${res.totalTokens}</strong>（初始 88）</div>` +
            `<div style="margin-top:3px;">已执行合并：${res.merges.length ? res.merges.join(' ｜ ') : '无（初始单字符）'}</div>` +
            `<div style="margin-top:4px;font-size:11.5px;color:#93c5fd;">切分结果：${res.vocab.map(x => `<code>${x.tokens.map(t => String(t).replace(/</g,'&lt;').replace(/>/g,'&gt;')).join('·')}</code>(×${x.freq})`).join(' ')}</div>`;
        };
        bpeSlider.addEventListener('input', updBpe);
        const rstBpe = document.getElementById('kb-bpe-reset');
        if (rstBpe) rstBpe.addEventListener('click', () => { bpeSlider.value = '1'; updBpe(); });
        updBpe();
      }

      const siftSl = document.getElementById('kb-sift-th');
      if (siftSl) {
        const pairs = [
          { name: 'P1 (真实角点)', r: 0.42, truth: true },
          { name: 'P2 (真实边缘点)', r: 0.60, truth: true },
          { name: 'P3 (真实纹理点)', r: 0.74, truth: true },
          { name: 'P4 (重复窗格误匹配)', r: 0.86, truth: false },
          { name: 'P5 (模糊墙面误匹配)', r: 0.92, truth: false }
        ];
        const updSift = () => {
          const T = parseFloat(siftSl.value);
          document.getElementById('kb-sift-th-v').textContent = T.toFixed(2);
          let tp = 0, fp = 0;
          const rows = pairs.map(p => {
            const acc = p.r < T;
            if (acc && p.truth) tp++;
            else if (acc && !p.truth) fp++;
            return `<span style="display:inline-block;margin:2px 6px 2px 0;padding:2px 7px;border-radius:4px;border:1px solid ${acc ? (p.truth ? '#34d399' : '#f87171') : '#475569'};color:${acc ? (p.truth ? '#8fe9c7' : '#fca5a5') : '#94a3b8'};">${p.name} (r=${p.r.toFixed(2)}) → ${acc ? '保留' : '剔除'}</span>`;
          }).join('');
          const prec = (tp + fp) ? Math.round((tp / (tp + fp)) * 100) : 100;
          const rec = Math.round((tp / 3) * 100);
          document.getElementById('kb-sift-out').innerHTML = `<div>${rows}</div><div style="margin-top:6px;color:#e2e8f0;">结果：保留真匹配 <strong>${tp}/3</strong>，误留假匹配 <strong style="color:${fp ? '#fca5a5' : '#8fe9c7'};">${fp}</strong> ｜ Precision = <strong>${prec}%</strong> ｜ Recall = <strong>${rec}%</strong></div>`;
        };
        siftSl.addEventListener('input', updSift);
        document.getElementById('kb-sift-reset')?.addEventListener('click', () => { siftSl.value = '0.80'; updSift(); });
        updSift();
      }
      const d3Sl = document.getElementById('kb-3d-res');
      if (d3Sl) {
        const specs = [
          { label: '1280×720 (720p)', px: 921600, tiles: 3600 },
          { label: '1920×1080 (1080p)', px: 2073600, tiles: 8160 },
          { label: '3840×2160 (4K)', px: 8294400, tiles: 32400 }
        ];
        const upd3d = () => {
          const s = specs[parseInt(d3Sl.value, 10) - 1];
          document.getElementById('kb-3d-res-v').textContent = s.label;
          const mlpCalls = ((s.px * 128) / 1e8).toFixed(2);
          document.getElementById('kb-3d-out').innerHTML = `<div>• <strong>NeRF 隐式体渲染工作量（教学设定每像素 128 次采样）</strong>：${(s.px/1e6).toFixed(2)}M 像素 × 128 = <strong style="color:#fca5a5;">${mlpCalls} 亿次</strong> MLP 前向查询（权重仅数 MB，但逐像素射线查询开销极高）。</div><div>• <strong>3DGS 瓦片光栅化工作量</strong>：<strong style="color:#8fe9c7;">0 次</strong>神经网络前向查询，仅需将投影高斯分派至 ${s.tiles.toLocaleString()} 个 16×16 屏幕瓦片并按深度排序执行 α 混合（需数百 MB 显存）。</div>`;
        };
        d3Sl.addEventListener('input', upd3d);
        document.getElementById('kb-3d-reset')?.addEventListener('click', () => { d3Sl.value = '2'; upd3d(); });
        upd3d();
      }
      const bmSl = document.getElementById('kb-bm25-tf');
      if (bmSl) {
        const updBm = () => {
          const tf = parseInt(bmSl.value, 10);
          document.getElementById('kb-bm25-tf-v').textContent = String(tf);
          const bm25 = 2.0 * (tf * 2.2) / (tf + 1.2);
          const linear = 2.0 * tf;
          document.getElementById('kb-bm25-out').innerHTML = `<div>• <strong>BM25 饱和得分</strong>：<strong style="color:#8fe9c7;">${bm25.toFixed(3)}</strong> / 理论上限 4.400</div><div>• <strong>朴素线性 TF×IDF</strong>：<strong style="color:#fca5a5;">${linear.toFixed(1)}</strong>（无上限膨胀）</div>`;
        };
        bmSl.addEventListener('input', updBm);
        document.getElementById('kb-bm25-reset')?.addEventListener('click', () => { bmSl.value = '3'; updBm(); });
        updBm();
      }
      const ctxSl = document.getElementById('kb-ctx-ret');
      if (ctxSl) {
        const updCtx = () => {
          const ret = parseInt(ctxSl.value, 10);
          document.getElementById('kb-ctx-ret-v').textContent = String(ret);
          const perTurn = 300 + ret;
          const maxTurns = Math.floor(24672 / perTurn);
          const status = maxTurns < 6 ? '<strong style="color:#fca5a5;">极易爆仓（需立即启用 Harness 摘要裁剪）</strong>' : '<strong style="color:#8fe9c7;">预算健康（支撑长程多步推理）</strong>';
          document.getElementById('kb-ctx-out').innerHTML = `<div>• 每轮总消耗：300 (思考/动作) + ${ret} (工具返回) = <strong>${perTurn}</strong> Tokens</div><div>• 32K 窗口安全轮数上限：<strong>${maxTurns} 轮</strong> ｜ 状态：${status}</div>`;
        };
        ctxSl.addEventListener('input', updCtx);
        document.getElementById('kb-ctx-reset')?.addEventListener('click', () => { ctxSl.value = '6000'; updCtx(); });
        updCtx();
      }
      const clipSl = document.getElementById('kb-clip-t');
      if (clipSl) {
        const sims = [
          { label: 'a photo of a dog.', s: 0.28 },
          { label: 'a photo of a cat.', s: 0.14 },
          { label: 'a photo of a car.', s: 0.06 }
        ];
        const updClip = () => {
          const invT = parseInt(clipSl.value, 10);
          document.getElementById('kb-clip-t-v').textContent = String(invT);
          const exps = sims.map(x => Math.exp(invT * x.s));
          const sumE = exps.reduce((a, b) => a + b, 0);
          const probs = sims.map((x, i) => ({ ...x, p: (exps[i] / sumE) * 100 }));
          document.getElementById('kb-clip-out').innerHTML = probs.map(x =>
            `<div>• <code>"${x.label}"</code> (cos=${x.s.toFixed(2)}) → Softmax 概率：<strong style="color:${x.s === 0.28 ? '#8fe9c7' : '#cbd5e1'};">${x.p.toFixed(1)}%</strong></div>`
          ).join('');
        };
        clipSl.addEventListener('input', updClip);
        document.getElementById('kb-clip-reset')?.addEventListener('click', () => { clipSl.value = '20'; updClip(); });
        updClip();
      }
      const subSl = document.getElementById('kb-sub-d');
      const subL2 = document.getElementById('kb-sub-l2');
      if (subSl) {
        const updSub = () => {
          const d = parseFloat(subSl.value);
          const l2On = subL2 ? subL2.checked : true;
          document.getElementById('kb-sub-d-v').textContent = d.toFixed(2);
          const danger = d < 0.40;
          let out = '';
          if (danger) {
            out = `<div>• 仲裁结果：<strong style="color:#fca5a5;">L0 避障反射抢占 (u_out = TurnLeft)</strong> ｜ 本实验自设规则切断 L1/L2 指令</div><div>• 特点：无需等待中央符号世界模型重规划，低层安全反射直接接管电机。</div>`;
          } else if (l2On) {
            out = `<div>• 仲裁结果：<strong style="color:#8fe9c7;">L2 探索行为主导 (u_out = HeadToDoor)</strong> ｜ 通过 S 门覆盖 L1 漫游</div><div>• 安全裕度：距离阈值尚有 ${(d - 0.40).toFixed(2)} m，L0 保持静默待命。</div>`;
          } else {
            out = `<div>• 仲裁结果：<strong style="color:#93c5fd;">L1 漫游获得控制 (u_out = Forward 0.5m/s)</strong> ｜ L2 未启用，L1 独立运行</div><div>• 渐进可退化性：即便关闭或移除高层 L2，底层 L0/L1 依然维持安全漫游。</div>`;
          }
          document.getElementById('kb-sub-out').innerHTML = out;
        };
        subSl.addEventListener('input', updSub);
        subL2?.addEventListener('change', updSub);
        document.getElementById('kb-sub-reset')?.addEventListener('click', () => { subSl.value = '0.80'; if (subL2) subL2.checked = true; updSub(); });
        updSub();
      }
      const slamSl = document.getElementById('kb-slam-r');
      if (slamSl) {
        const updSlam = () => {
          const R = parseFloat(slamSl.value);
          document.getElementById('kb-slam-r-v').textContent = R.toFixed(2);
          const Ppred = 0.40;
          const K = Ppred / (Ppred + R);
          const xpost = 10.0 + K * (9.7 - 10.0);
          const Ppost = (1 - K) * Ppred;
          const red = (K * 100).toFixed(1);
          document.getElementById('kb-slam-out').innerHTML = `<div>• 卡尔曼增益 K = <strong>${K.toFixed(3)}</strong> ｜ 更新后位姿 x̂_post = <strong style="color:#8fe9c7;">${xpost.toFixed(3)} m</strong></div><div>• 更新后方差 P_post = <strong>${Ppost.toFixed(3)} m²</strong>（位置估计方差降低 <strong>${red}%</strong>；完整 SLAM 还将联合更新未知路标坐标）</div>`;
        };
        slamSl.addEventListener('input', updSlam);
        document.getElementById('kb-slam-reset')?.addEventListener('click', () => { slamSl.value = '0.10'; updSlam(); });
        updSlam();
      }
      const flashSl = document.getElementById('kb-flash-n');
      if (flashSl) {
        const updFlash = () => {
          const N = parseInt(flashSl.value, 10);
          document.getElementById('kb-flash-n-v').textContent = String(N);
          const stdGB = (32 * 8 * 2 * N * N * 2) / (1024 * 1024 * 1024);
          const flashMB = (32 * 8 * N * 4) / (1024 * 1024);
          const status = stdGB > 24 ? '<strong style="color:#fca5a5;">超出假设 24 GiB 显存预算</strong>' : '<strong style="color:#fde68a;">仍在 24 GiB 预算内但挤压 Batch 空间</strong>';
          document.getElementById('kb-flash-out').innerHTML = `<div>• 标准注意力 S, P 中间矩阵：<strong>${stdGB.toFixed(2)} GiB</strong> ｜ ${status}</div><div>• FlashAttention 每行 FP32 统计量：<strong style="color:#8fe9c7;">${flashMB.toFixed(2)} MiB</strong>（省去完整注意力矩阵的 HBM 读写）</div>`;
        };
        flashSl.addEventListener('input', updFlash);
        document.getElementById('kb-flash-reset')?.addEventListener('click', () => { flashSl.value = '4096'; updFlash(); });
        updFlash();
      }
      const saeSl = document.getElementById('kb-sae-k');
      if (saeSl) {
        const xVec = [3.0, 4.0, 1.2, 0.6];
        const atoms = [
          { f: 5.0, d: [0.6, 0.8, 0, 0] },
          { f: 1.2, d: [0, 0, 1, 0] },
          { f: 0.6, d: [0, 0, 0, 1] },
          { f: 0.0, d: [0.8, -0.6, 0, 0] }
        ];
        const xNorm2 = xVec.reduce((s, v) => s + v * v, 0);
        const updSae = () => {
          const k = parseInt(saeSl.value, 10);
          document.getElementById('kb-sae-k-v').textContent = String(k);
          const xHat = [0, 0, 0, 0];
          for (let i = 0; i < k; i++) {
            for (let j = 0; j < 4; j++) xHat[j] += atoms[i].f * atoms[i].d[j];
          }
          const l2Err = xVec.reduce((s, v, j) => s + (v - xHat[j]) * (v - xHat[j]), 0);
          const relErr = (l2Err / xNorm2) * 100;
          const activeCount = atoms.slice(0, k).filter(a => a.f > 0).length;
          document.getElementById('kb-sae-out').innerHTML = `<div>• 实际保留非零特征数 (L0)：<strong>${activeCount}</strong> ｜ 重构向量 x̂ = [${xHat.map(v => v.toFixed(1)).join(', ')}]</div><div>• 实际 L2 重构残差 ||x − x̂||₂² = <strong style="color:#8fe9c7;">${l2Err.toFixed(2)}</strong>（占原能量 ${relErr.toFixed(2)}%）</div>`;
        };
        saeSl.addEventListener('input', updSae);
        document.getElementById('kb-sae-reset')?.addEventListener('click', () => { saeSl.value = '2'; updSae(); });
        updSae();
      }
      const btnMlm = document.getElementById('kb-mode-mlm');
      const btnClm = document.getElementById('kb-mode-clm');
      if (btnMlm && btnClm) {
        const renderMask = (mode) => {
          const isMlm = mode === 'mlm';
          btnMlm.style.borderColor = isMlm ? '#8fe9c7' : '#334155';
          btnMlm.style.color = isMlm ? '#8fe9c7' : '#cbd5e1';
          btnClm.style.borderColor = !isMlm ? '#82c4ff' : '#334155';
          btnClm.style.color = !isMlm ? '#82c4ff' : '#cbd5e1';
          document.getElementById('kb-mlm-clm-out').innerHTML = isMlm
            ? `<div><strong style="color:#8fe9c7;">BERT 双向掩码 (MLM)</strong>：全部 4×4 格子均允许互相注意（全绿），损失在全部选中的 15% 预测位置计算（包括 80% <code>[MASK]</code>、10% 随机词与 10% 保持原词位置），专精双侧语境理解。</div>`
            : `<div><strong style="color:#82c4ff;">GPT 因果自回归 (CLM)</strong>：仅下三角（j ≤ i）可见、上三角屏蔽为 −∞，每步只看前文并在全部位置预测下一词，天然统一生成与上下文学习。</div>`;
          const svg = document.getElementById('kb-mlm-clm-svg');
          if (svg) {
            const words = ['猫','追','鱼','跑'];
            let html = '';
            for (let i = 0; i < 4; i++) {
              html += `<text x="14" y="${38 + i*24}" fill="#94a3b8" font-size="10">${words[i]}</text>`;
              html += `<text x="${40 + i*26}" y="18" text-anchor="middle" fill="#94a3b8" font-size="10">${words[i]}</text>`;
              for (let j = 0; j < 4; j++) {
                const vis = isMlm ? true : (j <= i);
                html += `<rect x="${28 + j*26}" y="${24 + i*24}" width="22" height="20" rx="3" fill="${vis ? (isMlm ? '#0d3b2e' : '#132544') : '#1e1b2e'}" stroke="${vis ? (isMlm ? '#8fe9c7' : '#82c4ff') : '#475569'}" stroke-width="1"/>`;
                html += `<text x="${39 + j*26}" y="${38 + i*24}" text-anchor="middle" fill="${vis ? '#fff' : '#64748b'}" font-size="9">${vis ? '✓' : '×'}</text>`;
              }
            }
            html += `<text x="80" y="132" text-anchor="middle" fill="#94a3b8" font-size="8.5">${isMlm ? '双向全可见' : '下三角因果可见'}</text>`;
            svg.innerHTML = html;
          }
        };
        btnMlm.addEventListener('click', () => renderMask('mlm'));
        btnClm.addEventListener('click', () => renderMask('clm'));
        renderMask('mlm');
      }

      const uctSlider = document.getElementById('kb-uct-c');
      if (uctSlider) {
        const lnN = Math.log(100);
        const updUct = () => {
          const c = parseFloat(uctSlider.value);
          document.getElementById('kb-uct-c-v').textContent = c.toFixed(2);
          const uA = 0.70 + c * Math.sqrt(lnN / 64);
          const uB = 0.45 + c * Math.sqrt(lnN / 4);
          const pickB = uB > uA;
          document.getElementById('kb-uct-out').innerHTML =
            `<div>分支甲 (n=64, 胜率 0.70)：UCT = 0.70 + ${c.toFixed(2)}×0.268 = <strong style="color:${!pickB ? '#8fe9c7' : '#cbd5e1'}">${uA.toFixed(3)}</strong></div>` +
            `<div style="margin-top:3px;">分支乙 (n=4, 胜率 0.45)：UCT = 0.45 + ${c.toFixed(2)}×1.073 = <strong style="color:${pickB ? '#8fe9c7' : '#cbd5e1'}">${uB.toFixed(3)}</strong></div>` +
            `<div style="margin-top:5px;padding-top:4px;border-top:1px solid #1e293b;">决策转向：<strong style="color:#ffdfae;">${pickB ? '优先探索少访问的分支乙（探索压过胜率差）' : '继续利用高胜率的分支甲'}</strong></div>`;
        };
        uctSlider.addEventListener('input', updUct);
        const rstUct = document.getElementById('kb-uct-reset');
        if (rstUct) rstUct.addEventListener('click', () => { uctSlider.value = '0.5'; updUct(); });
        updUct();
      }

      const percCanvas = document.getElementById('kb-perc-canvas');
      if (percCanvas) {
        let mode = 'lin';
        let w = [0, 0];
        let b = 0;
        let stepCount = 0;
        const datasets = {
          lin: [
            { x: [1.0, 1.5], y: 1 },
            { x: [2.0, 1.0], y: 1 },
            { x: [-1.5, -1.0], y: -1 },
            { x: [-1.0, -2.0], y: -1 }
          ],
          xor: [
            { x: [-1, -1], y: -1 },
            { x: [1, 1], y: -1 },
            { x: [-1, 1], y: 1 },
            { x: [1, -1], y: 1 }
          ]
        };
        const renderPerc = () => {
          const pts = datasets[mode];
          const ctx = percCanvas.getContext('2d');
          ctx.clearRect(0, 0, percCanvas.width, percCanvas.height);
          const cx = percCanvas.width / 2, cy = percCanvas.height / 2, scale = 36;
          ctx.strokeStyle = '#1e293b';
          ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(percCanvas.width, cy); ctx.moveTo(cx, 0); ctx.lineTo(cx, percCanvas.height); ctx.stroke();
          if (Math.abs(w[1]) > 1e-4) {
            const x1 = -3, x2 = 3;
            const y1 = (-w[0] * x1 - b) / w[1];
            const y2 = (-w[0] * x2 - b) / w[1];
            ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2;
            ctx.beginPath(); ctx.moveTo(cx + x1 * scale, cy - y1 * scale); ctx.lineTo(cx + x2 * scale, cy - y2 * scale); ctx.stroke();
          } else if (Math.abs(w[0]) > 1e-4) {
            const xVal = -b / w[0];
            ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2;
            ctx.beginPath(); ctx.moveTo(cx + xVal * scale, 0); ctx.lineTo(cx + xVal * scale, percCanvas.height); ctx.stroke();
          }
          let errCnt = 0;
          pts.forEach(p => {
            const z = w[0] * p.x[0] + w[1] * p.x[1] + b;
            const pred = z >= 0 ? 1 : -1;
            if (pred !== p.y) errCnt++;
            ctx.fillStyle = p.y > 0 ? '#38bdf8' : '#f472b6';
            ctx.beginPath(); ctx.arc(cx + p.x[0] * scale, cy - p.x[1] * scale, 5.5, 0, Math.PI * 2); ctx.fill();
          });
          document.getElementById('kb-perc-out').innerHTML =
            `<div>模式：<strong>${mode === 'lin' ? '线性可分点集' : 'XOR 异或四点'}</strong> · 已更新 <strong>${stepCount}</strong> 步</div>` +
            `<div style="margin-top:4px;">当前权重 w = [${w[0].toFixed(2)}, ${w[1].toFixed(2)}]，偏置 b = ${b.toFixed(2)}</div>` +
            `<div style="margin-top:4px;color:${errCnt === 0 ? '#8fe9c7' : '#fbbf24'};">当前误分类点数：<strong>${errCnt} / ${pts.length}</strong>${mode === 'xor' && stepCount >= 4 ? '（单层直线在 XOR 上无法全对）' : ''}</div>`;
        };
        const doPercStep = () => {
          const pts = datasets[mode];
          stepCount++;
          for (const p of pts) {
            const z = w[0] * p.x[0] + w[1] * p.x[1] + b;
            const pred = z >= 0 ? 1 : -1;
            if (pred !== p.y) {
              const eta = 0.5;
              w[0] += eta * p.y * p.x[0];
              w[1] += eta * p.y * p.x[1];
              b += eta * p.y;
              renderPerc();
              return;
            }
          }
          renderPerc();
        };
        const resetPerc = () => { w = [0, 0]; b = 0; stepCount = 0; renderPerc(); };
        document.getElementById('kb-perc-mode-lin').addEventListener('click', () => { mode = 'lin'; resetPerc(); });
        document.getElementById('kb-perc-mode-xor').addEventListener('click', () => { mode = 'xor'; resetPerc(); });
        document.getElementById('kb-perc-step').addEventListener('click', doPercStep);
        document.getElementById('kb-perc-reset').addEventListener('click', resetPerc);
        renderPerc();
      }

      const memBtns = document.querySelectorAll('.kb-mem-stage-btn');
      if (memBtns.length > 0) {
        const stageInfo = {
          save_only: {
            title: '① 只保存（类似 MemGPT 分页存盘，未做冲突覆盖与时间标注）',
            q1: '写周报时可能混用中文模板或受旧偏好干扰。',
            q2: '只能翻出原始碎片，难以清晰区分“哪次是上个月、哪次是今天”。',
            risk: '解决了“放不下就丢”的存盘问题，但缺少时间与版本优先级。'
          },
          relevance: {
            title: '② 按相关性检索（LongMemEval 知识更新与时间推理考题暴露的痛点）',
            q1: '检索“周报语言”同时召回“10月用中文”与“11月改日文”，相似度相近时易选错。',
            q2: '两条记录都提到“语言”，容易把时间线搞混或顺着提示编造。',
            risk: '凸显纯相似度检索在“知识更新（Knowledge Update）”与“时间推理”上的衰减。'
          },
          time_aware: {
            title: '③ 按时间判断（Sleep-time Compute 交互间隙预整理状态与时间线）',
            q1: '离线预整理标记最新状态为“日文”，本次起草周报准确使用日文。',
            q2: '依据时间戳索引定位 10 月记录，回答“上个月使用的是中文”。',
            risk: '提前在空闲期理清状态变更，降低在线提问时的延迟与算力负担。'
          },
          reconcile: {
            title: '④ 回查原文纠错（Anthropic Dreaming 2026 后台回看原始会话与笔记纠错）',
            q1: '若早期笔记漏记或误记了偏好变更，后台回看原始会话日志纠正笔记后，本次稳定输出日文。',
            q2: '保留历史变更记录并核对原始对话，准确回答“上个月用中文，本月起改用日文”。',
            risk: '通过“回看原始会话 + 对比现有笔记”净化长期记忆，避免旧错固化。'
          }
        };
        const showMem = (key) => {
          const info = stageInfo[key] || stageInfo.reconcile;
          memBtns.forEach(btn => {
            const active = btn.dataset.stage === key;
            btn.style.borderColor = active ? '#82c4ff' : '';
            btn.style.color = active ? '#fff' : '';
          });
          document.getElementById('kb-mem-out').innerHTML =
            `<div style="color:#8fe9c7;font-weight:700;">${info.title}</div>` +
            `<div style="margin-top:5px;"><strong>本次写周报：</strong>${info.q1}</div>` +
            `<div style="margin-top:3px;"><strong>追问“上个月用什么语言”：</strong>${info.q2}</div>` +
            `<div style="margin-top:5px;color:#fbbf24;"><strong>机制说明：</strong>${info.risk}</div>`;
        };
        memBtns.forEach(btn => btn.addEventListener('click', () => showMem(btn.dataset.stage)));
        const rstMem = document.getElementById('kb-mem-reset');
        if (rstMem) rstMem.addEventListener('click', () => showMem('time_aware'));
        showMem('time_aware');
      }
    } else if (pEntities.length) {
      const storySections = pEntities.map((ent, idx) => `
        <div class="kb-story-sec">
          <div style="font-size:12px;color:#a9ccff;">第 ${idx + 1} 节 · ${ent.year || ''} · ${ent.domain_name}</div>
          <h4 style="margin:4px 0 6px;font-size:16px;color:#fff;">${ent.name}</h4>
          <p style="font-size:13.5px;color:#cbd5e1;"><strong>当时卡在了哪里：</strong>${formatBold(ent.problem_origin || '')}</p>
          <p style="font-size:13.5px;color:#e2e8f0;"><strong>它是怎么破局的：</strong>${formatBold(ent.core_mechanism || '')}</p>
        </div>
      `).join('');
      storyEl.innerHTML = `<h3 style="margin-top:0;">${planet.name}：技术演进长文</h3>${storySections}`;
    } else {
      storyEl.innerHTML = '<p style="color:#94a3b8;">该行星暂无已入库的长文与交互实验数据。</p>';
    }

    // 底部五维分布 & 遗留瓶颈雷达（支持按维度点击跳转到对应技术节点）
    const dimCounts = {};
    const dimEntities = {};
    Object.keys(DIM_NAMES).forEach(k => { dimCounts[k] = 0; dimEntities[k] = []; });
    pEntities.forEach(e => (e.dimensions || []).forEach(d => {
      dimCounts[d.dimension] = (dimCounts[d.dimension] || 0) + 1;
      if (!dimEntities[d.dimension].some(x => x.id === e.id)) {
        dimEntities[d.dimension].push({ id: e.id, name: e.name });
      }
    }));
    const maxDim = Math.max(1, ...Object.values(dimCounts));

    document.getElementById('kb-pv-dims').innerHTML = `
      <h3>五维改造重心分布（点击节点标签可横向对比并跳转查看）</h3>
      <div class="kb-dim-bar-wrap">
        ${Object.entries(DIM_NAMES).map(([k, label]) => `
          <div class="kb-dim-item">
            <div style="display:flex;justify-content:space-between;"><span>${label}</span><strong>${dimCounts[k]}</strong></div>
            <div class="kb-bar-bg"><div class="kb-bar-fill" style="width:${Math.round((dimCounts[k] / maxDim) * 100)}%"></div></div>
            ${dimEntities[k].length ? `<div style="margin-top:7px;display:flex;flex-wrap:wrap;gap:4px;">${dimEntities[k].map(x => `<button type="button" class="kb-rel-chip" style="margin:0;padding:2px 7px;font-size:11px;" onclick="window.kbFocusNodeInTree('${x.id}')">${x.name}</button>`).join('')}</div>` : ''}
          </div>
        `).join('')}
      </div>
    `;

    const bnItems = pEntities.filter(e => e.known_bottlenecks).map(e => `
      <li style="margin-bottom:6px;font-size:12.5px;color:#e2e8f0;">
        <strong style="color:#ffd099;">${e.name}：</strong>${e.known_bottlenecks}
      </li>
    `).join('');
    document.getElementById('kb-pv-bottlenecks').innerHTML = `
      <h3>遗留瓶颈雷达（未来探查器对比锚点）</h3>
      ${bnItems ? `<ul style="margin:0;padding-left:18px;">${bnItems}</ul>` : '<p style="font-size:12.5px;color:#94a3b8;">暂无已录入的遗留瓶颈。</p>'}
    `;

    for (const container of storyEl.querySelectorAll('[data-symbol-workshop]')) {
      const chapter = planetStory.chapters.find(item => item.id === container.dataset.symbolWorkshop);
      mountSymbolWorkshop(container, chapter.presentation.symbolic_workshop);
    }

    for (const container of storyEl.querySelectorAll('[data-transfer-relation]')) {
      const relation = KB.relations.find(item => item.id === container.dataset.transferRelation);
      mountTransferDemo(container, relationDemo(relation));
    }

    switchTab('map');
    const pv = document.getElementById('kb-planet-view');
    pv.hidden = false;
    const stageEl = document.getElementById('stage');
    if (stageEl) stageEl.setAttribute('inert', '');
    window.__kbPlanetOverlayOpen = true;
    if (typeof window.refresh === 'function') window.refresh();
    const backBtn = document.getElementById('kb-pv-back');
    if (backBtn) backBtn.focus({ preventScroll: true });
  }

  function closeDetailPanel() {
    const mapGrid = document.getElementById('kb-pv-content-map');
    const dEl = document.getElementById('kb-pv-detail');
    if (mapGrid) { mapGrid.classList.remove('has-detail'); mapGrid.classList.remove('wide-detail'); }
    if (dEl) dEl.hidden = true;
    document.querySelectorAll('#kb-pv-tree .kb-l2-node').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('#kb-pv-tree .kb-l2-edge-g').forEach(g => g.classList.remove('active'));
  }

  function showDetailPanel(html) {
    const mapGrid = document.getElementById('kb-pv-content-map');
    const dEl = document.getElementById('kb-pv-detail');
    if (!dEl || !mapGrid) return;
    const isWide = mapGrid.classList.contains('wide-detail');
    dEl.innerHTML = `<div style="float:right;display:flex;gap:6px;align-items:center;"><button type="button" id="kb-detail-wide" class="kb-pv-back" style="padding:2px 8px;font-size:12px;">${isWide ? '还原旁栏' : '宽屏阅读'}</button><button type="button" id="kb-detail-close" class="kb-pv-back" style="padding:2px 8px;font-size:12px;">收起</button></div>` + html;
    const wideBtn = document.getElementById('kb-detail-wide');
    if (wideBtn) wideBtn.addEventListener('click', () => {
      const nowWide = mapGrid.classList.toggle('wide-detail');
      wideBtn.textContent = nowWide ? '还原旁栏' : '宽屏阅读';
    });
    const closeBtn = document.getElementById('kb-detail-close');
    if (closeBtn) closeBtn.addEventListener('click', closeDetailPanel);
    const subBtns = Array.from(dEl.querySelectorAll('.kb-subtab'));
    const activateSub = (target) => {
      subBtns.forEach(b => {
        const act = b.dataset.subtab === target;
        b.classList.toggle('active', act);
        b.setAttribute('aria-selected', String(act));
      });
      dEl.querySelectorAll('.kb-subpane').forEach(pane => { pane.hidden = pane.dataset.subpane !== target; });
    };
    subBtns.forEach((btn, idx) => {
      btn.addEventListener('click', () => activateSub(btn.dataset.subtab));
      btn.addEventListener('keydown', (ev) => {
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
          ev.preventDefault();
          const nextIdx = (idx + (ev.key === 'ArrowRight' ? 1 : subBtns.length - 1)) % subBtns.length;
          subBtns[nextIdx].focus();
          activateSub(subBtns[nextIdx].dataset.subtab);
        }
      });
    });
    mapGrid.classList.add('has-detail');
    dEl.hidden = false;
    renderMath(dEl);
  }

  function selectDetailEntity(entId) {
    const ent = KB.entities.find(e => e.id === entId);
    if (!ent) return;
    document.querySelectorAll('#kb-pv-tree .kb-l2-node').forEach(b => {
      b.classList.toggle('active', b.dataset.entId === entId);
    });
    document.querySelectorAll('#kb-pv-tree .kb-l2-edge-g').forEach(g => g.classList.remove('active'));
    showDetailPanel(renderEntityDetailHtml(ent));
  }

  function closePlanetView() {
    window._kbCrossReturnCtx = null;
    document.getElementById('kb-planet-view').hidden = true;
    const stageEl = document.getElementById('stage');
    if (stageEl) stageEl.removeAttribute('inert');
    window.__kbPlanetOverlayOpen = false;
    if (typeof window.refresh === 'function') window.refresh();
    if (lastPlanetTriggerEl && typeof lastPlanetTriggerEl.focus === 'function') {
      lastPlanetTriggerEl.focus({ preventScroll: true });
    }
  }

  function switchTab(tabName) {
    const isMap = tabName === 'map';
    const tabMap = document.getElementById('kb-tab-map');
    const tabStory = document.getElementById('kb-tab-story');
    tabMap.classList.toggle('active', isMap);
    tabMap.setAttribute('aria-selected', String(isMap));
    tabStory.classList.toggle('active', !isMap);
    tabStory.setAttribute('aria-selected', String(!isMap));
    document.getElementById('kb-pv-content-map').hidden = !isMap;
    document.getElementById('kb-pv-content-story').hidden = isMap;
  }

  const ghBackBtn = document.getElementById('kb-gh-back');
  if (ghBackBtn) {
    ghBackBtn.addEventListener('click', () => {
      const ghView = document.getElementById('kb-general-history-view');
      if (ghView) ghView.hidden = true;
      const stageEl = document.getElementById('stage');
      if (stageEl) stageEl.removeAttribute('inert');
      window.__kbPlanetOverlayOpen = false;
      if (typeof window.refresh === 'function') window.refresh();
    });
  }
  document.getElementById('kb-pv-back').addEventListener('click', closePlanetView);
  document.getElementById('kb-toggle-radar').addEventListener('click', () => {
    const row = document.getElementById('kb-pv-radar-row');
    const btn = document.getElementById('kb-toggle-radar');
    const willShow = row.hidden;
    row.hidden = !willShow;
    btn.textContent = willShow ? '收起本行星五维分布与遗留瓶颈汇总' : '展开本行星五维分布与遗留瓶颈汇总';
  });
  document.getElementById('kb-tab-map').addEventListener('click', () => switchTab('map'));
  document.getElementById('kb-tab-story').addEventListener('click', () => switchTab('story'));
  ['kb-tab-map', 'kb-tab-story'].forEach((tid, idx, arr) => {
    const el = document.getElementById(tid);
    if (!el) return;
    el.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
        ev.preventDefault();
        const nextId = arr[(idx + 1) % arr.length];
        const nextEl = document.getElementById(nextId);
        if (nextEl) { nextEl.focus(); nextEl.click(); }
      }
    });
  });

  window.addEventListener('keydown', (e) => {
    const pv = document.getElementById('kb-planet-view');
    if (e.key === 'Escape' && pv && !pv.hidden) {
      e.stopImmediatePropagation();
      const openEvidence = pv.querySelector('#kb-pv-content-story:not([hidden]) .kb-evidence-panel:not([hidden])');
      if (openEvidence) {
        closeStoryEvidence(openEvidence);
        return;
      }
      const dEl = document.getElementById('kb-pv-detail');
      const mapPane = document.getElementById('kb-pv-content-map');
      if (dEl && !dEl.hidden && mapPane && !mapPane.hidden) {
        closeDetailPanel();
      } else {
        closePlanetView();
      }
    }
  }, true);

  document.addEventListener('click', (ev) => {
    const storyEntry = ev.target.closest('button[data-story-entry]');
    if (storyEntry) {
      jumpToStoryEntry(storyEntry.dataset.storyEntry);
      return;
    }
    const evidenceTrigger = ev.target.closest('.kb-evidence-btn');
    if (evidenceTrigger) {
      const open = evidenceTrigger.getAttribute('aria-expanded') === 'false';
      for (const inactive of document.querySelectorAll('.kb-evidence-btn[aria-expanded="true"]')) {
        if (inactive !== evidenceTrigger) setEvidenceOpen(inactive, false);
      }
      setEvidenceOpen(evidenceTrigger, open);
      return;
    }
    const closeEvidence = ev.target.closest('.kb-evidence-close');
    if (closeEvidence) {
      closeStoryEvidence(closeEvidence.closest('.kb-evidence-panel'));
      return;
    }
    const ghBtn = ev.target.closest('#kb-open-general-history, .kb-open-general-history');
    if (ghBtn) {
      ev.preventDefault();
      const ghView = document.getElementById('kb-general-history-view');
      if (ghView) {
        ghView.hidden = false;
        const stageEl = document.getElementById('stage');
        if (stageEl) stageEl.setAttribute('inert', '');
        window.__kbPlanetOverlayOpen = true;
        if (typeof window.refresh === 'function') window.refresh();
      }
      return;
    }
    const dartLink = ev.target.closest('a.kb-dartmouth-entry, button.kb-dartmouth-entry');
    if (!dartLink) return;
    ev.preventDefault();
    const chId = dartLink.dataset.chapter || 'ch0_dartmouth_1955';
    openPlanetView('p1_origins_symbolic', '起源、符号与搜索规划', dartLink);
    window.kbJumpToStoryChapter(chId);
  });

  document.getElementById('report').addEventListener('click', (ev) => {
    const link = ev.target.closest('a.story-link[href="#kb-story-ch2_lang_mt_bridge"]');
    if (!link) return;
    ev.preventDefault();
    openPlanetView('p4_language_llm', '语言与大模型', link);
    window.kbJumpToStoryChapter('ch2_lang_mt_bridge');
  });

  const origOpenNode = window.openNode;
  if (typeof origOpenNode === 'function') {
    window.openNode = function (node, trigger) {
      const isTreeMode = !document.getElementById('return-stars').hidden;
      const isSecondClickOnFocusedPlanet =
        !isTreeMode &&
        trigger &&
        trigger.getAttribute('aria-pressed') === 'true' &&
        !document.getElementById('drawer').hidden &&
        resolvePlanetIdForNode(node.name) !== null;

      if (isSecondClickOnFocusedPlanet) {
        openPlanetView(resolvePlanetIdForNode(node.name), node.name, trigger);
        return;
      }

      origOpenNode.call(this, node, trigger);
      const rep = document.getElementById('report');
      if (!rep || !node) return;

      if (node.id === 'symbolic' || node.name === '符号推理与搜索' || node.name === '学科议程') {
        const dartBox = document.createElement('div');
        dartBox.style.cssText = 'margin:6px 0 10px;padding:8px 10px;border:1px solid #3c547a;border-radius:7px;background:#0d1b34;font-size:12px;';
        dartBox.innerHTML = `<div style="color:#ffdfae;font-weight:700;margin-bottom:5px;">历史起点专题 · 达特茅斯双日期入口</div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <a href="#kb-story-ch0_dartmouth_1955" class="kb-dartmouth-entry kb-enter-btn" data-chapter="ch0_dartmouth_1955" style="margin:0;padding:4px 9px;font-size:11.5px;text-decoration:none;">1955 年研究提案 →</a>
            <a href="#kb-story-ch0_dartmouth_1956" class="kb-dartmouth-entry kb-enter-btn" data-chapter="ch0_dartmouth_1956" style="margin:0;padding:4px 9px;font-size:11.5px;text-decoration:none;">1956 年暑期研讨 →</a>
          </div>`;
        const h2 = rep.querySelector('h2');
        if (h2 && h2.nextSibling) rep.insertBefore(dartBox, h2.nextSibling);
        else rep.appendChild(dartBox);
      }

      const pid = resolvePlanetIdForNode(node.name);
      if (!isTreeMode && pid) {
        const pEntCount = KB.entities.filter(e => e.planet_id === pid).length;
        const enterBtn = document.createElement('button');
        enterBtn.type = 'button';
        enterBtn.className = 'kb-enter-btn';
        enterBtn.textContent = pEntCount > 0
          ? `进入「${node.name}」行星详情界面（已入库 ${pEntCount} 项技术） →`
          : `查看「${node.name}」行星目录骨架（内容待扩充） →`;
        enterBtn.addEventListener('click', () => openPlanetView(pid, node.name, enterBtn));
        const h2 = rep.querySelector('h2');
        if (h2 && h2.nextSibling) rep.insertBefore(enterBtn, h2.nextSibling);
        else rep.appendChild(enterBtn);
      }

      const matches = matchEntitiesForNode(node.name);
      const TOPIC_OVERVIEWS = {
        '感知机': { planetId: 'p3_dl_arch', btnText: '阅读「感知机的起源」（深度学习导语） →', desc: '1958 年 Rosenblatt 提出感知机实现权重自动学习，但单层线性划分无法解决 XOR 问题，直接引出了多层网络与反向传播；完整故事见「深度学习与神经架构」导语与第一章。' },
        '推荐系统': { planetId: 'p2_ml_statistical', btnText: '进入「统计机器学习」行星总览 →', desc: '主题概览：涵盖协同过滤、矩阵分解与排序学习等经典推荐路线，属于「统计机器学习」与「信息检索（10.02）」交叉分支，目前保留为概览主题。' },
        '模仿学习': { planetId: 'p8_robotics_embodied', btnText: '进入「机器人与具身智能」行星 →', desc: '主题概览：通过专家示教轨迹（如行为克隆、DAgger）学习策略，是连接传统控制与 RT-2 等具身大模型轨迹微调的桥梁主题。' },
        '世界模型与控制': { planetId: 'p6_multimodal_world', btnText: '进入「多模态与生成世界」查看 DiT 与时空视频世界模型 →', desc: '主题概览：融合控制/规划预测与多模态时空生成（DiT / Video World Models），并衔接「机器人与具身智能（P8）」中的 VLA 动作推演。' }
      };
      if (matches.length > 0) {
        const wrap = document.createElement('div');
        wrap.style.cssText = 'margin-top:14px;padding-top:10px;border-top:1px solid #334664;';
        wrap.innerHTML = `<h3>知识库深层档案 (${matches.length} 条)</h3>`;
        matches.forEach(m => {
          const card = document.createElement('div');
          card.style.cssText = 'margin:6px 0 10px;padding:8px 10px;border:1px solid #2d3f5e;border-radius:6px;background:#0c172c;font-size:12px;';
          card.innerHTML = `<strong style="color:#ffdfae;">${m.name} (${m.year || ''})</strong> · [${m.domain_code}]<div style="margin-top:3px;color:#cbd5e1;">${m.core_mechanism || ''}</div>`;
          const goBtn = document.createElement('button');
          goBtn.type = 'button';
          goBtn.className = 'kb-enter-btn';
          goBtn.style.cssText = 'margin-top:8px;padding:4px 10px;font-size:11.5px;';
          goBtn.textContent = matches.length === 1 ? `打开「${m.name}」详细档案并高亮 →` : `进入「${m.name}」详情 →`;
          goBtn.addEventListener('click', () => {
            openPlanetView(m.planet_id, m.name, goBtn);
            window.kbFocusNodeInTree(m.id);
          });
          card.appendChild(goBtn);
          wrap.appendChild(card);
        });
        rep.appendChild(wrap);
      } else if (TOPIC_OVERVIEWS[node.name]) {
        const info = TOPIC_OVERVIEWS[node.name];
        const wrap = document.createElement('div');
        wrap.style.cssText = 'margin-top:14px;padding-top:10px;border-top:1px solid #334664;';
        wrap.innerHTML = `<h3>主题概览</h3><div style="margin:6px 0 10px;padding:8px 10px;border:1px solid #2d3f5e;border-radius:6px;background:#0c172c;font-size:12px;color:#cbd5e1;">${info.desc}</div>`;
        const goBtn = document.createElement('button');
        goBtn.type = 'button';
        goBtn.className = 'kb-enter-btn';
        goBtn.style.cssText = 'margin-top:4px;padding:5px 10px;font-size:11.5px;';
        goBtn.textContent = info.btnText;
        goBtn.addEventListener('click', () => {
          openPlanetView(info.planetId, node.name, goBtn);
          if (node.name === '感知机') switchTab('story');
        });
        wrap.appendChild(goBtn);
        rep.appendChild(wrap);
      }
    };
  }
})();
</script>
"""


def serialize_kb(payload: Dict[str, Any]) -> str:
    body = json.dumps(payload, ensure_ascii=False)
    return re.sub(r"<(?=/script)", r"\\u003c", body, flags=re.IGNORECASE)


def link_db_to_html(db_path: Path, template_path: Path, out_path: Path) -> None:
    if not db_path.is_file():
        raise FileNotFoundError(db_path)
    html_text = template_path.read_bytes().decode("utf-8")
    payload = extract_kb_payload(db_path)

    # The detail bridge requires the atlas shell and its navigation controls.
    required_ids = ("report", "drawer", "return-stars", "read-bridge")
    if any(not re.search(rf"""\bid=['"]{name}['"]""", html_text) for name in required_ids):
        raise ValueError("请选择包含星空与技术树的正式网页模板。")

    # Preserve the atlas shell and regenerate its managed runtime and styles.
    bridge = html_text.find('<script id="kb-sqlite-bridge">')
    if bridge != -1:
        script_end = html_text.index("</script>", bridge)
        data_match = re.search(r"(?m)^\s*const KB =\s*(?=\{)", html_text[bridge:script_end])
        if data_match is None:
            raise ValueError("已链接模板缺少知识库数据")
        start = bridge + data_match.end()
        previous_payload, _ = json.JSONDecoder().raw_decode(html_text[start:script_end])
        template_entities = {item["id"]: item for item in previous_payload["entities"]}
        display_order = {entity_id: index for index, entity_id in enumerate(template_entities)}
        payload["entities"].sort(key=lambda entity: display_order.get(entity["id"], len(display_order)))
        # Keep the original field order for existing cards when regenerating a linked template.
        for index, entity in enumerate(payload["entities"]):
            prior_fields = template_entities.get(entity["id"], {})
            ordered_fields = {field: entity[field] for field in prior_fields if field in entity}
            ordered_fields.update(entity)
            payload["entities"][index] = ordered_fields
        payload_json = serialize_kb(payload)
        managed_block = re.compile(
            r'(<script id="kb-sqlite-bridge">).*?</script>|'
            r'(<style id="kb-planet-view-style">).*?</style>',
            re.DOTALL,
        )
        current_bridge = BRIDGE_HTML_AND_JS.replace("__KB_PAYLOAD__", payload_json)
        current_blocks = {match.lastindex: match.group() for match in managed_block.finditer(current_bridge)}
        if sorted(match.lastindex for match in managed_block.finditer(html_text)) != sorted(current_blocks):
            raise ValueError("已链接模板的界面脚本或样式区不完整")
        linked_html = managed_block.sub(lambda match: current_blocks[match.lastindex], html_text)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(linked_html.encode("utf-8"))
        print(f"[OK] 已更新知识库数据 -> {out_path} ({len(payload['entities'])} 条技术实体)")
        return

    html_text = html_text.replace("story:'机器翻译怎样走到 Transformer.html'", "story:'#kb-story-ch2_lang_mt_bridge'", 1)
    old_ideas_tail = "['evaluation','现场任务评测',2,88,92,'用能否完成任务、耗时和人工复核检查系统表现。',92,47,'2020 年代'],"
    new_ideas_tail = old_ideas_tail + "\n  ['infra_gov','底座、评测与社会治理',3,85,73,'涵盖数据集、算力系统、真实评测、可解释性与风险治理底座。',92,70,'2009–2025'],"
    if old_ideas_tail in html_text and "['infra_gov'," not in html_text:
        html_text = html_text.replace(old_ideas_tail, new_ideas_tail, 1)
    html_text = html_text.replace("['sense','多模态学习',2,62,88,", "['sense','多模态学习',3,16,73,", 1)
    html_text = html_text.replace("['sense','计算机视觉',", "['sense','视觉与听觉',", 1)
    html_text = html_text.replace("['llm','预训练与基础模型',", "['llm','语言与大模型',", 1)
    if "infra_gov:'system'" not in html_text:
        html_text = html_text.replace("robot:'action',evaluation:'system',", "robot:'action',evaluation:'system',infra_gov:'system',", 1)
    old_systems = """const systems = [
  [10.5,26,'符号推理与搜索',['学科议程','启发式搜索','不确定性推理','自动规划','知识图谱','专家系统']],
  [30.2,26,'统计机器学习',['概率图模型','支持向量机','树与集成学习','推荐系统','统计机器翻译','因果学习']],
  [50,26,'深度学习革命',['感知机','反向传播','优化与正则化','卷积神经网络','循环网络／LSTM','GPU 与分布式训练','数据集与基准']],
  [69.8,26,'计算机视觉',['生成对抗网络','扩散生成','多模态学习']],
  [89.5,26,'Transformer',['词向量与嵌入','语音识别与合成']],
  [16,73,'强化学习',['学习与树搜索','多智能体系统']],
  [39,73,'具身智能',['模仿学习','世界模型与控制']],
  [62,73,'预训练与基础模型',['半监督与自监督','后训练与人类反馈']],
  [85,73,'智能体与工具',['检索增强生成','跨会话记忆','解释性与安全','现场任务评测']],
]"""
    new_systems = """const systems = [
  [10.5,26,'符号推理与搜索',['学科议程','启发式搜索','不确定性推理','自动规划','知识图谱','专家系统','学习与树搜索']],
  [30.2,26,'统计机器学习',['概率图模型','支持向量机','树与集成学习','推荐系统','因果学习','强化学习']],
  [50,26,'深度学习革命',['感知机','反向传播','优化与正则化','卷积神经网络','循环网络／LSTM','Transformer']],
  [69.8,26,'语言与大模型',['半监督与自监督','词向量与嵌入','统计机器翻译','后训练与人类反馈']],
  [89.5,26,'视觉与听觉',['生成对抗网络','扩散生成','语音识别与合成']],
  [16,73,'多模态学习',['世界模型与控制']],
  [39,73,'智能体与工具',['检索增强生成','跨会话记忆','多智能体系统']],
  [62,73,'具身智能',['模仿学习']],
  [85,73,'底座、评测与社会治理',['数据集与基准','GPU 与分布式训练','解释性与安全','现场任务评测']],
]"""
    if old_systems in html_text:
        html_text = html_text.replace(old_systems, new_systems, 1)
    payload_json = serialize_kb(payload)
    injected = BRIDGE_HTML_AND_JS.replace("__KB_PAYLOAD__", payload_json)

    if "</body>" not in html_text:
        raise ValueError("模板 HTML 中未找到 </body> 标签")

    html_text = html_text.replace(
        "orbitsRunning=raw<.04 && !reduceMotion.matches;",
        "orbitsRunning=raw<.04 && !reduceMotion.matches && !window.__kbPlanetOverlayOpen;",
        1,
    )
    gh_btn_html = '<button type="button" id="kb-open-general-history" style="padding:3px 9px;border:1px solid #82c4ff;border-radius:6px;background:#172e54;color:#fff;font-size:11.5px;font-weight:600;">📖 1950—2026 总体技术史与证据索引</button>'
    if 'id="kb-open-general-history"' not in html_text and '<select id="planet-filter"' in html_text:
        html_text = html_text.replace('<select id="planet-filter"', gh_btn_html + '\n          <select id="planet-filter"', 1)
    linked_html = html_text.replace("</body>", injected + "\n</body>", 1)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(linked_html, encoding="utf-8")
    print(f"[OK] 已生成含「L2 泳道式横向技术树」的链接版网页 -> {out_path} ({len(payload['entities'])} 条技术实体)")


def main() -> None:
    parser = argparse.ArgumentParser(description="将 SQLite 知识库链接至原版《AI技术演化_星空与技术树.html》")
    parser.add_argument("--db", type=Path, default=Path("ai_knowledge.db") if Path("ai_knowledge.db").is_file() else Path("test_ml_full.db"))
    parser.add_argument("--template", type=Path, default=Path("AI技术演化_星空与技术树.html") if Path("AI技术演化_星空与技术树.html").is_file() else Path("AI技术演化_星空与技术树_linked.html"))
    parser.add_argument("--out", type=Path, default=Path("AI技术演化_星空与技术树_linked.html"))
    args = parser.parse_args()
    link_db_to_html(args.db, args.template, args.out)


if __name__ == "__main__":
    main()
