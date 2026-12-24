from datetime import date

import pytest

from core.cli import taskCommand
from models.task import Task


class FakeTaskService:

    def __init__(self):

        self.task = Task(
    1,
    "Learn Python",
    "Study OOP",
    due_date=date(2099, 1, 1),
    created_at="2026-12-23 10:00:00",
    updated_at="2026-12-23 10:00:00"
    
    
)

    def addTask(self, title, description="", due_date=None):

        if isinstance(due_date, str):
            due_date = date.fromisoformat(due_date)

        return Task(
            2,
            title,
            description,
            due_date=due_date
        )

    def listTasks(self):
        return [self.task]

    def getTaskById(self, task_id):

        if task_id == 1:
            return self.task

        return None

    def updateTask(
    self,
    task_id,
    title,
    description,
    due_date=None,
    clear_due_date=False
):

        if task_id != 1:
            return False

        self.task.title = title
        self.task.description = description

        if clear_due_date:
            self.task.due_date = None

        elif due_date is not None:
            if isinstance(due_date, str):
                due_date = date.fromisoformat(due_date)

            self.task.due_date = due_date

        return True

    def listOverdueTasks(self):
        return []

    def deleteTask(self, task_id):
        return task_id == 1

    def completeTask(self, task_id):
        return task_id == 1

    def reopenTask(self, task_id):
        return task_id == 1
    def getTodayTasks(self):
            return [
                task for task in self.listTasks()
                if task.getDeadlineStatus() == "today"
            ]
    
    
    def getUpcomingTasks(self):
            return [
                task for task in self.listTasks()
                if task.getDeadlineStatus() == "upcoming"
            ]
    
    
    def getOverdueTasks(self):
            return [
                task for task in self.listTasks()
                if task.isOverdue()
            ]
    
    
    def getNoDeadlineTasks(self):
            return [
                task for task in self.listTasks()
                if task.due_date is None
            ]
    
    
    def getCompletedTasks(self):
            return [
                task for task in self.listTasks()
                if task.status == "completed"
            ]
    
    
    def getPendingTasks(self):
            return [
                task for task in self.listTasks()
                if task.status == "pending"
            ]


@pytest.fixture
def service():
    return FakeTaskService()


def test_add_task_with_deadline(service):

    result = taskCommand(
        service,
        "add",
        "Learn Python",
        "--due",
        "2026-12-31"
    )

    assert "Task created successfully" in result


def test_show_task(service):

    result = taskCommand(
        service,
        "show",
        "1"
    )

    assert "Learn Python" in result
    assert "Due date: 2099-01-01" in result


def test_show_nonexistent_task(service):

    with pytest.raises(ValueError):
        taskCommand(service, "show", "999")


def test_update_task_deadline(service):

    result = taskCommand(
        service,
        "update",
        "1",
        "Learn Advanced Python",
        "Study OOP",
        "--due",
        "2027-01-15"
    )

    assert result == "Task updated successfully."
    assert service.task.due_date == date(2027, 1, 15)


def test_clear_task_deadline(service):

    taskCommand(
        service,
        "update",
        "1",
        "Learn Python",
        "Study OOP",
        "--no-due"
    )

    assert service.task.due_date is None


def test_overdue_command(service):

    result = taskCommand(service, "overdue")

    assert result == "No overdue tasks found."
    
   