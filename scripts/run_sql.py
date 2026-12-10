"""Run a SQL file against the clean data with DuckDB and print the result.

Tables available inside the SQL:
  ashe   data/clean/ashe_t14_<year>.csv
  jobs   config/jobs.csv
  rates  config/rates_2026_27.csv

Usage: python scripts/run_sql.py sql/01_base_rate_vs_nlw.sql [year]
"""
import sys
from pathlib import Path

import duckdb


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python scripts/run_sql.py <file.sql> [year]")
    sql_path = Path(sys.argv[1])
    year = sys.argv[2] if len(sys.argv) > 2 else "2026"

    con = duckdb.connect()
    # Views can't take query parameters in DuckDB, so the path is inlined.
    ashe_path = Path("data/clean") / f"ashe_t14_{year}.csv"
    if not ashe_path.exists():
        sys.exit(f"{ashe_path} not found. Run scripts/ingest.py first.")
    con.execute(
        f"CREATE VIEW ashe AS SELECT * FROM read_csv_auto('{ashe_path.as_posix()}', types={{'soc_code': 'VARCHAR'}})"
    )
    con.execute(
        "CREATE VIEW jobs AS SELECT * FROM read_csv_auto('config/jobs.csv', types={'soc_code': 'VARCHAR'})"
    )
    con.execute("CREATE VIEW rates AS SELECT * FROM read_csv_auto('config/rates_2026_27.csv')")

    result = con.execute(sql_path.read_text()).df()
    print(result.to_string(index=False))
    out = Path("data/clean") / f"{sql_path.stem}_{year}.csv"
    result.to_csv(out, index=False)
    print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
