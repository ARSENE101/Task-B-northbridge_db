"""
queries.py
Contains all required SQL queries for Task B2ii and B2iii.
Run this after setup_db.py.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "northbridge.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def print_table(title: str, rows: list) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    if not rows:
        print("  (no results)")
        return
    keys = rows[0].keys()
    col_width = 22
    header = "  " + "  ".join(str(k).ljust(col_width) for k in keys)
    print(header)
    print("  " + "-" * (len(keys) * (col_width + 2)))
    for row in rows:
        print("  " + "  ".join(str(row[k]).ljust(col_width) for k in keys))


# ─────────────────────────────────────────────
# TASK B2ii — Required SQL Statements
# ─────────────────────────────────────────────

def task_b2ii(conn: sqlite3.Connection) -> None:
    print("\n" + "="*60)
    print("  TASK B2ii — Required SQL Operations")
    print("="*60)

    # UPDATE: Change price of room H2R104 to 140
    # Note: H2R104 is specified in the coursework brief. If it doesn't exist
    # in the dataset we insert it first so the UPDATE can be demonstrated.
    exists = conn.execute("SELECT RoomID FROM Rooms WHERE RoomNumber = 'H2R104'").fetchone()
    if not exists:
        conn.execute("""
            INSERT OR IGNORE INTO Rooms (RoomNumber, RoomType, PricePerWeek, HallID, GroundFloor)
            VALUES ('H2R104', 'En-suite', 125, 2, 0)
        """)
        conn.commit()
    conn.execute("""
        UPDATE Rooms
        SET PricePerWeek = 140
        WHERE RoomNumber = 'H2R104'
    """)
    conn.commit()
    updated = conn.execute(
        "SELECT RoomNumber, PricePerWeek FROM Rooms WHERE RoomNumber = 'H2R104'"
    ).fetchone()
    print(f"\n✅ UPDATE: Room H2R104 price set to £{updated['PricePerWeek']}/week")

    # DELETE: Remove all maintenance requests containing "WiFi issue"
    before = conn.execute("SELECT COUNT(*) FROM MaintenanceRequests WHERE Description LIKE '%WiFi issue%'").fetchone()[0]
    conn.execute("DELETE FROM MaintenanceRequests WHERE Description LIKE '%WiFi issue%'")
    conn.commit()
    print(f"✅ DELETE: Removed {before} 'WiFi issue' maintenance request(s)")

    # INSERT: Add new student Nida Lim
    conn.execute("""
        INSERT OR IGNORE INTO Students
            (StudentID, FullName, Email, Phone, YearOfStudy, AccessibilityNeeds, Subject)
        VALUES
            (2045, 'Nida Lim', 'nida.lim@northbridge.ac.uk', '07911123456',
             1, 'Wheelchair Access', 'Business Management')
    """)
    conn.commit()
    nida = conn.execute("SELECT * FROM Students WHERE StudentID = 2045").fetchone()
    print(f"✅ INSERT: Added student {nida['FullName']} (ID: {nida['StudentID']})")


# ─────────────────────────────────────────────
# TASK B2iii — Three Chosen Queries
# ─────────────────────────────────────────────

def query_computing_students(conn: sqlite3.Connection) -> None:
    """(*) Computing students and the hall they are staying in."""
    rows = conn.execute("""
        SELECT
            s.StudentID,
            s.FullName,
            s.Subject,
            h.HallName,
            h.Location,
            r.RoomNumber
        FROM Students s
        JOIN Tenancies t ON s.StudentID = t.StudentID
        JOIN Rooms r     ON t.RoomID    = r.RoomID
        JOIN Halls h     ON r.HallID    = h.HallID
        WHERE s.Subject = 'Computer Science'
        ORDER BY h.HallName, s.FullName
    """).fetchall()
    print_table("Query 1 (*): Computing Students & Their Hall", rows)


def query_pending_maintenance(conn: sqlite3.Connection) -> None:
    """(*) Pending maintenance issues with room and student details."""
    rows = conn.execute("""
        SELECT
            m.RequestID,
            s.FullName      AS Student,
            r.RoomNumber,
            h.HallName,
            m.Description,
            m.DateRaised,
            m.AssignedStaff
        FROM MaintenanceRequests m
        JOIN Students s ON m.StudentID = s.StudentID
        JOIN Rooms r    ON m.RoomID    = r.RoomID
        JOIN Halls h    ON r.HallID    = h.HallID
        WHERE m.Status = 'Pending'
        ORDER BY m.DateRaised
    """).fetchall()
    print_table("Query 2 (*): Pending Maintenance Issues", rows)


def query_avg_price_per_hall(conn: sqlite3.Connection) -> None:
    """(**) Average room price per hall, with rooms priced above the average."""
    rows = conn.execute("""
        SELECT
            h.HallName,
            ROUND(AVG(r.PricePerWeek), 2)   AS AvgPricePerWeek,
            COUNT(r.RoomID)                  AS TotalRooms
        FROM Halls h
        JOIN Rooms r ON h.HallID = r.HallID
        GROUP BY h.HallID, h.HallName
        ORDER BY AvgPricePerWeek DESC
    """).fetchall()
    print_table("Query 3 (**): Average Room Price Per Hall", rows)

    # Rooms priced above their hall average
    above_avg = conn.execute("""
        SELECT
            h.HallName,
            r.RoomNumber,
            r.RoomType,
            r.PricePerWeek,
            ROUND(AVG(r2.PricePerWeek), 2) AS HallAverage
        FROM Rooms r
        JOIN Halls h  ON r.HallID = h.HallID
        JOIN Rooms r2 ON r2.HallID = r.HallID
        GROUP BY r.RoomID
        HAVING r.PricePerWeek > AVG(r2.PricePerWeek)
        ORDER BY h.HallName, r.PricePerWeek DESC
    """).fetchall()
    print_table("Query 3 (**): Rooms Priced Above Hall Average", above_avg)


if __name__ == "__main__":
    with get_connection() as conn:
        task_b2ii(conn)
        query_computing_students(conn)
        query_pending_maintenance(conn)
        query_avg_price_per_hall(conn)
    print("\n✅ All queries complete.")