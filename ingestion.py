import io
import json
import re
from pathlib import Path
import pandas as pd

SUPPORTED_TYPES = ["csv","tsv","json","txt","pdf","docx","md","html"]

TITLE_COLUMNS = ["title","headline","news_title","article_title","subject"]
TEXT_COLUMNS = ["text","content","article","body","description","news","full_text"]
SOURCE_COLUMNS = ["source","publisher","publication","news_source"]
AUTHOR_COLUMNS = ["author","writer","byline"]

def _find_column(columns, candidates):
    lookup = {str(c).strip().lower(): c for c in columns}
    for candidate in candidates:
        if candidate in lookup:
            return lookup[candidate]
    return None

def dataframe_to_articles(data, filename="uploaded.csv"):
    if isinstance(data, list):
        rows = data
        if rows and isinstance(rows[0], dict):
            df = pd.DataFrame(rows)
        else:
            return [{"title":Path(filename).stem,"text":str(x),"source":filename} for x in rows]
    else:
        df = data
    if df.empty:
        return []
    title_col = _find_column(df.columns, TITLE_COLUMNS)
    text_col = _find_column(df.columns, TEXT_COLUMNS)
    source_col = _find_column(df.columns, SOURCE_COLUMNS)
    author_col = _find_column(df.columns, AUTHOR_COLUMNS)
    # If a dataset has no recognized body column, use the first long text-like column.
    if text_col is None:
        candidates = [c for c in df.columns if df[c].dtype == object]
        if candidates:
            text_col = max(candidates, key=lambda c: df[c].fillna("").astype(str).str.len().mean())
    items = []
    for idx, row in df.iterrows():
        body = str(row.get(text_col,"") if text_col is not None else "").strip()
        if not body or body.lower() == "nan":
            continue
        title = str(row.get(title_col,"") if title_col is not None else f"News item {idx+1}").strip()
        if not title or title.lower() == "nan":
            title = f"News item {idx+1}"
        items.append({
            "title":title,
            "text":body,
            "source":str(row.get(source_col,filename)) if source_col is not None else filename,
            "author":str(row.get(author_col,"")) if author_col is not None else "",
        })
    return items

def extract_news(uploaded_file):
    name = uploaded_file.name
    suffix = Path(name).suffix.lower()
    raw = uploaded_file.getvalue()
    if suffix == ".csv":
        return pd.read_csv(io.BytesIO(raw), encoding_errors="replace")
    if suffix == ".tsv":
        return pd.read_csv(io.BytesIO(raw), sep="\t", encoding_errors="replace")
    if suffix == ".json":
        data = json.loads(raw.decode("utf-8-sig"))
        if isinstance(data, dict):
            data = data.get("articles", data.get("data", [data]))
        return pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
    if suffix in {".txt",".md",".html"}:
        text = raw.decode("utf-8-sig", errors="replace")
        if suffix == ".html":
            text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S|re.I)
            text = re.sub(r"<[^>]+>", " ", text)
            text = re.sub(r"\s+", " ", text)
        return [{"title":Path(name).stem,"text":text.strip(),"source":name}]
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(raw))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if not text.strip():
            raise ValueError("No extractable text found. This may be a scanned PDF; OCR is not included.")
        return [{"title":Path(name).stem,"text":text,"source":name}]
    if suffix == ".docx":
        from docx import Document
        doc = Document(io.BytesIO(raw))
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        if not text.strip():
            raise ValueError("No readable paragraph text found in this DOCX.")
        return [{"title":Path(name).stem,"text":text,"source":name}]
    raise ValueError(f"Unsupported file format: {suffix}")
