"""Tests for MindOT evaluation."""
import pytest
from src.mindot import evaluate


def test_evaluate_feasibility():
    """Test feasibility evaluation."""
    result = evaluate("test task")
    assert result is not None


def test_evaluate_priority():
    """Test priority evaluation."""
    result = evaluate("test task")
    assert result is not None
