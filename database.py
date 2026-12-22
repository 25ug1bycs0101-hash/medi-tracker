"""Database layer for the Campus First-Aid Medicine Stock & Expiry Tracker."""

from __future__ import annotations

import os
import sqlite3
from datetime import date, datetime
from typing import Any

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medicine_stock.db")


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Create and return a SQLite connection with row factory enabled."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    """Initialize the SQLite database and create the medicines table if it does not exist."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS medicines (
                medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_name TEXT NOT NULL,
                batch_number TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity >= 0),
                unit TEXT NOT NULL,
                expiry_date DATE NOT NULL,
                reorder_level INTEGER NOT NULL CHECK(reorder_level >= 0),
                storage_location TEXT NOT NULL,
                UNIQUE(medicine_name, batch_number)
            )
            """
        )
        conn.commit()


def add_medicine(
    medicine_name: str,
    batch_number: str,
    quantity: int,
    unit: str,
    expiry_date: str | date,
    reorder_level: int,
    storage_location: str,
    db_path: str = DB_PATH,
) -> tuple[bool, str]:
    """Add a new medicine batch to the database with validation."""
    name = medicine_name.strip()
    batch = batch_number.strip()
    unit_clean = unit.strip()
    location = storage_location.strip()

    if not name or not batch or not unit_clean or not location:
        return False, "All text fields (medicine name, batch number, unit, storage location) are required."

    if quantity < 0:
        return False, "Quantity cannot be negative."

    if reorder_level < 0:
        return False, "Reorder level cannot be negative."

    expiry_str = expiry_date.isoformat() if isinstance(expiry_date, date) else str(expiry_date).strip()
    try:
        datetime.strptime(expiry_str, "%Y-%m-%d")
    except ValueError:
        return False, "Invalid expiry date format. Expected YYYY-MM-DD."

    try:
        with get_connection(db_path) as conn:
            conn.execute(
                """
                INSERT INTO medicines (
                    medicine_name,
                    batch_number,
                    quantity,
                    unit,
                    expiry_date,
                    reorder_level,
                    storage_location
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (name, batch, int(quantity), unit_clean, expiry_str, int(reorder_level), location),
            )
            conn.commit()
        return True, f"Added {name} (Batch: {batch}) successfully."
    except sqlite3.IntegrityError:
        return False, f"Batch '{batch}' for '{name}' already exists."
    except sqlite3.Error as exc:
        return False, f"Database error: {exc}"


def get_all_medicines(db_path: str = DB_PATH) -> list[dict[str, Any]]:
    """Return all medicine records ordered by medicine_name and expiry_date."""
    try:
        with get_connection(db_path) as conn:
            rows = conn.execute(
                """
                SELECT medicine_id, medicine_name, batch_number, quantity, unit,
                       expiry_date, reorder_level, storage_location
                FROM medicines
                ORDER BY medicine_name ASC, expiry_date ASC
                """
            ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []


def get_medicine_by_id(medicine_id: int, db_path: str = DB_PATH) -> dict[str, Any] | None:
    """Return a single medicine record by its ID, or None if not found."""
    try:
        with get_connection(db_path) as conn:
            row = conn.execute(
                """
                SELECT medicine_id, medicine_name, batch_number, quantity, unit,
                       expiry_date, reorder_level, storage_location
                FROM medicines
                WHERE medicine_id = ?
                """,
                (int(medicine_id),),
            ).fetchone()
        return dict(row) if row else None
    except sqlite3.Error:
        return None


def update_stock_quantity(
    medicine_id: int,
    delta: int,
    db_path: str = DB_PATH,
) -> tuple[bool, str]:
    """Increase or decrease stock quantity for a medicine batch, preventing negative stock."""
    if delta == 0:
        return False, "Quantity change cannot be zero."

    try:
        with get_connection(db_path) as conn:
            row = conn.execute(
                "SELECT medicine_name, batch_number, quantity FROM medicines WHERE medicine_id = ?",
                (int(medicine_id),),
            ).fetchone()
            if not row:
                return False, "Selected medicine batch was not found."

            current_qty = int(row["quantity"])
            new_qty = current_qty + int(delta)
            if new_qty < 0:
                return (
                    False,
                    f"Cannot decrease stock below 0. Available: {current_qty}, requested change: {delta}.",
                )

            conn.execute(
                "UPDATE medicines SET quantity = ? WHERE medicine_id = ?",
                (new_qty, int(medicine_id)),
            )
            conn.commit()
        return (
            True,
            f"Updated {row['medicine_name']} (Batch: {row['batch_number']}) from {current_qty} to {new_qty}.",
        )
    except sqlite3.Error as exc:
        return False, f"Database error: {exc}"


def search_medicines(query: str, db_path: str = DB_PATH) -> list[dict[str, Any]]:
    """Search medicines by name (case-insensitive partial match)."""
    term = query.strip()
    if not term:
        return []
    try:
        with get_connection(db_path) as conn:
            rows = conn.execute(
                """
                SELECT medicine_id, medicine_name, batch_number, quantity, unit,
                       expiry_date, reorder_level, storage_location
                FROM medicines
                WHERE LOWER(medicine_name) LIKE LOWER(?)
                ORDER BY medicine_name ASC, expiry_date ASC
                """,
                (f"%{term}%",),
            ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []


def get_expiry_status_records(
    today: date | None = None,
    db_path: str = DB_PATH,
) -> list[dict[str, Any]]:
    """Return all medicines annotated with days_remaining and expiry_status."""
    ref_date = today or date.today()
    records = get_all_medicines(db_path)
    enriched: list[dict[str, Any]] = []
    for rec in records:
        exp_date = datetime.strptime(str(rec["expiry_date"]), "%Y-%m-%d").date()
        days_remaining = (exp_date - ref_date).days
        if days_remaining < 0:
            status = "Expired"
        elif days_remaining <= 30:
            status = "Expiring Within 30 Days"
        else:
            status = "Valid"
        enriched.append(
            {
                **rec,
                "days_remaining": days_remaining,
                "expiry_status": status,
            }
        )
    return enriched


def get_low_stock_medicines(db_path: str = DB_PATH) -> list[dict[str, Any]]:
    """Return all medicine batches where quantity <= reorder_level."""
    try:
        with get_connection(db_path) as conn:
            rows = conn.execute(
                """
                SELECT medicine_id, medicine_name, batch_number, quantity, unit,
                       expiry_date, reorder_level, storage_location
                FROM medicines
                WHERE quantity <= reorder_level
                ORDER BY quantity ASC, medicine_name ASC
                """
            ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []


def get_stock_summary(
    today: date | None = None,
    db_path: str = DB_PATH,
) -> dict[str, int]:
    """Compute dashboard summary metrics."""
    expiry_records = get_expiry_status_records(today=today, db_path=db_path)
    total_batches = len(expiry_records)
    total_units = sum(int(r["quantity"]) for r in expiry_records)
    unique_medicines = len({str(r["medicine_name"]).strip().lower() for r in expiry_records})
    expired_batches = sum(1 for r in expiry_records if r["expiry_status"] == "Expired")
    nearing_expiry_batches = sum(
        1 for r in expiry_records if r["expiry_status"] == "Expiring Within 30 Days"
    )
    low_stock_batches = sum(
        1 for r in expiry_records if int(r["quantity"]) <= int(r["reorder_level"])
    )
    return {
        "total_batches": total_batches,
        "total_units": total_units,
        "unique_medicines": unique_medicines,
        "expired_batches": expired_batches,
        "nearing_expiry_batches": nearing_expiry_batches,
        "low_stock_batches": low_stock_batches,
    }
