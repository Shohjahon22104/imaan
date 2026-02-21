# IELTS Material Pipeline (PDF -> Database -> Mock Tests)

This repository gives you a practical pipeline to turn private IELTS PDF materials into structured, reusable data for your web app.

## Goal

You said you already have PDFs but cannot directly share the raw files with students. This pipeline helps you:

1. Extract content from IELTS PDFs.
2. Convert it into a structured JSON format.
3. Import JSON into a SQLite database.
4. Serve questions/materials in your own web app as mock tests.

## Suggested workflow

1. Put PDF files in a private folder (outside your public web root).
2. Run `convert_pdf_to_ielts_json.py` to extract text and split sections.
3. Manually review JSON (important for quality and answer keys).
4. Run `import_json_to_sqlite.py` to store material in DB.
5. Build your frontend from DB records instead of exposing raw PDFs.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1) Convert PDF into editable JSON
python scripts/convert_pdf_to_ielts_json.py \
  --pdf /path/to/your/material.pdf \
  --title "Cambridge Practice Set 01" \
  --skill reading \
  --out data/material_01.json

# 2) Create DB schema
sqlite3 data/ielts.db < schema.sql

# 3) Import JSON into SQLite
python scripts/import_json_to_sqlite.py \
  --json data/material_01.json \
  --db data/ielts.db
```

## JSON format

The converter produces this structure:

```json
{
  "title": "Cambridge Practice Set 01",
  "skill": "reading",
  "source_file": "material.pdf",
  "sections": [
    {
      "name": "Passage 1",
      "passage_text": "...",
      "questions": [
        {
          "number": 1,
          "prompt": "...",
          "question_type": "multiple_choice",
          "options": ["A...", "B...", "C...", "D..."],
          "answer_key": null,
          "explanation": null
        }
      ]
    }
  ]
}
```

## Notes for Listening/Writing

- **Listening**: store transcript and audio metadata in DB (audio file path/URL can stay private behind signed URLs).
- **Writing**: store prompts, band descriptors, and sample answer metadata.

## Important quality step

PDF extraction is never perfect. Always review generated JSON before importing. Add answer keys and question types during review if missing.

## Next integration step

Expose API endpoints from your backend:

- `GET /api/tests?skill=reading`
- `GET /api/tests/:id`
- `POST /api/tests/:id/submit`

That lets students practice safely without ever downloading your raw copyrighted PDFs.
