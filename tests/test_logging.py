"""Tests for MindOT logging module."""

import pytest
from mindot.logging import setup_logging


def test_setup_logging():
    """Test logging setup."""
    logger = setup_logging("DEBUG")
    assert logger.name == "mindot"
    assert logger.level == 10  # DEBUG


def test_setup_logging_with_file(tmp_path):
    """Test logging setup with file handler."""
    log_file = tmp_path / "test.log"
    logger = setup_logging("INFO", str(log_file))
    assert logger.name == "mindot"
    assert len(logger.handlers) == 2  # Console + File
