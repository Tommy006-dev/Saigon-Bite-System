# File: database/init_db.py | Author: 524H0127
import pathlib
import sqlite3

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DB = str(BASE_DIR / "saigonbite.db")
DEFAULT_SQL = str(BASE_DIR / "database" / "schema_and_seed.sql")


def init_database(db_path: str = DEFAULT_DB, sql_file: str = DEFAULT_SQL) -> None:
    sql_path = pathlib.Path(sql_file)
    if not sql_path.exists():
        raise FileNotFoundError(f"Missing SQL file at: {sql_path}")
    sql_script = sql_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)
    print(f"[OK] Initialized '{db_path}' from '{sql_path}'.")


if __name__ == "__main__":
    init_database()