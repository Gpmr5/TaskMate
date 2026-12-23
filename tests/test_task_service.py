from datetime import date

import pytest

from services.task_service import TaskService


class FakeTaskRepository:

    def __init__(self):

        self.tasks = {}
        self.next_id = 1

    def createTask(self, title, description, due_date):

        task_id = self.next_id
        self.next_id += 1

        self.tasks[task_id] = (
            task_id,
            title,
            description,
            "pending",
            due_date,
            "2026-12-23 10:00:00",
            "2026-12-23 10:00:00"
        )

        return task_id

    def getTaskById(self, task_id):
        return self.tasks.get(task_id)

    def getTasks(self):
        return list(self.tasks.values())

    def getOverdueTasks(self):

        today = date.today().isoformat()

        return [
            task
            for task in self.tasks.values()
            if (
                task[3] == "pending"
                and task[4] is not None
                and task[4] < today
            )
        ]

    def updateTask(
        self,
        task_id,
        title,
        description,
        due_date=None,
        clear_due_date=False
    ):

        if task_id not in self.tasks:
            return False

        task = list(self.tasks[task_id])

        task[1] = title
        task[2] = description

        if clear_due_date:
            task[4] = None
        elif due_date is not None:
            task[4] = due_date

        self.tasks[task_id] = tuple(task)

        return True

    def deleteTask(self, task_id):

        return self.tasks.pop(task_id, None) is not None

    def updateTaskStatus(self, task_id, status):

        if task_id not in self.tasks:
            return False

        task = list(self.tasks[task_id])
        task[3] = status

        self.tasks[task_id] = tuple(task)

        return True


@pytest.fixture
def service():

    task_service = TaskService()

    task_service.repository = FakeTaskRepository()

    return task_service


def test_add_task(service):

    task = service.addTask(
        "Learn Python",
        "Study OOP",
        "2026-12-31"
    )

    assert task.title == "Learn Python"
    assert task.due_date == date(2026, 12, 31)


def test_add_task_without_deadline(service):

    task = service.addTask("Learn Python")

    assert task.due_date is None


def test_reject_empty_title(service):

    with pytest.raises(ValueError):
        service.addTask("   ")


def test_reject_invalid_date(service):

    with pytest.raises(ValueError):
        service.addTask(
            "Learn Python",
            due_date="2026-02-30"
        )


def test_update_deadline(service):

    task = service.addTask(
        "Learn Python",
        due_date="2026-12-31"
    )

    result = service.updateTask(
        task.id,
        "Learn Advanced Python",
        "Study OOP",
        "2027-01-15"
    )

    updated_task = service.getTaskById(task.id)

    assert result is True
    assert updated_task.due_date == date(2027, 1, 15)


def test_clear_deadline(service):

    task = service.addTask(
        "Learn Python",
        due_date="2026-12-31"
    )

    service.updateTask(
        task.id,
        "Learn Python",
        "",
        clear_due_date=True
    )

    updated_task = service.getTaskById(task.id)

    assert updated_task.due_date is None


def test_complete_task(service):

    task = service.addTask("Learn Python")

    service.completeTask(task.id)

    updated_task = service.getTaskById(task.id)

    assert updated_task.status == "completed"


def test_delete_task(service):

    task = service.addTask("Learn Python")

    assert service.deleteTask(task.id) is True
    assert service.getTaskById(task.id) is None


def test_nonexistent_task(service):

    assert service.getTaskById(999) is None