# TaskMate

TaskMate is a CLI-based task manager built in Python. It features SQLite data storage,
deadlines, scheduling, reminders, a background scheduler, and desktop notifications.

## Requirements

- Python 3.10+
- `notify-send` (for Linux desktop notifications)
- `pytest` (for development)

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Running

```bash
python main.py
```

You can view all available commands by using the `help` command within the CLI.

## Basic Commands

```text
task add "title" "description" --due YYYY-MM-DD
task list
task show <id>
task update <id> "title" "description" --due YYYY-MM-DD
task update <id> "title" "description" --no-due
task delete <id>
task done <id>
task reopen <id>
```

### Deadline Filtering

```text
task today
task upcoming
task overdue
task no-deadline
task completed
task pending
```

### Scheduling

```text
task schedule <id> "YYYY-MM-DD HH:MM"
task reschedule <id> "YYYY-MM-DD HH:MM"
task schedule clear <id>
task scheduled
task schedule-today
task schedule-upcoming
task schedule-week
task schedule-conflicts <id>
task schedule-due
task schedule-executed
```

### Reminders

```text
task reminder <id> <minutes>
task reminder clear <id>
```

For example, `task reminder 1 10` sets a reminder for task #1, triggered 10 minutes before its scheduled time. ## Architecture

- `core/`: CLI and exception types
- `models/`: Task entity and date/schedule state
- `repositories/`: SQLite data access
- `services/`: Business logic
- `scheduler/`: Background processor for due tasks, reminders, and overdue items
- `notifications/`: Desktop notifier
- `utils/`: Date/time parsing
- `database/`: Connection and schema
- `tests/`: Unit and integration tests

## Database

Data is stored in `data/taskmate.db`. Upon startup, the program checks the schema and adds any necessary columns via migrations.

Database backups and `.db` files are not tracked in Git.

## Testing

```bash
source .venv/bin/activate
pytest -q
```

Testing specific modules:

```bash
pytest -q tests/test_task_scheduling.py
pytest -q tests/test_scheduled_filtering.py
pytest -q tests/test_scheduler_integration.py
pytest -q tests/test_task_service.py
```

## Logging

Application logs are written to `logs/taskmate.log`. This folder is not tracked in Git.

## Constraints

- The CLI uses the local timezone.
- Schedule conflicts are identified by an identical start time (`YYYY-MM-DD HH:MM`).
- Desktop notifications function in Linux environments where `notify-send` is installed.