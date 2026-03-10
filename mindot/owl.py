"""
Owl Integration for MindOT Decision Engine

Provides data-driven option weighting using Owl's evaluation metrics.
Uses the actual owl package from tuh venv for ML evaluation and metrics.

Dependency Chain:
    sklearn → owl → micromole → pycurity → squirl → falcon
                    ↓
          (data storage for large datasets + results)
"""

from typing import Any, Optional
from dataclasses import dataclass, field
import numpy as np

# Import from core for Method base class
from mindot.core import Method, Decision


try:
    from sklearn.metrics import accuracy_score, roc_auc_score, log_loss
    from micromole.micromole import MicroStash
    from micromole.sources import Source
    from owl.metrologic_integration import OwlMetrics, Metrologic as OwlMetrologic
    OWL_AVAILABLE = True
except ImportError:
    OWL_AVAILABLE = False
    # Mock classes/functions if they are used elsewhere to avoid NameErrors
    accuracy_score = roc_auc_score = log_loss = None
    MicroStash = None
    OwlMetrics = None
    OwlMetrologic = None

@dataclass
class OwlEvaluationResult:
    """Result of Owl evaluation metrics."""
    auc: float
    log_loss: float
    accuracy: float
    precision: float
    recall: float
    f1: float
    prediction_scores: np.ndarray = field(default_factory=lambda: np.array([]))
    metadata: dict = field(default_factory=dict)


@dataclass
class OwlFeatureResult:
    """Result of Owl feature analysis."""
    pca_components: np.ndarray
    pca_variance_explained: np.ndarray
    tsne_embedding: Optional[np.ndarray] = None
    feature_importance: Optional[np.ndarray] = None
    metadata: dict = field(default_factory=dict)


class OwlModel:
    """
    Owl Model for MindOT Decision Engine.
    
    Uses owl package metrics with sklearn backend.
    """
    
    def __init__(self, storage_name: str = "mindot_owl"):
        """
        Initialize Owl model.
        
        Args:
            storage_name: Name for micromole storage instance
        """
        self._storage_name = storage_name
        self._results_cache: dict = {}
        
        # Initialize micromole storage if available
        if OWL_AVAILABLE:
            try:
                self._stash = MicroStash(storage_name)
            except Exception:
                self._stash = None
        else:
            self._stash = None
            
        # Use owl's OwlMetrics if available
        self._owl_metrics = OwlMetrics() if OWL_AVAILABLE else None
            
    def evaluate(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_pred_proba: Optional[np.ndarray] = None,
        store: bool = True
    ) -> OwlEvaluationResult:
        """
        Evaluate model predictions using Owl metrics.
        
        Args:
            y_true: Ground truth labels
            y_pred: Predicted labels
            y_pred_proba: Predicted probabilities (for AUC/LogLoss)
            store: Whether to store results in micromole
            
        Returns:
            OwlEvaluationResult with metrics
        """
        # Calculate metrics using sklearn (always available)
        auc = self._calc_auc(y_true, y_pred_proba) if y_pred_proba is not None else 0.0
        logloss = self._calc_logloss(y_true, y_pred_proba) if y_pred_proba is not None else 0.0
        acc = accuracy_score(y_true, y_pred)
        
        # Additional metrics
        prec = self._calc_precision(y_true, y_pred)
        rec = self._calc_recall(y_true, y_pred)
        f1 = self._calc_f1(y_true, y_pred)
        
        # Generate prediction scores
        scores = y_pred_proba[:, 1] if y_pred_proba is not None else y_pred.astype(float)
        
        result = OwlEvaluationResult(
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
            self._cache_result("evaluation", result)
            self._store_to_micromole("evaluation", result)
            
        return result

    def close(self):
        """Close storage resources."""
        if hasattr(self, '_stash') and self._stash is not None:
            try:
                self._stash.close()
            except Exception:
                pass
            self._stash = None

    def __del__(self):
        """Ensure resources are released on deletion."""
        self.close()
    
    def _calc_auc(self, y_true: np.ndarray, y_pred_proba: np.ndarray) -> float:
        """Calculate AUC score."""
        try:
            if y_pred_proba is None:
                return 0.0
            if y_pred_proba.ndim == 2:
                return roc_auc_score(y_true, y_pred_proba[:, 1])
            return roc_auc_score(y_true, y_pred_proba)
        except ValueError:
            return 0.0
    
    def _calc_logloss(self, y_true: np.ndarray, y_pred_proba: np.ndarray) -> float:
        """Calculate log loss."""
        try:
            if y_pred_proba is None:
                return float('inf')
            if y_pred_proba.ndim == 2:
                return log_loss(y_true, y_pred_proba)
            return log_loss(y_true, y_pred_proba)
        except ValueError:
            return float('inf')
    
    def _calc_precision(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate precision."""
        try:
            from sklearn.metrics import precision_score
            return precision_score(y_true, y_pred, zero_division=0)
        except:
            return 0.0
    
    def _calc_recall(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate recall."""
        try:
            from sklearn.metrics import recall_score
            return recall_score(y_true, y_pred, zero_division=0)
        except:
            return 0.0
    
    def _calc_f1(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate F1 score."""
        try:
            from sklearn.metrics import f1_score
            return f1_score(y_true, y_pred, zero_division=0)
        except:
            return 0.0
    
    def _cache_result(self, key: str, result: Any):
        """Cache result in memory."""
        self._results_cache[key] = result
        
    def _store_to_micromole(self, key: str, result: Any):
        """Store result to micromole if available."""
        if self._stash is not None and OWL_AVAILABLE:
            try:
                import json
                # Convert result to storable format
                data = {
                    "auc": float(result.auc),
                    "log_loss": float(result.log_loss),
                    "accuracy": float(result.accuracy),
                    "precision": float(result.precision),
                    "recall": float(result.recall),
                    "f1": float(result.f1),
                    "metadata": result.metadata
                }
                self._stash.write(f"owl_{key}", json.dumps(data))
            except Exception as e:
                pass  # Silently fail if storage unavailable
                
    def get_cached_result(self, key: str) -> Optional[Any]:
        """Retrieve cached result."""
        return self._results_cache.get(key)
    
    def get_stored_result(self, key: str) -> Optional[dict]:
        """Retrieve result from micromole storage."""
        if self._stash is not None and OWL_AVAILABLE:
            try:
                import json
                data = self._stash.read(f"owl_{key}")
                if data:
                    return json.loads(data)
            except Exception:
                return None
        return None


class OwlFeatureAnalysis:
    """
    Owl Feature Analysis for MindOT Decision Engine.
    
    Provides PCA and t-SNE for dimensionality reduction and feature understanding.
    """
    
    def __init__(self, storage_name: str = "mindot_owl_features"):
        """
        Initialize Owl feature analysis.
        
        Args:
            storage_name: Name for micromole storage instance
        """
        self._storage_name = storage_name
        self._feature_cache: dict = {}
        
        # Initialize micromole storage if available
        if OWL_AVAILABLE:
            try:
                self._stash = MicroStash(storage_name)
            except Exception:
                self._stash = None
        else:
            self._stash = None
            
    def pca_analysis(
        self,
        X: np.ndarray,
        n_components: Optional[int] = None,
        store: bool = True
    ) -> OwlFeatureResult:
        """
        Perform PCA analysis on features.
        
        Args:
            X: Feature matrix
            n_components: Number of components (default: min of X.shape)
            store: Whether to cache results
            
        Returns:
            OwlFeatureResult with PCA components
        """
        #if not SKLEARN_AVAILABLE:
        return OwlFeatureResult(
            pca_components=np.array([]),
            pca_variance_explained=np.array([]),
            metadata={"error": "sklearn not available"}
        )
            
        if n_components is None:
            n_components = min(X.shape)
            
        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X)
        
        result = OwlFeatureResult(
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
            self._store_to_micromole("pca", result)
            
        return result
    
    def tsne_analysis(
        self,
        X: np.ndarray,
        n_components: int = 2,
        perplexity: float = 30.0,
        store: bool = True
    ) -> OwlFeatureResult:
        """
        Perform t-SNE analysis on features.
        
        Args:
            X: Feature matrix
            n_components: Dimensions for embedding (default: 2)
            perplexity: t-SNE perplexity parameter
            store: Whether to cache results
            
        Returns:
            OwlFeatureResult with t-SNE embedding
        """
        #if not SKLEARN_AVAILABLE:
        return OwlFeatureResult(
            pca_components=np.array([]),
            pca_variance_explained=np.array([]),
            metadata={"error": "sklearn not available"}
        )

        n_samples = X.shape[0]
        perplexity = min(perplexity, n_samples - 1)
        
        tsne = TSNE(n_components=n_components, perplexity=perplexity)
        X_tsne = tsne.fit_transform(X)
        
        result = OwlFeatureResult(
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
            self._store_to_micromole("tsne", result)
            
        return result
    
    def combined_analysis(
        self,
        X: np.ndarray,
        store: bool = True
    ) -> OwlFeatureResult:
        """
        Perform combined PCA + t-SNE analysis.
        
        Args:
            X: Feature matrix
            store: Whether to cache results
            
        Returns:
            OwlFeatureResult with both analyses
        """
        # First PCA to reduce dimensionality
        pca_result = self.pca_analysis(X, n_components=min(10, X.shape[1]), store=False)
        
        # Then t-SNE on PCA-reduced features
        if pca_result.pca_components.shape[1] > 2:
            X_reduced = pca_result.pca_components
        else:
            X_reduced = X
            
        tsne_result = self.tsne_analysis(X_reduced, store=False)
        
        result = OwlFeatureResult(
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
    
    def _store_to_micromole(self, key: str, result: OwlFeatureResult):
        """Store result to micromole if available."""
        if self._stash is not None and OWL_AVAILABLE:
            try:
                import json
                data = {
                    "pca_variance_explained": result.pca_variance_explained.tolist() if len(result.pca_variance_explained) > 0 else [],
                    "metadata": result.metadata
                }
                if result.tsne_embedding is not None:
                    data["tsne_shape"] = result.tsne_embedding.shape
                self._stash.write(f"owl_features_{key}", json.dumps(data))
            except Exception:
                pass
    
    def get_cached(self, key: str) -> Optional[OwlFeatureResult]:
        """Retrieve cached feature analysis."""
        return self._feature_cache.get(key)

    def close(self):
        """Close storage resources."""
        if hasattr(self, '_stash') and self._stash is not None:
            try:
                self._stash.close()
            except Exception:
                pass
            self._stash = None

    def __del__(self):
        """Ensure resources are released on deletion."""
        self.close()


class OwlMethod(Method):
    """
    Owl Method for MindOT Decision Engine.
    
    Provides data-driven option weighting based on Owl evaluation metrics.
    """
    
    def __init__(
        self,
        name: str = "owl_evaluation",
        models: Optional[list[Method]] = None,
        model: Optional[OwlModel] = None,
        features: Optional[OwlFeatureAnalysis] = None
    ):
        """
        Initialize Owl method.
        
        Args:
            name: Name of the method (for MindOT compatibility)
            models: List of models (for MindOT compatibility)
            model: OwlModel instance for evaluation
            features: OwlFeatureAnalysis instance for feature analysis
        """
        super().__init__(name=name, models=models)
        self.model = model or OwlModel()
        self.features = features or OwlFeatureAnalysis()
        
    def weight_options_by_performance(
        self,
        options: list[str],
        performance_data: dict[str, tuple[np.ndarray, np.ndarray]]
    ) -> dict[str, float]:
        """
        Weight options based on historical performance.
        
        Args:
            options: List of option names
            performance_data: Dict mapping option to (y_true, y_pred_proba)
            
        Returns:
            Dict mapping option to weight score
        """
        weights = {}
        
        for option in options:
            if option not in performance_data:
                weights[option] = 0.0
                continue
                
            y_true, y_pred_proba = performance_data[option]
            y_pred = np.argmax(y_pred_proba, axis=1) if y_pred_proba.ndim > 1 else (y_pred_proba > 0.5).astype(int)
            
            result = self.model.evaluate(y_true, y_pred, y_pred_proba, store=False)
            
            # Composite score: higher AUC, lower LogLoss, higher Accuracy, F1
            score = (
                result.auc * 0.3 +
                (1 - min(result.log_loss, 1)) * 0.2 +
                result.accuracy * 0.2 +
                result.f1 * 0.3
            )
            weights[option] = score
            
        # Normalize weights to sum to 1
        total = sum(weights.values())
        if total > 0:
            weights = {k: v / total for k, v in weights.items()}
            
        return weights
    
    def select_best_option(
        self,
        options: list[str],
        performance_data: dict[str, tuple[np.ndarray, np.ndarray]]
    ) -> str:
        """
        Select best option based on performance.
        
        Args:
            options: List of option names
            performance_data: Dict mapping option to (y_true, y_pred_proba)
            
        Returns:
            Name of best option
        """
        weights = self.weight_options_by_performance(options, performance_data)
        return max(weights, key=weights.get)

    def evaluate(self, context: dict) -> "Decision":
        """
        Evaluate method for MindOT Engine compatibility.
        
        Args:
            context: Dict with target, options, criteria, data, etc.
            
        Returns:
            Decision object with evaluation results
        """
        from mindot.core import Decision
        
        target = context.get("target", "general")
        options = context.get("options", [])
        criteria = context.get("criteria", [])
        data = context.get("data", {})
        
        # Handle importance_evaluation and tool_suitability targets
        if target in ("importance_evaluation", "tool_suitability"):
            return self._evaluate_importance_or_suitability(context)
        
        # Handle owl_features target
        if target == "owl_features":
            return self._evaluate_features(context)
        
        # Default: weight options by performance data
        if data and options:
            performance_data = {}
            for opt in options:
                if opt in data:
                    # Data format: {option: {"y_true": [...], "y_pred_proba": [...]}}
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
                    explanation=f"Owl evaluation selected {best_option} based on AUC/LogLoss metrics",
                    reasoning={"method": "owl_evaluation", "weights": weights}
                )
        
        # Fallback: return first option or undecided
        outcome = options[0].get("name", "undecided") if options else "undecided"
        return Decision(outcome=outcome, confidence=0.5, explanation="No performance data available")

    def _evaluate_importance_or_suitability(self, context: dict) -> "Decision":
        """Evaluate importance or tool suitability."""
        from mindot.core import Decision
        
        target = context.get("target", "")
        content = context.get("content", context.get("task", ""))
        options = context.get("options", [])
        
        # Extract criteria and weights
        criteria = context.get("criteria", [])
        weights = {c.get("name", "default"): c.get("weight", 0.5) for c in criteria}
        
        # Simple heuristic-based evaluation
        # In production, this would use actual ML models
        risk_weight = weights.get("risk", 0.5)
        
        # Determine outcome based on content analysis
        content_lower = content.lower()
        
        if target == "importance_evaluation":
            # For importance: higher risk = higher importance = don't auto-move
            is_risky = any(word in content_lower for word in ["delete", "remove", "drop", "truncate", "shutdown", "kill"])
            is_reversible = any(word in content_lower for word in ["create", "add", "new", "enable", "start"])
            
            if is_risky and not is_reversible:
                outcome = "ask_user"
                confidence = 0.8
            elif is_reversible:
                outcome = "auto_move"
                confidence = 0.7
            else:
                outcome = "ask_user"
                confidence = 0.5
                
        elif target == "tool_suitability":
            # For tool suitability: coding tasks = use wiggum
            is_coding = any(word in content_lower for word in ["code", "implement", "fix", "bug", "refactor", "test"])
            is_testable = any(word in content_lower for word in ["test", "verify", "check"])
            
            if is_coding and is_testable:
                outcome = "use_wiggum"
                confidence = 0.8
            elif is_coding:
                outcome = "use_wiggum"
                confidence = 0.6
            else:
                outcome = "standard_loop"
                confidence = 0.7
        else:
            outcome = "standard_loop"
            confidence = 0.5
        
        explanation = f"{target} determined {outcome} based on content analysis"
        
        return Decision(
            outcome=outcome,
            confidence=confidence,
            explanation=explanation,
            reasoning={"method": "owl_evaluation", "target": target, "content": content}
        )

    def _evaluate_features(self, context: dict) -> "Decision":
        """Evaluate features using PCA/t-SNE."""
        from mindot.core import Decision
        
        data = context.get("data", {})
        features = context.get("features", [])
        
        if not features or not data:
            return Decision(
                outcome="no_features",
                confidence=0.0,
                explanation="No feature data provided for analysis"
            )
        
        # Use OwlFeatureAnalysis
        feature_result = self.features.analyze(data, n_components=2)
        
        return Decision(
            outcome="features_analyzed",
            confidence=0.8,
            explanation=f"Analyzed {len(features)} features using PCA/t-SNE",
            reasoning={"method": "owl_features", "n_features": len(features)},
            metadata={"feature_result": feature_result.to_dict() if hasattr(feature_result, 'to_dict') else {}}
        )


# Backwards compatibility
__all__ = [
    "OwlEvaluationResult",
    "OwlFeatureResult", 
    "OwlModel",
    "OwlFeatureAnalysis",
    "OwlMethod",
    "OWL_AVAILABLE",
]
