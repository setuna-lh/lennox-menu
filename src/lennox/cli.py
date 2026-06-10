"""
项目 CLI 入口。

提供命令行接口，方便快速执行常见操作。
用法:
    python -m lennox.cli demo     # 运行环境检测
    python -m lennox.cli config   # 查看当前配置
"""

import click

from .config import config as app_config
from .core import run_demo
from .utils import init_logger

# 初始化日志
log = init_logger()


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """Lennox - AI 开发项目 CLI 工具"""
    pass


@cli.command()
def demo() -> None:
    """运行环境检测，验证依赖是否正确安装。"""
    run_demo()


@cli.command()
def config() -> None:
    """打印当前项目配置。"""
    app_config.display()


if __name__ == "__main__":
    cli()
