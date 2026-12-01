# TRUTHLENS — AI News Intelligence & Fake News Screening

TRUTHLENS is a Streamlit application built around the uploaded Fake News Detection System. It combines Groq-powered preliminary article screening, optional Neo4j persistence, document ingestion and a premium multi-section dashboard.

## Features
- Horizontal header navigation; no conventional sidebar.
- Single-article analysis from pasted headlines and article text.
- Batch ingestion from CSV, TSV, JSON, TXT, PDF, DOCX, Markdown and HTML.
- AI output: Real / Fake / Needs Verification, confidence, reasoning and summary.
- Optional Neo4j persistence with Article, Source and Author nodes.
- Session analytics and CSV export of assessment history.
- Custom favicon and fixed developer-credit footer.

## Requirements
- Python 3.10+
- Groq API key for AI assessment.
- Neo4j database credentials for graph persistence (optional; app analysis can run without Neo4j).

## Setup (Windows PowerShell)
```powershell
cd TRUTHLENS
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```
Edit `.streamlit/secrets.toml` and enter your Groq and Neo4j credentials. Do not commit this file or share API keys.

## Run
```powershell
streamlit run app.py
```
Streamlit opens the application in your browser.

## CSV format
Recommended columns:
- `title` or `headline`
- `text`, `content`, `article` or `body`
- `source` or `publisher` (optional)
- `author` (optional)
- `label` (optional; retained only if included in source data, not treated as ground truth by the AI)

Each row containing article text becomes one assessment. If the CSV has no recognized text column, the app attempts to use the longest text-like column.

## PDF / DOCX notes
Text-based PDFs and DOCX files are supported. Scanned image-only PDFs require OCR; OCR is not bundled. A multi-page paper is treated as one document assessment. For best results, upload individual news articles or documents containing a clearly identifiable story.

## Neo4j model
The app writes `Article` nodes and optional `Source` / `Author` nodes connected with `PUBLISHED_BY` and `WRITTEN_BY` relationships. It does not delete existing database data.

## Important limitations
- AI classification is a preliminary screening aid, not proof that a story is true or false.
- Confidence is the model-reported estimate, not a calibrated statistical probability.
- The application does not independently browse the web or verify citations.
- Neo4j is optional; without it, results remain in the current Streamlit session.
- Uploaded files are processed in memory and are not permanently stored by this app.

## Project structure
```text
TRUTHLENS/
├── app.py
├── groq_analyzer.py
├── neo4j_utils.py
├── ingestion.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── secrets.toml.example
└── assets/
    ├── favicon.png
    └── favicon.svg
```

**Designed and Developed by Mohamed Riyaz S.**
