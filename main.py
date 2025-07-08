import docker
from docker import errors

from utils import get_logger, opcua_connection
from config import base_config


logger = get_logger(name=__name__)

default_config = base_config["default"]


def restart_container(container_name: str):
    """Restart Telegraf container"""
    client = docker.from_env()
    try:
        container = client.containers.get(container_name)
        logger.debug("Container \"%s\" is restarting...", container.name)
        container.restart()
        logger.info("Container \"%s\" has successfully restarted", container.name)
    except errors.NotFound:
        logger.error("Container \"%s\" not found", container.name)
    except errors.DockerException as e:
        logger.error(e)


def main():
    
    for server_name, server_config in base_config["servers"].items():
        logger.debug("Start checking OPCUA <%s>", server_name)
        
        try:
            with opcua_connection(server_config["url"]) as client:
                node = client.get_node(default_config["tag"])
                value = node.get_value()
                logger.debug("Client count: %s", value)

            threshold = server_config["threshold"]
            if value < threshold:
                logger.error("Client count less then %s", threshold)
                restart_container(server_config["container"])

            logger.debug("OPCUA <%s> checked successfully", server_name)
        except Exception as e:
            logger.error("Error checking OPCUA <%s>: %s", server_name, str(e))
            continue


if __name__ == "__main__":
    main()
