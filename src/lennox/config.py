"""
项目配置模块。

从 .env 文件和环境变量中加载项目配置，
提供统一的配置访问接口。
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


# --- 加载 .env 文件 ---
def _load_env() -> None:
    """加载项目根目录下的 .env 配置文件。"""
    env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)


_load_env()


# --- 路径常量 ---
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent
"""项目根目录"""

DATA_DIR: Path = PROJECT_ROOT / "data"
"""数据目录"""

RAW_DATA_DIR: Path = DATA_DIR / "raw"
"""原始数据目录"""

PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
"""处理后数据目录"""

MODELS_DIR: Path = PROJECT_ROOT / "models"
"""模型保存目录"""

OUTPUT_DIR: Path = PROJECT_ROOT / "output"
"""输出目录"""

LOGS_DIR: Path = PROJECT_ROOT / "logs"
"""日志目录"""


# --- 通用配置 ---
class Config:
    """项目配置类，管理所有可配置项。"""

    # 项目名称
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "lennox")

    # 日志级别
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # 随机种子（保证可复现性）
    RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))

    # 调试模式
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")

    @classmethod
    def display(cls) -> None:
        """打印当前所有配置项（调试用）。"""
        print("=" * 50)
        print(f"  项目配置: {cls.PROJECT_NAME}")
        print("=" * 50)
        for key, value in cls.__dict__.items():
            if not key.startswith("_") and not callable(value):
                print(f"  {key}: {value}")
        print("=" * 50)


# 导出
config = Config()
"""全局配置实例"""
