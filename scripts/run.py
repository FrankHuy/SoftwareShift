#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
启动脚本

用于启动软件迁移工具。
"""

import os
import sys
import subprocess

# 添加src目录到Python路径
script_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(script_dir, '..', 'src')
sys.path.insert(0, src_dir)

from software_migrator import SoftwareMigrator, SoftwareMigratorGUI, cli_main


def main():
    """主函数"""
    print("Windows软件迁移工具")
    print("=" * 50)
    
    # 检查参数
    if len(sys.argv) > 1:
        # 有参数，使用命令行模式
        cli_main()
    else:
        # 无参数，使用图形界面
        try:
            app = SoftwareMigratorGUI()
            app.run()
        except Exception as e:
            print(f"图形界面启动失败: {e}")
            print("请使用命令行参数启动。")
            sys.exit(1)


if __name__ == "__main__":
    main() 