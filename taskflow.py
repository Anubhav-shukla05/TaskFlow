import sqlite3
DB_NAME = "taskflow.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_database():
    conn = get_connection()
    cursor = conn.cursor()
    # Create table 
    query = """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        priority TEXT CHECK(priority IN ('Low', 'Medium', 'High')) NOT NULL,
        status TEXT CHECK(status IN ('Pending', 'Completed')) NOT NULL DEFAULT 'Pending'
    );
    """
    cursor.execute(query)
    conn.commit()
    conn.close()

def display_tasks(tasks):
    if not tasks:
        print("\n--> No tasks found.")
        return

    print("\n" + "=" * 80)
    print(
        f"{'ID':<5} | {'Title':<20} | {'Priority':<10} | {'Status':<10} | {'Description'}"
    )
    print("=" * 80)
    for task in tasks:
        task_id, title, desc, priority, status = task
        desc_text = desc if desc else "-"
        print(
            f"{task_id:<5} | {title:<20} | {priority:<10} | {status:<10} | {desc_text}"
        )
    print("=" * 80)

def add_task():
    print("\n--- ADD NEW TASK ---")
    title = input("Enter Task Title: ").strip()
    if not title:
        print("Title cannot be empty!")
        return

    description = input("Enter Description (optional): ").strip()

    print("Priority Options: 1. Low  2. Medium  3. High")
    p_choice = input("Select Priority (1/2/3): ").strip()

    priority_map = {"1": "Low", "2": "Medium", "3": "High"}
    priority = priority_map.get(p_choice, "Medium")

    conn = get_connection()
    cursor = conn.cursor()

    query = "INSERT INTO tasks (title, description, priority, status) VALUES (?, ?, ?, ?)"
    cursor.execute(query, (title, description, priority, "Pending"))

    conn.commit()
    conn.close()
    print("Task added successfully!")

def view_tasks():
    """Retrieves and displays all tasks from the database."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title, description, priority, status FROM tasks"
    )
    tasks = cursor.fetchall()
    conn.close()

    display_tasks(tasks)

def update_task():
    view_tasks()
    print("\n--- UPDATE TASK ---")
    try:
        task_id = int(input("Enter Task ID to update: "))
    except ValueError:
        print("Invalid ID format. Please enter a number.")
        return
    conn = get_connection()
    cursor = conn.cursor()

    # Check if task exists
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()

    if not task:
        print(f"No task found with ID {task_id}.")
        conn.close()
        return

    new_title = (
        input(f"Enter New Title (leave blank to keep '{task[1]}'): ").strip()
        or task[1]
    )
    new_desc = (
        input(f"Enter New Description (leave blank to keep existing): ").strip()
        or task[2]
    )

    print("Priority Options: 1. Low  2. Medium  3. High")
    p_choice = input(
        f"Select Priority (leave blank to keep '{task[3]}'): "
    ).strip()

    priority_map = {"1": "Low", "2": "Medium", "3": "High"}
    new_priority = priority_map.get(p_choice, task[3])

    query = "UPDATE tasks SET title = ?, description = ?, priority = ? WHERE id = ?"
    cursor.execute(query, (new_title, new_desc, new_priority, task_id))

    conn.commit()
    conn.close()
    print("Task updated successfully!")


def complete_task():
    """Marks a task status as Completed."""
    view_tasks()
    print("\n--- MARK TASK AS COMPLETED ---")
    try:
        task_id = int(input("Enter Task ID to mark as completed: "))
    except ValueError:
        print("Invalid ID format.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tasks SET status = 'Completed' WHERE id = ?", (task_id,)
    )

    if cursor.rowcount > 0:
        print(f"Task ID {task_id} marked as Completed!")
    else:
        print("Task ID not found.")

    conn.commit()
    conn.close()


def delete_task():
    
    view_tasks()
    print("\n--- DELETE TASK ---")
    try:
        task_id = int(input("Enter Task ID to delete: "))
    except ValueError:
        print("Invalid ID format.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    if cursor.rowcount > 0:
        print(f"Task ID {task_id} deleted successfully!")
    else:
        print("Task ID not found.")

    conn.commit()
    conn.close()


def search_tasks():
    keyword = input("\nEnter title keyword to search: ").strip()
    if not keyword:
        print("Search keyword cannot be empty.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT id, title, description, priority, status FROM tasks WHERE title LIKE ?"
    cursor.execute(query, (f"%{keyword}%",))
    results = cursor.fetchall()
    conn.close()

    display_tasks(results)


def filter_tasks():
    print("\n--- FILTER TASKS ---")
    print("1. Filter by Priority")
    print("2. Filter by Status")
    choice = input("Enter choice (1/2): ").strip()

    conn = get_connection()
    cursor = conn.cursor()

    if choice == "1":
        print("Select Priority: 1. Low  2. Medium  3. High")
        p_choice = input("Choice: ").strip()
        priority_map = {"1": "Low", "2": "Medium", "3": "High"}
        target_priority = priority_map.get(p_choice)

        if target_priority:
            cursor.execute(
                "SELECT id, title, description, priority, status FROM tasks WHERE priority = ?",
                (target_priority,),
            )
            results = cursor.fetchall()
            display_tasks(results)
        else:
            print("Invalid option selected.")

    elif choice == "2":
        print("Select Status: 1. Pending  2. Completed")
        s_choice = input("Choice: ").strip()
        status_map = {"1": "Pending", "2": "Completed"}
        target_status = status_map.get(s_choice)

        if target_status:
            cursor.execute(
                "SELECT id, title, description, priority, status FROM tasks WHERE status = ?",
                (target_status,),
            )
            results = cursor.fetchall()
            display_tasks(results)
        else:
            print("Invalid option selected.")

    else:
        print("Invalid choice.")

    conn.close()


def main():
    create_database()
    while True:
        print("\n" + "=" * 35)
        print("   TASKFLOW - TASK MANAGER")
        print("=" * 35)
        print("1. Add Task")
        print("2. View All Tasks")
        print("3. Update Task")
        print("4. Mark Task as Completed")
        print("5. Delete Task")
        print("6. Search Tasks by Title")
        print("7. Filter Tasks")
        print("8. Exit")

        choice = input("\nEnter choice (1-8): ").strip()

        if choice == "1":
            add_task()
        elif choice == "2":
            view_tasks()
        elif choice == "3":
            update_task()
        elif choice == "4":
            complete_task()
        elif choice == "5":
            delete_task()
        elif choice == "6":
            search_tasks()
        elif choice == "7":
            filter_tasks()
        elif choice == "8":
            print("\nThank you for using TaskFlow! Goodbye.")
            break
        else:
            print("Invalid choice! Please select between 1 and 8.")

if __name__ == "__main__":
    main()