"""Draw the four charts from the query results in data/clean/.

Run the three SQL files with scripts/run_sql.py first.
Writes PNGs to charts/ (1600x1000, readable on LinkedIn and the site).
Security guards are highlighted; the other jobs stay grey so the eye goes
to one line at a time.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

YEAR = 2026
OUT = Path("charts")
OUT.mkdir(exist_ok=True)

ACCENT = "#257de0"   # security guards
GREY = "#9c9c9c"     # other jobs
INK = "#191919"
INK_2 = "#666666"
RULE = "#e3e3e3"
SOURCE = "Source: ONS ASHE 2026 provisional, Table 14, full-time employees. HMRC 2026/27 rates. Analysis: Moses Gana (Noxus)"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 13,
    "axes.edgecolor": RULE,
    "axes.labelcolor": INK_2,
    "xtick.color": INK_2,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
})


def load(stem: str) -> pd.DataFrame:
    return pd.read_csv(f"data/clean/{stem}_{YEAR}.csv", dtype={"soc_code": str})


def frame(title: str, subtitle: str):
    fig, ax = plt.subplots(figsize=(10, 6.25), dpi=160)
    fig.subplots_adjust(left=0.30, right=0.95, top=0.80, bottom=0.14)
    fig.text(0.03, 0.94, title, fontsize=19, fontweight="bold", color=INK, ha="left")
    fig.text(0.03, 0.885, subtitle, fontsize=12.5, color=INK_2, ha="left")
    fig.text(0.03, 0.03, SOURCE, fontsize=9, color=INK_2, ha="left")
    ax.grid(axis="x", color=RULE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    return fig, ax


def colour(job: str) -> str:
    return ACCENT if job == "Security guards" else GREY


def chart_1_base_pay():
    d = load("01_base_rate_vs_nlw").sort_values("median_hourly")
    nlw = 12.71
    fig, ax = frame(
        "Bottom 10% pay sits within 30p of the minimum wage",
        "In four of five shift jobs. Base hourly pay excl. overtime, full-time, April 2026",
    )
    y = range(len(d))
    for i, r in zip(y, d.itertuples()):
        c = colour(r.job)
        ax.plot([r.p10_hourly, r.median_hourly], [i, i], color=c, linewidth=2, solid_capstyle="round")
        ax.scatter([r.p10_hourly], [i], s=70, color="white", edgecolor=c, linewidth=2, zorder=3)
        ax.scatter([r.median_hourly], [i], s=70, color=c, edgecolor="white", linewidth=2, zorder=3)
        ax.text(r.median_hourly + 0.12, i, f"£{r.median_hourly:.2f}", va="center", fontsize=11.5, color=INK)
        ax.text(r.p10_hourly - 0.12, i, f"£{r.p10_hourly:.2f}", va="center", ha="right", fontsize=11.5, color=INK_2)
    ax.axvline(nlw, color=INK, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(nlw, len(d) - 0.35, " National Living Wage £12.71", fontsize=11, color=INK, va="bottom")
    ax.set_yticks(list(y), d.job)
    ax.set_xlim(11.6, 18)
    ax.set_ylim(-0.6, len(d) - 0.1)
    ax.set_xlabel("£ per hour   (hollow dot = bottom 10%, filled dot = median)")
    fig.savefig(OUT / "01_base_pay_vs_nlw.png")
    plt.close(fig)


def chart_2_hours():
    d = load("02_overtime_vs_long_basic_hours")
    d = d[d.soc_code != "ALL"].sort_values("p90_basic_hours")
    fig, ax = frame(
        "Guards' long weeks are basic hours, not overtime",
        "Basic paid hours per week, full-time, April 2026. Overtime share of pay in brackets",
    )
    y = range(len(d))
    for i, r in zip(y, d.itertuples()):
        c = colour(r.job)
        ax.plot([r.median_basic_hours, r.p90_basic_hours], [i, i], color=c, linewidth=2, solid_capstyle="round")
        ax.scatter([r.median_basic_hours], [i], s=70, color="white", edgecolor=c, linewidth=2, zorder=3)
        ax.scatter([r.p90_basic_hours], [i], s=70, color=c, edgecolor="white", linewidth=2, zorder=3)
        ax.text(r.p90_basic_hours + 0.5, i, f"{r.p90_basic_hours:.0f} hrs", va="center", fontsize=11.5, color=INK)
    ax.axvline(37.5, color=INK, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(37.5, len(d) - 0.35, " Standard 37.5-hour week", fontsize=11, color=INK, va="bottom")
    labels = [f"{r.job}  ({r.overtime_share_of_pay_pct:.0f}%)" for r in d.itertuples()]
    ax.set_yticks(list(y), labels)
    ax.set_xlim(34, 60)
    ax.set_ylim(-0.6, len(d) - 0.1)
    ax.set_xlabel("Basic paid hours per week   (hollow dot = median, filled dot = top 10%)")
    fig.savefig(OUT / "02_long_basic_hours.png")
    plt.close(fig)


def chart_3_extra_hour():
    d = load("03_value_of_an_extra_hour")
    g = d[d.soc_code == "9231"].iloc[0]
    steps = [
        ("Gross pay for\nthe hour", g.hourly_gross, INK_2),
        ("After income tax\nand NI", g.net_per_extra_hour, ACCENT),
        ("After tax, NI and\nUniversal Credit taper", g.net_per_extra_hour_on_uc, ACCENT),
    ]
    fig, ax = plt.subplots(figsize=(10, 6.25), dpi=160)
    fig.subplots_adjust(left=0.08, right=0.95, top=0.80, bottom=0.18)
    fig.text(0.03, 0.94, "An extra security hour is worth £4.96 on UC",
             fontsize=19, fontweight="bold", color=INK, ha="left")
    fig.text(0.03, 0.885, "What a security guard keeps from one more hour at the median rate, 2026/27 tax year",
             fontsize=12.5, color=INK_2, ha="left")
    fig.text(0.03, 0.03, SOURCE + "\nUC: claimants already earning above their work allowance. Ignores pension and student loan.",
             fontsize=9, color=INK_2, ha="left")
    ax.spines["bottom"].set_color(RULE)
    ax.set_yticks([])
    for i, (label, val, c) in enumerate(steps):
        ax.bar(i, val, width=0.55, color=c)
        ax.text(i, val + 0.3, f"£{val:.2f}", ha="center", fontsize=17, fontweight="bold", color=INK)
    lost_tax = g.hourly_gross - g.net_per_extra_hour
    lost_uc = g.net_per_extra_hour - g.net_per_extra_hour_on_uc
    ax.text(0.5, g.net_per_extra_hour + 1.6, f"−£{lost_tax:.2f}", ha="center", fontsize=12, color=INK_2)
    ax.text(1.5, g.net_per_extra_hour_on_uc + 1.6, f"−£{lost_uc:.2f}", ha="center", fontsize=12, color=INK_2)
    ax.set_xticks(range(3), [s[0] for s in steps], fontsize=12)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, g.hourly_gross * 1.2)
    fig.savefig(OUT / "03_value_of_an_extra_hour.png")
    plt.close(fig)


def chart_4_hours_to_median():
    d = load("03_value_of_an_extra_hour")
    d = d[d.soc_code != "ALL"].sort_values("extra_hours_to_match_uk_median")
    fig, ax = frame(
        "Most of these jobs need 8 to 16 more hours a week",
        "Extra hours at each job's median rate to reach the UK median full-time week (£811 gross)",
    )
    y = range(len(d))
    for i, r in zip(y, d.itertuples()):
        v = r.extra_hours_to_match_uk_median
        ax.barh(i, v, height=0.55, color=colour(r.job))
        if v >= 0:
            ax.text(v + 0.25, i, f"+{v:.1f} hrs", va="center", fontsize=11.5, color=INK)
        else:
            ax.text(0.25, i, f"{v:.1f} hrs: already above, on {r.median_weekly_hours:.0f}-hour weeks",
                    va="center", fontsize=11.5, color=INK)
    ax.axvline(0, color=INK, linewidth=1)
    ax.set_yticks(list(y), d.job)
    ax.set_xlim(-4, 20)
    ax.set_xlabel("Extra hours per week")
    fig.savefig(OUT / "04_hours_to_match_uk_median.png")
    plt.close(fig)


if __name__ == "__main__":
    chart_1_base_pay()
    chart_2_hours()
    chart_3_extra_hour()
    chart_4_hours_to_median()
    print(f"Wrote 4 charts to {OUT}/")
