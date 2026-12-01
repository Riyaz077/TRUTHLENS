import os
from datetime import datetime
import pandas as pd
import streamlit as st

from ingestion import extract_news, dataframe_to_articles, SUPPORTED_TYPES
from groq_analyzer import GroqAnalyzer
from neo4j_utils import Neo4jConnection

st.set_page_config(
    page_title="TRUTHLENS | News Intelligence",
    page_icon="assets/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Premium interface ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --bg:#080d18; --panel:#101827; --muted:#8e9bb0; --line:rgba(148,163,184,.16); --cyan:#53d8e8; --blue:#7197ff; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(ellipse at 12% 0%,rgba(39,92,153,.20),transparent 32%), radial-gradient(ellipse at 88% 12%,rgba(25,157,164,.10),transparent 28%), var(--bg); color:#edf3ff; }
.block-container { max-width:1440px; padding-top:1.2rem; padding-bottom:5.2rem; }
header[data-testid="stHeader"] { background:transparent; }
#MainMenu, footer {visibility:hidden;}
.brand {font-family:'Space Grotesk';font-size:1.65rem;font-weight:700;letter-spacing:-.06em;color:#f5f8ff;}
.brand span {color:var(--cyan);}
.brand-sub {font-size:.68rem;letter-spacing:.19em;text-transform:uppercase;color:#8291a8;margin-top:-3px;}
.topline {height:1px;background:linear-gradient(90deg,transparent,rgba(83,216,232,.55),rgba(113,151,255,.35),transparent);margin:1rem 0 1.4rem;}
.hero {padding:1.55rem 1.7rem;border:1px solid var(--line);border-radius:22px;background:linear-gradient(120deg,rgba(21,38,61,.96),rgba(14,24,40,.88));box-shadow:0 18px 60px rgba(0,0,0,.22);position:relative;overflow:hidden;}
.hero:after {content:'';position:absolute;width:250px;height:250px;right:-80px;top:-120px;border-radius:50%;background:rgba(83,216,232,.11);filter:blur(10px);}
.eyebrow {font-size:.7rem;text-transform:uppercase;letter-spacing:.18em;color:var(--cyan);font-weight:700;}
.hero h1 {font-family:'Space Grotesk';font-size:2.1rem;line-height:1.12;margin:.45rem 0 .55rem;color:#f7faff;}
.hero p {color:#a8b6ca;margin:0;max-width:720px;}
.metric {background:linear-gradient(145deg,rgba(20,32,51,.96),rgba(13,22,36,.96));border:1px solid var(--line);border-radius:17px;padding:1.05rem 1.15rem;min-height:112px;}
.metric-label {font-size:.75rem;color:#93a3b9;letter-spacing:.04em;}
.metric-value {font-family:'Space Grotesk';font-size:1.8rem;font-weight:700;color:#f4f8ff;margin-top:.3rem;}
.metric-note {font-size:.7rem;color:#71849d;margin-top:.1rem;}
.section-title {font-family:'Space Grotesk';font-size:1.15rem;font-weight:700;color:#f1f6ff;margin:1.1rem 0 .65rem;}
.panel {padding:1.1rem 1.2rem;border:1px solid var(--line);border-radius:17px;background:rgba(15,25,41,.84);}
.small-muted {color:#91a0b5;font-size:.82rem;}
div[data-testid="stFileUploader"] {border:1px dashed rgba(83,216,232,.35);border-radius:16px;background:rgba(13,27,44,.55);padding:.6rem;}
.stButton>button {border-radius:11px;border:1px solid rgba(83,216,232,.38);background:linear-gradient(100deg,#176b82,#3158a5);color:white;font-weight:700;padding:.62rem 1.1rem;transition:.2s;}
.stButton>button:hover {border-color:#79e9f3;transform:translateY(-1px);box-shadow:0 8px 25px rgba(41,164,190,.18);}
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"] {background:#0d1726!important;color:#edf3ff!important;border-color:var(--line)!important;border-radius:10px!important;}
.stRadio > div {gap:.45rem;}
.stRadio label {background:rgba(16,29,47,.9);border:1px solid var(--line);padding:.45rem .9rem;border-radius:10px;}
div[data-testid="stDataFrame"] {border:1px solid var(--line);border-radius:13px;overflow:hidden;}
footer {visibility:hidden;}
.fixed-footer {position:fixed;bottom:0;left:0;width:100%;z-index:999;background:rgba(7,12,22,.94);backdrop-filter:blur(14px);border-top:1px solid rgba(148,163,184,.15);padding:.72rem 1rem;text-align:center;color:#8795aa;font-size:.75rem;letter-spacing:.035em;}
.fixed-footer b {color:#dce8fa;font-weight:600;}
div[data-testid="stAlert"] {border-radius:12px;}
</style>
""", unsafe_allow_html=True)

# ---------- Connections ----------
def get_secret(section, key, default=None):
    try:
        return st.secrets[section].get(key, default)
    except Exception:
        return os.getenv(f"{section.upper()}_{key.upper()}", default)

@st.cache_resource(show_spinner=False)
def get_analyzer():
    key = get_secret("groq", "api_key")
    model = get_secret("groq", "model", "llama-3.3-70b-versatile")
    return GroqAnalyzer(key, model) if key else None

@st.cache_resource(show_spinner=False)
def get_neo4j():
    uri = get_secret("neo4j", "uri")
    username = get_secret("neo4j", "username")
    password = get_secret("neo4j", "password")
    if not all([uri, username, password]):
        return None
    try:
        return Neo4jConnection(uri, username, password)
    except Exception:
        return None

if "articles" not in st.session_state:
    st.session_state.articles = []
if "active_page" not in st.session_state:
    st.session_state.active_page = "Overview"

# ---------- Header / horizontal navigation ----------
h1, h2 = st.columns([1.25, 2.4], vertical_alignment="center")
with h1:
    st.markdown('<div class="brand">TRUTH<span>LENS</span></div><div class="brand-sub">News intelligence platform</div>', unsafe_allow_html=True)
with h2:
    st.markdown('<div style="text-align:right;color:#91a0b5;font-size:.78rem;">GRAPH INTELLIGENCE&nbsp;&nbsp; • &nbsp;&nbsp;AI VERIFICATION&nbsp;&nbsp; • &nbsp;&nbsp;EVIDENCE-LED</div>', unsafe_allow_html=True)
st.markdown('<div class="topline"></div>', unsafe_allow_html=True)

pages = ["Overview", "Analyze News", "Upload Center", "Intelligence", "About"]
nav_cols = st.columns([1, 1.15, 1.2, 1.05, 1, 2.2])
for i, page in enumerate(pages):
    with nav_cols[i]:
        if st.button(page, key=f"nav_{page}", use_container_width=True, type="primary" if st.session_state.active_page == page else "secondary"):
            st.session_state.active_page = page
            st.rerun()
with nav_cols[5]:
    st.markdown(f'<div style="text-align:right;padding:.6rem 0;color:#8291a8;font-size:.75rem;">● SYSTEM READY &nbsp; | &nbsp; {datetime.now().strftime("%d %b %Y")}</div>', unsafe_allow_html=True)

driver = get_neo4j()
analyzer = get_analyzer()

def metric_card(label, value, note):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)

def run_analysis(title, text, metadata=None):
    metadata = metadata or {}
    if not analyzer:
        return {"classification":"Review Required","confidence":"N/A","justification":"Groq API key is not configured. Add it in .streamlit/secrets.toml to enable AI analysis.","summary":text[:500]}
    return analyzer.analyze_article(title=title, text=text, metadata=metadata)

def persist_if_possible(item):
    if driver:
        try:
            driver.save_article(item)
            return True
        except Exception as exc:
            st.warning(f"Neo4j save was not completed: {exc}")
    return False

# ---------- Overview ----------
if st.session_state.active_page == "Overview":
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">TRUST • CONTEXT • CLARITY</div>
      <h1>See beyond the headline.</h1>
      <p>An intelligent workspace to inspect news, evaluate credibility signals and explore relationships — powered by Groq AI and a Neo4j knowledge graph.</p>
    </div>""", unsafe_allow_html=True)
    st.write("")
    total = len(st.session_state.articles)
    fake = sum(1 for a in st.session_state.articles if a.get("classification","").lower() == "fake")
    real = sum(1 for a in st.session_state.articles if a.get("classification","").lower() == "real")
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric_card("ARTICLES REVIEWED", total, "Current session")
    with c2: metric_card("FLAGGED AS FAKE", fake, "AI assessment")
    with c3: metric_card("ASSESSED AS REAL", real, "AI assessment")
    with c4: metric_card("NEO4J GRAPH", "Online" if driver else "Not connected", "Connection status")
    st.markdown('<div class="section-title">Your intelligence workspace</div>', unsafe_allow_html=True)
    a,b = st.columns(2)
    with a:
        st.markdown('<div class="panel"><div class="eyebrow">01 / ANALYSIS</div><h3>Investigate a story</h3><div class="small-muted">Submit a headline and article body to receive a classification, confidence estimate, explanation and summary.</div></div>', unsafe_allow_html=True)
        if st.button("Open news analyzer →", key="go_analyze"):
            st.session_state.active_page = "Analyze News"; st.rerun()
    with b:
        st.markdown('<div class="panel"><div class="eyebrow">02 / INGESTION</div><h3>Bring your own sources</h3><div class="small-muted">Upload CSV datasets, research papers, PDF reports, Word documents or plain-text news articles.</div></div>', unsafe_allow_html=True)
        if st.button("Open upload center →", key="go_upload"):
            st.session_state.active_page = "Upload Center"; st.rerun()
    if st.session_state.articles:
        st.markdown('<div class="section-title">Recent assessments</div>', unsafe_allow_html=True)
        recent = [{k:a.get(k,"") for k in ["title","classification","confidence","source"]} for a in st.session_state.articles[-5:][::-1]]
        st.dataframe(pd.DataFrame(recent), use_container_width=True, hide_index=True)

# ---------- Manual analysis ----------
elif st.session_state.active_page == "Analyze News":
    st.markdown('<div class="eyebrow">INTELLIGENCE / SINGLE ARTICLE</div><div class="section-title">Analyze a news story</div>', unsafe_allow_html=True)
    with st.form("single_analysis"):
        title = st.text_input("Headline", placeholder="Enter the article headline")
        body = st.text_area("Article content", height=230, placeholder="Paste the full news article or the relevant excerpt...")
        source = st.text_input("Publisher / source (optional)")
        author = st.text_input("Author (optional)")
        submitted = st.form_submit_button("Run AI assessment", use_container_width=True)
    if submitted:
        if not title.strip() or not body.strip():
            st.error("Please provide both a headline and article content.")
        else:
            with st.spinner("Evaluating language, claims and context..."):
                result = run_analysis(title, body, {"source":source,"author":author})
            item = {"title":title,"text":body,"source":source or "Not provided","author":author or "Not provided","classification":result.get("classification","Review Required"),"confidence":result.get("confidence","N/A"),"justification":result.get("justification",""),"summary":result.get("summary",""),"timestamp":datetime.now().isoformat(timespec="seconds")}
            st.session_state.articles.append(item)
            persist_if_possible(item)
            st.session_state.last_result = item
    if st.session_state.get("last_result"):
        r = st.session_state.last_result
        st.markdown('<div class="section-title">Assessment report</div>', unsafe_allow_html=True)
        x,y,z = st.columns(3)
        with x: metric_card("CLASSIFICATION", r["classification"].upper(), "AI-generated assessment")
        with y: metric_card("CONFIDENCE", str(r["confidence"]), "Model-reported confidence")
        with z: metric_card("SOURCE", r["source"], "User-provided metadata")
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**AI reasoning**")
        st.write(r["justification"])
        st.markdown("**Article summary**")
        st.write(r["summary"])
        st.caption("Important: this is an automated screening aid, not a definitive fact-check. Verify claims against primary sources.")
        st.markdown('</div>', unsafe_allow_html=True)

# ---------- Upload center ----------
elif st.session_state.active_page == "Upload Center":
    st.markdown('<div class="eyebrow">INGESTION / MULTI-FORMAT</div><div class="section-title">Upload news and research material</div>', unsafe_allow_html=True)
    st.markdown('<div class="small-muted">Supported: CSV, TSV, JSON, TXT, PDF, DOCX, MD and HTML. For CSV files, the app detects common headline and article-text columns.</div>', unsafe_allow_html=True)
    uploads = st.file_uploader("Drop files here or browse", type=SUPPORTED_TYPES, accept_multiple_files=True)
    if uploads:
        st.write(f"**{len(uploads)} file(s) ready**")
        if st.button("Extract and assess uploaded content", type="primary", use_container_width=True):
            collected = []
            errors = []
            with st.spinner("Extracting documents and running AI assessments..."):
                for uploaded in uploads:
                    try:
                        extracted = extract_news(uploaded)
                        if uploaded.name.lower().endswith((".csv",".tsv",".json")):
                            items = dataframe_to_articles(extracted, uploaded.name)
                        else:
                            items = extracted
                        for entry in items:
                            if not entry.get("text","").strip():
                                continue
                            result = run_analysis(entry.get("title","Untitled article"), entry["text"], {"source":entry.get("source",uploaded.name)})
                            entry.update(result)
                            entry["timestamp"] = datetime.now().isoformat(timespec="seconds")
                            entry.setdefault("source", uploaded.name)
                            collected.append(entry)
                    except Exception as exc:
                        errors.append(f"{uploaded.name}: {exc}")
            st.session_state.articles.extend(collected)
            for entry in collected:
                persist_if_possible(entry)
            st.success(f"Processed {len(collected)} article/document item(s).")
            if errors:
                for err in errors: st.warning(err)
            if collected:
                st.dataframe(pd.DataFrame([{k:a.get(k,"") for k in ["title","source","classification","confidence"]} for a in collected]), use_container_width=True, hide_index=True)
    st.markdown('<div class="panel"><b>CSV format suggestion</b><p class="small-muted">Use columns such as <code>title</code>, <code>text</code> (or <code>content</code> / <code>article</code>), <code>source</code>, <code>author</code>, and optionally <code>label</code>. One row is treated as one news item.</p></div>', unsafe_allow_html=True)

# ---------- Intelligence ----------
elif st.session_state.active_page == "Intelligence":
    st.markdown('<div class="eyebrow">INSIGHTS / SESSION DATA</div><div class="section-title">News intelligence</div>', unsafe_allow_html=True)
    records = st.session_state.articles
    if not records:
        st.info("No assessments yet. Analyze an article or upload a dataset to populate this dashboard.")
    else:
        df = pd.DataFrame(records)
        left,right = st.columns([1,1])
        with left:
            st.markdown("**Classification distribution**")
            counts = df["classification"].fillna("Unknown").value_counts()
            st.bar_chart(counts)
        with right:
            st.markdown("**Assessments by source**")
            sources = df["source"].fillna("Unknown").value_counts().head(10)
            st.bar_chart(sources)
        st.markdown('<div class="section-title">Assessment ledger</div>', unsafe_allow_html=True)
        display_cols = [c for c in ["title","source","classification","confidence","timestamp"] if c in df.columns]
        st.dataframe(df[display_cols], use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download assessment ledger (CSV)", csv, "truthlens_assessments.csv", "text/csv")
        if st.button("Clear current session history"):
            st.session_state.articles = []
            st.session_state.pop("last_result", None)
            st.rerun()

# ---------- About / system ----------
elif st.session_state.active_page == "About":
    st.markdown('<div class="eyebrow">PLATFORM / ARCHITECTURE</div><div class="section-title">About TRUTHLENS</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="panel">
    <h3>Built for evidence-led news screening</h3>
    <p class="small-muted">TRUTHLENS combines large-language-model analysis with graph-based context. It is designed to help users prioritize stories for further verification, not to replace editorial judgment or independent fact-checking.</p>
    <ul class="small-muted">
      <li><b>Groq AI:</b> generates a structured assessment, confidence estimate, reasoning and summary.</li>
      <li><b>Neo4j:</b> stores article records and links them to publishers, authors and locations when supplied.</li>
      <li><b>Document ingestion:</b> extracts content from common tabular and document formats.</li>
      <li><b>Streamlit:</b> powers the interactive analytics workspace.</li>
    </ul></div>
    """, unsafe_allow_html=True)
    st.markdown("**Connection status**")
    st.write("Groq:", "Configured" if analyzer else "API key missing")
    st.write("Neo4j:", "Connected" if driver else "Not configured / unavailable")
    st.caption("A missing Neo4j connection does not prevent local article analysis. Configure credentials to enable graph persistence.")

st.markdown('<div class="fixed-footer">Designed and Developed by <b>Mohamed Riyaz S.</b></div>', unsafe_allow_html=True)
