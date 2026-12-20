"""Read-only inspection of the VCT Reference DuckDB database."""
from pathlib import Path
import duckdb

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "vct.duckdb"

def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}. Download it from https://vct-reference.com/dataset")
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        tables = con.execute("SHOW TABLES").fetchall()
        print(f"Database: {DB_PATH}\nTables: {len(tables)}")
        for (name,) in tables:
            safe_name = name.replace('"', '""')
            print(f"\n--- {name} ---")
            print(con.execute(f'DESCRIBE SELECT * FROM "{safe_name}"').fetchdf().to_string(index=False))
            count = con.execute(f'SELECT COUNT(*) FROM "{safe_name}"').fetchone()[0]
            print(f"Rows: {count:,}")
    finally:
        con.close()

if __name__ == "__main__":
    main()
