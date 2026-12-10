# What an extra hour is really worth

How much does a UK shift worker actually keep from an extra hour, and how far is a typical shift job from a typical UK week?

I work security. When money is tight, the advice is always "pick up more shifts". This repo checks what that advice is worth for security guards and four other shift jobs, using the government's own 2026 pay survey.

**Read the interactive report:** [gmanthenoxus.github.io/#/analysis/shift-pay](https://gmanthenoxus.github.io/#/analysis/shift-pay)

## What I found

All figures are full-time employees, April 2026.

| Finding | Number |
| --- | --- |
| Lowest-paid 1 in 10 guards earn | £12.95/hr, 24p above the £12.71 minimum wage |
| Longest-working 1 in 10 guards are contracted for | 55 basic hours a week |
| Share of guard pay that comes from overtime | 3% |
| One extra guard hour (£15.32) after tax and NI | £11.03 |
| The same hour on Universal Credit | £4.96 |
| Extra hours a guard needs to match the UK typical week (£811) | 8.3 |

## Sources

| Source | What it gives | Licence |
| --- | --- | --- |
| [ONS ASHE Table 14, 2026 provisional](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/occupation4digitsoc2010ashetable14/2026provisional) | Pay and hours by job (4-digit SOC 2020) | Open Government Licence v3 |
| [HMRC rates and thresholds 2026 to 2027](https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2026-to-2027) | Income tax, NI, National Living Wage | Open Government Licence v3 |
| [GOV.UK: how wages affect Universal Credit](https://www.gov.uk/universal-credit/how-your-wages-affect-your-payments) | 55p clawback per £1 earned | Open Government Licence v3 |
| [SOC 2020 Volume 1](https://www.ons.gov.uk/methodology/classificationsandstandards/standardoccupationalclassificationsoc/soc2020/soc2020volume1structureanddescriptionsofunitgroups) | Job codes | Open Government Licence v3 |

Contains public sector information licensed under the Open Government Licence v3.0.

## Reproduce it

You need Python 3.10+ and about 10 MB of disk. Every step reads the previous step's output, so run them in order.

```bash
git clone https://github.com/gmanthenoxus/shift-pay-analysis.git
cd shift-pay-analysis
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

| Step | Command | What it does | Output |
| --- | --- | --- | --- |
| 1. Download | `python scripts/download.py` | Fetches the ONS Table 14 zip (2026 provisional) and unzips it | `data/raw/2026/*.xlsx` (gitignored) |
| 2. Clean | `python scripts/ingest.py` | Reads the ONS workbooks into one tidy table. Suppressed cells stay blank. Prints the ONS title for each job code so you can check them | `data/clean/ashe_t14_2026.csv` |
| 3. Query | `python scripts/run_sql.py sql/01_base_rate_vs_nlw.sql` | Base pay vs minimum wage | `data/clean/01_base_rate_vs_nlw_2026.csv` |
| | `python scripts/run_sql.py sql/02_overtime_vs_long_basic_hours.sql` | Overtime share vs long basic hours | `data/clean/02_..._2026.csv` |
| | `python scripts/run_sql.py sql/03_value_of_an_extra_hour.sql` | Value of an extra hour, hours to match the UK typical week | `data/clean/03_..._2026.csv` |
| 4. Chart | `python scripts/charts.py` | Draws the four charts | `charts/*.png` |

Your numbers should match the table above exactly. If they don't, ONS may have revised the release (the 2026 figures are provisional and get revised a year later). Run `python scripts/download.py 2026 revised` once the revised edition is out.

To test the cleaning step without downloading anything, `python tests/make_fixture.py data/raw/2026` builds a fake workbook in the ONS layout (made-up numbers).

## How the numbers work

- "Typical" means the median: half earn more, half earn less. ONS prefers it to the average because a few high earners drag averages up.
- Tax and NI use the 2026/27 rules for England, Wales and NI. Scotland's bands differ and aren't modelled.
- The extra hour is valued at the job's median gross hourly rate. Overtime in these jobs adds pennies (query 2), so this is close to what an extra hour actually pays.
- The Universal Credit figure applies to someone already earning above their work allowance. Pension and student loan are left out.
- Data quirks and every judgement call are written up in [docs/DATA-NOTES.md](docs/DATA-NOTES.md).

## Limits

- ASHE's public tables don't split out night or weekend premiums. Those sit inside "normal" pay here.
- ONS rates the guard overtime figures as lower precision (11 to 17% margin of error).
- Job counts in ASHE are indicative only. I don't use them for any finding.

## Layout

| Path | What it is |
| --- | --- |
| `scripts/download.py` | Fetches and unzips the ONS release |
| `scripts/ingest.py` | ONS workbooks to one tidy CSV |
| `scripts/run_sql.py` | Runs a SQL file with DuckDB against the clean CSV and the config tables |
| `scripts/charts.py` | Draws the charts from the query outputs |
| `sql/` | One query per question, commented |
| `config/jobs.csv` | The five jobs and their SOC 2020 codes |
| `config/rates_2026_27.csv` | Tax, NI, NLW and UC rates, each with its source |
| `docs/DATA-NOTES.md` | ONS quirks and judgement calls |
| `tests/make_fixture.py` | Fake ONS workbook for offline testing |

Built by Moses Gana (Noxus). Questions or a different read of the numbers: [LinkedIn](https://www.linkedin.com/in/mosesgana01/).
