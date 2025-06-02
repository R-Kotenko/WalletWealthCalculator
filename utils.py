from loguru import logger as log
import os

os.makedirs("logs", exist_ok=True)

log.add(
    "logs/logger.log",
    rotation="5 MB",
    format="{time:YYYY-MM-DD | HH:mm:ss.SSS} | {level} \t| {line}:{function} | {message}",
    level="DEBUG",
    enqueue=True
)
