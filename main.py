import tkinter as tk
from tkinter import messagebox
import sqlite3


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced SQL Task Manager")
        self.root.geometry("400x550")

        # 1. Database Setup
        self.conn = sqlite3.connect("tasks_v2.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_text TEXT NOT NULL,
                status TEXT DEFAULT 'Pending'
            )
        """)
        self.conn.commit()

        # --- UI Elements ---

        # Add Section
        tk.Label(root, text="Add New Task:", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        self.task_entry = tk.Entry(root, font=("Arial", 12), width=30)
        self.task_entry.pack(pady=5)
        tk.Button(root, text="Add Task", command=self.add_task, bg="#4CAF50", fg="white").pack(pady=5)

        # Search Section (The New Part!)
        tk.Label(root, text="Search Tasks:", font=("Arial", 10, "bold")).pack(pady=(20, 0))
        self.search_entry = tk.Entry(root, font=("Arial", 12), width=30)
        self.search_entry.pack(pady=5)
        # Bind the 'KeyRelease' event to the search function
        self.search_entry.bind("<KeyRelease>", lambda event: self.load_tasks())

        # Listbox
        self.tasks_listbox = tk.Listbox(root, font=("Arial", 12), width=40, height=10)
        self.tasks_listbox.pack(pady=10, padx=10)

        # Action Buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Complete", command=self.mark_complete, bg="#2196F3", fg="white", width=12).pack(
            side="left", padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_task, bg="#f44336", fg="white", width=12).pack(
            side="left", padx=5)

        self.load_tasks()

    def add_task(self):
        task = self.task_entry.get()
        if task.strip():
            self.cursor.execute("INSERT INTO tasks (task_text) VALUES (?)", (task,))
            self.conn.commit()
            self.task_entry.delete(0, tk.END)
            self.load_tasks()
        else:
            messagebox.showwarning("Warning", "Task cannot be empty.")

    def load_tasks(self):
        """Loads tasks, with optional filtering from the search bar."""
        self.tasks_listbox.delete(0, tk.END)

        search_term = self.search_entry.get()

        # SQL LIKE uses % as a wildcard (e.g., '%apple%' finds any text containing 'apple')
        query = "SELECT * FROM tasks WHERE task_text LIKE ?"
        self.cursor.execute(query, (f'%{search_term}%',))

        for row in self.cursor.fetchall():
            status_icon = "✅" if row[2] == "Completed" else "⭕"
            self.tasks_listbox.insert(tk.END, f"{status_icon} {row[1]}")

    def delete_task(self):
        try:
            index = self.tasks_listbox.curselection()[0]
            selected_text = self.tasks_listbox.get(index)
            task_name = selected_text[2:]  # Remove the icon and space

            self.cursor.execute("DELETE FROM tasks WHERE task_text = ?", (task_name,))
            self.conn.commit()
            self.load_tasks()
        except IndexError:
            messagebox.showwarning("Warning", "Select a task first.")

    def mark_complete(self):
        try:
            index = self.tasks_listbox.curselection()[0]
            selected_text = self.tasks_listbox.get(index)
            task_name = selected_text[2:]

            self.cursor.execute("UPDATE tasks SET status = 'Completed' WHERE task_text = ?", (task_name,))
            self.conn.commit()
            self.load_tasks()
        except IndexError:
            messagebox.showwarning("Warning", "Select a task first.")


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()