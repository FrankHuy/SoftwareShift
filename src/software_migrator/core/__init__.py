"""
核心功能模块

包含软件迁移的核心逻辑和功能实现。
"""

from .migrator import SoftwareMigrator
from .scanner import SoftwareScanner
from .registry import RegistryManager

__all__ = [
    "SoftwareMigrator",
    "SoftwareScanner", 
    "RegistryManager"
] 