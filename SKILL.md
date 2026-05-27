---
name: spark-cli-todo-manager
description: 命令行待办事项管理工具，支持添加、查看、标记完成、删除、搜索，以及导出 Markdown 日报发送到飞书。本地 JSON 存储，无需数据库。
version: 1.0.0
author: Spark
tags: [todo, cli, productivity, markdown]
requires:
  - python >= 3.8
---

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

## 快速开始

### 作为 Python 模块使用

```python
from scripts.todo_manager import TodoManager

# 初始化管理器
manager = TodoManager()

# 添加待办
todo = manager.add("完成项目报告", "包含 Q2 数据", priority="high")

# 查看列表
todos = manager.list_all()

# 标记完成
manager.complete(todo["id"])

# 搜索
results = manager.search("报告")

# 导出 Markdown
markdown = manager.export_markdown("daily_report.md")
```

### 命令行使用

```bash
# 添加待办
spark-todo add "写周报" -d "本周五前完成" -p high

# 查看列表
spark-todo list
spark-todo list --pending  # 只看未完成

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
```

## 数据存储

默认数据文件位置：`~/.spark-todo/todos.json`

支持自定义路径：
```python
manager = TodoManager(data_file="/path/to/todos.json")
```

## 边界情况处理

- 空列表不崩溃
- 空标题抛出明确错误
- 文件损坏时优雅降级
- 原子写入防止并发冲突
- UTF-8 编码支持所有 Unicode 字符
- 不存在的 ID 返回 None/False，不抛出异常

## 相关文件

- `scripts/todo_manager.py` - 核心管理模块
- `scripts/cli.py` - 命令行接口
- `references/usage.md` - 详细使用文档
- `references/api.md` - API 参考文档
- `tests/` - 测试用例
