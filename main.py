"""
main.py
Entry point for the Northbridge Accommodation Database System (Task B).
Run this file to access all features from a single menu.
"""

from __future__ import annotations

import sqlite3
import subprocess
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / "northbridge.db"


def check_db() -> bool:
    if not DB_PATH.exists():
        print("⚠️  Database not found. Please run setup_db.py first.")
        print("    python setup_db.py")
        return False
    return True


def menu() -> None:
    while True:
        print("\n" + "="*50)
        print("  NORTHBRIDGE UNIVERSITY")
        print("  Accommodation Database System — Task B")
        print("="*50)
        print("  1. Run SQL Operations  (Task B2ii)")
        print("  2. Run Queries         (Task B2iii)")
        print("  3. Open Student Form   (Task B2iv)")
        print("  4. SJL Report & Email  (Task B2v & vi)")
        print("  0. Exit")
        print("="*50)

        choice = input("  Choose an option: ").strip()

        if choice == "1":
            from queries import get_connection, task_b2ii
            with get_connection() as conn:
                task_b2ii(conn)

        elif choice == "2":
            from queries import (
                get_connection,
                query_computing_students,
                query_pending_maintenance,
                query_avg_price_per_hall,
            )
            with get_connection() as conn:
                query_computing_students(conn)
                query_pending_maintenance(conn)
                query_avg_price_per_hall(conn)

        elif choice == "3":
            # Launch the tkinter form as a separate process so it
            # doesn't block the terminal menu.
            subprocess.Popen([sys.executable, str(Path(__file__).parent / "forms.py")])
            print("  ✅ Student Entry Form opened.")

        elif choice == "4":
            from reports import get_connection, report_sjl_this_week, reply_to_dana
            with get_connection() as conn:
                report_sjl_this_week(conn)
                reply_to_dana(conn)

        elif choice == "0":
            print("  Goodbye.")
            break

        else:
            print("  Invalid choice. Please enter 0–4.")


if __name__ == "__main__":
    if check_db():
        menu()