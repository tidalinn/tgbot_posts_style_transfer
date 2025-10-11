import logging
import os
from logging.handlers import RotatingFileHandler

from src.consts import PATH_LOGS, PROJECT_NAME


def init_rotating_handler(
    file_name: str,
    level: int,
    formatter: logging.Formatter,
    logger: logging.Logger
) -> RotatingFileHandler:

    logs_handler = RotatingFileHandler(
        filename=f'{PATH_LOGS}/{file_name}.log',
        maxBytes=5 * 1024 * 1024,
        backupCount=5
    )

    logs_handler.setLevel(level)
    logs_handler.setFormatter(formatter)

    logger.addHandler(logs_handler)


def init_logger(name: str) -> logging.Logger:
    os.makedirs(PATH_LOGS, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(message)s'
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)

    init_rotating_handler('info', logging.INFO, formatter, logger)
    init_rotating_handler('error', logging.ERROR, formatter, logger)

    return logger


LOGGER = init_logger(PROJECT_NAME)
