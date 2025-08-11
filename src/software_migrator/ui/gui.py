"""
图形用户界面

提供友好的图形界面供用户操作软件迁移工具。
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
from ..core.migrator import SoftwareMigrator
from ..utils.logger import get_logger


class SoftwareMigratorGUI:
    """软件迁移工具图形界面"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Windows软件迁移工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        self.logger = get_logger("gui")
        self.migrator = SoftwareMigrator()
        self.software_list = []
        self.selected_software = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="Windows软件迁移工具", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 扫描按钮
        scan_button = ttk.Button(main_frame, text="扫描可迁移软件", 
                                command=self.scan_software)
        scan_button.grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        
        # 进度条
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(0, 10))
        
        # 软件列表框架
        list_frame = ttk.LabelFrame(main_frame, text="可迁移的软件", padding="5")
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # 创建树形视图
        columns = ("软件名称", "安装路径", "大小", "状态")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # 设置列标题
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 绑定选择事件
        self.tree.bind("<<TreeviewSelect>>", self.on_software_select)
        
        # 目标驱动器选择
        drive_frame = ttk.LabelFrame(main_frame, text="迁移设置", padding="5")
        drive_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(drive_frame, text="目标驱动器:").grid(row=0, column=0, sticky=tk.W)
        self.drive_var = tk.StringVar()
        self.drive_combo = ttk.Combobox(drive_frame, textvariable=self.drive_var, state="readonly")
        self.drive_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        
        # 更新驱动器列表
        self.update_drive_list()
        
        # 统计信息
        info_frame = ttk.Frame(main_frame)
        info_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.total_size_label = ttk.Label(info_frame, text="总大小: 0 MB")
        self.total_size_label.grid(row=0, column=0, sticky=tk.W)
        
        self.selected_count_label = ttk.Label(info_frame, text="已选择: 0 个软件")
        self.selected_count_label.grid(row=0, column=1, sticky=tk.W, padx=(20, 0))
        
        # 操作按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(10, 0))
        
        self.select_all_button = ttk.Button(button_frame, text="全选", 
                                           command=self.select_all_software)
        self.select_all_button.grid(row=0, column=0, padx=(0, 10))
        
        self.deselect_all_button = ttk.Button(button_frame, text="取消全选", 
                                             command=self.deselect_all_software)
        self.deselect_all_button.grid(row=0, column=1, padx=(0, 10))
        
        self.migrate_button = ttk.Button(button_frame, text="开始迁移", 
                                        command=self.start_migration, state="disabled")
        self.migrate_button.grid(row=0, column=2, padx=(0, 10))
        
        self.quit_button = ttk.Button(button_frame, text="退出", 
                                     command=self.root.quit)
        self.quit_button.grid(row=0, column=3)
        
    def update_drive_list(self):
        """更新驱动器列表"""
        drives = self.migrator.get_available_drives()
        self.drive_combo['values'] = drives
        if drives:
            self.drive_combo.set(drives[0])
    
    def scan_software(self):
        """扫描软件"""
        def scan_thread():
            self.progress.start()
            self.software_list = self.migrator.scan_installed_software()
            
            # 在主线程中更新UI
            self.root.after(0, self.update_software_list)
            self.root.after(0, self.progress.stop)
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def update_software_list(self):
        """更新软件列表"""
        # 清空现有项目
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 添加软件到列表
        for software in self.software_list:
            size_mb = software.get('size', 0) / (1024 * 1024)
            size_str = f"{size_mb:.1f} MB" if size_mb > 0 else "未知"
            
            self.tree.insert("", "end", values=(
                software['name'],
                software['install_path'],
                size_str,
                "可迁移"
            ))
        
        self.update_statistics()
    
    def on_software_select(self, event):
        """软件选择事件"""
        selected_items = self.tree.selection()
        self.selected_software = []
        
        for item in selected_items:
            values = self.tree.item(item, "values")
            software_name = values[0]
            
            # 找到对应的软件信息
            for software in self.software_list:
                if software['name'] == software_name:
                    self.selected_software.append(software)
                    break
        
        self.update_statistics()
        self.update_migrate_button()
    
    def select_all_software(self):
        """全选软件"""
        for item in self.tree.get_children():
            self.tree.selection_add(item)
        self.on_software_select(None)
    
    def deselect_all_software(self):
        """取消全选"""
        self.tree.selection_remove(self.tree.selection())
        self.on_software_select(None)
    
    def update_statistics(self):
        """更新统计信息"""
        total_size = sum(software.get('size', 0) for software in self.selected_software)
        total_size_mb = total_size / (1024 * 1024)
        
        self.total_size_label.config(text=f"总大小: {total_size_mb:.1f} MB")
        self.selected_count_label.config(text=f"已选择: {len(self.selected_software)} 个软件")
    
    def update_migrate_button(self):
        """更新迁移按钮状态"""
        if self.selected_software and self.drive_var.get():
            self.migrate_button.config(state="normal")
        else:
            self.migrate_button.config(state="disabled")
    
    def start_migration(self):
        """开始迁移"""
        if not self.selected_software:
            messagebox.showwarning("警告", "请先选择要迁移的软件")
            return
        
        if not self.drive_var.get():
            messagebox.showwarning("警告", "请选择目标驱动器")
            return
        
        # 确认对话框
        total_size = sum(software.get('size', 0) for software in self.selected_software)
        total_size_mb = total_size / (1024 * 1024)
        
        result = messagebox.askyesno(
            "确认迁移",
            f"确定要迁移 {len(self.selected_software)} 个软件到 {self.drive_var.get()} 吗？\n"
            f"总大小: {total_size_mb:.1f} MB\n\n"
            "注意：迁移过程中请勿关闭程序或重启计算机。"
        )
        
        if result:
            self.perform_migration()
    
    def perform_migration(self):
        """执行迁移"""
        def migration_thread():
            self.progress.start()
            
            success_count = 0
            failed_count = 0
            
            for i, software in enumerate(self.selected_software):
                # 更新进度
                progress_text = f"正在迁移: {software['name']} ({i+1}/{len(self.selected_software)})"
                self.root.after(0, lambda: self.root.title(f"Windows软件迁移工具 - {progress_text}"))
                
                # 执行迁移
                if self.migrator.migrate_software(software, self.drive_var.get()):
                    success_count += 1
                else:
                    failed_count += 1
            
            # 完成后的处理
            self.root.after(0, lambda: self.migration_completed(success_count, failed_count))
            self.root.after(0, self.progress.stop)
            self.root.after(0, lambda: self.root.title("Windows软件迁移工具"))
        
        threading.Thread(target=migration_thread, daemon=True).start()
    
    def migration_completed(self, success_count, failed_count):
        """迁移完成处理"""
        message = f"迁移完成！\n成功: {success_count} 个\n失败: {failed_count} 个"
        
        if failed_count > 0:
            messagebox.showwarning("迁移完成", message)
        else:
            messagebox.showinfo("迁移完成", message)
        
        # 重新扫描软件列表
        self.scan_software()
    
    def run(self):
        """运行GUI"""
        self.root.mainloop() 