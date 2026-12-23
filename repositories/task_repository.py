from database.connection import getConnection


class TaskRepository:

    def createTask(self, title, description="", due_date=None):

        connection = getConnection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO tasks (
                    title,
                    description,
                    due_date
                )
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
                    id,
                    title,
                    description,
                    status,
                    due_date,
                    created_at,
                    updated_at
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
                    id,
                    title,
                    description,
                    status,
                    due_date,
                    created_at,
                    updated_at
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

            cursor.execute(
                """
                UPDATE tasks

                SET
                    title = ?,
                    description = ?,

                    due_date = CASE
                        WHEN ? = 1 THEN NULL
                        WHEN ? IS NOT NULL THEN ?
                        ELSE due_date
                    END,

                    updated_at = datetime('now')

                WHERE id = ?
                """,
                (
                    title,
                    description,
                    int(clear_due_date),
                    due_date,
                    due_date,
                    task_id
                )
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