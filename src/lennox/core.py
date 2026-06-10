"""
核心功能模块。

包含项目主要的业务逻辑入口，如数据处理管线、
模型训练和推理等。
"""

from typing import Any

from loguru import logger

# ============================================
# 示例：数据处理流水线
# ============================================


class Pipeline:
    """
    数据处理流水线基类。

    通过链式调用多个处理步骤来完成复杂的数据处理任务。
    """

    def __init__(self, name: str = "default"):
        """
        初始化流水线。

        Args:
            name: 流水线名称。
        """
        self.name = name
        self.steps: list[Any] = []

    def add_step(self, step: Any) -> "Pipeline":
        """
        向流水线添加一个处理步骤。

        Args:
            step: 处理步骤对象。

        Returns:
            self，支持链式调用。
        """
        self.steps.append(step)
        logger.debug(f"[{self.name}] 添加步骤: {step}")
        return self

    def run(self, data: Any) -> Any:
        """
        运行流水线，依次执行所有步骤。

        Args:
            data: 输入数据。

        Returns:
            处理后的数据。
        """
        logger.info(f"[{self.name}] 开始执行流水线，共 {len(self.steps)} 步")
        for i, step in enumerate(self.steps, 1):
            logger.debug(f"[{self.name}] 执行第 {i} 步: {step}")
            # 子类需实现具体的 step 处理逻辑
        return data


# ============================================
# 快速入口
# ============================================


def run_demo() -> dict:
    """
    运行项目演示，验证环境配置是否正确。

    Returns:
        包含环境信息的字典。
    """
    import numpy as np
    import pandas as pd
    import sklearn

    from . import __version__

    info = {
        "project": "lennox",
        "version": __version__,
        "python": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit-learn": sklearn.__version__,
        },
    }

    logger.success(f"✓ 项目运行正常 | 版本: {__version__}")
    logger.info(f"✓ NumPy: {np.__version__}")
    logger.info(f"✓ Pandas: {pd.__version__}")
    logger.info(f"✓ Scikit-learn: {sklearn.__version__}")

    return info
