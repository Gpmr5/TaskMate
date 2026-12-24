from database.connection import getConnection
from datetime import datetime


class TaskRepository:

    def _getColumns(self, connection):
        cursor = connection.cursor()
        cursor.execute("PRAGMA table_info(tasks)")
        return {column[1] for column in cursor.fetchall()}

    def _selectColumns(self, connection, extra_columns=()):
        available = self._getColumns(connection)
        columns = [
            "id",
            "title",
            "description",
            "status",
            "due_date",
            "created_at",
            "updated_at",
        ]
        columns.extend(column for column in extra_columns if column in available)
        return ", ".join(columns)

    def createTask(self, title, description="", due_date=None):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO tasks (title, description, due_date)
                VALUES (?, ?, ?)
                """,
                (title, description, due_date)
            )

            task_id = cursor.lastrowid

            connection.commit()

            return task_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
    def getTasks(self):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            columns = self._selectColumns(
                connection,
                (
                    "scheduled_at",
                    "schedule_executed",
                    "reminder_minutes",
                    "reminder_sent",
                    "overdue_notified"
                )
            )
            cursor.execute(f"SELECT {columns} FROM tasks ORDER BY id")

            return cursor.fetchall()

        finally:
            connection.close()
    def getTaskById(self, task_id):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            columns = self._selectColumns(
                connection,
                (
                    "scheduled_at",
                    "schedule_executed",
                    "reminder_minutes",
                    "reminder_sent",
                    "overdue_notified"
                )
            )
            cursor.execute(
                f"SELECT {columns} FROM tasks WHERE id = ?",
                (task_id,)
            )

            return cursor.fetchone()

        finally:
            connection.close()
    def getOverdueTasks(self):

        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    title,
                    description,
                    status,
                    due_date,
                    created_at,
                    updated_at
                FROM tasks
                WHERE
                    status = 'pending'
                    AND due_date < date('now')
                ORDER BY due_date
                """
            )

            return cursor.fetchall()

        finally:
            connection.close()

    def updateTask(
        self,
        task_id,
        title,
        description,
        due_date=None,
        clear_due_date=False
    ):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            available = self._getColumns(connection)
            set_parts = ["title = ?", "description = ?", "updated_at = datetime('now')"]
            values = [title, description]

            if "due_date" in available:
                if clear_due_date:
                    set_parts.append("due_date = NULL")
                    if "overdue_notified" in available:
                        set_parts.append("overdue_notified = 0")
                elif due_date is not None:
                    set_parts.append("due_date = ?")
                    if "overdue_notified" in available:
                        set_parts.append("overdue_notified = 0")
                    values.append(due_date)

            values.append(task_id)
            cursor.execute(
                f"UPDATE tasks SET {', '.join(set_parts)} WHERE id = ?",
                tuple(values)
            )

            updated = cursor.rowcount > 0

            connection.commit()

            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def deleteTask(self, task_id):

        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                DELETE FROM tasks
                WHERE id = ?
                """,
                (task_id,)
            )

            deleted = cursor.rowcount > 0

            connection.commit()

            return deleted

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def updateTaskStatus(self, task_id, status):

        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE tasks

                SET
                    status = ?,
                    updated_at = datetime('now')

                WHERE id = ?
                """,
                (status, task_id)
            )

            updated = cursor.rowcount > 0

            connection.commit()

            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
            
    def updateTaskDueDate(self, task_id, due_date):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            available = self._getColumns(connection)
            overdue_reset = (
                ", overdue_notified = 0"
                if "overdue_notified" in available
                else ""
            )
            cursor.execute(
                f"""
                UPDATE tasks
                SET due_date = ?
                    {overdue_reset},
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (due_date, task_id)
            )

            updated = cursor.rowcount > 0

            connection.commit()

            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
            
    def updateTaskSchedule(self, task_id, scheduled_at):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE tasks
                SET scheduled_at = ?,
                    schedule_executed = 0,
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (scheduled_at, task_id)
            )

            updated = cursor.rowcount > 0
            connection.commit()

            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def setTaskReminder(self, task_id, reminder_minutes):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE tasks
                SET reminder_minutes = ?,
                    reminder_sent = 0,
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (reminder_minutes, task_id)
            )

            updated = cursor.rowcount > 0
            connection.commit()
            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
            
    def getDueScheduledTasks(self):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            now = datetime.now().strftime("%Y-%m-%d %H:%M")

            cursor.execute(
                """
                SELECT
                    id,
                    title,
                    description,
                    status,
                    due_date,
                    created_at,
                    updated_at,
                    scheduled_at,
                    schedule_executed
                FROM tasks
                WHERE scheduled_at IS NOT NULL
                AND scheduled_at <= ?
                AND status = 'pending'
                AND schedule_executed = 0
                ORDER BY scheduled_at ASC
                """,
                (now,)
            )

            return cursor.fetchall()

        finally:
            connection.close()
            
    def markScheduleExecuted(self, task_id):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            now = datetime.now().strftime("%Y-%m-%d %H:%M")

            cursor.execute(
                """
                UPDATE tasks
                SET schedule_executed = 1,
                    updated_at = datetime('now')
                WHERE id = ?
                AND schedule_executed = 0
                AND status = 'pending'
                AND scheduled_at IS NOT NULL
                AND scheduled_at <= ?;
                """,
                (task_id, now)
            )

            updated = cursor.rowcount == 1

            connection.commit()

            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
            
    def getExecutedScheduledTasks(self):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    title,
                    description,
                    status,
                    due_date,
                    created_at,
                    updated_at,
                    scheduled_at,
                    schedule_executed
                FROM tasks
                WHERE schedule_executed = 1
                ORDER BY scheduled_at DESC
                """
            )

            return cursor.fetchall()

        finally:
            connection.close()

    def getDueReminders(self):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            now = datetime.now()

            cursor.execute(
                """
                SELECT
                    id, title, description, status,
                    due_date, created_at, updated_at,
                    scheduled_at, schedule_executed,
                    reminder_minutes, reminder_sent
                FROM tasks
                WHERE scheduled_at IS NOT NULL
                AND status = 'pending'
                AND reminder_minutes > 0
                AND reminder_sent = 0
                """
            )

            due_reminders = []

            for row in cursor.fetchall():
                scheduled_at = datetime.fromisoformat(row[7])
                reminder_time = scheduled_at.timestamp() - (row[9] * 60)
                if reminder_time <= now.timestamp() and scheduled_at >= now:
                    due_reminders.append(row)

            return due_reminders

        finally:
            connection.close()

    def markReminderSent(self, task_id):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE tasks
                SET reminder_sent = 1,
                    updated_at = datetime('now')
                WHERE id = ?
                AND reminder_sent = 0
                """,
                (task_id,)
            )

            updated = cursor.rowcount == 1
            connection.commit()
            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def getDueOverdueNotifications(self):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT
                    id, title, description, status,
                    due_date, created_at, updated_at,
                    scheduled_at, schedule_executed,
                    reminder_minutes, reminder_sent,
                    overdue_notified
                FROM tasks
                WHERE status = 'pending'
                AND due_date IS NOT NULL
                AND due_date < date('now')
                AND overdue_notified = 0
                """
            )

            return cursor.fetchall()

        finally:
            connection.close()

    def markOverdueNotified(self, task_id):
        connection = getConnection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE tasks
                SET overdue_notified = 1,
                    updated_at = datetime('now')
                WHERE id = ?
                AND overdue_notified = 0
                AND status = 'pending'
                AND due_date IS NOT NULL
                AND due_date < date('now')
                """,
                (task_id,)
            )

            updated = cursor.rowcount == 1
            connection.commit()
            return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()