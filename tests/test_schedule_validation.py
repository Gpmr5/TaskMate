from datetime import datetime, timedelta
from unittest.mock import Mock

import pytest

from services.task_service import TaskService


@pytest.fixture
def service():
    instance = TaskService()

    instance.repository.updateTaskSchedule = Mock(
        return_value=True
    )

    return instance


def test_valid_future_datetime(service):
    future = datetime.now() + timedelta(days=1)

    assert service.scheduleTask(1, future) is True


def test_past_datetime_rejected(service):
    past = datetime.now() - timedelta(minutes=1)

    with pytest.raises(ValueError):
        service.scheduleTask(1, past)


def test_invalid_datetime_format(service):
    with pytest.raises(ValueError):
        service.scheduleTask(1, "2026/12/30 14:30")


def test_invalid_datetime_type(service):
    with pytest.raises(TypeError):
        service.scheduleTask(1, 12345)


def test_clear_schedule(service):
    assert service.clearTaskSchedule(1) is True

    instance_call = service.repository.updateTaskSchedule.call_args

    assert instance_call.args == (1, None)