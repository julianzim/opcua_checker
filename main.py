import asyncio
import docker
from docker import errors

from utils import get_logger, opcua_connection
from config import base_config


logger = get_logger(name=__name__)

default_config = base_config["default"]


async def restart_container(container_name: str):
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


async def check_server(server_name: str, server_config: dict):
    """Check single OPCUA server"""
    logger.debug("Start checking OPCUA <%s>", server_name)
    
    try:
        async with opcua_connection(server_config["url"]) as client:
            node = await client.get_node(default_config["tag"])
            value = await node.get_value()
            logger.debug("OPCUA <%s> client count: %s", server_name, value)

        threshold = server_config["threshold"]
        if value < threshold:
            logger.error("OPCUA <%s> client count less then %s", server_name, threshold)
            await restart_container(server_config["container"])

        logger.debug("OPCUA <%s> checked successfully", server_name)
    except Exception as e:
        logger.error("Error checking OPCUA <%s>: %s", server_name, str(e))


async def main():
    tasks = []
    for server_name, server_config in base_config["servers"].items():
        task = asyncio.create_task(check_server(server_name, server_config))
        tasks.append(task)
    
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
