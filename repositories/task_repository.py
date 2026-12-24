from database.connection import getConnection
from datetime import datetime


class TaskRepository:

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

            cursor.execute(
    """
    SELECT
        id, title, description, status,
        due_date, created_at, updated_at,
        scheduled_at, schedule_executed
    FROM tasks
    ORDER BY id
    """
)

            return cursor.fetchall()

        finally:
            connection.close()
    def getTaskById(self, task_id):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
    """
    SELECT
        id, title, description, status,
        due_date, created_at, updated_at,
        scheduled_at, schedule_executed
    FROM tasks
    WHERE id = ?
    """,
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

    def updateTask(self, task_id, title, description):
        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, updated_at = datetime('now')
                WHERE id = ?
                """,
                (title, description, task_id)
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

            cursor.execute(
                """
                UPDATE tasks
                SET due_date = ?, updated_at = datetime('now')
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