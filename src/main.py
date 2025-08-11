#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Windows软件迁移工具 - 主程序入口

提供图形界面和命令行界面的统一入口。
"""

import sys
import os
import argparse
from software_migrator import SoftwareMigrator, SoftwareMigratorGUI, cli_main
from software_migrator.utils.system_utils import is_windows_system, has_admin_privileges


def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(description="Windows软件迁移工具")
    parser.add_argument("--cli", action="store_true", help="使用命令行界面")
    parser.add_argument("--gui", action="store_true", help="使用图形界面（默认）")
    parser.add_argument("--list", action="store_true", help="仅列出可迁移的软件（命令行模式）")
    parser.add_argument("--migrated", action="store_true", help="列出已迁移的软件（命令行模式）")
    parser.add_argument("--cleanup", action="store_true", help="清理所有备份目录（命令行模式）")
    parser.add_argument("--drive", help="指定目标驱动器（如 D:）")
    parser.add_argument("--software", nargs="+", help="指定要迁移的软件名称")
    parser.add_argument("--auto", action="store_true", help="自动模式，不询问确认")
    
    args = parser.parse_args()
    
    # 检查是否在Windows系统上运行
    if not is_windows_system():
        print("错误：此工具只能在Windows系统上运行。")
        sys.exit(1)
    
    # 检查管理员权限
    if not has_admin_privileges():
        print("警告：建议以管理员权限运行此工具以确保最佳兼容性。")
    
    # 选择界面模式
    if args.cli or args.list or args.migrated or args.cleanup or args.drive or args.software or args.auto:
        # 命令行模式 - 直接传递sys.argv给cli模块
        # 保存原始的sys.argv
        original_argv = sys.argv.copy()
        # 移除--cli参数，因为cli模块不需要它
        if '--cli' in sys.argv:
            sys.argv.remove('--cli')
        if '--gui' in sys.argv:
            sys.argv.remove('--gui')
        cli_main()
        # 恢复原始argv
        sys.argv = original_argv
    else:
        # 图形界面模式（默认）
        try:
            app = SoftwareMigratorGUI()
            app.run()
        except ImportError as e:
            print(f"错误：无法启动图形界面: {e}")
            print("请尝试使用 --cli 参数启动命令行界面。")
            sys.exit(1)
        except Exception as e:
            print(f"图形界面启动失败: {e}")
            print("请尝试使用 --cli 参数启动命令行界面。")
            sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n程序已退出。")
        sys.exit(0)
    except Exception as e:
        print(f"程序出错: {e}")
        sys.exit(1) 