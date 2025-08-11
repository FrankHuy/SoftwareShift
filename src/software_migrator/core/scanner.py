"""
软件扫描器

负责扫描系统中安装的软件，识别可迁移的软件。
"""

import os
import winreg
from typing import List, Dict
from ..utils.file_utils import get_directory_size, has_executable_files
from ..utils.logger import get_logger


class SoftwareScanner:
    """软件扫描器"""
    
    def __init__(self):
        self.logger = get_logger("scanner")
    
    def scan_installed_software(self) -> List[Dict]:
        """扫描C盘安装的软件"""
        self.logger.info("开始扫描C盘安装的软件...")
        
        software_list = []
        
        # 扫描注册表中的软件
        software_list.extend(self._scan_registry_software())
        
        # 扫描Program Files目录
        software_list.extend(self._scan_program_files())
        
        # 扫描Program Files (x86)目录
        software_list.extend(self._scan_program_files_x86())
        
        self.logger.info(f"扫描完成，找到 {len(software_list)} 个软件")
        return software_list
    
    def _scan_registry_software(self) -> List[Dict]:
        """扫描注册表中的软件信息"""
        software_list = []
        
        registry_keys = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
        ]
        
        for hkey, subkey in registry_keys:
            try:
                with winreg.OpenKey(hkey, subkey) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            with winreg.OpenKey(key, subkey_name) as subkey_handle:
                                software_info = self._extract_software_info(subkey_handle)
                                if software_info:
                                    software_list.append(software_info)
                        except Exception as e:
                            continue
            except Exception as e:
                self.logger.warning(f"无法访问注册表键 {subkey}: {e}")
                continue
                
        return software_list
    
    def _extract_software_info(self, key_handle) -> Dict:
        """从注册表提取软件信息"""
        try:
            display_name = winreg.QueryValueEx(key_handle, "DisplayName")[0]
            install_location = winreg.QueryValueEx(key_handle, "InstallLocation")[0]
            
            # 只处理C盘安装的软件
            if install_location and install_location.startswith("C:"):
                return {
                    "name": display_name,
                    "install_path": install_location,
                    "source": "registry",
                    "size": get_directory_size(install_location)
                }
        except:
            pass
        return None
    
    def _scan_program_files(self) -> List[Dict]:
        """扫描Program Files目录"""
        return self._scan_directory("C:\\Program Files")
    
    def _scan_program_files_x86(self) -> List[Dict]:
        """扫描Program Files (x86)目录"""
        return self._scan_directory("C:\\Program Files (x86)")
    
    def _scan_directory(self, directory_path: str) -> List[Dict]:
        """扫描指定目录下的软件"""
        software_list = []
        
        if not os.path.exists(directory_path):
            return software_list
            
        try:
            for item in os.listdir(directory_path):
                item_path = os.path.join(directory_path, item)
                if os.path.isdir(item_path):
                    # 检查是否包含可执行文件
                    if has_executable_files(item_path):
                        software_list.append({
                            "name": item,
                            "install_path": item_path,
                            "source": "directory",
                            "size": get_directory_size(item_path)
                        })
        except Exception as e:
            self.logger.warning(f"扫描目录 {directory_path} 时出错: {e}")
            
        return software_list 