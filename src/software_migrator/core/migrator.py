"""
软件迁移器

主要的迁移逻辑实现，整合扫描器、注册表管理器等功能。
"""

import os
import shutil
import json
import glob
from typing import List, Dict
from .scanner import SoftwareScanner
from .registry import RegistryManager
from ..utils.file_utils import get_directory_size, safe_remove_directory, create_directory_if_not_exists
from ..utils.system_utils import has_admin_privileges, is_software_running, get_available_drives
from ..utils.logger import get_logger


class SoftwareMigrator:
    """Windows软件迁移工具"""
    
    def __init__(self):
        self.logger = get_logger("migrator")
        self.scanner = SoftwareScanner()
        self.registry_manager = RegistryManager()
        self.migratable_software = []
        self.migration_log = []
    
    def scan_installed_software(self) -> List[Dict]:
        """扫描C盘安装的软件"""
        self.logger.info("开始扫描C盘安装的软件...")
        
        # 使用扫描器扫描软件
        software_list = self.scanner.scan_installed_software()
        
        # 过滤出可迁移的软件
        self.migratable_software = self._filter_migratable_software(software_list)
        
        # 统计已迁移的软件
        migrated_count = len([s for s in software_list if self._is_already_migrated(s.get("install_path", ""))])
        
        self.logger.info(f"找到 {len(self.migratable_software)} 个可迁移的软件，{migrated_count} 个已迁移的软件")
        return self.migratable_software
    
    def _filter_migratable_software(self, software_list: List[Dict]) -> List[Dict]:
        """过滤出可迁移的软件"""
        migratable = []
        
        for software in software_list:
            if self._is_migratable(software):
                migratable.append(software)
                
        return migratable
    
    def _is_migratable(self, software: Dict) -> bool:
        """判断软件是否可迁移"""
        install_path = software.get("install_path", "")
        
        # 检查路径是否存在
        if not os.path.exists(install_path):
            return False
            
        # 检查是否已经迁移
        if self._is_already_migrated(install_path):
            return False
            
        # 排除系统关键软件
        system_software = {
            "Windows", "Microsoft", "Intel", "AMD", "NVIDIA", 
            "Realtek", "Synaptics", "Dell", "HP", "Lenovo"
        }
        
        software_name = software.get("name", "").lower()
        for sys_soft in system_software:
            if sys_soft.lower() in software_name:
                return False
                
        # 检查是否正在运行
        if is_software_running(install_path):
            return False
            
        return True
    
    def _is_already_migrated(self, install_path: str) -> bool:
        """检查软件是否已经迁移"""
        try:
            # 检查是否存在备份目录
            backup_path = install_path + "_backup"
            if os.path.exists(backup_path):
                self.logger.info(f"检测到已迁移的软件: {install_path} (存在备份目录)")
                return True
            
            # 检查是否是符号链接
            if os.path.islink(install_path):
                self.logger.info(f"检测到已迁移的软件: {install_path} (是符号链接)")
                return True
            
            # 检查是否存在重定向批处理文件
            redirect_bat = install_path + "_redirect.bat"
            if os.path.exists(redirect_bat):
                self.logger.info(f"检测到已迁移的软件: {install_path} (存在重定向文件)")
                return True
            
            # 检查目录是否为空
            if os.path.exists(install_path) and os.path.isdir(install_path):
                try:
                    if not os.listdir(install_path):
                        self.logger.info(f"检测到已迁移的软件: {install_path} (目录为空)")
                        return True
                except:
                    pass
            
            return False
            
        except Exception as e:
            self.logger.warning(f"检查迁移状态时出错: {e}")
            return False
    
    def migrate_software(self, software: Dict, target_drive: str) -> bool:
        """迁移单个软件"""
        try:
            self.logger.info(f"开始迁移软件: {software['name']}")
            
            # 创建目标目录
            target_path = self._create_target_path(software, target_drive)
            
            # 备份注册表项
            registry_backup = self.registry_manager.backup_registry_entries(software)
            
            # 复制文件
            if not self._copy_software_files(software['install_path'], target_path):
                return False
                
            # 更新注册表
            if not self.registry_manager.update_registry_entries(software, target_path):
                self.registry_manager.restore_registry_entries(registry_backup)
                return False
                
            # 尝试创建符号链接，如果失败则使用替代方案
            backup_path = software['install_path'] + "_backup"
            if not self._create_symbolic_link(software['install_path'], target_path):
                self.logger.warning(f"无法创建符号链接，将使用替代方案")
                self._create_alternative_link(software['install_path'], target_path)
            else:
                # 成功创建符号链接后，删除备份目录以释放空间
                self._cleanup_backup_directory(backup_path)
            
            # 记录迁移日志
            self._log_migration(software, target_path)
            
            self.logger.info(f"软件 {software['name']} 迁移完成")
            return True
            
        except Exception as e:
            self.logger.error(f"迁移软件 {software['name']} 时出错: {e}")
            return False
    
    def _create_target_path(self, software: Dict, target_drive: str) -> str:
        """创建目标路径"""
        software_name = software['name'].replace(" ", "_")
        target_path = os.path.join(target_drive, "MigratedSoftware", software_name)
        
        create_directory_if_not_exists(target_path)
        return target_path
    
    def _copy_software_files(self, source_path: str, target_path: str) -> bool:
        """复制软件文件"""
        try:
            shutil.copytree(source_path, target_path, dirs_exist_ok=True)
            return True
        except Exception as e:
            self.logger.error(f"复制文件时出错: {e}")
            return False
    
    def _create_symbolic_link(self, original_path: str, new_path: str) -> bool:
        """创建符号链接"""
        try:
            # 检查是否有管理员权限
            if not has_admin_privileges():
                self.logger.warning("没有管理员权限，无法创建符号链接")
                return False
            
            if os.path.exists(original_path):
                # 重命名原目录而不是删除
                backup_path = original_path + "_backup"
                if os.path.exists(backup_path):
                    shutil.rmtree(backup_path)
                os.rename(original_path, backup_path)
            
            os.symlink(new_path, original_path, target_is_directory=True)
            self.logger.info(f"成功创建符号链接: {original_path} -> {new_path}")
            return True
            
        except Exception as e:
            self.logger.warning(f"创建符号链接失败: {e}")
            return False
    
    def _create_alternative_link(self, original_path: str, new_path: str):
        """创建替代链接（批处理文件）"""
        try:
            # 创建批处理文件来重定向路径
            batch_file = original_path + "_redirect.bat"
            with open(batch_file, "w", encoding="utf-8") as f:
                f.write(f'@echo off\n')
                f.write(f'cd /d "{new_path}"\n')
                f.write(f'start "" "{new_path}"\n')
            
            self.logger.info(f"创建替代链接文件: {batch_file}")
            
            # 创建说明文件
            readme_file = original_path + "_README.txt"
            with open(readme_file, "w", encoding="utf-8") as f:
                f.write(f"软件已迁移到: {new_path}\n")
                f.write(f"原路径: {original_path}\n")
                f.write(f"请使用批处理文件启动软件: {batch_file}\n")
                f.write(f"或直接访问新路径: {new_path}\n")
            
            # 删除原目录以释放空间
            if os.path.exists(original_path):
                original_size = get_directory_size(original_path)
                original_size_mb = original_size / (1024 * 1024)
                
                try:
                    shutil.rmtree(original_path)
                    self.logger.info(f"已删除原目录: {original_path}")
                    self.logger.info(f"释放空间: {original_size_mb:.1f} MB")
                except Exception as e:
                    self.logger.warning(f"删除原目录失败: {e}")
                    self.logger.warning(f"请手动删除目录: {original_path}")
            
        except Exception as e:
            self.logger.error(f"创建替代链接失败: {e}")
    
    def _cleanup_backup_directory(self, backup_path: str):
        """清理备份目录以释放空间"""
        try:
            if os.path.exists(backup_path):
                # 计算备份目录大小
                backup_size = get_directory_size(backup_path)
                backup_size_mb = backup_size / (1024 * 1024)
                
                # 删除备份目录
                shutil.rmtree(backup_path)
                
                self.logger.info(f"已删除备份目录: {backup_path}")
                self.logger.info(f"释放空间: {backup_size_mb:.1f} MB")
                
        except Exception as e:
            self.logger.warning(f"删除备份目录失败: {e}")
            self.logger.warning(f"请手动删除备份目录: {backup_path}")
    
    def _log_migration(self, software: Dict, target_path: str):
        """记录迁移日志"""
        migration_info = {
            "software_name": software['name'],
            "original_path": software['install_path'],
            "new_path": target_path,
            "migration_time": str(os.path.getctime(target_path))
        }
        self.migration_log.append(migration_info)
        
        # 保存到文件
        with open("migration_history.json", "w", encoding="utf-8") as f:
            json.dump(self.migration_log, f, ensure_ascii=False, indent=2)
    
    def get_available_drives(self) -> List[str]:
        """获取可用的驱动器"""
        return get_available_drives()
    
    def estimate_migration_size(self, selected_software: List[Dict]) -> int:
        """估算迁移所需空间"""
        total_size = 0
        for software in selected_software:
            total_size += software.get('size', 0)
        return total_size
    
    def get_migrated_software_list(self) -> List[Dict]:
        """获取已迁移的软件列表"""
        migrated_software = []
        
        # 扫描所有软件
        all_software = self.scanner.scan_installed_software()
        
        # 找出已迁移的软件
        for software in all_software:
            if self._is_already_migrated(software.get("install_path", "")):
                migrated_software.append(software)
        
        return migrated_software
    
    def cleanup_all_backup_directories(self) -> Dict:
        """清理所有备份目录"""
        cleanup_result = {
            "total_freed_space": 0,
            "cleaned_directories": [],
            "failed_directories": []
        }
        
        # 扫描所有可能的备份目录
        backup_patterns = [
            "C:\\Program Files\\*_backup",
            "C:\\Program Files (x86)\\*_backup"
        ]
        
        for pattern in backup_patterns:
            try:
                backup_dirs = glob.glob(pattern)
                for backup_dir in backup_dirs:
                    if os.path.exists(backup_dir):
                        try:
                            # 计算目录大小
                            dir_size = get_directory_size(backup_dir)
                            dir_size_mb = dir_size / (1024 * 1024)
                            
                            # 删除目录
                            shutil.rmtree(backup_dir)
                            
                            cleanup_result["total_freed_space"] += dir_size
                            cleanup_result["cleaned_directories"].append({
                                "path": backup_dir,
                                "size_mb": dir_size_mb
                            })
                            
                            self.logger.info(f"已清理备份目录: {backup_dir} ({dir_size_mb:.1f} MB)")
                            
                        except Exception as e:
                            cleanup_result["failed_directories"].append({
                                "path": backup_dir,
                                "error": str(e)
                            })
                            self.logger.warning(f"清理备份目录失败: {backup_dir} - {e}")
            except Exception as e:
                self.logger.warning(f"扫描备份目录模式失败: {pattern} - {e}")
        
        total_freed_mb = cleanup_result["total_freed_space"] / (1024 * 1024)
        self.logger.info(f"清理完成，总共释放空间: {total_freed_mb:.1f} MB")
        
        return cleanup_result 