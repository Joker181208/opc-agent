import logging
import sys
from pathlib import Path
from typing import Optional


def get_logger(name: str, level: Optional[int] = None) -> logging.Logger:
    """
    获取一个配置好的 Logger

    Args:
        name: Logger 名称
        level: 日志级别，默认 INFO

    Returns:
        配置好的 Logger
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    if level is None:
        from app.config import settings
        level = logging.DEBUG if settings.DEBUG else logging.INFO

    logger.setLevel(level)

    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)

    # 格式化
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)

    return logger
