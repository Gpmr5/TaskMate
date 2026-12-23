from datetime import date

from utils.date_utils import (
    parseDate,
    formatDate,
    getDaysRemaining,
    isOverdue
)


class Task:

    def __init__(
        self,
        id,
        title,
        description="",
        status="pending",
        due_date=None,
        created_at=None,
        updated_at=None
    ):

        self.id = id
        self.title = title
        self.description = description
        self.status = status

        if isinstance(due_date, str):
            due_date = parseDate(due_date)

        self.due_date = due_date

        self.created_at = created_at
        self.updated_at = updated_at

    def markCompleted(self):
        self.status = "completed"

    def reopen(self):
        self.status = "pending"

    def updateTitle(self, new_title):
        self.title = new_title

    def updateDescription(self, new_description):
        self.description = new_description

    def updateDueDate(self, new_due_date):

        if isinstance(new_due_date, str):
            new_due_date = parseDate(new_due_date)

        if new_due_date is not None and not isinstance(
            new_due_date, date
        ):
            raise TypeError("Expected a date object or None")

        self.due_date = new_due_date

    def getDaysRemaining(self):

        if self.due_date is None:
            return None

        return getDaysRemaining(self.due_date)

    def isOverdue(self):

        if self.due_date is None:
            return False

        if self.status == "completed":
            return False

        return isOverdue(self.due_date)

    def __str__(self):

        status_icon = (
            "[x]"
            if self.status == "completed"
            else "[ ]"
        )

        result = f"{self.id}. {status_icon} {self.title}"

        if self.due_date is not None:
            result += f" | Due: {formatDate(self.due_date)}"

        if self.isOverdue():
            result += " | OVERDUE"

        return result

    @classmethod
    def fromRow(cls, row):

        if row is None:
            return None

        return cls(
            id=row[0],
            title=row[1],
            description=row[2],
            status=row[3],
            due_date=row[4],
            created_at=row[5],
            updated_at=row[6]
        )