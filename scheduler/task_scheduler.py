import logging
import threading

from models.task import Task
from notifications.desktop_notifier import DesktopNotifier


logger = logging.getLogger(__name__)


class TaskScheduler:

    def __init__(self, repository, interval=30, notifier=None):
        if interval <= 0:
            raise ValueError("Scheduler interval must be positive")

        self.repository = repository
        self.interval = interval

        self._stop_event = threading.Event()
        self._thread = None
        self._lock = threading.Lock()
        self.notifier = notifier or DesktopNotifier()

    def checkDueTasks(self):
        executed_tasks = []

        with self._lock:
            rows = self.repository.getDueScheduledTasks()

            for row in rows:
                task = Task.fromRow(row)

                if self.repository.markScheduleExecuted(task.id):
                    task.schedule_executed = True
                    executed_tasks.append(task)
                    self.notifier.notify(
                        "Task scheduled",
                        task.title
                    )

                    logger.info(
                        "Schedule executed: task_id=%s title=%s",
                        task.id,
                        task.title
                    )

        return executed_tasks

    def checkReminders(self):
        reminded_tasks = []

        with self._lock:
            rows = self.repository.getDueReminders()

            for row in rows:
                task = Task.fromRow(row)

                if self.repository.markReminderSent(task.id):
                    task.reminder_sent = True
                    reminded_tasks.append(task)
                    self.notifier.notify(
                        "Task reminder",
                        f"{task.title} at "
                        f"{task.scheduled_at.strftime('%Y-%m-%d %H:%M')}"
                    )

        return reminded_tasks

    def checkOverdueTasks(self):
        notified_tasks = []

        with self._lock:
            rows = self.repository.getDueOverdueNotifications()

            for row in rows:
                task = Task.fromRow(row)

                if self.repository.markOverdueNotified(task.id):
                    task.overdue_notified = True
                    notified_tasks.append(task)
                    self.notifier.notify(
                        "Task overdue",
                        f"{task.title} was due on {task.due_date.isoformat()}"
                    )

        return notified_tasks

    def _runLoop(self):
        logger.info("TaskScheduler started")

        while not self._stop_event.is_set():
            try:
                self.checkDueTasks()
                self.checkReminders()
                self.checkOverdueTasks()

            except Exception:
                logger.exception(
                    "Scheduler failed while checking due tasks"
                )

            if self._stop_event.wait(self.interval):
                break

        logger.info("TaskScheduler stopped")

    def start(self):
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return False

            self._stop_event.clear()

            self._thread = threading.Thread(
                target=self._runLoop,
                name="TaskMateScheduler",
                daemon=True
            )

            self._thread.start()

            return True

    def stop(self):
        self._stop_event.set()

        thread = self._thread

        if thread is not None and thread is not threading.current_thread():
            thread.join()

        self._thread = None

    def isRunning(self):
        return (
            self._thread is not None
            and self._thread.is_alive()
            and not self._stop_event.is_set()
        )