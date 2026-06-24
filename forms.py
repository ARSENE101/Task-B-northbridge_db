"""
forms.py
Task B2iv — Student entry form using Northbridge University house style.
Colours: Light grey (#F2F2F2), Dark blue (#003366)
Font: Calibri
"""

from __future__ import annotations

import sqlite3
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

DB_PATH = Path(__file__).parent / "northbridge.db"

BG_LIGHT  = "#F2F2F2"
BG_DARK   = "#003366"
FG_WHITE  = "#FFFFFF"
FG_DARK   = "#003366"
FONT_BODY = ("Calibri", 11)
FONT_HEAD = ("Calibri", 13, "bold")
FONT_TITL = ("Calibri", 16, "bold")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


class StudentEntryForm(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Northbridge University — Student Entry Form")
        self.configure(bg=BG_LIGHT)
        self.resizable(False, False)
        self._build_ui()
        self._center()

    def _center(self) -> None:
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self) -> None:
        # Header bar
        header = tk.Frame(self, bg=BG_DARK, pady=14)
        header.pack(fill="x")
        tk.Label(
            header,
            text="NORTHBRIDGE UNIVERSITY",
            font=("Calibri", 18, "bold"),
            bg=BG_DARK,
            fg=FG_WHITE,
        ).pack()
        tk.Label(
            header,
            text="Accommodation Services — New Student Entry",
            font=("Calibri", 11),
            bg=BG_DARK,
            fg="#A8C4E0",
        ).pack()

        # Form body
        body = tk.Frame(self, bg=BG_LIGHT, padx=30, pady=20)
        body.pack(fill="both", expand=True)

        fields = [
            ("Student ID",           "student_id"),
            ("Full Name",            "full_name"),
            ("Email",                "email"),
            ("Phone",                "phone"),
            ("Year of Study (1-3)",  "year"),
            ("Subject",              "subject"),
            ("Accessibility Needs",  "accessibility"),
        ]

        self.entries: dict[str, tk.Entry] = {}
        for label_text, key in fields:
            row = tk.Frame(body, bg=BG_LIGHT)
            row.pack(fill="x", pady=5)
            tk.Label(
                row,
                text=label_text,
                font=FONT_BODY,
                bg=BG_LIGHT,
                fg=FG_DARK,
                width=22,
                anchor="w",
            ).pack(side="left")
            entry = tk.Entry(row, font=FONT_BODY, width=32, relief="solid", bd=1)
            entry.pack(side="left", padx=(8, 0))
            self.entries[key] = entry

        # Accessibility hint
        tk.Label(
            body,
            text='Leave "Accessibility Needs" blank or enter "None" if not applicable.',
            font=("Calibri", 9),
            bg=BG_LIGHT,
            fg="#666666",
        ).pack(anchor="w", pady=(0, 10))

        # Buttons
        btn_row = tk.Frame(body, bg=BG_LIGHT)
        btn_row.pack(fill="x", pady=(10, 0))

        tk.Button(
            btn_row,
            text="Save Student",
            font=FONT_HEAD,
            bg=BG_DARK,
            fg=FG_WHITE,
            activebackground="#002244",
            activeforeground=FG_WHITE,
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
            command=self._save,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            btn_row,
            text="Clear Form",
            font=FONT_BODY,
            bg="#E0E0E0",
            fg=FG_DARK,
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self._clear,
        ).pack(side="left")

        # Status bar
        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(
            self,
            textvariable=self.status_var,
            font=("Calibri", 10),
            bg=BG_DARK,
            fg="#A8C4E0",
            anchor="w",
            padx=12,
            pady=6,
        ).pack(fill="x", side="bottom")

    def _save(self) -> None:
        try:
            student_id = int(self.entries["student_id"].get().strip())
            full_name  = self.entries["full_name"].get().strip()
            email      = self.entries["email"].get().strip()
            phone      = self.entries["phone"].get().strip()
            year       = int(self.entries["year"].get().strip())
            subject    = self.entries["subject"].get().strip()
            access     = self.entries["accessibility"].get().strip() or "None"

            if not full_name:
                raise ValueError("Full Name is required.")
            if not email:
                raise ValueError("Email is required.")
            if year not in (1, 2, 3):
                raise ValueError("Year of Study must be 1, 2, or 3.")
            if not subject:
                raise ValueError("Subject is required.")

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        try:
            with get_connection() as conn:
                conn.execute(
                    """INSERT INTO Students
                       (StudentID, FullName, Email, Phone, YearOfStudy, AccessibilityNeeds, Subject)
                       VALUES (?,?,?,?,?,?,?)""",
                    (student_id, full_name, email, phone, year, access, subject),
                )
            self.status_var.set(f"✅ Student '{full_name}' (ID: {student_id}) saved successfully.")
            self._clear()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate", f"Student ID {student_id} already exists.")

    def _clear(self) -> None:
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.entries["student_id"].focus()


if __name__ == "__main__":
    app = StudentEntryForm()
    app.mainloop()