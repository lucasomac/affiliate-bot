import logging
import os

from dotenv import load_dotenv

load_dotenv()

_LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

logging.basicConfig(
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=getattr(logging, _LOG_LEVEL, logging.INFO),
)


def get_logger(name: str) -> logging.Logger:
    """
    Retorna um logger nomeado pronto para uso.

    Usage:
        from utils.logger import get_logger
        logger = get_logger(__name__)
        logger.info("Mensagem de log")
    """
    return logging.getLogger(name)
