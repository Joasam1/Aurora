"""Test fixtures and sample data for Aurora tests."""
from __future__ import annotations

from typing import Any, Dict, List


SAMPLE_PAPER_1: Dict[str, Any] = {
    "title": "The Impact of Climate Change on Agricultural Output",
    "authors": ["Jane Doe", "John Smith"],
    "year": 2021,
    "journal": "Environmental Economics Review",
    "volume": "15",
    "issue": "2",
    "pages": "112-134",
    "doi": "10.1234/eer.2021.002",
    "abstract": (
        "This study investigates the causal effect of rising temperatures on "
        "agricultural productivity in sub-Saharan Africa. Using a panel dataset "
        "covering 45 countries from 1990 to 2020, we apply a fixed-effects regression. "
        "We find that a 1°C increase in mean temperature reduces crop yields by 3.2%. "
        "Limitations include data quality in some countries."
    ),
    "text": (
        "Abstract: This study investigates the causal effect of rising temperatures. "
        "We find that a 1°C increase in mean temperature reduces crop yields by 3.2%. "
        "Methodology: We use panel data with fixed effects for 45 countries. "
        "Results show significant negative effects on maize and wheat yields. "
        "Limitations include data gaps in some low-income countries."
    ),
    "source": "test_fixture",
}

SAMPLE_PAPER_2: Dict[str, Any] = {
    "title": "Social Media Use and Academic Performance: A Meta-Analysis",
    "authors": ["Alice Brown", "Carlos Rivera", "Wei Zhang"],
    "year": 2023,
    "journal": "Computers & Education",
    "volume": "189",
    "issue": "1",
    "pages": "1-22",
    "doi": "10.5678/ce.2023.001",
    "abstract": (
        "We conduct a meta-analysis of 52 studies examining the association between "
        "social media usage and academic performance among university students. "
        "Results show a small but significant negative effect (r = –0.15). "
        "Moderator analysis reveals that passive consumption has stronger negative effects."
    ),
    "text": (
        "Abstract: We conduct a meta-analysis of 52 studies. "
        "We find a small negative effect on academic performance (r = –0.15). "
        "Methodology: Random-effects meta-analysis with 52 primary studies. "
        "Results show that passive scrolling mediates the effect. "
        "Limitations: Publication bias may inflate the observed effect size."
    ),
    "source": "test_fixture",
}

SAMPLE_PAPERS: List[Dict[str, Any]] = [SAMPLE_PAPER_1, SAMPLE_PAPER_2]

SAMPLE_SYNTHESIS: Dict[str, Any] = {
    "topic": "effects of social media",
    "summary": "Synthesis of 2 papers on effects of social media. Key themes: effects, academic, performance.",
    "common_findings": [
        "We find a negative correlation between usage and performance.",
        "Results show that passive consumption is particularly harmful.",
    ],
    "methodological_approaches": ["meta-analysis", "panel regression"],
    "dominant_themes": ["academic", "social", "performance", "effects", "usage"],
    "consensus_level": "moderate_consensus",
    "source_count": 2,
}

SAMPLE_GAPS: Dict[str, Any] = {
    "topic": "effects of social media",
    "conceptual_gaps": [
        "Limited theoretical frameworks in non-Western contexts.",
        "Insufficient longitudinal studies.",
    ],
    "methodological_gaps": [
        "Lack of causal identification strategies.",
        "Over-reliance on self-reported data.",
    ],
    "empirical_gaps": [
        "Under-represented populations.",
    ],
    "priority_gaps": [
        "Limited theoretical frameworks in non-Western contexts.",
        "Lack of causal identification strategies.",
    ],
    "consensus_level": "moderate_consensus",
    "gap_severity": "medium",
}
