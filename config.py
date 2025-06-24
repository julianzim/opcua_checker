import os
from dotenv import load_dotenv


load_dotenv()


class Config:
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL")

    OPCUA_SERVER_URL: str = os.environ.get("OPCUA_SERVER_URL")
    CLIENT_COUNT_THRESHOLD: int = int(os.environ.get("CLIENT_COUNT_THRESHOLD"))
    TARGET_CONTAINER_NAME: str = os.environ.get("TARGET_CONTAINER_NAME")


base_config = Config()
