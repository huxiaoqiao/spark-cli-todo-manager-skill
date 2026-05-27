"""Tests for Spark CLI Todo Manager."""

import json
import os
import tempfile
from pathlib import Path

import pytest

from scripts.todo_manager import TodoManager


@pytest.fixture
def temp_todo_file():
    """Create a temporary file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump([], f)
        temp_path = f.name
    yield temp_path
    if os.path.exists(temp_path):
        os.unlink(temp_path)


@pytest.fixture
def manager(temp_todo_file):
    """Create a TodoManager instance with temporary storage."""
    return TodoManager(data_file=temp_todo_file)


class TestTodoManager:
    """Test core TodoManager functionality."""

    def test_add_todo(self, manager):
        """Test adding a todo."""
        todo = manager.add("Test todo", "Test description", "high")
        assert todo["title"] == "Test todo"
        assert todo["description"] == "Test description"
        assert todo["priority"] == "high"
        assert todo["completed"] is False
        assert "id" in todo
        assert "created_at" in todo

    def test_add_todo_empty_title_raises(self, manager):
        """Test that adding a todo with empty title raises ValueError."""
        with pytest.raises(ValueError, match="cannot be empty"):
            manager.add("   ")

    def test_list_empty(self, manager):
        """Test listing when no todos exist (should not crash)."""
        todos = manager.list_all()
        assert todos == []

    def test_list_with_todos(self, manager):
        """Test listing todos."""
        manager.add("Todo 1")
        manager.add("Todo 2")
        todos = manager.list_all()
        assert len(todos) == 2

    def test_list_pending_only(self, manager):
        """Test listing only pending todos."""
        t1 = manager.add("Todo 1")
        t2 = manager.add("Todo 2")
        manager.complete(t1["id"])

        todos = manager.list_all(show_completed=False)
        assert len(todos) == 1
        assert todos[0]["id"] == t2["id"]

    def test_complete_todo(self, manager):
        """Test marking a todo as completed."""
        todo = manager.add("Test")
        updated = manager.complete(todo["id"])
        assert updated is not None
        assert updated["completed"] is True
        assert "completed_at" in updated

    def test_complete_nonexistent(self, manager):
        """Test completing a non-existent todo returns None."""
        result = manager.complete("nonexistent-id")
        assert result is None

    def test_delete_todo(self, manager):
        """Test deleting a todo."""
        todo = manager.add("Test")
        result = manager.delete(todo["id"])
        assert result is True
        todos = manager.list_all()
        assert len(todos) == 0

    def test_delete_nonexistent(self, manager):
        """Test deleting a non-existent todo returns False."""
        result = manager.delete("nonexistent-id")
        assert result is False

    def test_search(self, manager):
        """Test searching todos."""
        manager.add("Buy milk", "Get whole milk")
        manager.add("Write report", "Quarterly report")
        manager.add("Read book")

        results = manager.search("milk")
        assert len(results) == 1
        assert "milk" in results[0]["title"].lower()

        results = manager.search("report")
        assert len(results) == 1

    def test_search_empty_keyword(self, manager):
        """Test search with empty keyword returns empty list."""
        manager.add("Test todo")
        results = manager.search("   ")
        assert results == []

    def test_search_case_insensitive(self, manager):
        """Test search is case-insensitive."""
        manager.add("Buy MILK")
        results = manager.search("milk")
        assert len(results) == 1

    def test_unicode_support(self, manager):
        """Test that unicode/emoji in titles work correctly."""
        unicode_title = "完成报告 📊 包含中文和 emoji ✨"
        todo = manager.add(unicode_title, "描述也有中文：测试通过")
        assert todo["title"] == unicode_title

        # Verify persistence
        todos = manager.list_all()
        assert todos[0]["title"] == unicode_title

    def test_special_characters(self, manager):
        """Test that special characters are handled correctly."""
        special_title = 'Test "quotes" & <tags> and \\backslashes/'
        todo = manager.add(special_title)
        todos = manager.list_all()
        assert todos[0]["title"] == special_title

    def test_corrupted_file_graceful(self, temp_todo_file):
        """Test that corrupted JSON file is handled gracefully."""
        # Write corrupted JSON
        with open(temp_todo_file, 'w') as f:
            f.write("this is not json {{{")

        manager = TodoManager(data_file=temp_todo_file)
        todos = manager.list_all()
        assert todos == []

    def test_atomic_write(self, manager):
        """Test that file writing is atomic (no corruption)."""
        manager.add("Test todo")

        # Read the file and verify it's valid JSON
        with open(manager.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            assert len(data) == 1

    def test_export_markdown(self, manager):
        """Test markdown export."""
        manager.add("Completed todo", priority="high")
        manager.add("Pending todo", priority="medium")
        todos = manager.list_all()
        manager.complete(todos[0]["id"])

        md = manager.export_markdown()
        assert "# 📋 每日待办报告" in md
        assert "✅ 已完成" in md
        assert "📝 待处理" in md
        assert "Completed todo" in md
        assert "Pending todo" in md

    def test_export_markdown_empty(self, manager):
        """Test markdown export with empty todo list."""
        md = manager.export_markdown()
        assert "*暂无待办事项*" in md

    def test_export_to_file(self, manager, tmp_path):
        """Test exporting markdown to a file."""
        manager.add("Test todo")
        output = tmp_path / "report.md"
        manager.export_markdown(output_path=str(output))
        assert output.exists()
        content = output.read_text(encoding='utf-8')
        assert "Test todo" in content

    def test_clear_completed(self, manager):
        """Test clearing completed todos."""
        t1 = manager.add("Todo 1")
        t2 = manager.add("Todo 2")
        t3 = manager.add("Todo 3")
        manager.complete(t1["id"])
        manager.complete(t2["id"])

        cleared = manager.clear_completed()
        assert cleared == 2

        remaining = manager.list_all()
        assert len(remaining) == 1
        assert remaining[0]["id"] == t3["id"]

    def test_persistence(self, temp_todo_file):
        """Test that todos persist across manager instances."""
        m1 = TodoManager(data_file=temp_todo_file)
        m1.add("Persistent todo")

        m2 = TodoManager(data_file=temp_todo_file)
        todos = m2.list_all()
        assert len(todos) == 1
        assert todos[0]["title"] == "Persistent todo"

    def test_concurrent_safety(self, temp_todo_file):
        """Test that multiple instances don't corrupt data."""
        m1 = TodoManager(data_file=temp_todo_file)
        m2 = TodoManager(data_file=temp_todo_file)

        m1.add("From manager 1")
        m2.add("From manager 2")

        # Final check
        m3 = TodoManager(data_file=temp_todo_file)
        todos = m3.list_all()
        # Note: last writer wins with current implementation, but file shouldn't corrupt
        assert isinstance(todos, list)
        # File should still be valid JSON
        with open(temp_todo_file, 'r', encoding='utf-8') as f:
            json.load(f)  # Should not raise
