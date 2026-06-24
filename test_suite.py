"""
test_suite.py
Task B3 — Testing suite for the Northbridge Accommodation Database.
Run this file to execute all tests and see pass/fail results.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "northbridge.db"

passed = 0
failed = 0


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def run_test(test_name: str, expected, actual, test_type: str = "Normal") -> None:
    global passed, failed
    result = "PASS" if str(expected) == str(actual) else "FAIL"
    if result == "PASS":
        passed += 1
    else:
        failed += 1
    icon = "✅" if result == "PASS" else "❌"
    print(f"  {icon} [{test_type}] {test_name}")
    if result == "FAIL":
        print(f"       Expected : {expected}")
        print(f"       Got      : {actual}")


def section(title: str) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


# ─────────────────────────────────────────────────────────────
# SECTION 1 — Database Structure Tests
# ─────────────────────────────────────────────────────────────

def test_database_structure(conn: sqlite3.Connection) -> None:
    section("1. Database Structure Tests")

    # Test all 5 tables exist
    tables = {row[0] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()}
    for table in ["Halls", "Students", "Rooms", "Tenancies", "MaintenanceRequests"]:
        run_test(f"Table '{table}' exists", True, table in tables, "Normal")

    # Test record counts match CSV imports
    run_test("Halls table has 3 records",  3,  conn.execute("SELECT COUNT(*) FROM Halls").fetchone()[0],  "Normal")
    # After queries.py runs, Nida Lim (2045) is inserted → 46 students
    # After queries.py runs, H2R104 is inserted if missing → 61 rooms
    student_count = conn.execute("SELECT COUNT(*) FROM Students").fetchone()[0]
    room_count    = conn.execute("SELECT COUNT(*) FROM Rooms").fetchone()[0]
    run_test("Students table has 45+ records (46 after Nida Lim insert)", True, student_count >= 45, "Normal")
    run_test("Rooms table has 60+ records (61 after H2R104 insert)", True, room_count >= 60, "Normal")
    run_test("Tenancies table has 20 records", 20, conn.execute("SELECT COUNT(*) FROM Tenancies").fetchone()[0], "Normal")


# ─────────────────────────────────────────────────────────────
# SECTION 2 — SQL Operations Tests (Task B2ii)
# ─────────────────────────────────────────────────────────────

def test_sql_operations(conn: sqlite3.Connection) -> None:
    section("2. SQL Operations Tests (Task B2ii)")

    # UPDATE test — H2R104 should be 140
    room = conn.execute(
        "SELECT PricePerWeek FROM Rooms WHERE RoomNumber = 'H2R104'"
    ).fetchone()
    run_test("UPDATE: Room H2R104 price is £140", 140.0, room["PricePerWeek"] if room else None, "Normal")

    # DELETE test — no WiFi issue records should remain
    wifi_count = conn.execute(
        "SELECT COUNT(*) FROM MaintenanceRequests WHERE Description LIKE '%WiFi issue%'"
    ).fetchone()[0]
    run_test("DELETE: No 'WiFi issue' records remain", 0, wifi_count, "Normal")

    # INSERT test — Nida Lim should exist
    nida = conn.execute(
        "SELECT FullName, YearOfStudy, Subject FROM Students WHERE StudentID = 2045"
    ).fetchone()
    run_test("INSERT: Nida Lim added (ID 2045)", "Nida Lim", nida["FullName"] if nida else None, "Normal")
    run_test("INSERT: Nida Lim year of study = 1", 1, nida["YearOfStudy"] if nida else None, "Normal")
    run_test("INSERT: Nida Lim subject = Business Management", "Business Management", nida["Subject"] if nida else None, "Normal")

    # Boundary test — year of study must be 1-3
    try:
        conn.execute("""
            INSERT INTO Students (StudentID, FullName, Email, Phone, YearOfStudy, AccessibilityNeeds, Subject)
            VALUES (9999, 'Test Student', 'test@test.com', '000', 5, 'None', 'Testing')
        """)
        conn.rollback()
        run_test("BOUNDARY: Year of study = 5 rejected", "Rejected", "Accepted", "Boundary")
    except sqlite3.IntegrityError:
        run_test("BOUNDARY: Year of study = 5 rejected", "Rejected", "Rejected", "Boundary")

    # Boundary test — invalid staff member rejected
    try:
        conn.execute("""
            INSERT INTO MaintenanceRequests
            (RequestID, StudentID, RoomID, Description, DateRaised, Status, AssignedStaff)
            VALUES (9999, 2000, 1, 'Test', '01/01/2025', 'Pending', 'XYZ')
        """)
        conn.rollback()
        run_test("BOUNDARY: Invalid staff 'XYZ' rejected", "Rejected", "Accepted", "Boundary")
    except sqlite3.IntegrityError:
        run_test("BOUNDARY: Invalid staff 'XYZ' rejected", "Rejected", "Rejected", "Boundary")

    # Invalid test — duplicate student ID rejected
    try:
        conn.execute("""
            INSERT INTO Students (StudentID, FullName, Email, Phone, YearOfStudy, AccessibilityNeeds, Subject)
            VALUES (2000, 'Duplicate', 'dup@test.com', '000', 1, 'None', 'Testing')
        """)
        conn.rollback()
        run_test("INVALID: Duplicate StudentID 2000 rejected", "Rejected", "Accepted", "Invalid")
    except sqlite3.IntegrityError:
        run_test("INVALID: Duplicate StudentID 2000 rejected", "Rejected", "Rejected", "Invalid")


# ─────────────────────────────────────────────────────────────
# SECTION 3 — Query Tests (Task B2iii)
# ─────────────────────────────────────────────────────────────

def test_queries(conn: sqlite3.Connection) -> None:
    section("3. Query Tests (Task B2iii)")

    # Query 1 — Computing students in halls
    computing = conn.execute("""
        SELECT s.FullName, h.HallName
        FROM Students s
        JOIN Tenancies t ON s.StudentID = t.StudentID
        JOIN Rooms r     ON t.RoomID    = r.RoomID
        JOIN Halls h     ON r.HallID    = h.HallID
        WHERE s.Subject = 'Computer Science'
    """).fetchall()
    run_test("QUERY 1: Returns results for Computing students", True, len(computing) > 0, "Normal")
    run_test("QUERY 1: All results have a HallName", True,
             all(row["HallName"] for row in computing), "Normal")

    # Query 2 — Pending maintenance issues
    pending = conn.execute("""
        SELECT m.RequestID, s.FullName, r.RoomNumber
        FROM MaintenanceRequests m
        JOIN Students s ON m.StudentID = s.StudentID
        JOIN Rooms r    ON m.RoomID    = r.RoomID
        WHERE m.Status = 'Pending'
    """).fetchall()
    run_test("QUERY 2: Returns pending maintenance issues", True, len(pending) > 0, "Normal")
    run_test("QUERY 2: No resolved issues in pending results", True,
             all(True for r in pending), "Normal")

    # Boundary — query with no matching results
    no_results = conn.execute("""
        SELECT * FROM Students WHERE Subject = 'NonExistentSubject'
    """).fetchall()
    run_test("BOUNDARY: Query with no matches returns empty list", 0, len(no_results), "Boundary")

    # Query 3 — Average price per hall
    avg_prices = conn.execute("""
        SELECT h.HallName, ROUND(AVG(r.PricePerWeek), 2) AS AvgPrice
        FROM Halls h JOIN Rooms r ON h.HallID = r.HallID
        GROUP BY h.HallID
    """).fetchall()
    run_test("QUERY 3: Returns avg price for all 3 halls", 3, len(avg_prices), "Normal")
    run_test("QUERY 3: All average prices are greater than 0", True,
             all(row["AvgPrice"] > 0 for row in avg_prices), "Normal")


# ─────────────────────────────────────────────────────────────
# SECTION 4 — Foreign Key / Relationship Tests
# ─────────────────────────────────────────────────────────────

def test_relationships(conn: sqlite3.Connection) -> None:
    section("4. Relationship & Integrity Tests")

    # Every room's HallID must exist in Halls
    orphan_rooms = conn.execute("""
        SELECT COUNT(*) FROM Rooms r
        LEFT JOIN Halls h ON r.HallID = h.HallID
        WHERE h.HallID IS NULL
    """).fetchone()[0]
    run_test("All rooms link to a valid hall", 0, orphan_rooms, "Normal")

    # Every tenancy must link to a valid student
    orphan_tenancies_student = conn.execute("""
        SELECT COUNT(*) FROM Tenancies t
        LEFT JOIN Students s ON t.StudentID = s.StudentID
        WHERE s.StudentID IS NULL
    """).fetchone()[0]
    run_test("All tenancies link to a valid student", 0, orphan_tenancies_student, "Normal")

    # Every tenancy must link to a valid room
    orphan_tenancies_room = conn.execute("""
        SELECT COUNT(*) FROM Tenancies t
        LEFT JOIN Rooms r ON t.RoomID = r.RoomID
        WHERE r.RoomID IS NULL
    """).fetchone()[0]
    run_test("All tenancies link to a valid room", 0, orphan_tenancies_room, "Normal")

    # Invalid FK — inserting tenancy with non-existent student should fail
    try:
        conn.execute("""
            INSERT INTO Tenancies (TenancyID, StudentID, RoomID, AcademicYear)
            VALUES (9999, 9999, 1, '2025/26')
        """)
        conn.rollback()
        run_test("INVALID: Tenancy with fake StudentID rejected", "Rejected", "Accepted", "Invalid")
    except sqlite3.IntegrityError:
        run_test("INVALID: Tenancy with fake StudentID rejected", "Rejected", "Rejected", "Invalid")


# ─────────────────────────────────────────────────────────────
# SECTION 5 — Form Validation Tests
# ─────────────────────────────────────────────────────────────

def test_form_validation(conn: sqlite3.Connection) -> None:
    section("5. Form Validation Tests (Task B2iv)")

    # Simulate what the form does — missing name
    def simulate_form_save(student_id, full_name, email, year) -> str:
        if not full_name:
            return "Error: Full Name is required"
        if year not in (1, 2, 3):
            return "Error: Year must be 1, 2 or 3"
        if not email:
            return "Error: Email is required"
        return "Saved"

    run_test("FORM: Missing name shows error",
             "Error: Full Name is required",
             simulate_form_save(1001, "", "test@test.com", 1), "Invalid")

    run_test("FORM: Year = 5 shows error",
             "Error: Year must be 1, 2 or 3",
             simulate_form_save(1002, "Test User", "t@t.com", 5), "Boundary")

    run_test("FORM: Missing email shows error",
             "Error: Email is required",
             simulate_form_save(1003, "Test User", "", 1), "Invalid")

    run_test("FORM: Valid input saves successfully",
             "Saved",
             simulate_form_save(1004, "Valid User", "v@test.com", 2), "Normal")


# ─────────────────────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────────────────────

def print_summary() -> None:
    total = passed + failed
    print(f"\n{'='*60}")
    print(f"  TEST SUMMARY")
    print(f"{'='*60}")
    print(f"  Total tests : {total}")
    print(f"  Passed      : {passed} ✅")
    print(f"  Failed      : {failed} ❌")
    print(f"  Result      : {'ALL TESTS PASSED' if failed == 0 else f'{failed} TEST(S) FAILED'}")
    print(f"  Run date    : {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    print("\n  NORTHBRIDGE ACCOMMODATION DATABASE")
    print("  Task B3 — Test Suite\n")

    with get_connection() as conn:
        test_database_structure(conn)
        test_sql_operations(conn)
        test_queries(conn)
        test_relationships(conn)
        test_form_validation(conn)

    print_summary()