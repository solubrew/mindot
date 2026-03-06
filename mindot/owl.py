# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name: Owl Integration Module
	description: >
		Standalone integration of Owl ML/evaluation capabilities into MindOT decision engine.
		Provides data-driven option weighting, feature analysis, and algorithm selection.
		Uses sklearn directly - no external owl package dependency.
	version: 0.0.0.0.0.2
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from typing import Dict, Any, List, Optional, Callable
from abc import ABC, abstractmethod

# ======================================3rd Party Library Modules=====================================================||
try:
	import numpy as np
	from sklearn import metrics
	from sklearn.decomposition import PCA
	from sklearn.manifold import TSNE
	OWL_DEPENDENCIES_AVAILABLE = True
except ImportError:
	OWL_DEPENDENCIES_AVAILABLE = False
	np = None
	metrics = None
	PCA = None
	TSNE = None

# ======================================MindOT Core Modules==========================================================||
from mindot.core import Model, Method, Decision

# ====================================================================================================================||


class OwlModel(Model):
	"""
	A MindOT Model that uses Owl evaluation capabilities to analyze options
	and provide data-driven predictions for decision making.
	
	Standalone implementation using sklearn - no external owl package required.
	"""
	def __init__(self, name: str = "owl_model", evaluation_data: Optional[Dict[str, Any]] = None):
		super().__init__(name)
		self.evaluation_data = evaluation_data or {}
		self._metrics_cache: Dict[str, float] = {}

	def set_evaluation_data(self, data: Dict[str, Any]):
		"""
		Set the evaluation data for this model.
		
		Args:
			data: Dictionary containing:
				- 'actual': Ground truth values
				- 'predicted': Predicted values  
				- 'probabilities': Prediction probabilities (optional)
		"""
		self.evaluation_data = data
		self._metrics_cache = {}

	def predict(self, input_data: Any) -> Any:
		"""
		Uses Owl evaluation methods to analyze input and provide predictions.
		"""
		if not OWL_DEPENDENCIES_AVAILABLE:
			return {"error": "Owl dependencies (sklearn) not available"}
		
		# If input_data is a query string, return cached metrics
		if isinstance(input_data, str):
			if input_data in self._metrics_cache:
				return {"metric": input_data, "value": self._metrics_cache[input_data]}
			return {"available_metrics": list(self._metrics_cache.keys())}
		
		# If input_data is a dict with 'query', analyze
		if isinstance(input_data, dict):
			query = input_data.get("query", "")
			options = input_data.get("options", [])
			
			if query == "analyze_options":
				return self._analyze_options(options)
			elif query == "get_metrics":
				return self._get_all_metrics()
		
		return {"error": "Invalid input for OwlModel"}

	def _analyze_options(self, options: List[Dict[str, Any]]) -> Dict[str, Any]:
		"""
		Analyze multiple options using Owl evaluation methods.
		
		Args:
			options: List of option dictionaries with 'id', 'features', 'score'
		
		Returns:
			Analysis results with rankings, correlations, and feature importance
		"""
		if not OWL_DEPENDENCIES_AVAILABLE or not options:
			return {"error": "No options to analyze or dependencies unavailable"}
		
		results = {
			"ranked_options": [],
			"feature_importance": {},
			"correlations": {},
			"statistics": {}
		}
		
		# Extract scores for analysis
		scores = [opt.get("score", 0) for opt in options]
		if scores:
			results["statistics"]["mean_score"] = float(np.mean(scores))
			results["statistics"]["std_score"] = float(np.std(scores))
			results["statistics"]["min_score"] = float(np.min(scores))
			results["statistics"]["max_score"] = float(np.max(scores))
		
		# Rank options by score
		ranked = sorted(options, key=lambda x: x.get("score", 0), reverse=True)
		results["ranked_options"] = [
			{"id": opt.get("id"), "score": opt.get("score"), "rank": i + 1}
			for i, opt in enumerate(ranked)
		]
		
		# Calculate correlations between features if available
		if len(options) > 1:
			features_matrix = []
			for opt in options:
				if "features" in opt and isinstance(opt["features"], dict):
					features_matrix.append(list(opt["features"].values()))
			
			if features_matrix and len(features_matrix) > 1:
				try:
					features_array = np.array(features_matrix)
					if features_array.shape[1] > 1:
						correlation_matrix = np.corrcoef(features_array.T)
						results["correlations"]["matrix"] = correlation_matrix.tolist()
				except:
					pass
		
		return results

	def _get_all_metrics(self) -> Dict[str, float]:
		"""
		Calculate all available evaluation metrics.
		"""
		if not OWL_DEPENDENCIES_AVAILABLE:
			return {"error": "Dependencies unavailable"}
		
		metrics_results = {}
		
		actual = self.evaluation_data.get("actual", [])
		predicted = self.evaluation_data.get("predicted", [])
		probabilities = self.evaluation_data.get("probabilities", [])
		
		if not actual or not predicted:
			return {"error": "No evaluation data set"}
		
		# Calculate AUC if probabilities available
		if probabilities and len(probabilities) == len(actual):
			try:
				metrics_results["auc"] = float(metrics.roc_auc_score(actual, probabilities))
			except:
				pass
		
		# Calculate LogLoss if probabilities available
		if probabilities and len(probabilities) == len(actual):
			try:
				metrics_results["logloss"] = float(metrics.log_loss(actual, probabilities))
			except:
				pass
		
		# Calculate accuracy
		try:
			metrics_results["accuracy"] = float(metrics.accuracy_score(actual, predicted))
		except:
			pass
		
		# Calculate precision, recall, F1
		try:
			metrics_results["precision"] = float(metrics.precision_score(actual, predicted, average='weighted', zero_division=0))
			metrics_results["recall"] = float(metrics.recall_score(actual, predicted, average='weighted', zero_division=0))
			metrics_results["f1"] = float(metrics.f1_score(actual, predicted, average='weighted', zero_division=0))
		except:
			pass
		
		self._metrics_cache = metrics_results
		return metrics_results

	def auc_score(self, probabilities: List[float]) -> Optional[float]:
		"""
		Calculate Area Under the ROC Curve.
		"""
		if not OWL_DEPENDENCIES_AVAILABLE:
			return None
		
		actual = self.evaluation_data.get("actual", [])
		if not actual or not probabilities:
			return None
		
		try:
			return float(metrics.roc_auc_score(actual, probabilities))
		except:
			return None

	def logloss(self, probabilities: List[float]) -> Optional[float]:
		"""
		Calculate Log Loss (cross-entropy loss).
		"""
		if not OWL_DEPENDENCIES_AVAILABLE:
			return None
		
		actual = self.evaluation_data.get("actual", [])
		if not actual or not probabilities:
			return None
		
		try:
			return float(metrics.log_loss(actual, probabilities))
		except:
			return None

	def accuracy(self, predicted: List[Any]) -> Optional[float]:
		"""
		Calculate accuracy score.
		"""
		if not OWL_DEPENDENCIES_AVAILABLE:
			return None
		
		actual = self.evaluation_data.get("actual", [])
		if not actual or not predicted:
			return None
		
		try:
			return float(metrics.accuracy_score(actual, predicted))
		except:
			return None


class OwlMethod(Method):
	"""
	A MindOT Method that uses Owl evaluation capabilities to make data-driven decisions.
	Provides weighted option ranking based on historical performance metrics.
	"""
	def __init__(self, name: str = "owl_method", models: Optional[List[Model]] = None):
		super().__init__(name, models)
		self._weight_strategy: str = "uniform"
		self._metric_weights: Dict[str, float] = {
			"accuracy": 1.0,
			"auc": 1.0,
			"logloss": 0.5,
			"f1": 0.8
		}

	def set_weight_strategy(self, strategy: str):
		"""
		Set the weighting strategy for option evaluation.
		
		Args:
			strategy: One of 'uniform', 'performance_based', 'custom'
		"""
		self._weight_strategy = strategy

	def set_metric_weights(self, weights: Dict[str, float]):
		"""
		Set custom weights for different metrics.
		
		Args:
			weights: Dictionary mapping metric names to weights
		"""
		self._metric_weights.update(weights)

	def evaluate(self, context: Dict[str, Any]) -> Any:
		"""
		Evaluate options using Owl evaluation methods.
		
		Context expected:
			- 'options': List of options to evaluate
			- 'evaluation_data': Optional ground truth for metric calculation
			- 'weight_strategy': Optional override for weight strategy
		"""
		options = context.get("options", [])
		
		if not options:
			return Decision(
				outcome=None,
				confidence=0.0,
				explanation="No options provided for evaluation"
			)
		
		# Get evaluation data from context or models
		evaluation_data = context.get("evaluation_data", {})
		if not evaluation_data and self.models:
			for model in self.models:
				if isinstance(model, OwlModel) and model.evaluation_data:
					evaluation_data = model.evaluation_data
					break
		
		# Calculate metrics if evaluation data available
		metrics_result = {}
		if evaluation_data and self.models:
			for model in self.models:
				if isinstance(model, OwlModel):
					model.set_evaluation_data(evaluation_data)
					metrics_result = model._get_all_metrics()
					break
		
		# Weight options based on strategy
		weighted_options = self._weight_options(options, metrics_result)
		
		# Get best option
		best = weighted_options[0] if weighted_options else None
		
		explanation = f"OwlMethod evaluated {len(options)} options"
		if metrics_result:
			explanation += f" with metrics: {', '.join(f'{k}={v:.3f}' for k, v in metrics_result.items())}"
		
		return Decision(
			outcome=best,
			confidence=metrics_result.get("accuracy", 0.5),
			explanation=explanation,
			reasoning={
				"method": self.name,
				"metrics": metrics_result,
				"weight_strategy": self._weight_strategy,
				"weighted_options": weighted_options[:5]
			},
			metadata={
				"num_options": len(options),
				"metric_weights": self._metric_weights
			}
		)

	def _weight_options(self, options: List[Dict], metrics: Dict[str, float]) -> List[Dict]:
		"""
		Apply weighting strategy to options based on performance metrics.
		"""
		if self._weight_strategy == "uniform":
			# Equal weights
			return sorted(options, key=lambda x: x.get("score", 0), reverse=True)
		
		elif self._weight_strategy == "performance_based":
			# Weight by overall performance
			if not metrics:
				return sorted(options, key=lambda x: x.get("score", 0), reverse=True)
			
			# Calculate performance score
			perf_score = 0.0
			if "accuracy" in metrics:
				perf_score += metrics["accuracy"] * self._metric_weights.get("accuracy", 1.0)
			if "auc" in metrics:
				perf_score += metrics["auc"] * self._metric_weights.get("auc", 1.0)
			if "logloss" in metrics:
				# Lower is better for logloss
				perf_score += (1 - min(metrics["logloss"], 1.0)) * self._metric_weights.get("logloss", 0.5)
			if "f1" in metrics:
				perf_score += metrics["f1"] * self._metric_weights.get("f1", 0.8)
			
			# Apply performance-based weighting
			weighted = []
			for opt in options:
				base_score = opt.get("score", 0)
				weighted_score = base_score * perf_score
				weighted.append({**opt, "weighted_score": weighted_score})
			
			return sorted(weighted, key=lambda x: x.get("weighted_score", 0), reverse=True)
		
		else:
			# Default: sort by score
			return sorted(options, key=lambda x: x.get("score", 0), reverse=True)


class OwlFeatureAnalysis:
	"""
	Standalone feature analysis class using Owl's PCA/TSNE capabilities.
	Provides dimensionality reduction for decision context.
	
	Uses sklearn directly - no external owl package required.
	"""
	def __init__(self):
		self._pca_available = OWL_DEPENDENCIES_AVAILABLE
		self._tsne_available = OWL_DEPENDENCIES_AVAILABLE
		self._analysis_results = {}

	def pca_analysis(self, data: List[List[float]], n_components: int = 3) -> Dict[str, Any]:
		"""
		Perform PCA analysis on feature data.
		
		Args:
			data: List of feature vectors
			n_components: Number of principal components
		
		Returns:
			Analysis results with components and explained variance
		"""
		if not self._pca_available:
			return {"error": "PCA not available (sklearn required)"}
		
		try:
			data_array = np.array(data)
			n_components = min(n_components, len(data[0]) if data else 0, len(data))
			
			pca = PCA(n_components=n_components)
			components = pca.fit_transform(data_array)
			
			self._analysis_results["pca"] = {
				"components": components.tolist(),
				"explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
				"total_variance_explained": float(sum(pca.explained_variance_ratio_)),
				"singular_values": pca.singular_values_.tolist() if hasattr(pca, 'singular_values_') else None
			}
			
			return self._analysis_results["pca"]
		except Exception as e:
			return {"error": str(e)}

	def tsne_analysis(self, data: List[List[float]], perplexity: int = 40, n_iter: int = 500) -> Dict[str, Any]:
		"""
		Perform t-SNE analysis on feature data.
		
		Args:
			data: List of feature vectors
			perplexity: t-SNE perplexity parameter
			n_iter: Number of iterations
		
		Returns:
			Analysis results with embeddings
		"""
		if not self._tsne_available:
			return {"error": "t-SNE not available (sklearn required)"}
		
		try:
			data_array = np.array(data)
			# t-SNE requires n_samples > perplexity
			if len(data_array) <= perplexity:
				perplexity = max(1, len(data_array) - 1)
			
			tsne = TSNE(n_components=min(2, len(data[0])), perplexity=perplexity, n_iter=n_iter)
			embeddings = tsne.fit_transform(data_array)
			
			self._analysis_results["tsne"] = {
				"embeddings": embeddings.tolist()
			}
			
			return self._analysis_results["tsne"]
		except Exception as e:
			return {"error": str(e)}

	def analyze_features(self, options: List[Dict[str, Any]], feature_names: List[str]) -> Dict[str, Any]:
		"""
		Analyze features across multiple options.
		
		Args:
			options: List of options with 'features' dict
			feature_names: Names of features to analyze
		
		Returns:
			Combined analysis results
		"""
		# Extract feature matrix
		feature_matrix = []
		for opt in options:
			if "features" in opt and isinstance(opt["features"], dict):
				row = [opt["features"].get(fn, 0) for fn in feature_names]
				feature_matrix.append(row)
		
		if not feature_matrix:
			return {"error": "No features found in options"}
		
		results = {
			"feature_names": feature_names,
			"num_options": len(options),
			"num_features": len(feature_names)
		}
		
		# PCA analysis
		pca_result = self.pca_analysis(feature_matrix, n_components=min(3, len(feature_names)))
		if "error" not in pca_result:
			results["pca"] = pca_result
		
		# t-SNE analysis (for visualization)
		tsne_result = self.tsne_analysis(feature_matrix)
		if "error" not in tsne_result:
			results["tsne"] = tsne_result
		
		return results


# ====================================================================================================================||
# Factory function for easy instantiation
# ====================================================================================================================||

def create_owl_model(name: str = "owl_model", evaluation_data: Optional[Dict] = None) -> OwlModel:
	"""
	Create an OwlModel instance.
	
	Args:
		name: Model name
		evaluation_data: Optional evaluation data
	
	Returns:
		OwlModel instance
	"""
	return OwlModel(name, evaluation_data)


def create_owl_method(name: str = "owl_decision", models: Optional[List[Model]] = None) -> OwlMethod:
	"""
	Create an OwlMethod instance.
	
	Args:
		name: Method name
		models: Optional list of models
	
	Returns:
		OwlMethod instance
	"""
	return OwlMethod(name, models)


# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
