import logging
import sys

from pythonjsonlogger.json import JsonFormatter


def setup_logging():
    logger = logging.getLogger()

    log_handler = logging.StreamHandler(sys.stdout)

    formatter = JsonFormatter("%(asctime)s %(levelname)s %(name)s %(message)s")

    log_handler.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(log_handler)

    logger.setLevel(logging.INFO)
