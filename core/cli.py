import shlex
import logging
import sqlite3

from services.task_service import TaskService
from core.exceptions import TaskMateError


logger = logging.getLogger(__name__)

def startCLI(scheduler=None):
    service = TaskService()

    print("Type 'help' for available commands.")

    while True:
        try:
            user_input = input("taskmate> ").strip()
            parts = shlex.split(user_input)

        except ValueError as error:
            print(f"Invalid input: {error}")
            continue

        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        except sqlite3.Error as error:
            logger.exception("Database input could not be parsed")
            print(f"Error: Database operation failed: {error}")
            continue

        if not parts:
            continue

        command = parts[0].lower()
        args = parts[1:]

        if command == "exit":
            print("Goodbye!")
            break

        elif command == "help":
            print("Task Management:")
            print(' task add "title" ["description"] [--due YYYY-MM-DD]')
            print(" task list")
            print(" task show <id>")
            print(' task update <id> "title" "description"')
            print(" task delete <id>")
            print(" task done <id>")
            print(" task reopen <id>")

            print("\nDeadline Management:")
            print(" task deadline <id> <YYYY-MM-DD>")
            print(" task deadline clear <id>")

            print("\nTask Filtering:")
            print(" task today")
            print(" task upcoming")
            print(" task overdue")
            print(" task no-deadline")
            print(" task completed")
            print(" task pending")
            
            print("\nSchedule Management:")
            print(' task schedule <id> "YYYY-MM-DD HH:MM"')
            print(' task reschedule <id> "YYYY-MM-DD HH:MM"')
            print(" task schedule clear <id>")
            print(" task reminder <id> <minutes>")
            print(" task reminder clear <id>")
            
            print("\nScheduled Task Filtering:")
            print(" task scheduled")
            print(" task schedule-today")
            print(" task schedule-upcoming")
            print(" task schedule-week")
            print(" task schedule-conflicts <id>")
            
            print("\nScheduler Monitoring:")
            print(" task schedule-due")
            print(" task schedule-executed")
            print(" scheduler status")

            print("\nGeneral:")
            print(" help")
            print(" exit")

        elif command == "task":
            if not args:
                print("Usage: task <operation> [arguments]")
                continue

            try:
                result = taskCommand(
                    service,
                    args[0].lower(),
                    *args[1:]
                )

                if result is not None:
                    print(result)

            except ValueError as error:
                print(f"Error: {error}")
            except TypeError as error:
                print(f"Error: {error}")
            except TaskMateError as error:
                print(f"Error: {error}")
            except sqlite3.Error:
                logger.exception("Database operation failed")
                print("Error: Database operation failed.")
                
        elif command == "scheduler":
            if args == ["status"]:
                if scheduler is None:
                    print("Scheduler is not configured.")

                elif scheduler.isRunning():
                    print("Scheduler is running.")

                else:
                    print("Scheduler is stopped.")

            else:
                print("Usage: scheduler status")

        else:
            print(f"Unknown command: {command}")
            
from utils.date_utils import formatDate


def taskCommand(service, operation, *args):

    if operation == "add":
        usage = (
            'Usage: task add "title" '
            '["description"] [--due YYYY-MM-DD]'
        )

        if not args:
            raise ValueError(usage)

        arguments = list(args)

        due_date = None

        if "--due" in arguments:
            index = arguments.index("--due")

            if index != len(arguments) - 2:
                raise ValueError(usage)

            due_date = arguments[index + 1]
            arguments = arguments[:index]

        if len(arguments) < 1 or len(arguments) > 2:
            raise ValueError(usage)

        title = arguments[0]

        description = (
            arguments[1]
            if len(arguments) == 2
            else ""
        )

        task = service.addTask(
            title,
            description,
            due_date
        )

        return f"Task created successfully: {task}"

    elif operation == "list":

        if args:
            raise ValueError("Usage: task list")

        tasks = service.listTasks()

        if not tasks:
            return "No tasks found."

        return "\n".join(str(task) for task in tasks)

    elif operation == "show":
        if len(args) != 1:
            raise ValueError("Usage: task show <id>")

        task_id = int(args[0])
        task = service.getTaskById(task_id)

        if task is None:
            raise ValueError(f"Task with ID {task_id} not found.")

        scheduled = (
            task.scheduled_at.strftime("%Y-%m-%d %H:%M")
            if task.scheduled_at
            else "Not scheduled"
        )

        days = task.getDaysRemaining()

        result = (
            f"{task}\n"
            f"Deadline status: {task.getDeadlineStatus()}\n"
            f"Days remaining: {days if days is not None else 'No deadline'}\n"
            f"Scheduled at: {scheduled}\n"
            f"Created at: {task.created_at}\n"
            f"Updated at: {task.updated_at}"
        )

        if task.isOverdue():
            result += "\nWarning: This task is overdue."

        return result

    elif operation == "update":

        usage = (
            'Usage: task update <id> "title" '
            '"description" [--due YYYY-MM-DD | --no-due]'
        )

        if len(args) < 3:
            raise ValueError(usage)

        task_id = int(args[0])
        title = args[1]
        description = args[2]

        options = list(args[3:])

        due_date = None
        clear_due_date = False

        if options:

            if options == ["--no-due"]:
                clear_due_date = True

            elif len(options) == 2 and options[0] == "--due":
                due_date = options[1]

            else:
                raise ValueError(usage)

        updated = service.updateTask(
            task_id,
            title,
            description,
            due_date=due_date,
            clear_due_date=clear_due_date
        )

        if updated:
            return "Task updated successfully."

        return "Task not found."

    elif operation == "delete":

        if len(args) != 1:
            raise ValueError("Usage: task delete <id>")

        deleted = service.deleteTask(int(args[0]))

        if not deleted:
            raise ValueError("Task not found.")

        return "Task deleted successfully."

    elif operation == "done":

        if len(args) != 1:
            raise ValueError("Usage: task done <id>")

        updated = service.completeTask(int(args[0]))

        if not updated:
            raise ValueError("Task not found.")

        return "Task completed successfully."

    elif operation == "reopen":

        if len(args) != 1:
            raise ValueError("Usage: task reopen <id>")

        updated = service.reopenTask(int(args[0]))

        if not updated:
            raise ValueError("Task not found.")

        return "Task reopened successfully."
    
    elif operation == "deadline":

        if len(args) == 2 and args[0] == "clear":
            task_id = int(args[1])
        
            updated = service.clearTaskDeadline(task_id)
        
            if updated:
                return "Task deadline cleared successfully."
        
            return "Task not found."
            
        elif len(args) == 2:
            task_id = int(args[0])
            due_date = args[1]

            updated = service.setTaskDeadline(
                task_id,
                due_date
            )

            if updated:
                return "Task deadline updated successfully."

            return "Task not found."

        return (
            "Usage:\n"
            "task deadline <id> <YYYY-MM-DD>\n"
            "task deadline clear <id>"
        )
    
    elif operation in (
        "today",
        "upcoming",
        "overdue",
        "no-deadline",
        "completed",
        "pending"
    ):
        filters = {
            "today": service.getTodayTasks,
            "upcoming": service.getUpcomingTasks,
            "overdue": service.getOverdueTasks,
            "no-deadline": service.getNoDeadlineTasks,
            "completed": service.getCompletedTasks,
            "pending": service.getPendingTasks
        }

        if args:
            return f"Usage: task {operation}"

        tasks = filters[operation]()

        if not tasks:
            return f"No {operation} tasks found."

        return "\n".join(str(task) for task in tasks)
    
    elif operation == "schedule":

        if len(args) == 2 and args[0] == "clear":
            task_id = int(args[1])

            updated = service.clearTaskSchedule(task_id)

            if updated:
                return "Task schedule cleared successfully."

            return "Task not found."

        if len(args) == 2:
            task_id = int(args[0])
            scheduled_at = args[1]

            updated = service.scheduleTask(
                task_id,
                scheduled_at
            )

            if updated:
                return "Task scheduled successfully."

            return "Task not found."

        return (
            "Usage:\n"
            'task schedule <id> "YYYY-MM-DD HH:MM"\n'
            "task schedule clear <id>"
        )
        
    elif operation == "reschedule":

        if len(args) != 2:
            return 'Usage: task reschedule <id> "YYYY-MM-DD HH:MM"'

        task_id = int(args[0])
        scheduled_at = args[1]

        updated = service.rescheduleTask(
            task_id,
            scheduled_at
        )

        if updated:
            return "Task rescheduled successfully."

        return "Task not found."    

    elif operation == "reminder":
        if len(args) == 2 and args[0].lower() == "clear":
            task_id = int(args[1])
            updated = service.setTaskReminder(task_id, 0)

            if updated:
                return "Task reminder cleared successfully."

            return "Task not found."

        if len(args) != 2:
            return "Usage:\ntask reminder <id> <minutes>\ntask reminder clear <id>"

        task_id = int(args[0])
        reminder_minutes = int(args[1])
        updated = service.setTaskReminder(task_id, reminder_minutes)

        if updated:
            return "Task reminder set successfully."

        return "Task not found."
    
    elif operation in (
        "scheduled",
        "schedule-today",
        "schedule-upcoming",
        "schedule-week"
    ):
        if args:
            return f"Usage: task {operation}"

        filters = {
            "scheduled": service.getScheduledTasks,
            "schedule-today": service.getTodayScheduledTasks,
            "schedule-upcoming": service.getUpcomingScheduledTasks,
            "schedule-week": service.getWeekScheduledTasks
        }

        tasks = filters[operation]()

        if not tasks:
            return f"No {operation} tasks found."

        return "\n".join(
            f"{task} | Scheduled: "
            f"{task.scheduled_at.strftime('%Y-%m-%d %H:%M')}"
            for task in tasks
        )

    elif operation == "schedule-conflicts":
        if len(args) != 1:
            return "Usage: task schedule-conflicts <id>"

        tasks = service.getScheduleConflicts(int(args[0]))

        if not tasks:
            return "No schedule conflicts found."

        return "\n".join(
            f"{task} | Scheduled: "
            f"{task.scheduled_at.strftime('%Y-%m-%d %H:%M')}"
            for task in tasks
        )
    
    elif operation == "schedule-due":
        if args:
            return "Usage: task schedule-due"

        tasks = service.getDueScheduledTasks()

        if not tasks:
            return "No due scheduled tasks."

        return "\n".join(
            f"{task} | Scheduled: {task.scheduled_at}"
            for task in tasks
        )
        
    elif operation == "schedule-executed":
        if args:
            return "Usage: task schedule-executed"

        tasks = service.getExecutedScheduledTasks()

        if not tasks:
            return "No executed schedules."

        return "\n".join(
            f"{task} | Scheduled: {task.scheduled_at}"
            for task in tasks
        )    
            
    else:

        raise ValueError(
            f"Unknown task operation: {operation}"
        )