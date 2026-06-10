"""
项目测试配置 & 公共 Fixtures。
"""

import pytest


@pytest.fixture
def sample_data() -> dict:
    """提供测试用的样本数据。"""
    return {
        "features": [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]],
        "labels": [0, 1, 0],
    }
