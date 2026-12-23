
from datetime import datetime


DATETIME_FORMAT = "%Y-%m-%d %H:%M"


def parseDateTime(value: str) -> datetime:
    """
    Convert YYYY-MM-DD HH:MM string to datetime object.
    """

    if not isinstance(value, str):
        raise TypeError("Date-time must be a string")

    try:
        parsed = datetime.strptime(
            value,
            DATETIME_FORMAT
        )

    except ValueError:
        raise ValueError(
            "Invalid date-time format. Expected YYYY-MM-DD HH:MM"
        )

    if parsed.strftime(DATETIME_FORMAT) != value:
        raise ValueError(
            "Invalid date-time format. Expected YYYY-MM-DD HH:MM"
        )

    return parsed


def formatDateTime(value: datetime) -> str:
    """
    Convert datetime object to YYYY-MM-DD HH:MM string.
    """

    if not isinstance(value, datetime):
        raise TypeError("Expected a datetime object")

    if value.tzinfo is not None:
        raise ValueError("Timezone-aware datetime is not supported")

    if value.second != 0 or value.microsecond != 0:
        raise ValueError("Date-time precision must be minutes")

    return value.strftime(DATETIME_FORMAT)
