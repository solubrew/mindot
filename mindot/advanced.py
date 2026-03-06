"""
Advanced Decision Methods for MindOT Decision Engine

Combines Owl and Metrologic for enhanced decision-making.
Uses micromole for in-process data storage and results collection.

Dependency Chain:
    sklearn → owl → micromole → pycurity → squirl → falcon
                    ↓
          (data storage for large datasets + results)
"""

from typing import Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import pandas as pd

# Import the base methods
from mindot.owl import OwlModel, OwlFeatureAnalysis, OwlMethod
from mindot.metrologic import MetrologicModel, MetrologicMethod, StatisticalAnalyzer

# Try to import micromole for storage (optional dependency)
try:
    from micromole import MicroStash
    MICROMOLE_AVAILABLE = True
except ImportError:
    MICROMOLE_AVAILABLE = False


class EnsembleVoting(Enum):
    """Ensemble voting strategies."""
    WEIGHTED = "weighted"  # Weight by confidence scores
    UNANIMOUS = "unanimous"  # All must agree
    MAJORITY = "majority"  # >50% wins
    STRONGEST = "strongest"  # Highest confidence wins


@dataclass
class AdvancedDecisionResult:
    """Result of advanced decision analysis."""
    recommended_option: str
    option_scores: dict[str, float]
    confidence: float
    reasoning: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


@dataclass
class EnsembleResult:
    """Result of ensemble voting."""
    winning_option: str
    vote_counts: dict[str, int]
    total_votes: int
    confidence: float
    voting_method: str


class AdvancedDecisionMethod:
    """
    Advanced Decision Method combining Owl and Metrologic.
    
    Uses data-driven evaluation (Owl) and trend analysis (Metrologic)
    for comprehensive decision-making.
    """
    
    def __init__(self):
        """Initialize advanced decision method."""
        self.owl = OwlMethod()
        self.metrologic = MetrologicMethod()
        self.stats = StatisticalAnalyzer()
        
    def evaluate_with_context(
        self,
        options: list[str],
        performance_data: dict[str, tuple[np.ndarray, np.ndarray]],
        trend_data: Optional[pd.DataFrame] = None,
        weights: Optional[dict[str, float]] = None
    ) -> AdvancedDecisionResult:
        """
        Evaluate options with both performance and trend context.
        
        Args:
            options: List of option names
            performance_data: Dict mapping option to (y_true, y_pred_proba)
            trend_data: Optional DataFrame with trend data
            weights: Optional weights for each factor
            
        Returns:
            AdvancedDecisionResult with evaluation
        """
        if weights is None:
            weights = {"performance": 0.7, "trend": 0.3}
            
        # Get performance scores from Owl
        perf_weights = self.owl.weight_options_by_performance(options, performance_data)
        
        # Get trend scores from Metrologic
        trend_scores = {}
        if trend_data is not None:
            for option in options:
                trend_score = self.metrologic.get_trend_score(trend_data)
                trend_scores[option] = trend_score
        else:
            # If no trend data, use neutral scores
            trend_scores = {option: 0.0 for option in options}
            
        # Combine scores
        combined_scores = {}
        for option in options:
            perf = perf_weights.get(option, 0.0)
            trend = trend_scores.get(option, 0.0)
            
            # Normalize trend from [-1, 1] to [0, 1]
            trend_norm = (trend + 1) / 2
            
            score = (
                perf * weights.get("performance", 0.7) +
                trend_norm * weights.get("trend", 0.3)
            )
            combined_scores[option] = score
            
        # Find best option
        best_option = max(combined_scores, key=combined_scores.get)
        confidence = combined_scores[best_option]
        
        # Generate reasoning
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
    ) -> dict[str, Any]:
        """
        Analyze features and trend together.
        
        Args:
            features: Feature matrix
            trend_data: DataFrame with trend data
            labels: Optional labels for supervised analysis
            
        Returns:
            Dict with combined analysis
        """
        # Feature analysis
        feature_result = self.owl.features.combined_analysis(features, store=False)
        
        # Trend analysis
        trend_result = self.metrologic.analyze_context(trend_data)
        
        return {
            "feature_analysis": {
                "pca_variance_explained": feature_result.pca_variance_explained.tolist() if len(feature_result.pca_variance_explained) > 0 else [],
                "has_tsne": feature_result.tsne_embedding is not None,
                "n_features": features.shape[1]
            },
            "trend_analysis": {
                "direction": trend_result["trend"],
                "strength": trend_result["strength"],
                "signal": trend_result["signal"]
            }
        }


class EnsembleDecisionMethod:
    """
    Ensemble Decision Method for MindOT.
    
    Combines multiple decision methods with voting strategies.
    Uses micromole for storing voting history and results.
    """
    
    def __init__(self, storage_name: str = "mindot_ensemble"):
        """
        Initialize ensemble decision method.
        
        Args:
            storage_name: Name for micromole storage instance
        """
        self._storage_name = storage_name
        self._history: list[dict] = []
        
        # Initialize micromole storage if available
        if MICROMOLE_AVAILABLE:
            try:
                self._stash = MicroStash(storage_name)
            except Exception:
                self._stash = None
        else:
            self._stash = None
        
        # Initialize component methods
        self.owl = OwlMethod()
        self.metrologic = MetrologicMethod()
        self.advanced = AdvancedDecisionMethod()
        
    def vote(
        self,
        options: list[str],
        methods: list[str],
        performance_data: Optional[dict[str, tuple[np.ndarray, np.ndarray]]] = None,
        trend_data: Optional[pd.DataFrame] = None,
        voting_method: EnsembleVoting = EnsembleVoting.WEIGHTED,
        weights: Optional[dict[str, float]] = None
    ) -> EnsembleResult:
        """
        Vote on options using multiple methods.
        
        Args:
            options: List of option names
            methods: List of methods to use ('owl', 'metrologic', 'advanced')
            performance_data: Performance data for Owl
            trend_data: Trend data for Metrologic
            voting_method: Voting strategy
            weights: Optional weights per method
            
        Returns:
            EnsembleResult with voting outcome
        """
        if weights is None:
            weights = {m: 1.0 for m in methods}
            
        vote_counts: dict[str, float] = {option: 0.0 for option in options}
        
        for method in methods:
            if method == "owl" and performance_data:
                scores = self.owl.weight_options_by_performance(options, performance_data)
                for option, score in scores.items():
                    vote_counts[option] += score * weights.get(method, 1.0)
                    
            elif method == "metrologic" and trend_data is not None:
                for option in options:
                    score = self.metrologic.get_trend_score(trend_data)
                    # Normalize from [-1, 1] to [0, 1]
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
                    
        # Apply voting strategy
        if voting_method == EnsembleVoting.WEIGHTED:
            # Already weighted - just normalize
            total = sum(vote_counts.values())
            if total > 0:
                vote_counts = {k: v / total for k, v in vote_counts.items()}
            winning_option = max(vote_counts, key=vote_counts.get)
            confidence = vote_counts[winning_option]
            
        elif voting_method == EnsembleVoting.MAJORITY:
            # Convert to integer votes
            int_votes = {k: int(v * 10) for k, v in vote_counts.items()}
            total_votes = sum(int_votes.values())
            # Simple majority
            winning_option = max(int_votes, key=int_votes.get)
            confidence = int_votes[winning_option] / max(total_votes, 1)
            
        elif voting_method == EnsembleVoting.STRONGEST:
            # Highest single score wins
            winning_option = max(vote_counts, key=vote_counts.get)
            confidence = vote_counts[winning_option]
            
        else:
            # UNANIMOUS - require all methods to agree
            # Simplified: just use weighted
            winning_option = max(vote_counts, key=vote_counts.get)
            confidence = vote_counts[winning_option]
            
        result = EnsembleResult(
            winning_option=winning_option,
            vote_counts={k: int(v * 100) for k, v in vote_counts.items()},
            total_votes=len(methods),
            confidence=confidence,
            voting_method=voting_method.value
        )
        
        # Store in history
        self._history.append({
            "options": options,
            "methods": methods,
            "result": result,
            "weights": weights
        })
        
        # Store to micromole
        self._store_to_micromole(result)
        
        return result
    
    def _store_to_micromole(self, result: EnsembleResult):
        """Store result to micromole if available."""
        if self._stash is not None:
            try:
                data = {
                    "winning_option": result.winning_option,
                    "vote_counts": result.vote_counts,
                    "total_votes": result.total_votes,
                    "confidence": float(result.confidence),
                    "voting_method": result.voting_method
                }
                self._stash.write(f"ensemble_vote", data)
            except Exception:
                pass
    
    def get_history(self) -> list[dict]:
        """Get voting history."""
        return self._history
    
    def get_stored_votes(self) -> Optional[list[dict]]:
        """Get stored votes from micromole."""
        if self._stash is not None:
            try:
                return self._stash.read("ensemble_votes_history")
            except Exception:
                return None
        return None
    
    def clear_history(self):
        """Clear voting history."""
        self._history = []


class DecisionAnalyzer:
    """
    Decision Analyzer for MindOT.
    
    Provides comprehensive analysis of decisions with Owl and Metrologic.
    """
    
    def __init__(self):
        """Initialize decision analyzer."""
        self.owl = OwlMethod()
        self.metrologic = MetrologicMethod()
        self.advanced = AdvancedDecisionMethod()
        self.ensemble = EnsembleDecisionMethod()
        
    def full_analysis(
        self,
        options: list[str],
        performance_data: Optional[dict[str, tuple[np.ndarray, np.ndarray]]] = None,
        trend_data: Optional[pd.DataFrame] = None,
        features: Optional[np.ndarray] = None
    ) -> dict[str, Any]:
        """
        Perform full analysis using all available methods.
        
        Args:
            options: List of option names
            performance_data: Performance data for Owl
            trend_data: Trend data for Metrologic
            features: Feature matrix for analysis
            
        Returns:
            Dict with all analysis results
        """
        results = {
            "options": options,
            "methods_used": []
        }
        
        # Owl analysis
        if performance_data:
            owl_scores = self.owl.weight_options_by_performance(options, performance_data)
            results["owl_analysis"] = owl_scores
            results["methods_used"].append("owl")
            
        # Metrologic analysis
        if trend_data is not None:
            trend_scores = {}
            for option in options:
                trend_scores[option] = self.metrologic.get_trend_score(trend_data)
            results["metrologic_analysis"] = trend_scores
            results["methods_used"].append("metrologic")
            
        # Advanced analysis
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
            
        # Feature analysis
        if features is not None:
            feature_result = self.owl.features.combined_analysis(features, store=False)
            results["feature_analysis"] = {
                "pca_variance": feature_result.pca_variance_explained.tolist() if len(feature_result.pca_variance_explained) > 0 else [],
                "n_features": features.shape[1]
            }
            results["methods_used"].append("features")
            
        return results


# Backwards compatibility
__all__ = [
    "EnsembleVoting",
    "AdvancedDecisionResult",
    "EnsembleResult",
    "AdvancedDecisionMethod",
    "EnsembleDecisionMethod",
    "DecisionAnalyzer",
    "MICROMOLE_AVAILABLE"
]
