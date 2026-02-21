#!/usr/bin/env python3
"""Convert IELTS PDF content into structured JSON for database import.

This is a starter parser: it extracts all text and uses lightweight heuristics
for section and question detection. You should review output manually.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from pypdf import PdfReader

SKILLS = {"reading", "listening", "writing"}


def extract_pdf_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    chunks: list[str] = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks)


def split_sections(raw_text: str) -> list[dict]:
    """Split by simple passage markers; fallback to one section."""
    pattern = re.compile(r"(?im)^(passage\s+\d+|section\s+\d+)\b")
    matches = list(pattern.finditer(raw_text))

    if not matches:
        return [{"name": "Section 1", "body": raw_text.strip()}]

    sections: list[dict] = []
    for idx, match in enumerate(matches):
        start = match.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw_text)
        name = match.group(1).strip().title()
        body = raw_text[start:end].strip()
        sections.append({"name": name, "body": body})
    return sections


def extract_questions(section_text: str) -> tuple[str, list[dict]]:
    """Extract question lines that begin with numbers (e.g., 1., 2))."""
    lines = [ln.strip() for ln in section_text.splitlines() if ln.strip()]
    question_re = re.compile(r"^(\d{1,3})[\.)]\s+(.*)")

    passage_lines: list[str] = []
    questions: list[dict] = []

    for line in lines:
        match = question_re.match(line)
        if match:
            q_no = int(match.group(1))
            prompt = match.group(2).strip()
            questions.append(
                {
                    "number": q_no,
                    "prompt": prompt,
                    "question_type": "unknown",
                    "options": [],
                    "answer_key": None,
                    "explanation": None,
                }
            )
        else:
            passage_lines.append(line)

    return "\n".join(passage_lines).strip(), questions


def convert_pdf(pdf: Path, title: str, skill: str) -> dict:
    text = extract_pdf_text(pdf)
    raw_sections = split_sections(text)

    sections: list[dict] = []
    for sec in raw_sections:
        passage_text, questions = extract_questions(sec["body"])
        sections.append(
            {
                "name": sec["name"],
                "passage_text": passage_text,
                "questions": questions,
            }
        )

    return {
        "title": title,
        "skill": skill,
        "source_file": pdf.name,
        "sections": sections,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert IELTS PDF into JSON")
    parser.add_argument("--pdf", required=True, type=Path, help="Path to source PDF")
    parser.add_argument("--title", required=True, help="Material title")
    parser.add_argument("--skill", required=True, choices=sorted(SKILLS))
    parser.add_argument("--out", required=True, type=Path, help="Output JSON path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = convert_pdf(args.pdf, args.title, args.skill)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
