import sqlite3


def get_connection(db_path: str):
    """Membuka dan mengembalikan koneksi ke database SQLite."""
    return sqlite3.connect(db_path)


def create_tables(db_path: str):
    """Membuat tabel races & results jika belum ada."""
    queries = [
        """
        CREATE TABLE IF NOT EXISTS races(
            season INT NOT NULL,
            round INT NOT NULL,
            race_name TEXT,
            race_date TEXT,
            circuit_id TEXT,
            circuit_name TEXT,
            locality TEXT,
            country TEXT,
            lat FLOAT,
            long FLOAT,
            PRIMARY KEY (season, round)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS results(
            season INT NOT NULL,
            round INT NOT NULL,
            driver_id TEXT NOT NULL,
            constructor_id TEXT,
            grid INT,
            position INT,
            points FLOAT,
            status TEXT,
            PRIMARY KEY (season, round, driver_id)
        );
        """,
    ]

    conn = get_connection(db_path)
    try:
        for query in queries:
            conn.execute(query)
        conn.commit()
    finally:
        conn.close()
