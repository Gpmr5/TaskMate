from datetime import date, timedelta

import pytest

from utils.date_utils import (
    parseDate,
    formatDate,
    getDaysRemaining,
    isOverdue
)


class TestParseDate:

    def test_valid_date(self):
        result = parseDate("2026-12-25")

        assert result == date(2026, 12, 25)

    def test_invalid_format(self):
        with pytest.raises(ValueError):
            parseDate("25-12-2026")

    def test_invalid_date(self):
        with pytest.raises(ValueError):
            parseDate("2026-02-30")

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            parseDate(20261225)


class TestFormatDate:

    def test_valid_date(self):
        result = formatDate(date(2026, 12, 25))

        assert result == "2026-12-25"

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            formatDate("2026-12-25")


class TestGetDaysRemaining:

    def test_future_deadline(self):
        tomorrow = date.today() + timedelta(days=1)

        assert getDaysRemaining(tomorrow) == 1

    def test_today_deadline(self):
        assert getDaysRemaining(date.today()) == 0

    def test_overdue_deadline(self):
        yesterday = date.today() - timedelta(days=1)

        assert getDaysRemaining(yesterday) == -1

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            getDaysRemaining("2026-12-25")
            
class TestIsOverdue:

    def test_past_deadline(self):
        yesterday = date.today() - timedelta(days=1)

        assert isOverdue(yesterday) is True

    def test_today_deadline(self):
        assert isOverdue(date.today()) is False

    def test_future_deadline(self):
        tomorrow = date.today() + timedelta(days=1)

        assert isOverdue(tomorrow) is False