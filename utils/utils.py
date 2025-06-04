from loguru import logger as log
import os
import random
from config import MORALIS_API_KEYS

os.makedirs("../logs", exist_ok=True)

log.add(
    "../logs/logger.log",
    rotation="5 MB",
    format="{time:YYYY-MM-DD | HH:mm:ss.SSS} | {level} \t| {line}:{function} | {message}",
    level="DEBUG",
    enqueue=True
)


def get_api_key_and_proxy():
    choice = random.choice(MORALIS_API_KEYS)
    return choice["api_key"], choice["proxy"]