# Task Manager Example
# A small, self-contained Python program demonstrating classes, methods,
# functions, type hints, and clean code structure without external libraries.
from typing import Any

# Represents a single to-do item.
class Task:
    def __init__(self, title: str, priority: int = 1) -> None:
        self.title = title
        self.priority = priority
        self.completed = False
    def mark_done(self) -> None:
        self.completed = True
    def __str__(self) -> str:
        status = ("[x]") if (self.completed) else ("[ ]")
        return f"{status} {self.title} (Priority: {self.priority})"

# Manages a collection of Task objects.
class TaskManager:
    def __init__(self, owner: str) -> None:
        self.owner = owner
        self.tasks = list[Any]()
    def add_task(self, title: str, priority: int = 1) -> Task:
        new_task = Task(title, priority)
        self.tasks.append(new_task)
        return new_task
    def get_pending_tasks(self) -> list[Task]:
        return [task for task in self.tasks if not task.completed]
    def summary(self) -> str:
        total = len(self.tasks)
        done = sum((1 for task in self.tasks if task.completed))
        return f"{self.owner}'s Tasks: {done}/{total} completed."

# --- Helper Functions ---
# Sorts a list of tasks from highest priority (1) to lowest.
def sort_by_priority(tasks: list[Task]) -> list[Task]:
    return sorted(tasks, key = lambda task: task.priority)

# Prints a formatted list of tasks under a given heading.
def print_task_list(heading: str, tasks: list[Task]) -> None:
    print(f"\n--- {heading} ---")
    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(f"  {task}")

# Main entry point to demonstrate the TaskManager.
def main() -> None:
    # Initialize the manager
    manager = TaskManager(owner = "Alex")
    # Add a few sample tasks
    t1 = manager.add_task("Buy groceries", priority = 2)
    manager.add_task("Pay electricity bill", priority = 1)
    manager.add_task("Water the plants", priority = 3)
    # Complete one task
    t1.mark_done()
    # Display status and sorted pending tasks
    print(manager.summary())
    pending = manager.get_pending_tasks()
    sorted_pending = sort_by_priority(pending)
    print_task_list("Pending Tasks (By Priority)", sorted_pending)

if __name__ == "__main__":
    main()
