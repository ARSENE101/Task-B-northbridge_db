"""
setup_db.py
Creates the AccommodationDB (northbridge.db) SQLite database,
defines all five tables, and imports data from the CSV files.
Run this ONCE before anything else.
"""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "northbridge.db"
DATA_DIR = Path(__file__).parent / "data"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS Halls (
            HallID      INTEGER PRIMARY KEY,
            HallName    TEXT    NOT NULL,
            Location    TEXT    NOT NULL,
            Capacity    INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS Students (
            StudentID           INTEGER PRIMARY KEY,
            FullName            TEXT    NOT NULL,
            Email               TEXT    NOT NULL,
            Phone               TEXT,
            YearOfStudy         INTEGER NOT NULL CHECK(YearOfStudy BETWEEN 1 AND 3),
            AccessibilityNeeds  TEXT    DEFAULT 'None',
            Subject             TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS Rooms (
            RoomID          INTEGER PRIMARY KEY,
            RoomNumber      TEXT    NOT NULL,
            RoomType        TEXT    NOT NULL,
            PricePerWeek    REAL    NOT NULL,
            HallID          INTEGER NOT NULL,
            GroundFloor     INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (HallID) REFERENCES Halls(HallID)
        );

        CREATE TABLE IF NOT EXISTS Tenancies (
            TenancyID       INTEGER PRIMARY KEY,
            StudentID       INTEGER NOT NULL,
            RoomID          INTEGER NOT NULL,
            AcademicYear    TEXT    NOT NULL,
            FOREIGN KEY (StudentID) REFERENCES Students(StudentID),
            FOREIGN KEY (RoomID)    REFERENCES Rooms(RoomID)
        );

        CREATE TABLE IF NOT EXISTS MaintenanceRequests (
            RequestID           INTEGER PRIMARY KEY,
            StudentID           INTEGER NOT NULL,
            RoomID              INTEGER NOT NULL,
            Description         TEXT    NOT NULL,
            DateRaised          TEXT    NOT NULL,
            Status              TEXT    NOT NULL DEFAULT 'Pending'
                                    CHECK(Status IN ('Pending', 'Resolved')),
            AssignedStaff       TEXT    NOT NULL CHECK(AssignedStaff IN ('BMC', 'SJL')),
            FOREIGN KEY (StudentID) REFERENCES Students(StudentID),
            FOREIGN KEY (RoomID)    REFERENCES Rooms(RoomID)
        );
    """)
    conn.commit()
    print("✅ Tables created.")


def import_halls(conn: sqlite3.Connection) -> None:
    with open(DATA_DIR / "halls.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [(r["HallID"], r["HallName"], r["Location"], r["Capacity"]) for r in reader]
    conn.executemany(
        "INSERT OR IGNORE INTO Halls (HallID, HallName, Location, Capacity) VALUES (?,?,?,?)",
        rows,
    )
    conn.commit()
    print(f"✅ Halls imported: {len(rows)} records.")


def import_students(conn: sqlite3.Connection) -> None:
    # students.csv has NO header row — columns are:
    # StudentID, FullName, Email, Phone, YearOfStudy, AccessibilityNeeds, Subject
    with open(DATA_DIR / "students.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in reader if r]
    conn.executemany(
        """INSERT OR IGNORE INTO Students
           (StudentID, FullName, Email, Phone, YearOfStudy, AccessibilityNeeds, Subject)
           VALUES (?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()
    print(f"✅ Students imported: {len(rows)} records.")


def import_rooms(conn: sqlite3.Connection) -> None:
    with open(DATA_DIR / "rooms.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            (
                r["RoomID"],
                r["RoomNumber"],
                r["RoomType"],
                r["PricePerWeek"],
                r["HallID"],
                1 if r["GroundFloor"].strip().upper() == "TRUE" else 0,
            )
            for r in reader
        ]
    conn.executemany(
        """INSERT OR IGNORE INTO Rooms
           (RoomID, RoomNumber, RoomType, PricePerWeek, HallID, GroundFloor)
           VALUES (?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()
    print(f"✅ Rooms imported: {len(rows)} records.")


def import_tenancies(conn: sqlite3.Connection) -> None:
    with open(DATA_DIR / "tenancies.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [(r["TenancyID"], r["StudentID"], r["RoomID"], r["AcademicYear"]) for r in reader]
    conn.executemany(
        "INSERT OR IGNORE INTO Tenancies (TenancyID, StudentID, RoomID, AcademicYear) VALUES (?,?,?,?)",
        rows,
    )
    conn.commit()
    print(f"✅ Tenancies imported: {len(rows)} records.")


def import_maintenance(conn: sqlite3.Connection) -> None:
    with open(DATA_DIR / "maintenance_requests.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            (r["RequestID"], r["StudentID"], r["RoomID"],
             r["Description"], r["DateRaised"], r["Status"], r["AssignedStaff"])
            for r in reader
        ]
    conn.executemany(
        """INSERT OR IGNORE INTO MaintenanceRequests
           (RequestID, StudentID, RoomID, Description, DateRaised, Status, AssignedStaff)
           VALUES (?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()
    print(f"✅ Maintenance requests imported: {len(rows)} records.")


def verify(conn: sqlite3.Connection) -> None:
    print("\n--- Verification ---")
    for table in ["Halls", "Students", "Rooms", "Tenancies", "MaintenanceRequests"]:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count} rows")


if __name__ == "__main__":
    print(f"Building database at: {DB_PATH}\n")
    with get_connection() as conn:
        create_tables(conn)
        import_halls(conn)
        import_students(conn)
        import_rooms(conn)
        import_tenancies(conn)
        import_maintenance(conn)
        verify(conn)
    print("\n✅ Database ready. Run main.py to continue.")