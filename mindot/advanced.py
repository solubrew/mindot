# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name: Advanced Decision Method
	description: >
		Combined Owl + Metrologic integration for advanced data-driven decisions
		Uses statistical analysis, technical indicators, and feature analysis together
	version: 0.0.0.0.0.1
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime

# ======================================MindOT Core Modules==========================================================||
from mindot.core import Model, Method, Decision

# ======================================Integration Modules===========================================================||
try:
	from .owl import OwlModel, OwlMethod, OwlFeatureAnalysis, create_owl_model, create_owl_method
	from .metrologic import MetrologicModel, MetrologicMethod, StatisticalAnalyzer, create_metrologic_model
	INTEGRATIONS_AVAILABLE = True
except ImportError:
	INTEGRATIONS_AVAILABLE = False
	OwlModel = None
	OwlMethod = None
	MetrologicModel = None
	MetrologicMethod = None

# ====================================================================================================================||


class AdvancedDecisionModel(Model):
	"""
	A MindOT Model that combines Owl and Metrologic capabilities.
	Provides unified access to both statistical and technical analysis.
	"""
	def __init__(self, name: str = "advanced_model"):
		super().__init__(name)
		self._owl_model: Optional[OwlModel] = None
		self._metrologic_model: Optional[MetrologicModel] = None
		self._feature_analyzer: Optional[OwlFeatureAnalysis] = None
		self._stats_analyzer: Optional[StatisticalAnalyzer] = None
		
		if INTEGRATIONS_AVAILABLE:
			self._owl_model = create_owl_model(f"{name}_owl")
			self._metrologic_model = create_metrologic_model(f"{name}_metrologic")
			self._feature_analyzer = OwlFeatureAnalysis()
			self._stats_analyzer = StatisticalAnalyzer()

	def set_evaluation_data(self, data: Dict[str, Any]):
		"""
		Set evaluation data for Owl analysis.
		
		Args:
			data: Dictionary with 'actual', 'predicted', 'probabilities'
		"""
		if self._owl_model:
			self._owl_model.set_evaluation_data(data)

	def set_price_data(self, data: Dict[str, Any]):
		"""
		Set price data for Metrologic analysis.
		
		Args:
			data: Dictionary with 'close', 'open', 'high', 'low', 'volume'
		"""
		if self._metrologic_model:
			self._metrologic_model.set_price_data(data)

	def predict(self, input_data: Any) -> Any:
		"""
		Combined prediction from both Owl and Metrologic.
		"""
		if not INTEGRATIONS_AVAILABLE:
			return {"error": "Owl/Metrologic integrations not available"}
		
		if isinstance(input_data, str):
			# Query mode
			if input_data == "owl":
				return {"module": "owl", "capabilities": ["evaluation", "metrics", "feature_analysis"]}
			elif input_data == "metrologic":
				return {"module": "metrologic", "capabilities": ["technical_analysis", "signals", "trend"]}
			elif input_data == "capabilities":
				return {
					"modules": ["owl", "metrologic"],
					"owl": {"metrics": ["auc", "logloss", "accuracy"], "features": ["pca", "tsne"]},
					"metrologic": {"indicators": ["sma", "ema", "rsi", "macd", "bollinger"], "signals": True}
				}
		
		if isinstance(input_data, dict):
			query = input_data.get("query", "")
			
			if query == "full_analysis":
				return self._full_analysis(input_data.get("options", []))
			elif query == "correlate":
				return self._correlate_metrics_with_trend(input_data.get("metrics", []))
		
		return {"error": "Invalid input for AdvancedDecisionModel"}

	def _full_analysis(self, options: List[Dict]) -> Dict[str, Any]:
		"""
		Perform full analysis combining Owl and Metrologic.
		"""
		results = {
			"timestamp": datetime.now().isoformat(),
			"owl_analysis": {},
			"metrologic_analysis": {},
			"combined_score": 0.0,
			"recommendation": "HOLD"
		}
		
		# Owl analysis (if evaluation data available)
		if self._owl_model and options:
			owl_result = self._owl_model.predict({"query": "analyze_options", "options": options})
			results["owl_analysis"] = owl_result
		
		# Metrologic analysis (if price data available)
		if self._metrologic_model:
			metrologic_result = self._metrologic_model.predict({"query": "calculate_indicators"})
			results["metrologic_analysis"] = metrologic_result
			
			# Generate signals
			signals = self._metrologic_model.generate_signals()
			results["metrologic_analysis"]["signals"] = signals
			
			# Calculate combined score
			score = self._calculate_combined_score(results)
			results["combined_score"] = score
			results["recommendation"] = self._determine_recommendation(score, signals)
		
		return results

	def _correlate_metrics_with_trend(self, metrics: List[str]) -> Dict[str, Any]:
		"""
		Correlate Owl metrics with Metrologic trend signals.
		"""
		if not self._owl_model or not self._metrologic_model:
			return {"error": "Models not initialized"}
		
		results = {
			"metrics": metrics,
			"correlations": {}
		}
		
		# Get current metrics
		owl_metrics = self._owl_model._get_all_metrics()
		trend = self._metrologic_model._analyze_trend()
		
		# Calculate correlations
		metric_values = {m: owl_metrics.get(m, 0) for m in metrics}
		trend_value = 1 if trend.get("direction", "").startswith("bullish") else -1 if trend.get("direction", "").startswith("bearish") else 0
		
		for metric, value in metric_values.items():
			# Simple correlation: positive if metric agrees with trend
			if trend_value > 0 and value > 0.5:
				results["correlations"][metric] = {"direction": "aligned", "value": value}
			elif trend_value < 0 and value < 0.5:
				results["correlations"][metric] = {"direction": "aligned", "value": value}
			else:
				results["correlations"][metric] = {"direction": "diverged", "value": value}
		
		return results

	def _calculate_combined_score(self, analysis_results: Dict) -> float:
		"""
		Calculate a combined score from Owl and Metrologic analysis.
		"""
		score = 0.5  # Base score
		
		# Weight from Owl metrics (if available)
		owl = analysis_results.get("owl_analysis", {})
		if owl and "statistics" in owl:
			stats = owl["statistics"]
			if "mean_score" in stats:
				# Blend Owl score with base
				owl_score = stats["mean_score"]
				score = (score * 0.3) + (owl_score * 0.7)
		
		# Weight from Metrologic trend
		metrologic = analysis_results.get("metrologic_analysis", {})
		if "trend" in metrologic:
			trend = metrologic["trend"]
			direction = trend.get("direction", "sideways")
			strength = trend.get("strength", 0)
			
			if direction == "bullish":
				score += min(0.2, strength * 0.01)
			elif direction == "bearish":
				score -= min(0.2, strength * 0.01)
		
		# Weight from signals
		signals = metrologic.get("signals", [])
		if signals:
			buy_count = sum(1 for s in signals if s.get("signal") == "BUY")
			sell_count = sum(1 for s in signals if s.get("signal") == "SELL")
			
			if buy_count > sell_count:
				score += min(0.1, (buy_count - sell_count) * 0.05)
			elif sell_count > buy_count:
				score -= min(0.1, (sell_count - buy_count) * 0.05)
		
		return max(0, min(1, score))

	def _determine_recommendation(self, score: float, signals: List[Dict]) -> str:
		"""
		Determine recommendation based on score and signals.
		"""
		# Count signals
		buy_signals = sum(1 for s in signals if s.get("signal") == "BUY")
		sell_signals = sum(1 for s in signals if s.get("signal") == "SELL")
		
		# Decision logic
		if score > 0.7 or (buy_signals > sell_signals and buy_signals >= 2):
			return "STRONG_BUY"
		elif score > 0.55 or buy_signals > sell_signals:
			return "BUY"
		elif score < 0.3 or (sell_signals > buy_signals and sell_signals >= 2):
			return "STRONG_SELL"
		elif score < 0.45 or sell_signals > buy_signals:
			return "SELL"
		return "HOLD"


class AdvancedDecisionMethod(Method):
	"""
	A MindOT Method that combines Owl and Metrologic for advanced decisions.
	Uses statistical analysis, technical indicators, and feature analysis together.
	"""
	def __init__(self, name: str = "advanced_decision", models: Optional[List[Model]] = None):
		super().__init__(name, models)
		self._auto_analyze = True
		self._trend_weight = 0.4
		self._metric_weight = 0.4
		self._signal_weight = 0.2

	def set_weights(self, trend: float = 0.4, metrics: float = 0.4, signals: float = 0.2):
		"""
		Set weights for different components.
		
		Args:
			trend: Weight for trend analysis (0-1)
			metrics: Weight for performance metrics (0-1)
			signals: Weight for trading signals (0-1)
		"""
		total = trend + metrics + signals
		self._trend_weight = trend / total
		self._metric_weight = metrics / total
		self._signal_weight = signals / total

	def evaluate(self, context: Dict[str, Any]) -> Any:
		"""
		Evaluate options using combined Owl + Metrologic analysis.
		
		Context expected:
			- 'options': List of options to evaluate
			- 'evaluation_data': Optional ground truth for Owl metrics
			- 'price_data': Optional time-series data for Metrologic
			- 'features': Optional feature names for PCA/TSNE
		"""
		options = context.get("options", [])
		evaluation_data = context.get("evaluation_data", {})
		price_data = context.get("price_data", {})
		feature_names = context.get("features", [])
		
		if not options:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="No options provided for advanced decision analysis"
			)
		
		# Get or create advanced model
		advanced_model = None
		for model in self.models:
			if isinstance(model, AdvancedDecisionModel):
				advanced_model = model
				break
		
		if not advanced_model and INTEGRATIONS_AVAILABLE:
			advanced_model = AdvancedDecisionModel(f"{self.name}_model")
		
		if not advanced_model:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="AdvancedDecisionModel not available"
			)
		
		# Set data
		if evaluation_data:
			advanced_model.set_evaluation_data(evaluation_data)
		if price_data:
			advanced_model.set_price_data(price_data)
		
		# Run full analysis
		analysis = advanced_model.predict({
			"query": "full_analysis",
			"options": options
		})
		
		# Extract results
		recommendation = analysis.get("recommendation", "HOLD")
		combined_score = analysis.get("combined_score", 0.5)
		owl_analysis = analysis.get("owl_analysis", {})
		metrologic_analysis = analysis.get("metrologic_analysis", {})
		
		# Rank options based on combined score
		ranked_options = self._rank_options(options, owl_analysis, metrologic_analysis)
		
		best_option = ranked_options[0] if ranked_options else None
		
		# Calculate confidence
		confidence = combined_score
		if metrologic_analysis.get("signals"):
			signals = metrologic_analysis["signals"]
			buy_count = sum(1 for s in signals if s.get("signal") == "BUY")
			sell_count = sum(1 for s in signals if s.get("signal") == "SELL")
			signal_confidence = abs(buy_count - sell_count) / max(len(signals), 1)
			confidence = (confidence * 0.7) + (signal_confidence * 0.3)
		
		explanation = f"AdvancedDecision analyzed {len(options)} options"
		if recommendation != "HOLD":
			explanation += f", recommendation: {recommendation}"
		explanation += f", combined score: {combined_score:.3f}"
		
		return Decision(
			outcome=best_option,
			confidence=confidence,
			explanation=explanation,
			reasoning={
				"method": self.name,
				"recommendation": recommendation,
				"combined_score": combined_score,
				"owl_analysis": owl_analysis,
				"metrologic_analysis": {k: v for k, v in metrologic_analysis.items() if k != "signals"},
				"signals": metrologic_analysis.get("signals", []),
				"ranked_options": ranked_options[:5]
			},
			metadata={
				"num_options": len(options),
				"weights": {
					"trend": self._trend_weight,
					"metrics": self._metric_weight,
					"signals": self._signal_weight
				}
			}
		)

	def _rank_options(self, options: List[Dict], owl_analysis: Dict, metrologic_analysis: Dict) -> List[Dict]:
		"""
		Rank options using combined Owl and Metrologic analysis.
		"""
		ranked = []
		
		for opt in options:
			adjusted_opt = opt.copy()
			score = opt.get("score", 0.5)
			
			# Adjust by Owl metrics
			if owl_analysis and "statistics" in owl_analysis:
				stats = owl_analysis["statistics"]
				mean_score = stats.get("mean_score", 0.5)
				if score < mean_score:
					score = score * 0.8 + mean_score * 0.2
			
			# Adjust by Metrologic trend
			trend = metrologic_analysis.get("trend", {})
			direction = trend.get("direction", "sideways")
			trend_strength = trend.get("strength", 0)
			
			rating = opt.get("rating", "").upper()
			if direction.startswith("bullish") and rating == "BUY":
				score += min(0.15, trend_strength * 0.005 * self._trend_weight)
			elif direction.startswith("bearish") and rating == "SELL":
				score += min(0.15, trend_strength * 0.005 * self._trend_weight)
			
			# Adjust by signals
			signals = metrologic_analysis.get("signals", [])
			if signals:
				buy_signals = sum(1 for s in signals if s.get("signal") == "BUY")
				sell_signals = sum(1 for s in signals if s.get("signal") == "SELL")
				
				if buy_signals > sell_signals and rating == "BUY":
					score += self._signal_weight * 0.1
				elif sell_signals > buy_signals and rating == "SELL":
					score += self._signal_weight * 0.1
			
			adjusted_opt["advanced_score"] = score
			ranked.append(adjusted_opt)
		
		return sorted(ranked, key=lambda x: x.get("advanced_score", 0), reverse=True)


class EnsembleDecisionMethod(Method):
	"""
	A MindOT Method that ensembles multiple decision methods together.
	Combines Owl, Metrologic, and custom methods with weighted voting.
	"""
	def __init__(self, name: str = "ensemble_decision", methods: Optional[List[Method]] = None):
		super().__init__(name, methods or [])
		self._method_weights: Dict[str, float] = {}
		self._voting_strategy: str = "weighted"  # or "unanimous", "majority"

	def set_method_weight(self, method_name: str, weight: float):
		"""
		Set weight for a specific method.
		
		Args:
			method_name: Name of the method
			weight: Weight value (0-1)
		"""
		self._method_weights[method_name] = weight

	def set_voting_strategy(self, strategy: str):
		"""
		Set the voting strategy.
		
		Args:
			strategy: One of 'weighted', 'unanimous', 'majority'
		"""
		self._voting_strategy = strategy

	def evaluate(self, context: Dict[str, Any]) -> Any:
		"""
		Evaluate by ensembling multiple methods.
		"""
		if not self.models:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="No methods available for ensemble decision"
			)
		
		# Collect decisions from all methods
		decisions = []
		for method in self.models:
			result = method.evaluate(context)
			if isinstance(result, Decision):
				decisions.append(result)
			elif isinstance(result, dict):
				decisions.append(Decision(
					outcome=result.get("outcome"),
					confidence=result.get("confidence", 0.5),
					explanation=result.get("explanation", "")
				))
		
		if not decisions:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="No decisions produced by ensemble methods"
			)
		
		# Ensemble based on strategy
		if self._voting_strategy == "weighted":
			outcome, confidence = self._weighted_voting(decisions)
		elif self._voting_strategy == "unanimous":
			outcome, confidence = self._unanimous_voting(decisions)
		else:  # majority
			outcome, confidence = self._majority_voting(decisions)
		
		return Decision(
			outcome=outcome,
			confidence=confidence,
			explanation=f"Ensemble of {len(decisions)} methods ({self._voting_strategy})",
			reasoning={
				"method": self.name,
				"individual_decisions": [d.to_dict() for d in decisions],
				"voting_strategy": self._voting_strategy
			},
			metadata={
				"num_methods": len(decisions),
				"method_weights": self._method_weights
			}
		)

	def _weighted_voting(self, decisions: List[Decision]) -> tuple:
		"""
		Weighted voting based on method weights and confidence.
		"""
		scores: Dict[str, float] = {}
		
		for decision in decisions:
			outcome = str(decision.outcome)
			weight = self._method_weights.get(decision.reasoning.get("method", ""), 1.0)
			contribution = weight * decision.confidence
			
			if outcome not in scores:
				scores[outcome] = 0
			scores[outcome] += contribution
		
		if not scores:
			return None, 0.0
		
		# Get outcome with highest score
		best_outcome = max(scores, key=scores.get)
		best_score = scores[best_outcome]
		
		# Normalize confidence
		total_weight = sum(self._method_weights.values()) or len(decisions)
		confidence = best_score / total_weight
		
		return best_outcome, min(confidence, 1.0)

	def _unanimous_voting(self, decisions: List[Decision]) -> tuple:
		"""
		Unanimous voting - all methods must agree.
		"""
		outcomes = [d.outcome for d in decisions]
		
		if len(set(outcomes)) == 1:
			return outcomes[0], min(d.confidence for d in decisions)
		
		return "DIVIDED", 0.0

	def _majority_voting(self, decisions: List[Decision]) -> tuple:
		"""
		Majority voting - most common outcome wins.
		"""
		from collections import Counter
		
		outcomes = [str(d.outcome) for d in decisions]
		counts = Counter(outcomes)
		
		most_common = counts.most_common(1)[0]
		outcome = most_common[0]
		count = most_common[1]
		
		confidence = count / len(decisions)
		
		return outcome, confidence


# ====================================================================================================================||
# Factory functions
# ====================================================================================================================||

def create_advanced_model(name: str = "advanced_model") -> Optional[AdvancedDecisionModel]:
	"""
	Create an AdvancedDecisionModel instance.
	"""
	if not INTEGRATIONS_AVAILABLE:
		return None
	return AdvancedDecisionModel(name)


def create_advanced_method(name: str = "advanced_method", models: Optional[List[Model]] = None) -> Optional[AdvancedDecisionMethod]:
	"""
	Create an AdvancedDecisionMethod instance.
	"""
	if not INTEGRATIONS_AVAILABLE:
		return None
	return AdvancedDecisionMethod(name, models)


def create_ensemble_method(name: str = "ensemble_method", methods: Optional[List[Method]] = None) -> Optional[EnsembleDecisionMethod]:
	"""
	Create an EnsembleDecisionMethod instance.
	"""
	if not INTEGRATIONS_AVAILABLE:
		return None
	return EnsembleDecisionMethod(name, methods)


# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
