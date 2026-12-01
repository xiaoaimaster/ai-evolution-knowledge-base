#!/usr/bin/env python3
"""Collect public frontier sources, retain a review queue, and publish checked entries."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from hashlib import sha256
from ipaddress import ip_address
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from radar_ai import ResponsesSearch, RadarAIError

ROOT = Path(__file__).resolve().parent
TYPES = {"company_release", "paper", "practitioner_post", "independent_eval", "governance"}
DIMENSIONS = {
    "D1_representation_architecture", "D2_task_objective_constraint",
    "D3_learning_reasoning_planning", "D4_perception_memory_control", "D5_data_compute_eval",
}
DELTA_TYPES = {"incremental_gain", "new_composition", "counter_example", "paradigm_shift"}
MAX_BYTES = 12 * 1024 * 1024
SOCIAL_HOSTS = ("bsky.app", "x.com", "twitter.com", "reddit.com", "threads.com", "threads.net")


def load_list(path):
    items = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(items, list) or any(not isinstance(row, dict) for row in items):
        raise ValueError(f"文件需为 JSON 对象数组。{path}")
    return items


def write_packet(path, packet):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(packet, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.ignored = False

    def handle_starttag(self, tag, attrs):
        if tag in {"style", "script"}:
            self.ignored = True

    def handle_endtag(self, tag):
        if tag in {"style", "script"}:
            self.ignored = False

    def handle_data(self, data):
        if not self.ignored:
            self.parts.append(data)


def plain(value):
    parser = TextParser()
    parser.feed(str(value or ""))
    return " ".join(" ".join(parser.parts).split())


def canonical_url(url, base=""):
    value = urlsplit(urljoin(base, url.strip()))
    if value.scheme not in {"http", "https"} or not value.hostname or value.username is not None:
        raise ValueError(f"无法识别的公开来源网址。{url}")
    # Preserve release/version selectors and remove common outbound tracking parameters.
    query = [(k, v) for k, v in parse_qsl(value.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}]
    return urlunsplit(("https", value.netloc.lower(), value.path.rstrip("/") or "/", urlencode(query), ""))


def source_date(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.removesuffix("Z") + ("+00:00" if value.endswith("Z") else "")).date()
    except ValueError:
        pass
    try:
        return parsedate_to_datetime(value).date()
    except (ValueError, TypeError):
        pass
    for fmt in ("%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def fetch(source):
    req = Request(source["endpoint"], headers={
        "User-Agent": "AI-Frontier-Radar/1.0 (public feed reader)",
        "Accept": "*/*",
    })
    with urlopen(req, timeout=18) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("订阅内容超过本地读取上限")
    return data


def xml_entries(data):
    if re.search(br"<!\s*(?:DOCTYPE|ENTITY)", data, re.IGNORECASE):
        raise ValueError("XML 订阅含实体声明")
    tree = ElementTree.fromstring(data)
    if tree.tag.rsplit("}", 1)[-1] == "rss":
        for item in tree.findall("./channel/item"):
            yield {
                "title": item.findtext("title"),
                "url": item.findtext("link"),
                "date": item.findtext("pubDate") or item.findtext("{*}date"),
                "date_basis": "订阅发布时间",
                "excerpt": item.findtext("description"),
                "revision": item.findtext("{*}announce_type"),
            }
    elif tree.tag.rsplit("}", 1)[-1] == "feed":
        for item in tree.findall("{*}entry"):
            link = next((n for n in item.findall("{*}link") if n.get("rel", "alternate") == "alternate"), None)
            published = item.findtext("{*}published")
            yield {
                "title": item.findtext("{*}title"),
                "url": link.get("href") if link is not None else None,
                "date": published or item.findtext("{*}updated"),
                "date_basis": "来源发布日期" if published else "来源最后更新时间",
                "excerpt": item.findtext("{*}summary") or item.findtext("{*}content"),
            }
    else:
        raise ValueError(f"无法识别的订阅类型。{tree.tag}")


def bluesky_entries(data):
    for item in json.loads(data)["feed"]:
        post = item["post"]
        if item.get("reason") or post["record"].get("reply"):
            continue
        body = post["record"].get("text", "")
        if not body.strip():
            continue
        handle = post["author"]["handle"]
        yield {"title": body.splitlines()[0], "excerpt": body,
            "url": f'https://bsky.app/profile/{handle}/post/{post["uri"].rsplit("/", 1)[-1]}',
            "date": post["record"].get("createdAt"), "date_basis": "公开原帖日期"}


def sitemap_entries(data, prefixes):
    if re.search(br"<!\s*(?:DOCTYPE|ENTITY)", data, re.IGNORECASE):
        raise ValueError("XML 站点索引含实体声明")
    tree = ElementTree.fromstring(data)
    for entry in tree.findall("{*}url"):
        url = entry.findtext("{*}loc") or ""
        path = urlsplit(url).path
        modified = entry.findtext("{*}lastmod")
        if modified and any(path.startswith(prefix) and path[len(prefix):].strip("/") for prefix in prefixes):
            yield {"title": path.rsplit("/", 1)[-1].replace("-", " "), "url": url,
                "date": modified, "date_basis": "站点索引最后更新日期，发布日需查原文",
                "index_only": True, "excerpt": ""}


def discover(source, today, since):
    stats = {"id": source["id"], "name": source["name"], "endpoint": source["endpoint"]}
    try:
        data = fetch(source)
        kind = source["format"]
        if kind == "xml":
            entries = list(xml_entries(data))
        elif kind == "bluesky":
            entries = list(bluesky_entries(data))
        elif kind == "sitemap":
            entries = list(sitemap_entries(data, source["path_prefixes"]))
        else:
            raise ValueError(f"来源格式不受支持。{kind}")
        items = []
        unknown_dates = 0
        for entry in entries:
            title = plain(entry.get("title"))[:260]
            url = entry.get("url")
            if not title or not url:
                continue
            day = source_date(entry.get("date"))
            if day is None:
                unknown_dates += 1
            elif not since <= day <= today:
                continue
            try:
                url = canonical_url(url, source["endpoint"])
            except ValueError:
                continue
            key = url
            basis = entry["date_basis"]
            is_paper_announcement = source["source_type"] == "paper" and basis == "订阅发布时间"
            original_date = None if is_paper_announcement or entry.get("index_only") or basis == "来源最后更新时间" else day
            revision = (entry.get("revision") or "").strip().lower()
            if source["source_type"] == "paper" and revision.startswith("replace") and day:
                key += f"#revision-{day.isoformat()}"
            items.append({
                "id": "fu_radar_" + sha256(key.encode()).hexdigest()[:24],
                "dedup_key": key, "title": title, "source_url": url,
                "source_type": source["source_type"], "track": source.get("track", "未归线前沿观测"),
                "captured_date": today.isoformat(), "published_date": original_date.isoformat() if original_date else None,
                "source_date": day.isoformat() if day else None,
                "date_basis": ("arXiv 公告日期，提交日与版本需查原文" if is_paper_announcement else basis) if day else "来源未给出可解析日期",
                "excerpt": plain(entry.get("excerpt"))[:400],
                "source_ids": [source["id"]], "review_status": "pending",
            })
        return items, {**stats, "status": "ok", "received": len(entries),
                       "in_window": len(items), "undated": unknown_dates}
    except (OSError, ValueError, KeyError, TypeError, ElementTree.ParseError) as exc:
        return [], {**stats, "status": "failed", "error": str(exc)[:240]}


def open_queue(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=25)
    conn.execute("""CREATE TABLE IF NOT EXISTS candidates (
        id TEXT PRIMARY KEY, payload TEXT NOT NULL, first_seen TEXT NOT NULL,
        last_seen TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', last_review TEXT
    )""")
    return conn


def public_search_url(value):
    if not isinstance(value, str) or re.search(r"""[<>\\"']|[\x00-\x20\x7f]""", value.strip()):
        return None
    try:
        url = canonical_url(value)
        host = urlsplit(url).hostname
    except ValueError:
        return None
    try:
        return url if ip_address(host).is_global else None
    except ValueError:
        return url if "." in host and not host.endswith((".local", ".internal")) else None


def search_discovery(today, since, query=None):
    stats = {"id": "ai_web_search", "name": "AI 网页搜索"}
    try:
        result = ResponsesSearch().discover({
            "since": since.isoformat(), "today": today.isoformat(),
            "topic": query or "人工智能论文、公司工程实践、开源版本、独立评测、研究者动态与治理",
            "source_types": sorted(TYPES), "max_items": 8,
        })
        if not isinstance(result.value.get("items"), list):
            raise RadarAIError("AI 采集结果缺少候选数组")
    except RadarAIError as exc:
        return [], {**stats, "status": "failed", "error": str(exc)}

    seen_urls = {public_search_url(link) for link in result.seen_urls} - {None}
    items = []
    for row in result.value["items"]:
        if not isinstance(row, dict):
            continue
        url = public_search_url(row.get("source_url"))
        title = plain(row.get("title"))[:260]
        kind = row.get("source_type")
        day = source_date(row.get("published_date")) if isinstance(row.get("published_date"), str) else None
        if not url or url not in seen_urls or not title or kind not in TYPES or not day or not since <= day <= today:
            continue
        key = url
        parsed = urlsplit(url)
        if parsed.hostname in {"arxiv.org", "www.arxiv.org"}:
            paper = re.fullmatch(r"/(?:abs|pdf|html)/(.+?)(v[0-9]+)?(?:[.]pdf)?", parsed.path)
            if paper:
                paper_id, version = paper.groups()
                url = f"https://arxiv.org/abs/{paper_id}{version or ''}"
                key = f"https://arxiv.org/abs/{paper_id}"
                if version and version != "v1":
                    key += f"#revision-{day.isoformat()}"
        items.append({
            "id": "fu_radar_" + sha256(key.encode()).hexdigest()[:24],
            "dedup_key": key, "title": title, "source_url": url,
            "source_type": kind, "track": plain(row.get("track"))[:110] or "未归线前沿观测",
            "captured_date": today.isoformat(), "published_date": None, "source_date": day.isoformat(),
            "date_basis": "AI 搜索报告的原文日期，入库前需核验",
            "excerpt": plain(row.get("excerpt"))[:400],
            "source_ids": [stats["id"]], "review_status": "pending",
        })
        if len(items) == 8:
            break
    return items, {**stats, "status": "ok", "received": len(result.value["items"]),
                   "in_window": len(items), "model": result.model, "response_id": result.response_id}


def collect(sources, queue, out, days, now, *, ai_search=False, ai_query=None):
    today = now.date()
    since = today - timedelta(days=days - 1)
    active = [s for s in sources if s.get("enabled", True) and "endpoint" in s]
    if not active and not ai_search:
        raise ValueError("来源清单中没有可运行的在线订阅")
    with ThreadPoolExecutor(max_workers=min(6, len(active) + int(ai_search))) as pool:
        feeds = [pool.submit(discover, source, today, since) for source in active]
        if ai_search:
            feeds.append(pool.submit(search_discovery, today, since, ai_query))
        batches = [feed.result() for feed in feeds]
    merged = {}
    for items, _ in batches:
        for item in items:
            previous = merged.setdefault(item["id"], item)
            previous["source_ids"] = sorted(set(previous["source_ids"] + item["source_ids"]))
    status = [source for _, source in batches]
    timestamp = now.isoformat(timespec="seconds")
    new = 0
    with closing(open_queue(queue)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        for key, item in merged.items():
            row = db.execute("SELECT payload FROM candidates WHERE id = ?", (key,)).fetchone()
            if row:
                original = json.loads(row[0])
                source_ids = sorted(set(original["source_ids"] + item["source_ids"]))
                if item["source_ids"] == ["ai_web_search"] and len(source_ids) > 1:
                    item = original
                    merged[key] = item
                item["captured_date"] = original["captured_date"]
                item["source_ids"] = source_ids
            else:
                new += 1
            db.execute("""INSERT INTO candidates(id,payload,first_seen,last_seen) VALUES(?,?,?,?)
              ON CONFLICT(id) DO UPDATE SET
                payload = CASE WHEN candidates.status = 'pending' THEN excluded.payload ELSE candidates.payload END,
                last_seen = excluded.last_seen""", (key, json.dumps(item, ensure_ascii=False), timestamp, timestamp))
    success = sum(source["status"] == "ok" for source in status)
    write_packet(out, {"schema_version": 1, "generated_at": timestamp, "since": since.isoformat(),
        "source_count": success, "configured_source_count": len(status), "sources": status,
        "new_candidates": new, "items": list(merged.values())})
    print(f"[采集] {success}/{len(status)} 个来源成功，候选 {len(merged)} 条，首次见到 {new} 条 -> {out}")
    for s in status:
        if s["status"] == "failed":
            print(f"[来源失败] {s['name']} · {s['error']}", file=sys.stderr)
    return bool(success)


def pending_items(queue, limit, candidate_id=None):
    with closing(open_queue(queue)) as db:
        rows = db.execute("""SELECT payload FROM candidates
            WHERE status = 'pending' AND (? IS NULL OR id = ?)
            ORDER BY last_review IS NOT NULL, last_review, first_seen DESC, id""",
                          (candidate_id, candidate_id)).fetchall()
    items = [json.loads(row[0]) for row in rows]
    groups = {}
    for item in items:
        groups.setdefault(item["source_type"], []).append(item)
    ordered = []
    # Select across source types so dozens of arXiv entries do not hide daily releases.
    for i in range(limit):
        for group in groups.values():
            if i < len(group):
                ordered.append(group[i])
        if len(ordered) >= limit:
            break
    return ordered[:limit], len(items)


def queue_for_review(queue, out, limit):
    items, total = pending_items(queue, limit)
    write_packet(out, {"schema_version": 1, "pending_count": total, "items": items})
    print(f"[待核验] {len(items)}/{total} 条 -> {out}")


def ai_decision(item, client, today):
    key = item["id"]
    source = public_search_url(item.get("source_url"))
    if not source:
        return {"id": key, "status": "pending", "reason": "候选缺少可核查的公开来源网址"}
    result = client.verify({
        "candidate": {"title": item["title"], "source_url": source,
                      "source_date": item.get("source_date"), "date_basis": item.get("date_basis"),
                      "excerpt": item.get("excerpt", "")},
        "today": today.isoformat(), "source_types": sorted(TYPES), "delta_types": sorted(DELTA_TYPES),
    })
    data = result.value
    audit = {"model": result.model, "response_id": result.response_id}
    pending = {"id": key, "status": "pending", "ai_review": audit,
               "reason": plain(data.get("reason"))[:1200] or "现有证据不足以核验"}
    if data.get("status") != "verified":
        return pending

    url = public_search_url(data.get("source_url"))
    opened = {public_search_url(link) for link in result.opened_urls} - {None}
    source_type = data.get("source_type")
    if not url or url not in opened:
        return {**pending, "reason": "网页工具没有记录打开所引用的原始来源"}
    host = urlsplit(url).hostname
    if (data.get("source_basis") != "direct" or source_type not in TYPES
            or any(host == domain or host.endswith("." + domain) for domain in SOCIAL_HOSTS)):
        return {**pending, "reason": "需要论文、工程报告、正式发布或其他直接证据作为核验依据"}
    locator = plain(data.get("source_locator"))[:320]
    note = plain(data.get("evidence_note"))[:600]
    summary = plain(data.get("delta_summary"))[:1600]
    boundary = plain(data.get("verification_boundary"))[:1600]
    if not all((locator, note, summary, boundary)):
        return {**pending, "reason": "原文位置、证据说明、摘要或核验边界缺失"}
    raw_date = data.get("published_date")
    try:
        published = date.fromisoformat(raw_date) if raw_date else None
    except (TypeError, ValueError):
        return {**pending, "reason": "发布日期无法解析"}
    if published and published > today:
        return {**pending, "reason": "原文日期晚于当前日期，需进一步核对"}
    delta = data.get("delta_type")
    return {
        "id": key, "status": "verified", "reason": pending["reason"],
        "source_url": url, "source_type": source_type,
        "title": plain(data.get("title"))[:260] or item["title"],
        "published_date": published.isoformat() if published else None,
        "source_locator": locator, "delta_summary": summary, "verification_boundary": boundary,
        "eval_condition": plain(data.get("eval_condition"))[:500], "version_tag": plain(data.get("version_tag"))[:100],
        "delta_type": delta if delta in DELTA_TYPES else "incremental_gain",
        "ai_review": {**audit, "opened_url": url, "evidence_note": note},
    }


def ai_review_queue(queue, out, limit, candidate_id=None):
    items, _ = pending_items(queue, limit, candidate_id)
    if candidate_id and not items:
        raise ValueError("指定候选不存在或已处理")
    decisions = []
    failed = False
    if items:
        client = ResponsesSearch()
        today = datetime.now().astimezone().date()
        for item in items:
            try:
                decisions.append(ai_decision(item, client, today))
            except RadarAIError as exc:
                print(f"[AI 核验中断] {item['id']} · {exc}", file=sys.stderr)
                failed = True
                break
    write_packet(out, decisions)
    verified = sum(result["status"] == "verified" for result in decisions)
    print(f"[AI 核验] 已检查 {len(decisions)}/{len(items)} 条，建议发布 {verified} 条 -> {out}")
    return not failed


def publish(queue, review_path, kb_db, out):
    decisions = load_list(review_path)
    candidates = []
    graph_actions = []
    statuses = []
    now = datetime.now().astimezone()
    importer = ROOT.parent / "knowledge-base" / "import_frontier.py"
    review_ids = set()
    if not kb_db.is_file() or not importer.is_file():
        raise ValueError("找不到知识库数据库或发布脚本")
    with closing(open_queue(queue)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        for d in decisions:
            key = d.get("id")
            status = d.get("status")
            if not isinstance(key, str) or key in review_ids or status not in {"pending", "verified", "rejected"}:
                raise ValueError(f"复核记录的 ID 或状态无效。{key}")
            review_ids.add(key)
            raw = db.execute("SELECT payload,status FROM candidates WHERE id = ?", (key,)).fetchone()
            if raw is None or raw[1] not in {"pending", status}:
                raise ValueError(f"候选不存在，或已完成与本次不同的决定。{key}")
            note = plain(d.get("reason"))[:1200]
            if not note:
                raise ValueError(f"复核记录需说明判定依据。{key}")
            statuses.append((status, now.isoformat(timespec="seconds"), key))
            actions = d.get("graph_actions", [])
            if not isinstance(actions, list) or any(not isinstance(action, dict) for action in actions):
                raise ValueError(f"graph_actions 须为操作数组。{key}")
            if status != "verified":
                if actions:
                    raise ValueError(f"仅已核验候选可提交入图操作。{key}")
                continue
            graph_actions.extend({**action, "observation_id": key} for action in actions)
            row = json.loads(raw[0])
            summary = plain(d.get("delta_summary"))[:1600]
            boundary = plain(d.get("verification_boundary"))[:1600]
            locator = plain(d.get("source_locator"))[:320]
            source = d.get("source_url")
            source_type = d.get("source_type", row["source_type"])
            dimension = d.get("dimension")
            delta = d.get("delta_type", "incremental_gain")
            if not all((summary, boundary, locator, source)):
                raise ValueError(f"入库需核验摘要、边界、原文链接和原文位置。{key}")
            if source_type not in TYPES or delta not in DELTA_TYPES or (dimension and dimension not in DIMENSIONS):
                raise ValueError(f"来源类型、维度或变化分类不合法。{key}")
            date_value = d.get("published_date")
            if date_value is not None:
                date_value = date.fromisoformat(date_value).isoformat()
            candidates.append({
                "id": key, "dedup_key": row["dedup_key"], "captured_date": row["captured_date"],
                "title": plain(d.get("title") or row["title"])[:260],
                "source_type": source_type, "source_url": canonical_url(source),
                "published_date": date_value, "track": plain(d.get("track") or row["track"])[:110],
                "dimension": dimension, "delta_type": delta, "review_status": "verified",
                "delta_summary": summary, "target_entity_id": d.get("target_entity_id"),
                "verification_boundary": f"{boundary} 原文位置：{locator}",
                "version_tag": plain(d.get("version_tag"))[:100] or None,
                "eval_condition": plain(d.get("eval_condition"))[:500] or None,
                "evidence_grade": plain(d.get("evidence_grade"))[:100] or None,
            })
        packet = {"schema_version": 1, "source_count": len({item["source_url"] for item in candidates}),
                  "review_file": review_path.name, "decisions": decisions, "items": candidates}
        if graph_actions:
            packet["graph_actions"] = graph_actions
        write_packet(out, packet)
        if candidates:
            subprocess.run([sys.executable, "-B", str(importer), "--db", str(kb_db.resolve()),
                            "--feed", str(out.resolve()), "--sync-html"], check=True)
        db.executemany("UPDATE candidates SET status = ?, last_review = ? WHERE id = ?", statuses)
    print(f"[复核] {len(decisions)} 条，已核验交付 {len(candidates)} 条 -> {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--collect", action="store_true", help="从配置的在线来源采集")
    mode.add_argument("--queue-out", action="store_true", help="导出等待核验的候选")
    mode.add_argument("--ai-verify", action="store_true", help="调用 AI 网页搜索核验队列并生成复核文件")
    mode.add_argument("--review", type=Path, help="复核决定 JSON 文件")
    mode.add_argument("--feed", type=Path, help="兼容原有本地候选输入")
    parser.add_argument("--out", type=Path, required=True, help="新的结果文件路径")
    parser.add_argument("--sources", type=Path, default=ROOT / "data/radar_sources.json")
    parser.add_argument("--queue-db", type=Path, default=ROOT / "runs/queue.sqlite")
    parser.add_argument("--publish-db", type=Path, default=ROOT.parent / "knowledge-base/ai_knowledge.db")
    parser.add_argument("--days", type=int, default=3, help="在线采集回看的自然日数，含今天")
    parser.add_argument("--limit", type=int, help="核验候选上限（导出默认 36 条，AI 核验默认 6 条）")
    parser.add_argument("--ai-search", action="store_true", help="采集时使用 AI 网页搜索补充来源")
    parser.add_argument("--ai-query", help="限定本次 AI 搜索主题，需与 --collect --ai-search 同用")
    parser.add_argument("--candidate-id", help="仅由 AI 核验指定的待核验候选")
    args = parser.parse_args()
    if args.days < 1 or (args.limit is not None and args.limit < 1):
        parser.error("--days 和 --limit 应大于 0")
    if args.ai_search and not args.collect:
        parser.error("--ai-search 需与 --collect 同用")
    if args.ai_query and not args.ai_search:
        parser.error("--ai-query 需与 --ai-search 同用")
    if args.candidate_id and not args.ai_verify:
        parser.error("--candidate-id 需与 --ai-verify 同用")
    if args.out.exists():
        parser.error(f"输出已存在，请指定新文件。{args.out}")
    if args.collect:
        raise SystemExit(0 if collect(load_list(args.sources), args.queue_db, args.out, args.days,
                                     datetime.now().astimezone(), ai_search=args.ai_search,
                                     ai_query=args.ai_query) else 1)
    if args.queue_out:
        queue_for_review(args.queue_db, args.out, args.limit or 36)
    elif args.ai_verify:
        try:
            ok = ai_review_queue(args.queue_db, args.out, args.limit or 6, args.candidate_id)
        except (RadarAIError, ValueError) as exc:
            parser.exit(1, f"[AI 核验] {exc}\n")
        raise SystemExit(0 if ok else 1)
    elif args.review:
        publish(args.queue_db, args.review, args.publish_db, args.out)
    else:
        items = load_list(args.feed or ROOT / "data/radar_feed_sample.json")
        for i, row in enumerate(items, 1):
            values = (row.get("dedup_key") or row.get("id"), row.get("title"), row.get("source_url"))
            if not all(isinstance(value, str) and value.strip() for value in values):
                raise ValueError(f"第 {i} 条本地候选记录缺少标识、标题或来源链接")
        write_packet(args.out, {"schema_version": 1, "source_count": len(load_list(args.sources)), "items": items})


if __name__ == "__main__":
    main()
