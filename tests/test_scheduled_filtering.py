from datetime import datetime, timedelta
from unittest.mock import Mock

from models.task import Task
from services.task_service import TaskService


def create_test_service():
    service = TaskService()

    now = datetime.now()

    tasks = [
        Task(
            1,
            "Tomorrow",
            scheduled_at=now + timedelta(days=1)
        ),
        Task(
            2,
            "Today",
            scheduled_at=now + timedelta(hours=1)
        ),
        Task(
            3,
            "Past",
            scheduled_at=now - timedelta(days=1)
        ),
        Task(
            4,
            "No schedule"
        ),
        Task(
            5,
            "Completed",
            status="completed",
            scheduled_at=now + timedelta(days=2)
        )
    ]

    service.listTasks = Mock(return_value=tasks)

    return service


def test_scheduled_tasks():
    service = create_test_service()

    result = service.getScheduledTasks()

    assert [task.id for task in result] == [3, 2, 1]


def test_today_scheduled_tasks():
    service = create_test_service()

    result = service.getTodayScheduledTasks()

    assert all(
        task.scheduled_at.date() == datetime.now().date()
        for task in result
    )


def test_upcoming_scheduled_tasks():
    service = create_test_service()

    result = service.getUpcomingScheduledTasks()

    assert all(
        task.scheduled_at > datetime.now()
        for task in result
    )


def test_completed_excluded():
    service = create_test_service()

    result = service.getScheduledTasks()

    assert 5 not in [task.id for task in result]


def test_week_scheduled_tasks():
    service = create_test_service()

    result = service.getWeekScheduledTasks()

    assert [task.id for task in result] == [2, 1]


def test_schedule_conflict():
    service = create_test_service()
    target_time = service.listTasks.return_value[1].scheduled_at
    target = service.listTasks.return_value[0]
    target.scheduled_at = target_time
    service.getTaskById = Mock(return_value=target)

    result = service.getScheduleConflicts(1)

    assert [task.id for task in result] == [2]


def test_week_scheduled_tasks_excludes_old_and_later_tasks():
    service = create_test_service()
    now = datetime.now()
    service.listTasks.return_value = [
        Task(1, "Old", scheduled_at=now - timedelta(days=1)),
        Task(2, "Today", scheduled_at=now),
        Task(3, "Later", scheduled_at=now + timedelta(days=8))
    ]

    result = service.getWeekScheduledTasks()

    assert [task.id for task in result] == [2]