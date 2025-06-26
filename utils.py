import os
import logging
from contextlib import contextmanager
from typing import Generator

from opcua import Client

from config import base_config


default_config = base_config["defaults"]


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


@contextmanager
def opcua_connection(url: str) -> Generator[Client, None, None]:
    """Manage an OPC UA client connection using a context manager.

    This function is designed to simplify the process of connecting to and 
    disconnecting from an OPC UA server. It yields a connected OPC UA client 
    instance, ensuring that resources are properly cleaned up when the 
    operation is complete, even if an error occurs during the connection 
    lifecycle.

    Args:
        url (str): 
            The OPC UA server URL to connect to. It usually follows the 
            format "opc.tcp://<hostname>:<port>".

    Yields:
        client (Generator[Client, None, None]): 
            A connected OPC UA Client instance. The caller can perform 
            operations using this client while it's within the context.
    """
    client = Client(url)
    try:
        client.connect()
        logger_utils.debug("OPCUA Client successfully connected to <%s>", url)
        yield client
    except Exception as e:
        logger_utils.error(
            "An error occurred while connecting to the OPC UA server <%s>: %s", 
            url, e, exc_info=True
        )
    finally:
        client.disconnect()
        logger_utils.debug("OPCUA Client successfully disconnected from <%s>", url)
