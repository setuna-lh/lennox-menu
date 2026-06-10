"""
工具模块单元测试。
"""

import tempfile
from pathlib import Path

from lennox.utils import ensure_dir, safe_read_text, set_random_seed


class TestFileUtils:
    """文件工具测试"""

    def test_ensure_dir_creates_directory(self) -> None:
        """测试创建目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = Path(tmpdir) / "sub" / "nested"
            result = ensure_dir(new_dir)
            assert result.exists()
            assert result.is_dir()

    def test_safe_read_text_existing_file(self) -> None:
        """测试读取存在的文件"""
        tmp_path = Path(tempfile.mktemp(suffix=".txt", prefix="test_"))
        try:
            tmp_path.write_text("hello world", encoding="utf-8")
            content = safe_read_text(tmp_path)
            assert content == "hello world"
        finally:
            if tmp_path.exists():
                tmp_path.unlink()

    def test_safe_read_text_missing_file(self) -> None:
        """测试读取不存在的文件"""
        content = safe_read_text(Path("/nonexistent/file.txt"))
        assert content is None


class TestRandomSeed:
    """随机种子测试"""

    def test_set_random_seed(self) -> None:
        """测试设置随机种子"""
        import random

        import numpy as np

        set_random_seed(42)
        assert random.randint(0, 100) == 81  # Python 随机数确定性
        # numpy 种子仅检查不抛异常即可
        arr1 = np.random.rand(3)
        set_random_seed(42)
        arr2 = np.random.rand(3)
        assert np.array_equal(arr1, arr2)
