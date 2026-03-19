"""Model Advisor – recommends statistical or ML models for a research task."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class ModelAdvisor(BaseAgent):
    """Suggest suitable statistical or machine-learning models."""

    def get_name(self) -> str:
        return "model_advisor"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Recommend models.

        Expected keys:
            * ``"query"``          – research topic.
            * ``"variables"``      – variable types (from VariableExtractor).
            * ``"data_type"``      – ``"tabular"``, ``"text"``, ``"network"``, etc.
            * ``"outcome_type"``   – ``"continuous"``, ``"binary"``, ``"categorical"``, ``"count"``.
        """
        query: str = task.get("query", "")
        data_type: str = task.get("data_type", "tabular")
        outcome_type: str = task.get("outcome_type", "continuous")

        recommendations = self._recommend_models(query, data_type, outcome_type)
        result = self.format_output(content=recommendations)
        self.log_result(result)
        return result

    def _recommend_models(
        self, query: str, data_type: str, outcome_type: str
    ) -> Dict[str, Any]:
        primary: List[Dict[str, str]] = []
        secondary: List[Dict[str, str]] = []

        if data_type == "tabular":
            if outcome_type == "continuous":
                primary = [
                    {"model": "OLS Regression", "rationale": "Baseline linear model; interpretable coefficients."},
                    {"model": "Ridge / Lasso Regression", "rationale": "Regularised linear models for high-dimensional data."},
                    {"model": "Random Forest Regression", "rationale": "Non-parametric ensemble; handles non-linearity."},
                ]
                secondary = [
                    {"model": "Gradient Boosting (XGBoost/LightGBM)", "rationale": "State-of-the-art for tabular prediction."},
                    {"model": "Structural Equation Model (SEM)", "rationale": "Test complex latent variable relationships."},
                ]
            elif outcome_type == "binary":
                primary = [
                    {"model": "Logistic Regression", "rationale": "Probabilistic binary classifier; highly interpretable."},
                    {"model": "Random Forest Classifier", "rationale": "Handles class imbalance well."},
                ]
                secondary = [
                    {"model": "Support Vector Machine (SVM)", "rationale": "Effective for high-dimensional binary classification."},
                ]
            elif outcome_type == "count":
                primary = [
                    {"model": "Poisson Regression", "rationale": "Standard model for count outcomes."},
                    {"model": "Negative Binomial Regression", "rationale": "Handles overdispersion in count data."},
                ]

        elif data_type == "text":
            primary = [
                {"model": "Sentence-BERT Embeddings + Cosine Similarity", "rationale": "Semantic similarity for text retrieval."},
                {"model": "Fine-tuned BERT (classification)", "rationale": "State-of-the-art text classification."},
            ]
            secondary = [
                {"model": "GPT-4o with few-shot prompting", "rationale": "Zero/few-shot NLP tasks without fine-tuning."},
            ]

        elif data_type == "network":
            primary = [
                {"model": "Graph Neural Network (GNN)", "rationale": "Learns from graph structure."},
                {"model": "Node2Vec embeddings", "rationale": "Unsupervised graph representation learning."},
            ]

        return {
            "query": query,
            "data_type": data_type,
            "outcome_type": outcome_type,
            "primary_recommendations": primary,
            "secondary_recommendations": secondary,
            "evaluation_metrics": self._metrics(outcome_type),
        }

    def _metrics(self, outcome_type: str) -> List[str]:
        if outcome_type == "continuous":
            return ["RMSE", "MAE", "R²", "Adjusted R²"]
        if outcome_type == "binary":
            return ["AUC-ROC", "Precision", "Recall", "F1-score", "Accuracy"]
        if outcome_type == "categorical":
            return ["Macro-F1", "Micro-F1", "Cohen's Kappa"]
        if outcome_type == "count":
            return ["MAE", "RMSE", "Log-likelihood"]
        return ["Task-specific metric"]
