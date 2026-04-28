# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name:
	description: >
	    Internal ML Models for MindOT Decision Engine

        Provides data-driven option weighting using internal ML evaluation metrics.
        Uses sklearn directly for metrics and dimensionality reduction.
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
import numpy as np

# ======================================3rd Party Library Modules=====================================================||
try:
    from sklearn.metrics import (
        accuracy_score, roc_auc_score, log_loss,
        precision_score, recall_score, f1_score
    )
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from mindot.mindot import Method, Decision, Model

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')


class SampleModel(Model):
    """
    A simple model that provides fixed predictions based on input data.
    """
    def __init__(self, name: str, prediction_map: dict = None):
        super().__init__(name)
        self.prediction_map = prediction_map or {}

    def predict(self, input_data: Any) -> Any:
        return self.prediction_map.get(input_data, "unknown")


@dataclass
class EvaluationResult:
    """Result of ML evaluation metrics."""
    auc: float
    log_loss: float
    accuracy: float
    precision: float
    recall: float
    f1: float
    prediction_scores: np.ndarray = field(default_factory=lambda: np.array([]))
    metadata: dict = field(default_factory=dict)


@dataclass
class FeatureResult:
    """Result of feature analysis."""
    pca_components: np.ndarray
    pca_variance_explained: np.ndarray
    tsne_embedding: Optional[np.ndarray] = None
    feature_importance: Optional[np.ndarray] = None
    metadata: dict = field(default_factory=dict)


class MLEvaluator:
    """
    Internal ML Evaluator for MindOT Decision Engine.

    Uses sklearn directly for evaluation metrics.
    """

    def __init__(self):
        self._results_cache: dict = {}

    def evaluate(
            self,
            y_true: np.ndarray,
            y_pred: np.ndarray,
            y_pred_proba: Optional[np.ndarray] = None,
            store: bool = True
    ) -> EvaluationResult:
        """
        Evaluate model predictions using sklearn metrics.
        """
        if not SKLEARN_AVAILABLE:
            return EvaluationResult(
                auc=0.0, log_loss=0.0, accuracy=0.0,
                precision=0.0, recall=0.0, f1=0.0,
                metadata={"error": "sklearn not available"}
            )

        auc = self._calc_auc(y_true, y_pred_proba) if y_pred_proba is not None else 0.0
        logloss = self._calc_logloss(y_true, y_pred_proba) if y_pred_proba is not None else 0.0
        acc = accuracy_score(y_true, y_pred)
        prec = self._calc_precision(y_true, y_pred)
        rec = self._calc_recall(y_true, y_pred)
        f1 = self._calc_f1(y_true, y_pred)

        scores = y_pred_proba[:, 1] if y_pred_proba is not None else y_pred.astype(float)

        result = EvaluationResult(
            auc=auc,
            log_loss=logloss,
            accuracy=acc,
            precision=prec,
            recall=rec,
            f1=f1,
            prediction_scores=scores,
            metadata={
                "n_samples": len(y_true),
                "n_positive": int(np.sum(y_true)),
                "n_negative": int(len(y_true) - np.sum(y_true))
            }
        )

        if store:
            self._results_cache["evaluation"] = result

        return result

    def _calc_auc(self, y_true: np.ndarray, y_pred_proba: np.ndarray) -> float:
        try:
            if y_pred_proba is None:
                return 0.0
            if y_pred_proba.ndim == 2:
                return roc_auc_score(y_true, y_pred_proba[:, 1])
            return roc_auc_score(y_true, y_pred_proba)
        except (ValueError, Exception):
            return 0.0

    def _calc_logloss(self, y_true: np.ndarray, y_pred_proba: np.ndarray) -> float:
        try:
            if y_pred_proba is None:
                return float('inf')
            return log_loss(y_true, y_pred_proba)
        except (ValueError, Exception):
            return float('inf')

    def _calc_precision(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        try:
            return precision_score(y_true, y_pred, zero_division=0)
        except Exception:
            return 0.0

    def _calc_recall(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        try:
            return recall_score(y_true, y_pred, zero_division=0)
        except Exception:
            return 0.0

    def _calc_f1(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        try:
            return f1_score(y_true, y_pred, zero_division=0)
        except Exception:
            return 0.0

    def get_cached_result(self, key: str) -> Optional[Any]:
        return self._results_cache.get(key)


class FeatureAnalyzer:
    """
    Internal Feature Analyzer for MindOT Decision Engine.

    Provides PCA and t-SNE for dimensionality reduction and feature understanding.
    """

    def __init__(self):
        self._feature_cache: dict = {}

    def pca_analysis(
            self,
            X: np.ndarray,
            n_components: Optional[int] = None,
            store: bool = True
    ) -> FeatureResult:
        """
        Perform PCA analysis on features.
        """
        if not SKLEARN_AVAILABLE:
            return FeatureResult(
                pca_components=np.array([]),
                pca_variance_explained=np.array([]),
                metadata={"error": "sklearn not available"}
            )

        if n_components is None:
            n_components = min(X.shape)

        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X)

        result = FeatureResult(
            pca_components=X_pca,
            pca_variance_explained=pca.explained_variance_ratio_,
            metadata={
                "n_features": X.shape[1],
                "n_samples": X.shape[0],
                "total_variance_explained": float(np.sum(pca.explained_variance_ratio_))
            }
        )

        if store:
            self._feature_cache["pca"] = result

        return result

    def tsne_analysis(
            self,
            X: np.ndarray,
            n_components: int = 2,
            perplexity: float = 30.0,
            store: bool = True
    ) -> FeatureResult:
        """
        Perform t-SNE analysis on features.
        """
        if not SKLEARN_AVAILABLE:
            return FeatureResult(
                pca_components=np.array([]),
                pca_variance_explained=np.array([]),
                metadata={"error": "sklearn not available"}
            )

        n_samples = X.shape[0]
        perplexity = min(perplexity, n_samples - 1)

        tsne = TSNE(n_components=n_components, perplexity=perplexity)
        X_tsne = tsne.fit_transform(X)

        result = FeatureResult(
            pca_components=np.array([]),
            pca_variance_explained=np.array([]),
            tsne_embedding=X_tsne,
            metadata={
                "n_features": X.shape[1],
                "n_samples": n_samples,
                "perplexity": perplexity
            }
        )

        if store:
            self._feature_cache["tsne"] = result

        return result

    def combined_analysis(
            self,
            X: np.ndarray,
            store: bool = True
    ) -> FeatureResult:
        """
        Perform combined PCA + t-SNE analysis.
        """
        pca_result = self.pca_analysis(X, n_components=min(10, X.shape[1]), store=False)

        if pca_result.pca_components.size > 0 and pca_result.pca_components.shape[1] > 2:
            X_reduced = pca_result.pca_components
        else:
            X_reduced = X

        tsne_result = self.tsne_analysis(X_reduced, store=False)

        result = FeatureResult(
            pca_components=pca_result.pca_components,
            pca_variance_explained=pca_result.pca_variance_explained,
            tsne_embedding=tsne_result.tsne_embedding,
            metadata={
                **pca_result.metadata,
                **tsne_result.metadata,
                "combined": True
            }
        )

        if store:
            self._feature_cache["combined"] = result

        return result

    def get_cached(self, key: str) -> Optional[FeatureResult]:
        return self._feature_cache.get(key)


class MLMethod(Method):
    """
    ML Method for MindOT Decision Engine.

    Provides data-driven option weighting based on internal ML evaluation metrics.
    """

    def __init__(
            self,
            name: str = "ml_evaluation",
            models: Optional[list] = None,
            model: Optional[MLEvaluator] = None,
            features: Optional[FeatureAnalyzer] = None
    ):
        super().__init__(name=name, models=models)
        self.model = model or MLEvaluator()
        self.features = features or FeatureAnalyzer()

    def weight_options_by_performance(
            self,
            options: list,
            performance_data: dict
    ) -> dict:
        """
        Weight options based on historical performance metrics.

        Args:
            options: List of option names
            performance_data: Dict mapping option to (y_true, y_pred_proba)

        Returns:
            Dict mapping option to normalized weight score
        """
        weights = {}

        for option in options:
            if option not in performance_data:
                weights[option] = 0.0
                continue

            y_true, y_pred_proba = performance_data[option]
            y_pred = (
                np.argmax(y_pred_proba, axis=1)
                if y_pred_proba.ndim > 1
                else (y_pred_proba > 0.5).astype(int)
            )

            result = self.model.evaluate(y_true, y_pred, y_pred_proba, store=False)

            score = (
                result.auc * 0.3 +
                (1 - min(result.log_loss, 1)) * 0.2 +
                result.accuracy * 0.2 +
                result.f1 * 0.3
            )
            weights[option] = score

        total = sum(weights.values())
        if total > 0:
            weights = {k: v / total for k, v in weights.items()}

        return weights

    def select_best_option(
            self,
            options: list,
            performance_data: dict
    ) -> str:
        """
        Select best option based on performance metrics.
        """
        weights = self.weight_options_by_performance(options, performance_data)
        return max(weights, key=weights.get)

    def evaluate(self, context: dict) -> Decision:
        """
        Evaluate method for MindOT Engine compatibility.
        """
        target = context.get("target", "general")
        options = context.get("options", [])
        data = context.get("data", {})

        if target in ("importance_evaluation", "tool_suitability"):
            return self._evaluate_importance_or_suitability(context)

        if target == "ml_features":
            return self._evaluate_features(context)

        if data and options:
            performance_data = {}
            for opt in options:
                if opt in data:
                    y_true = np.array(data[opt].get("y_true", []))
                    y_pred_proba = np.array(data[opt].get("y_pred_proba", []))
                    if len(y_true) > 0 and len(y_pred_proba) > 0:
                        performance_data[opt] = (y_true, y_pred_proba)

            if performance_data:
                best_option = self.select_best_option(options, performance_data)
                weights = self.weight_options_by_performance(options, performance_data)

                return Decision(
                    outcome=best_option,
                    confidence=weights.get(best_option, 0.0),
                    explanation=f"ML evaluation selected {best_option} based on AUC/F1 metrics",
                    reasoning={"method": "ml_evaluation", "weights": weights}
                )

        outcome = options[0].get("name", "undecided") if options else "undecided"
        return Decision(outcome=outcome, confidence=0.5, explanation="No performance data available")

    def _evaluate_importance_or_suitability(self, context: dict) -> Decision:
        """Evaluate importance or tool suitability via content analysis."""
        target = context.get("target", "")
        content = context.get("content", context.get("task", ""))
        options = context.get("options", [])

        criteria = context.get("criteria", [])
        weights = {c.get("name", "default"): c.get("weight", 0.5) for c in criteria}

        content_lower = content.lower()

        if target == "importance_evaluation":
            is_risky = any(
                word in content_lower
                for word in ["delete", "remove", "drop", "truncate", "shutdown", "kill"]
            )
            is_reversible = any(
                word in content_lower
                for word in ["create", "add", "new", "enable", "start"]
            )

            if is_risky and not is_reversible:
                outcome, confidence = "ask_user", 0.8
            elif is_reversible:
                outcome, confidence = "auto_move", 0.7
            else:
                outcome, confidence = "ask_user", 0.5

        elif target == "tool_suitability":
            is_coding = any(
                word in content_lower
                for word in ["code", "implement", "fix", "bug", "refactor", "test"]
            )
            is_testable = any(word in content_lower for word in ["test", "verify", "check"])

            if is_coding and is_testable:
                outcome, confidence = "use_wiggum", 0.8
            elif is_coding:
                outcome, confidence = "use_wiggum", 0.6
            else:
                outcome, confidence = "standard_loop", 0.7
        else:
            outcome, confidence = "standard_loop", 0.5

        return Decision(
            outcome=outcome,
            confidence=confidence,
            explanation=f"{target} determined {outcome} based on content analysis",
            reasoning={"method": "ml_evaluation", "target": target, "content": content}
        )

    def _evaluate_features(self, context: dict) -> Decision:
        """Evaluate features using PCA/t-SNE."""
        data = context.get("data", {})
        feature_list = context.get("features", [])

        if not feature_list or not data:
            return Decision(
                outcome="no_features",
                confidence=0.0,
                explanation="No feature data provided for analysis"
            )

        feature_result = self.features.combined_analysis(
            np.array(data) if not isinstance(data, np.ndarray) else data,
            store=False
        )

        variance = (
            feature_result.pca_variance_explained.tolist()
            if feature_result.pca_variance_explained.size > 0
            else []
        )

        return Decision(
            outcome="features_analyzed",
            confidence=0.8,
            explanation=f"Analyzed {len(feature_list)} features using PCA/t-SNE",
            reasoning={"method": "ml_features", "n_features": len(feature_list)},
            metadata={"pca_variance_explained": variance}
        )


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
