"""Create the empty SQLite databases the app expects.

Run once after downloading the project:  python setup_databases.py
Existing databases and their data are left untouched.
"""
import sqlite3

with sqlite3.connect("face.db") as db:
    db.execute(
        """CREATE TABLE IF NOT EXISTS "User" (
            "id" INTEGER PRIMARY KEY,
            "Name" TEXT, "Lastname" TEXT, "Address" TEXT,
            "Status" TEXT, "Mobileno" TEXT, "Password" TEXT
        )"""
    )

with sqlite3.connect("evaluation.db") as db:
    for table in ("registration", "entry"):
        db.execute(
            f"CREATE TABLE IF NOT EXISTS {table}(Fullname TEXT, address TEXT, username TEXT, "
            "Email TEXT, Phoneno TEXT, Gender TEXT, age TEXT, password TEXT)"
        )
    db.execute(
        "CREATE TABLE IF NOT EXISTS lecture_details(staff_name TEXT, lecture_subject TEXT, "
        "lecture_date TEXT, start_time TEXT, end_time TEXT)"
    )

print("Databases ready: face.db, evaluation.db")
