import sqlite3

import pytest

import repositories.task_repository as repository_module

from repositories.task_repository import TaskRepository


@pytest.fixture
def repository(tmp_path, monkeypatch):

    database_path = tmp_path / "test_taskmate.db"

    connection = sqlite3.connect(database_path)

    connection.executescript("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending',
            due_date TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)

    connection.close()

    def test_connection():
        return sqlite3.connect(database_path)

    monkeypatch.setattr(
        repository_module,
        "getConnection",
        test_connection
    )

    return TaskRepository()


def test_create_task(repository):

    task_id = repository.createTask(
        "Learn Python",
        "Study OOP",
        "2026-12-31"
    )

    row = repository.getTaskById(task_id)

    assert row[1] == "Learn Python"
    assert row[2] == "Study OOP"
    assert row[4] == "2026-12-31"


def test_update_task_deadline(repository):

    task_id = repository.createTask(
        "Learn Python"
    )

    updated = repository.updateTask(
        task_id,
        "Learn Advanced Python",
        "Study OOP",
        "2027-01-15"
    )

    row = repository.getTaskById(task_id)

    assert updated is True
    assert row[4] == "2027-01-15"


def test_clear_task_deadline(repository):

    task_id = repository.createTask(
        "Learn Python",
        due_date="2026-12-31"
    )

    repository.updateTask(
        task_id,
        "Learn Python",
        "",
        clear_due_date=True
    )

    row = repository.getTaskById(task_id)

    assert row[4] is None


def test_update_nonexistent_task(repository):

    result = repository.updateTask(
        999,
        "Learn Python",
        ""
    )

    assert result is False


def test_get_overdue_tasks(repository):

    repository.createTask(
        "Overdue task",
        due_date="2000-01-01"
    )

    repository.createTask(
        "Future task",
        due_date="2099-01-01"
    )

    overdue_tasks = repository.getOverdueTasks()

    assert len(overdue_tasks) == 1
    assert overdue_tasks[0][1] == "Overdue task"