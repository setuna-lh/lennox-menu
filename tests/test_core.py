"""
核心模块单元测试。
"""

import numpy as np

from lennox.core import Pipeline, run_demo


class TestPipeline:
    """Pipeline 流水线测试"""

    def test_create_pipeline(self) -> None:
        """测试创建流水线"""
        pipe = Pipeline("test")
        assert pipe.name == "test"
        assert len(pipe.steps) == 0

    def test_add_step(self) -> None:
        """测试添加步骤"""
        pipe = Pipeline("test")
        pipe.add_step("step1").add_step("step2")
        assert len(pipe.steps) == 2
        assert pipe.steps == ["step1", "step2"]

    def test_run_empty_pipeline(self) -> None:
        """测试运行空流水线"""
        pipe = Pipeline("test")
        data = {"key": "value"}
        result = pipe.run(data)
        assert result == data


class TestRunDemo:
    """环境检测测试"""

    def test_run_demo_returns_dict(self) -> None:
        """测试 demo 返回值格式"""
        info = run_demo()
        assert isinstance(info, dict)
        assert "project" in info
        assert "version" in info
        assert "python" in info
        assert info["project"] == "lennox"
