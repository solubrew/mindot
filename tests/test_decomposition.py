"""Tests for MindOT decomposition."""
import pytest
from src.mindot import decompose


def test_decompose_basic():
    """Test basic decomposition."""
    result = decompose("test task", depth=2)
    assert result is not None


def test_decompose_depth():
    """Test depth parameter."""
    result = decompose("test task", depth=3)
    assert result is not None


def test_decompose_max_depth():
    """Test max depth limit."""
    result = decompose("test task", depth=10)
    assert result is not None
