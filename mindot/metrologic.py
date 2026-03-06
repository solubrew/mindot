# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name: Metrologic Integration Module
	description: >
		Standalone integration of Metrologic analytics capabilities into MindOT decision engine.
		Provides technical indicators, statistical analysis, and trend detection.
		Uses pandas_ta and sklearn directly - no external metrologic package dependency.
	version: 0.0.0.0.0.2
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from typing import Dict, Any, List, Optional, Callable
from abc import ABC, abstractmethod
import datetime as dt

# ======================================3rd Party Library Modules=====================================================||
try:
	import numpy as np
	METROLOGIC_DEPS_AVAILABLE = True
except ImportError:
	METROLOGIC_DEPS_AVAILABLE = False
	np = None

# Try to import pandas_ta for technical analysis
try:
	import pandas_ta as ta
	PANDAS_TA_AVAILABLE = True
except ImportError:
	PANDAS_TA_AVAILABLE = False
	ta = None

# Try to import sklearn for ML
try:
	from sklearn.cluster import KMeans
	from sklearn.linear_model import LinearRegression
	SKLEARN_AVAILABLE = True
except ImportError:
	SKLEARN_AVAILABLE = False
	KMeans = None
	LinearRegression = None

# ======================================MindOT Core Modules==========================================================||
from mindot.core import Model, Method, Decision

# ====================================================================================================================||


class MetrologicModel(Model):
	"""
	A MindOT Model that uses Metrologic analytics capabilities for 
	technical analysis and statistical evaluation.
	
	Standalone implementation using pandas_ta and sklearn - no external metrologic package required.
	"""
	def __init__(self, name: str = "metrologic_model", data: Optional[Dict[str, Any]] = None):
		super().__init__(name)
		self.data = data or {}
		self._results_cache: Dict[str, Any] = {}

	def set_data(self, data: Dict[str, Any]):
		"""
		Set the data for this model.
		
		Args:
			data: Dictionary containing:
				- 'values': List of numeric values
				- 'prices': Dict with 'open', 'high', 'low', 'close' for technical analysis
		"""
		self.data = data
		self._results_cache = {}

	def predict(self, input_data: Any) -> Any:
		"""
		Uses Metrologic methods to analyze data and provide predictions.
		"""
		if not METROLOGIC_DEPS_AVAILABLE:
			return {"error": "Metrologic dependencies not available"}
		
		# If input_data is a query string, return cached results
		if isinstance(input_data, str):
			if input_data in self._results_cache:
				return {"result": input_data, "value": self._results_cache[input_data]}
			return {"available_results": list(self._results_cache.keys())}
		
		# If input_data is a dict with 'query', analyze
		if isinstance(input_data, dict):
			query = input_data.get("query", "")
			
			if query == "statistical_analysis":
				return self._statistical_analysis()
			elif query == "technical_indicators":
				return self._technical_indicators()
			elif query == "trend_analysis":
				return self._trend_analysis()
		
		return {"error": "Invalid input for MetrologicModel"}

	def _statistical_analysis(self) -> Dict[str, Any]:
		"""
		Perform statistical analysis on the data.
		"""
		if not METROLOGIC_DEPS_AVAILABLE:
			return {"error": "Dependencies unavailable"}
		
		values = self.data.get("values", [])
		
		if not values:
			return {"error": "No values provided"}
		
		arr = np.array(values)
		
		results = {
			"count": len(arr),
			"mean": float(np.mean(arr)),
			"std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
			"min": float(np.min(arr)),
			"max": float(np.max(arr)),
			"median": float(np.median(arr)),
			"range": float(np.max(arr) - np.min(arr)),
			"q1": float(np.percentile(arr, 25)),
			"q3": float(np.percentile(arr, 75)),
			"iqr": float(np.percentile(arr, 75) - np.percentile(arr, 25)),
		}
		
		# Coefficient of variation
		if results["mean"] != 0:
			results["coefficient_of_variation"] = (results["std"] / results["mean"]) * 100
		
		self._results_cache["statistical_analysis"] = results
		return results

	def _technical_indicators(self) -> Dict[str, Any]:
		"""
		Calculate technical indicators using pandas_ta.
		"""
		if not PANDAS_TA_AVAILABLE:
			return {"error": "pandas_ta not available for technical analysis"}
		
		prices = self.data.get("prices", {})
		close = prices.get("close", [])
		
		if not close or len(close) < 2:
			return {"error": "Insufficient price data"}
		
		import pandas as pd
		df = pd.DataFrame({"close": close})
		
		results = {}
		
		# SMA (Simple Moving Average)
		try:
			df["sma_20"] = ta.sma(df["close"], length=20)
			df["sma_50"] = ta.sma(df["close"], length=50)
			results["sma"] = {
				"sma_20": float(df["sma_20"].iloc[-1]) if not pd.isna(df["sma_20"].iloc[-1]) else None,
				"sma_50": float(df["sma_50"].iloc[-1]) if not pd.isna(df["sma_50"].iloc[-1]) else None,
			}
		except:
			pass
		
		# EMA (Exponential Moving Average)
		try:
			df["ema_12"] = ta.ema(df["close"], length=12)
			df["ema_26"] = ta.ema(df["close"], length=26)
			results["ema"] = {
				"ema_12": float(df["ema_12"].iloc[-1]) if not pd.isna(df["ema_12"].iloc[-1]) else None,
				"ema_26": float(df["ema_26"].iloc[-1]) if not pd.isna(df["ema_26"].iloc[-1]) else None,
			}
		except:
			pass
		
		# RSI (Relative Strength Index)
		try:
			df["rsi"] = ta.rsi(df["close"], length=14)
			rsi_val = df["rsi"].iloc[-1]
			results["rsi"] = {
				"value": float(rsi_val) if not pd.isna(rsi_val) else None,
				"signal": "oversold" if rsi_val < 30 else "overbought" if rsi_val > 70 else "neutral"
			}
		except:
			pass
		
		# MACD
		try:
			macd = ta.macd(df["close"])
			if macd is not None and len(macd) > 0:
				results["macd"] = {
					"value": float(macd.iloc[-1, 0]) if not pd.isna(macd.iloc[-1, 0]) else None,
					"signal": float(macd.iloc[-1, 1]) if not pd.isna(macd.iloc[-1, 1]) else None,
					"histogram": float(macd.iloc[-1, 2]) if not pd.isna(macd.iloc[-1, 2]) else None,
				}
		except:
			pass
		
		# Bollinger Bands
		try:
			bbands = ta.bbands(df["close"], length=20)
			if bbands is not None and len(bbands) > 0:
				results["bollinger_bands"] = {
					"lower": float(bbands.iloc[-1, 0]) if not pd.isna(bbands.iloc[-1, 0]) else None,
					"middle": float(bbands.iloc[-1, 1]) if not pd.isna(bbands.iloc[-1, 1]) else None,
					"upper": float(bbands.iloc[-1, 2]) if not pd.isna(bbands.iloc[-1, 2]) else None,
				}
		except:
			pass
		
		self._results_cache["technical_indicators"] = results
		return results

	def _trend_analysis(self) -> Dict[str, Any]:
		"""
		Analyze trend direction and strength.
		"""
		values = self.data.get("values", [])
		
		if not values or len(values) < 2:
			return {"error": "Insufficient data for trend analysis"}
		
		arr = np.array(values)
		
		# Simple linear trend
		x = np.arange(len(arr))
		slope, intercept = np.polyfit(x, arr, 1)
		
		# Trend direction
		if slope > 0:
			direction = "uptrend"
		elif slope < 0:
			direction = "downtrend"
		else:
			direction = "sideways"
		
		# Trend strength (R-squared)
		y_pred = slope * x + intercept
		ss_res = np.sum((arr - y_pred) ** 2)
		ss_tot = np.sum((arr - np.mean(arr)) ** 2)
		r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
		
		results = {
			"direction": direction,
			"slope": float(slope),
			"r_squared": float(r_squared),
			"strength": "strong" if abs(r_squared) > 0.7 else "moderate" if abs(r_squared) > 0.4 else "weak"
		}
		
		self._results_cache["trend_analysis"] = results
		return results


class MetrologicMethod(Method):
	"""
	A MindOT Method that uses Metrologic analytics for time-series decisions.
	Provides trend detection and technical analysis for option evaluation.
	"""
	def __init__(self, name: str = "metrologic_method", models: Optional[List[Model]] = None):
		super().__init__(name, models)
		self._analysis_type: str = "trend"

	def set_analysis_type(self, analysis_type: str):
		"""
		Set the type of analysis to perform.
		
		Args:
			analysis_type: One of 'trend', 'technical', 'statistical'
		"""
		self._analysis_type = analysis_type

	def evaluate(self, context: Dict[str, Any]) -> Any:
		"""
		Evaluate options using Metrologic methods.
		
		Context expected:
			- 'options': List of options to evaluate
			- 'data': Optional data for analysis
		"""
		options = context.get("options", [])
		data = context.get("data", {})
		
		if not options:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="No options provided for evaluation"
			)
		
		# Get data from models
		analysis_result = {}
		if data:
			# Create a temporary model for analysis
			temp_model = MetrologicModel("temp_analysis", data)
			if self._analysis_type == "trend":
				analysis_result = temp_model._trend_analysis()
			elif self._analysis_type == "technical":
				analysis_result = temp_model._technical_indicators()
			elif self._analysis_type == "statistical":
				analysis_result = temp_model._statistical_analysis()
		
		# Score options based on analysis
		scored_options = self._score_options(options, analysis_result)
		
		# Get best option
		best = scored_options[0] if scored_options else None
		
		explanation = f"MetrologicMethod analyzed {len(options)} options using {self._analysis_type} analysis"
		if analysis_result:
			explanation += f" (trend: {analysis_result.get('direction', 'unknown')})"
		
		return Decision(
			outcome=best,
			confidence=0.7,
			explanation=explanation,
			reasoning={
				"method": self.name,
				"analysis_type": self._analysis_type,
				"analysis_result": analysis_result,
				"scored_options": scored_options[:5]
			},
			metadata={
				"num_options": len(options),
				"analysis_type": self._analysis_type
			}
		)

	def _score_options(self, options: List[Dict], analysis: Dict[str, Any]) -> List[Dict]:
		"""
		Score options based on analysis results.
		"""
		if not analysis:
			return sorted(options, key=lambda x: x.get("score", 0), reverse=True)
		
		# Use trend direction to adjust scores
		direction = analysis.get("direction", "sideways")
		trend_strength = analysis.get("r_squared", 0)
		
		scored = []
		for opt in options:
			base_score = opt.get("score", 0.5)
			
			# Adjust based on trend alignment
			alignment = opt.get("trend_alignment", "neutral")
			if direction == "uptrend" and alignment == "long":
				adjusted = base_score * (1 + trend_strength * 0.5)
			elif direction == "downtrend" and alignment == "short":
				adjusted = base_score * (1 + trend_strength * 0.5)
			else:
				adjusted = base_score
			
			scored.append({**opt, "adjusted_score": adjusted})
		
		return sorted(scored, key=lambda x: x.get("adjusted_score", 0), reverse=True)


class StatisticalAnalyzer:
	"""
	Standalone statistical analysis class.
	Provides descriptive statistics for decision context.
	"""
	def __init__(self):
		self._results = {}

	def analyze(self, values: List[float]) -> Dict[str, Any]:
		"""
		Perform comprehensive statistical analysis.
		
		Args:
			values: List of numeric values
		
		Returns:
			Statistical analysis results
		"""
		if not METROLOGIC_DEPS_AVAILABLE:
			return {"error": "numpy required"}
		
		if not values:
			return {"error": "No values provided"}
		
		arr = np.array(values)
		
		results = {
			"descriptive": {
				"count": len(arr),
				"mean": float(np.mean(arr)),
				"median": float(np.median(arr)),
				"mode": float(np.argmax(np.bincount(arr.astype(int)))) if arr.dtype in [np.int32, np.int64] else None,
				"std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
				"min": float(np.min(arr)),
				"max": float(np.max(arr)),
				"range": float(np.max(arr) - np.min(arr)),
			},
			"percentiles": {
				"q1": float(np.percentile(arr, 25)),
				"q2": float(np.percentile(arr, 50)),
				"q3": float(np.percentile(arr, 75)),
				"iqr": float(np.percentile(arr, 75) - np.percentile(arr, 25)),
			},
			"distribution": {
				"skewness": float(self._skewness(arr)),
				"kurtosis": float(self._kurtosis(arr)),
			}
		}
		
		# Coefficient of variation
		if results["descriptive"]["mean"] != 0:
			results["descriptive"]["cv"] = (results["descriptive"]["std"] / results["descriptive"]["mean"]) * 100
		
		self._results = results
		return results

	def _skewness(self, arr: np.ndarray) -> float:
		"""Calculate skewness."""
		if len(arr) < 3:
			return 0.0
		mean = np.mean(arr)
		std = np.std(arr, ddof=1)
		if std == 0:
			return 0.0
		return float(np.mean(((arr - mean) / std) ** 3))

	def _kurtosis(self, arr: np.ndarray) -> float:
		"""Calculate kurtosis."""
		if len(arr) < 4:
			return 0.0
		mean = np.mean(arr)
		std = np.std(arr, ddof=1)
		if std == 0:
			return 0.0
		return float(np.mean(((arr - mean) / std) ** 4)) - 3.0


# ====================================================================================================================||
# Factory functions for easy instantiation
# ====================================================================================================================||

def create_metrologic_model(name: str = "metrologic_model", data: Optional[Dict] = None) -> MetrologicModel:
	"""
	Create a MetrologicModel instance.
	
	Args:
		name: Model name
		data: Optional data for analysis
	
	Returns:
		MetrologicModel instance
	"""
	return MetrologicModel(name, data)


def create_metrologic_method(name: str = "metrologic_decision", models: Optional[List[Model]] = None) -> MetrologicMethod:
	"""
	Create a MetrologicMethod instance.
	
	Args:
		name: Method name
		models: Optional list of models
	
	Returns:
		MetrologicMethod instance
	"""
	return MetrologicMethod(name, models)


# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
