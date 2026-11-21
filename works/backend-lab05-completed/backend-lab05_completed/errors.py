"""What can go wrong, in the words of the task list: TaskNotFound."""


class TaskNotFound(Exception):
    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Task {task_id} not found")
