# Aurora Architecture

## Overview

Aurora is an AI-powered academic research assistant built around a modular agent-pipeline architecture. It supports three operational modes that progressively expand data source access.

```
┌─────────────────────────────────────────────────────┐
│                   Streamlit UI (app/)               │
│  dashboard.py  │  ui.py  │  mode_selector.py        │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              AuroraEngine (core/)                   │
│  aurora_engine.py → agent_orchestrator.py           │
│  task_manager.py  → llm_router.py                   │
└──┬──────────────────┬──────────────────┬────────────┘
   │                  │                  │
   ▼                  ▼                  ▼
Agents (agents/)  Retrieval (retrieval/) Pipelines
                  corpus/web/hybrid      lit_review
                                         hypothesis
```

## Operational Modes

| Mode | Sources | Agents | Use Case |
|------|---------|--------|----------|
| **Core** | Uploaded PDFs + LLM | 8 core agents | Quick analysis, offline use |
| **Local** | Core + Web Search | 13 agents | Extended research, no API keys |
| **Nexus** | All sources + APIs | 24 agents | Full academic research |

## Agent Categories

### Core Agents
- **PaperAnalyzer** – Extracts structured info from PDF text
- **KnowledgeSynthesizer** – Integrates findings across papers
- **LiteratureWriter** – Drafts structured review sections
- **CitationAgent** – Formats references (APA/MLA/Chicago/Harvard/IEEE)

### Research Agents
- **ResearchPlanner** – Creates research plans and RQs
- **LiteratureDiscovery** – Searches Semantic Scholar / Crossref
- **PaperCollector** – Downloads PDFs via Unpaywall

### Intelligence Agents
- **GapDetector** – Identifies research gaps
- **HypothesisGenerator** – Produces testable hypotheses
- **ConceptMapper** – Builds concept maps from texts
- **VariableExtractor** – Identifies research variables
- **TrendDetector** – Detects temporal publication trends

### Methodology Agents
- **MethodologyAdvisor** – Recommends research designs
- **ModelAdvisor** – Suggests statistical/ML models
- **DatasetBuilder** – Assembles datasets from APIs
- **GraphBuilder** – Constructs citation/concept networks

### Advanced Agents (Nexus only)
- **PolicyAnalyzer** – Derives policy implications
- **PeerReviewSimulator** – Simulates expert review

### Knowledge Agents (Nexus only)
- **OntologyBuilder** – Constructs domain ontologies
- **ReasoningEngine** – Applies structured reasoning
- **KnowledgeGraphAgent** – Maintains a persistent knowledge graph

## Data Flow

```
Query → ResearchPlanner → LiteratureDiscovery → PaperCollector
     → PaperAnalyzer → KnowledgeSynthesizer → GapDetector
     → HypothesisGenerator → LiteratureWriter → CitationAgent
     → Output (literature_reviews/, hypotheses/, datasets/)
```

## Memory Architecture

```
aurora/memory/
├── vector_store/   ← FAISS index for semantic search
├── embeddings/     ← Cached embedding vectors
├── long_term/      ← Persistent knowledge (JSON)
├── short_term/     ← Session context
├── cache/          ← TTL-based API response cache
└── knowledge_graph.json  ← Entity relationship graph
```
