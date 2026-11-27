import pathlib
import sqlite3

def init_database(db_path: str = "saigonbite.db", sql_file: str = "database/schema_and_seed.sql") -> None:
    sql_script = pathlib.Path(sql_file).read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)
    print(f"[OK] Initialized '{db_path}' from '{sql_file}'.")

if __name__ == "__main__":
    init_database()