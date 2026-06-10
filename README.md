# Lennox - AI 开发项目

一个模块化的 AI 开发框架，支持数据处理、模型训练、推理等常见 AI 工作流。

---

## 目录结构

```
lennox/
├── src/lennox/           # 源代码
│   ├── __init__.py       # 包初始化
│   ├── config.py         # 配置管理
│   ├── core.py           # 核心业务逻辑
│   ├── utils.py          # 工具函数
│   └── cli.py            # CLI 命令行入口
├── tests/                # 单元测试
│   ├── conftest.py       # 测试配置与 fixtures
│   ├── test_core.py      # 核心模块测试
│   └── test_utils.py     # 工具模块测试
├── scripts/              # 辅助脚本
├── notebooks/            # Jupyter Notebook
├── data/                 # 数据目录
│   ├── raw/              # 原始数据
│   └── processed/        # 处理后数据
├── models/               # 模型保存
├── output/               # 输出文件
├── logs/                 # 日志文件
├── requirements.txt      # 生产环境依赖
├── requirements-dev.txt  # 开发环境依赖
├── pyproject.toml        # 项目元信息
├── .env.example          # 环境变量模板
├── .gitignore            # Git 忽略规则
└── README.md             # 项目说明
```

---

## 快速开始

### 1. 创建虚拟环境（项目内）

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. 安装依赖

```bash
# 生产环境依赖
pip install -r requirements.txt

# 或安装完整开发依赖（含测试工具、Jupyter 等）
pip install -r requirements-dev.txt
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
copy .env.example .env        # Windows
cp .env.example .env          # macOS/Linux

# 编辑 .env 填入实际配置
```

### 4. 验证安装

```bash
# 方式一：CLI 命令
python -m lennox.cli demo
python -m lennox.cli config

# 方式二：Python 代码
python -c "from lennox.core import run_demo; run_demo()"
```

### 5. 运行测试

```bash
pytest tests/ -v
```

---

## 常用命令

| 命令 | 说明 |
|------|------|
| `pytest tests/ -v` | 运行全部测试 |
| `pytest tests/ --cov=src/lennox` | 运行测试并显示覆盖率 |
| `black src/ tests/` | 格式化代码 |
| `isort src/ tests/` | 排序 import |
| `flake8 src/ tests/` | 代码风格检查 |
| `jupyter notebook` | 启动 Jupyter |

---

## 开发规则

1. **环境隔离** — 所有虚拟环境和依赖安装在 `.venv/` 目录，不使用全局 Python 环境
2. **代码格式** — 使用 Black (行长 100) + isort 自动格式化
3. **类型标注** — 尽量使用 Python 类型提示
4. **测试覆盖** — 核心功能需有单元测试
5. **日志记录** — 使用 loguru，禁止 print()

---

## 技术栈

- **语言**: Python 3.10+
- **数据处理**: NumPy, Pandas, SciPy
- **机器学习**: scikit-learn
- **日志**: loguru
- **CLI**: click
- **测试**: pytest
- **代码质量**: black, isort, flake8, mypy
