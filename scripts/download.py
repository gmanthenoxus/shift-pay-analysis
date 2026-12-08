"""Download ONS ASHE Table 14 (occupation by 4-digit SOC) and unzip it.

Usage: python scripts/download.py [year] [edition]
Defaults to the 2026 provisional release (published 22 Oct 2026).
Data: Office for National Statistics, Open Government Licence v3.
"""
import sys
import zipfile
from pathlib import Path

import requests

BASE = (
    "https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/"
    "earningsandworkinghours/datasets/occupation4digitsoc2010ashetable14/"
    "{year}{edition}/ashetable14{year}{edition}.zip"
)


def main() -> None:
    year = sys.argv[1] if len(sys.argv) > 1 else "2026"
    edition = sys.argv[2] if len(sys.argv) > 2 else "provisional"
    out_dir = Path("data/raw") / year
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"ashetable14{year}{edition}.zip"

    url = BASE.format(year=year, edition=edition)
    print(f"Downloading {url}")
    resp = requests.get(url, timeout=120, headers={"User-Agent": "shift-pay-analysis"})
    resp.raise_for_status()
    zip_path.write_bytes(resp.content)
    print(f"Saved {zip_path} ({len(resp.content) / 1e6:.1f} MB)")

    with zipfile.ZipFile(zip_path) as z:
        z.extractall(out_dir)
        print(f"Extracted {len(z.namelist())} files into {out_dir}")


if __name__ == "__main__":
    main()
