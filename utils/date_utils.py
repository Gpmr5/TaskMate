from datetime import datetime, date


def parseDate(date_string: str) -> date:
    """
    Convert YYYY-MM-DD string to date object.
    """

    if not isinstance(date_string, str):
        raise TypeError("Date must be a string")

    try:
        return datetime.strptime(
            date_string,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        raise ValueError(
            "Invalid date format. Expected YYYY-MM-DD"
        )


def formatDate(date_obj: date) -> str:
    """
    Convert date object to YYYY-MM-DD string.
    """

    if not isinstance(date_obj, date):
        raise TypeError("Expected a date object")

    return date_obj.strftime("%Y-%m-%d")


def getDaysRemaining(deadline: date) -> int:
    """
    Calculate days remaining until deadline.
    """

    if not isinstance(deadline, date):
        raise TypeError("Deadline must be a date object")

    today = date.today()

    return (deadline - today).days


def isOverdue(deadline: date) -> bool:
    """
    Check whether a deadline has passed.
    """

    return getDaysRemaining(deadline) < 0

from datetime import datetime


def parseDateTime(datetime_string: str) -> datetime:
    if not isinstance(datetime_string, str):
        raise TypeError("Datetime must be a string")

    try:
        return datetime.strptime(
            datetime_string,
            "%Y-%m-%d %H:%M"
        )

    except ValueError:
        raise ValueError(
            "Invalid datetime format. Expected YYYY-MM-DD HH:MM"
        )
        
def formatDateTime(datetime_obj: datetime) -> str:
    if not isinstance(datetime_obj, datetime):
        raise TypeError("Expected a datetime object")

    return datetime_obj.strftime("%Y-%m-%d %H:%M")