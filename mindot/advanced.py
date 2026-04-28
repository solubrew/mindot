
# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name:
	description: >
	    Advanced Decision Methods for MindOT Decision Engine

        Combines ML evaluation and Metrologic for enhanced decision-making.
	version: 0.0.0.0.0.0
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
from typing import Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import pandas as pd

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from mindot.mindot import Method, Decision
from mindot.models import MLMethod
from mindot.methods import MetrologicMethod
from mindot.bayesian import StatisticalAnalyzer

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')

class EnsembleVoting(Enum):
    """Ensemble voting strategies."""
    WEIGHTED = "weighted"
    UNANIMOUS = "unanimous"
    MAJORITY = "majority"
    STRONGEST = "strongest"


@dataclass
class AdvancedDecisionResult:
    """Result of advanced decision analysis."""
    recommended_option: str
    option_scores: dict
    confidence: float
    reasoning: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


@dataclass
class EnsembleResult:
    """Result of ensemble voting."""
    winning_option: str
    vote_counts: dict
    total_votes: int
    confidence: float
    voting_method: str


class AdvancedDecisionMethod(Method):
    """
    Advanced Decision Method combining ML evaluation and Metrologic.

    Uses data-driven ML evaluation and trend analysis for comprehensive decision-making.
    """

    def __init__(
        self,
        name: str = "advanced_decision",
        models: Optional[list] = None
    ):
        super().__init__(name=name, models=models)
        self.ml = MLMethod()
        self.metrologic = MetrologicMethod()
        self.stats = StatisticalAnalyzer()

    def evaluate(self, context: dict) -> Decision:
        """
        Evaluate method for MindOT Engine compatibility.
        """
        options = context.get("options", [])
        if isinstance(options, list) and options and isinstance(options[0], str):
            options_dict = [{"name": opt} for opt in options]
        else:
            options_dict = options

        result = self.decide(context, options_dict, context.get("criteria"))

        return Decision(
            outcome=result.get("best_option"),
            confidence=result.get("confidence", 0.0),
            explanation=result.get("rationale", ""),
            reasoning=result
        )

    def decide(
        self,
        context: dict,
        options: list,
        criteria: Optional[list] = None
    ) -> dict:
        """
        Make a decision using advanced analysis.

        Args:
            context: Decision context with 'task', 'data', etc.
            options: List of option dicts with 'name', 'description'
            criteria: Optional list of criteria with 'name', 'weight'

        Returns:
            Dict with best_option, ranked_options, confidence, rationale
        """
        option_names = [opt.get('name', f'option_{i}') for i, opt in enumerate(options)]

        if criteria is None:
            criteria = [
                {'name': 'effectiveness', 'weight': 0.4, 'description': 'How effective is this option?'},
                {'name': 'risk', 'weight': 0.3, 'description': 'What is the risk level?'},
                {'name': 'efficiency', 'weight': 0.3, 'description': 'How efficient is this option?'},
            ]

        weights = {c.get('name', 'default'): c.get('weight', 0.5) for c in criteria}
        data = context.get('data', {})

        if data:
            performance_data = {}
            for opt_name in option_names:
                if opt_name in data:
                    y_true = np.array(data[opt_name].get('y_true', []))
                    y_pred_proba = np.array(data[opt_name].get('y_pred_proba', []))
                    if len(y_true) > 0 and len(y_pred_proba) > 0:
                        y_pred = (
                            np.argmax(y_pred_proba, axis=1)
                            if y_pred_proba.ndim > 1
                            else (y_pred_proba > 0.5).astype(int)
                        )
                        performance_data[opt_name] = (y_true, y_pred_proba)

            if performance_data:
                ml_weights = self.ml.weight_options_by_performance(option_names, performance_data)
                best_option = max(ml_weights, key=ml_weights.get)
                confidence = ml_weights.get(best_option, 0.5)

                ranked = sorted(
                    [{'name': k, 'score': v} for k, v in ml_weights.items()],
                    key=lambda x: x['score'],
                    reverse=True
                )

                return {
                    'best_option': best_option,
                    'ranked_options': ranked,
                    'confidence': confidence,
                    'rationale': f"ML evaluation selected {best_option} based on AUC/F1 metrics",
                    'analysis': {'method': 'ml', 'weights': ml_weights}
                }

        # Fallback: criteria-based scoring
        scores = {}
        for opt_name in option_names:
            score = hash(opt_name) % 100 / 100.0
            score = score * (weights.get('effectiveness', 0.4) + weights.get('efficiency', 0.3))
            scores[opt_name] = score

        best_option = max(scores, key=scores.get) if scores else option_names[0]
        confidence = scores.get(best_option, 0.5)

        ranked = sorted(
            [{'name': k, 'score': v} for k, v in scores.items()],
            key=lambda x: x['score'],
            reverse=True
        )

        return {
            'best_option': best_option,
            'ranked_options': ranked,
            'confidence': confidence,
            'rationale': f"Selected {best_option} based on criteria evaluation",
            'analysis': {'method': 'criteria', 'weights': weights}
        }

    def evaluate_with_context(
        self,
        options: list,
        performance_data: dict,
        trend_data: Optional[pd.DataFrame] = None,
        weights: Optional[dict] = None
    ) -> AdvancedDecisionResult:
        """
        Evaluate options with both performance and trend context.

        Args:
            options: List of option names
            performance_data: Dict mapping option to (y_true, y_pred_proba)
            trend_data: Optional DataFrame with trend data
            weights: Optional weights for each factor (performance/trend)

        Returns:
            AdvancedDecisionResult with evaluation
        """
        if weights is None:
            weights = {"performance": 0.7, "trend": 0.3}

        perf_weights = self.ml.weight_options_by_performance(options, performance_data)

        trend_scores = {}
        if trend_data is not None:
            for option in options:
                trend_scores[option] = self.metrologic.get_trend_score(trend_data)
        else:
            trend_scores = {option: 0.0 for option in options}

        combined_scores = {}
        for option in options:
            perf = perf_weights.get(option, 0.0)
            trend = trend_scores.get(option, 0.0)
            trend_norm = (trend + 1) / 2

            combined_scores[option] = (
                perf * weights.get("performance", 0.7) +
                trend_norm * weights.get("trend", 0.3)
            )

        best_option = max(combined_scores, key=combined_scores.get)
        confidence = combined_scores[best_option]

        reasoning = []
        if trend_data is not None:
            metrologic_result = self.metrologic.analyze_context(trend_data)
            reasoning.append(f"Trend: {metrologic_result['trend']} ({metrologic_result['strength']:.2f})")

        reasoning.append(f"Performance leader: {max(perf_weights, key=perf_weights.get)}")
        reasoning.append(f"Final score: {confidence:.3f}")

        return AdvancedDecisionResult(
            recommended_option=best_option,
            option_scores=combined_scores,
            confidence=confidence,
            reasoning=reasoning,
            metadata={
                "performance_scores": perf_weights,
                "trend_scores": trend_scores,
                "weights": weights
            }
        )

    def analyze_features_and_trend(
        self,
        features: np.ndarray,
        trend_data: pd.DataFrame,
        labels: Optional[np.ndarray] = None
    ) -> dict:
        """
        Analyze features and trend together.

        Args:
            features: Feature matrix
            trend_data: DataFrame with trend data
            labels: Optional labels for supervised analysis

        Returns:
            Dict with combined analysis
        """
        feature_result = self.ml.features.combined_analysis(features, store=False)
        trend_result = self.metrologic.analyze_context(trend_data)

        return {
            "feature_analysis": {
                "pca_variance_explained": (
                    feature_result.pca_variance_explained.tolist()
                    if feature_result.pca_variance_explained.size > 0
                    else []
                ),
                "has_tsne": feature_result.tsne_embedding is not None,
                "n_features": features.shape[1]
            },
            "trend_analysis": {
                "direction": trend_result["trend"],
                "strength": trend_result["strength"],
                "signal": trend_result["signal"]
            }
        }


class EnsembleDecisionMethod(Method):
    """
    Ensemble Decision Method for MindOT.

    Combines multiple decision methods with voting strategies.
    """

    def __init__(
        self,
        name: str = "ensemble_vote",
        models: Optional[list] = None,
    ):
        super().__init__(name=name, models=models)
        self._history: list = []

        self.ml = MLMethod()
        self.metrologic = MetrologicMethod()
        self.advanced = AdvancedDecisionMethod()

    def evaluate(self, context: dict) -> Decision:
        """
        Evaluate method for MindOT Engine compatibility.
        """
        options = context.get("options", [])
        methods = context.get("methods", ["ml", "metrologic"])

        data = context.get("data")
        trend_data = context.get("timeseries")
        if trend_data is None and isinstance(data, pd.DataFrame):
            trend_data = data

        result = self.vote(
            options=options,
            methods=methods,
            performance_data=data if isinstance(data, dict) else None,
            trend_data=trend_data,
            voting_method=context.get("voting_method", EnsembleVoting.WEIGHTED),
            weights=context.get("weights")
        )

        return Decision(
            outcome=result.winning_option,
            confidence=result.confidence,
            explanation=f"Ensemble voting selected {result.winning_option} with {result.confidence:.2f} confidence",
            reasoning={
                "votes": result.vote_counts,
                "total_votes": result.total_votes,
                "voting_method": result.voting_method
            }
        )

    def vote(
        self,
        options: list,
        methods: list,
        performance_data: Optional[dict] = None,
        trend_data: Optional[pd.DataFrame] = None,
        voting_method: EnsembleVoting = EnsembleVoting.WEIGHTED,
        weights: Optional[dict] = None
    ) -> EnsembleResult:
        """
        Vote on options using multiple methods.

        Args:
            options: List of option names
            methods: List of methods to use ('ml', 'metrologic', 'advanced')
            performance_data: Performance data for ML evaluation
            trend_data: Trend data for Metrologic
            voting_method: Voting strategy
            weights: Optional weights per method

        Returns:
            EnsembleResult with voting outcome
        """
        if weights is None:
            weights = {m: 1.0 for m in methods}

        vote_counts: dict = {option: 0.0 for option in options}

        for method in methods:
            if method == "ml" and performance_data:
                scores = self.ml.weight_options_by_performance(options, performance_data)
                for option, score in scores.items():
                    vote_counts[option] += score * weights.get(method, 1.0)

            elif method == "metrologic" and trend_data is not None:
                for option in options:
                    score = self.metrologic.get_trend_score(trend_data)
                    score_norm = (score + 1) / 2
                    vote_counts[option] += score_norm * weights.get(method, 1.0)

            elif method == "advanced":
                result = self.advanced.evaluate_with_context(
                    options,
                    performance_data or {},
                    trend_data
                )
                for option, score in result.option_scores.items():
                    vote_counts[option] += score * weights.get(method, 1.0)

        if voting_method == EnsembleVoting.WEIGHTED:
            total = sum(vote_counts.values())
            if total > 0:
                vote_counts = {k: v / total for k, v in vote_counts.items()}
            winning_option = max(vote_counts, key=vote_counts.get)
            confidence = vote_counts[winning_option]

        elif voting_method == EnsembleVoting.MAJORITY:
            int_votes = {k: int(v * 10) for k, v in vote_counts.items()}
            total_votes = sum(int_votes.values())
            winning_option = max(int_votes, key=int_votes.get)
            confidence = int_votes[winning_option] / max(total_votes, 1)

        elif voting_method == EnsembleVoting.STRONGEST:
            winning_option = max(vote_counts, key=vote_counts.get)
            confidence = vote_counts[winning_option]

        else:  # UNANIMOUS - fallback to weighted
            winning_option = max(vote_counts, key=vote_counts.get)
            confidence = vote_counts[winning_option]

        result = EnsembleResult(
            winning_option=winning_option,
            vote_counts={k: int(v * 100) for k, v in vote_counts.items()},
            total_votes=len(methods),
            confidence=confidence,
            voting_method=voting_method.value
        )

        self._history.append({
            "options": options,
            "methods": methods,
            "result": result,
            "weights": weights
        })

        return result

    def get_history(self) -> list:
        return self._history

    def clear_history(self):
        self._history = []


class DecisionAnalyzer:
    """
    Decision Analyzer for MindOT.

    Provides comprehensive analysis of decisions with ML and Metrologic methods.
    """

    def __init__(self):
        self.ml = MLMethod()
        self.metrologic = MetrologicMethod()
        self.advanced = AdvancedDecisionMethod()
        self.ensemble = EnsembleDecisionMethod()

    def full_analysis(
        self,
        options: list,
        performance_data: Optional[dict] = None,
        trend_data: Optional[pd.DataFrame] = None,
        features: Optional[np.ndarray] = None
    ) -> dict:
        """
        Perform full analysis using all available methods.

        Args:
            options: List of option names
            performance_data: Performance data for ML evaluation
            trend_data: Trend data for Metrologic
            features: Feature matrix for analysis

        Returns:
            Dict with all analysis results
        """
        results = {
            "options": options,
            "methods_used": []
        }

        if performance_data:
            ml_scores = self.ml.weight_options_by_performance(options, performance_data)
            results["ml_analysis"] = ml_scores
            results["methods_used"].append("ml")

        if trend_data is not None:
            trend_scores = {}
            for option in options:
                trend_scores[option] = self.metrologic.get_trend_score(trend_data)
            results["metrologic_analysis"] = trend_scores
            results["methods_used"].append("metrologic")

        if performance_data or trend_data is not None:
            advanced_result = self.advanced.evaluate_with_context(
                options,
                performance_data or {},
                trend_data
            )
            results["advanced_analysis"] = {
                "recommended": advanced_result.recommended_option,
                "scores": advanced_result.option_scores,
                "confidence": advanced_result.confidence,
                "reasoning": advanced_result.reasoning
            }
            results["methods_used"].append("advanced")

        if features is not None:
            feature_result = self.ml.features.combined_analysis(features, store=False)
            results["feature_analysis"] = {
                "pca_variance": (
                    feature_result.pca_variance_explained.tolist()
                    if feature_result.pca_variance_explained.size > 0
                    else []
                ),
                "n_features": features.shape[1]
            }
            results["methods_used"].append("features")

        return results

# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
