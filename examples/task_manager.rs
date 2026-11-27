/// Task Manager Example
/// A small, self-contained Python program demonstrating classes, methods,
/// functions, type hints, and clean code structure without external libraries.

/// Represents a single to-do item.
pub struct Task {
}

impl Task {
    pub fn __init__(title: String, priority: i32) -> () {
        self_.title = title;
        self_.priority = priority;
        self_.completed = false;
    }
    /// Marks the task as completed.
    pub fn mark_done() -> () {
        self_.completed = true;
    }
    /// Returns a formatted string representation of the task.
    pub fn __str__() -> String {
        let mut status = '[x]' if self.completed else '[ ]';
        return f'{status} {self.title} (Priority: {self.priority})';
    }
}

/// Manages a collection of Task objects.
pub struct TaskManager {
}

impl TaskManager {
    pub fn __init__(owner: String) -> () {
        self_.owner = owner;
        self_.tasks = list();
    }
    /// Creates a new task and adds it to the list.
    pub fn add_task(title: String, priority: i32) -> Task {
        let mut new_task = Task(title, priority);
        self_.tasks.append(new_task);
        return new_task;
    }
    /// Returns a list of tasks that are not yet completed.
    pub fn get_pending_tasks() -> list[Task] {
        return [task for task in self.tasks if not task.completed];
    }
    /// Generates a quick text summary of task progress.
    pub fn summary() -> String {
        let mut total = len(self_.tasks);
        let mut done = sum((1 for task in self.tasks if task.completed));
        return f"{self.owner}'s Tasks: {done}/{total} completed.";
    }
}

// --- Helper Functions ---
/// Sorts a list of tasks from highest priority (1) to lowest.
pub fn sort_by_priority(tasks: list[Task]) -> list[Task] {
    return sorted(tasks, key=lambda task: task.priority);
}

/// Prints a formatted list of tasks under a given heading.
pub fn print_task_list(heading: String, tasks: list[Task]) -> () {
    println!("{}", f'\n--- {heading} ---');
    if !tasks {
        println!("No tasks found.");
        return;
    }
    for task in tasks {
        println!("{}", f'  {task}');
    }
}

/// Main entry point to demonstrate the TaskManager.
pub fn main() -> () {
    // Initialize the manager
    let mut manager = TaskManager(owner='Alex');
    // Add a few sample tasks
    let mut t1 = manager.add_task("Buy groceries", priority=2);
    manager.add_task("Pay electricity bill", priority=1);
    manager.add_task("Water the plants", priority=3);
    // Complete one task
    t1.mark_done();
    // Display status and sorted pending tasks
    println!("{}", manager.summary());
    let mut pending = manager.get_pending_tasks();
    let mut sorted_pending = sort_by_priority(pending);
    print_task_list("Pending Tasks (By Priority)", sorted_pending);
}

pub fn __main__() {
    if (__name__ == "__main__") {
        main();
    }
}
