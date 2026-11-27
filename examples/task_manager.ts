/**
 * Task Manager Example
 * A small, self-contained Python program demonstrating classes, methods,
 * functions, type hints, and clean code structure without external libraries.
 */
/** Represents a single to-do item. */
class Task {
    __init__(self, title: string, priority: number): void {
        self.title = title;
        self.priority = priority;
        self.completed = false;
    }
    mark_done(self): void {
        self.completed = true;
    }
    __str__(self): string {
        let status = '[x]' if self.completed else '[ ]';
        return f'{status} {self.title} (Priority: {self.priority})';
    }
}

/** Manages a collection of Task objects. */
class TaskManager {
    __init__(self, owner: string): void {
        self.owner = owner;
        self.tasks = new Array();
    }
    add_task(self, title: string, priority: number): Task {
        let new_task = Task(title, priority);
        self.tasks.append(new_task);
        return new_task;
    }
    get_pending_tasks(self): Task[] {
        return [task for task in self.tasks if not task.completed];
    }
    summary(self): string {
        let total = len(self.tasks);
        let done = sum((1 for task in self.tasks if task.completed));
        return f"{self.owner}'s Tasks: {done}/{total} completed.";
    }
}

// --- Helper Functions ---
/** Sorts a list of tasks from highest priority (1) to lowest. */
function sort_by_priority(tasks: Task[]): Task[] {
    return sorted(tasks, key=lambda task: task.priority);
}

/** Prints a formatted list of tasks under a given heading. */
function print_task_list(heading: string, tasks: Task[]): void {
    console.log(f'\n--- {heading} ---');
    if (!tasks) {
        console.log("No tasks found.");
        return;
    }
    for (const task of tasks) {
        console.log(f'  {task}');
    }
}

/** Main entry point to demonstrate the TaskManager. */
function main(): void {
    // Initialize the manager
    let manager = TaskManager(owner='Alex');
    // Add a few sample tasks
    let t1 = manager.add_task("Buy groceries", priority=2);
    manager.add_task("Pay electricity bill", priority=1);
    manager.add_task("Water the plants", priority=3);
    // Complete one task
    t1.mark_done();
    // Display status and sorted pending tasks
    console.log(manager.summary());
    let pending = manager.get_pending_tasks();
    let sorted_pending = sort_by_priority(pending);
    print_task_list("Pending Tasks (By Priority)", sorted_pending);
}

if (__name__ == "__main__") {
    main();
}
