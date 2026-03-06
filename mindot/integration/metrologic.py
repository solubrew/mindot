# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name: Metrologic Integration Module
	description: >
		Integration of Metrologic technical analysis capabilities into MindOT decision engine
		Provides trend analysis, technical indicators, and financial calculations
	version: 0.0.0.0.0.1
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from typing import Dict, Any, List, Optional
from datetime import datetime
from abc import ABC, abstractmethod

# ======================================3rd Party Library Modules=====================================================||
try:
	import numpy as np
	METROLOGIC_AVAILABLE = True
except ImportError:
	METROLOGIC_AVAILABLE = False
	np = None

# ======================================MindOT Core Modules==========================================================||
from ..core import Model, Method, Decision

# ====================================================================================================================||


class MetrologicModel(Model):
	"""
	A MindOT Model that uses Metrologic technical analysis capabilities.
	Provides trend analysis, signals, and technical indicator calculations.
	"""
	def __init__(self, name: str, price_data: Optional[Dict[str, Any]] = None):
		super().__init__(name)
		self.price_data = price_data or {}
		self._indicators_cache: Dict[str, Any] = {}
		self._signals_cache: List[Dict[str, Any]] = []

	def set_price_data(self, data: Dict[str, Any]):
		"""
		Set price/time-series data for analysis.
		
		Args:
			data: Dictionary containing:
				- 'close': List of closing prices
				- 'open': List of opening prices (optional)
				- 'high': List of high prices (optional)
				- 'low': List of low prices (optional)
				- 'volume': List of volumes (optional)
				- 'timestamps': List of timestamps (optional)
		"""
		self.price_data = data
		self._indicators_cache = {}
		self._signals_cache = []

	def predict(self, input_data: Any) -> Any:
		"""
		Uses Metrologic methods to analyze time-series and provide predictions.
		"""
		if not METROLOGIC_AVAILABLE:
			return {"error": "Metrologic dependencies not available"}
		
		# If input_data is a query string
		if isinstance(input_data, str):
			if input_data in self._indicators_cache:
				return {"indicator": input_data, "value": self._indicators_cache[input_data]}
			return {"available_indicators": list(self._indicators_cache.keys())}
		
		# If input_data is a dict
		if isinstance(input_data, dict):
			query = input_data.get("query", "")
			
			if query == "calculate_indicators":
				return self._calculate_all_indicators()
			elif query == "get_signals":
				return {"signals": self._signals_cache}
			elif query == "analyze_trend":
				return self._analyze_trend()
		
		return {"error": "Invalid input for MetrologicModel"}

	def _ensure_numpy(self) -> bool:
		"""Ensure numpy is available."""
		return METROLOGIC_AVAILABLE and np is not None

	def _calculate_all_indicators(self) -> Dict[str, Any]:
		"""
		Calculate all available technical indicators.
		"""
		if not self._ensure_numpy():
			return {"error": "NumPy not available"}
		
		close = self.price_data.get("close", [])
		if not close:
			return {"error": "No price data available"}
		
		close_array = np.array(close)
		results = {}
		
		# SMA - Simple Moving Average
		results["sma"] = self._sma(close_array)
		
		# EMA - Exponential Moving Average
		results["ema"] = self._ema(close_array)
		
		# RSI - Relative Strength Index
		results["rsi"] = self._rsi(close_array)
		
		# Bollinger Bands
		results["bollinger_bands"] = self._bollinger_bands(close_array)
		
		# MACD
		results["macd"] = self._macd(close_array)
		
		# Trend analysis
		results["trend"] = self._analyze_trend()
		
		self._indicators_cache = results
		return results

	def _sma(self, data: np.ndarray, short_period: int = 50, long_period: int = 200) -> Dict[str, Any]:
		"""
		Calculate Simple Moving Average.
		"""
		if len(data) < long_period:
			return {"error": "Insufficient data for SMA calculation"}
		
		short_sma = self._calculate_sma(data, short_period)
		long_sma = self._calculate_sma(data, long_period)
		
		return {
			"short_period": short_period,
			"short_value": float(short_sma[-1]) if len(short_sma) > 0 else None,
			"long_period": long_period,
			"long_value": float(long_sma[-1]) if len(long_sma) > 0 else None,
			"crossover": self._detect_crossover(short_sma, long_sma)
		}

	def _calculate_sma(self, data: np.ndarray, period: int) -> np.ndarray:
		"""Calculate SMA using convolution."""
		if len(data) < period:
			return np.array([])
		return np.convolve(data, np.ones(period)/period, mode='valid')

	def _ema(self, data: np.ndarray, short_period: int = 12, long_period: int = 26) -> Dict[str, Any]:
		"""
		Calculate Exponential Moving Average.
		"""
		if len(data) < long_period:
			return {"error": "Insufficient data for EMA calculation"}
		
		short_ema = self._calculate_ema(data, short_period)
		long_ema = self._calculate_ema(data, long_period)
		
		return {
			"short_period": short_period,
			"short_value": float(short_ema[-1]) if len(short_ema) > 0 else None,
			"long_period": long_period,
			"long_value": float(long_ema[-1]) if len(long_ema) > 0 else None,
			"crossover": self._detect_crossover(short_ema, long_ema)
		}

	def _calculate_ema(self, data: np.ndarray, period: int) -> np.ndarray:
		"""Calculate EMA."""
		if len(data) < period:
			return np.array([])
		
		multiplier = 2.0 / (period + 1)
		ema = np.zeros(len(data) - period + 1)
		ema[0] = np.mean(data[:period])
		
		for i in range(1, len(ema)):
			ema[i] = (data[period + i - 1] - ema[i-1]) * multiplier + ema[i-1]
		
		return ema

	def _rsi(self, data: np.ndarray, period: int = 14) -> Dict[str, Any]:
		"""
		Calculate Relative Strength Index.
		"""
		if len(data) < period + 1:
			return {"error": "Insufficient data for RSI calculation"}
		
		deltas = np.diff(data)
		gains = np.where(deltas > 0, deltas, 0)
		losses = np.where(deltas < 0, -deltas, 0)
		
		avg_gain = np.mean(gains[:period])
		avg_loss = np.mean(losses[:period])
		
		rs_values = []
		for i in range(period, len(gains)):
			avg_gain = (avg_gain * (period - 1) + gains[i]) / period
			avg_loss = (avg_loss * (period - 1) + losses[i]) / period
			if avg_loss == 0:
				rs_values.append(100)
			else:
				rs = avg_gain / avg_loss
				rs_values.append(100 - (100 / (1 + rs)))
		
		current_rsi = rs_values[-1] if rs_values else 50
		
		return {
			"period": period,
			"current_value": float(current_rsi),
			"signal": "oversold" if current_rsi < 30 else "overbought" if current_rsi > 70 else "neutral",
			"history": rs_values[-10:] if len(rs_values) > 10 else rs_values
		}

	def _bollinger_bands(self, data: np.ndarray, period: int = 20, std_dev: float = 2.0) -> Dict[str, Any]:
		"""
		Calculate Bollinger Bands.
		"""
		if len(data) < period:
			return {"error": "Insufficient data for Bollinger Bands"}
		
		sma = self._calculate_sma(data, period)
		if len(sma) == 0:
			return {"error": "Insufficient data"}
		
		# Calculate standard deviation
		std = np.std(data[-period:])
		
		return {
			"period": period,
			"upper_band": float(sma[-1] + std_dev * std),
			"middle_band": float(sma[-1]),
			"lower_band": float(sma[-1] - std_dev * std),
			"current_position": "above" if data[-1] > sma[-1] else "below"
		}

	def _macd(self, data: np.ndarray, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, Any]:
		"""
		Calculate MACD (Moving Average Convergence Divergence).
		"""
		if len(data) < slow:
			return {"error": "Insufficient data for MACD calculation"}
		
		fast_ema = self._calculate_ema(data, fast)
		slow_ema = self._calculate_ema(data, slow)
		
		if len(fast_ema) == 0 or len(slow_ema) == 0:
			return {"error": "Insufficient data"}
		
		# Align the arrays
		macd_line = fast_ema[-len(slow_ema):] - slow_ema
		
		# Signal line (EMA of MACD)
		signal_line = self._calculate_ema(macd_line, signal) if len(macd_line) >= signal else []
		
		# Histogram
		histogram = macd_line - signal_line if len(signal_line) > 0 else macd_line
		
		return {
			"macd_line": float(macd_line[-1]) if len(macd_line) > 0 else None,
			"signal_line": float(signal_line[-1]) if len(signal_line) > 0 else None,
			"histogram": float(histogram[-1]) if len(histogram) > 0 else None,
			"crossover": "bullish" if len(macd_line) > 1 and macd_line[-1] > signal_line[-1] and macd_line[-2] <= signal_line[-2] else "bearish" if len(macd_line) > 1 else "none"
		}

	def _detect_crossover(self, series1: np.ndarray, series2: np.ndarray) -> str:
		"""
		Detect if two series have crossed over.
		"""
		if len(series1) < 2 or len(series2) < 2:
			return "none"
		
		# Align lengths
		min_len = min(len(series1), len(series2))
		s1, s2 = series1[-min_len:], series2[-min_len:]
		
		if s1[-1] > s2[-1] and s1[-2] <= s2[-2]:
			return "bullish"  # Series 1 crossed above Series 2
		elif s1[-1] < s2[-1] and s1[-2] >= s2[-2]:
			return "bearish"  # Series 1 crossed below Series 2
		elif s1[-1] > s2[-1]:
			return "above"
		elif s1[-1] < s2[-1]:
			return "below"
		return "none"

	def _analyze_trend(self) -> Dict[str, Any]:
		"""
		Analyze overall trend direction.
		"""
		if not self._ensure_numpy():
			return {"error": "NumPy not available"}
		
		close = self.price_data.get("close", [])
		if len(close) < 2:
			return {"error": "Insufficient data for trend analysis"}
		
		close_array = np.array(close)
		
		# Linear regression for trend
		x = np.arange(len(close_array))
		coeffs = np.polyfit(x, close_array, 1)
		slope = float(coeffs[0])
		
		# Determine trend
		percent_change = ((close_array[-1] - close_array[0]) / close_array[0]) * 100
		
		trend = "sideways"
		if slope > 0:
			trend = "bullish" if percent_change > 5 else "slightly_bullish"
		elif slope < 0:
			trend = "bearish" if percent_change < -5 else "slightly_bearish"
		
		return {
			"direction": trend,
			"slope": slope,
			"percent_change": float(percent_change),
			"strength": abs(percent_change)
		}

	def generate_signals(self) -> List[Dict[str, Any]]:
		"""
		Generate trading signals based on all indicators.
		"""
		if not self._indicators_cache:
			self._calculate_all_indicators()
		
		signals = []
		
		# RSI signals
		rsi = self._indicators_cache.get("rsi", {})
		if "current_value" in rsi:
			if rsi["current_value"] < 30:
				signals.append({"type": "RSI", "signal": "BUY", "reason": "Oversold condition"})
			elif rsi["current_value"] > 70:
				signals.append({"type": "RSI", "signal": "SELL", "reason": "Overbought condition"})
		
		# MACD signals
		macd = self._indicators_cache.get("macd", {})
		if macd.get("crossover") == "bullish":
			signals.append({"type": "MACD", "signal": "BUY", "reason": "Bullish crossover"})
		elif macd.get("crossover") == "bearish":
			signals.append({"type": "MACD", "signal": "SELL", "reason": "Bearish crossover"})
		
		# Bollinger Band signals
		bb = self._indicators_cache.get("bollinger_bands", {})
		if "current_position" in bb:
			if bb["current_position"] == "below":
				signals.append({"type": "Bollinger", "signal": "BUY", "reason": "Near lower band"})
			elif bb["current_position"] == "above":
				signals.append({"type": "Bollinger", "signal": "SELL", "reason": "Near upper band"})
		
		# Trend signals
		trend = self._indicators_cache.get("trend", {})
		if "direction" in trend:
			signals.append({"type": "Trend", "signal": trend["direction"].upper(), "reason": f"Trend is {trend['direction']}"})
		
		self._signals_cache = signals
		return signals


class MetrologicMethod(Method):
	"""
	A MindOT Method that uses Metrologic technical analysis for time-series decisions.
	Provides trend-aware decision making based on technical indicators.
	"""
	def __init__(self, name: str = "metrologic_method", models: Optional[List[Model]] = None):
		super().__init__(name, models)
		self._signals_enabled = True
		self._trend_weight: float = 0.5

	def enable_signals(self, enabled: bool):
		"""
		Enable or disable signal generation.
		"""
		self._signals_enabled = enabled

	def set_trend_weight(self, weight: float):
		"""
		Set the weight for trend analysis in decisions.
		
		Args:
			weight: Weight between 0 (ignore trend) and 1 (fully follow trend)
		"""
		self._trend_weight = max(0, min(1, weight))

	def evaluate(self, context: Dict[str, Any]) -> Any:
		"""
		Evaluate options using Metrologic technical analysis.
		
		Context expected:
			- 'price_data': Time-series price data
			- 'options': List of options to evaluate
			- 'time_horizon': Optional time horizon for analysis
		"""
		price_data = context.get("price_data", {})
		options = context.get("options", [])
		
		if not price_data and not self.models:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="No price data provided for Metrologic analysis"
			)
		
		# Get price data from models if not in context
		if not price_data and self.models:
			for model in self.models:
				if isinstance(model, MetrologicModel) and model.price_data:
					price_data = model.price_data
					break
		
		# Calculate indicators
		analysis_result = {}
		if price_data:
			temp_model = MetrologicModel("temp_analysis", price_data)
			analysis_result = temp_model._calculate_all_indicators()
			if self._signals_enabled:
				temp_model._indicators_cache = analysis_result
				analysis_result["signals"] = temp_model.generate_signals()
		
		# Evaluate options if provided
		evaluated_options = []
		if options:
			evaluated_options = self._evaluate_options_with_trend(options, analysis_result)
		
		# Determine best action based on signals
		recommended_action = "HOLD"
		confidence = 0.5
		
		if analysis_result.get("signals"):
			signals = analysis_result["signals"]
			buy_signals = sum(1 for s in signals if s.get("signal") == "BUY")
			sell_signals = sum(1 for s in signals if s.get("signal") == "SELL")
			
			if buy_signals > sell_signals:
				recommended_action = "BUY"
				confidence = min(0.9, 0.5 + (buy_signals - sell_signals) * 0.1)
			elif sell_signals > buy_signals:
				recommended_action = "SELL"
				confidence = min(0.9, 0.5 + (sell_signals - buy_signals) * 0.1)
		
		trend = analysis_result.get("trend", {})
		explanation = f"MetrologicMethod analyzed {len(options)} options"
		if trend.get("direction"):
			explanation += f", trend: {trend['direction']}"
		
		return Decision(
			outcome=evaluated_options[0] if evaluated_options else recommended_action,
			confidence=confidence,
			explanation=explanation,
			reasoning={
				"method": self.name,
				"indicators": {k: v for k, v in analysis_result.items() if k != "signals"},
				"signals": analysis_result.get("signals", []),
				"trend": trend,
				"recommended_action": recommended_action
			},
			metadata={
				"num_options": len(options),
				"trend_weight": self._trend_weight,
				"signals_enabled": self._signals_enabled
			}
		)

	def _evaluate_options_with_trend(self, options: List[Dict], analysis: Dict) -> List[Dict]:
		"""
		Evaluate options incorporating trend analysis.
		"""
		trend = analysis.get("trend", {})
		trend_direction = trend.get("direction", "sideways")
		trend_strength = trend.get("strength", 0)
		
		# Adjust scores based on trend
		adjusted = []
		for opt in options:
			adjusted_opt = opt.copy()
			base_score = opt.get("score", 0.5)
			
			# Apply trend adjustment
			if trend_direction in ["bullish", "slightly_bullish"]:
				# Boost buy-rated options, penalize sell-rated
				rating = opt.get("rating", "").upper()
				if rating == "BUY":
					adjusted_score = base_score + (trend_strength * 0.01 * self._trend_weight)
				elif rating == "SELL":
					adjusted_score = base_score - (trend_strength * 0.01 * self._trend_weight)
				else:
					adjusted_score = base_score
			elif trend_direction in ["bearish", "slightly_bearish"]:
				rating = opt.get("rating", "").upper()
				if rating == "SELL":
					adjusted_score = base_score + (trend_strength * 0.01 * self._trend_weight)
				elif rating == "BUY":
					adjusted_score = base_score - (trend_strength * 0.01 * self._trend_weight)
				else:
					adjusted_score = base_score
			else:
				adjusted_score = base_score
			
			adjusted_opt["adjusted_score"] = adjusted_score
			adjusted.append(adjusted_opt)
		
		return sorted(adjusted, key=lambda x: x.get("adjusted_score", 0), reverse=True)


class StatisticalAnalyzer:
	"""
	Standalone statistical analysis class using Metrologic stats capabilities.
	Provides statistical computations for decision making.
	"""
	def __init__(self):
		self._analysis_results = {}
	
	def analyze(self, data: List[float]) -> Dict[str, Any]:
		"""
		Perform comprehensive statistical analysis on data.
		
		Args:
			data: List of numerical values
		
		Returns:
			Statistical analysis results
		"""
		if not METROLOGIC_AVAILABLE or not data:
			return {"error": "Data not available for analysis"}
		
		data_array = np.array(data)
		
		results = {
			"count": int(len(data)),
			"mean": float(np.mean(data_array)),
			"median": float(np.median(data_array)),
			"std": float(np.std(data_array, ddof=1)) if len(data) > 1 else 0,
			"min": float(np.min(data_array)),
			"max": float(np.max(data_array)),
			"range": float(np.max(data_array) - np.min(data_array)),
			"cv": float(np.std(data_array, ddof=1) / np.mean(data_array)) if np.mean(data_array) != 0 and len(data) > 1 else 0
		}
		
		# Percentiles
		results["percentiles"] = {
			"25": float(np.percentile(data_array, 25)),
			"50": float(np.percentile(data_array, 50)),
			"75": float(np.percentile(data_array, 75))
		}
		
		self._analysis_results = results
		return results
	
	def compare_distributions(self, data1: List[float], data2: List[float]) -> Dict[str, Any]:
		"""
		Compare two distributions.
		
		Args:
			data1: First dataset
			data2: Second dataset
		
		Returns:
			Comparison results
		"""
		if not METROLOGIC_AVAILABLE:
			return {"error": "NumPy not available"}
		
		arr1 = np.array(data1)
		arr2 = np.array(data2)
		
		return {
			"data1_stats": self.analyze(data1),
			"data2_stats": self.analyze(data2),
			"mean_diff": float(np.mean(arr1) - np.mean(arr2)),
			"std_ratio": float(np.std(arr1) / np.std(arr2)) if np.std(arr2) != 0 else None
		}


# ====================================================================================================================||
# Factory functions for easy instantiation
# ====================================================================================================================||

def create_metrologic_model(name: str = "metrologic_model", price_data: Optional[Dict] = None) -> MetrologicModel:
	"""
	Create a MetrologicModel instance.
	
	Args:
		name: Model name
		price_data: Optional price data
	
	Returns:
		MetrologicModel instance
	"""
	return MetrologicModel(name, price_data)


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


def create_statistical_analyzer() -> StatisticalAnalyzer:
	"""
	Create a StatisticalAnalyzer instance.
	
	Returns:
		StatisticalAnalyzer instance
	"""
	return StatisticalAnalyzer()


# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
