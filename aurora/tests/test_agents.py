"""Tests for Aurora agents."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from aurora.agents.base_agent import BaseAgent
from aurora.agents.core.paper_analyzer import PaperAnalyzer
from aurora.agents.core.knowledge_synthesizer import KnowledgeSynthesizer
from aurora.agents.core.literature_writer import LiteratureWriter
from aurora.agents.core.citation_agent import CitationAgent
from aurora.agents.intelligence.gap_detector import GapDetector
from aurora.agents.intelligence.hypothesis_generator import HypothesisGenerator
from aurora.agents.intelligence.concept_mapper import ConceptMapper


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_paper():
    return {
        "title": "Effects of Social Media on Academic Performance",
        "authors": ["Alice Smith", "Bob Jones"],
        "year": 2022,
        "abstract": "This study examines the impact of social media on student performance.",
        "text": (
            "Abstract: This study examines the impact of social media on student performance. "
            "We investigate the relationship between social media usage and academic outcomes. "
            "Methodology: We use a longitudinal survey design with 500 participants. "
            "We find that excessive social media use negatively affects GPA. "
            "Results show a significant negative correlation. "
            "Limitations include the self-reported nature of the data."
        ),
        "doi": "10.1234/test.2022",
        "journal": "Journal of Educational Research",
    }


@pytest.fixture
def sample_synthesis():
    return {
        "result": {
            "topic": "social media and academic performance",
            "summary": "Multiple studies converge on key findings.",
            "common_findings": [
                "We find that social media reduces study time.",
                "Results show distraction as a mediating variable.",
            ],
            "methodological_approaches": ["longitudinal surveys", "regression analysis"],
            "dominant_themes": ["distraction", "academic", "performance", "social", "media"],
            "consensus_level": "moderate_consensus",
            "source_count": 3,
        }
    }


# ── BaseAgent ─────────────────────────────────────────────────────────────────

class ConcreteAgent(BaseAgent):
    def get_name(self):
        return "test_agent"

    def run(self, task):
        return self.format_output("test_result")


def test_base_agent_format_output():
    agent = ConcreteAgent()
    result = agent.format_output("hello", status="success")
    assert result["agent"] == "test_agent"
    assert result["status"] == "success"
    assert result["result"] == "hello"
    assert "timestamp" in result


def test_base_agent_log_result():
    agent = ConcreteAgent()
    result = {"status": "success", "result": "ok"}
    agent.log_result(result)
    assert len(agent.get_history()) == 1


def test_base_agent_validate_task():
    agent = ConcreteAgent()
    with pytest.raises(ValueError, match="required keys"):
        agent.validate_task({}, ["query"])


def test_base_agent_reset():
    agent = ConcreteAgent()
    agent.log_result({"status": "success"})
    agent.reset()
    assert agent.get_history() == []


# ── PaperAnalyzer ─────────────────────────────────────────────────────────────

def test_paper_analyzer_name():
    assert PaperAnalyzer().get_name() == "paper_analyzer"


def test_paper_analyzer_run(sample_paper):
    agent = PaperAnalyzer()
    result = agent.run({"papers": [sample_paper]})
    assert result["status"] == "success"
    inner = result["result"]
    assert "analyses" in inner
    assert len(inner["analyses"]) == 1
    analysis = inner["analyses"][0]
    assert analysis["title"] == sample_paper["title"]


def test_paper_analyzer_empty():
    agent = PaperAnalyzer()
    result = agent.run({})
    assert result["result"]["count"] == 0


def test_paper_analyzer_text_input():
    agent = PaperAnalyzer()
    result = agent.run({"text": "This study examines X. We find Y.", "title": "Test Paper"})
    assert result["result"]["count"] == 1


# ── KnowledgeSynthesizer ──────────────────────────────────────────────────────

def test_knowledge_synthesizer_name():
    assert KnowledgeSynthesizer().get_name() == "knowledge_synthesizer"


def test_knowledge_synthesizer_run(sample_paper):
    agent = KnowledgeSynthesizer()
    paper_result = {
        "result": {
            "analyses": [{"key_findings": ["We find a positive effect."], "methodology": "OLS regression"}]
        }
    }
    task = {"query": "social media", "paper_analyzer_result": paper_result}
    result = agent.run(task)
    assert result["status"] == "success"
    assert "topic" in result["result"]


# ── LiteratureWriter ──────────────────────────────────────────────────────────

def test_literature_writer_name():
    assert LiteratureWriter().get_name() == "literature_writer"


def test_literature_writer_run(sample_synthesis):
    agent = LiteratureWriter()
    task = {"query": "social media", "knowledge_synthesizer_result": sample_synthesis}
    result = agent.run(task)
    assert result["status"] == "success"
    review = result["result"]
    assert "introduction" in review
    assert "full_text" in review


# ── CitationAgent ─────────────────────────────────────────────────────────────

def test_citation_agent_name():
    assert CitationAgent().get_name() == "citation_agent"


@pytest.mark.parametrize("style", ["apa", "mla", "chicago"])
def test_citation_agent_styles(sample_paper, style):
    agent = CitationAgent()
    result = agent.run({"papers": [sample_paper], "style": style})
    assert result["status"] == "success"
    citations = result["result"]["citations"]
    assert len(citations) == 1
    assert sample_paper["title"] in citations[0] or sample_paper["authors"][0].split()[-1] in citations[0]


# ── GapDetector ───────────────────────────────────────────────────────────────

def test_gap_detector_name():
    assert GapDetector().get_name() == "gap_detector"


def test_gap_detector_run(sample_synthesis):
    agent = GapDetector()
    result = agent.run({"query": "social media", "knowledge_synthesizer_result": sample_synthesis})
    assert result["status"] == "success"
    gaps = result["result"]
    assert "conceptual_gaps" in gaps
    assert "methodological_gaps" in gaps
    assert "priority_gaps" in gaps


# ── HypothesisGenerator ───────────────────────────────────────────────────────

def test_hypothesis_generator_name():
    assert HypothesisGenerator().get_name() == "hypothesis_generator"


def test_hypothesis_generator_run():
    agent = HypothesisGenerator()
    gap_result = {
        "result": {
            "topic": "social media",
            "priority_gaps": ["Limited longitudinal studies."],
            "conceptual_gaps": ["Insufficient theory."],
        }
    }
    result = agent.run({"query": "social media", "gap_detector_result": gap_result, "n_hypotheses": 3})
    assert result["status"] == "success"
    hypotheses = result["result"]["hypotheses"]
    assert len(hypotheses) <= 3
    assert all("statement" in h for h in hypotheses)


# ── ConceptMapper ─────────────────────────────────────────────────────────────

def test_concept_mapper_name():
    assert ConceptMapper().get_name() == "concept_mapper"


def test_concept_mapper_run(sample_paper):
    agent = ConceptMapper()
    result = agent.run({"papers": [sample_paper], "query": "social media"})
    assert result["status"] == "success"
    assert "nodes" in result["result"]
    assert "edges" in result["result"]
