#!/usr/bin/env python3
"""从知识库基础数据、前沿快照与发布归档重建数据库和正式网页。"""

import argparse
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from import_frontier import HTML_FILES, RELEASE_HISTORY, import_file, replay_frontier_releases, review_file
from sync_db_to_html import link_db_to_html


ROOT = Path(__file__).resolve().parent
SEED_SCRIPTS = (
    "seed_ml_planet_full.py",
    "seed_symbolic_planet.py",
    "seed_dl_planet.py",
    "seed_language_planet.py",
    "seed_perception_planet.py",
    "seed_multimodal_planet.py",
    "seed_agent_rag_planet.py",
    "seed_robotics_planet.py",
    "seed_infra_eval_gov_planet.py",
)

SQL_PATCHES = (
    "apply_2026_update.sql",
    "sql/apply_v112_v114_milestones.sql",
    "sql/apply_step1_calibration.sql",
    "sql/apply_step2_history_and_pipeline.sql",
    "sql/apply_step3_expansion_and_study.sql",
    "sql/apply_v115_final_step1.sql",
    "sql/apply_remaining_evidence_fixes.sql",
    "sql/apply_benchmark_and_trend_sources.sql",
    "sql/apply_v115_andromeda_structure.sql",
    "sql/apply_v115_text_refine.sql",
    "sql/apply_v115_final_stage2.sql",
    "sql/apply_v116_symbolic_depth.sql",
)


def rebuild(output: Path, *, feeds: tuple[Path, ...] = (), reviews: tuple[Path, ...] = ()) -> None:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"目标文件已存在，请指定新路径：{output}")
    output.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix=".kb-rebuild-", dir=output.parent) as temp:
        staging = Path(temp) / "knowledge.db"
        for script in ("init_taxonomy_db.py", *SEED_SCRIPTS):
            subprocess.run([sys.executable, script, "--db", str(staging)], cwd=ROOT, check=True)

        with closing(sqlite3.connect(staging)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            for script in SQL_PATCHES:
                connection.executescript((ROOT / script).read_text(encoding="utf-8"))
            connection.commit()

        import_file(staging, ROOT / "data/frontier_release_snapshot.json")
        replay_frontier_releases(staging, ROOT / RELEASE_HISTORY)
        for feed in feeds:
            import_file(staging, feed)
        for review in reviews:
            review_file(staging, review)

        with closing(sqlite3.connect(staging)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("SQLite 完整性检查未通过")
            if connection.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("存在无效的实体引用")

        os.link(staging, output)

    print(f"[OK] 已生成知识库 {output}")


def build_release(output: Path, *, feeds: tuple[Path, ...] = (), reviews: tuple[Path, ...] = ()) -> None:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"输出目录已存在，请用 --output-dir 指定一个新目录：{output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".kb-release-", dir=output.parent) as temp:
        release = Path(temp) / "release"
        release.mkdir()
        database = release / "ai_knowledge.db"
        rebuild(database, feeds=feeds, reviews=reviews)
        for filename in HTML_FILES:
            link_db_to_html(database, ROOT / HTML_FILES[0], release / filename)
        os.rename(release, output)
    print(f"[OK] 知识库与两个网页已生成 -> {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    paths = parser.add_mutually_exclusive_group()
    paths.add_argument("--db", type=Path, help="仅重建 SQLite 数据库，保存到新文件")
    paths.add_argument("--output-dir", type=Path, help="重建完整输出，默认在包目录下生成 rebuilt")
    parser.add_argument("--feed", type=Path, action="append", default=[], help="重放候选文件，可重复指定")
    parser.add_argument("--review", type=Path, action="append", default=[], help="在候选入库后重放复核文件，可重复指定")
    args = parser.parse_args()
    if args.db is not None:
        rebuild(args.db, feeds=args.feed, reviews=args.review)
    else:
        output = args.output_dir if args.output_dir is not None else ROOT / "rebuilt"
        build_release(output, feeds=args.feed, reviews=args.review)


if __name__ == "__main__":
    main()
