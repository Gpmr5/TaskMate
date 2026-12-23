from models.task import Task
from repositories.task_repository import TaskRepository

from utils.date_utils import (
    parseDate,
    formatDate
)


class TaskService:

    def __init__(self):
        self.repository = TaskRepository()

    def _validateTitle(self, title):

        if not isinstance(title, str):
            raise TypeError("Task title must be a string")

        title = title.strip()

        if not title:
            raise ValueError("Task title cannot be empty")

        return title

    def _normalizeDueDate(self, due_date):

        if due_date is None:
            return None

        if isinstance(due_date, str):
            due_date = parseDate(due_date)

        return formatDate(due_date)

    def addTask(
        self,
        title,
        description="",
        due_date=None
    ):

        title = self._validateTitle(title)

        due_date = self._normalizeDueDate(due_date)

        task_id = self.repository.createTask(
            title,
            description,
            due_date
        )

        return self.getTaskById(task_id)

    def listTasks(self):

        rows = self.repository.getTasks()

        return [
            Task.fromRow(row)
            for row in rows
        ]

    def listOverdueTasks(self):

        rows = self.repository.getOverdueTasks()

        return [
            Task.fromRow(row)
            for row in rows
        ]

    def getTaskById(self, task_id):

        row = self.repository.getTaskById(task_id)

        return Task.fromRow(row)

    def updateTask(
        self,
        task_id,
        title,
        description,
        due_date=None,
        clear_due_date=False
    ):

        title = self._validateTitle(title)

        due_date = self._normalizeDueDate(due_date)

        return self.repository.updateTask(
            task_id,
            title,
            description,
            due_date,
            clear_due_date
        )

    def deleteTask(self, task_id):

        return self.repository.deleteTask(task_id)

    def completeTask(self, task_id):

        return self.repository.updateTaskStatus(
            task_id,
            "completed"
        )

    def reopenTask(self, task_id):

        return self.repository.updateTaskStatus(
            task_id,
            "pending"
        )