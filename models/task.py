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
        schedule_executed=False,
        reminder_minutes=0,
        reminder_sent=False,
        overdue_notified=False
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
        self.reminder_minutes = int(reminder_minutes or 0)
        self.reminder_sent = bool(reminder_sent)
        self.overdue_notified = bool(overdue_notified)

    @classmethod
    def fromRow(cls, row):
        if row is None:
            return None

        values = list(row)
        while len(values) < 12:
            values.append(None)

        return cls(
            id=values[0],
            title=values[1],
            description=values[2],
            status=values[3],
            due_date=(
                date.fromisoformat(values[4])
                if values[4] else None
            ),
            created_at=values[5],
            updated_at=values[6],
            scheduled_at=(
                datetime.fromisoformat(values[7])
                if values[7] else None
            ),
            schedule_executed=bool(values[8]),
            reminder_minutes=values[9] if values[9] is not None else 0,
            reminder_sent=bool(values[10]),
            overdue_notified=bool(values[11])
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

    def markCompleted(self):
        self.status = "completed"

    def reopen(self):
        self.status = "pending"

    def updateTitle(self, title):
        self.title = title

    def updateDescription(self, description):
        self.description = description

    def updateDueDate(self, due_date):
        if due_date is None:
            self.due_date = None
            return

        if isinstance(due_date, str):
            self.due_date = date.fromisoformat(due_date)
            return

        if not isinstance(due_date, date):
            raise TypeError("Due date must be a date or YYYY-MM-DD string")

        self.due_date = due_date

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