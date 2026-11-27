/// Task Manager Example
A small, self-contained Python program demonstrating classes, methods,
functions, type hints, and clean code structure without external libraries.

#include <string>
#include <iostream>

/// Represents a single to-do item.
class Task {
    private:
        void __init__(auto self, std::string title, int priority) {
            self.title = title;
            self.priority = priority;
            self.completed = false;
        }
        /// Marks the task as completed.
        void mark_done(auto self) {
            self.completed = true;
        }
        /// Returns a formatted string representation of the task.
        std::string __str__(auto self) {
            auto status = '[x]' if self.completed else '[ ]';
            return f'{status} {self.title} (Priority: {self.priority})';
        }
};

/// Manages a collection of Task objects.
class TaskManager {
    private:
        void __init__(auto self, std::string owner) {
            self.owner = owner;
            self.tasks = std::vector();
        }
        /// Creates a new task and adds it to the list.
        Task add_task(auto self, std::string title, int priority) {
            auto new_task = Task(title, priority);
            self.tasks.append(new_task);
            return new_task;
        }
        /// Returns a list of tasks that are not yet completed.
        list[Task] get_pending_tasks(auto self) {
            return [task for task in self.tasks if not task.completed];
        }
        /// Generates a quick text summary of task progress.
        std::string summary(auto self) {
            auto total = len(self.tasks);
            auto done = sum((1 for task in self.tasks if task.completed));
            return f"{self.owner}'s Tasks: {done}/{total} completed.";
        }
};

// --- Helper Functions ---
/// Sorts a list of tasks from highest priority (1) to lowest.
list[Task] sort_by_priority(list[Task] tasks) {
    return sorted(tasks, key=lambda task: task.priority);
}

/// Prints a formatted list of tasks under a given heading.
void print_task_list(std::string heading, list[Task] tasks) {
    std::cout << f'\n--- {heading} ---' << std::endl;
    if (!tasks) {
        std::cout << "No tasks found." << std::endl;
        return;
    }
    for (auto task : tasks) {
        std::cout << f'  {task}' << std::endl;
    }
}

/// Main entry point to demonstrate the TaskManager.
void main() {
    // Initialize the manager
    auto manager = TaskManager(owner='Alex');
    // Add a few sample tasks
    auto t1 = manager.add_task("Buy groceries", priority=2);
    manager.add_task("Pay electricity bill", priority=1);
    manager.add_task("Water the plants", priority=3);
    // Complete one task
    t1.mark_done();
    // Display status and sorted pending tasks
    std::cout << manager.summary() << std::endl;
    auto pending = manager.get_pending_tasks();
    auto sorted_pending = sort_by_priority(pending);
    print_task_list("Pending Tasks (By Priority)", sorted_pending);
}

void __main__() {
    if (__name__ == "__main__") {
        main();
    }
}
