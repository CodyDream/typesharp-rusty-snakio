/// Task Manager Example
/// A small, self-contained Python program demonstrating classes, methods,
/// functions, type hints, and clean code structure without external libraries.

/// Represents a single to-do item.
#[derive(Clone, Debug)]
pub struct Task {
    pub title: String,
    pub priority: i32,
    pub completed: bool,
}

impl Task {
    pub fn new(title: String, priority: i32 /* default: 1 */) -> Self {
        Self { title, priority, completed: false }
    }
    /// Marks the task as completed.
    pub fn mark_done(&mut self) {
        self.completed = true;
    }
}

/// Returns a formatted string representation of the task.
impl std::fmt::Display for Task {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let mut status = if self.completed { "[x]" } else { "[ ]" };
        write!(f, "{}", format!("{} {} (Priority: {})", status, self.title, self.priority));
    }
}

/// Manages a collection of Task objects.
#[derive(Clone, Debug)]
pub struct TaskManager {
    pub owner: String,
    pub tasks: Vec<Task>,
}

impl TaskManager {
    pub fn new(owner: String) -> Self {
        Self { owner, tasks: Vec::new() }
    }
    /// Creates a new task and adds it to the list.
    pub fn add_task(&mut self, title: String, priority: i32 /* default: 1 */) -> Task {
        let mut new_task = Task::new(title, priority);
        self.tasks.push(new_task);
        return new_task;
    }
    /// Returns a list of tasks that are not yet completed.
    pub fn get_pending_tasks(&self) -> Vec<Task> {
        return self.tasks.iter().filter(|task| !task.completed).map(|task| task).cloned().collect::<Vec<_>>();
    }
    /// Generates a quick text summary of task progress.
    pub fn summary(&self) -> String {
        let mut total = self.tasks.len();
        let mut done = self.tasks.iter().filter(|task| task.completed).map(|task| 1).sum::<i32>();
        return format!("{}'s Tasks: {}/{} completed.", self.owner, done, total);
    }
}

// --- Helper Functions ---
/// Sorts a list of tasks from highest priority (1) to lowest.
pub fn sort_by_priority(tasks: Vec<Task>) -> Vec<Task> {
    return { let mut sorted_items = tasks.clone(); sorted_items.sort_by_key(|task| task.priority); sorted_items };
}

/// Prints a formatted list of tasks under a given heading.
pub fn print_task_list(heading: String, tasks: Vec<Task>) {
    println!("\n--- {} ---", heading);
    if tasks.is_empty() {
        println!("No tasks found.");
        return;
    }
    for task in tasks {
        println!("  {}", task);
    }
}

/// Main entry point to demonstrate the TaskManager.
pub fn main() {
    // Initialize the manager
    let mut manager = TaskManager::new(/* owner */ "Alex");
    // Add a few sample tasks
    let mut t1 = manager.add_task("Buy groceries", /* priority */ 2);
    manager.add_task("Pay electricity bill", /* priority */ 1);
    manager.add_task("Water the plants", /* priority */ 3);
    // Complete one task
    t1.mark_done();
    // Display status and sorted pending tasks
    println!("{}", manager.summary());
    let mut pending = manager.get_pending_tasks();
    let mut sorted_pending = sort_by_priority(pending);
    print_task_list("Pending Tasks (By Priority)", sorted_pending);
}
