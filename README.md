# Shift pay analysis

How much does a UK shift worker actually keep from an extra hour, and how many hours does it take to reach the median full-time take-home?

I work security shifts. Overtime always looks like the way forward. This project checks whether the numbers agree, for security guards and four other frontline shift jobs.

## Questions

1. **Base rate gap.** How far above the National Living Wage (GBP 12.71/hr from April 2026) does each job's base hourly pay sit?
2. **Hours dependence.** What share of weekly pay comes from overtime rather than the base rate?
3. **Real value of the extra hour.** Out of each GBP 1 of overtime, how much is left after income tax, NI and, for claimants, the Universal Credit taper?

## Data

| Source | Licence |
| --- | --- |
| ONS Annual Survey of Hours and Earnings (ASHE), Table 14: occupation by 4-digit SOC 2020, 2026 provisional | Open Government Licence v3 |
| HMRC rates and thresholds for employers 2026 to 2027 | Open Government Licence v3 |
| Universal Credit (Earnings Taper) Regulations, SI 2021/1283 | Open Government Licence v3 |

Contains public sector information licensed under the Open Government Licence v3.0.

**Limit:** ASHE's public tables don't split out shift premiums (they only exist in the secure-access microdata). Premiums are modelled as scenarios, not measured.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download.py            # ONS Table 14, 2026 provisional -> data/raw/2026
python scripts/ingest.py              # workbooks -> data/clean/ashe_t14_2026.csv
python scripts/run_sql.py sql/01_base_rate_vs_nlw.sql
python scripts/run_sql.py sql/02_overtime_vs_long_basic_hours.sql
python scripts/run_sql.py sql/03_value_of_an_extra_hour.sql
python scripts/charts.py              # -> charts/*.png
```

## Layout

| Path | What it is |
| --- | --- |
| `scripts/download.py` | Fetches and unzips the ONS release |
| `scripts/ingest.py` | Reads the messy ONS workbooks into one tidy CSV. Suppressed cells stay blank |
| `scripts/run_sql.py` | Runs a SQL file with DuckDB against the clean CSV and the config tables |
| `sql/` | One query per question |
| `config/jobs.csv` | The five jobs and their SOC 2020 codes |
| `config/rates_2026_27.csv` | Tax, NI, NLW and UC rates, with sources |
| `tests/make_fixture.py` | Builds a fake workbook in the ONS layout to test ingest offline |

## Status

- [x] Download and ingest
- [x] Q1 query: base rate vs NLW
- [x] Q2 query: overtime share of pay vs long basic hours
- [x] Q3 query: net value of an extra hour, hours to match the UK median week
- [x] Charts
- [ ] Write-up

Built by Moses Gana (Noxus).
