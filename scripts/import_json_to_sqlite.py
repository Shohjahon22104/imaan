#!/usr/bin/env python3
"""Import IELTS material JSON into SQLite."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Import IELTS JSON into SQLite DB")
    parser.add_argument("--json", required=True, type=Path, help="Path to material JSON")
    parser.add_argument("--db", required=True, type=Path, help="Path to SQLite DB")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = json.loads(args.json.read_text(encoding="utf-8"))

    con = sqlite3.connect(args.db)
    cur = con.cursor()

    cur.execute(
        """
        INSERT INTO materials (title, skill, source_file)
        VALUES (?, ?, ?)
        """,
        (payload["title"], payload["skill"], payload.get("source_file")),
    )
    material_id = cur.lastrowid

    for sec_order, section in enumerate(payload.get("sections", []), start=1):
        cur.execute(
            """
            INSERT INTO sections (material_id, name, passage_text, section_order)
            VALUES (?, ?, ?, ?)
            """,
            (
                material_id,
                section.get("name", f"Section {sec_order}"),
                section.get("passage_text"),
                sec_order,
            ),
        )
        section_id = cur.lastrowid

        for q in section.get("questions", []):
            cur.execute(
                """
                INSERT INTO questions (
                    section_id, question_number, prompt, question_type, answer_key, explanation
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    section_id,
                    q.get("number"),
                    q.get("prompt", ""),
                    q.get("question_type", "unknown"),
                    q.get("answer_key"),
                    q.get("explanation"),
                ),
            )
            question_id = cur.lastrowid

            for opt_order, opt in enumerate(q.get("options", []), start=1):
                cur.execute(
                    """
                    INSERT INTO question_options (question_id, option_order, option_text)
                    VALUES (?, ?, ?)
                    """,
                    (question_id, opt_order, opt),
                )

    con.commit()
    con.close()
    print(f"Imported '{payload['title']}' into {args.db}")


if __name__ == "__main__":
    main()
