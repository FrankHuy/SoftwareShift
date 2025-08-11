"""
注册表管理器

负责处理软件迁移过程中的注册表操作。
"""

import winreg
from typing import Dict, Any, List
from ..utils.logger import get_logger


class RegistryManager:
    """注册表管理器"""
    
    def __init__(self):
        self.logger = get_logger("registry")
    
    def backup_registry_entries(self, software: Dict) -> Dict:
        """备份注册表项"""
        # TODO: 实现注册表备份逻辑
        self.logger.info(f"备份软件 {software['name']} 的注册表项")
        return {}
    
    def update_registry_entries(self, software: Dict, new_path: str) -> bool:
        """更新注册表项"""
        # TODO: 实现注册表更新逻辑
        self.logger.info(f"更新软件 {software['name']} 的注册表项到: {new_path}")
        return True
    
    def restore_registry_entries(self, backup: Dict):
        """恢复注册表项"""
        # TODO: 实现注册表恢复逻辑
        self.logger.info("恢复注册表项")
    
    def find_registry_entries(self, software_name: str) -> List[Dict]:
        """查找软件的注册表项"""
        entries = []
        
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
                                if self._matches_software(subkey_handle, software_name):
                                    entries.append({
                                        "hkey": hkey,
                                        "subkey": subkey,
                                        "name": subkey_name,
                                        "handle": subkey_handle
                                    })
                        except Exception:
                            continue
            except Exception as e:
                self.logger.warning(f"查找注册表项时出错: {e}")
                continue
        
        return entries
    
    def _matches_software(self, key_handle, software_name: str) -> bool:
        """检查注册表项是否匹配软件"""
        try:
            display_name = winreg.QueryValueEx(key_handle, "DisplayName")[0]
            return software_name.lower() in display_name.lower()
        except:
            return False 