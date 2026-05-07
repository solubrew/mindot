# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
    docid:
    name:
    description: >
        Metrologic Integration for MindOT Decision Engine
        Provides technical analysis and financial indicators using pandas_ta.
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
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import random
from enum import Enum

# ======================================3rd Party Library Modules=====================================================||
import numpy as np
import pandas as pd
import pandas_ta as ta

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), "")  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", ".yaml")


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

    def __init__(self, name: str = "advanced_decision", models: Optional[list] = None):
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
            reasoning=result,
        )

    def decide(self, context: dict, options: list, criteria: Optional[list] = None) -> dict:
        """
        Make a decision using advanced analysis.

        Args:
            context: Decision context with 'task', 'data', etc.
            options: List of option dicts with 'name', 'description'
            criteria: Optional list of criteria with 'name', 'weight'

        Returns:
            Dict with best_option, ranked_options, confidence, rationale
        """
        option_names = [opt.get("name", f"option_{i}") for i, opt in enumerate(options)]

        if criteria is None:
            criteria = [
                {"name": "effectiveness", "weight": 0.4, "description": "How effective is this option?"},
                {"name": "risk", "weight": 0.3, "description": "What is the risk level?"},
                {"name": "efficiency", "weight": 0.3, "description": "How efficient is this option?"},
            ]

        weights = {c.get("name", "default"): c.get("weight", 0.5) for c in criteria}
        data = context.get("data", {})

        if data:
            performance_data = {}
            for opt_name in option_names:
                if opt_name in data:
                    y_true = np.array(data[opt_name].get("y_true", []))
                    y_pred_proba = np.array(data[opt_name].get("y_pred_proba", []))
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
                    [{"name": k, "score": v} for k, v in ml_weights.items()], key=lambda x: x["score"], reverse=True
                )

                return {
                    "best_option": best_option,
                    "ranked_options": ranked,
                    "confidence": confidence,
                    "rationale": f"ML evaluation selected {best_option} based on AUC/F1 metrics",
                    "analysis": {"method": "ml", "weights": ml_weights},
                }

        # Fallback: criteria-based scoring
        scores = {}
        for opt_name in option_names:
            score = hash(opt_name) % 100 / 100.0
            score = score * (weights.get("effectiveness", 0.4) + weights.get("efficiency", 0.3))
            scores[opt_name] = score

        best_option = max(scores, key=scores.get) if scores else option_names[0]
        confidence = scores.get(best_option, 0.5)

        ranked = sorted([{"name": k, "score": v} for k, v in scores.items()], key=lambda x: x["score"], reverse=True)

        return {
            "best_option": best_option,
            "ranked_options": ranked,
            "confidence": confidence,
            "rationale": f"Selected {best_option} based on criteria evaluation",
            "analysis": {"method": "criteria", "weights": weights},
        }

    def evaluate_with_context(
        self,
        options: list,
        performance_data: dict,
        trend_data: Optional[pd.DataFrame] = None,
        weights: Optional[dict] = None,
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

            combined_scores[option] = perf * weights.get("performance", 0.7) + trend_norm * weights.get("trend", 0.3)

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
            metadata={"performance_scores": perf_weights, "trend_scores": trend_scores, "weights": weights},
        )

    def analyze_features_and_trend(
        self, features: np.ndarray, trend_data: pd.DataFrame, labels: Optional[np.ndarray] = None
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
                "n_features": features.shape[1],
            },
            "trend_analysis": {
                "direction": trend_result["trend"],
                "strength": trend_result["strength"],
                "signal": trend_result["signal"],
            },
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
            weights=context.get("weights"),
        )

        return Decision(
            outcome=result.winning_option,
            confidence=result.confidence,
            explanation=f"Ensemble voting selected {result.winning_option} with {result.confidence:.2f} confidence",
            reasoning={
                "votes": result.vote_counts,
                "total_votes": result.total_votes,
                "voting_method": result.voting_method,
            },
        )

    def vote(
        self,
        options: list,
        methods: list,
        performance_data: Optional[dict] = None,
        trend_data: Optional[pd.DataFrame] = None,
        voting_method: EnsembleVoting = EnsembleVoting.WEIGHTED,
        weights: Optional[dict] = None,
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
                result = self.advanced.evaluate_with_context(options, performance_data or {}, trend_data)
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
            voting_method=voting_method.value,
        )

        self._history.append({"options": options, "methods": methods, "result": result, "weights": weights})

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
        features: Optional[np.ndarray] = None,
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
        results = {"options": options, "methods_used": []}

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
            advanced_result = self.advanced.evaluate_with_context(options, performance_data or {}, trend_data)
            results["advanced_analysis"] = {
                "recommended": advanced_result.recommended_option,
                "scores": advanced_result.option_scores,
                "confidence": advanced_result.confidence,
                "reasoning": advanced_result.reasoning,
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
                "n_features": features.shape[1],
            }
            results["methods_used"].append("features")

        return results


class ABTest(Method):
    """
    A/B Testing Framework - Test decisions in parallel.
    Randomly assigns a decision method to evaluate a request.
    """

    def __init__(self, name: str, methods: List[Method], weights: Optional[List[float]] = None):
        super().__init__(name, models=[])  # Models not used directly here
        self.test_methods = methods
        self.weights = weights or [1.0] * len(methods)

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        method = random.choices(self.test_methods, weights=self.weights, k=1)[0]
        result = method.evaluate(context)

        # Wrap result to show it was an A/B test
        if isinstance(result, Decision):
            result.reasoning["ab_test_method"] = method.name
            return result
        else:
            return Decision(
                outcome=result,
                explanation=f"A/B Test using method: {method.name}",
                reasoning={"ab_test_method": method.name},
            )


class SimpleDecisionMethod(Method):
    """
    A decision method that uses its models to evaluate choices.
    """

    def evaluate(self, context: Dict[str, Any]) -> Any:
        # Simple evaluation logic: ask each model for its prediction
        results = []
        target = context.get("target")
        for model in self.models:
            prediction = model.predict(target)
            results.append(prediction)

        # Simple consensus: if all models agree, return the prediction, else return a generic 'undecided'
        if results and all(r == results[0] for r in results):
            return results[0]
        return "undecided"


class Decision:
    """
    Represents a decision result, including the outcome, reasoning, confidence, and explanation.
    """

    def __init__(
        self,
        outcome: Any,
        confidence: float = 1.0,
        explanation: str = "",
        reasoning: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.outcome = outcome
        self.confidence = confidence
        self.explanation = explanation
        self.reasoning = reasoning or {}
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """
        Returns a dictionary representation of the decision, suitable for agent memory injection.
        """
        return {
            "outcome": self.outcome,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "reasoning": self.reasoning,
            "metadata": self.metadata,
        }

    def __repr__(self):
        return f"Decision(outcome={self.outcome}, confidence={self.confidence}, explanation='{self.explanation}', reasoning={self.reasoning}, metadata={self.metadata})"


class DecisionEngine(object):
    """"""

    def __init__(self, cfg=None):
        """"""
        self.config = kahndor.Instruct(pxcfg).select("").override(cfg)

    def on_reevaluation(self, callback: Callable):
        """
        Register a callback to be triggered when a re-evaluation occurs.
        """
        self._on_reevaluation_callbacks.append(callback)

    def add_method(self, method: Method):
        self.methods.append(method)

    def reevaluate(self, new_context_update: Optional[Dict[str, Any]] = None) -> List[Decision]:
        """
        Triggers a re-evaluation using the last context merged with any updates.
        """
        if new_context_update:
            self._last_context.update(new_context_update)

        decisions = self.decide(self._last_context)

        for callback in self._on_reevaluation_callbacks:
            callback(decisions)

        return decisions

    def decide(self, context: Dict[str, Any]) -> List[Decision]:
        """
        Executes all registered methods to provide a set of decisions.
        """
        self._last_context = context.copy()
        decisions = []
        for method in self.methods:
            result = method.evaluate(context)
            if isinstance(result, Decision):
                decisions.append(result)
            else:
                decisions.append(Decision(outcome=result, reasoning={"method": method.name}))
        return decisions

    def _store(self):
        """Store Decision information in database or file for scoring overtime"""


class DecisionRouterEngine(DecisionEngine):
    """Use context and history to decide which decision engine to use"""

    def __init__(self, cfg=None):
        """"""
        self.config.override(kahndor.Instruct(pxcfg).select("DecisionRouterEngine").override(cfg))
        self.criteria = []
        self.options = self.config.get("options")

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Evaluates the decision based on the provided context.
        """
        score = {}
        for criterion in self.criteria:
            if self._check_criterion(criterion, context):
                score[criterion.id] = criterion.evaluate(context)
        decision = self._evaluate(score, self.options)
        return Decision(decision, confidence=0.1, explanation="DecisionRouterEngine")

    def initialize_criteria(self, criteria: List[DecisionCriteria]):
        """"""
        self.criteria = criteria

    def set_options(self, options: Dict[str, DecisionEngine] = None):
        """
        Sets options for the decision router engine.
        """
        self.options = options or self.config.get("options")

    def _check_criterion(self, DecisionCriteria, context: Dict[str, Any]):
        """"""
        return DecisionCriteria.check_condition(context)

    def _evaluate(self, score: Dict[str, float], options: Dict[str, DecisionEngine]) -> Decision:
        """"""
        score = {}
        for engine_name, engine in options.items():
            for param, value in score.items():
                if getattr(engine, param, None) is None:
                    continue
                if getattr(engine, param) >= value:
                    score[engine_name] += 1


@dataclass
class TechnicalIndicatorResult:
    """Result of technical indicator analysis."""

    sma: Optional[pd.Series] = None
    ema: Optional[pd.Series] = None
    rsi: Optional[pd.Series] = None
    macd: Optional[pd.DataFrame] = None
    bollinger: Optional[pd.DataFrame] = None
    adx: Optional[pd.Series] = None
    metadata: dict = field(default_factory=dict)


@dataclass
class TrendSignal:
    """Trend direction and strength signal."""

    direction: str  # 'uptrend', 'downtrend', 'sideways'
    strength: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    signals: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class MetrologicMethod(Method):
    """
    Metrologic Method for MindOT Decision Engine.

    Provides time-series analysis for decision context.
    """

    def __init__(
        self,
        name: str = "metrologic_indicators",
        models: Optional[list] = None,
        model: Optional[MetrologicModel] = None,
    ):
        """
        Initialize Metrologic method.

        Args:
            name: Name of the method (for MindOT compatibility)
            models: List of models (for MindOT compatibility)
            model: MetrologicModel instance for analysis
        """
        super().__init__(name=name, models=models)
        self.model = model or MetrologicModel()

    def evaluate(self, context: dict[str, Any]) -> Decision:
        """
        Evaluate method for MindOT Engine compatibility.

        Args:
            context: Dict with data, options, etc.

        Returns:
            Decision object with evaluation results
        """
        data = context.get("data")
        if data is None:
            # Try to get from timeseries or other keys
            data = context.get("timeseries")

        if data is not None:
            if isinstance(data, list):
                # Convert list to DataFrame
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                df = pd.DataFrame([data])
            else:
                df = data

            analysis = self.analyze_context(df)
            return Decision(
                outcome=analysis["signal"],
                confidence=analysis["confidence"],
                explanation=f"Metrologic analysis suggests {analysis['signal']} trend",
                reasoning=analysis,
            )

        return Decision(outcome="neutral", confidence=0.0, explanation="No data provided for Metrologic analysis")

    def analyze_context(self, data: pd.DataFrame) -> dict[str, Any]:
        """
        Analyze decision context using technical analysis.

        Args:
            data: DataFrame with time-series data

        Returns:
            Dict with analysis results
        """
        trend = self.model.analyze_trend(data, store=False)
        signals = self.model.generate_signals(data, store=False)

        return {
            "trend": trend.direction,
            "strength": trend.strength,
            "confidence": trend.confidence,
            "signal": signals["signal"],
            "indicators": signals["signals"],
        }

    def get_trend_score(self, data: pd.DataFrame) -> float:
        """
        Get a normalized trend score (-1 to 1).

        Args:
            data: DataFrame with price data

        Returns:
            Trend score from -1 (bearish) to 1 (bullish)
        """
        trend = self.model.analyze_trend(data, store=False)

        if trend.direction == "uptrend":
            return trend.strength
        elif trend.direction == "downtrend":
            return -trend.strength
        return 0.0


class MetrologicModel:
    """
    Metrologic Model for MindOT Decision Engine.

    Uses pandas_ta for technical analysis.
    """

    def __init__(self):
        self._results_cache: dict = {}

    def calculate_indicators(
        self, data: pd.DataFrame, indicators: Optional[list[str]] = None, store: bool = True
    ) -> TechnicalIndicatorResult:
        """
        Calculate technical indicators on price data.

        Args:
            data: DataFrame with 'Open', 'High', 'Low', 'Close', 'Volume' columns
            indicators: List of indicators to calculate (default: all)
            store: Whether to cache results

        Returns:
            TechnicalIndicatorResult with indicator values
        """
        if not PANDAS_TA_AVAILABLE:
            return TechnicalIndicatorResult(metadata={"error": "pandas_ta not available"})

        if indicators is None:
            indicators = ["sma", "ema", "rsi", "macd", "bollinger", "adx"]

        result = TechnicalIndicatorResult(
            metadata={"indicators_requested": indicators, "data_length": len(data), "columns": list(data.columns)}
        )

        # Ensure required columns (handle different case conventions)
        close = data["close"] if "close" in data.columns else data.get("Close")
        high = data["high"] if "high" in data.columns else data.get("High")
        low = data["low"] if "low" in data.columns else data.get("Low")
        volume = data["volume"] if "volume" in data.columns else data.get("Volume")

        if close is None:
            return result

        # Calculate each indicator
        if "sma" in indicators:
            result.sma = ta.sma(close, length=20)

        if "ema" in indicators:
            result.ema = ta.ema(close, length=20)

        if "rsi" in indicators:
            result.rsi = ta.rsi(close, length=14)

        if "macd" in indicators:
            macd = ta.macd(close, fast=12, slow=26, signal=9)
            if macd is not None:
                result.macd = macd

        if "bollinger" in indicators:
            bb = ta.bbands(close, length=20, std=2)
            if bb is not None:
                result.bollinger = bb

        if "adx" in indicators:
            if high is not None and low is not None:
                result.adx = ta.adx(high, low, close, length=14)

        if store:
            self._cache_result("indicators", result)

        return result

    def analyze_trend(self, data, store: bool = True) -> TrendSignal:
        """
        Analyze trend direction and strength.

        Args:
            data: DataFrame with price data OR list of numerical values
            store: Whether to cache results

        Returns:
            TrendSignal with direction, strength, and confidence
        """
        # Handle list input by converting to DataFrame
        if isinstance(data, (list, np.ndarray)):
            data = pd.DataFrame({"close": data})

        close = data["close"] if "close" in data.columns else data.get("Close")
        high = data["high"] if "high" in data.columns else data.get("High")
        low = data["low"] if "low" in data.columns else data.get("Low")

        if close is None or len(close) < 20:
            return TrendSignal(direction="sideways", strength=0.0, confidence=0.0, signals=["insufficient_data"])

        signals = []

        # SMA trend
        sma_20 = ta.sma(close, length=20)
        sma_50 = ta.sma(close, length=50) if len(close) >= 50 else sma_20

        if sma_20 is not None and sma_50 is not None:
            if sma_20.iloc[-1] > sma_50.iloc[-1]:
                signals.append("sma_bullish")
                direction = "uptrend"
            elif sma_20.iloc[-1] < sma_50.iloc[-1]:
                signals.append("sma_bearish")
                direction = "downtrend"
            else:
                signals.append("sma_neutral")
                direction = "sideways"

        # RSI trend
        rsi = ta.rsi(close, length=14)
        if rsi is not None:
            rsi_val = rsi.iloc[-1]
            if rsi_val > 70:
                signals.append("rsi_overbought")
            elif rsi_val < 30:
                signals.append("rsi_oversold")
            elif rsi_val > 50:
                signals.append("rsi_bullish")
            else:
                signals.append("rsi_bearish")

        # MACD trend
        macd = ta.macd(close, fast=12, slow=26, signal=9)
        if macd is not None:
            macd_hist = macd.iloc[:, 2]  # Histogram column
            if macd_hist.iloc[-1] > 0:
                signals.append("macd_bullish")
            elif macd_hist.iloc[-1] < 0:
                signals.append("macd_bearish")

        # Calculate strength (0-1)
        bullish_count = sum(1 for s in signals if "bullish" in s or "oversold" in s)
        bearish_count = sum(1 for s in signals if "bearish" in s or "overbought" in s)
        total = len(signals)

        if total > 0:
            strength = max(bullish_count, bearish_count) / total
        else:
            strength = 0.0

        # Determine direction
        if bullish_count > bearish_count:
            direction = "uptrend"
        elif bearish_count > bullish_count:
            direction = "downtrend"
        else:
            direction = "sideways"

        # Confidence based on signal consensus
        confidence = abs(bullish_count - bearish_count) / max(total, 1)

        result = TrendSignal(
            direction=direction,
            strength=strength,
            confidence=confidence,
            signals=signals,
            metadata={
                "bullish_signals": bullish_count,
                "bearish_signals": bearish_count,
                "total_signals": total,
                "data_length": len(close),
            },
        )

        if store:
            self._cache_result("trend", result)

        return result

    def generate_signals(self, data: pd.DataFrame, store: bool = True) -> dict[str, Any]:
        """
        Generate BUY/SELL/HOLD signals.

        Args:
            data: DataFrame with price data
            store: Whether to cache results

        Returns:
            Dict with signals and metadata
        """
        trend = self.analyze_trend(data, store=False)
        indicators = self.calculate_indicators(data, store=False)

        # Generate signal based on trend and indicators
        if trend.direction == "uptrend" and trend.strength > 0.6:
            signal = "BUY"
        elif trend.direction == "downtrend" and trend.strength > 0.6:
            signal = "SELL"
        else:
            signal = "HOLD"

        result = {
            "signal": signal,
            "trend": trend.direction,
            "strength": trend.strength,
            "confidence": trend.confidence,
            "signals": trend.signals,
            "metadata": {**trend.metadata, **indicators.metadata},
        }

        if store:
            self._cache_result("signals", result)

        return result

    def _cache_result(self, key: str, result: Any):
        self._results_cache[key] = result

    def get_cached(self, key: str) -> Optional[Any]:
        return self._results_cache.get(key)


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
