#!/usr/bin/env python3
"""
Spark CLI Todo Manager - Command Line Interface

Usage:
    spark-todo add "标题" [-d "描述"] [-p priority]
    spark-todo list [--all|--pending]
    spark-todo done <todo-id>
    spark-todo delete <todo-id>
    spark-todo search <keyword>
    spark-todo export [-o output.md]
    spark-todo clear
"""

import argparse
import sys
from pathlib import Path

from .todo_manager import TodoManager


def cmd_add(args, manager):
    """Handle add command."""
    try:
        todo = manager.add(
            title=args.title,
            description=args.description or "",
            priority=args.priority
        )
        print(f"✅ 已添加待办: {todo['title']}")
        print(f"   ID: {todo['id']}")
        print(f"   优先级: {todo['priority']}")
    except ValueError as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_list(args, manager):
    """Handle list command."""
    show_completed = not args.pending
    todos = manager.list_all(show_completed=show_completed)

    if not todos:
        print("📭 待办列表为空")
        return

    print("📋 待办列表:")
    print("-" * 60)

    for i, todo in enumerate(todos, 1):
        status = "✅" if todo.get("completed") else "⬜"
        priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(todo.get("priority", "medium"), "⚪")
        title = todo['title']
        todo_id = todo['id'][:8]  # Show first 8 chars of UUID

        print(f"{i}. {status} {priority_icon} {title}")
        print(f"   ID: {todo_id}... | 优先级: {todo.get('priority', 'medium')}")
        if todo.get("description"):
            print(f"   描述: {todo['description']}")
        print()


def cmd_complete(args, manager):
    """Handle done command."""
    todo = manager.complete(args.todo_id)
    if todo:
        print(f"✅ 已完成: {todo['title']}")
    else:
        print(f"❌ 未找到 ID 为 {args.todo_id} 的待办", file=sys.stderr)
        sys.exit(1)


def cmd_delete(args, manager):
    """Handle delete command."""
    if manager.delete(args.todo_id):
        print(f"🗑️  已删除待办 (ID: {args.todo_id[:8]}...)")
    else:
        print(f"❌ 未找到 ID 为 {args.todo_id} 的待办", file=sys.stderr)
        sys.exit(1)


def cmd_search(args, manager):
    """Handle search command."""
    results = manager.search(args.keyword)

    if not results:
        print(f"🔍 未找到包含 '{args.keyword}' 的待办")
        return

    print(f"🔍 搜索结果 ({len(results)} 条匹配):")
    print("-" * 60)

    for i, todo in enumerate(results, 1):
        status = "✅" if todo.get("completed") else "⬜"
        print(f"{i}. {status} {todo['title']}")
        if todo.get("description"):
            print(f"   {todo['description']}")
        print()


def cmd_export(args, manager):
    """Handle export command."""
    output_path = args.output
    markdown = manager.export_markdown(output_path=output_path)

    if output_path:
        print(f"📝 已导出到: {output_path}")
    else:
        print(markdown)


def cmd_clear(args, manager):
    """Handle clear command."""
    cleared = manager.clear_completed()
    print(f"🧹 已清除 {cleared} 条已完成待办")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="spark-todo",
        description="Spark CLI Todo Manager - 简单高效的命令行待办管理工具"
    )

    parser.add_argument(
        "--data-file",
        help="自定义数据文件路径 (默认: ~/.spark-todo/todos.json)",
        default=None
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # Add command
    add_parser = subparsers.add_parser("add", help="添加新待办")
    add_parser.add_argument("title", help="待办标题")
    add_parser.add_argument("-d", "--description", help="待办描述")
    add_parser.add_argument(
        "-p", "--priority",
        choices=["low", "medium", "high"],
        default="medium",
        help="优先级 (默认: medium)"
    )

    # List command
    list_parser = subparsers.add_parser("list", help="列出所有待办")
    list_parser.add_argument(
        "--pending",
        action="store_true",
        help="只显示未完成的待办"
    )

    # Done command
    done_parser = subparsers.add_parser("done", help="标记待办为完成")
    done_parser.add_argument("todo_id", help="待办 ID")

    # Delete command
    del_parser = subparsers.add_parser("delete", help="删除待办")
    del_parser.add_argument("todo_id", help="待办 ID")

    # Search command
    search_parser = subparsers.add_parser("search", help="搜索待办")
    search_parser.add_argument("keyword", help="搜索关键词")

    # Export command
    export_parser = subparsers.add_parser("export", help="导出 Markdown 日报")
    export_parser.add_argument("-o", "--output", help="输出文件路径")

    # Clear command
    clear_parser = subparsers.add_parser("clear", help="清除所有已完成待办")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    manager = TodoManager(data_file=args.data_file)

    commands = {
        "add": cmd_add,
        "list": cmd_list,
        "done": cmd_complete,
        "delete": cmd_delete,
        "search": cmd_search,
        "export": cmd_export,
        "clear": cmd_clear
    }

    commands[args.command](args, manager)


if __name__ == "__main__":
    main()
