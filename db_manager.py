"""Multi-Database Management System using Python and SQLite.

Manages two separate databases (students.db and library.db) from one
manager class, and runs a query across both using ATTACH DATABASE.
"""
import sqlite3


class MultiDBManager:
    def __init__(self):
        self.connections = {}

    def connect(self, name, path):
        self.connections[name] = sqlite3.connect(path)
        print(f"Connected to '{name}' ({path})")

    def execute(self, name, sql, params=()):
        conn = self.connections[name]
        cur = conn.execute(sql, params)
        conn.commit()
        return cur

    def query(self, name, sql, params=()):
        return self.connections[name].execute(sql, params).fetchall()

    def cross_query(self, main, other, other_path, sql):
        """Query across two databases by attaching the second one."""
        conn = self.connections[main]
        conn.execute(f"ATTACH DATABASE ? AS {other}", (other_path,))
        rows = conn.execute(sql).fetchall()
        conn.execute(f"DETACH DATABASE {other}")
        return rows

    def close_all(self):
        for conn in self.connections.values():
            conn.close()
        print("All connections closed.")


if __name__ == "__main__":
    mgr = MultiDBManager()
    mgr.connect("students", "students.db")
    mgr.connect("library", "library.db")

    # Set up tables (fresh each run)
    mgr.execute("students", "DROP TABLE IF EXISTS students")
    mgr.execute("students", "CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, course TEXT)")
    mgr.execute("library", "DROP TABLE IF EXISTS borrowed")
    mgr.execute("library", "CREATE TABLE borrowed (id INTEGER PRIMARY KEY, student_id INTEGER, book TEXT)")

    # Insert data
    for s in [(1, "Arun", "BCA"), (2, "Priya", "BSc CS"), (3, "Rahul", "BCA")]:
        mgr.execute("students", "INSERT INTO students VALUES (?, ?, ?)", s)
    for b in [(1, 1, "Python Basics"), (2, 1, "Data Structures"), (3, 3, "Operating Systems")]:
        mgr.execute("library", "INSERT INTO borrowed VALUES (?, ?, ?)", b)

    print("\nStudents:", mgr.query("students", "SELECT * FROM students"))
    print("Borrowed:", mgr.query("library", "SELECT * FROM borrowed"))

    # Cross-database join
    result = mgr.cross_query(
        "students", "lib", "library.db",
        "SELECT s.name, s.course, b.book FROM students s JOIN lib.borrowed b ON s.id = b.student_id",
    )
    print("\nWho borrowed which book (joined across both databases):")
    for name, course, book in result:
        print(f"  {name} ({course}) -> {book}")

    mgr.close_all()
