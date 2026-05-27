# API 参考文档

## TodoManager 类

### 构造函数

```python
TodoManager(data_file: Optional[str] = None)
```

**参数：**
- `data_file` (str, optional): JSON 存储文件的路径。如果为 None，使用默认路径 `~/.spark-todo/todos.json`。

**示例：**
```python
# 使用默认路径
manager = TodoManager()

# 使用自定义路径
manager = TodoManager("/path/to/todos.json")
```

---

### add()

```python
add(title: str, description: str = "", priority: str = "medium") -> Dict
```

添加一个新的待办项。

**参数：**
- `title` (str): 待办标题，不能为空。支持 Unicode 和 Emoji。
- `description` (str, optional): 详细描述。默认为空字符串。
- `priority` (str, optional): 优先级。可选值：`"low"`, `"medium"`, `"high"`。默认为 `"medium"`。

**返回：**
- (Dict): 创建的待办对象，包含 id、created_at 等字段。

**异常：**
- `ValueError`: 当 title 为空或仅包含空白字符时抛出。

**示例：**
```python
todo = manager.add(
    title="完成报告 📊",
    description="Q2 季度总结",
    priority="high"
)
print(todo["id"])  # UUID
```

---

### list_all()

```python
list_all(show_completed: bool = True) -> List[Dict]
```

列出所有待办项。

**参数：**
- `show_completed` (bool, optional): 是否显示已完成的待办。默认为 True。

**返回：**
- (List[Dict]): 待办对象列表。空列表时返回 []，不抛出异常。

**示例：**
```python
# 所有待办
all_todos = manager.list_all()

# 只看未完成
pending = manager.list_all(show_completed=False)
```

---

### complete()

```python
complete(todo_id: str) -> Optional[Dict]
```

标记一个待办为已完成。

**参数：**
- `todo_id` (str): 待办的 UUID。

**返回：**
- (Dict | None): 更新后的待办对象。如果未找到，返回 None。

**示例：**
```python
result = manager.complete("abc123-...")
if result:
    print("标记成功")
else:
    print("未找到该待办")
```

---

### delete()

```python
delete(todo_id: str) -> bool
```

删除一个待办。

**参数：**
- `todo_id` (str): 待办的 UUID。

**返回：**
- (bool): 删除成功返回 True，未找到返回 False。

**示例：**
```python
if manager.delete("abc123-..."):
    print("删除成功")
```

---

### search()

```python
search(keyword: str) -> List[Dict]
```

按关键词搜索待办。在标题和描述中匹配，不区分大小写。

**参数：**
- `keyword` (str): 搜索关键词。

**返回：**
- (List[Dict]): 匹配的待办列表。关键词为空时返回空列表。

**示例：**
```python
results = manager.search("报告")
for todo in results:
    print(todo["title"])
```

---

### export_markdown()

```python
export_markdown(output_path: Optional[str] = None) -> str
```

导出待办为 Markdown 格式的日报。

**参数：**
- `output_path` (str, optional): 输出文件路径。如果为 None，仅返回 Markdown 字符串。

**返回：**
- (str): Markdown 格式的报告内容。

**示例：**
```python
# 只获取字符串
markdown = manager.export_markdown()

# 写入文件
manager.export_markdown("/tmp/daily.md")
```

---

### clear_completed()

```python
clear_completed() -> int
```

清除所有已完成的待办。

**返回：**
- (int): 被清除的待办数量。

**示例：**
```python
count = manager.clear_completed()
print(f"清除了 {count} 条已完成待办")
```

---

## Todo 对象结构

每个待办项是一个字典，包含以下字段：

```python
{
    "id": "550e8400-e29b-41d4-a716-446655440000",  # UUID
    "title": "待办标题",
    "description": "详细描述",
    "priority": "high",        # low/medium/high
    "completed": False,        # 是否完成
    "created_at": "2026-05-27T16:30:00.000000",  # ISO 时间
    "completed_at": None       # 完成时间（未完成时为 None）
}
```

---

## 边界情况处理

| 场景 | 行为 |
|------|------|
| 空待办列表 | `list_all()` 返回空列表 |
| 空标题 | `add()` 抛出 ValueError |
| 文件损坏 | 自动降级为空列表 |
| 不存在的 ID | `complete()` 返回 None，`delete()` 返回 False |
| 空搜索关键词 | `search()` 返回空列表 |
| 并发写入 | 使用原子写入防止损坏 |
| Unicode/Emoji | 完整支持，UTF-8 编码 |
| 特殊字符（引号、反斜杠等） | 正常存储，JSON 转义 |
