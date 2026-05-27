# Spark CLI Todo Manager

一个轻量级的命令行待办事项管理工具，专为 Hermes Agent 生态设计。使用本地 JSON 文件存储数据，支持中文、Emoji 和特殊字符，提供 Markdown 日报导出功能。

## 功能特性

- ✅ **添加待办**：支持标题、描述、优先级（低/中/高）
- 📋 **查看列表**：支持显示全部或仅显示待处理
- ☑️ **标记完成**：一键标记待办为已完成
- 🗑️ **删除待办**：删除不需要的待办项
- 🔍 **关键词搜索**：在标题和描述中搜索，不区分大小写
- 📝 **Markdown 导出**：生成美观的每日报告，可直接发送到飞书
- 🧹 **清理已完成**：批量清除已完成的待办
- 💾 **本地存储**：JSON 文件存储，无需数据库
- 🔒 **原子写入**：防止文件损坏和写入冲突
- 🌐 **Unicode 支持**：完美支持中文、Emoji 和特殊符号

## 项目结构

```
spark-cli-todo-manager-skill/
├── SKILL.md              # Hermes Skill 入口文档
├── README.md             # 项目说明
├── .gitignore            # Git 忽略文件
├── scripts/
│   ├── __init__.py
│   ├── todo_manager.py   # 核心 Todo 管理模块
│   └── cli.py            # 命令行接口
├── references/
│   ├── usage.md          # 使用文档
│   └── api.md            # API 参考
└── tests/
    ├── __init__.py
    └── test_todo_manager.py  # pytest 测试用例
```

## 安装

### 前置要求

- Python 3.8 或更高版本
- pytest（运行测试需要）

### 克隆仓库

```bash
git clone https://github.com/your-username/spark-cli-todo-manager-skill.git
cd spark-cli-todo-manager-skill
```

### 安装为命令行工具

```bash
# 添加到 PATH（可选）
pip install -e .
```

## 部署到 Hermes Skills

### 方法一：符号链接（推荐）

```bash
# 创建 skills 目录（如果不存在）
mkdir -p ~/.hermes/skills/

# 创建符号链接
ln -s /path/to/spark-cli-todo-manager-skill ~/.hermes/skills/spark-cli-todo-manager
```

### 方法二：直接复制

```bash
mkdir -p ~/.hermes/skills/
cp -r spark-cli-todo-manager-skill ~/.hermes/skills/spark-cli-todo-manager
```

### 验证安装

在 Hermes 对话中使用 `skill_view()` 验证：

```python
skill_view(name='spark-cli-todo-manager')
```

成功的话会看到 SKILL.md 的内容，说明 Skill 已正确安装。

## 使用方法

### Python API

```python
from scripts.todo_manager import TodoManager

# 初始化管理器
manager = TodoManager()

# 添加待办
todo = manager.add(
    title="完成项目报告",
    description="包含 Q2 数据分析",
    priority="high"
)
print(f"已添加: {todo['id']}")

# 查看所有待办
all_todos = manager.list_all()
print(f"共有 {len(all_todos)} 个待办")

# 只查看未完成
pending = manager.list_all(show_completed=False)

# 标记完成
manager.complete(todo["id"])

# 搜索待办
results = manager.search("报告")
print(f"找到 {len(results)} 条匹配")

# 导出 Markdown 日报
markdown = manager.export_markdown("daily_report.md")
print("日报已导出")

# 清除已完成
cleared = manager.clear_completed()
print(f"清除了 {cleared} 条已完成待办")
```

### 命令行

```bash
# 添加待办
spark-todo add "写周报" -d "本周五前完成" -p high

# 查看列表
spark-todo list
spark-todo list --pending  # 只显示未完成

# 标记完成
spark-todo done <todo-id>

# 删除
spark-todo delete <todo-id>

# 搜索
spark-todo search "周报"

# 导出 Markdown
spark-todo export -o daily.md

# 清除已完成
spark-todo clear

# 自定义数据文件
spark-todo --data-file /path/to/todos.json list
```

### 导出飞书日报

```python
from scripts.todo_manager import TodoManager

manager = TodoManager()
markdown = manager.export_markdown()

# 直接将 markdown 内容发送到飞书
# send_message(target='feishu', message=markdown)
```

## 运行测试

```bash
# 安装 pytest
pip install pytest

# 运行所有测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ --cov=scripts --cov-report=term-missing
```

测试覆盖的场景：
- 基本的 CRUD 操作
- 空列表不崩溃
- 空标题抛出明确错误
- Unicode/Emoji 支持
- 特殊字符处理
- 文件损坏时的优雅降级
- 原子写入防止损坏
- 搜索的大小写不敏感
- Markdown 导出
- 跨实例数据持久化

## 数据存储

默认数据文件位置：`~/.spark-todo/todos.json`

JSON 格式：
```json
[
  {
    "id": "uuid",
    "title": "待办标题",
    "description": "描述",
    "priority": "high",
    "completed": false,
    "created_at": "2026-05-27T16:00:00",
    "completed_at": null
  }
]
```

## 故障排除

### 权限问题

如果遇到文件权限错误，检查 `~/.spark-todo/` 目录的权限：
```bash
chmod 755 ~/.spark-todo/
```

### 文件损坏

如果 JSON 文件损坏，工具会自动返回空列表，不会崩溃。你可以手动删除损坏的文件，工具会重新创建。

### 中文乱码

确保使用 Python 3.7+，所有文件都使用 UTF-8 编码读写，支持所有 Unicode 字符。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
