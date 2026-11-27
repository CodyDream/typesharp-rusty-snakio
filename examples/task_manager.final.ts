/**
 * Task Manager Example
 * A small, self-contained Python program demonstrating classes, methods,
 * functions, type hints, and clean code structure without external libraries.
 */
/** Represents a single to-do item. */
class Task {
    title: string;
    priority: number;
    completed: any;
    constructor(title: string, priority: number = 1) {
        this.title = title;
        this.priority = priority;
        this.completed = false;
    }
    mark_done(): void {
        this.completed = true;
    }
    toString(): string {
        let status = (this.completed) ? ("[x]") : ("[ ]");
        return `${status} ${this.title} (Priority: ${this.priority})`;
    }
}

/** Manages a collection of Task objects. */
class TaskManager {
    owner: string;
    tasks: any;
    constructor(owner: string) {
        this.owner = owner;
        this.tasks = new Array();
    }
    add_task(title: string, priority: number = 1): Task {
        let new_task = new Task(title, priority);
        this.tasks.push(new_task);
        return new_task;
    }
    get_pending_tasks(): Task[] {
        return this.tasks.filter(task => !task.completed).map(task => task);
    }
    summary(): string {
        let total = (this.tasks).length;
        let done = this.tasks.filter(task => task.completed).map(task => 1).reduce((a, b) => a + b, 0);
        return `${this.owner}'s Tasks: ${done}/${total} completed.`;
    }
}

// --- Helper Functions ---
/** Sorts a list of tasks from highest priority (1) to lowest. */
function sort_by_priority(tasks: Task[]): Task[] {
    return tasks.sort((a, b) => a.priority - b.priority);
}

/** Prints a formatted list of tasks under a given heading. */
function print_task_list(heading: string, tasks: Task[]): void {
    console.log(`\n--- ${heading} ---`);
    if (!tasks) {
        console.log("No tasks found.");
        return;
    }
    for (const task of tasks) {
        console.log(`  ${task}`);
    }
}

/** Main entry point to demonstrate the TaskManager. */
function main(): void {
    // Initialize the manager
    let manager = new TaskManager("Alex" /* owner */);
    // Add a few sample tasks
    let t1 = manager.add_task("Buy groceries", 2 /* priority */);
    manager.add_task("Pay electricity bill", 1 /* priority */);
    manager.add_task("Water the plants", 3 /* priority */);
    // Complete one task
    t1.mark_done();
    // Display status and sorted pending tasks
    console.log(manager.summary());
    let pending = manager.get_pending_tasks();
    let sorted_pending = sort_by_priority(pending);
    print_task_list("Pending Tasks (By Priority)", sorted_pending);
}

main();
