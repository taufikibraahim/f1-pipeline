import sqlite3

import pytest

from f1_pipeline.database import create_tables, get_connection


def test_get_connection(tmp_path):
    """Memastikan get_connection mengembalikan objek koneksi SQLLite."""
    db_path = tmp_path / "test_f1.db"
    conn = get_connection(str(db_path))
    try:
        assert isinstance(conn, sqlite3.Connection)
    finally:
        conn.close()


def test_create_table(tmp_path):
    """Memastikan table races dan results dibuat"""
    db_path = tmp_path / "test_f1.db"
    create_tables(str(db_path))

    conn = get_connection(str(db_path))
    try:
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {row[0] for row in cursor.fetchall()}
    finally:
        conn.close()

    assert "races" in tables
    assert "results" in tables


def test_create_tables_idempotent(tmp_path):
    """Memastikan create_tables aman dipanggil dua kali tanpa error."""
    db_path = tmp_path / "test_f1.db"
    create_tables(str(db_path))
    create_tables(str(db_path))  # Tidak boleh raise OperationalError


def test_races_not_null_constraint(tmp_path):
    """Memastikan insert ke tabel races dengan season None ditolak."""
    db_path = tmp_path / "test_f1.db"
    create_tables(str(db_path))

    conn = get_connection(str(db_path))
    try:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO races (season, round, race_name)
                VALUES (?, ?, ?)
                """,
                (None, 1, "Bahrain Grand Prix"),
            )
    finally:
        conn.close()


def test_races_composite_primary_key(tmp_path):
    """Memastikan duplikat (season, round) di tabel races ditolak."""
    db_path = tmp_path / "test_f1.db"
    create_tables(str(db_path))

    query = "INSERT INTO races (season, round, race_name) VALUES (?, ?, ?)"
    sample = (2024, 1, "Bahrain Grand Prix")

    conn = get_connection(str(db_path))
    try:
        conn.execute(query, sample)
        conn.commit()

        # Insert kedua dengan (season, round) yang sama harus memicu IntegrityError
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(query, sample)
    finally:
        conn.close()
