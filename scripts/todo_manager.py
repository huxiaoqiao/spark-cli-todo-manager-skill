"""
Spark CLI Todo Manager - Core Todo Management Module

Provides functionality for managing todos with JSON storage,
supporting add, list, complete, delete, search, and markdown export.
"""

import json
import os
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class TodoManager:
    """Manages todo items with local JSON file storage."""

    def __init__(self, data_file: Optional[str] = None):
        """
        Initialize TodoManager.

        Args:
            data_file: Path to the JSON storage file.
                       Defaults to ~/.spark-todo/todos.json
        """
        if data_file is None:
            home = Path.home()
            data_dir = home / ".spark-todo"
            data_dir.mkdir(parents=True, exist_ok=True)
            self.data_file = data_dir / "todos.json"
        else:
            self.data_file = Path(data_file)
            self.data_file.parent.mkdir(parents=True, exist_ok=True)

        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create the storage file if it doesn't exist."""
        if not self.data_file.exists():
            self._atomic_write([])

    def _atomic_write(self, data: List[Dict]):
        """
        Write data atomically to prevent file corruption.
        Uses a temporary file + rename pattern to avoid partial writes.
        """
        temp_fd, temp_path = tempfile.mkstemp(
            dir=str(self.data_file.parent),
            prefix=".todo_tmp_",
            suffix=".json"
        )
        try:
            with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            # Atomic rename (works on Windows too for files on same volume)
            os.replace(temp_path, str(self.data_file))
        except Exception:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise

    def _load(self) -> List[Dict]:
        """Load todos from the JSON file."""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, list):
                    return []
                return data
        except (json.JSONDecodeError, FileNotFoundError):
            # Handle corrupted file or missing file
            return []

    def _save(self, todos: List[Dict]):
        """Save todos to the JSON file."""
        self._atomic_write(todos)

    def add(self, title: str, description: str = "", priority: str = "medium") -> Dict:
        """
        Add a new todo item.

        Args:
            title: Todo title (supports unicode/emoji)
            description: Optional detailed description
            priority: Priority level (low/medium/high)

        Returns:
            The created todo item dict
        """
        if not title.strip():
            raise ValueError("Todo title cannot be empty")

        todo = {
            "id": str(uuid.uuid4()),
            "title": title,
            "description": description,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }

        todos = self._load()
        todos.append(todo)
        self._save(todos)
        return todo

    def list_all(self, show_completed: bool = True) -> List[Dict]:
        """
        List all todos.

        Args:
            show_completed: If False, only return incomplete todos

        Returns:
            List of todo items
        """
        todos = self._load()
        if not show_completed:
            todos = [t for t in todos if not t.get("completed", False)]
        return todos

    def complete(self, todo_id: str) -> Optional[Dict]:
        """
        Mark a todo as completed.

        Args:
            todo_id: The UUID of the todo to mark complete

        Returns:
            The updated todo or None if not found
        """
        todos = self._load()
        for todo in todos:
            if todo.get("id") == todo_id:
                todo["completed"] = True
                todo["completed_at"] = datetime.now().isoformat()
                self._save(todos)
                return todo
        return None

    def delete(self, todo_id: str) -> bool:
        """
        Delete a todo.

        Args:
            todo_id: The UUID of the todo to delete

        Returns:
            True if deleted, False if not found
        """
        todos = self._load()
        original_len = len(todos)
        todos = [t for t in todos if t.get("id") != todo_id]

        if len(todos) < original_len:
            self._save(todos)
            return True
        return False

    def search(self, keyword: str) -> List[Dict]:
        """
        Search todos by keyword (matches title and description).
        Case-insensitive, supports unicode.

        Args:
            keyword: Search term

        Returns:
            List of matching todo items
        """
        if not keyword.strip():
            return []

        keyword = keyword.lower()
        todos = self._load()
        results = []

        for todo in todos:
            title = todo.get("title", "").lower()
            desc = todo.get("description", "").lower()
            if keyword in title or keyword in desc:
                results.append(todo)

        return results

    def export_markdown(self, output_path: Optional[str] = None) -> str:
        """
        Export todos as a Markdown daily report.

        Args:
            output_path: Optional path to write the markdown file.
                         If None, returns the markdown string.

        Returns:
            Markdown formatted string
        """
        todos = self._load()
        today = datetime.now().strftime("%Y-%m-%d")

        completed = [t for t in todos if t.get("completed", False)]
        pending = [t for t in todos if not t.get("completed", False)]

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        pending = sorted(pending, key=lambda x: priority_order.get(x.get("priority", "medium"), 1))

        md = [f"# 📋 每日待办报告 - {today}", ""]
        md.append(f"**生成时间**: {datetime.now().strftime('%H:%M:%S')}")
        md.append(f"**总计待办**: {len(todos)} | **已完成**: {len(completed)} | **待处理**: {len(pending)}")
        md.append("")

        if completed:
            md.append("## ✅ 已完成")
            md.append("")
            for todo in completed:
                priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(todo.get("priority", "medium"), "⚪")
                md.append(f"- [x] {priority_icon} **{todo['title']}**")
                if todo.get("description"):
                    md.append(f"  - {todo['description']}")
                if todo.get("completed_at"):
                    completed_time = datetime.fromisoformat(todo["completed_at"]).strftime("%H:%M")
                    md.append(f"  - *完成于 {completed_time}*")
            md.append("")

        if pending:
            md.append("## 📝 待处理")
            md.append("")
            for todo in pending:
                priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(todo.get("priority", "medium"), "⚪")
                md.append(f"- [ ] {priority_icon} **{todo['title']}**")
                if todo.get("description"):
                    md.append(f"  - {todo['description']}")
            md.append("")

        if not todos:
            md.append("*暂无待办事项*")
            md.append("")

        md.append("---")
        md.append("*由 Spark CLI Todo Manager 自动生成*")

        markdown_content = "\n".join(md)

        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

        return markdown_content

    def clear_completed(self) -> int:
        """
        Clear all completed todos.

        Returns:
            Number of todos cleared
        """
        todos = self._load()
        original_len = len(todos)
        todos = [t for t in todos if not t.get("completed", False)]
        cleared = original_len - len(todos)
        if cleared > 0:
            self._save(todos)
        return cleared
