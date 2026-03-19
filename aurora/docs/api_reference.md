# Aurora API Reference

## Core Classes

### `AuroraEngine`

```python
from aurora.core.aurora_engine import AuroraEngine

engine = AuroraEngine()
engine.initialize(mode="core")  # or "local", "nexus"
result = engine.run_task({"type": "literature_review", "query": "..."})
status = engine.get_status()
```

| Method | Parameters | Returns |
|--------|-----------|---------|
| `initialize(mode)` | `mode: str` | `None` |
| `run_task(task)` | `task: dict` | `dict` |
| `run_workflow(workflow, context)` | `workflow: list, context: dict` | `dict` |
| `get_status()` | — | `dict` |

---

### `AgentOrchestrator`

```python
from aurora.core.agent_orchestrator import AgentOrchestrator
from aurora.agents.core.paper_analyzer import PaperAnalyzer

orch = AgentOrchestrator()
orch.register_agent(PaperAnalyzer())
result = orch.execute_workflow(["paper_analyzer"], context={"query": "...", "papers": []})
```

---

### `TaskManager`

```python
from aurora.core.task_manager import TaskManager, Priority

tm = TaskManager()
task_id = tm.add_task({"type": "literature_review", "priority": Priority.HIGH, "query": "..."})
task = tm.get_next_task()
tm.mark_complete(task_id, result={...})
```

---

### `PDFParser`

```python
from aurora.utils.pdf_parser import PDFParser

parser = PDFParser()
parsed = parser.parse("path/to/paper.pdf")
# returns: {"text": str, "metadata": dict, "pages": int, "word_count": int}

text = parser.extract_text("path/to/paper.pdf")
meta = parser.extract_metadata("path/to/paper.pdf")
chunks = parser.chunk_text(text, chunk_size=512, overlap=64)
```

---

### `TextCleaner`

```python
from aurora.utils.text_cleaner import TextCleaner

cleaner = TextCleaner()
clean = cleaner.clean("<p>Hello  \\textbf{world}</p>")
truncated = cleaner.truncate(text, max_words=200)
```

---

### Pipelines

```python
from aurora.pipelines.literature_review_pipeline import LiteratureReviewPipeline
from aurora.pipelines.hypothesis_pipeline import HypothesisPipeline

# Literature review
pipeline = LiteratureReviewPipeline(mode="core")
result = pipeline.run(query="impact of AI on education", papers=[], style="apa", depth="standard")

# Hypotheses
hp = HypothesisPipeline(mode="core")
result = hp.run(query="determinants of poverty", n_hypotheses=5)
hypotheses = hp.get_hypotheses(result)
```

---

## Agent Task Schemas

### `paper_analyzer`

```json
{
  "papers": [{"title": "...", "text": "...", "authors": [], "year": 2023}],
  "query": "optional context"
}
```

### `hypothesis_generator`

```json
{
  "query": "research topic",
  "gap_detector_result": {...},
  "n_hypotheses": 5
}
```

### `citation_agent`

```json
{
  "papers": [{"title": "...", "authors": [], "year": 2023, "doi": "..."}],
  "style": "apa"
}
```

---

## API Clients

### `SemanticScholarClient`

```python
from aurora.api_clients.semantic_scholar import SemanticScholarClient

client = SemanticScholarClient()
papers = client.search_papers("machine learning healthcare", limit=20)
paper = client.get_paper("DOI:10.1234/test")
citations = client.get_citations(paper_id)
```

### `WorldBankClient`

```python
from aurora.api_clients.worldbank_api import WorldBankClient

wb = WorldBankClient()
data = wb.get_indicator("NY.GDP.MKTP.CD", country="US", date_range="2010:2023")
indicators = wb.search_indicators("poverty headcount")
```
