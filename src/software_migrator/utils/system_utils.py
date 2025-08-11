"""
系统操作工具函数
"""

import os
import psutil
import win32api
import ctypes
from typing import List


def has_admin_privileges() -> bool:
    """检查是否有管理员权限"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def get_available_drives() -> List[str]:
    """获取可用的驱动器"""
    drives = []
    try:
        for drive in win32api.GetLogicalDriveStrings().split('\000')[:-1]:
            if drive != "C:\\" and os.path.exists(drive):
                drives.append(drive)
    except:
        pass
    return drives


def is_software_running(install_path: str) -> bool:
    """检查软件是否正在运行"""
    try:
        for proc in psutil.process_iter(['pid', 'exe']):
            try:
                if proc.info['exe'] and install_path in proc.info['exe']:
                    return True
            except:
                continue
    except:
        pass
    return False


def is_windows_system() -> bool:
    """检查是否为Windows系统"""
    return os.name == 'nt'


def get_system_info() -> dict:
    """获取系统信息"""
    try:
        return {
            "platform": os.name,
            "is_windows": is_windows_system(),
            "has_admin": has_admin_privileges(),
            "available_drives": get_available_drives()
        }
    except Exception:
        return {
            "platform": os.name,
            "is_windows": is_windows_system(),
            "has_admin": False,
            "available_drives": []
        } 