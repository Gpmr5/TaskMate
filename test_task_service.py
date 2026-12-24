from services.task_service import TaskService


if __name__ == "__main__":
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