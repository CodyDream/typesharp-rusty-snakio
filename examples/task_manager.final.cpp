/// Task Manager Example
/// A small, self-contained Python program demonstrating classes, methods,
/// functions, type hints, and clean code structure without external libraries.

#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
#include <iostream>

/// Represents a single to-do item.
class Task {
    public:
        std::string title;
        int priority;
        bool completed;
        Task(std::string title, int priority = 1) {
            this->title = title;
            this->priority = priority;
            this->completed = false;
        }
        /// Marks the task as completed.
        void mark_done() {
            this->completed = true;
        }
        /// Returns a formatted string representation of the task.
        std::string to_string() const {
            auto status = (this->completed) ? ("[x]") : ("[ ]");
            return std::string(status) + std::string(" ") + std::string(this->title) + std::string(" (Priority: ") + std::to_string(this->priority) + std::string(")");
        }
};

/// Manages a collection of Task objects.
class TaskManager {
    public:
        std::string owner;
        std::vector<Task> tasks;
        TaskManager(std::string owner) {
            this->owner = owner;
            this->tasks = std::vector<Task>{};
        }
        /// Creates a new task and adds it to the list.
        Task add_task(std::string title, int priority = 1) {
            auto new_task = Task(title, priority);
            this->tasks.push_back(new_task);
            return new_task;
        }
        /// Returns a list of tasks that are not yet completed.
        std::vector<Task> get_pending_tasks() {
            return ([](auto&& __range) {
                std::vector<Task> __result;
                for (auto task : __range) {
                    if (!task.completed) {
                        __result.push_back(task);
                    }
                }
                return __result;
            })(this->tasks);
        }
        /// Generates a quick text summary of task progress.
        std::string summary() {
            auto total = (this->tasks).size();
            auto done = ([](auto&& __range) {
                int __total = 0;
                for (auto task : __range) {
                    if (task.completed) {
                        __total += 1;
                    }
                }
                return __total;
            })(this->tasks);
            return std::string(this->owner) + std::string("'s Tasks: ") + std::to_string(done) + std::string("/") + std::to_string(total) + std::string(" completed.");
        }
};

// --- Helper Functions ---
/// Sorts a list of tasks from highest priority (1) to lowest.
std::vector<Task> sort_by_priority(std::vector<Task> tasks) {
    return ([](std::vector<Task> __source) {
        std::vector<Task> result = __source;
        std::sort(result.begin(), result.end(), [](const Task& __a, const Task& __b) { return __a.priority < __b.priority; });
        return result;
    })(tasks);
}

/// Prints a formatted list of tasks under a given heading.
void print_task_list(std::string heading, std::vector<Task> tasks) {
    std::cout << std::string("\n--- ") + std::string(heading) + std::string(" ---") << std::endl;
    if ((tasks).empty()) {
        std::cout << "No tasks found." << std::endl;
        return;
    }
    for (auto task : tasks) {
        std::cout << std::string("  ") + task.to_string() << std::endl;
    }
}

/// Main entry point to demonstrate the TaskManager.
int main() {
    // Initialize the manager
    auto manager = TaskManager("Alex");
    // Add a few sample tasks
    auto t1 = manager.add_task("Buy groceries", 2);
    manager.add_task("Pay electricity bill", 1);
    manager.add_task("Water the plants", 3);
    // Complete one task
    t1.mark_done();
    // Display status and sorted pending tasks
    std::cout << manager.summary() << std::endl;
    auto pending = manager.get_pending_tasks();
    auto sorted_pending = sort_by_priority(pending);
    print_task_list("Pending Tasks (By Priority)", sorted_pending);
    return 0;
}
