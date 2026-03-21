from typing import Dict, Any
from .core import Method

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


"""
Metrologic Integration for MindOT Decision Engine

Provides technical analysis and financial indicators using pandas_ta.
Uses the actual metrologic package from tuh venv for analytics.

Dependency Chain:
    sklearn → owl → micromole → pycurity → squirl → falcon
                    ↓
          (data storage for large datasets + results)
"""

from typing import Any, Optional
from dataclasses import dataclass, field
import numpy as np
import pandas as pd

from metrologic.analytics import evaluation as metrologic_eval
from metrologic import analytics

METROLOGIC_AVAILABLE = True

import pandas_ta as ta

PANDAS_TA_AVAILABLE = True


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


class MetrologicModel:
    """
    Metrologic Model for MindOT Decision Engine.

    Uses pandas_ta for technical analysis with micromole for data storage.
    """

    def __init__(self, storage_name: str = "mindot_metrologic"):
        """
        Initialize Metrologic model.

        Args:
            storage_name: Name for micromole storage instance
        """
        self._storage_name = storage_name
        self._results_cache: dict = {}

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

    def calculate_indicators(
            self,
            data: pd.DataFrame,
            indicators: Optional[list[str]] = None,
            store: bool = True
    ) -> TechnicalIndicatorResult:
        """
        Calculate technical indicators on price data.

        Args:
            data: DataFrame with 'Open', 'High', 'Low', 'Close', 'Volume' columns
            indicators: List of indicators to calculate (default: all)
            store: Whether to store results in micromole

        Returns:
            TechnicalIndicatorResult with indicator values
        """
        if not PANDAS_TA_AVAILABLE:
            return TechnicalIndicatorResult(
                metadata={"error": "pandas_ta not available"}
            )

        if indicators is None:
            indicators = ['sma', 'ema', 'rsi', 'macd', 'bollinger', 'adx']

        result = TechnicalIndicatorResult(
            metadata={
                "indicators_requested": indicators,
                "data_length": len(data),
                "columns": list(data.columns)
            }
        )

        # Ensure required columns (handle different case conventions)
        close = data['close'] if 'close' in data.columns else data.get('Close')
        high = data['high'] if 'high' in data.columns else data.get('High')
        low = data['low'] if 'low' in data.columns else data.get('Low')
        volume = data['volume'] if 'volume' in data.columns else data.get('Volume')

        if close is None:
            return result

        # Calculate each indicator
        if 'sma' in indicators:
            result.sma = ta.sma(close, length=20)

        if 'ema' in indicators:
            result.ema = ta.ema(close, length=20)

        if 'rsi' in indicators:
            result.rsi = ta.rsi(close, length=14)

        if 'macd' in indicators:
            macd = ta.macd(close, fast=12, slow=26, signal=9)
            if macd is not None:
                result.macd = macd

        if 'bollinger' in indicators:
            bb = ta.bbands(close, length=20, std=2)
            if bb is not None:
                result.bollinger = bb

        if 'adx' in indicators:
            if high is not None and low is not None:
                result.adx = ta.adx(high, low, close, length=14)

        if store:
            self._cache_result("indicators", result)
            self._store_to_micromole("indicators", result)

        return result

    def analyze_trend(
            self,
            data,
            store: bool = True
    ) -> TrendSignal:
        """
        Analyze trend direction and strength.

        Args:
            data: DataFrame with price data OR list of numerical values
            store: Whether to store results in micromole

        Returns:
            TrendSignal with direction, strength, and confidence
        """
        # Handle list input by converting to DataFrame
        if isinstance(data, (list, np.ndarray)):
            data = pd.DataFrame({'close': data})

        close = data['close'] if 'close' in data.columns else data.get('Close')
        high = data['high'] if 'high' in data.columns else data.get('High')
        low = data['low'] if 'low' in data.columns else data.get('Low')

        if close is None or len(close) < 20:
            return TrendSignal(
                direction="sideways",
                strength=0.0,
                confidence=0.0,
                signals=["insufficient_data"]
            )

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
        bullish_count = sum(1 for s in signals if 'bullish' in s or 'oversold' in s)
        bearish_count = sum(1 for s in signals if 'bearish' in s or 'overbought' in s)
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
                "data_length": len(close)
            }
        )

        if store:
            self._cache_result("trend", result)
            self._store_to_micromole("trend", result)

        return result

    def generate_signals(
            self,
            data: pd.DataFrame,
            store: bool = True
    ) -> dict[str, Any]:
        """
        Generate BUY/SELL/HOLD signals.

        Args:
            data: DataFrame with price data
            store: Whether to store results in micromole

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
            "metadata": {
                **trend.metadata,
                **indicators.metadata
            }
        }

        if store:
            self._cache_result("signals", result)
            self._store_to_micromole("signals", result)

        return result

    def _cache_result(self, key: str, result: Any):
        """Cache result in memory."""
        self._results_cache[key] = result

    def _store_to_micromole(self, key: str, result: Any):
        """Store result to micromole if available."""
        if self._stash is not None:
            try:
                import json
                # Convert result to storable format
                if isinstance(result, TrendSignal):
                    data = {
                        "direction": result.direction,
                        "strength": float(result.strength),
                        "confidence": float(result.confidence),
                        "signals": result.signals,
                        "metadata": result.metadata
                    }
                else:
                    data = result if isinstance(result, dict) else {"result": str(result)}
                self._stash.write(f"metrologic_{key}", json.dumps(data))
            except Exception:
                pass  # Silently fail if storage unavailable

    def get_cached(self, key: str) -> Optional[Any]:
        """Retrieve cached result."""
        return self._results_cache.get(key)

    def get_stored(self, key: str) -> Optional[dict]:
        """Retrieve result from micromole storage."""
        if self._stash is not None:
            try:
                import json
                data = self._stash.read(f"metrologic_{key}")
                if data:
                    return json.loads(data)
            except Exception:
                return None
        return None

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


from mindot.core import Method, Decision


class MetrologicMethod(Method):
    """
    Metrologic Method for MindOT Decision Engine.

    Provides time-series analysis for decision context.
    """

    def __init__(
            self,
            name: str = "metrologic_indicators",
            models: Optional[list] = None,
            model: Optional[MetrologicModel] = None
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
                reasoning=analysis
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
            "indicators": signals["signals"]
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


# Backwards compatibility
__all__ = [
    "TechnicalIndicatorResult",
    "TrendSignal",
    "MetrologicModel",
    "MetrologicMethod",
    "StatisticalAnalyzer",
    "METROLOGIC_AVAILABLE",
    "PANDAS_TA_AVAILABLE"
]
