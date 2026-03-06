"""
Owl Integration for MindOT
Uses sklearn for ML metrics and dimensionality reduction
"""
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class EvaluationMetrics:
    """Container for evaluation metrics"""
    auc: float
    logloss: float
    accuracy: float
    f1_score: float
    precision: float
    recall: float


@dataclass  
class FeatureAnalysis:
    """Container for feature analysis results"""
    pca_components: np.ndarray
    pca_variance_ratio: np.ndarray
    pca_cumulative_variance: np.ndarray
    feature_importance: Dict[str, float]


class OwlModel:
    """
    Owl Model wrapper using sklearn for ML evaluation.
    Provides AUC, LogLoss, and other classification metrics.
    """
    
    def __init__(self, model: Any = None):
        """
        Initialize Owl model.
        
        Args:
            model: Optional pre-trained sklearn-compatible model
        """
        self.model = model
        self._is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'OwlModel':
        """Fit the model to training data"""
        if self.model is None:
            from sklearn.linear_model import LogisticRegression
            self.model = LogisticRegression()
        
        self.model.fit(X, y)
        self._is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict class labels"""
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict class probabilities"""
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")
        return self.model.predict_proba(X)
    
    def evaluate(
        self, 
        y_true: np.ndarray, 
        y_pred: np.ndarray, 
        y_proba: Optional[np.ndarray] = None
    ) -> EvaluationMetrics:
        """
        Evaluate model performance.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_proba: Predicted probabilities (optional)
            
        Returns:
            EvaluationMetrics with AUC, LogLoss, Accuracy, etc.
        """
        from sklearn.metrics import (
            accuracy_score, log_loss, f1_score, 
            precision_score, recall_score, roc_auc_score
        )
        
        metrics = EvaluationMetrics(
            auc=0.0,
            logloss=0.0,
            accuracy=accuracy_score(y_true, y_pred),
            f1_score=f1_score(y_true, y_pred),
            precision=precision_score(y_true, y_pred, zero_division=0),
            recall=recall_score(y_true, y_pred, zero_division=0)
        )
        
        if y_proba is not None:
            if y_proba.shape[1] == 2:
                metrics.auc = roc_auc_score(y_true, y_proba[:, 1])
                try:
                    metrics.logloss = log_loss(y_true, y_proba)
                except ValueError:
                    metrics.logloss = float('inf')
            else:
                try:
                    metrics.auc = roc_auc_score(y_true, y_proba, multi_class='ovr')
                except ValueError:
                    metrics.auc = 0.0
        
        return metrics


class OwlFeatureAnalysis:
    """
    Feature analysis using sklearn for PCA, feature importance, etc.
    """
    
    def __init__(self, n_components: int = 2):
        """
        Initialize feature analysis.
        
        Args:
            n_components: Number of PCA components
        """
        self.n_components = n_components
        self.pca = None
        self.features = None
    
    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        """
        Apply PCA to reduce dimensionality.
        
        Args:
            X: Feature matrix
            
        Returns:
            Transformed features
        """
        from sklearn.decomposition import PCA
        
        n_components = min(self.n_components, X.shape[1], X.shape[0])
        self.pca = PCA(n_components=n_components)
        self.features = self.pca.fit_transform(X)
        
        return self.features
    
    def get_variance_analysis(self) -> Dict[str, Any]:
        """
        Get variance analysis from PCA.
        
        Returns:
            Dictionary with variance ratios and cumulative variance
        """
        if self.pca is None:
            raise RuntimeError("Must run fit_transform first")
        
        return {
            'variance_ratio': self.pca.explained_variance_ratio_,
            'cumulative_variance': np.cumsum(self.pca.explained_variance_ratio_),
            'total_variance': np.sum(self.pca.explained_variance_),
            'n_components': self.pca.n_components_
        }
    
    def analyze_importance(
        self, 
        X: np.ndarray, 
        y: np.ndarray,
        feature_names: Optional[List[str]] = None
    ) -> FeatureAnalysis:
        """
        Analyze feature importance using Random Forest.
        
        Args:
            X: Feature matrix
            y: Labels
            feature_names: Optional list of feature names
            
        Returns:
            FeatureAnalysis with importance scores
        """
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.decomposition import PCA
        
        # PCA analysis
        n_components = min(self.n_components, X.shape[1], X.shape[0])
        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X)
        
        # Feature importance via Random Forest
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(X, y)
        
        importance = rf.feature_importances_
        
        if feature_names is None:
            feature_names = [f'feature_{i}' for i in range(len(importance))]
        
        importance_dict = dict(zip(feature_names, importance.tolist()))
        
        return FeatureAnalysis(
            pca_components=X_pca,
            pca_variance_ratio=pca.explained_variance_ratio_,
            pca_cumulative_variance=np.cumsum(pca.explained_variance_ratio_),
            feature_importance=importance_dict
        )


class OwlMethod:
    """
    OwlMethod for MindOT - data-driven decision making using ML.
    """
    
    def __init__(self):
        self.model = OwlModel()
        self.feature_analysis = OwlFeatureAnalysis()
        self._training_data: List[Tuple[np.ndarray, int]] = []
    
    def add_observation(self, features: np.ndarray, outcome: int) -> None:
        """Add a training observation"""
        self._training_data.append((features, outcome))
    
    def train(self) -> 'OwlMethod':
        """Train on accumulated observations"""
        if len(self._training_data) < 2:
            raise ValueError("Need at least 2 observations to train")
        
        X = np.array([obs[0] for obs in self._training_data])
        y = np.array([obs[1] for obs in self._training_data])
        
        self.model.fit(X, y)
        return self
    
    def evaluate_decision(self, features: np.ndarray) -> Dict[str, Any]:
        """
        Evaluate a decision based on historical patterns.
        
        Args:
            features: Feature vector for the decision
            
        Returns:
            Dictionary with evaluation metrics
        """
        if not self.model._is_fitted:
            return {
                'status': 'not_trained',
                'message': 'Add observations and train first'
            }
        
        X = np.array([features])
        proba = self.model.predict_proba(X)[0]
        pred = self.model.predict(X)[0]
        
        return {
            'status': 'success',
            'predicted_outcome': int(pred),
            'confidence': float(max(proba)),
            'probabilities': proba.tolist()
        }
    
    def get_feature_importance(self) -> Optional[Dict[str, float]]:
        """Get feature importance scores"""
        if len(self._training_data) < 2:
            return None
        
        X = np.array([obs[0] for obs in self._training_data])
        y = np.array([obs[1] for obs in self._training_data])
        
        analysis = self.feature_analysis.analyze_importance(X, y)
        return analysis.feature_importance
