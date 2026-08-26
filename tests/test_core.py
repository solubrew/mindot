"""Tests for MindOT core functionality."""
import pytest
from mindot.core import analyze, decompose


class TestCore:
    """Test MindOT core functions."""
    
    def test_analyze_simple_task(self):
        """Test analyzing a simple task."""
        result = analyze("test task")
        assert result is not None
        assert "task" in result.lower()
    
    def test_decompose_task(self):
        """Test task decomposition."""
        result = decompose("create a web app")
        assert result is not None
        assert isinstance(result, (dict, list, str))
    
    def test_analyze_empty_task(self):
        """Test analyzing empty task."""
        result = analyze("")
        assert result is not None


class TestCLI:
    """Test CLI functionality."""
    
    def test_cli_entry_point(self):
        """Test CLI can be imported."""
        from mindot_cli import main
        assert main is not None
