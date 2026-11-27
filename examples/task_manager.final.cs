/// Task Manager Example
/// A small, self-contained Python program demonstrating classes, methods,
/// functions, type hints, and clean code structure without external libraries.
using System;
using System.Linq;
using System.Collections.Generic;

/// Represents a single to-do item.
public class Task
{
    public string title;
    public int priority;
    public bool completed;

    public Task(string title, int priority = 1)
    {
        this.title = title;
        this.priority = priority;
        this.completed = false;
    }

    /// Marks the task as completed.
    public void mark_done()
    {
        this.completed = true;
    }

    /// Returns a formatted string representation of the task.
    public override string ToString()
    {
        var status = (this.completed) ? ("[x]") : ("[ ]");
        return $"{status} {this.title} (Priority: {this.priority})";
    }
}

/// Manages a collection of Task objects.
public class TaskManager
{
    public string owner;
    public List<Task> tasks;

    public TaskManager(string owner)
    {
        this.owner = owner;
        this.tasks = new List<Task>();
    }

    /// Creates a new task and adds it to the list.
    public Task add_task(string title, int priority = 1)
    {
        var new_task = new Task(title, priority);
        this.tasks.Add(new_task);
        return new_task;
    }

    /// Returns a list of tasks that are not yet completed.
    public List<Task> get_pending_tasks()
    {
        return this.tasks.Where(task => !task.completed).Select(task => task).ToList();
    }

    /// Generates a quick text summary of task progress.
    public string summary()
    {
        var total = this.tasks.Count;
        var done = this.tasks.Where(task => task.completed).Select(task => 1).Sum();
        return $"{this.owner}'s Tasks: {done}/{total} completed.";
    }
}

public class Program
{
    // --- Helper Functions ---
    /// Sorts a list of tasks from highest priority (1) to lowest.
    public static List<Task> sort_by_priority(List<Task> tasks)
    {
        return tasks.OrderBy(task => task.priority).ToList();
    }

    /// Prints a formatted list of tasks under a given heading.
    public static void print_task_list(string heading, List<Task> tasks)
    {
        Console.WriteLine($"\n--- {heading} ---");
        if (tasks.Count == 0)
        {
            Console.WriteLine("No tasks found.");
            return;
        }
        foreach (var task in tasks)
        {
            Console.WriteLine($"  {task}");
        }
    }

    /// Main entry point to demonstrate the TaskManager.
    public static void Main()
    {
        // Initialize the manager
        var manager = new TaskManager(owner: "Alex");
        // Add a few sample tasks
        var t1 = manager.add_task("Buy groceries", priority: 2);
        manager.add_task("Pay electricity bill", priority: 1);
        manager.add_task("Water the plants", priority: 3);
        // Complete one task
        t1.mark_done();
        // Display status and sorted pending tasks
        Console.WriteLine(manager.summary());
        var pending = manager.get_pending_tasks();
        var sorted_pending = sort_by_priority(pending);
        print_task_list("Pending Tasks (By Priority)", sorted_pending);
    }
}
