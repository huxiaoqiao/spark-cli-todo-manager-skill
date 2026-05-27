# 使用文档

## 日常工作流

### 1. 添加今日待办

```bash
spark-todo add "9:00 站会" -p high
spark-todo add "评审 PR" -d "项目 X 的 PR #123" -p medium
spark-todo add "写周报" -d "周五下班前" -p high
```

### 2. 查看待办列表

```bash
# 查看所有待办
spark-todo list

# 只看未完成的
spark-todo list --pending
```

### 3. 完成待办

```bash
spark-todo done <todo-id>
```

提示：待办 ID 可以从 `list` 命令的输出中复制。

### 4. 搜索历史待办

```bash
spark-todo search "周报"
spark-todo search "PR"
```

### 5. 导出飞书日报

每天下班前，导出当日的待办完成情况：

```bash
spark-todo export -o ~/daily-report.md
```

然后将 Markdown 内容复制到飞书，或者直接用 Hermes 的 `send_message` 发送：

```python
from scripts.todo_manager import TodoManager
manager = TodoManager()
markdown = manager.export_markdown()
send_message(target='feishu', message=markdown)
```

### 6. 清理已完成

```bash
# 清理所有已完成的待办（通常周五做）
spark-todo clear
```

## 最佳实践

### 优先级设置建议

- **high**：今天必须完成的重要任务
- **medium**：本周内需要完成的任务
- **low**：有空就做的任务

### 标题规范

- 使用动词开头："完成报告"、"评审代码"、"发送邮件"
- 适当加入 Emoji 让列表更生动
- 保持标题简洁，详细内容写在描述里

### 数据备份

定期备份 `~/.spark-todo/todos.json`：

```bash
cp ~/.spark-todo/todos.json ~/backup/todos-$(date +%Y%m%d).json
```

## 常见问题

**Q: 数据存在哪里？**
A: 默认在 `~/.spark-todo/todos.json`。可以用 `--data-file` 参数指定其他路径。

**Q: 支持多设备同步吗？**
A: 可以将数据文件放在云盘目录（iCloud/Dropbox/OneDrive），然后用 `--data-file` 指向该文件。

**Q: 文件损坏怎么办？**
A: 工具会优雅处理损坏的文件，返回空列表。删除损坏的文件后工具会自动创建新的空文件。

**Q: 可以同时运行多个实例吗？**
A: 可以。使用了原子写入机制，最后一个写入的实例会生效，不会损坏文件。
