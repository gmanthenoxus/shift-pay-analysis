"""Build a fake ASHE Table 14.5a workbook shaped like the ONS one, for testing ingest.
The numbers are made up. Usage: python tests/make_fixture.py <out_dir>"""
import sys
from pathlib import Path

import pandas as pd

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
header = ["Description", "Code", "Number of jobs (thousand)", "Median", "Annual percentage change",
          "Mean", "Annual percentage change", "10", "20", "25", "30", "40", "60", "70", "75", "80", "90"]
rows = [
    ["All employees", None, 27000, 18.0, 5, 22.0, 5] + [10] * 10,
    ["   Security guards and related occupations", "9231", 140, 13.10, 4, 13.9, 4, 12.71, 12.8, 12.9, 13.0, 13.05, 13.3, 13.6, 13.8, 14.0, 15.2],
    ["   Care workers and home carers", "6135", 600, 13.0, 4, 13.4, 4, 12.71, 12.75, 12.8, 12.85, 12.9, 13.2, 13.4, 13.5, 13.7, 14.3],
    ["   Nursing auxiliaries and assistants", "6131", 300, 14.2, 4, 14.6, 4, "x", 13.2, 13.4, 13.6, 13.9, 14.5, 14.9, 15.1, 15.4, 16.2],
    ["   Warehouse operatives", "9252", 350, 13.4, 4, 13.9, 4, 12.71, 12.8, 12.9, 13.0, 13.2, 13.6, 13.9, 14.1, 14.4, 15.3],
    ["   Large goods vehicle drivers", "8211", 250, 16.8, 4, 17.2, 4, 13.5, 14.2, 14.6, 15.0, 15.9, 17.6, 18.4, 18.9, 19.4, 21.0],
    ["Notes: x = unreliable", None] + [None] * 15,
]
path = out / "PROV - Occupation SOC20 (4) Table 14.5a   Hourly pay - Excluding overtime 2026.xlsx"
with pd.ExcelWriter(path) as w:
    for sheet in ["All", "Male", "Full-Time", "Part-Time"]:
        top = [["Table 14.5a Hourly pay - Excluding overtime (GBP)"] + [None] * 16, [None] * 17, [None] * 17]
        pd.DataFrame(top + [header] + rows).to_excel(w, sheet_name=sheet, header=False, index=False)
print(f"Wrote {path}")
