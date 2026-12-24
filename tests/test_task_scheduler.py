from datetime import datetime, timedelta
from unittest.mock import Mock

from models.task import Task
from scheduler.task_scheduler import TaskScheduler


def create_due_task_row():
    past = datetime.now() - timedelta(minutes=5)

    return (
        1,
        "Test Scheduled Task",
        "Scheduler unit test",
        "pending",
        None,
        "2026-12-24 10:00:00",
        None,
        past.strftime("%Y-%m-%d %H:%M"),
        0
    )


def test_check_due_tasks():
    repository = Mock()

    repository.getDueScheduledTasks.return_value = [
        create_due_task_row()
    ]

    repository.markScheduleExecuted.return_value = True

    scheduler = TaskScheduler(repository)

    result = scheduler.checkDueTasks()

    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].schedule_executed is True

    repository.markScheduleExecuted.assert_called_once_with(1)


def test_no_due_tasks():
    repository = Mock()

    repository.getDueScheduledTasks.return_value = []

    scheduler = TaskScheduler(repository)

    result = scheduler.checkDueTasks()

    assert result == []

    repository.markScheduleExecuted.assert_not_called()


def test_duplicate_execution_prevention():
    repository = Mock()

    repository.getDueScheduledTasks.return_value = [
        create_due_task_row()
    ]

    repository.markScheduleExecuted.return_value = False

    scheduler = TaskScheduler(repository)

    result = scheduler.checkDueTasks()

    assert result == []


def test_scheduler_start_stop():
    repository = Mock()

    repository.getDueScheduledTasks.return_value = []

    scheduler = TaskScheduler(
        repository,
        interval=0.1
    )

    assert scheduler.start() is True

    assert scheduler.start() is False

    scheduler.stop()

    assert scheduler._thread is None


def test_invalid_interval():
    repository = Mock()

    try:
        TaskScheduler(repository, interval=0)

        assert False, "Expected ValueError"

    except ValueError:
        pass


def test_overdue_notification():
    repository = Mock()
    repository.getDueOverdueNotifications.return_value = [
        (
            1,
            "Overdue task",
            "",
            "pending",
            "2026-12-20",
            "2026-12-20 10:00:00",
            None,
            None,
            0,
            0,
            0,
            0
        )
    ]
    repository.markOverdueNotified.return_value = True
    notifier = Mock()
    scheduler = TaskScheduler(repository, notifier=notifier)

    result = scheduler.checkOverdueTasks()

    assert len(result) == 1
    assert result[0].overdue_notified is True
    notifier.notify.assert_called_once()


def test_overdue_notification_duplicate_prevention():
    repository = Mock()
    repository.getDueOverdueNotifications.return_value = [
        (
            1, "Overdue task", "", "pending", "2026-12-20",
            None, None, None, 0, 0, 0, 0
        )
    ]
    repository.markOverdueNotified.return_value = False
    notifier = Mock()
    scheduler = TaskScheduler(repository, notifier=notifier)

    result = scheduler.checkOverdueTasks()

    assert result == []
    notifier.notify.assert_not_called()