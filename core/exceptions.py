class TaskMateError(Exception):
    pass


class TaskNotFoundError(TaskMateError):
    pass


class TaskValidationError(TaskMateError):
    pass