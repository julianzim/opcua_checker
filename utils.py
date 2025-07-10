import os
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from asyncua import Client as AsyncuaClient

from config import base_config


default_config = base_config["default"]


def get_logger(name: str | None = None, log_level: str | None = default_config["log_level"]):
    """
    Returns a configured logger with the specified name and logging level.
    The logging level can be set either via an argument or the LOG_LEVEL environment variable.
    """
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        log_format = (
            "%(asctime)s - %(levelname)-8s - (%(name)s).%(funcName)s(%(lineno)d) "
            "- %(message)s"
        )
        formatter = logging.Formatter(log_format)

        file_handler = logging.FileHandler("app.log")
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        if log_level is None:
            log_level = os.environ.get("LOG_LEVEL", "INFO").upper()

        if isinstance(log_level, str):
            log_level = getattr(logging, log_level.upper(), logging.INFO)
        elif isinstance(log_level, int):
            pass
        else:
            raise ValueError("Log level must be either a string or an integer.")
        logger.setLevel(log_level)
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    return logger


logger_utils = get_logger(name=__name__)


@asynccontextmanager
async def opcua_connection(url: str) -> AsyncGenerator[AsyncuaClient, None]:
    client = AsyncuaClient(url)
    try:
        await client.connect()
        logger_utils.debug("OPCUA Client successfully connected to <%s>", url)
        yield client
    except Exception as e:
        logger_utils.error(
            "An error occurred while connecting to the OPC UA server <%s>: %s", 
            url, str(e)
        )
        raise
    finally:
        await client.disconnect()
        logger_utils.debug("OPCUA Client successfully disconnected from <%s>", url)
