"""Turn ASHE Table 14 workbooks into one tidy CSV.

Reads every '... Table 14.<n>a ...xlsx' in data/raw/<year>/, keeps the
All, Full-Time and Part-Time sheets, and writes data/clean/ashe_t14_<year>.csv
with one row per (measure, sheet, occupation).

ONS marks unreliable or suppressed cells with 'x', ':' or '..'. Those become
blanks (nulls). We never fill them in.

Usage: python scripts/ingest.py [year]
"""
import re
import sys
from pathlib import Path

import pandas as pd

# Measure title in the ONS file name -> measure name used in SQL.
# Matched on the title, not the table number: ONS has swapped numbers between
# releases (in 2026, 14.5a is gross hourly pay and 14.6a excludes overtime).
MEASURES = {
    "weekly pay - gross": "weekly_pay_gross",
    "weekly pay - excluding overtime": "weekly_pay_excl_overtime",
    "basic pay - including other pay": "basic_pay_incl_other",
    "overtime pay": "overtime_pay",
    "hourly pay - excluding overtime": "hourly_pay_excl_overtime",
    "hourly pay - gross": "hourly_pay_gross",
    "annual pay - gross": "annual_pay_gross",
    "paid hours worked - total": "paid_hours_total",
    "paid hours worked - basic": "paid_hours_basic",
    "paid hours worked - overtime": "paid_hours_overtime",
}
SHEETS = {"All": "all", "Full-Time": "full_time", "Part-Time": "part_time"}
MISSING = {"x", ":", "..", "", "-"}


def to_num(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text in MISSING:
        return None
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return None


def find_header_row(raw: pd.DataFrame) -> int:
    for i in range(min(len(raw), 20)):
        cells = [str(c).strip().lower() for c in raw.iloc[i].tolist()]
        if "code" in cells and "median" in cells:
            return i
    raise ValueError("No header row with 'Code' and 'Median' in the first 20 rows")


def read_sheet(path: Path, sheet: str) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name=sheet, header=None, dtype=object)
    h = find_header_row(raw)
    header = [str(c).strip() for c in raw.iloc[h].tolist()]
    body = raw.iloc[h + 1 :].reset_index(drop=True)

    def col(name_match):
        for j, name in enumerate(header):
            if name_match(name.lower()):
                return j
        return None

    idx = {
        "description": col(lambda n: n == "description"),
        "soc_code": col(lambda n: n == "code"),
        # ONS splits this header over three rows; the bottom cell is "(thousand)"
        "n_jobs_thousands": col(lambda n: n.startswith("number of jobs") or n == "(thousand)"),
        "median": col(lambda n: n == "median"),
        "mean": col(lambda n: n == "mean"),
        "p10": col(lambda n: n == "10"),
        "p25": col(lambda n: n == "25"),
        "p75": col(lambda n: n == "75"),
        "p90": col(lambda n: n == "90"),
    }
    if idx["soc_code"] is None or idx["median"] is None:
        raise ValueError(f"{path.name}/{sheet}: missing Code or Median column")

    rows = []
    for _, r in body.iterrows():
        # ONS stores codes as text with a leading apostrophe, e.g. "'9231"
        code = str(r.iloc[idx["soc_code"]]).strip().lstrip("'")
        desc = str(r.iloc[idx["description"]]).strip() if idx["description"] is not None else ""
        if desc.lower() == "all employees":
            code = "ALL"  # the UK-wide row, used as the benchmark
        elif not re.fullmatch(r"\d{1,4}", code):
            continue  # skip notes and blank rows
        row = {
            "soc_code": code,
            "soc_digits": 0 if code == "ALL" else len(code),
            "description": str(r.iloc[idx["description"]]).strip()
            if idx["description"] is not None
            else None,
        }
        for key in ("n_jobs_thousands", "median", "mean", "p10", "p25", "p75", "p90"):
            row[key] = to_num(r.iloc[idx[key]]) if idx[key] is not None else None
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    year = sys.argv[1] if len(sys.argv) > 1 else "2026"
    raw_dir = Path("data/raw") / year
    files = sorted(raw_dir.rglob("*.xlsx"))
    if not files:
        sys.exit(f"No .xlsx files in {raw_dir}. Run scripts/download.py first.")

    frames = []
    for path in files:
        m = re.search(r"Table 14\.\d+a\s+(.+?)\s+\d{4}\.xlsx$", path.name)
        if not m:
            continue  # skips the 'b' files (CVs) and anything else
        title = re.sub(r"\s+", " ", m.group(1)).strip().lower()
        if title not in MEASURES:
            print(f"  {path.name}: measure not used, skipped")
            continue
        measure = MEASURES[title]
        available = pd.ExcelFile(path).sheet_names
        for sheet, sheet_key in SHEETS.items():
            if sheet not in available:
                print(f"  {path.name}: no '{sheet}' sheet, skipped")
                continue
            df = read_sheet(path, sheet)
            df.insert(0, "sheet", sheet_key)
            df.insert(0, "measure", measure)
            df.insert(0, "year", int(year))
            frames.append(df)
        print(f"Read {measure} from {path.name}")

    if not frames:
        sys.exit("Found workbooks but none matched 'Table 14.<n>a'. Check file names.")
    if sum(len(f) for f in frames) == 0:
        sys.exit("Read the workbooks but found 0 occupation rows. Check the Code column format.")
    out = pd.concat(frames, ignore_index=True)
    out_path = Path("data/clean") / f"ashe_t14_{year}.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_path, index=False)
    print(f"Wrote {len(out):,} rows to {out_path}")

    # Show the ONS title for each job we picked, so a wrong code is obvious.
    jobs = pd.read_csv("config/jobs.csv", dtype={"soc_code": str})
    titles = out[out.soc_code.isin(jobs.soc_code)][["soc_code", "description"]]
    print("\nJob codes check (confirm each title matches the job you meant):")
    for _, j in jobs.iterrows():
        hit = titles[titles.soc_code == j.soc_code].description.unique()
        print(f"  {j.soc_code} {j.short_name:<22} -> {hit[0] if len(hit) else 'NOT FOUND'}")


if __name__ == "__main__":
    main()
