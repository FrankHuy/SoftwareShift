"""
用户界面模块

包含图形界面和命令行界面的实现。
"""

from .gui import SoftwareMigratorGUI
from .cli import main as cli_main

__all__ = [
    "SoftwareMigratorGUI",
    "cli_main"
] 