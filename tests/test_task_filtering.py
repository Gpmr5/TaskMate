from datetime import date, timedelta
from unittest.mock import Mock

from models.task import Task
from services.task_service import TaskService


def create_test_service():
    service = TaskService()
    today = date.today()

    tasks = [
        Task(
            1,
            "Today Task",
            due_date=today
        ),
        Task(
            2,
            "Upcoming Task",
            due_date=today + timedelta(days=3)
        ),
        Task(
            3,
            "Overdue Task",
            due_date=today - timedelta(days=2)
        ),
        Task(
            4,
            "No Deadline Task"
        ),
        Task(
            5,
            "Completed Task",
            status="completed",
            due_date=today - timedelta(days=1)
        )
    ]

    service.listTasks = Mock(return_value=tasks)

    return service


def test_today_tasks():
    service = create_test_service()

    result = service.getTodayTasks()

    assert [task.id for task in result] == [1]


def test_upcoming_tasks():
    service = create_test_service()

    result = service.getUpcomingTasks()

    assert [task.id for task in result] == [2]


def test_overdue_tasks():
    service = create_test_service()

    result = service.getOverdueTasks()

    assert [task.id for task in result] == [3]


def test_no_deadline_tasks():
    service = create_test_service()

    result = service.getNoDeadlineTasks()

    assert [task.id for task in result] == [4]


def test_completed_tasks():
    service = create_test_service()

    result = service.getCompletedTasks()

    assert [task.id for task in result] == [5]


def test_pending_tasks():
    service = create_test_service()

    result = service.getPendingTasks()

    assert [task.id for task in result] == [1, 2, 3, 4]