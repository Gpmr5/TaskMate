from datetime import date, timedelta

from models.task import Task


def test_create_task():

    task = Task(
        1,
        "Learn Python",
        "Study OOP"
    )

    assert task.id == 1
    assert task.title == "Learn Python"
    assert task.description == "Study OOP"
    assert task.status == "pending"
    assert task.due_date is None


def test_mark_completed():

    task = Task(1, "Learn Python")

    task.markCompleted()

    assert task.status == "completed"


def test_reopen_task():

    task = Task(
        1,
        "Learn Python",
        status="completed"
    )

    task.reopen()

    assert task.status == "pending"


def test_update_due_date():

    task = Task(1, "Learn Python")

    task.updateDueDate("2026-12-31")

    assert task.due_date == date(2026, 12, 31)


def test_clear_due_date():

    task = Task(
        1,
        "Learn Python",
        due_date="2026-12-31"
    )

    task.updateDueDate(None)

    assert task.due_date is None


def test_days_remaining():

    tomorrow = date.today() + timedelta(days=1)

    task = Task(
        1,
        "Learn Python",
        due_date=tomorrow
    )

    assert task.getDaysRemaining() == 1


def test_overdue_task():

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        1,
        "Learn Python",
        due_date=yesterday
    )

    assert task.isOverdue() is True


def test_completed_task_is_not_overdue():

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        1,
        "Learn Python",
        status="completed",
        due_date=yesterday
    )

    assert task.isOverdue() is False


def test_task_without_deadline():

    task = Task(1, "Learn Python")

    assert task.getDaysRemaining() is None
    assert task.isOverdue() is False