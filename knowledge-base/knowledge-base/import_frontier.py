#!/usr/bin/env python3
"""将前沿候选文件导入本知识库，并按需同步正式网页。"""

import argparse
import json
import os
import sqlite3
from contextlib import closing
from datetime import date, datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Dict, List, Sequence, Tuple
from urllib.parse import urlsplit

from sync_db_to_html import link_db_to_html
from technology_graph import TechnologyGraphFactory, initialize_graph


ROOT = Path(__file__).resolve().parent
HTML_FILES = (
    "AI技术演化_星空与技术树_linked.html",
    "AI技术演化知识库_2026增量完整版.html",
)
RELEASE_HISTORY = Path("data/frontier_releases")


def load_feed(path: Path) -> Tuple[List[Dict[str, Any]], int, List[Dict[str, Any]]]:
    packet = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(packet, list):
        items, count, actions = packet, 0, []
    elif isinstance(packet, dict) and packet.get("schema_version") == 1:
        items, count = packet.get("items"), packet.get("source_count", 0)
        actions = packet.get("graph_actions", [])
    else:
        raise ValueError(f"候选文件格式无效：{path}")
    if not isinstance(items, list) or type(count) is not int or count < 0:
        raise ValueError(f"候选文件缺少有效的 items 或 source_count：{path}")
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError(f"第 {index} 条候选记录应为对象。")
        key = item.get("dedup_key") or item.get("id")
        if not all(isinstance(value, str) and value.strip()
                   for value in (key, item.get("title"), item.get("source_url"))):
            raise ValueError(f"第 {index} 条候选记录缺少标识、标题或来源链接。")
    if not isinstance(actions, list):
        raise ValueError("graph_actions 须为操作数组")
    return items, count, actions


def ensure_radar_tables(conn: sqlite3.Connection) -> None:
    cols = {r[1] for r in conn.execute("PRAGMA table_info(frontier_updates)").fetchall()}
    if "dedup_key" not in cols:
        conn.execute("ALTER TABLE frontier_updates ADD COLUMN dedup_key TEXT")
    if "extra_sources_json" not in cols:
        conn.execute("ALTER TABLE frontier_updates ADD COLUMN extra_sources_json TEXT DEFAULT '[]'")
    if "problem_domain" not in cols:
        conn.execute("ALTER TABLE frontier_updates ADD COLUMN problem_domain TEXT")
    if "track" not in cols:
        conn.execute("ALTER TABLE frontier_updates ADD COLUMN track TEXT")

    conn.executescript(
        """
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
        CREATE TABLE IF NOT EXISTS frontier_review_decisions (
            seq                 INTEGER PRIMARY KEY,
            decision_id         TEXT NOT NULL UNIQUE,
            frontier_update_id  TEXT NOT NULL REFERENCES frontier_updates(id) ON DELETE CASCADE,
            previous_status     TEXT NOT NULL,
            review_status       TEXT NOT NULL CHECK (review_status IN ('pending', 'verified', 'rejected')),
            reason              TEXT NOT NULL,
            changes_json        TEXT NOT NULL,
            reviewed_at         TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_frontier_review_subject
            ON frontier_review_decisions (frontier_update_id, seq);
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
        """
    )


def ingest_feed_items(
    conn: sqlite3.Connection,
    items: List[Dict[str, Any]],
    sources_count: int = 0,
    graph_actions: Sequence[Dict[str, Any]] = (),
) -> Dict[str, int]:
    ensure_radar_tables(conn)
    conn.execute("BEGIN IMMEDIATE")
    inserted = 0
    approved_items = {}
    approval_ids = {}
    merged = 0
    pending = 0
    now_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for item in items:
        dedup_key = item.get("dedup_key") or item.get("id")
        existing = conn.execute(
            """
            SELECT f.id, f.source_url, f.extra_sources_json, f.review_status, f.evidence_grade,
                   f.version_tag, f.verification_boundary, f.eval_condition, f.delta_summary,
                   EXISTS (SELECT 1 FROM frontier_review_decisions r WHERE r.frontier_update_id = f.id)
            FROM frontier_updates f
            WHERE dedup_key = ? OR id = ? OR (title = ? AND COALESCE(published_date, '') = COALESCE(?, ''))
            ORDER BY CASE WHEN f.id = ? THEN 0 WHEN f.dedup_key = ? THEN 1 ELSE 2 END, f.id
            """,
            (dedup_key, item.get("id"), item.get("title"), item.get("published_date"),
             item.get("id"), dedup_key),
        ).fetchone()

        target_id = item.get("target_entity_id")
        if target_id:
            exists_ent = conn.execute("SELECT 1 FROM entities WHERE id = ?", (target_id,)).fetchone()
            if not exists_ent:
                target_id = None

        status = item.get("review_status", "pending")
        if status not in ("pending", "verified", "rejected"):
            status = "pending"

        if graph_actions and status == "verified":
            input_id = item.get("id") or dedup_key
            approval_ids[input_id] = existing[0] if existing else (
                item.get("id") or "fu_radar_" + sha256(dedup_key.encode("utf-8")).hexdigest()[:24]
            )
            approved_items[input_id] = item

        if existing:
            (ex_id, ex_url, ex_extra_raw, ex_status, ex_grade, ex_ver,
             ex_bound, ex_cond, ex_sum, has_review) = existing
            try:
                extra_sources = json.loads(ex_extra_raw or "[]")
            except json.JSONDecodeError:
                extra_sources = []

            new_url = item.get("source_url", "")
            known_urls = {ex_url} | {s.get("url") for s in extra_sources if isinstance(s, dict)}
            if new_url and new_url not in known_urls:
                extra_sources.append(
                    {
                        "url": new_url,
                        "source_type": item.get("source_type", "paper"),
                        "added_date": item.get("captured_date") or now_date,
                        "note": item.get("version_tag") or "补充核验来源",
                    }
                )

            # Candidate replay may contribute links, but only a new review can override a decision.
            if has_review or ex_status == "rejected":
                conn.execute(
                    "UPDATE frontier_updates SET extra_sources_json = ? WHERE id = ?",
                    (json.dumps(extra_sources, ensure_ascii=False), ex_id),
                )
                merged += 1
                pending += ex_status == "pending"
                continue

            upgraded_status = "verified" if (ex_status == "verified" or status == "verified") else "pending"
            upgraded_grade = (item.get("evidence_grade") or ex_grade) if status == "verified" else (ex_grade or item.get("evidence_grade"))
            upgraded_ver = (item.get("version_tag") or ex_ver) if status == "verified" else (ex_ver or item.get("version_tag"))
            upgraded_bound = (item.get("verification_boundary") or ex_bound) if status == "verified" else (ex_bound or item.get("verification_boundary"))
            upgraded_cond = (item.get("eval_condition") or ex_cond) if status == "verified" else (ex_cond or item.get("eval_condition"))
            upgraded_sum = (item.get("delta_summary") or ex_sum) if ex_status == "pending" and status == "verified" else ex_sum
            upgraded_url = new_url if (ex_status == "pending" and status == "verified" and new_url) else ex_url

            conn.execute(
                """
                UPDATE frontier_updates
                SET dedup_key = ?,
                    source_url = ?,
                    extra_sources_json = ?,
                    review_status = ?,
                    evidence_grade = ?,
                    version_tag = ?,
                    verification_boundary = ?,
                    eval_condition = ?,
                    delta_summary = ?,
                    target_entity_id = COALESCE(?, target_entity_id)
                WHERE id = ?
                """,
                (
                    dedup_key,
                    upgraded_url,
                    json.dumps(extra_sources, ensure_ascii=False),
                    upgraded_status,
                    upgraded_grade,
                    upgraded_ver,
                    upgraded_bound,
                    upgraded_cond,
                    upgraded_sum,
                    target_id,
                    ex_id,
                ),
            )
            merged += 1
            if upgraded_status == "pending":
                pending += 1
        else:
            rec_id = item.get("id") or "fu_radar_" + sha256(dedup_key.encode("utf-8")).hexdigest()[:24]
            comps = item.get("components_json") or []
            comps_str = json.dumps(comps, ensure_ascii=False) if isinstance(comps, list) else str(comps)

            conn.execute(
                """
                INSERT INTO frontier_updates (
                    id, dedup_key, captured_date, published_date, version_tag, evidence_grade,
                    verification_boundary, source_type, source_url, extra_sources_json,
                    title, target_entity_id, problem_domain, track, dimension, delta_type,
                    components_json, delta_summary, eval_condition, hypothesis_id, review_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec_id,
                    dedup_key,
                    item.get("captured_date") or now_date,
                    item.get("published_date"),
                    item.get("version_tag"),
                    item.get("evidence_grade"),
                    item.get("verification_boundary"),
                    item.get("source_type", "company_release"),
                    item.get("source_url", "https://arxiv.org/"),
                    item.get("title", "未命名观测"),
                    target_id,
                    item.get("problem_domain"),
                    item.get("track"),
                    item.get("dimension"),
                    item.get("delta_type", "incremental_gain"),
                    comps_str,
                    item.get("delta_summary", ""),
                    item.get("eval_condition"),
                    item.get("hypothesis_id"),
                    status,
                ),
            )
            inserted += 1
            if status == "pending":
                pending += 1

    if graph_actions:
        approvals = {}
        for key, actual_id in approval_ids.items():
            status, source, captured = conn.execute(
                "SELECT review_status,source_url,captured_date FROM frontier_updates WHERE id=?", (actual_id,)
            ).fetchone()
            if status == "verified":
                item = approved_items[key]
                if item.get("verification_boundary") and item.get("delta_summary"):
                    approvals[key] = {"id": actual_id, "source_url": source, "captured_date": captured}
        TechnologyGraphFactory(conn).apply(graph_actions, approvals)
        action_observations = {action["observation_id"] for action in graph_actions}
        for key in action_observations:
            target = approved_items[key].get("target_entity_id")
            if target:
                if not conn.execute("SELECT 1 FROM entities WHERE id=? AND is_technical=1", (target,)).fetchone():
                    raise ValueError(f"已核验观测指定的技术节点不存在。{target}")
                conn.execute("UPDATE frontier_updates SET target_entity_id=? WHERE id=?",
                             (target, approvals[key]["id"]))

    conn.execute(
        """
        INSERT INTO radar_runs (run_timestamp, sources_count, fetched_count, inserted_count, merged_count, pending_count, status)
        VALUES (?, ?, ?, ?, ?, ?, 'ok')
        """,
        (
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            sources_count,
            len(items),
            inserted,
            merged,
            pending,
        ),
    )
    return {"fetched": len(items), "inserted": inserted, "merged": merged, "pending": pending}


def import_file(db_path: Path, feed_path: Path) -> Dict[str, int]:
    if not db_path.is_file():
        raise FileNotFoundError(db_path)
    items, count, graph_actions = load_feed(feed_path)
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute("PRAGMA foreign_keys = ON")
        initialize_graph(conn)
        return ingest_feed_items(conn, items, sources_count=count, graph_actions=graph_actions)


def review_file(db_path: Path, path: Path) -> int:
    """Apply an explicit, replayable list of maintainer decisions."""
    if not db_path.is_file():
        raise FileNotFoundError(db_path)
    decisions = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(decisions, list):
        raise ValueError("复核文件应为 JSON 数组。")

    applied = 0
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute("PRAGMA foreign_keys = ON")
        ensure_radar_tables(conn)
        conn.execute("BEGIN IMMEDIATE")
        for index, item in enumerate(decisions, 1):
            required = ("decision_id", "id", "review_status", "reason")
            if not isinstance(item, dict) or not all(
                isinstance(item.get(key), str) and item[key].strip() for key in required
            ):
                raise ValueError(f"第 {index} 条复核缺少有效的编号、观测 ID、状态或理由。")
            if item["review_status"] not in ("pending", "verified", "rejected"):
                raise ValueError(f"第 {index} 条复核的状态无效。")
            editable = ("source_url", "delta_summary", "verification_boundary", "published_date")
            if item.keys() - set(required + editable):
                raise ValueError(f"第 {index} 条复核包含未知字段。")
            changes = {key: item[key] for key in editable if key in item}
            for key, value in changes.items():
                if key == "published_date" and value is None:
                    continue
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"第 {index} 条复核的 {key} 应为非空文本。")
                if key == "published_date" and date.fromisoformat(value).isoformat() != value:
                    raise ValueError(f"第 {index} 条复核的发布日期应为 YYYY-MM-DD。")
                if key == "source_url":
                    link = urlsplit(value)
                    if link.scheme not in ("https", "http") or not link.hostname:
                        raise ValueError(f"第 {index} 条复核的来源须为 HTTP 或 HTTPS 链接。")

            decision_id, target, status, reason = (item[key].strip() for key in required)
            changes_json = json.dumps(changes, ensure_ascii=False, sort_keys=True)
            recorded = conn.execute(
                """SELECT frontier_update_id, review_status, reason, changes_json
                   FROM frontier_review_decisions WHERE decision_id = ?""",
                (decision_id,),
            ).fetchone()
            if recorded is not None:
                if recorded != (target, status, reason, changes_json):
                    raise ValueError(f"复核编号 {decision_id} 已用于另一项决定。")
                continue

            previous = conn.execute(
                "SELECT review_status FROM frontier_updates WHERE id = ?", (target,)
            ).fetchone()
            if previous is None:
                raise ValueError(f"观测 {target} 尚未入库。请先导入候选，再重放复核。")

            changes["review_status"] = status
            fields = ", ".join(f"{column} = ?" for column in changes)
            conn.execute(f"UPDATE frontier_updates SET {fields} WHERE id = ?", (*changes.values(), target))
            conn.execute(
                """INSERT INTO frontier_review_decisions
                   (decision_id, frontier_update_id, previous_status, review_status,
                    reason, changes_json, reviewed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (decision_id, target, previous[0], status, reason, changes_json,
                 datetime.now(timezone.utc).isoformat(timespec="seconds")),
            )
            applied += 1

    return applied


def run_self_test(db_path: Path) -> None:
    if not db_path.is_file():
        raise FileNotFoundError(db_path)
    with closing(sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        with closing(sqlite3.connect(":memory:")) as test:
            db.backup(test)
            test.execute("PRAGMA foreign_keys = ON")
            base = test.execute("SELECT COUNT(*) FROM frontier_updates").fetchone()[0]
            row = {
                "title": "前沿观测导入自测",
                "id": "fu_import_selftest",
                "dedup_key": "import_selftest",
                "source_type": "practitioner_post",
                "source_url": "https://example.invalid/candidate",
                "review_status": "pending",
                "published_date": "2026-01-01",
                "problem_domain": "自测问题",
            }
            res = ingest_feed_items(test, [row])
            test.commit()
            assert res["inserted"] == 1 and res["pending"] == 1
            verified = {
                **row, "source_type": "paper",
                "source_url": "https://example.invalid/evidence",
                "review_status": "verified", "verification_boundary": "自测证据边界",
            }
            res = ingest_feed_items(test, [verified])
            test.commit()
            assert res["merged"] == 1 and res["inserted"] == 0
            res = ingest_feed_items(test, [row])
            test.commit()
            assert res["merged"] == 1 and res["inserted"] == 0
            found = test.execute(
                "SELECT target_entity_id, problem_domain, review_status, verification_boundary "
                "FROM frontier_updates WHERE id = ? AND published_date = ?",
                (row["id"], row["published_date"]),
            ).fetchone()
            assert found == (None, "自测问题", "verified", "自测证据边界")
            assert test.execute("SELECT COUNT(*) FROM frontier_updates").fetchone()[0] == base + 1
    print("[OK] 导入去重、状态更新和观测舱查询自测通过（内存副本）。")


def archive_frontier_release(db_path: Path, source: Path, kind: str) -> None:
    """Keep the accepted input next to the knowledge base for rebuilds."""
    accepted = json.loads(source.read_text(encoding="utf-8-sig"))
    payload = json.dumps(accepted, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    digest = sha256(payload.encode("utf-8")).hexdigest()[:24]
    directory = db_path.resolve().parent / RELEASE_HISTORY
    directory.mkdir(parents=True, exist_ok=True)
    if next(directory.glob(f"*-{kind}-{digest}.json"), None) is not None:
        return
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = directory / f"{timestamp}-{kind}-{digest}.json"
    with TemporaryDirectory(prefix=".frontier-archive-", dir=directory) as temp:
        staging = Path(temp) / "packet.json"
        staging.write_text(payload, encoding="utf-8")
        os.replace(staging, destination)
    print(f"[OK] 已归档发布输入 -> {destination}")


def replay_frontier_releases(db_path: Path, directory: Path) -> None:
    for source in sorted(directory.glob("*.json")):
        parts = source.stem.split("-")
        if len(parts) != 3 or parts[1] not in {"feed", "review"}:
            raise ValueError(f"无法识别的前沿发布归档：{source.name}")
        if parts[1] == "feed":
            import_file(db_path, source)
        else:
            review_file(db_path, source)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "ai_knowledge.db")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--feed", type=Path, help="探查器输出的候选 JSON，也支持原有候选数组")
    action.add_argument("--review", type=Path, help="按文件应用维护者复核决定，可重放")
    action.add_argument("--self-test", action="store_true", help="在内存副本中运行导入自测")
    parser.add_argument("--sync-html", action="store_true", help="导入后在数据库所在目录发布两个 HTML")
    args = parser.parse_args()
    if args.self_test:
        if args.sync_html:
            parser.error("--self-test 与 --sync-html 分开运行")
        run_self_test(args.db)
        return
    if args.review is not None:
        applied = review_file(args.db, args.review)
        print(f"[OK] 应用 {applied} 条复核决定，已处理的决定自动跳过。")
    else:
        stats = import_file(args.db, args.feed)
        print(f"[OK] 读取 {stats['fetched']} 条，新增 {stats['inserted']} 条，"
              f"合并 {stats['merged']} 条，待核实 {stats['pending']} 条。")
    if args.sync_html:
        db_path = args.db.resolve()
        if args.review is None:
            archive_frontier_release(db_path, args.feed, "feed")
        else:
            archive_frontier_release(db_path, args.review, "review")
        template = ROOT / HTML_FILES[0]
        with TemporaryDirectory(prefix=".frontier-html-", dir=db_path.parent) as temp:
            staging = Path(temp)
            for name in HTML_FILES:
                link_db_to_html(db_path, template, staging / name)
            for name in HTML_FILES:
                os.replace(staging / name, db_path.parent / name)
                print(f"[OK] 已发布网页 -> {db_path.parent / name}")


if __name__ == "__main__":
    main()
