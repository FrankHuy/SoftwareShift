"""
Windows软件迁移工具

一个用于将C盘安装的软件安全迁移到其他驱动器的Python工具，
释放C盘空间的同时保持软件正常运行。

主要功能：
- 智能扫描C盘可迁移软件
- 安全迁移到其他驱动器
- 支持图形界面和命令行界面
- 自动释放C盘空间
- 保持软件正常运行
"""

__version__ = "1.0.0"
__author__ = "SoftwareShift Team"
__description__ = "Windows软件迁移工具"

from .core.migrator import SoftwareMigrator
from .ui.gui import SoftwareMigratorGUI
from .ui.cli import main as cli_main

__all__ = [
    "SoftwareMigrator",
    "SoftwareMigratorGUI", 
    "cli_main"
] 