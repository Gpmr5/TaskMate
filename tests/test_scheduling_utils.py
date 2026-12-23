
from datetime import datetime

import pytest

from utils.scheduling_utils import (
    parseDateTime,
    formatDateTime
)


class TestParseDateTime:

    def test_valid_datetime(self):
        result = parseDateTime("2026-12-24 09:30")

        assert result == datetime(2026, 12, 24, 9, 30)

    def test_invalid_format(self):
        with pytest.raises(ValueError):
            parseDateTime("24-12-2026 09:30")

    def test_invalid_date(self):
        with pytest.raises(ValueError):
            parseDateTime("2026-02-30 09:30")

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            parseDateTime(202612240930)


class TestFormatDateTime:

    def test_valid_datetime(self):
        result = formatDateTime(
            datetime(2026, 12, 24, 9, 30)
        )

        assert result == "2026-12-24 09:30"

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            formatDateTime("2026-12-24 09:30")

    def test_datetime_with_seconds(self):
        with pytest.raises(ValueError):
            formatDateTime(
                datetime(2026, 12, 24, 9, 30, 15)
            )
