"""Shared technology and route products, plus their SQLite factory."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json
import re
from typing import ClassVar
from urllib.parse import urlsplit

SCHEMA = Path(__file__).with_name("technology_graph_schema.sql")
NODE_TYPES = {
    "concept_theory", "algorithm_method", "model_architecture", "system_tool",
    "protocol_standard", "dataset_eval",
}
NODE_FIELDS = {
    "name", "primary_domain_code", "year_start", "year_end", "display_date",
    "problem_origin", "core_mechanism", "known_bottlenecks", "maturity_stage",
    "source_url", "citation_text", "evidence_cutoff", "is_tech_tree_node", "is_l1_satellite",
}
RELATION_FIELDS = {"edge_title", "problem_transition", "narrative_md", "is_tech_tree_edge"}
ACTION_FIELDS = {
    "technology": NODE_FIELDS | {"entity_type", "evidence_ids"},
    "route": {"planet_id", "title"},
    "stage": {"route_id", "stage_type", "text", "entity_ids", "evidence_ids"},
    "relation": RELATION_FIELDS | {"source_id", "target_id", "relation_type", "evidence_ids"},
}
ACTION_KEYS = {"type", "id", "observation_id"}
IDENTIFIER = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,119}\Z")
MARKUP = re.compile(r"<(?:[!/?]|[a-zA-Z])")


def json_text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def identifier(value, label):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"{label}须为稳定 ID。{value}")
    return value


def nonempty(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"缺少{label}")
    return plain_text(value.strip(), label)


def plain_text(value, label):
    if not isinstance(value, str) or MARKUP.search(value):
        raise ValueError(f"{label}须为不含 HTML 标记的文本")
    return value


def identifiers(values, label):
    if not isinstance(values, list):
        raise ValueError(f"{label}须为 ID 数组")
    return list(dict.fromkeys(identifier(value, label) for value in values))


@dataclass(frozen=True)
class TechnologyNode:
    id: str
    entity_type: str
    fields: dict
    evidence_ids: tuple[str, ...] = ()
    types: ClassVar[dict] = {}

    @classmethod
    def from_record(cls, record, existing_type=None):
        key = identifier(record.get("id"), "技术节点 ID")
        entity_type = record.get("entity_type", existing_type)
        if entity_type not in NODE_TYPES or (existing_type and entity_type != existing_type):
            raise ValueError(f"技术类型未知或与已有节点不一致。{key}")
        node_cls = cls.types.get(entity_type, cls)
        fields = {k: v for k, v in record.items() if k in NODE_FIELDS}
        for name, value in fields.items():
            if name in {"name", "primary_domain_code"}:
                nonempty(value, name)
            elif name in {"year_start", "year_end", "is_tech_tree_node", "is_l1_satellite"}:
                if value is not None and type(value) is not int:
                    raise ValueError(f"{name}须为整数")
            elif value is not None:
                plain_text(value, name)
        if fields.get("source_url"):
            url = urlsplit(fields["source_url"])
            if url.scheme not in {"http", "https"} or not url.hostname or re.search(r"""[\s<>"']""", fields["source_url"]):
                raise ValueError("技术来源须为有效的 HTTP(S) 链接")
        node = node_cls(key, entity_type, fields, tuple(identifiers(record.get("evidence_ids", []), "证据 ID")))
        if existing_type is None:
            node.validate_new()
        return node

    def validate_new(self):
        nonempty(self.fields.get("name"), "节点名称")
        nonempty(self.fields.get("primary_domain_code"), "主分类")


class AlgorithmNode(TechnologyNode):
    def validate_new(self):
        super().validate_new()
        nonempty(self.fields.get("core_mechanism"), "算法核心步骤")


class ModelNode(TechnologyNode):
    def validate_new(self):
        super().validate_new()
        nonempty(self.fields.get("core_mechanism"), "模型或架构说明")


class SystemNode(TechnologyNode):
    def validate_new(self):
        super().validate_new()
        nonempty(self.fields.get("problem_origin"), "系统对应的工程问题")


TechnologyNode.types.update({
    "algorithm_method": AlgorithmNode,
    "model_architecture": ModelNode,
    "system_tool": SystemNode,
})


@dataclass(frozen=True)
class RouteStage:
    route_id: str
    id: str
    stage_type: str
    body: dict
    entity_ids: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    types: ClassVar[dict] = {}

    @classmethod
    def from_record(cls, record):
        route = identifier(record.get("route_id"), "脉络 ID")
        key = identifier(record.get("id"), "阶段 ID")
        stage_type = record.get("stage_type", "historical")
        if stage_type not in cls.types:
            raise ValueError(f"未知脉络阶段类型。{stage_type}")
        entities = identifiers(record.get("entity_ids", []), "阶段引用节点")
        body = {"id": key, "text": nonempty(record.get("text"), "阶段正文"), "plain_text": True}
        return cls.types[stage_type](route, key, stage_type, body, tuple(entities),
                                     tuple(identifiers(record.get("evidence_ids", []), "阶段证据")))

    def validate(self, entity_ids):
        if not entity_ids:
            raise ValueError("脉络阶段至少需要关联一个技术节点")


class HistoricalStage(RouteStage):
    pass


class EngineeringStage(RouteStage):
    pass


class ComparisonStage(RouteStage):
    def validate(self, entity_ids):
        if len(entity_ids) < 2:
            raise ValueError("对照阶段至少需要两个参与对照的技术节点")


RouteStage.types.update({
    "historical": HistoricalStage,
    "engineering": EngineeringStage,
    "comparison": ComparisonStage,
})


class TechnologyGraphFactory:
    """Apply explicit reviewed actions within the caller's transaction."""

    def __init__(self, conn):
        self.db = conn

    def technology(self, record, observation):
        key = identifier(record.get("id"), "技术节点 ID")
        prior = self.db.execute("SELECT entity_type FROM entities WHERE id=?", (key,)).fetchone()
        node = TechnologyNode.from_record(record, prior[0] if prior else None)
        fields = dict(node.fields)
        if "primary_domain_code" in fields and not self.db.execute(
            "SELECT 1 FROM domains WHERE code=? AND status='active'", (fields["primary_domain_code"],)
        ).fetchone():
            raise ValueError(f"技术节点须归入现有有效目录。{key}")
        if prior is None:
            fields.setdefault("maturity_stage", "frontier_probe")
            fields.setdefault("evidence_cutoff", observation.get("captured_date"))
            fields.setdefault("source_url", observation["source_url"])
            values = {"id": key, "entity_type": node.entity_type, **fields}
            self.db.execute(f"INSERT INTO entities({','.join(values)}) VALUES({','.join('?' for _ in values)})",
                            tuple(values.values()))
        elif fields:
            assignments = ", ".join(f"{name}=?" for name in fields)
            self.db.execute(f"UPDATE entities SET {assignments}, updated_at=datetime('now') WHERE id=?",
                            (*fields.values(), key))
        self.db.executemany("INSERT OR IGNORE INTO entity_evidence_links(entity_id,evidence_id) VALUES(?,?)",
                            [(key, evidence) for evidence in node.evidence_ids])
        return key

    def route(self, record, observation):
        key = identifier(record.get("id"), "脉络 ID")
        planet = identifier(record.get("planet_id"), "归属行星")
        title = nonempty(record.get("title"), "脉络标题")
        previous = self.db.execute("SELECT planet_id FROM technology_routes WHERE id=?", (key,)).fetchone()
        if previous and previous[0] != planet:
            raise ValueError(f"脉络已有不同的归属行星。{key}")
        if previous:
            self.db.execute("UPDATE technology_routes SET title=? WHERE id=?", (title, key))
        else:
            self.db.execute("""INSERT INTO technology_routes(id,planet_id,title,position)
                VALUES(?,?,?,(SELECT COALESCE(MAX(position), -1)+1 FROM technology_routes WHERE planet_id=?))""",
                            (key, planet, title, planet))
        return key

    def stage(self, record, observation):
        route_id = identifier(record.get("route_id"), "脉络 ID")
        key = identifier(record.get("id"), "阶段 ID")
        previous = self.db.execute("SELECT stage_type,body_json FROM technology_route_stages WHERE route_id=? AND id=?",
                                   (route_id, key)).fetchone()
        if previous:
            record = {"stage_type": previous[0], **record}
        st = RouteStage.from_record(record)
        linked = {row[0] for row in self.db.execute(
            "SELECT entity_id FROM technology_stage_entities WHERE route_id=? AND stage_id=?", (st.route_id, st.id)
        )}
        st.validate(linked.union(st.entity_ids))
        for entity in st.entity_ids:
            self.require_technology(entity)
        if previous:
            old = json.loads(previous[1])
            body = {**(old if isinstance(old, dict) else {}), **st.body}
            self.db.execute("""UPDATE technology_route_stages SET stage_type=?,body_json=?
                WHERE route_id=? AND id=?""", (st.stage_type, json_text(body), st.route_id, st.id))
        else:
            self.db.execute("""INSERT INTO technology_route_stages(route_id,id,position,stage_type,body_json)
                VALUES(?,?,(SELECT COALESCE(MAX(position), -1)+1 FROM technology_route_stages WHERE route_id=?),?,?)""",
                            (st.route_id, st.id, st.route_id, st.stage_type, json_text(st.body)))
        self.db.executemany("""INSERT OR IGNORE INTO technology_stage_entities(route_id,stage_id,entity_id)
            VALUES(?,?,?)""", [(st.route_id, st.id, key) for key in st.entity_ids])
        self.db.executemany("""INSERT OR IGNORE INTO technology_stage_evidence(route_id,stage_id,evidence_id)
            VALUES(?,?,?)""", [(st.route_id, st.id, key) for key in st.evidence_ids])
        return f"{st.route_id}/{st.id}"

    def require_technology(self, key):
        if not self.db.execute("SELECT 1 FROM entities WHERE id=? AND is_technical=1", (key,)).fetchone():
            raise ValueError(f"找不到技术节点。{key}")

    def relation(self, record, observation):
        key = identifier(record.get("id"), "关系 ID")
        source = identifier(record.get("source_id"), "关系起点")
        target = identifier(record.get("target_id"), "关系终点")
        kind = identifier(record.get("relation_type"), "关系类型")
        if source == target:
            raise ValueError(f"关系两端不能是同一个技术节点。{key}")
        self.require_technology(source)
        self.require_technology(target)
        prior = self.db.execute("SELECT source_id,target_id,relation_type FROM entity_relations WHERE id=?", (key,)).fetchone()
        if prior and tuple(prior) != (source, target, kind):
            raise ValueError(f"既有关系 ID 已绑定其他起点、终点或类型。{key}")
        fields = {field: record[field] for field in RELATION_FIELDS if field in record}
        for field, value in fields.items():
            if field == "is_tech_tree_edge":
                if type(value) is not int or value not in (0, 1):
                    raise ValueError("is_tech_tree_edge 须为 0 或 1")
            elif value is not None:
                plain_text(value, field)
        if prior is None:
            nonempty(fields.get("problem_transition") or fields.get("narrative_md"), "关系依据或过程说明")
            values = {"id": key, "source_id": source, "target_id": target, "relation_type": kind, **fields}
            self.db.execute(f"INSERT INTO entity_relations({','.join(values)}) VALUES({','.join('?' for _ in values)})",
                            tuple(values.values()))
        elif fields:
            assignments = ", ".join(f"{name}=?" for name in fields)
            self.db.execute(f"UPDATE entity_relations SET {assignments} WHERE id=?", (*fields.values(), key))
        self.db.executemany("INSERT OR IGNORE INTO relation_evidence_links(relation_id,evidence_id) VALUES(?,?)",
                            [(key, e) for e in identifiers(record.get("evidence_ids", []), "关系证据")])
        return key

    def apply(self, actions, observations):
        grouped = {action_type: [] for action_type in ACTION_FIELDS}
        for action in actions:
            if not isinstance(action, dict) or action.get("type") not in grouped:
                raise ValueError("未知技术图谱操作类型")
            extra = action.keys() - ACTION_FIELDS[action["type"]] - ACTION_KEYS
            if extra:
                raise ValueError(f"无法识别 {action['type']} 的字段。{', '.join(sorted(extra))}")
            verified = observations.get(action.get("observation_id"))
            if not verified:
                raise ValueError("入图操作必须关联本批已核验观测")
            grouped[action["type"]].append((action, verified))
        for kind in ACTION_FIELDS:
            for action, observation in grouped[kind]:
                payload = {k: v for k, v in action.items() if k != "observation_id"}
                digest = sha256(json_text(payload).encode("utf-8")).hexdigest()
                observation_id = observation["id"]
                if self.db.execute("SELECT 1 FROM frontier_graph_actions WHERE observation_id=? AND action_key=?",
                                   (observation_id, digest)).fetchone():
                    continue
                object_id = getattr(self, kind)(action, observation)
                self.db.execute("INSERT INTO frontier_graph_actions VALUES(?,?,?,?)",
                                (observation_id, digest, kind, object_id))


def initialize_graph(conn):
    if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='technology_routes'").fetchone():
        return
    with conn:
        conn.executescript("BEGIN IMMEDIATE;\n" + SCHEMA.read_text(encoding="utf-8"))
        if conn.execute("SELECT 1 FROM technology_routes LIMIT 1").fetchone():
            return
        for planet_id, raw in conn.execute("SELECT id,story_json FROM planets").fetchall():
            story = json.loads(raw or "{}")
            for pos, chapter in enumerate(story.get("chapters", [])):
                metadata = {k: v for k, v in chapter.items() if k not in {"id", "title", "paragraphs"}}
                route_id = chapter["id"]
                conn.execute("INSERT INTO technology_routes VALUES(?,?,?,?,?)",
                             (route_id, planet_id, chapter["title"], pos, json_text(metadata)))
                presentation = metadata.get("presentation") or {}
                for seq, paragraph in enumerate(chapter.get("paragraphs", [])):
                    stage_id = (paragraph.get("id") if isinstance(paragraph, dict) else None)
                    stage_id = stage_id or (presentation.get("sections") or {}).get(str(seq)) or f"paragraph-{seq + 1}"
                    style = "engineering" if route_id == "ch_andromeda_evolution" else "historical"
                    conn.execute("INSERT INTO technology_route_stages VALUES(?,?,?,?,?)",
                                 (route_id, stage_id, seq, style, json_text(paragraph)))
                    for owner, section in (presentation.get("entry_points") or {}).items():
                        if section == stage_id and conn.execute("SELECT 1 FROM entities WHERE id=?", (owner,)).fetchone():
                            conn.execute("INSERT INTO technology_stage_entities VALUES(?,?,?)", (route_id, stage_id, owner))


def project_technology_routes(conn, planets):
    """Project the normalized history into the existing browser payload format."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='technology_routes'").fetchone():
        return
    for planet in planets:
        story = json.loads(planet.get("story_json") or "{}")
        chapters = []
        for route, title, meta in conn.execute(
            "SELECT id,title,metadata_json FROM technology_routes WHERE planet_id=? ORDER BY position", (planet["id"],)
        ).fetchall():
            chapter = {"id": route, "title": title, **json.loads(meta)}
            chapter["paragraphs"] = []
            linked = {node["id"]: node for node in chapter.get("linked_nodes", [])}
            cross = {node["id"]: node for node in chapter.get("cross_planet_links", [])}
            entry_points = {}
            for stage, body in conn.execute("""SELECT id,body_json FROM technology_route_stages
                    WHERE route_id=? ORDER BY position""", (route,)):
                paragraph = json.loads(body)
                chapter["paragraphs"].append(paragraph)
                if not isinstance(paragraph, dict) or not paragraph.get("plain_text"):
                    continue
                for entity, name, planet_id in conn.execute("""SELECT e.id,e.name,d.primary_planet_id
                        FROM technology_stage_entities s JOIN entities e ON s.entity_id=e.id
                        JOIN domains d ON e.primary_domain_code=d.code
                        WHERE s.route_id=? AND s.stage_id=? ORDER BY e.id""", (route, stage)):
                    if planet_id == planet["id"]:
                        linked.setdefault(entity, {"id": entity, "name": name})
                    elif planet_id:
                        cross.setdefault(entity, {"id": entity, "name": name, "planet_id": planet_id})
                    entry_points.setdefault(entity, stage)
                paragraph["evidence_ids"] = [row[0] for row in conn.execute(
                    """SELECT evidence_id FROM technology_stage_evidence WHERE route_id=? AND stage_id=?
                       ORDER BY evidence_id""", (route, stage)
                )]
            if entry_points:
                chapter["graph_entry_points"] = entry_points
            if linked or "linked_nodes" in chapter:
                chapter["linked_nodes"] = list(linked.values())
            if cross or "cross_planet_links" in chapter:
                chapter["cross_planet_links"] = list(cross.values())
            chapters.append(chapter)
        if chapters or "chapters" in story:
            story["chapters"] = chapters
            planet["story_json"] = json_text(story)
