# Aurora Setup Guide

## Prerequisites

- Python 3.10 or later
- pip
- (Optional) An OpenAI API key for cloud LLM access
- (Optional) Ollama for local LLM inference

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-org/Aurora.git
cd Aurora
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # for development
```

### 4. Configure environment variables

```bash
cp aurora/config/.env.example aurora/config/.env
# Edit .env and add your API keys
```

Required for cloud LLM:
```
OPENAI_API_KEY=sk-...
```

Optional for full Nexus mode:
```
SEMANTIC_SCHOLAR_API_KEY=...
CROSSREF_EMAIL=your@email.com
SERPAPI_KEY=...
```

### 5. Set up directories

```bash
python aurora/scripts/setup_directories.py
```

## Running the Application

### Launch the Streamlit UI

```bash
streamlit run aurora/app/main.py
```

The app will be available at http://localhost:8501.

## Running in Different Modes

Set the `AURORA_MODE` environment variable:

```bash
export AURORA_MODE=nexus   # or core, local
streamlit run aurora/app/main.py
```

Or select the mode directly in the sidebar of the UI.

## Uploading Papers

1. Select **Core** or **Local** mode
2. Use the PDF uploader in the sidebar
3. Enter your research question
4. Click **Research**

Aurora will index your PDFs and include them in the retrieval pipeline.

## Rebuilding the Vector Index

After adding new PDFs:

```bash
python aurora/scripts/rebuild_index.py --pdf-dir aurora/data/pdfs
```

## Running Tests

```bash
pytest aurora/tests/ -v
```

With coverage:

```bash
pytest aurora/tests/ --cov=aurora --cov-report=html
```

## Using a Local LLM (Ollama)

1. Install Ollama from https://ollama.ai
2. Pull a model: `ollama pull llama3`
3. Set in `.env`:
   ```
   LOCAL_LLM_BASE_URL=http://localhost:11434
   LOCAL_LLM_MODEL=llama3
   AURORA_MODE=core
   ```
4. Leave `OPENAI_API_KEY` empty — Aurora will auto-fall back to the local model.

## Clearing Caches

```bash
python aurora/scripts/clear_cache.py           # cache only
python aurora/scripts/clear_cache.py --outputs # cache + outputs
python aurora/scripts/clear_cache.py --dry-run # preview
```
