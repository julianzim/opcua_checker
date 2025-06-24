import docker
import docker.errors

from utils import get_logger, opcua_connection
from config import base_config


logger = get_logger(name=__name__)


def restart_container(container_name: str):
    """restart_container"""
    client = docker.from_env()
    try:
        container = client.containers.get(container_name)
        logger.debug("Container \"%s\" is restarting...", container.name)
        container.restart()
        logger.info("Container \"%s\" has successfully restarted", container.name)
    except docker.errors.NotFound:
        logger.error("Container \"%s\" not found", container.name)
    except docker.errors.DockerException as e:
        logger.error(e)


def main():
    """main"""
    url = base_config.OPCUA_SERVER_URL
    threshold = base_config.CLIENT_COUNT_THRESHOLD
    target_container = base_config.TARGET_CONTAINER_NAME
    client_count_node_id = "ns=2;s=_System._ClientCount"

    with opcua_connection(url) as client:
        node = client.get_node(client_count_node_id)
        value = node.get_value()
        logger.debug("Client count: %s", value)

    if value < threshold:
        logger.error("Client count less then %s", threshold)
        restart_container(target_container)


if __name__ == "__main__":
    main()
