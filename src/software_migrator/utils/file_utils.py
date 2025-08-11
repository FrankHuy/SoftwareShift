"""
文件操作工具函数
"""

import os
import shutil
from typing import List, Dict


def format_size(size_bytes: int) -> str:
    """格式化文件大小显示"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def get_directory_size(directory: str) -> int:
    """获取目录大小（字节）"""
    total_size = 0
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                try:
                    file_path = os.path.join(root, file)
                    if os.path.exists(file_path):
                        total_size += os.path.getsize(file_path)
                except:
                    continue
    except:
        pass
    return total_size


def has_executable_files(directory: str) -> bool:
    """检查目录是否包含可执行文件"""
    exe_extensions = {'.exe', '.bat', '.cmd', '.msi'}
    
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if any(file.lower().endswith(ext) for ext in exe_extensions):
                    return True
    except:
        pass
    return False


def safe_remove_directory(directory: str) -> bool:
    """安全删除目录"""
    try:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            return True
    except Exception:
        pass
    return False


def create_directory_if_not_exists(directory: str) -> bool:
    """创建目录（如果不存在）"""
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception:
        return False 