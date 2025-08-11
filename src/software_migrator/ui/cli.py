"""
命令行界面

提供命令行界面供用户操作软件迁移工具。
"""

import argparse
import sys
import os
from ..core.migrator import SoftwareMigrator
from ..utils.file_utils import format_size
from ..utils.logger import get_logger


def print_software_list(software_list):
    """打印软件列表"""
    if not software_list:
        print("未找到可迁移的软件。")
        return
    
    print(f"\n找到 {len(software_list)} 个可迁移的软件：")
    print("-" * 80)
    print(f"{'序号':<4} {'软件名称':<30} {'大小':<12} {'安装路径'}")
    print("-" * 80)
    
    for i, software in enumerate(software_list, 1):
        name = software['name'][:28] + ".." if len(software['name']) > 30 else software['name']
        size = format_size(software.get('size', 0))
        path = software['install_path']
        
        print(f"{i:<4} {name:<30} {size:<12} {path}")


def get_user_selection(software_list):
    """获取用户选择的软件"""
    while True:
        try:
            choice = input(f"\n请输入要迁移的软件序号或名称（多个用逗号分隔，输入 'all' 全选，输入 'q' 退出）: ").strip()
            
            if choice.lower() == 'q':
                return None
            elif choice.lower() == 'all':
                return software_list
            
            # 解析用户输入
            selected = []
            choices = [x.strip() for x in choice.split(',')]
            
            for choice_item in choices:
                # 尝试作为序号处理
                try:
                    idx = int(choice_item) - 1
                    if 0 <= idx < len(software_list):
                        selected.append(software_list[idx])
                    else:
                        print(f"无效的序号: {choice_item}")
                        return None
                except ValueError:
                    # 作为软件名称处理
                    found = False
                    for software in software_list:
                        if choice_item.lower() in software['name'].lower():
                            selected.append(software)
                            found = True
                            break
                    if not found:
                        print(f"未找到软件: {choice_item}")
                        return None
            
            if selected:
                return selected
            else:
                print("请至少选择一个软件。")
                
        except KeyboardInterrupt:
            print("\n操作已取消。")
            return None


def get_target_drive(migrator):
    """获取目标驱动器"""
    drives = migrator.get_available_drives()
    
    if not drives:
        print("错误：未找到可用的目标驱动器。")
        return None
    
    print(f"\n可用的目标驱动器：")
    for i, drive in enumerate(drives, 1):
        print(f"{i}. {drive}")
    
    while True:
        try:
            choice = input(f"\n请选择目标驱动器 (1-{len(drives)}): ").strip()
            idx = int(choice) - 1
            
            if 0 <= idx < len(drives):
                return drives[idx]
            else:
                print(f"无效的选择，请输入 1-{len(drives)} 之间的数字。")
                
        except ValueError:
            print("请输入有效的数字。")
        except KeyboardInterrupt:
            print("\n操作已取消。")
            return None


def confirm_migration(selected_software, target_drive):
    """确认迁移操作"""
    total_size = sum(software.get('size', 0) for software in selected_software)
    
    print(f"\n迁移信息：")
    print(f"目标驱动器: {target_drive}")
    print(f"软件数量: {len(selected_software)}")
    print(f"总大小: {format_size(total_size)}")
    print("\n要迁移的软件：")
    
    for software in selected_software:
        print(f"  - {software['name']}")
    
    while True:
        confirm = input(f"\n确认开始迁移吗？(y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            return True
        elif confirm in ['n', 'no']:
            return False
        else:
            print("请输入 y 或 n。")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Windows软件迁移工具")
    parser.add_argument("--list", action="store_true", help="仅列出可迁移的软件")
    parser.add_argument("--migrated", action="store_true", help="列出已迁移的软件")
    parser.add_argument("--cleanup", action="store_true", help="清理所有备份目录")
    parser.add_argument("--drive", help="指定目标驱动器（如 D:）")
    parser.add_argument("--software", nargs="+", help="指定要迁移的软件名称")
    parser.add_argument("--auto", action="store_true", help="自动模式，不询问确认")
    
    args = parser.parse_args()
    
    print("Windows软件迁移工具")
    print("=" * 50)
    
    # 创建迁移器实例
    migrator = SoftwareMigrator()
    
    # 扫描软件
    print("正在扫描可迁移的软件...")
    software_list = migrator.scan_installed_software()
    
    if not software_list:
        print("未找到可迁移的软件。")
        return
    
    # 仅列出软件
    if args.list:
        print_software_list(software_list)
        return
    
    # 列出已迁移的软件
    if args.migrated:
        migrated_software = migrator.get_migrated_software_list()
        if migrated_software:
            print(f"\n已迁移的软件列表：")
            print_software_list(migrated_software)
        else:
            print("\n没有找到已迁移的软件。")
        return
    
    # 清理备份目录
    if args.cleanup:
        print("正在清理备份目录...")
        cleanup_result = migrator.cleanup_all_backup_directories()
        
        total_freed_mb = cleanup_result["total_freed_space"] / (1024 * 1024)
        
        if cleanup_result["cleaned_directories"]:
            print(f"\n清理完成！")
            print(f"总共释放空间: {total_freed_mb:.1f} MB")
            print(f"清理的目录数量: {len(cleanup_result['cleaned_directories'])}")
            
            for cleaned in cleanup_result["cleaned_directories"]:
                print(f"  - {cleaned['path']} ({cleaned['size_mb']:.1f} MB)")
        else:
            print("\n没有找到需要清理的备份目录。")
        
        if cleanup_result["failed_directories"]:
            print(f"\n清理失败的目录:")
            for failed in cleanup_result["failed_directories"]:
                print(f"  - {failed['path']}: {failed['error']}")
        
        return
    
    # 选择软件
    if args.software:
        # 根据名称选择软件
        selected_software = []
        for name in args.software:
            found = False
            for software in software_list:
                if name.lower() in software['name'].lower():
                    selected_software.append(software)
                    found = True
                    break
            if not found:
                print(f"警告：未找到软件 '{name}'")
        
        if not selected_software:
            print("未找到指定的软件。")
            return
    else:
        # 交互式选择
        print_software_list(software_list)
        selected_software = get_user_selection(software_list)
        
        if not selected_software:
            return
    
    # 选择目标驱动器
    if args.drive:
        target_drive = args.drive
        if not os.path.exists(target_drive):
            print(f"错误：驱动器 {target_drive} 不存在。")
            return
    else:
        target_drive = get_target_drive(migrator)
        if not target_drive:
            return
    
    # 确认迁移
    if not args.auto:
        if not confirm_migration(selected_software, target_drive):
            print("迁移已取消。")
            return
    
    # 执行迁移
    print(f"\n开始迁移 {len(selected_software)} 个软件到 {target_drive}...")
    
    success_count = 0
    failed_count = 0
    
    for i, software in enumerate(selected_software, 1):
        print(f"\n[{i}/{len(selected_software)}] 正在迁移: {software['name']}")
        
        try:
            if migrator.migrate_software(software, target_drive):
                print(f"✓ {software['name']} 迁移成功")
                success_count += 1
            else:
                print(f"✗ {software['name']} 迁移失败")
                failed_count += 1
        except Exception as e:
            print(f"✗ {software['name']} 迁移出错: {e}")
            failed_count += 1
    
    # 显示结果
    print(f"\n迁移完成！")
    print(f"成功: {success_count} 个")
    print(f"失败: {failed_count} 个")
    
    if failed_count > 0:
        print("\n注意：部分软件迁移失败，请检查日志文件了解详细信息。")
    
    print(f"\n迁移历史已保存到 'migration_history.json'")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n操作已取消。")
        sys.exit(1)
    except Exception as e:
        print(f"\n程序出错: {e}")
        sys.exit(1) 