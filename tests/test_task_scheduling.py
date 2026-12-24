from datetime import datetime, timedelta
from unittest.mock import Mock

import pytest

from services.task_service import TaskService


def create_test_service():
    service = TaskService()

    service.repository.updateTaskSchedule = Mock(
        return_value=True
    )

    return service


def test_schedule_future_task():
    service = create_test_service()

    future = datetime.now() + timedelta(days=1)

    result = service.scheduleTask(1, future)

    assert result is True

    service.repository.updateTaskSchedule.assert_called_once()


def test_schedule_past_task():
    service = create_test_service()

    past = datetime.now() - timedelta(days=1)

    with pytest.raises(ValueError):
        service.scheduleTask(1, past)


def test_reschedule_task():
    service = create_test_service()

    future = datetime.now() + timedelta(days=2)

    result = service.rescheduleTask(1, future)

    assert result is True


def test_clear_schedule():
    service = create_test_service()

    result = service.clearTaskSchedule(1)

    assert result is True

    service.repository.updateTaskSchedule.assert_called_once_with(
        1,
        None
    )


def test_invalid_schedule():
    service = create_test_service()

    with pytest.raises(ValueError):
        service.scheduleTask(1, "invalid-date")
        
        
from unittest.mock import Mock
from scheduler.task_scheduler import TaskScheduler


def test_scheduler_initial_state():
    repository = Mock()
    scheduler = TaskScheduler(repository)

    assert scheduler.isRunning() is False


def test_scheduler_start_stop():
    repository = Mock()
    repository.getDueScheduledTasks.return_value = []

    scheduler = TaskScheduler(repository, interval=0.1)

    assert scheduler.start() is True
    assert scheduler.isRunning() is True

    scheduler.stop()

    assert scheduler.isRunning() is False


def test_scheduler_double_start():
    repository = Mock()
    repository.getDueScheduledTasks.return_value = []

    scheduler = TaskScheduler(repository, interval=0.1)

    try:
        assert scheduler.start() is True
        assert scheduler.start() is False
    finally:
        scheduler.stop()


def test_invalid_interval():
    repository = Mock()

    import pytest

    with pytest.raises(ValueError):
        TaskScheduler(repository, interval=0)