from datetime import date, datetime
from utils.date_utils import getDaysRemaining


class Task:

    def __init__(
        self,
        id,
        title,
        description="",
        status="pending",
        due_date=None,
        created_at=None,
        updated_at=None,
        scheduled_at=None,
        schedule_executed=False
    ):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.due_date = due_date
        self.created_at = created_at
        self.updated_at = updated_at
        self.scheduled_at = scheduled_at
        self.schedule_executed = bool(schedule_executed)

    @classmethod
    def fromRow(cls, row):
        if row is None:
            return None

        return cls(
            id=row[0],
            title=row[1],
            description=row[2],
            status=row[3],
            due_date=(
                date.fromisoformat(row[4])
                if row[4] else None
            ),
            created_at=row[5],
            updated_at=row[6],
            scheduled_at=(
                datetime.fromisoformat(row[7])
                if row[7] else None
            ),
            schedule_executed=bool(row[8])
        )

    def __str__(self):
        deadline = (
            self.due_date.isoformat()
            if self.due_date
            else "No deadline"
        )

        return (
            f"[{self.id}] {self.title} "
            f"({self.status}) | Due date: {deadline}"
        )

    def getDaysRemaining(self):
        if self.due_date is None:
            return None

        return getDaysRemaining(self.due_date)

    def isOverdue(self):
        if self.due_date is None:
            return False

        if self.status == "completed":
            return False

        return self.due_date < date.today()

    def getDeadlineStatus(self):
        if self.status == "completed":
            return "completed"

        if self.due_date is None:
            return "no_deadline"

        today = date.today()

        if self.due_date < today:
            return "overdue"

        if self.due_date == today:
            return "today"

        return "upcoming"

    def getScheduleStatus(self):
        if self.status == "completed":
            return "completed"

        if self.scheduled_at is None:
            return "not_scheduled"

        now = datetime.now()

        if self.scheduled_at < now:
            return "past"

        if self.scheduled_at.date() == date.today():
            return "today"

        return "upcoming"

    def isScheduleDue(self):
        if self.scheduled_at is None:
            return False

        if self.status != "pending":
            return False

        if self.schedule_executed:
            return False

        return self.scheduled_at <= datetime.now()