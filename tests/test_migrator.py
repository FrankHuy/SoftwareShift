#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
软件迁移工具测试

测试核心功能的正确性。
"""

import os
import sys
import tempfile
import shutil
import unittest
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from software_migrator.core.migrator import SoftwareMigrator
from software_migrator.utils.file_utils import format_size, get_directory_size, has_executable_files
from software_migrator.utils.system_utils import is_windows_system


class TestFileUtils(unittest.TestCase):
    """测试文件工具函数"""
    
    def test_format_size(self):
        """测试文件大小格式化"""
        self.assertEqual(format_size(0), "0 B")
        self.assertEqual(format_size(1024), "1.0 KB")
        self.assertEqual(format_size(1024 * 1024), "1.0 MB")
        self.assertEqual(format_size(1024 * 1024 * 1024), "1.0 GB")
    
    def test_get_directory_size(self):
        """测试目录大小计算"""
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建测试文件
            test_file = os.path.join(temp_dir, "test.txt")
            with open(test_file, "w") as f:
                f.write("test content")
            
            size = get_directory_size(temp_dir)
            self.assertGreater(size, 0)
    
    def test_has_executable_files(self):
        """测试可执行文件检测"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建测试文件
            test_exe = os.path.join(temp_dir, "test.exe")
            with open(test_exe, "w") as f:
                f.write("fake exe")
            
            self.assertTrue(has_executable_files(temp_dir))


class TestSystemUtils(unittest.TestCase):
    """测试系统工具函数"""
    
    def test_is_windows_system(self):
        """测试Windows系统检测"""
        # 这个测试应该在Windows系统上运行
        if os.name == 'nt':
            self.assertTrue(is_windows_system())
        else:
            self.assertFalse(is_windows_system())


class TestSoftwareMigrator(unittest.TestCase):
    """测试软件迁移器"""
    
    def setUp(self):
        """测试前准备"""
        self.migrator = SoftwareMigrator()
    
    def test_migrator_initialization(self):
        """测试迁移器初始化"""
        self.assertIsNotNone(self.migrator)
        self.assertIsNotNone(self.migrator.scanner)
        self.assertIsNotNone(self.migrator.registry_manager)
    
    def test_get_available_drives(self):
        """测试获取可用驱动器"""
        drives = self.migrator.get_available_drives()
        self.assertIsInstance(drives, list)
        
        # 在Windows系统上应该有驱动器
        if is_windows_system():
            self.assertGreater(len(drives), 0)
    
    def test_estimate_migration_size(self):
        """测试迁移大小估算"""
        test_software = [
            {"name": "Test1", "size": 1024 * 1024},  # 1MB
            {"name": "Test2", "size": 2 * 1024 * 1024},  # 2MB
        ]
        
        total_size = self.migrator.estimate_migration_size(test_software)
        self.assertEqual(total_size, 3 * 1024 * 1024)  # 3MB


def run_basic_tests():
    """运行基本功能测试"""
    print("开始测试软件迁移工具...")
    
    # 创建迁移器实例
    migrator = SoftwareMigrator()
    
    # 测试1: 获取可用驱动器
    print("\n1. 测试获取可用驱动器...")
    drives = migrator.get_available_drives()
    print(f"可用驱动器: {drives}")
    
    # 测试2: 扫描软件
    print("\n2. 测试扫描软件...")
    try:
        software_list = migrator.scan_installed_software()
        print(f"找到 {len(software_list)} 个可迁移的软件")
        
        if software_list:
            print("前5个软件:")
            for i, software in enumerate(software_list[:5]):
                print(f"  {i+1}. {software['name']} - {software['install_path']}")
    except Exception as e:
        print(f"扫描软件时出错: {e}")
    
    # 测试3: 测试目录大小计算
    print("\n3. 测试目录大小计算...")
    test_dir = tempfile.mkdtemp()
    try:
        # 创建测试文件
        test_file = os.path.join(test_dir, "test.txt")
        with open(test_file, "w") as f:
            f.write("test content")
        
        size = get_directory_size(test_dir)
        print(f"测试目录大小: {size} 字节")
    finally:
        shutil.rmtree(test_dir)
    
    # 测试4: 测试可执行文件检测
    print("\n4. 测试可执行文件检测...")
    test_dir = tempfile.mkdtemp()
    try:
        # 创建测试文件
        test_exe = os.path.join(test_dir, "test.exe")
        with open(test_exe, "w") as f:
            f.write("fake exe")
        
        has_exe = has_executable_files(test_dir)
        print(f"包含可执行文件: {has_exe}")
    finally:
        shutil.rmtree(test_dir)
    
    print("\n基本功能测试完成！")


if __name__ == "__main__":
    # 运行基本测试
    run_basic_tests()
    
    # 运行单元测试
    print("\n运行单元测试...")
    unittest.main(verbosity=2)
