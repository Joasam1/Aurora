"""Variable Extractor – identifies dependent, independent, and control variables."""
from __future__ import annotations

import re
from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class VariableExtractor(BaseAgent):
    """Extract variables from research paper texts."""

    def get_name(self) -> str:
        return "variable_extractor"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Extract variables from papers in *task*.

        Expected keys:
            * ``"papers"`` – list of paper dicts.
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        all_variables: Dict[str, List[str]] = {
            "dependent": [],
            "independent": [],
            "control": [],
            "mediating": [],
            "moderating": [],
        }

        for paper in papers:
            text = paper.get("text", paper.get("abstract", ""))
            extracted = self._extract(text)
            for var_type, vars_list in extracted.items():
                all_variables[var_type].extend(vars_list)

        # Deduplicate
        for var_type in all_variables:
            all_variables[var_type] = list(dict.fromkeys(all_variables[var_type]))

        result = self.format_output(content=all_variables)
        self.log_result(result)
        return result

    def _extract(self, text: str) -> Dict[str, List[str]]:
        variables: Dict[str, List[str]] = {
            "dependent": [],
            "independent": [],
            "control": [],
            "mediating": [],
            "moderating": [],
        }

        patterns = {
            "dependent": [
                r"dependent variable[s]?\s+(?:is|are|was|were|:)?\s*([A-Za-z\s]+?)(?:[,.]|and)",
                r"outcome[s]? (?:variable[s]? )?(?:is|are|was|were|:)?\s*([A-Za-z\s]+?)(?:[,.])",
                r"we measure[d]?\s+([A-Za-z\s]+?)\s+as",
            ],
            "independent": [
                r"independent variable[s]?\s+(?:is|are|:)?\s*([A-Za-z\s]+?)(?:[,.])",
                r"predictor[s]?\s+(?:variable[s]? )?(?:is|are|:)?\s*([A-Za-z\s]+?)(?:[,.])",
                r"(?:we|the study) (?:examine|investigate|test)\s+(?:the (?:effect|impact|role) of )?([A-Za-z\s]+?)\s+on",
            ],
            "control": [
                r"control(?:ling)? for\s+([A-Za-z\s,]+?)(?:[.]|\band\b|$)",
                r"control variable[s]?\s+(?:include[s]?|are)\s+([A-Za-z\s,]+?)(?:[.])",
            ],
        }

        for var_type, pats in patterns.items():
            for pat in pats:
                matches = re.findall(pat, text, re.IGNORECASE)
                for match in matches:
                    cleaned = match.strip().rstrip(",. ")
                    if cleaned and len(cleaned) < 60:
                        variables[var_type].append(cleaned)

        return variables
