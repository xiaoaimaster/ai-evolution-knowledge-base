import io
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import frontier_radar as radar
import radar_ai

API_ENDPOINT = "https://api.example.org/v1/responses"
PAPER = "https://arxiv.org/abs/2612.00123"
DISCOVERY_URL = "https://arxiv.org/pdf/2612.00123v1.pdf"
RELEASE = "https://example.org/releases/fixture-1"
SOCIAL = "https://bsky.app/profile/fixture.invalid/post/1"
TODAY = date(2026, 12, 1)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def response(value, *, seen=(), opened=()):
    return {
        "status": "completed", "id": "resp_fixture", "model": "mock-search-model",
        "output": [
            {"type": "web_search_call", "status": "completed", "action": {
                "type": "search", "sources": [{"type": "url", "url": url} for url in seen],
            }},
            *[{"type": "web_search_call", "status": "completed",
               "action": {"type": "open_page", "url": url}} for url in opened],
            {"type": "message", "role": "assistant", "content": [
                {"type": "output_text", "text": json.dumps(value), "annotations": []},
            ]},
        ],
    }


def discovery(url, day="2026-12-01", kind="paper"):
    return {"source_url": url, "source_type": kind, "title": "AI-suggested title",
            "published_date": day, "track": "inference", "excerpt": "candidate only"}


def verified(url=RELEASE, **fields):
    return {"status": "verified", "reason": "direct evidence", "title": "Fixture release paper",
            "source_url": url, "source_type": "company_release", "source_basis": "direct",
            "published_date": "2026-12-01", "source_locator": "Release Notes, §1",
            "evidence_note": "The source describes the version change",
            "delta_summary": "Fixture description", "verification_boundary": "No benchmark results",
            "delta_type": "incremental_gain", "eval_condition": "", "version_tag": "1",
            **fields}


class RadarAITests(unittest.TestCase):
    def setUp(self):
        self.config = Path(self.enterContext(tempfile.TemporaryDirectory())) / "ai_api.json"
        self.config.write_text(json.dumps({
            "endpoint": API_ENDPOINT, "model": "mock-search-model", "api_key": "test-placeholder",
        }), encoding="utf-8")
        self.enterContext(patch.object(radar_ai, "AI_CONFIG_PATH", self.config))

    def test_blank_config_never_calls_an_endpoint(self):
        self.config.write_text(json.dumps({"endpoint": "", "model": "", "api_key": ""}), encoding="utf-8")
        with patch("radar_ai.open_api_request") as send, self.assertRaisesRegex(
            radar_ai.RadarAIError, "endpoint, model, api_key"
        ):
            radar_ai.ResponsesSearch()
        send.assert_not_called()

    def run_with_response(self, value):
        return patch("radar_ai.open_api_request", return_value=io.BytesIO(json.dumps(value).encode()))

    def test_responses_request_contract(self):
        value = response({"items": []}, seen=[RELEASE])
        with self.run_with_response(value) as send:
            result = radar_ai.ResponsesSearch().discover({"max_items": 8})
        request = send.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(request.full_url, API_ENDPOINT)
        self.assertEqual(request.get_header("Authorization"), "Bearer test-placeholder")
        self.assertEqual(body["model"], "mock-search-model")
        self.assertFalse(body["store"])
        self.assertEqual(body["tools"][0]["type"], "web_search")
        self.assertEqual(body["include"], ["web_search_call.action.sources"])
        self.assertTrue(body["text"]["format"]["strict"])
        self.assertEqual(result.seen_urls, {RELEASE})

    def test_collection_shares_queue_with_subscription_and_filters_results(self):
        items = [discovery(DISCOVERY_URL), discovery(RELEASE, kind="company_release"),
                 discovery("https://example.org/unseen"), discovery("https://example.org/old", "2025-01-01")]
        value = response({"items": items}, seen=[DISCOVERY_URL, RELEASE, "https://example.org/old"])
        feed = (f'<rss><channel><item><title>Original subscription title</title><link>{PAPER}</link>'
                '<pubDate>Tue, 01 Dec 2026 09:00:00 GMT</pubDate></item></channel></rss>').encode()
        source = {"id": "fixture-feed", "name": "Fixture feed", "endpoint": "https://example.org/rss",
                  "source_type": "paper", "format": "xml"}
        now = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            db = root / "queue.sqlite"
            with self.run_with_response(value), patch.object(radar, "fetch", return_value=feed):
                self.assertTrue(radar.collect([source], db, root / "first.json", 3, now, ai_search=True))
            with self.run_with_response(value):
                self.assertTrue(radar.collect([], db, root / "second.json", 3, now, ai_search=True))
            with closing(radar.open_queue(db)) as queue:
                stored = {r["dedup_key"]: r for (payload,) in queue.execute("SELECT payload FROM candidates")
                          for r in [json.loads(payload)]}
            self.assertEqual(set(stored), {PAPER, RELEASE})
            self.assertEqual(stored[PAPER]["title"], "Original subscription title")
            self.assertCountEqual(stored[PAPER]["source_ids"], ["fixture-feed", "ai_web_search"])
            self.assertIsNone(stored[RELEASE]["published_date"])

    def test_ai_failure_keeps_subscription_collection_working(self):
        source = {"id": "fixture-feed", "name": "Fixture feed", "endpoint": "https://example.org/rss",
                  "source_type": "paper", "format": "xml"}
        failure = HTTPError(API_ENDPOINT, 429, "private body", {}, io.BytesIO(b"hidden"))
        now = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch("radar_ai.open_api_request", side_effect=failure), patch.object(
                radar, "fetch", return_value=b"<rss><channel/></rss>"
            ):
                self.assertTrue(radar.collect([source], root / "queue.sqlite", root / "collect.json",
                                             3, now, ai_search=True))
            packet = read_json(root / "collect.json")
        self.assertEqual(packet["source_count"], 1)
        self.assertEqual(packet["configured_source_count"], 2)
        self.assertIn("429", packet["sources"][1]["error"])
        self.assertNotIn("private body", packet["sources"][1]["error"])

    def test_verification_checks_opened_source_and_keeps_only_allowed_fields(self):
        candidate = {"id": "fixture", "title": "Fixture", "source_url": RELEASE}
        cases = [
            ("search_only", response(verified(), seen=[RELEASE]), "pending"),
            ("social", response(verified(url=SOCIAL), opened=[SOCIAL]), "pending"),
            ("secondary", response(verified(source_basis="lead_only"), opened=[RELEASE]), "pending"),
            ("unlocated", response(verified(source_locator=""), opened=[RELEASE]), "pending"),
            ("opened", response(verified(graph_actions=[{"type": "technology"}]), opened=[RELEASE]), "verified"),
        ]
        for name, raw, status in cases:
            with self.subTest(name=name), self.run_with_response(raw):
                decision = radar.ai_decision(candidate, radar_ai.ResponsesSearch(), TODAY)
                self.assertEqual(decision["status"], status)
                self.assertNotIn("graph_actions", decision)
                if status == "verified":
                    self.assertEqual(decision["ai_review"]["opened_url"], RELEASE)

    def test_ai_review_can_publish_through_real_knowledge_base_importer(self):
        template_db = ROOT.parent / "knowledge-base" / "ai_knowledge.db"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            formal = root / "ai_knowledge.db"
            shutil.copyfile(template_db, formal)
            queue = root / "queue.sqlite"
            review = root / "review.json"
            now = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
            with self.run_with_response(response(
                {"items": [discovery(RELEASE, kind="company_release")]}, seen=[RELEASE]
            )):
                self.assertTrue(radar.collect([], queue, root / "candidates.json", 3, now, ai_search=True))
            candidate_id = read_json(root / "candidates.json")["items"][0]["id"]
            with self.run_with_response(response(verified(), opened=[RELEASE])):
                self.assertTrue(radar.ai_review_queue(queue, review, 1, candidate_id))
            self.assertEqual(read_json(review)[0]["status"], "verified")
            with closing(radar.open_queue(queue)) as con:
                self.assertEqual(con.execute("SELECT status FROM candidates").fetchone(), ("pending",))
            radar.publish(queue, review, formal, root / "verified.json")
            with closing(radar.open_queue(queue)) as con:
                self.assertEqual(con.execute("SELECT status FROM candidates").fetchone(), ("verified",))
            with closing(sqlite3.connect(formal)) as con:
                self.assertEqual(con.execute(
                    "SELECT review_status,target_entity_id FROM frontier_updates WHERE id=?", (candidate_id,)
                ).fetchone(), ("verified", None))
            self.assertEqual(len(list((root / "data" / "frontier_releases").glob("*.json"))), 1)
            self.assertEqual(len(list(root.glob("*.html"))), 2)


if __name__ == "__main__":
    unittest.main()
