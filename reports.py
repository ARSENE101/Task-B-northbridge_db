"""
reports.py
Task B2v  — Maintenance report for Sharon Lloyd (SJL).
Task B2vi — Reply to Dana's email about Justin Han-Soe.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "northbridge.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def print_table(title: str, rows: list, keys: list[str] | None = None) -> None:
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")
    if not rows:
        print("  (no results)")
        return
    cols = keys or list(rows[0].keys())
    col_w = 20
    print("  " + "  ".join(str(c).ljust(col_w) for c in cols))
    print("  " + "-" * (len(cols) * (col_w + 2)))
    for row in rows:
        print("  " + "  ".join(str(row[c] if c in row.keys() else "").ljust(col_w) for c in cols))


def report_sjl_this_week(conn: sqlite3.Connection) -> None:
    """
    Task B2v: All maintenance jobs assigned to SJL this week,
    grouped by hall for efficiency.
    """
    # Calculate this week's Monday and Sunday
    today = datetime.today()
    week_start = (today - timedelta(days=today.weekday())).strftime("%d/%m/%Y")
    week_end   = (today + timedelta(days=6 - today.weekday())).strftime("%d/%m/%Y")

    print(f"\n{'='*70}")
    print(f"  MAINTENANCE REPORT — Sharon Lloyd (SJL)")
    print(f"  Week: {week_start} to {week_end}")
    print(f"{'='*70}")

    rows = conn.execute("""
        SELECT
            h.HallName,
            r.RoomNumber,
            s.FullName          AS Student,
            m.Description       AS Issue,
            m.DateRaised,
            m.Status,
            m.RequestID
        FROM MaintenanceRequests m
        JOIN Students s ON m.StudentID = s.StudentID
        JOIN Rooms r    ON m.RoomID    = r.RoomID
        JOIN Halls h    ON r.HallID    = h.HallID
        WHERE m.AssignedStaff = 'SJL'
        ORDER BY h.HallName, m.Status DESC, m.DateRaised
    """).fetchall()

    if not rows:
        print("  No jobs assigned to SJL this week.")
        return

    # Group by hall for efficiency
    current_hall = None
    for row in rows:
        if row["HallName"] != current_hall:
            current_hall = row["HallName"]
            print(f"\n  📍 {current_hall}")
            print(f"  {'Room':<12}{'Student':<22}{'Issue':<25}{'Date':<14}{'Status'}")
            print(f"  {'-'*80}")
        status_icon = "✅" if row["Status"] == "Resolved" else "⏳"
        print(
            f"  {row['RoomNumber']:<12}"
            f"{row['Student']:<22}"
            f"{row['Issue']:<25}"
            f"{row['DateRaised']:<14}"
            f"{status_icon} {row['Status']}"
        )

    total = len(rows)
    pending  = sum(1 for r in rows if r["Status"] == "Pending")
    resolved = total - pending
    print(f"\n  Summary: {total} total  |  {pending} pending  |  {resolved} resolved")


def reply_to_dana(conn: sqlite3.Connection) -> None:
    """
    Task B2vi: Find available rooms for Justin Han-Soe
    (Year 3, Business Management, North Campus, not ground floor).
    Then draft email reply to Dana.
    """
    rows = conn.execute("""
        SELECT
            h.HallName,
            h.Location,
            r.RoomNumber,
            r.RoomType,
            r.PricePerWeek,
            r.GroundFloor
        FROM Rooms r
        JOIN Halls h ON r.HallID = h.HallID
        WHERE r.RoomID NOT IN (SELECT RoomID FROM Tenancies)
          AND r.GroundFloor = 0
          AND h.Location = 'North Campus'
        ORDER BY h.HallName, r.RoomType, r.PricePerWeek
    """).fetchall()

    # Also check who else from Year 3 Business Management is on North Campus
    neighbours = conn.execute("""
        SELECT DISTINCT
            s.FullName,
            s.YearOfStudy,
            s.Subject,
            h.HallName,
            r.RoomNumber
        FROM Students s
        JOIN Tenancies t ON s.StudentID = t.StudentID
        JOIN Rooms r     ON t.RoomID    = r.RoomID
        JOIN Halls h     ON r.HallID    = h.HallID
        WHERE s.YearOfStudy = 3
          AND s.Subject = 'Business Management'
          AND h.Location = 'North Campus'
        ORDER BY h.HallName
    """).fetchall()

    print(f"\n{'='*70}")
    print("  TASK B2vi — Email Reply to Dana")
    print(f"{'='*70}")

    print("\n  --- Available Rooms Matching Justin's Requirements ---")
    print_table(
        "North Campus | Non-Ground Floor | Vacant",
        rows,
        ["HallName", "Location", "RoomNumber", "RoomType", "PricePerWeek"],
    )

    print("\n  --- Year 3 Business Management Students on North Campus ---")
    print_table(
        "Potential Neighbours",
        neighbours,
        ["FullName", "YearOfStudy", "Subject", "HallName", "RoomNumber"],
    )

    # Draft the email
    room_list = "\n".join(
        f"    - {r['RoomNumber']} ({r['RoomType']}, £{r['PricePerWeek']}/week) in {r['HallName']}"
        for r in rows
    ) or "    No matching rooms currently available."

    neighbour_list = "\n".join(
        f"    - {n['FullName']} ({n['HallName']}, Room {n['RoomNumber']})"
        for n in neighbours
    ) or "    None currently on record."

    print(f"""
  ── DRAFT EMAIL REPLY ──────────────────────────────────────────

  To:      Dana
  From:    Accommodation Services
  Subject: Re: Justin Han-Soe Room Request

  Hi Dana,

  Thanks for the query. I've checked the system for Justin Han-Soe
  (Year 3, Business Management).

  The following rooms are available on North Campus,
  non-ground floor, which match his requirements:

{room_list}

  The following Year 3 Business Management students are currently
  housed on North Campus, so Justin would be near peers on the
  same course:

{neighbour_list}

  Please let me know which room you'd like to reserve for Justin
  and I'll get the tenancy set up.

  Kind regards,
  Accommodation Services
  Northbridge University

  ───────────────────────────────────────────────────────────────
""")


if __name__ == "__main__":
    with get_connection() as conn:
        report_sjl_this_week(conn)
        reply_to_dana(conn)