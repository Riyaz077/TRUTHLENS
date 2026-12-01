::: {align="center"}
# TRUTHLENS

### AI-Powered Fake News Detection & News Intelligence

**See beyond the headline. Evaluate the evidence.**

A modern news credibility analysis platform powered by **Groq AI**,
**Natural Language Processing**, and **Neo4j**.

[Overview](#overview) · [Features](#platform-capabilities) ·
[Architecture](#application-architecture) · [Installation](#quick-start)
· [Configuration](#configuration) · [Usage](#using-truthlens)
:::

------------------------------------------------------------------------

## ◈ Overview

**TRUTHLENS** is an AI-powered platform designed to help users assess
the credibility of news content and identify signals of potentially
misleading information.

Analyze an individual article or import a collection of news documents.
TRUTHLENS processes the content, generates an AI-assisted assessment,
and presents the result through an interactive intelligence dashboard.
When Neo4j is configured, article and source relationships can also be
stored in a graph database.

> **Important:** TRUTHLENS provides AI-assisted assessments, not
> definitive proof that a claim is true or false. Always verify
> important information against reliable, independent sources.

## ✦ Platform Capabilities

  -----------------------------------------------------------------------
  Capability                          Description
  ----------------------------------- -----------------------------------
  **Article Analysis**                Submit a news article and receive
                                      an AI-generated credibility
                                      assessment.

  **Explainable Results**             Review the classification,
                                      confidence estimate, summary, and
                                      reasoning returned by the analysis
                                      workflow.

  **Multi-format Uploads**            Import content from CSV, TSV, JSON,
                                      TXT, PDF, DOCX, Markdown, and HTML
                                      files.

  **Intelligence Dashboard**          Explore session-level analysis
                                      metrics and classification
                                      insights.

  **Source & Author Context**         Organize article, source, and
                                      author relationships in Neo4j when
                                      configured.

  **Data Export**                     Export available analysis results
                                      from the dashboard.

  **Modern Interface**                Navigate a polished Streamlit
                                      experience with dedicated
                                      workspaces.
  -----------------------------------------------------------------------

## ◈ Platform Experience

TRUTHLENS is organized into focused workspaces:

-   **Overview** --- High-level view of the platform and analysis
    activity.
-   **Analyze News** --- Submit an individual article for AI-assisted
    assessment.
-   **Upload Center** --- Import supported files for batch ingestion.
-   **Intelligence** --- Review available analytics and analysis
    insights.
-   **About** --- Learn about the platform and its technology.

## ◈ Technology Stack

  -----------------------------------------------------------------------
  Layer                   Technology              Role
  ----------------------- ----------------------- -----------------------
  User interface          **Streamlit**           Interactive web
                                                  application and
                                                  dashboard

  AI analysis             **Groq API**            AI-assisted article
                                                  assessment and
                                                  structured outputs

  Application logic       **Python**              Content preparation and
                                                  processing

  Graph database          **Neo4j**               Storage of article,
                                                  source, and author
                                                  relationships

  Document ingestion      **Pandas** and document Multi-format content
                          readers                 extraction

  Data handling           **Pandas**              Tabular ingestion and
                                                  analysis workflows
  -----------------------------------------------------------------------

## ◈ Application Architecture

``` text
                 ┌──────────────────────────┐
                 │       TRUTHLENS UI       │
                 │   Streamlit Dashboard   │
                 └────────────┬─────────────┘
                              │
              ┌───────────────┴────────────────┐
              │                                │
     ┌────────▼────────┐              ┌────────▼────────┐
     │  Article Input  │              │  Upload Center  │
     │  Single Article │              │  Multiple Files │
     └────────┬────────┘              └────────┬────────┘
              └───────────────┬────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │  Content Pipeline │
                    │  Parsing & Cleanup│
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │    Groq Analyzer  │
                    │  AI Assessment    │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │ Results & Insights│
                    │ Dashboard / Export│
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │   Neo4j (Optional)│
                    │ Graph Persistence│
                    └───────────────────┘
```

## ◈ Project Structure

``` text
TRUTHLENS/
│
├── app.py                         # Main Streamlit application
├── groq_analyzer.py                # Groq-powered article assessment
├── neo4j_utils.py                  # Neo4j connection and graph operations
├── ingestion.py                    # Multi-format document ingestion
├── requirements.txt                # Python dependencies
├── README.md                        # Project documentation
│
├── assets/
│   ├── favicon.png                  # Application favicon
│   └── favicon.svg                  # Vector favicon
│
└── .streamlit/
    └── secrets.toml.example         # Example secrets configuration
```

## ◈ Quick Start

### 1. Prerequisites

-   Python **3.10 or later**
-   `pip` (Python package installer)
-   A Groq API key
-   Neo4j credentials if graph persistence is required

### 2. Open the project

Extract the project ZIP or clone the repository, then open the project
directory:

``` bash
cd TRUTHLENS
```

### 3. Create a virtual environment

**Windows (PowerShell)**

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this for the current terminal
session and activate again:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

``` bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure credentials

Create a Streamlit secrets file at:

``` text
.streamlit/secrets.toml
```

Add your Groq API key:

``` toml
GROQ_API_KEY = "your_groq_api_key"
```

If you are using Neo4j, add the connection URI, username, and password
using the exact key names shown in `.streamlit/secrets.toml.example`.

**Keep credentials private.** Never commit `.streamlit/secrets.toml`,
API keys, passwords, or database credentials to a public repository.

### 6. Launch TRUTHLENS

``` bash
streamlit run app.py
```

Streamlit will print a local URL in the terminal. Open that address in
your browser.

## ◈ Configuration

### Groq AI

Groq powers the AI-assisted article assessment workflow.

1.  Create or access your Groq account.
2.  Generate an API key.
3.  Add the key to `.streamlit/secrets.toml`.
4.  Restart the Streamlit application.

Without a valid API key, AI-powered analysis may not be available.

### Neo4j (Optional)

Neo4j provides graph persistence for article, source, and author
relationships.

1.  Start or create a Neo4j database.
2.  Add the connection URI, username, and password using the
    configuration keys shown in `.streamlit/secrets.toml.example`.
3.  Restart the application and verify the connection.

The application can be used for local analysis without Neo4j; graph
persistence requires a working Neo4j configuration.

## ◈ Supported Upload Formats

  Format       Extension         Typical use
  ------------ ----------------- -----------------------------
  CSV          `.csv`            Structured article datasets
  TSV          `.tsv`            Tab-separated news records
  JSON         `.json`           Structured news data
  Plain text   `.txt`            Article text
  PDF          `.pdf`            News reports and documents
  Word         `.docx`           Editable article documents
  Markdown     `.md`             Markdown-formatted content
  HTML         `.html`, `.htm`   Saved web article content

**PDF note:** Text-based PDFs are supported. Scanned or image-only PDFs
may require OCR before their contents can be extracted accurately.

For structured files, use column names that clearly identify article
content and any available title, source, or author fields. The exact
fields recognized depend on the ingestion logic in the project.

## ◈ Using TRUTHLENS

1.  Launch the application.
2.  Open **Analyze News** to assess a single article, or **Upload
    Center** to import supported files.
3.  Provide the article content or select a file.
4.  Run the analysis workflow.
5.  Review the generated classification, confidence estimate, summary,
    and explanation.
6.  Explore available insights in **Intelligence** and export results
    where supported.

## ◈ Responsible Use & Limitations

TRUTHLENS is intended as a decision-support and research tool.
AI-generated classifications can be incomplete, biased, or incorrect.

-   A confidence estimate is not a guarantee of factual accuracy.
-   The system does not replace independent fact-checking or editorial
    judgment.
-   Results depend on the quality, completeness, and context of the
    supplied content.
-   A credible-looking source does not automatically make every claim
    accurate.
-   A suspicious classification does not, by itself, establish
    deliberate misinformation.
-   Avoid submitting confidential, personal, or sensitive information
    unless you are authorized to do so.

Use multiple reputable sources and primary evidence before making
consequential decisions based on a news claim.

## ◈ Troubleshooting

  -----------------------------------------------------------------------
  Issue                               What to check
  ----------------------------------- -----------------------------------
  `python` is not recognized          Install Python, enable **Add Python
                                      to PATH**, and reopen PowerShell.

  `pip` is not recognized             Use `python -m pip` instead of
                                      `pip`.

  Virtual environment activation is   Use the PowerShell execution-policy
  blocked                             command shown in Quick Start.

  Groq analysis fails                 Check the API key, account access,
                                      network connection, and API
                                      availability.

  Neo4j connection fails              Verify the URI, credentials,
                                      database status, and network
                                      access.

  PDF text is missing                 Check whether the PDF contains
                                      selectable text; scanned PDFs may
                                      need OCR.

  A dependency is missing             Activate the virtual environment
                                      and reinstall `requirements.txt`.
  -----------------------------------------------------------------------

## ◈ Security

-   Store secrets in `.streamlit/secrets.toml` or an appropriate secret
    manager.
-   Keep local secrets files out of version control.
-   Do not expose API keys in screenshots, logs, source code, or public
    repositories.
-   Use appropriately secured database credentials and restrict database
    access.
-   Review uploaded content and handle it according to your
    institution's or organization's data policies.

## ◈ Roadmap

Potential future directions include:

-   Cross-source claim comparison and corroboration.
-   Evidence-linked explanations and traceable citations.
-   Expanded multilingual news analysis.
-   OCR support for scanned documents.
-   Advanced graph exploration and relationship visualization.
-   Persistent analysis history and user workspaces.
-   Evaluation dashboards with benchmark datasets and model performance
    metrics.

*Roadmap items describe possible enhancements and are not claims of
currently implemented functionality.*

## ◈ Acknowledgements

TRUTHLENS brings together modern AI services, graph technology, and
open-source Python tools to explore the challenge of news credibility
and misinformation analysis.

## ◈ Author

**Designed and Developed by Mohamed Riyaz S.**

------------------------------------------------------------------------

::: {align="center"}
**TRUTHLENS**\
*Look closer. Think critically. Read intelligently.*
:::
