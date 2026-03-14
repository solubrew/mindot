"""Tests for MindOT task decomposition engine."""

import pytest
from mindot.decompose import decompose_task
from mindot.logging_config import setup_logging


class TestDecomposeTask:
    """Tests for task decomposition."""
    
    def test_basic_decomposition(self):
        """Test basic task decomposition."""
        result = decompose_task("Write a hello world program", depth=1)
        assert result is not None
        assert len(result) > 0
    
    def test_decomposition_with_depth(self):
        """Test decomposition respects depth parameter."""
        result = decompose_task("Build a web app", depth=2)
        assert result is not None
    
    def test_decomposition_with_context(self):
        """Test decomposition with additional context."""
        result = decompose_task(
            "Add authentication",
            depth=1,
            context="Using OAuth2"
        )
        assert result is not None


class TestLoggingConfig:
    """Tests for logging configuration."""
    
    def test_setup_logging(self):
        """Test logging setup."""
        logger = setup_logging(level="DEBUG")
        assert logger is not None
        assert logger.name == "mindot"
    
    def test_setup_logging_with_file(self, tmp_path):
        """Test logging to file."""
        log_file = tmp_path / "test.log"
        logger = setup_logging(level="INFO", log_file=log_file)
        assert logger is not None
        assert log_file.exists()


class TestCLI:
    """Tests for CLI interface."""
    
    def test_main_help(self):
        """Test CLI help output."""
        from mindot.cli import main
        with pytest.raises(SystemExit) as exc_info:
            main(["--help"])
        assert exc_info.value.code == 0
    
    def test_main_version(self):
        """Test CLI version output."""
        from mindot.cli import main
        with pytest.raises(SystemExit) as exc_info:
            main(["--version"])
        assert exc_info.value.code == 0
