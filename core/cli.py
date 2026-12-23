import shlex
from services.task_service import TaskService

def startCLI():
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

        if not parts:
            continue

        command = parts[0].lower()
        args = parts[1:]

        if command == "exit":
            print("Goodbye!")
            break

        elif command == "help":
            print("Task commands:")
            print('  task add "title" ["description"] [--due YYYY-MM-DD]')
            print("  task list")
            print("  task show <id>")
            print('  task update <id> "title" "description" [--due YYYY-MM-DD]')
            print("  task update <id> <title> <description> --no-due")
            print("  task overdue")
            print("  task delete <id>")
            print("  task done <id>")
            print("  task reopen <id>")
            print("  exit")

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

        else:
            print(f"Unknown command: {command}")
            
from utils.date_utils import formatDate


def taskCommand(service, operation, *args):

    if operation == "add":

        arguments = list(args)

        due_date = None

        if "--due" in arguments:

            index = arguments.index("--due")

            if index + 1 >= len(arguments):
                raise ValueError(
                    "Expected a date after --due"
                )

            due_date = arguments[index + 1]

            del arguments[index:index + 2]

        if len(arguments) not in (1, 2):
            raise ValueError(
                'Usage: task add "title" ["description"] [--due YYYY-MM-DD]'
            )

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
            raise ValueError(
                f"Task with ID {task_id} not found."
            )

        result = (
            f"ID: {task.id}\n"
            f"Title: {task.title}\n"
            f"Description: {task.description}\n"
            f"Status: {task.status}\n"
        )

        if task.due_date is not None:

            result += (
                f"Due date: {formatDate(task.due_date)}\n"
                f"Days remaining: {task.getDaysRemaining()}\n"
            )

            if task.isOverdue():
                result += "Warning: This task is overdue.\n"

        else:
            result += "Due date: Not set\n"

        result += f"Created at: {task.created_at}\n"
        result += f"Updated at: {task.updated_at}"

        return result

    elif operation == "update":

        if len(args) < 3:
            raise ValueError(
                'Usage: task update <id> "title" "description" [--due YYYY-MM-DD | --no-due]'
            )

        task_id = int(args[0])

        title = args[1]
        description = args[2]

        options = list(args[3:])

        due_date = None
        clear_due_date = False

        if "--due" in options and "--no-due" in options:
            raise ValueError(
                "Use either --due or --no-due, not both."
            )

        if "--due" in options:

            index = options.index("--due")

            if index + 1 >= len(options):
                raise ValueError(
                    "Expected a date after --due"
                )

            due_date = options[index + 1]

            if len(options) != 2:
                raise ValueError("Invalid update options")

        elif "--no-due" in options:

            if len(options) != 1:
                raise ValueError("Invalid update options")

            clear_due_date = True

        elif options:
            raise ValueError("Unknown update option")

        updated = service.updateTask(
            task_id,
            title,
            description,
            due_date,
            clear_due_date
        )

        if not updated:
            raise ValueError(
                f"Task with ID {task_id} not found."
            )

        return "Task updated successfully."

    elif operation == "overdue":

        if args:
            raise ValueError("Usage: task overdue")

        tasks = service.listOverdueTasks()

        if not tasks:
            return "No overdue tasks found."

        return "\n".join(str(task) for task in tasks)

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

    else:

        raise ValueError(
            f"Unknown task operation: {operation}"
        )