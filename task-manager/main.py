#!/usr/bin/env python3
"""
Simple CLI Task Manager for events / theater projects.

- Add tasks with title, assignee, due date
- List tasks
- Filter by assignee
- Show upcoming tasks
- Mark tasks as done

Data is stored in tasks.json in the same directory.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import date, datetime
from pathlib import Path
from typing import List

DATA_FILE = Path("tasks.json")


@dataclass
class Task:
    id: int
    title: str
    assignee: str
    due_date: date
    status: str = "todo"  # "todo" or "done"

    @staticmethod
    def from_dict(data: dict) -> "Task":
        """Create Task from dict (for loading JSON)."""
        return Task(
            id=data["id"],
            title=data["title"],
            assignee=data["assignee"],
            due_date=datetime.strptime(data["due_date"], "%Y-%m-%d").date(),
            status=data.get("status", "todo"),
        )

    def to_dict(self) -> dict:
        """Convert Task to dict (for saving JSON)."""
        d = asdict(self)
        d["due_date"] = self.due_date.isoformat()
        return d


def load_tasks() -> List[Task]:
    """Load tasks from DATA_FILE. Return empty list if file does not exist."""
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            raw = json.load(f)
    except json.JSONDecodeError:
        # 壊れていたら空からやり直す
        return []

    return [Task.from_dict(item) for item in raw]


def save_tasks(tasks: List[Task]) -> None:
    """Save tasks to DATA_FILE as JSON."""
    data = [task.to_dict() for task in tasks]
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_new_id(tasks: List[Task]) -> int:
    """タスクID用に、今ある最大値+1を返す。"""
    if not tasks:
        return 1
    return max(task.id for task in tasks) + 1


def input_date(prompt: str) -> date:
    """YYYY-MM-DD 形式で日付入力を受け取り、date型にして返す。"""
    while True:
        s = input(prompt + " (YYYY-MM-DD): ").strip()
        try:
            return datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            print("日付の形式が正しくありません。例: 2025-03-15")


def add_task(tasks: List[Task]) -> None:
    print("\n--- タスク追加 ---")
    title = input("タスク名: ").strip()
    assignee = input("担当者: ").strip()
    due = input_date("締切日")
    new_id = generate_new_id(tasks)

    task = Task(id=new_id, title=title, assignee=assignee, due_date=due)
    tasks.append(task)
    save_tasks(tasks)
    print(f"タスクを追加しました (ID={task.id})\n")


def print_task(task: Task) -> None:
    status_symbol = "✔" if task.status == "done" else "・"
    print(
        f"[{status_symbol}] ID={task.id} "
        f"{task.title} / 担当: {task.assignee} / 締切: {task.due_date}"
    )


def list_tasks(tasks: List[Task]) -> None:
    print("\n--- タスク一覧 ---")
    if not tasks:
        print("タスクはありません。\n")
        return

    # 締切日が近い順に並べる
    for task in sorted(tasks, key=lambda t: (t.status, t.due_date)):
        print_task(task)
    print()


def list_by_assignee(tasks: List[Task]) -> None:
    name = input("担当者名で絞り込み: ").strip()
    filtered = [t for t in tasks if t.assignee == name]

    print(f"\n--- 担当: {name} のタスク ---")
    if not filtered:
        print("該当するタスクはありません。\n")
        return

    for t in sorted(filtered, key=lambda t: t.due_date):
        print_task(t)
    print()


def show_upcoming(tasks: List[Task]) -> None:
    print("\n--- 期限が近いタスク（未完了） ---")
    today = date.today()
    upcoming = [t for t in tasks if t.status == "todo" and t.due_date >= today]

    if not upcoming:
        print("期限が近いタスクはありません。\n")
        return

    # 締切が早い順に
    for t in sorted(upcoming, key=lambda t: t.due_date):
        print_task(t)
    print()


def mark_done(tasks: List[Task]) -> None:
    list_tasks(tasks)
    if not tasks:
        return

    try:
        task_id = int(input("完了にするタスクIDを入力してください: ").strip())
    except ValueError:
        print("数字でIDを入力してください。\n")
        return

    for t in tasks:
        if t.id == task_id:
            t.status = "done"
            save_tasks(tasks)
            print(f"タスク ID={task_id} を完了にしました。\n")
            return

    print("該当するIDのタスクが見つかりませんでした。\n")


def delete_task(tasks: List[Task]) -> None:
    list_tasks(tasks)
    if not tasks:
        return

    try:
        task_id = int(input("削除するタスクIDを入力してください: ").strip())
    except ValueError:
        print("数字でIDを入力してください。\n")
        return

    before = len(tasks)
    tasks[:] = [t for t in tasks if t.id != task_id]

    if len(tasks) < before:
        save_tasks(tasks)
        print(f"タスク ID={task_id} を削除しました。\n")
    else:
        print("該当するIDのタスクが見つかりませんでした。\n")


def print_menu() -> None:
    print("========== Task Manager ==========")
    print("1. タスクを追加")
    print("2. タスク一覧を表示")
    print("3. 担当者で絞り込み表示")
    print("4. 期限が近いタスクを表示")
    print("5. タスクを完了にする")
    print("6. タスクを削除する")
    print("0. 終了")
    print("==================================")


def main() -> None:
    tasks = load_tasks()
    print("タスク管理ツールへようこそ（演劇・イベント用）\n")

    while True:
        print_menu()
        choice = input("番号を選んでください: ").strip()

        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            list_tasks(tasks)
        elif choice == "3":
            list_by_assignee(tasks)
        elif choice == "4":
            show_upcoming(tasks)
        elif choice == "5":
            mark_done(tasks)
        elif choice == "6":
            delete_task(tasks)
        elif choice == "0":
            print("終了します。おつかれさまでした！")
            break
        else:
            print("0〜6の番号を入力してください。\n")


if __name__ == "__main__":
    main()
