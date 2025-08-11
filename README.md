# Windows软件迁移工具

一个用于将C盘安装的软件安全迁移到其他驱动器的Python工具，释放C盘空间的同时保持软件正常运行。

## 功能特性

- 🔍 **智能扫描**: 自动扫描C盘安装的可迁移软件
- 🛡️ **安全迁移**: 使用符号链接保持软件正常运行
- 📊 **详细统计**: 显示软件大小和迁移进度
- 🖥️ **双界面**: 支持图形界面和命令行界面
- 📝 **日志记录**: 完整的迁移日志和历史记录
- ⚡ **批量操作**: 支持同时迁移多个软件
- 🧹 **自动清理**: 迁移完成后自动释放C盘空间

## 项目结构

```
SoftwareShift/
├── src/                          # 源代码目录
│   └── software_migrator/        # 主包
│       ├── __init__.py          # 包初始化
│       ├── core/                # 核心功能模块
│       │   ├── __init__.py
│       │   ├── migrator.py      # 主要迁移逻辑
│       │   ├── scanner.py       # 软件扫描器
│       │   └── registry.py      # 注册表管理器
│       ├── ui/                  # 用户界面模块
│       │   ├── __init__.py
│       │   ├── gui.py          # 图形界面
│       │   └── cli.py          # 命令行界面
│       └── utils/               # 工具模块
│           ├── __init__.py
│           ├── file_utils.py    # 文件操作工具
│           ├── system_utils.py  # 系统操作工具
│           └── logger.py        # 日志工具
├── tests/                       # 测试目录
│   └── test_migrator.py        # 测试文件
├── scripts/                     # 脚本目录
│   ├── run.py                  # Python启动脚本
│   └── run.bat                 # Windows批处理脚本
├── docs/                        # 文档目录
├── requirements.txt             # 依赖包列表
├── setup.py                    # 安装脚本
└── README.md                   # 项目说明
```

## 系统要求

- Windows 10/11
- Python 3.7+
- 管理员权限（推荐）

## 安装方法

### 方法1：使用pip安装

```bash
# 克隆项目
git clone <repository-url>
cd SoftwareShift

# 安装依赖
pip install -r requirements.txt

# 安装项目
pip install -e .
```

### 方法2：直接运行

```bash
# 克隆项目
git clone <repository-url>
cd SoftwareShift

# 安装依赖
pip install -r requirements.txt

# 运行程序
python scripts/run.py
```

## 使用方法

### 图形界面（推荐）

**方法1：使用批处理脚本**
```bash
# 双击运行
scripts/run.bat
```

**方法2：使用Python脚本**
```bash
python scripts/run.py
```

### 命令行界面

```bash
# 启动命令行界面
python scripts/run.py --cli

# 仅列出可迁移软件
python scripts/run.py --list

# 列出已迁移的软件
python scripts/run.py --migrated

# 清理备份目录
python scripts/run.py --cleanup

# 指定目标驱动器和软件
python scripts/run.py --cli --drive D: --software "WinRAR" "Git"

# 自动模式（不询问确认）
python scripts/run.py --cli --drive D: --software "软件名称" --auto
```

### 命令行参数说明

- `--cli`: 使用命令行界面
- `--gui`: 使用图形界面（默认）
- `--list`: 仅列出可迁移的软件
- `--migrated`: 列出已迁移的软件
- `--cleanup`: 清理所有备份目录
- `--drive`: 指定目标驱动器（如 D:）
- `--software`: 指定要迁移的软件名称（可指定多个）
- `--auto`: 自动模式，不询问确认

## 使用步骤

### 图形界面模式

1. 运行程序：`python scripts/run.py` 或双击 `scripts/run.bat`
2. 点击"扫描可迁移软件"按钮
3. 在列表中选择要迁移的软件
4. 选择目标驱动器
5. 点击"开始迁移"按钮
6. 确认迁移操作

### 命令行模式

1. 运行程序：`python scripts/run.py --cli`
2. 程序会自动扫描可迁移的软件
3. 根据提示选择要迁移的软件
4. 选择目标驱动器
5. 确认迁移操作

## 工作原理

1. **扫描阶段**: 
   - 扫描Windows注册表中的软件信息
   - 扫描Program Files和Program Files (x86)目录
   - 过滤出可迁移的非系统软件

2. **迁移阶段**:
   - 复制软件文件到目标驱动器
   - 更新注册表项指向新位置
   - 创建符号链接保持原路径可用
   - 记录迁移历史

3. **清理阶段**:
   - 自动删除备份目录释放C盘空间
   - 提供手动清理功能

4. **安全保证**:
   - 排除系统关键软件
   - 检查软件运行状态
   - 备份注册表项
   - 完整的错误处理和回滚机制

## 注意事项

⚠️ **重要提醒**:

- 建议在迁移前备份重要数据
- 确保目标驱动器有足够空间
- 迁移过程中请勿关闭程序或重启计算机
- 某些软件可能需要重新安装才能正常工作
- 建议以管理员权限运行以获得最佳兼容性

## 开发说明

### 运行测试

```bash
# 运行基本测试
python tests/test_migrator.py

# 运行单元测试
python -m unittest tests/test_migrator.py -v
```

### 代码结构说明

- **core模块**: 包含核心业务逻辑
  - `migrator.py`: 主要的迁移逻辑
  - `scanner.py`: 软件扫描功能
  - `registry.py`: 注册表操作

- **ui模块**: 包含用户界面
  - `gui.py`: 图形用户界面
  - `cli.py`: 命令行界面

- **utils模块**: 包含工具函数
  - `file_utils.py`: 文件操作相关
  - `system_utils.py`: 系统操作相关
  - `logger.py`: 日志记录

### 扩展功能

可以扩展的功能：

- 支持更多文件系统类型
- 添加软件依赖关系检查
- 实现增量迁移
- 添加迁移回滚功能
- 支持网络驱动器迁移
- 添加配置文件支持
- 实现插件系统

## 故障排除

### 常见问题

1. **权限不足**
   - 以管理员身份运行程序

2. **目标驱动器空间不足**
   - 检查目标驱动器可用空间
   - 选择空间更大的驱动器

3. **软件迁移后无法运行**
   - 检查迁移日志文件
   - 尝试重新安装软件

4. **图形界面无法启动**
   - 使用 `--cli` 参数启动命令行界面
   - 检查Python和tkinter是否正确安装

### 日志文件

程序会生成以下日志文件：

- `logs/migration_YYYYMMDD.log`: 详细的迁移过程日志
- `migration_history.json`: 迁移历史记录

## 许可证

本项目采用MIT许可证。

## 贡献

欢迎提交Issue和Pull Request来改进这个工具。

## 免责声明

本工具仅供学习和个人使用。使用本工具进行软件迁移可能有一定风险，请谨慎操作并确保已备份重要数据。作者不对使用本工具造成的任何损失承担责任。 