# 开发指南

本文档为开发者提供详细的开发说明和最佳实践。

## 开发环境设置

### 1. 克隆项目

```bash
git clone <repository-url>
cd SoftwareShift
```

### 2. 创建虚拟环境

```bash
# 使用venv
python -m venv .venv

# 激活虚拟环境
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

### 3. 安装依赖

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 或者分别安装
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy
```

## 项目结构

```
SoftwareShift/
├── src/                          # 源代码目录
│   └── software_migrator/        # 主包
│       ├── __init__.py          # 包初始化
│       ├── core/                # 核心功能模块
│       │   ├── __init__.py
│       │   ├── migrator.py      # 主要迁移逻辑
│       │   ├── scanner.py       # 软件扫描器
│       │   └── registry.py      # 注册表管理器
│       ├── ui/                  # 用户界面模块
│       │   ├── __init__.py
│       │   ├── gui.py          # 图形界面
│       │   └── cli.py          # 命令行界面
│       └── utils/               # 工具模块
│           ├── __init__.py
│           ├── file_utils.py    # 文件操作工具
│           ├── system_utils.py  # 系统操作工具
│           └── logger.py        # 日志工具
├── tests/                       # 测试目录
├── scripts/                     # 脚本目录
├── docs/                        # 文档目录
└── 配置文件
```

## 开发工作流

### 1. 代码风格

项目使用以下工具保持代码质量：

- **Black**: 代码格式化
- **Flake8**: 代码检查
- **MyPy**: 类型检查

运行代码检查：

```bash
# 格式化代码
make format

# 代码检查
make lint

# 运行所有检查
make check
```

### 2. 测试

```bash
# 运行所有测试
make test

# 运行基本功能测试
make test-basic

# 运行特定测试文件
python -m pytest tests/test_migrator.py -v

# 生成覆盖率报告
python -m pytest tests/ --cov=src/ --cov-report=html
```

### 3. 构建和发布

```bash
# 构建项目
make build

# 清理构建文件
make clean

# 发布到PyPI（需要配置）
make publish
```

## 代码规范

### 1. Python代码风格

- 遵循PEP 8规范
- 使用类型注解
- 编写详细的文档字符串
- 使用有意义的变量和函数名

### 2. 模块设计原则

- 单一职责原则
- 高内聚，低耦合
- 依赖注入
- 接口隔离

### 3. 错误处理

- 使用适当的异常类型
- 提供有意义的错误信息
- 实现优雅的降级策略
- 记录详细的错误日志

## 添加新功能

### 1. 创建新模块

```python
# src/software_migrator/core/new_feature.py
"""
新功能模块

描述新功能的作用和用法。
"""

from typing import List, Dict
from ..utils.logger import get_logger


class NewFeature:
    """新功能类"""
    
    def __init__(self):
        self.logger = get_logger("new_feature")
    
    def do_something(self, param: str) -> bool:
        """
        执行某个操作
        
        Args:
            param: 参数描述
            
        Returns:
            操作结果
        """
        try:
            # 实现逻辑
            return True
        except Exception as e:
            self.logger.error(f"操作失败: {e}")
            return False
```

### 2. 更新__init__.py

```python
# src/software_migrator/core/__init__.py
from .migrator import SoftwareMigrator
from .scanner import SoftwareScanner
from .registry import RegistryManager
from .new_feature import NewFeature  # 添加新导入

__all__ = [
    "SoftwareMigrator",
    "SoftwareScanner", 
    "RegistryManager",
    "NewFeature",  # 添加到导出列表
]
```

### 3. 编写测试

```python
# tests/test_new_feature.py
import unittest
from software_migrator.core.new_feature import NewFeature


class TestNewFeature(unittest.TestCase):
    """测试新功能"""
    
    def setUp(self):
        self.feature = NewFeature()
    
    def test_do_something_success(self):
        """测试成功情况"""
        result = self.feature.do_something("test")
        self.assertTrue(result)
    
    def test_do_something_failure(self):
        """测试失败情况"""
        result = self.feature.do_something("")
        self.assertFalse(result)
```

## 调试技巧

### 1. 日志记录

```python
from ..utils.logger import get_logger

logger = get_logger("module_name")

# 不同级别的日志
logger.debug("调试信息")
logger.info("一般信息")
logger.warning("警告信息")
logger.error("错误信息")
```

### 2. 断点调试

```python
import pdb; pdb.set_trace()  # Python 3.7-
breakpoint()  # Python 3.8+
```

### 3. 性能分析

```python
import cProfile
import pstats

# 性能分析
profiler = cProfile.Profile()
profiler.enable()

# 执行代码
your_function()

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats()
```

## 常见问题

### 1. 导入错误

确保Python路径正确：

```python
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
```

### 2. 权限问题

在Windows上开发时，某些操作可能需要管理员权限：

```bash
# 以管理员身份运行PowerShell
Start-Process powershell -Verb RunAs
```

### 3. 依赖冲突

使用虚拟环境避免依赖冲突：

```bash
# 创建新的虚拟环境
python -m venv .venv_new
.venv_new\Scripts\activate
pip install -r requirements.txt
```

## 贡献指南

### 1. 提交代码

```bash
# 创建功能分支
git checkout -b feature/new-feature

# 提交更改
git add .
git commit -m "feat: 添加新功能"

# 推送到远程
git push origin feature/new-feature
```

### 2. 提交信息规范

使用约定式提交：

- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

### 3. 代码审查

- 确保所有测试通过
- 代码符合项目规范
- 提供清晰的提交信息
- 响应审查意见

## 发布流程

### 1. 版本管理

使用语义化版本控制：

- 主版本号：不兼容的API修改
- 次版本号：向下兼容的功能性新增
- 修订号：向下兼容的问题修正

### 2. 发布检查清单

- [ ] 所有测试通过
- [ ] 代码检查通过
- [ ] 文档更新完成
- [ ] 版本号更新
- [ ] 变更日志更新
- [ ] 构建成功

### 3. 发布命令

```bash
# 更新版本号
# 编辑 setup.py 和 pyproject.toml

# 构建和发布
make publish
```

## 获取帮助

- 查看项目README文档
- 检查现有Issue和Pull Request
- 创建新的Issue描述问题
- 联系项目维护者

---

感谢您为项目做出贡献！
