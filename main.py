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