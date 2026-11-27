/// Task Manager Example
/// A small, self-contained Python program demonstrating classes, methods,
/// functions, type hints, and clean code structure without external libraries.
using System;

/// Represents a single to-do item.
public class Task
{
    public void __init__(object self, string title, int priority)
    {
        self.title = title;
        self.priority = priority;
        self.completed = false;
    }
    /// Marks the task as completed.
    public void mark_done(object self)
    {
        self.completed = true;
    }
    /// Returns a formatted string representation of the task.
    public string __str__(object self)
    {
        var status = '[x]' if self.completed else '[ ]';
        return f'{status} {self.title} (Priority: {self.priority})';
    }
}

/// Manages a collection of Task objects.
public class TaskManager
{
    public void __init__(object self, string owner)
    {
        self.owner = owner;
        self.tasks = new List<object>();
    }
    /// Creates a new task and adds it to the list.
    public Task add_task(object self, string title, int priority)
    {
        var new_task = Task(title, priority);
        self.tasks.append(new_task);
        return new_task;
    }
    /// Returns a list of tasks that are not yet completed.
    public list[Task] get_pending_tasks(object self)
    {
        return [task for task in self.tasks if not task.completed];
    }
    /// Generates a quick text summary of task progress.
    public string summary(object self)
    {
        var total = len(self.tasks);
        var done = sum((1 for task in self.tasks if task.completed));
        return f"{self.owner}'s Tasks: {done}/{total} completed.";
    }
}

public class Program
{
    // --- Helper Functions ---
    /// Sorts a list of tasks from highest priority (1) to lowest.
    public static list[Task] sort_by_priority(list[Task] tasks)
    {
        return sorted(tasks, key=lambda task: task.priority);
    }

    /// Prints a formatted list of tasks under a given heading.
    public static void print_task_list(string heading, list[Task] tasks)
    {
        Console.WriteLine(f'\n--- {heading} ---');
        if (!tasks)
        {
            Console.WriteLine("No tasks found.");
            return;
        }
        foreach (var task in tasks)
        {
            Console.WriteLine(f'  {task}');
        }
    }

    /// Main entry point to demonstrate the TaskManager.
    public static void main()
    {
        // Initialize the manager
        var manager = TaskManager(owner='Alex');
        // Add a few sample tasks
        var t1 = manager.add_task("Buy groceries", priority=2);
        manager.add_task("Pay electricity bill", priority=1);
        manager.add_task("Water the plants", priority=3);
        // Complete one task
        t1.mark_done();
        // Display status and sorted pending tasks
        Console.WriteLine(manager.summary());
        var pending = manager.get_pending_tasks();
        var sorted_pending = sort_by_priority(pending);
        print_task_list("Pending Tasks (By Priority)", sorted_pending);
    }

    public static void __main__()
    {
        if (__name__ == "__main__")
        {
            main();
        }
    }
}
