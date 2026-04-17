# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name:
	description: >
	version: 0.0.0.0.0.0
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
from typing import List, Dict, Any, Optional

# ======================================3rd Party Library Modules=====================================================||
import numpy as np
import pandas as pd

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from mindot.mindot import Method, Decision

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', 'bayesian.yaml')

class BayesianNetwork(Method):
    """
    Bayesian Networks - Probabilistic inference (simplified).
    Uses a mapping of conditions to probabilities of outcomes.
    """
    def __init__(self, name: str, conditional_probs: Dict[str, Dict[Any, float]]):
        super().__init__(name)
        self.conditional_probs = conditional_probs

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        conditional_probs = {
            "evidence_key": { "outcome_a": 0.8, "outcome_b": 0.2 }
        }
        """
        total_probs = {}
        found_evidence = False

        for key, probs in self.conditional_probs.items():
            if key in context:
                found_evidence = True
                evidence_val = context[key]
                # If we have nested mapping for evidence value
                if isinstance(probs.get(evidence_val), dict):
                    effect = probs[evidence_val]
                else:
                    effect = probs # Use the probs directly if evidence is just presence

                for outcome, p in effect.items():
                    total_probs[outcome] = total_probs.get(outcome, 0.0) + p

        if not found_evidence:
            return Decision(outcome=None, confidence=0.0, explanation="No evidence for Bayesian inference.")

        # Normalize and find max
        best_outcome = max(total_probs, key=total_probs.get)
        confidence = total_probs[best_outcome] / sum(total_probs.values())

        return Decision(
            outcome=best_outcome,
            confidence=confidence,
            explanation=f"Probabilistic inference suggests {best_outcome} with {confidence:.2%} confidence.",
            reasoning={"probabilities": total_probs}
        )

class StatisticalAnalyzer:
    """
    Statistical Analysis for MindOT Decision Engine.

    Provides statistical computations using pandas/numpy.
    """

    def __init__(self, storage_name: str = "mindot_stats"):
        """
        Initialize statistical analyzer.

        Args:
            storage_name: Name for micromole storage instance
        """
        self._storage_name = storage_name
        self._stats_cache: dict = {}

        # Try to initialize micromole storage if owl is available
        self._stash = None
        try:
            from owl import MicroStash
            try:
                self._stash = MicroStash(storage_name)
            except Exception:
                pass
        except ImportError:
            pass

    def compute_statistics(
            self,
            data: np.ndarray,
            store: bool = True
    ) -> dict[str, float]:
        """
        Compute basic statistics on data.

        Args:
            data: Array-like data
            store: Whether to cache results

        Returns:
            Dict with statistics
        """
        arr = np.array(data)

        stats = {
            "mean": float(np.mean(arr)),
            "std": float(np.std(arr)),
            "min": float(np.min(arr)),
            "max": float(np.max(arr)),
            "median": float(np.median(arr)),
            "cv": float(np.std(arr) / np.mean(arr)) if np.mean(arr) != 0 else 0.0,
            "q25": float(np.percentile(arr, 25)),
            "q75": float(np.percentile(arr, 75)),
            "n": len(arr)
        }

        if store:
            self._stats_cache["statistics"] = stats
            self._store_to_micromole("statistics", stats)

        return stats

    def compute_returns(
            self,
            prices: pd.Series,
            store: bool = True
    ) -> pd.Series:
        """
        Compute returns from prices.

        Args:
            prices: Series of prices
            store: Whether to cache results

        Returns:
            Series of returns
        """
        returns = prices.pct_change().dropna()

        if store:
            self._stats_cache["returns"] = returns.to_dict()
            self._store_to_micromole("returns", returns.to_dict())

        return returns

    def compute_volatility(
            self,
            returns: pd.Series,
            window: int = 20,
            store: bool = True
    ) -> pd.Series:
        """
        Compute rolling volatility.

        Args:
            returns: Series of returns
            window: Rolling window size
            store: Whether to cache results

        Returns:
            Series of rolling volatility
        """
        volatility = returns.rolling(window=window).std() * np.sqrt(252)

        if store:
            self._stats_cache["volatility"] = volatility.to_dict()

        return volatility

    def _store_to_micromole(self, key: str, data: dict):
        """Store data to micromole if available."""
        if self._stash is not None:
            try:
                import json
                self._stash.write(f"stats_{key}", json.dumps(data))
            except Exception:
                pass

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

# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||