"""Tests for SciPipe's initial foundation."""

import logging

from scipipe.config import load_config
from scipipe.logging_config import setup_logging


def test_load_config():
    config = load_config("configs/pipeline.yaml")

    assert config["project"]["name"] == "SciPipe"
    assert config["pipeline"]["input_format"] == "csv"


def test_setup_logging():
    setup_logging(level="INFO")

    logger = logging.getLogger("scipipe.test")

    assert logger.isEnabledFor(logging.INFO)
