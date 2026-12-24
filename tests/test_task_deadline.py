from datetime import date, timedelta

from models.task import Task


def test_overdue_task():
    task = Task(
        1,
        "Overdue task",
        due_date=date.today() - timedelta(days=1)
    )

    assert task.getDeadlineStatus() == "overdue"
    assert task.isOverdue() is True


def test_today_task():
    task = Task(
        2,
        "Today task",
        due_date=date.today()
    )

    assert task.getDeadlineStatus() == "today"


def test_upcoming_task():
    task = Task(
        3,
        "Upcoming task",
        due_date=date.today() + timedelta(days=5)
    )

    assert task.getDeadlineStatus() == "upcoming"


def test_completed_task():
    task = Task(
        4,
        "Completed task",
        status="completed",
        due_date=date.today() - timedelta(days=2)
    )

    assert task.getDeadlineStatus() == "completed"
    assert task.isOverdue() is False


def test_no_deadline():
    task = Task(5, "No deadline")

    assert task.getDeadlineStatus() == "no_deadline"