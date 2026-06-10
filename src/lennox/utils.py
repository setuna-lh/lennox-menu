"""
工具函数模块。

提供日志初始化、文件操作、数据校验等通用工具函数。
"""

import logging
import sys
from pathlib import Path
from typing import Any, Optional

from loguru import logger

from .config import LOGS_DIR

# ============================================
# 日志设置
# ============================================


def init_logger(
    name: str = "lennox",
    level: str = "INFO",
    log_file: Optional[Path] = None,
) -> logger:
    """
    初始化 Loguru 日志记录器。

    Args:
        name: 日志记录器名称。
        level: 日志级别（DEBUG / INFO / WARNING / ERROR）。
        log_file: 日志文件路径，默认写入 logs/ 目录。

    Returns:
        配置好的 loguru logger 实例。
    """
    # 移除默认 handler
    logger.remove()

    # 控制台输出（彩色）
    logger.add(
        sys.stdout,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        level=level,
        colorize=True,
    )

    # 文件输出
    if log_file is None:
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_file = LOGS_DIR / f"{name}.log"

    logger.add(
        log_file,
        rotation="10 MB",  # 日志文件达到 10MB 自动轮转
        retention="7 days",  # 保留最近 7 天的日志
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )

    return logger.bind(name=name)


# ============================================
# 文件工具
# ============================================


def ensure_dir(path: Path) -> Path:
    """
    确保目录存在，不存在则创建。

    Args:
        path: 目标目录路径。

    Returns:
        Path 对象。
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_read_text(file_path: Path, encoding: str = "utf-8") -> Optional[str]:
    """
    安全读取文本文件。

    Args:
        file_path: 文件路径。
        encoding: 文件编码。

    Returns:
        文件内容字符串，失败返回 None。
    """
    try:
        return file_path.read_text(encoding=encoding)
    except (FileNotFoundError, UnicodeDecodeError) as e:
        logger.warning(f"读取文件失败: {file_path} - {e}")
        return None


# ============================================
# 数据工具
# ============================================


def set_random_seed(seed: int = 42) -> None:
    """
    设置全局随机种子，保证实验可复现。

    Args:
        seed: 随机种子值。
    """
    import random

    import numpy as np

    random.seed(seed)
    np.random.seed(seed)

    logger.info(f"随机种子已设置为: {seed}")
