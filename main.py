import logging
from pathlib import Path

from core.cli import startCLI
from database.connection import initializeDatabase
from repositories.task_repository import TaskRepository
from scheduler.task_scheduler import TaskScheduler


def main():
    logs_directory = Path(__file__).resolve().parent / "logs"
    logs_directory.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(
                logs_directory / "taskmate.log",
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )

    initializeDatabase()

    print("=" * 40)
    print("          TaskMate CLI")
    print("     Task Manager & Scheduler")
    print("=" * 40)

    repository = TaskRepository()

    scheduler = TaskScheduler(
        repository=repository,
        interval=30
    )

    scheduler.start()

    try:
        startCLI(scheduler)

    finally:
        scheduler.stop()


if __name__ == "__main__":
    main()