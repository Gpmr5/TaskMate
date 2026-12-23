# TaskMate — Project Handover Document

**Баримтын огноо:** 2026-12-23  
**Төслийн зам:** `autumn67/Jarvis/TaskMate`  
**Баримтын зорилго:** Өөр AI систем энэ кодын суурийг судлан, эзэмшигчийн зааврыг дагаж ажлыг үргэлжлүүлэх.

> **Нотолгооны зарчим:** Баримт нь энэ ярианы харагдаж буй түүх болон ажлын хавтас дахь файлуудын одоогийн шалгалтад тулгуурлав. Өмнөх AI-аас handover баримт үүсгэж, хэрэглэгчийн хүссэн inventory/TODO-г нэмсэн түүх бий; харин feature-ийн бизнес зорилго, source өөрчлөлтийн шалтгаан/шийдвэрийн бүрэн түүх UNKNOWN. Таамаглал болон цаашдын саналыг одоогийн кодын баталгаатай үйлдлээс ялгав.

## 1. Project Overview

| Талбар | Мэдээлэл |
|---|---|
| Төслийн нэр | `TaskMate` — CLI дээр хэвлэгддэг нэр нь `TaskMate CLI`, дэд гарчиг нь `Task Manager & Scheduler`. |
| Зорилго | Task-уудыг терминалаас нэмэх, харах/жагсаах, засах/устгах, дууссан/нээлттэй болгох, due date тохируулах болон хугацаа хэтэрсэн task-уудыг харах локал task manager. |
| Шийдэх асуудал | Task-ууд болон optional due date-уудыг локал SQLite файлд хадгалж, командын мөрөөс удирдах боломж олгоно. Төслийн бизнесийн нарийн асуудал/хэрэглээний нөхцөл UNKNOWN. |
| Зорилтот хэрэглэгч | UNKNOWN. |
| Хамрах хүрээ | Локал CLI болон SQLite. Хэрэглэгчийн тоо UNKNOWN; сүлжээний API, web UI, authentication, олон хэрэглэгчийн дэмжлэг кодоор илрээгүй. |
| Онцлог | Python стандарт сангийн `sqlite3` ашигласан локал persistence; optional due date, `updated_at`, overdue жагсаалт; CLI date/datetime утгыг шалгах utility; хуучин schema-д зориулсан энгийн migration logic. |
| Scheduler | Due date хадгалах, үлдсэн өдөр/overdue тооцох болон `task overdue` команд одоо хэрэгжсэн. Гэхдээ товлосон цагт автоматаар ажиллуулах, notification/reminder, давтагдах task эсвэл background scheduler кодоор илрээгүй. |

## 2. Project Requirements

Төслийн тусгай шаардлагын баримт, specification, acceptance criteria илрээгүй. Тиймээс доорх нь **кодод бодитоор байгаа үйлдлийн бүртгэл**, шинэ бизнес шаардлага биш.

### 2.1 Кодод байгаа функцүүд

| Команд / функц | Input | Одоогийн ажиллагаа ба output | Validation / алдаа |
|---|---|---|---|
| `task add "title" ["description"] [--due YYYY-MM-DD]` | Гарчиг, optional description, optional due date | Шинэ pending task үүсгэнэ; амжилтын мессежтэй task-ийн мөрийг харуулна. Due date өгөөгүй бол `NULL`. | Title string бөгөөд strip хийсний дараа хоосон биш; due date яг `YYYY-MM-DD`, боломжгүй date-д `ValueError`. CLI `--due`-ийн дараа утга байхгүйг шалгана. |
| `task list` | Аргументгүй | ID дарааллаар бүх task-ийг гаргана; optional due date, хугацаа хэтэрсэн эсэхийг мөрийн текст харуулна. | Нэмэлт аргумент байвал usage алдаа; хоосон жагсаалт бол `No tasks found.` |
| `task show <id>` | Бүхэл тоон ID | ID, title, description, status, due date/үлдсэн өдөр/overdue анхааруулга, created/updated timestamp гаргана. | Аргументын тоо шалгана; байхгүй task-д `ValueError` мессеж. Тоон биш ID-ийн `int()` алдаа `ValueError` тул handler-т хэвлэгдэнэ. |
| `task update <id> "title" "description" [--due YYYY-MM-DD \| --no-due]` | ID, title, description, optional date update/clear | Title/description-ийг шинэчилнэ; `--due` өгвөл due date сольж, `--no-due` өгвөл арилгана; option өгөхгүй бол одоогийн due date хадгалагдана. | Хоёр due option-ыг зэрэг зөвшөөрөхгүй; хоосон/буруу date, илүү/танихгүй option, олдоогүй ID-д алдаа. |
| `task overdue` | Аргументгүй | `pending` бөгөөд due date нь өнөөдрөөс өмнөх task-уудыг due date өсөхөөр гаргана. | Аргумент байвал usage алдаа; хоосон бол `No overdue tasks found.` |
| `task delete <id>` | Бүхэл тоон ID | Task устгаж амжилтын мессеж гаргана. | Буруу формат/аргументын тоо, олдоогүй task-д `ValueError` мессеж. |
| `task done <id>`, `task reopen <id>` | Бүхэл тоон ID | Status-ыг `completed`/`pending` болгоно; амжилтын мессеж харуулна. | Олдоогүй ID-д `ValueError`; schema status утгыг хязгаарлана. |
| `help`, `exit` | Команд | Командын syntax харуулах эсвэл CLI-г дуусгана. `EOFError`/`KeyboardInterrupt` үед goodbye хэвлэнэ. | `shlex.split` parsing `ValueError`-ийг `Invalid input` гэж харуулна. |
| `parseDate`, `formatDate`, `getDaysRemaining`, `isOverdue` | ISO date string эсвэл `date` | Огноо parse/format, өнөөдрөөс өдрийн зөрүү болон overdue boolean тооцно. | Буруу төрөлд `TypeError`; буруу огноонд `ValueError`. |
| `parseDateTime`, `formatDateTime` | `YYYY-MM-DD HH:MM` эсвэл `datetime` | Minute precision-тэй date/time string болон `datetime` хооронд хөрвүүлнэ. | Буруу төрөлд `TypeError`; буруу формат, секунд/microsecond эсвэл timezone-aware datetime-д `ValueError`. Task model/CLI-д одоогоор ашиглагдахгүй. |

### 2.2 Functional / non-functional шаардлагын статус

- **Кодод баталгаажсан functional behavior:** Дээрх task CRUD/status CLI, optional due date, overdue list, локал SQLite persistence, date болон datetime helper-үүд.
- **DB invariants:** `title` `NULL` биш ба trim хийсний дараах урт нь 0-ээс их; `description` `NULL` биш, default `''`; status нь зөвхөн `pending` эсвэл `completed`; `due_date` optional text; `created_at`, `updated_at` нь SQLite `datetime('now')` default-той text.
- **Non-functional шаардлага:** Тусгай performance, security, availability, portability, localization, backup, concurrency, deployment зорилтууд UNKNOWN.
- **Одоогоор тодорхойгүй:** автомат цагийн хуваарь/notification/reminder, давтагдах task, date/time-ийн timezone policy, task жагсаалтын бусад шүүлтүүр, устгасан task сэргээх, хэрэглэгчийн өгөгдөл хамгаалах/backup policy.
- **Error handling-ийн анзаарах зүйл:** Repository-ийн write method-ууд DB exception үед rollback хийж exception-ийг дахин гаргана. CLI task command-ийн `ValueError`-ийг `Error: ...` хэлбэрээр хэвлэнэ; олдоогүй task-ийн `show` мөн тодорхой `ValueError` гаргана. SQLite-ийн бусад exception CLI handler-т баригдахгүй. Тоон биш ID-ийн `int()` ValueError handler-т баригдах боловч мессеж нь Python-ийн хөрвүүлэлтийн текст байна.

## 3. Technology Stack

| Хэсэг | Одоогоор илэрсэн | Сонгосон шалтгаан |
|---|---|---|
| Хэл | Python. Ажлын орчны `.venv` нь Python 3.13 гэж харагдсан. Төслийн дэмждэг Python хувилбарын албан шаардлага UNKNOWN. | Яагаад сонгосон нь UNKNOWN. |
| CLI | Python `input`, `print`, `shlex` стандарт сан. | Сонгосон шалтгаан UNKNOWN. |
| Persistence | SQLite, Python `sqlite3`; файл `data/taskmate.db`. | Локал DB ашиглаж байгаа нь батлагдсан; яагаад SQLite сонгосон нь UNKNOWN. |
| DB schema | `database/schema.sql`. | Одоо ганц `tasks` хүснэгт. |
| Огноо | `datetime.date`, `datetime.datetime` стандарт сан. | Сонгосон шалтгаан UNKNOWN. |
| Test | `pytest`; `tests/` хүрээнд 49 тест PASS (2026-12-23 шалгасан). | Тест framework-ийг сонгосон түүх UNKNOWN. |
| Third-party runtime dependencies | `requirements.txt` хоосон. | Одоогийн runtime код зөвхөн Python стандарт сан ашиглаж байна. |
| Framework | Web/framework илрээгүй. | Хамаарахгүй / UNKNOWN. |

## 4. Project Architecture

### 4.1 Өндөр түвшний урсгал

```text
main.py
  ├─ database.connection.initializeDatabase()
  │    └─ database/schema.sql → data/taskmate.db
  └─ core.cli.startCLI()
       └─ core.cli.taskCommand()
            └─ services.task_service.TaskService
                 ├─ models.task.Task (DB row-оос объект үүсгэх)
                 └─ repositories.task_repository.TaskRepository
                      └─ database.connection.getConnection()
                           └─ SQLite database file
```

CLI командын input-ийг `shlex.split` задлана. `TaskService` title validation ба DB row-уудыг `Task` объект болгох ажлыг хариуцна. `TaskRepository` SQL ажиллагааг хариуцна. Холболт бүрт тусдаа SQLite connection нээж хаана.

### 4.2 Файлын бүтэц

```text
TaskMate/
├── main.py
├── core/
│   ├── __init__.py
│   ├── cli.py
│   └── exceptions.py          # хоосон
├── database/
│   ├── __init__.py
│   ├── connection.py
│   └── schema.sql
├── data/
│   ├── taskmate.db            # локал runtime өгөгдөл; .gitignore-д орсон
│   └── taskmate_backup.db     # локал backup файл; .gitignore-д орсон
├── models/
│   ├── __init__.py
│   └── task.py
├── repositories/
│   ├── __init__.py
│   └── task_repository.py
├── services/
│   ├── __init__.py
│   └── task_service.py
├── utils/
│   ├── date_utils.py
│   └── scheduling_utils.py
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_date_utils.py
│   ├── test_scheduling_utils.py
│   ├── test_task.py
│   ├── test_task_repository.py
│   └── test_task_service.py
├── test_task_model.py          # pytest-д зориулсан test биш, top-level demo script
├── test_task_service.py        # test нэртэй top-level demo; DB-д бичдэг
├── README.md                   # хоосон
└── requirements.txt            # хоосон
```

Дээрх нь app болон холбогдох файлуудын бүтэц; `.venv`, `__pycache__`, pytest cache зэрэг үүсмэл файлыг хасав.

### 4.3 Python файлын бүрэн inventory

Доорх ажлын хавтас дахь бүх 23 project `.py` файл 5.2-т бүтнээрээ оруулсан эсвэл хоосон гэдгийг тэмдэглэсэн. `.venv` доторх гуравдагч талын package файлууд болон `__pycache__` дахь `.pyc` файлууд project source биш тул оруулаагүй.

| Файл | Төлөв / зориулалт |
|---|---|
| `main.py` | Бүрэн код 5.2-т; application entry point. |
| `core/cli.py` | Бүрэн код 5.2-т; CLI REPL ба командын dispatch. |
| `core/exceptions.py` | Хоосон. |
| `core/__init__.py` | Хоосон. |
| `database/connection.py` | Бүрэн код 5.2-т; SQLite connection ба schema initialization. |
| `database/__init__.py` | Хоосон. |
| `models/task.py` | Бүрэн код 5.2-т; Task модель. |
| `models/__init__.py` | Хоосон. |
| `repositories/task_repository.py` | Бүрэн код 5.2-т; SQL repository. |
| `repositories/__init__.py` | Хоосон. |
| `services/task_service.py` | Бүрэн код 5.2-т; task use-case/service. |
| `services/__init__.py` | Хоосон. |
| `utils/date_utils.py` | Бүрэн код 5.2-т; date/overdue utility. |
| `utils/scheduling_utils.py` | Бүрэн код 5.2-т; minute-precision datetime conversion utility. |
| `tests/test_cli.py` | Бүрэн код 5.2-т; CLI behavior fake service-ээр шалгана. |
| `tests/test_date_utils.py` | Бүрэн код 5.2-т; date болон overdue utility-ийн pytest тестүүд. |
| `tests/test_scheduling_utils.py` | Бүрэн код 5.2-т; datetime parse/format-ийн 7 pytest тест. |
| `tests/test_task.py` | Бүрэн код 5.2-т; Task model-ийн тестүүд. |
| `tests/test_task_repository.py` | Бүрэн код 5.2-т; tmp_path SQLite-д repository тестэлнэ. |
| `tests/test_task_service.py` | Бүрэн код 5.2-т; fake repository-той service тестүүд. |
| `tests/__init__.py` | Хоосон. |
| `test_task_model.py` | Бүрэн код 5.2-т; top-level model demo script. |
| `test_task_service.py` (project root) | Бүрэн код 5.2-т; top-level service demo script, DB-д өөрчлөлт хийдэг. |

### 4.4 Модуль, class, function

- `main.py`: entry point; эхлээд DB schema-г initialize, дараа нь CLI-г эхлүүлнэ.
- `core/cli.py`: `startCLI()` REPL цикл; `taskCommand(service, operation, *args)` команд dispatch болон форматчилсан output.
- `database/connection.py`: `getConnection()` data хавтас/SQLite connection үүсгэнэ, foreign key enforcement асаана; `migrateDatabase()` хуучин `tasks` хүснэгтэд due date болон updated timestamp column дутвал нэмнэ; `initializeDatabase()` schema-г ажиллуулаад migration хийнэ.
- `models/task.py`: `Task` class; status, due date, timestamps, үлдсэн өдөр/overdue, `__str__`, `fromRow`.
- `repositories/task_repository.py`: `TaskRepository`; CRUD, due date хадгалалт/цэвэрлэгээ, хугацаа хэтэрсэн pending task query, `updated_at` refresh.
- `services/task_service.py`: `TaskService`; title болон due date validation/normalization, repository-оос Task үүсгэх, CRUD/status/overdue use-case.
- `utils/date_utils.py`: `parseDate`, `formatDate`, `getDaysRemaining`, `isOverdue`; task model болон service-д ашиглагдана.
- `utils/scheduling_utils.py`: `parseDateTime`, `formatDateTime`; datetime value-г минутын precision-тэй текст болгож хөрвүүлнэ, task flow-д холбогдоогүй.
- `database/schema.sql`: `tasks` хүснэгтийн schema/constraints, optional `due_date`, `created_at`, `updated_at`.
- `core/exceptions.py`: хоосон; custom exception одоогоор алга.

## 5. Current Implementation

### 5.1 Төлөв

- **Хэрэгжсэн:** CLI task CRUD ба status update; optional due date хадгалах/шинэчлэх/арилгах; overdue task жагсаах; үлдсэн өдөр ба overdue тооцох; `created_at`/`updated_at`; SQLite schema migration; CLI, model, repository, service, date, datetime tests.
- **Одоогоор кодоор нотлогдоогүй эсвэл эхлээгүй:** Цагт суурилсан автомат scheduler, notification/reminder, recurring task, priority, search/filter, дата backup policy, concurrency болон timezone-ийн тодорхой бодлого.
- **Одоо засагдаагүй анхаарах асуудал/ажиглалт:** `test_task_service.py` (project root) нь pytest-ийн `test_*.py` discovery-д орж DB-д бичих магадлалтай; `tests/` хавтасны тестүүд тусгаар DB/fake-үүд хэрэглэдэг. `updated_at` refresh болон migration-д тусгай тест харагдаагүй. `utils/scheduling_utils.py` нь одоогоор CLI/model/service-д дуудагдахгүй utility.
- **Тестийн нотолгоо:** `./.venv/bin/pytest -q tests/` амжилттай, **49 passed in 0.08s** (2026-12-23 шалгасан). Энэ команд root түвшний `test_task_service.py`-ийг зориуд хамруулаагүй.
- **Өгөгдлийн файл:** `data/taskmate.db` болон `data/taskmate_backup.db` ажлын хавтаст байна. DB файлын агуулгыг баримтад хуулж оруулаагүй; өгөгдөлтэй файл тул устгах/reset хийхээс өмнө эзэмшигчийн зөвшөөрөл ба backup-ийг баталгаажуул.
- **Development history:** Өмнөх handover snapshot-т deadline байхгүй байсан. Одоогийн source-д `due_date`, `updated_at`, migration, overdue CLI/service/repository flow болон scheduling/date/test файлууд нэмэгдсэн байна. Яг хэзээ, хэн, ямар шийдвэрийн дагуу нэмсэн нь UNKNOWN. Эцэг Git ажлын мод `autumn67/`-г untracked гэж харуулсан тул commit түүхээс батлах боломжгүй.

### 5.2 Input/output ба кодын бүрэн эх

Доорх код нь шалгасан одоогийн файлуудаас хуулсан. Хоосон файлыг кодын блокт орхиж, хоосон гэдгийг тэмдэглэв.

#### `main.py`

```python
from core.cli import startCLI
from database.connection import initializeDatabase


def main():
    initializeDatabase()

    print("=" * 40)
    print("          TaskMate CLI")
    print("     Task Manager & Scheduler")
    print("=" * 40)

    startCLI()


if __name__ == "__main__":
    main()
```

#### `core/cli.py`

```python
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
```

#### `core/exceptions.py`

Хоосон файл.

#### `database/connection.py`

```python
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_FILE = DATA_DIR / "taskmate.db"


def getConnection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def migrateDatabase(connection):
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(tasks)")

    existing_columns = {
        column[1]
        for column in cursor.fetchall()
    }

    if "due_date" not in existing_columns:
        cursor.execute("""
            ALTER TABLE tasks
            ADD COLUMN due_date TEXT
        """)

    if "updated_at" not in existing_columns:
        cursor.execute("""
            ALTER TABLE tasks
            ADD COLUMN updated_at TEXT
        """)

        cursor.execute("""
            UPDATE tasks
            SET updated_at = created_at
            WHERE updated_at IS NULL
        """)


def initializeDatabase():
    schema_file = PROJECT_ROOT / "database" / "schema.sql"

    connection = getConnection()

    try:
        schema = schema_file.read_text(encoding="utf-8")

        connection.executescript(schema)

        migrateDatabase(connection)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
```

#### `database/schema.sql`

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL
        CHECK (length(trim(title)) > 0),

    description TEXT NOT NULL DEFAULT '',

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'completed')),

    due_date TEXT,

    created_at TEXT NOT NULL
        DEFAULT (datetime('now')),

    updated_at TEXT NOT NULL
        DEFAULT (datetime('now'))
);
```

#### `models/task.py`

```python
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
```

#### `repositories/task_repository.py`

```python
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
```

#### `services/task_service.py`

```python
from models.task import Task
from repositories.task_repository import TaskRepository

from utils.date_utils import (
    parseDate,
    formatDate
)


class TaskService:

    def __init__(self):
        self.repository = TaskRepository()

    def _validateTitle(self, title):

        if not isinstance(title, str):
            raise TypeError("Task title must be a string")

        title = title.strip()

        if not title:
            raise ValueError("Task title cannot be empty")

        return title

    def _normalizeDueDate(self, due_date):

        if due_date is None:
            return None

        if isinstance(due_date, str):
            due_date = parseDate(due_date)

        return formatDate(due_date)

    def addTask(
        self,
        title,
        description="",
        due_date=None
    ):

        title = self._validateTitle(title)

        due_date = self._normalizeDueDate(due_date)

        task_id = self.repository.createTask(
            title,
            description,
            due_date
        )

        return self.getTaskById(task_id)

    def listTasks(self):

        rows = self.repository.getTasks()

        return [
            Task.fromRow(row)
            for row in rows
        ]

    def listOverdueTasks(self):

        rows = self.repository.getOverdueTasks()

        return [
            Task.fromRow(row)
            for row in rows
        ]

    def getTaskById(self, task_id):

        row = self.repository.getTaskById(task_id)

        return Task.fromRow(row)

    def updateTask(
        self,
        task_id,
        title,
        description,
        due_date=None,
        clear_due_date=False
    ):

        title = self._validateTitle(title)

        due_date = self._normalizeDueDate(due_date)

        return self.repository.updateTask(
            task_id,
            title,
            description,
            due_date,
            clear_due_date
        )

    def deleteTask(self, task_id):

        return self.repository.deleteTask(task_id)

    def completeTask(self, task_id):

        return self.repository.updateTaskStatus(
            task_id,
            "completed"
        )

    def reopenTask(self, task_id):

        return self.repository.updateTaskStatus(
            task_id,
            "pending"
        )
```

#### `utils/date_utils.py`

```python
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
```

#### `utils/scheduling_utils.py`

```python

from datetime import datetime


DATETIME_FORMAT = "%Y-%m-%d %H:%M"


def parseDateTime(value: str) -> datetime:
    """
    Convert YYYY-MM-DD HH:MM string to datetime object.
    """

    if not isinstance(value, str):
        raise TypeError("Date-time must be a string")

    try:
        parsed = datetime.strptime(
            value,
            DATETIME_FORMAT
        )

    except ValueError:
        raise ValueError(
            "Invalid date-time format. Expected YYYY-MM-DD HH:MM"
        )

    if parsed.strftime(DATETIME_FORMAT) != value:
        raise ValueError(
            "Invalid date-time format. Expected YYYY-MM-DD HH:MM"
        )

    return parsed


def formatDateTime(value: datetime) -> str:
    """
    Convert datetime object to YYYY-MM-DD HH:MM string.
    """

    if not isinstance(value, datetime):
        raise TypeError("Expected a datetime object")

    if value.tzinfo is not None:
        raise ValueError("Timezone-aware datetime is not supported")

    if value.second != 0 or value.microsecond != 0:
        raise ValueError("Date-time precision must be minutes")

    return value.strftime(DATETIME_FORMAT)
```

#### `tests/test_date_utils.py`

```python
from datetime import date, timedelta

import pytest

from utils.date_utils import (
    parseDate,
    formatDate,
    getDaysRemaining,
    isOverdue
)


class TestParseDate:

    def test_valid_date(self):
        result = parseDate("2026-12-25")

        assert result == date(2026, 12, 25)

    def test_invalid_format(self):
        with pytest.raises(ValueError):
            parseDate("25-12-2026")

    def test_invalid_date(self):
        with pytest.raises(ValueError):
            parseDate("2026-02-30")

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            parseDate(20261225)


class TestFormatDate:

    def test_valid_date(self):
        result = formatDate(date(2026, 12, 25))

        assert result == "2026-12-25"

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            formatDate("2026-12-25")


class TestGetDaysRemaining:

    def test_future_deadline(self):
        tomorrow = date.today() + timedelta(days=1)

        assert getDaysRemaining(tomorrow) == 1

    def test_today_deadline(self):
        assert getDaysRemaining(date.today()) == 0

    def test_overdue_deadline(self):
        yesterday = date.today() - timedelta(days=1)

        assert getDaysRemaining(yesterday) == -1

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            getDaysRemaining("2026-12-25")

class TestIsOverdue:

    def test_past_deadline(self):
        yesterday = date.today() - timedelta(days=1)

        assert isOverdue(yesterday) is True

    def test_today_deadline(self):
        assert isOverdue(date.today()) is False

    def test_future_deadline(self):
        tomorrow = date.today() + timedelta(days=1)

        assert isOverdue(tomorrow) is False
```

#### `tests/test_task.py`

```python
from datetime import date, timedelta

from models.task import Task


def test_create_task():

    task = Task(
        1,
        "Learn Python",
        "Study OOP"
    )

    assert task.id == 1
    assert task.title == "Learn Python"
    assert task.description == "Study OOP"
    assert task.status == "pending"
    assert task.due_date is None


def test_mark_completed():

    task = Task(1, "Learn Python")

    task.markCompleted()

    assert task.status == "completed"


def test_reopen_task():

    task = Task(
        1,
        "Learn Python",
        status="completed"
    )

    task.reopen()

    assert task.status == "pending"


def test_update_due_date():

    task = Task(1, "Learn Python")

    task.updateDueDate("2026-12-31")

    assert task.due_date == date(2026, 12, 31)


def test_clear_due_date():

    task = Task(
        1,
        "Learn Python",
        due_date="2026-12-31"
    )

    task.updateDueDate(None)

    assert task.due_date is None


def test_days_remaining():

    tomorrow = date.today() + timedelta(days=1)

    task = Task(
        1,
        "Learn Python",
        due_date=tomorrow
    )

    assert task.getDaysRemaining() == 1


def test_overdue_task():

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        1,
        "Learn Python",
        due_date=yesterday
    )

    assert task.isOverdue() is True


def test_completed_task_is_not_overdue():

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        1,
        "Learn Python",
        status="completed",
        due_date=yesterday
    )

    assert task.isOverdue() is False


def test_task_without_deadline():

    task = Task(1, "Learn Python")

    assert task.getDaysRemaining() is None
    assert task.isOverdue() is False
```

#### `tests/test_scheduling_utils.py`

```python

from datetime import datetime

import pytest

from utils.scheduling_utils import (
    parseDateTime,
    formatDateTime
)


class TestParseDateTime:

    def test_valid_datetime(self):
        result = parseDateTime("2026-12-24 09:30")

        assert result == datetime(2026, 12, 24, 9, 30)

    def test_invalid_format(self):
        with pytest.raises(ValueError):
            parseDateTime("24-12-2026 09:30")

    def test_invalid_date(self):
        with pytest.raises(ValueError):
            parseDateTime("2026-02-30 09:30")

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            parseDateTime(202612240930)


class TestFormatDateTime:

    def test_valid_datetime(self):
        result = formatDateTime(
            datetime(2026, 12, 24, 9, 30)
        )

        assert result == "2026-12-24 09:30"

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            formatDateTime("2026-12-24 09:30")

    def test_datetime_with_seconds(self):
        with pytest.raises(ValueError):
            formatDateTime(
                datetime(2026, 12, 24, 9, 30, 15)
            )
```

#### `tests/test_cli.py`

```python
from datetime import date

import pytest

from core.cli import taskCommand
from models.task import Task


class FakeTaskService:

    def __init__(self):

        self.task = Task(
            1,
            "Learn Python",
            "Study OOP",
            due_date="2099-01-01",
            created_at="2026-12-23 10:00:00",
            updated_at="2026-12-23 10:00:00"
        )

    def addTask(self, title, description="", due_date=None):

        return Task(
            2,
            title,
            description,
            due_date=due_date
        )

    def listTasks(self):
        return [self.task]

    def getTaskById(self, task_id):

        if task_id == 1:
            return self.task

        return None

    def updateTask(
        self,
        task_id,
        title,
        description,
        due_date=None,
        clear_due_date=False
    ):

        if task_id != 1:
            return False

        self.task.title = title
        self.task.description = description

        if clear_due_date:
            self.task.updateDueDate(None)
        elif due_date is not None:
            self.task.updateDueDate(due_date)

        return True

    def listOverdueTasks(self):
        return []

    def deleteTask(self, task_id):
        return task_id == 1

    def completeTask(self, task_id):
        return task_id == 1

    def reopenTask(self, task_id):
        return task_id == 1


@pytest.fixture
def service():
    return FakeTaskService()


def test_add_task_with_deadline(service):

    result = taskCommand(
        service,
        "add",
        "Learn Python",
        "--due",
        "2026-12-31"
    )

    assert "Task created successfully" in result


def test_show_task(service):

    result = taskCommand(
        service,
        "show",
        "1"
    )

    assert "Learn Python" in result
    assert "Due date: 2099-01-01" in result


def test_show_nonexistent_task(service):

    with pytest.raises(ValueError):
        taskCommand(service, "show", "999")


def test_update_task_deadline(service):

    result = taskCommand(
        service,
        "update",
        "1",
        "Learn Advanced Python",
        "Study OOP",
        "--due",
        "2027-01-15"
    )

    assert result == "Task updated successfully."
    assert service.task.due_date == date(2027, 1, 15)


def test_clear_task_deadline(service):

    taskCommand(
        service,
        "update",
        "1",
        "Learn Python",
        "Study OOP",
        "--no-due"
    )

    assert service.task.due_date is None


def test_overdue_command(service):

    result = taskCommand(service, "overdue")

    assert result == "No overdue tasks found."
```

#### `tests/test_task_repository.py`

```python
import sqlite3

import pytest

import repositories.task_repository as repository_module

from repositories.task_repository import TaskRepository


@pytest.fixture
def repository(tmp_path, monkeypatch):

    database_path = tmp_path / "test_taskmate.db"

    connection = sqlite3.connect(database_path)

    connection.executescript("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending',
            due_date TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)

    connection.close()

    def test_connection():
        return sqlite3.connect(database_path)

    monkeypatch.setattr(
        repository_module,
        "getConnection",
        test_connection
    )

    return TaskRepository()


def test_create_task(repository):

    task_id = repository.createTask(
        "Learn Python",
        "Study OOP",
        "2026-12-31"
    )

    row = repository.getTaskById(task_id)

    assert row[1] == "Learn Python"
    assert row[2] == "Study OOP"
    assert row[4] == "2026-12-31"


def test_update_task_deadline(repository):

    task_id = repository.createTask(
        "Learn Python"
    )

    updated = repository.updateTask(
        task_id,
        "Learn Advanced Python",
        "Study OOP",
        "2027-01-15"
    )

    row = repository.getTaskById(task_id)

    assert updated is True
    assert row[4] == "2027-01-15"


def test_clear_task_deadline(repository):

    task_id = repository.createTask(
        "Learn Python",
        due_date="2026-12-31"
    )

    repository.updateTask(
        task_id,
        "Learn Python",
        "",
        clear_due_date=True
    )

    row = repository.getTaskById(task_id)

    assert row[4] is None


def test_update_nonexistent_task(repository):

    result = repository.updateTask(
        999,
        "Learn Python",
        ""
    )

    assert result is False


def test_get_overdue_tasks(repository):

    repository.createTask(
        "Overdue task",
        due_date="2000-01-01"
    )

    repository.createTask(
        "Future task",
        due_date="2099-01-01"
    )

    overdue_tasks = repository.getOverdueTasks()

    assert len(overdue_tasks) == 1
    assert overdue_tasks[0][1] == "Overdue task"
```

#### `tests/test_task_service.py`

```python
from datetime import date

import pytest

from services.task_service import TaskService


class FakeTaskRepository:

    def __init__(self):

        self.tasks = {}
        self.next_id = 1

    def createTask(self, title, description, due_date):

        task_id = self.next_id
        self.next_id += 1

        self.tasks[task_id] = (
            task_id,
            title,
            description,
            "pending",
            due_date,
            "2026-12-23 10:00:00",
            "2026-12-23 10:00:00"
        )

        return task_id

    def getTaskById(self, task_id):
        return self.tasks.get(task_id)

    def getTasks(self):
        return list(self.tasks.values())

    def getOverdueTasks(self):

        today = date.today().isoformat()

        return [
            task
            for task in self.tasks.values()
            if (
                task[3] == "pending"
                and task[4] is not None
                and task[4] < today
            )
        ]

    def updateTask(
        self,
        task_id,
        title,
        description,
        due_date=None,
        clear_due_date=False
    ):

        if task_id not in self.tasks:
            return False

        task = list(self.tasks[task_id])

        task[1] = title
        task[2] = description

        if clear_due_date:
            task[4] = None
        elif due_date is not None:
            task[4] = due_date

        self.tasks[task_id] = tuple(task)

        return True

    def deleteTask(self, task_id):

        return self.tasks.pop(task_id, None) is not None

    def updateTaskStatus(self, task_id, status):

        if task_id not in self.tasks:
            return False

        task = list(self.tasks[task_id])
        task[3] = status

        self.tasks[task_id] = tuple(task)

        return True


@pytest.fixture
def service():

    task_service = TaskService()

    task_service.repository = FakeTaskRepository()

    return task_service


def test_add_task(service):

    task = service.addTask(
        "Learn Python",
        "Study OOP",
        "2026-12-31"
    )

    assert task.title == "Learn Python"
    assert task.due_date == date(2026, 12, 31)


def test_add_task_without_deadline(service):

    task = service.addTask("Learn Python")

    assert task.due_date is None


def test_reject_empty_title(service):

    with pytest.raises(ValueError):
        service.addTask("   ")


def test_reject_invalid_date(service):

    with pytest.raises(ValueError):
        service.addTask(
            "Learn Python",
            due_date="2026-02-30"
        )


def test_update_deadline(service):

    task = service.addTask(
        "Learn Python",
        due_date="2026-12-31"
    )

    result = service.updateTask(
        task.id,
        "Learn Advanced Python",
        "Study OOP",
        "2027-01-15"
    )

    updated_task = service.getTaskById(task.id)

    assert result is True
    assert updated_task.due_date == date(2027, 1, 15)


def test_clear_deadline(service):

    task = service.addTask(
        "Learn Python",
        due_date="2026-12-31"
    )

    service.updateTask(
        task.id,
        "Learn Python",
        "",
        clear_due_date=True
    )

    updated_task = service.getTaskById(task.id)

    assert updated_task.due_date is None


def test_complete_task(service):

    task = service.addTask("Learn Python")

    service.completeTask(task.id)

    updated_task = service.getTaskById(task.id)

    assert updated_task.status == "completed"


def test_delete_task(service):

    task = service.addTask("Learn Python")

    assert service.deleteTask(task.id) is True
    assert service.getTaskById(task.id) is None


def test_nonexistent_task(service):

    assert service.getTaskById(999) is None
```

#### `test_task_model.py`

```python
from models.task import Task


task = Task(
    1,
    "Learn Python OOP",
    "Study classes and objects"
)

print(task)

task.markCompleted()
print(task)

task.reopen()
print(task)

task.updateTitle("Learn Advanced Python")
print(task)

task.updateDescription("Study inheritance and polymorphism")

print(task.description)
```

#### `test_task_service.py`

```python
from services.task_service import TaskService


service = TaskService()

print(service.addTask("Learn Python", "Study OOP"))
print(service.addTask("Build TaskMate", "Create CLI application"))

print(service.listTasks())

print(service.completeTask(1))

print(service.listTasks())

print(service.reopenTask(1))

print(service.updateTask(
    2,
    "Build Advanced TaskMate",
    "Add scheduling features"
))

print(service.deleteTask(1))

print(service.listTasks())
```

Энэ файл `test_*.py` нэршилтэй бөгөөд top-level дээр database-д INSERT/UPDATE/DELETE хийдэг. Pytest-ийн ердийн discovery үүнийг импортлоход demo ажиллагаа давтагдаж, өгөгдөл өөрчлөгдөж болзошгүй; одоогоор тусгаар тест гэж үзэж болохгүй.

#### Бусад файлуудын одоогийн агуулга

- `README.md`: хоосон.
- `requirements.txt`: хоосон.
- `core/__init__.py`, `database/__init__.py`, `models/__init__.py`, `repositories/__init__.py`, `services/__init__.py`, `tests/__init__.py`: хоосон.
- `.gitignore`:

```gitignore
.venv/
__pycache__/
*.pyc

*.db
*.db-journal
*.db-wal
*.db-shm

.pytest_cache/
.coverage
```

## 6. Development History

- Өмнөх кодын snapshot/өмнөх handover үед task нь title/description/status-той байсан, deadline column болон overdue command байгаагүй.
- Одоогийн source-д optional `due_date`, `updated_at`, хуучин schema-г нэмэлт column-оор шинэчлэх `migrateDatabase`, deadline CLI options (`--due`, `--no-due`), overdue query/команд, `isOverdue`, datetime parse/format utility нэмэгдсэн байна.
- Нэмэлт тестүүд одоо CLI, model, repository, service, date/overdue болон scheduling datetime parsing-ийг хамарна. `tests/` хүрээ **49 тест PASS**.
- Харагдаж буй ярианы хүрээнд эзэмшигч эдгээр source өөрчлөлтийн зорилго, техникийн сонголт, эсвэл хэрэгжүүлэлтийн шалтгааныг баталж ярилцаагүй. Хэн/хэзээ нэмсэн, due date-ийн feature request яг юу байсан нь UNKNOWN.
- Энэ чатны AI өмнөх хувилбаруудад `PROJECT_HANDOVER.md` үүсгэж, хэрэглэгчийн нэмэлт inventory/TODO жагсаалтын дагуу дэлгэрүүлсэн; хамгийн сүүлийн өөрчлөлт нь шинэ source/test байдлыг handover-д тусгаж буй баримтжуулалт.
- README болон project specification алга/хоосон тул requirement ба design decision-ийн албан бүртгэл байхгүй. Git шалгалтаар `autumn67/` эцэг ажлын модонд untracked; энэ хавтасны commit history батлагдаагүй.
- Үлдсэн эрсдэл/ажлыг 5.1 болон 7-р хэсэгт санал байдлаар тэмдэглэв. Тэднийг эзэмшигчийн баталсан TODO гэж үзэхгүй.

## 7. Development Roadmap

Доорх дараалал бол **дараагийн AI-д өгөх санал**, эзэмшигчийн баталсан төлөвлөгөө биш. Бизнесийн зорилго, scheduler-ийн утгыг эхлээд эзэмшигчтэй тодруулах шаардлагатай.

### TODO жагсаалт — санал, батлагдаагүй

Доорх unchecked зүйлс нь кодыг шалгаснаар санал болгож буй дараагийн ажлууд; эзэмшигчийн баталсан backlog биш.

- [ ] Эзэмшигчээс гол хэрэглээний сценарийг баталгаажуулах.
- [ ] `Task Manager & Scheduler` дахь “scheduler” нь due-date/overdue feature-ийг хэлж байна уу, эсвэл автомат товлолт/reminder/recurrence бас шаардлагатай юу гэдгийг тодруулах.
- [ ] Project root-ийн `test_task_service.py` demo-г pytest discovery-ээс тусгаарлах эсвэл нэршил/байршлыг өөрчлөх шийдвэр гаргах. Энэ файл одоогийн локал DB-д INSERT/UPDATE/DELETE хийж болно.
- [ ] `updated_at` өөрчлөгдөх, `migrateDatabase()` хуучин schema-г шинэчлэх behavior-д тусгаар тест нэмэх эсэхийг шийдэх.
- [ ] CLI invalid integer ID, invalid date, missing task зэрэг алдааны UX болон хэрэглэгчид өгөх мессежийг баталгаажуулах.
- [ ] Date-only due date болон SQLite `date('now')`-ийн timezone/өдөр солигдох бодлогыг тодорхойлох.
- [ ] `README.md`-д setup, run, test, CLI команд болон өгөгдөл/backup анхааруулгыг бичих эсэхийг шийдэх.
- [ ] Гаднын dependency бодитоор нэмэгдэхгүй бол хоосон `requirements.txt`-г хэвээр үлдээх; dependency нэмбэл хувилбар/суулгах зааврыг бүртгэх.
- [ ] Хэрэглэгчийн баталсан нэмэлт feature байвал шаардлага, validation, schema migration, CLI interface, тестийг хамтад нь төлөвлөх.

**Одоогийн шат:** Optional due date, overdue flow, schema migration болон тусгаар тестийн суурь хэрэгжсэн CLI task manager. **Дараагийн ажил:** root demo-ийн pytest side effect-ийг аюулгүй болгох эсэхийг хэрэглэгчтэй баталгаажуулах, улмаар README болон migration/update timestamp тестийн хэрэгцээг шийдэх. Автомат scheduler шаардлагатай гэж одоогоор батлагдаагүй.

## 8. My Learning Context

- **Мэдэгдэж буй зорилго:** Одоогийн программын төслийг өөр AI системд шилжүүлж, үргэлжлүүлэн ажиллуулах.
- **Суралцах зорилго:** UNKNOWN. Тодорхой framework, Python чадвар, зорилтот сургалтын үр дүнгийн мэдээлэл байхгүй.
- **Программчлалын түвшин:** UNKNOWN; кодын агуулгаас хэрэглэгчийн чадварын түвшинг таамаглаж болохгүй.
- **Туслах арга барил:** Эзэмшигч дараагийн AI-д кодыг шууд бүхэлд нь бичиж өгөх бус, ойлгуулж бие даан хөгжихөд чиглүүлэхийг ил тод хүссэн. Өөрчлөлт бүрийг бага алхмаар тайлбарлаж, яагаад хийхийг тайлбарлан, эхлээд одоогийн архитектур/кодтой танилцуул. Шинэ технологийг хэрэглэхийн өмнө хэрэгцээ, давуу/сул талыг тайлбарла. Мэдээлэл дутвал `UNKNOWN` гэж тэмдэглэж, чухал шийдвэр дээр асуу.

## 9. Important Instructions for the Next AI

1. Өмнөх шийдвэр гэж баталгаагүй зүйлийг бүү зохио; энэ баримтад шийдвэрийн түүх байхгүй гэдгийг харгалз.
2. Өөрчлөлт санал болгохоосоо өмнө холбогдох одоогийн код, schema, тестийг унш.
3. Эзэмшигчийн хүсэлтээр бүх кодыг шууд өмнөөс нь бичихгүй; жижиг алхам, тайлбар, хамтран шийдэх арга барил хэрэглэ.
4. Кодын өөрчлөлт бүрийн зорилго, нөлөө, шалгах аргыг тайлбарла.
5. Шинэ dependency/framework хэрэглэх шаардлага гарвал яагаад шаардлагатайг эхлээд тайлбарла. `requirements.txt` одоогоор хоосон.
6. Deadline/overdue функциональ одоо кодод бий; харин автомат scheduler, reminder, recurrence зэрэг нэмэлт feature-г зөвшөөрөлгүй таамаглан нэмэхгүй.
7. Project root-ийн `test_task_service.py`-ийг ажиллуулах эсвэл pytest бүх repository дээр ажиллуулахад production/local SQLite DB өөрчлөгдөж болно. Өмнө нь `./.venv/bin/pytest -q tests/` нь 49 тест PASS байсан ба root demo script-ийг хамруулаагүй.
8. `data/taskmate.db` болон `data/taskmate_backup.db` нь локал өгөгдлийн файл; устгах, reset хийх, тестээр өөрчлөхөөс өмнө backup болон зөвшөөрлийг баталгаажуул.
9. Тодорхойгүй зүйлсийг `UNKNOWN` гэж тэмдэглэ, эсвэл чухал scope/behavior шийдвэрт хэрэглэгчээс асуу.
10. Тест ажиллуулахдаа тухайн тест production/local DB-д нөлөөлөх эсэхийг эхлээд шалга.

## 10. Final Handover Summary

TaskMate нь Python стандарт сан болон SQLite ашигласан локал CLI task manager. `main.py` schema-г initialize/migrate хийгээд CLI REPL-ийг эхлүүлдэг. Task CRUD, status update, optional due date, overdue listing нь `TaskService` → `TaskRepository` → SQLite урсгалаар хэрэгжинэ. `Task` model due date, remaining-day/overdue calculation, created/updated timestamp-ийг харуулдаг. `utils/scheduling_utils.py` minute-precision datetime conversion-той боловч task feature-д одоогоор холбогдоогүй.

`tests/` хүрээний тестийн одоогийн шалгалт **49 passed**. Харин project root-ийн `test_task_service.py` нь demo бөгөөд pytest discovery-д орвол бодит `data/taskmate.db`-г өөрчилж магадгүй. README болон requirements хоосон. Due date/overdue хэрэгжсэн; автомат scheduler, reminders болон recurrence шаардлага UNKNOWN. Шинэчилсэн код ямар нэг хэрэглэгчийн шийдвэрийг илэрхийлж байгаа эсэх, мөн яг хэзээ/хэн нэмсэн нь батлагдаагүй. Хэрэглэгчийн learning level, зорилтот хэрэглэгч, бүрэн бизнес шаардлага UNKNOWN.

**Үргэлжлүүлэхдээ:** өгөгдлийн DB/backup-ийг хамгаал; эхлээд scheduler-ийн хүлээгдэж буй утгыг хэрэглэгчээс тодруул; root demo-г бүх-suite pytest-ээс тусгаарлах шийдвэр гарга. Одоогийн давхаргат архитектурыг хадгалж, жижиг, тайлбартай өөрчлөлт хий. Хэрэглэгчийн сонголтгүйгээр scope, технологи, архитектурыг бүү өөрчил.
