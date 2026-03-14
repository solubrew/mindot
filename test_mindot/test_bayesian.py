"""Tests for mindot Bayesian module."""

import pytest
from mindot.bayesian import BayesianAnalyzer


class TestBayesianAnalyzer:
    """Test BayesianAnalyzer class."""

    def test_init(self):
        """Test initialization."""
        analyzer = BayesianAnalyzer()
        assert analyzer is not None

    def test_prior(self):
        """Test setting prior."""
        analyzer = BayesianAnalyzer()
        prior = {'A': 0.5, 'B': 0.5}
        analyzer.set_prior(prior)
        assert analyzer.prior == prior

    def test_update(self):
        """Test Bayesian update."""
        analyzer = BayesianAnalyzer()
        likelihood = {'A': {'evidence': 0.8}, 'B': {'evidence': 0.2}}
        posterior = analyzer.update(likelihood)
        assert posterior is not None

    def test_infer(self):
        """Test inference."""
        analyzer = BayesianAnalyzer()
        evidence = {'symptom1': True, 'symptom2': False}
        result = analyzer.infer(evidence)
        assert result is not None


class TestBayesianModels:
    """Test Bayesian models."""

    def test_naive_bayes(self):
        """Test Naive Bayes classifier."""
        from mindot.bayesian import NaiveBayes
        clf = NaiveBayes()
        # Simple test
        assert clf is not None

    def test_gaussian(self):
        """Test Gaussian Bayes."""
        from mindot.bayesian import GaussianBayes
        clf = GaussianBayes()
        assert clf is not None
