import sqlite3
from datetime import datetime, timedelta
from unittest.mock import Mock

import pytest

from repositories import task_repository
from repositories.task_repository import TaskRepository
from scheduler.task_scheduler import TaskScheduler


@pytest.fixture
def repository(tmp_path, monkeypatch):
    db_path = tmp_path / "test_taskmate.db"

    def test_connection():
        return sqlite3.connect(db_path)

    monkeypatch.setattr(
        task_repository,
        "getConnection",
        test_connection
    )

    connection = test_connection()

    connection.execute(
        """
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending',
            due_date TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT,
            scheduled_at TEXT,
            schedule_executed INTEGER NOT NULL DEFAULT 0
        )
        """
    )

    connection.commit()
    connection.close()

    return TaskRepository()


def create_scheduled_task(repository, minutes_offset):
    task_id = repository.createTask(
        "Integration Test",
        "Scheduler test"
    )

    scheduled_at = (
        datetime.now() + timedelta(minutes=minutes_offset)
    ).strftime("%Y-%m-%d %H:%M")

    repository.updateTaskSchedule(
        task_id,
        scheduled_at
    )

    return task_id


def test_due_task_detection(repository):
    task_id = create_scheduled_task(repository, -5)

    rows = repository.getDueScheduledTasks()

    assert task_id in [row[0] for row in rows]


def test_scheduler_execution(repository):
    task_id = create_scheduled_task(repository, -5)

    scheduler = TaskScheduler(repository)

    executed = scheduler.checkDueTasks()

    assert task_id in [task.id for task in executed]

    rows = repository.getDueScheduledTasks()

    assert task_id not in [row[0] for row in rows]


def test_duplicate_prevention(repository):
    task_id = create_scheduled_task(repository, -5)

    assert repository.markScheduleExecuted(task_id) is True
    assert repository.markScheduleExecuted(task_id) is False


def test_reschedule_resets_execution(repository):
    task_id = create_scheduled_task(repository, -5)

    repository.markScheduleExecuted(task_id)

    new_schedule = (
        datetime.now() + timedelta(minutes=10)
    ).strftime("%Y-%m-%d %H:%M")

    repository.updateTaskSchedule(task_id, new_schedule)

    connection = task_repository.getConnection()

    row = connection.execute(
        "SELECT schedule_executed FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    connection.close()

    assert row[0] == 0


def test_scheduler_graceful_shutdown(repository):
    scheduler = TaskScheduler(
        repository,
        interval=0.1
    )

    assert scheduler.start() is True
    assert scheduler.isRunning() is True

    scheduler.stop()

    assert scheduler.isRunning() is False
    
def test_execution_state_persistence(repository):
    task_id = create_scheduled_task(repository, -5)

    assert repository.markScheduleExecuted(task_id) is True

    rows = repository.getDueScheduledTasks()

    assert task_id not in [row[0] for row in rows]

    executed = repository.getExecutedScheduledTasks()

    assert task_id in [row[0] for row in executed]


def test_scheduler_desktop_notification(repository):
    task_id = create_scheduled_task(repository, -5)
    notifier = Mock()
    scheduler = TaskScheduler(repository, notifier=notifier)

    scheduler.checkDueTasks()

    notifier.notify.assert_called_once()