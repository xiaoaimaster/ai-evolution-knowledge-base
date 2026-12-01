#!/usr/bin/env python3
"""
将《AI领域知识分类总目录_v0.2.md》中的 9 颗主行星与 17 个一级（及二三级）领域
幂等灌入 SQLite 数据库。

用法:
    python3 init_taxonomy_db.py \
        --schema ai_knowledge_schema.sql \
        --taxonomy AI领域知识分类总目录_v0.2.md \
        --db ai_knowledge.db
"""

import argparse
import re
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# 前台 9 颗主行星定义及后台一级领域主归属映射
PLANETS_CONFIG = [
    {
        "id": "p1_origins_symbolic",
        "slug": "origins-symbolic-search",
        "name": "起源、符号与搜索规划",
        "subtitle": "从图灵测试、达特茅斯提案到专家系统与启发式搜索",
        "orbit_order": 1,
        "color_hex": "#F59E0B",
        "summary": "承接 1950s 诞生期、符号知识表示、专家系统（MYCIN/R1）与搜索规划（A*/MCTS）。",
        "domains": ["01", "02", "03"],
    },
    {
        "id": "p2_ml_statistical",
        "slug": "machine-learning-statistical",
        "name": "机器学习与统计智能",
        "subtitle": "从数据中归纳泛化规律的理论基石与经典模型",
        "orbit_order": 2,
        "color_hex": "#10B981",
        "summary": "承接 PAC/VC 维学习理论、决策树与 XGBoost、SVM、概率图模型及强化学习。",
        "domains": ["04"],
    },
    {
        "id": "p3_dl_arch",
        "slug": "deep-learning-architecture",
        "name": "深度学习与神经架构",
        "subtitle": "表示学习、长程记忆演进与通用基础模型底座",
        "orbit_order": 3,
        "color_hex": "#60A5FA",
        "summary": "承接反向传播、CNN/ResNet、RNN 长记忆困境（LSTM/GRU）、注意力与 Transformer 底座。",
        "domains": ["05"],
    },
    {
        "id": "p4_language_llm",
        "slug": "language-foundation-models",
        "name": "语言与预训练大模型",
        "subtitle": "从 N-gram 到大语言模型与代码智能的演进",
        "orbit_order": 4,
        "color_hex": "#8B5CF6",
        "summary": "承接语言表示、机器翻译演进（SMT→NMT→LLM）、提示工程与语言推理应用。",
        "domains": ["06"],
    },
    {
        "id": "p5_vision_audio",
        "slug": "vision-and-audio",
        "name": "视觉与听觉感知",
        "subtitle": "图像识别、三维空间重建与语音听觉交互",
        "orbit_order": 5,
        "color_hex": "#EC4899",
        "summary": "承接目标检测/分割（AlexNet/YOLO/SAM）、NeRF/3DGS、ASR 与 TTS。",
        "domains": ["07", "08"],
    },
    {
        "id": "p6_multimodal_world",
        "slug": "multimodal-generative",
        "name": "多模态与生成世界",
        "subtitle": "跨模态统一表示、视觉语言模型与世界模型初探",
        "orbit_order": 6,
        "color_hex": "#06B6D4",
        "summary": "承接 CLIP 图文对齐、视觉语言模型（VLM）与原生全模态理解生成。",
        "domains": ["09"],
    },
    {
        "id": "p7_agent_rag",
        "slug": "retrieval-memory-agents",
        "name": "检索、记忆与智能体工程",
        "subtitle": "RAG、Agent Harness 脚手架、MCP 协议与跨会话记忆",
        "orbit_order": 7,
        "color_hex": "#F97316",
        "summary": "承接向量检索与 RAG、ReAct 规划、Agent Harness 工程控制、MCP/Skills 与记忆系统。",
        "domains": ["10", "11"],
    },
    {
        "id": "p8_robotics_embodied",
        "slug": "robotics-embodied-ai",
        "name": "机器人与具身智能",
        "subtitle": "物理环境中的感知、导航、规划与 VLA 操控",
        "orbit_order": 8,
        "color_hex": "#14B8A6",
        "summary": "承接 Shakey 早期机器人、SLAM 建图导航、模仿学习与 Sim2Real 迁移。",
        "domains": ["12"],
    },
    {
        "id": "p9_infra_eval_gov",
        "slug": "infra-eval-governance",
        "name": "底座、评测与社会治理",
        "subtitle": "支撑所有领域的物理算力数据、标尺与制度外层",
        "orbit_order": 9,
        "color_hex": "#94A3B8",
        "summary": "承接数据工程、算力基础设施、基准与现场评测（OSWorld/METR）、伦理治理与垂直落地。",
        "domains": ["13", "14", "15", "16", "17"],
    },
]


def build_domain_to_planet_map() -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for planet in PLANETS_CONFIG:
        for d_code in planet["domains"]:
            mapping[d_code] = planet["id"]
    return mapping


def split_name_and_scope(raw_text: str) -> Tuple[str, Optional[str]]:
    """将 '名称（括号内的补充说明）' 拆分为标准名称和覆盖范围说明。"""
    text = raw_text.strip()
    m = re.match(r"^(.+?)（(.+)）$", text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return text, None


def parse_taxonomy_markdown(md_path: Path) -> List[Dict]:
    """解析分类总目录 Markdown，提取全部一级、二级与三级目录节点。"""
    content = md_path.read_text(encoding="utf-8")
    lines = content.splitlines()
    domain_planet_map = build_domain_to_planet_map()

    domains: List[Dict] = []
    current_l1: Optional[Dict] = None
    current_l2_code: Optional[str] = None
    in_domain_section = False

    re_l1 = re.compile(r"^###\s+(\d{2})\s+(.+)$")
    re_def = re.compile(r"^\*\s+\*\*定义\*\*：(.+)$")
    re_inc = re.compile(r"^\*\s+\*\*覆盖范围\*\*：(.+)$")
    re_exc = re.compile(r"^\*\s+\*\*排除边界\*\*：(.+)$")
    re_l2 = re.compile(r"^\s*\*\s+`(\d{2}\.\d{2})`\s+(.+)$")
    re_l3 = re.compile(r"^\s*\*\s+`(\d{2}\.\d{2}\.\d{2})`\s+(.+)$")

    for line in lines:
        if line.startswith("## 二、"):
            in_domain_section = True
            continue
        if line.startswith("## 三、"):
            break
        if not in_domain_section:
            continue

        m1 = re_l1.match(line)
        if m1:
            code, name = m1.group(1).strip(), m1.group(2).strip()
            current_l1 = {
                "code": code,
                "parent_code": None,
                "level": 1,
                "name": name,
                "definition": None,
                "scope_include": None,
                "scope_exclude": None,
                "primary_planet_id": domain_planet_map.get(code),
            }
            domains.append(current_l1)
            current_l2_code = None
            continue

        if current_l1 is None:
            continue

        if m_def := re_def.match(line):
            current_l1["definition"] = m_def.group(1).strip()
            continue
        if m_inc := re_inc.match(line):
            current_l1["scope_include"] = m_inc.group(1).strip()
            continue
        if m_exc := re_exc.match(line):
            current_l1["scope_exclude"] = m_exc.group(1).strip()
            continue

        if m2 := re_l2.match(line):
            code = m2.group(1).strip()
            name, scope = split_name_and_scope(m2.group(2))
            current_l2_code = code
            domains.append({
                "code": code,
                "parent_code": current_l1["code"],
                "level": 2,
                "name": name,
                "definition": None,
                "scope_include": scope,
                "scope_exclude": None,
                "primary_planet_id": current_l1["primary_planet_id"],
            })
            continue

        if m3 := re_l3.match(line):
            code = m3.group(1).strip()
            name, scope = split_name_and_scope(m3.group(2))
            parent = current_l2_code or code[:5]
            domains.append({
                "code": code,
                "parent_code": parent,
                "level": 3,
                "name": name,
                "definition": None,
                "scope_include": scope,
                "scope_exclude": None,
                "primary_planet_id": current_l1["primary_planet_id"],
            })

    return domains


def init_database(schema_path: Path, taxonomy_path: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        schema_sql = schema_path.read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        # 1. 灌入 9 颗主行星
        for p in PLANETS_CONFIG:
            conn.execute(
                """
                INSERT INTO planets (id, slug, name, subtitle, orbit_order, color_hex, summary)
                VALUES (:id, :slug, :name, :subtitle, :orbit_order, :color_hex, :summary)
                ON CONFLICT(id) DO UPDATE SET
                    slug = excluded.slug,
                    name = excluded.name,
                    subtitle = excluded.subtitle,
                    orbit_order = excluded.orbit_order,
                    color_hex = excluded.color_hex,
                    summary = excluded.summary
                """,
                p,
            )

        # 2. 解析并灌入 17 个一级及二三级目录（按 level 排序确保父节点先入库）
        domains = parse_taxonomy_markdown(taxonomy_path)
        domains.sort(key=lambda d: (d["level"], d["code"]))

        for d in domains:
            conn.execute(
                """
                INSERT INTO domains (
                    code, parent_code, level, name, definition,
                    scope_include, scope_exclude, primary_planet_id, status
                )
                VALUES (
                    :code, :parent_code, :level, :name, :definition,
                    :scope_include, :scope_exclude, :primary_planet_id, 'active'
                )
                ON CONFLICT(code) DO UPDATE SET
                    parent_code = excluded.parent_code,
                    level = excluded.level,
                    name = excluded.name,
                    definition = COALESCE(excluded.definition, domains.definition),
                    scope_include = COALESCE(excluded.scope_include, domains.scope_include),
                    scope_exclude = COALESCE(excluded.scope_exclude, domains.scope_exclude),
                    primary_planet_id = excluded.primary_planet_id
                """,
                d,
            )

        conn.commit()

        # 输出统计校验
        p_count = conn.execute("SELECT COUNT(*) FROM planets").fetchone()[0]
        l_counts = dict(conn.execute("SELECT level, COUNT(*) FROM domains GROUP BY level").fetchall())
        print(f"[OK] 数据库初始化完成: {db_path}")
        print(f"     planets: {p_count} | domains L1: {l_counts.get(1, 0)}, L2: {l_counts.get(2, 0)}, L3: {l_counts.get(3, 0)}")
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="初始化 AI 知识库 SQLite 表结构并导入 v0.2 目录")
    parser.add_argument("--schema", type=Path, default=Path("ai_knowledge_schema.sql"))
    parser.add_argument("--taxonomy", type=Path, default=Path("AI领域知识分类总目录_v0.2.md"))
    parser.add_argument("--db", type=Path, default=Path("ai_knowledge.db"))
    args = parser.parse_args()

    init_database(args.schema, args.taxonomy, args.db)


if __name__ == "__main__":
    main()
