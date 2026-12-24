from models.task import Task
from repositories.task_repository import TaskRepository
from datetime import date
from utils.date_utils import parseDate
from utils.date_utils import (
    parseDate,
    formatDate
)
from datetime import datetime
from utils.date_utils import parseDateTime
from models.task import Task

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

    def addTask(self, title, description="", due_date=None):
        title = title.strip()

        if not title:
            raise ValueError("Task title cannot be empty")

        if due_date is not None:
            if isinstance(due_date, str):
                due_date = parseDate(due_date)

            if not isinstance(due_date, date):
                raise TypeError("Due date must be a date or YYYY-MM-DD string")

            due_date = due_date.isoformat()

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

        if due_date is not None:
            if isinstance(due_date, str):
                due_date = parseDate(due_date)

            if not isinstance(due_date, date):
                raise TypeError(
                    "Due date must be a date or YYYY-MM-DD string"
                )

        updated = self.repository.updateTask(
            task_id,
            title,
            description,
            due_date.isoformat() if due_date is not None else None,
            clear_due_date
        )

        if not updated:
            return False

        return True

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
        
    def setTaskDeadline(self, task_id, due_date):
        if isinstance(due_date, str):
            due_date = parseDate(due_date)

        if not isinstance(due_date, date):
            raise TypeError(
                "Deadline must be a date or YYYY-MM-DD string"
            )

        return self.repository.updateTaskDueDate(
            task_id,
            due_date.isoformat()
        )
        
    def clearTaskDeadline(self, task_id):
        return self.repository.updateTaskDueDate(
            task_id,
            None
        )
    
    def getOverdueTasks(self):
        tasks = self.listTasks()

        return [
            task for task in tasks
            if task.isOverdue()
        ]
        
    def getTodayTasks(self):
        tasks = self.listTasks()

        return [
            task for task in tasks
            if task.getDeadlineStatus() == "today"
        ]
        
    def getUpcomingTasks(self):
        tasks = self.listTasks()

        return [
            task for task in tasks
            if task.getDeadlineStatus() == "upcoming"
        ]
        
    def getNoDeadlineTasks(self):
        tasks = self.listTasks()

        return [
            task for task in tasks
            if task.due_date is None
        ]
        
    def getCompletedTasks(self):
        tasks = self.listTasks()

        return [
            task for task in tasks
            if task.status == "completed"
        ]
        
    def getPendingTasks(self):
        tasks = self.listTasks()

        return [
            task for task in tasks
            if task.status == "pending"
        ]

    def scheduleTask(self, task_id, scheduled_at):
        if isinstance(scheduled_at, str):
            scheduled_at = parseDateTime(scheduled_at)

        if not isinstance(scheduled_at, datetime):
            raise TypeError(
                "Schedule must be datetime or YYYY-MM-DD HH:MM string"
            )

        if scheduled_at <= datetime.now():
            raise ValueError(
                "Cannot schedule a task in the past."
            )

        return self.repository.updateTaskSchedule(
            task_id,
            scheduled_at.strftime("%Y-%m-%d %H:%M")
        )

    def rescheduleTask(self, task_id, scheduled_at):
        return self.scheduleTask(task_id, scheduled_at)

    def clearTaskSchedule(self, task_id):
        
        return self.repository.updateTaskSchedule(
            task_id,
            None
        )

    def setTaskReminder(self, task_id, reminder_minutes):
        if not isinstance(reminder_minutes, int):
            raise TypeError("Reminder must be an integer number of minutes")

        if reminder_minutes < 0:
            raise ValueError("Reminder minutes cannot be negative")

        return self.repository.setTaskReminder(
            task_id,
            reminder_minutes
        )
        
    def getScheduledTasks(self):
        tasks = self.listTasks()

        scheduled = [
            task for task in tasks
            if task.scheduled_at is not None
            and task.status != "completed"
        ]

        return sorted(
            scheduled,
            key=lambda task: task.scheduled_at
        )
        
    def getTodayScheduledTasks(self):
        from datetime import date

        today = date.today()

        return [
            task for task in self.getScheduledTasks()
            if task.scheduled_at.date() == today
        ]
        
    def getUpcomingScheduledTasks(self):
        from datetime import datetime

        now = datetime.now()

        return [
            task for task in self.getScheduledTasks()
            if task.scheduled_at > now
        ]

    def getWeekScheduledTasks(self):
        from datetime import timedelta

        today = date.today()
        week_end = today + timedelta(days=7)

        return [
            task for task in self.getScheduledTasks()
            if today <= task.scheduled_at.date() <= week_end
        ]

    def getScheduleConflicts(self, task_id):
        target = self.getTaskById(task_id)

        if target is None or target.scheduled_at is None:
            return []

        return [
            task for task in self.getScheduledTasks()
            if task.id != target.id
            and task.scheduled_at == target.scheduled_at
        ]

    def getDueScheduledTasks(self):
        rows = self.repository.getDueScheduledTasks()

        return [
            Task.fromRow(row)
            for row in rows
        ]

    def getExecutedScheduledTasks(self):
        rows = self.repository.getExecutedScheduledTasks()

        return [
            Task.fromRow(row)
            for row in rows
        ]
