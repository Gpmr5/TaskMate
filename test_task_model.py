from models.task import Task


if __name__ == "__main__":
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