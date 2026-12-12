"""Static preview charts (matplotlib) for the README. These are Python previews of the
analysis; the interactive report is built in Power BI (docs/POWERBI_BUILD_GUIDE.md)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
P, IMG = ROOT / "data" / "processed", ROOT / "images"
ACCENT, GREY, RED, INK = "#1F4E79", "#B8C0C8", "#C0392B", "#1A1A1A"
FOOT = "Source: CFPB Consumer Complaint Database (credit card and bank account extracts, Dec 2011 - Apr 2017). Python preview."

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#888888", "axes.titleweight": "bold",
                     "axes.titlesize": 12, "axes.titlelocation": "left"})


def save(fig, name):
    fig.text(0.01, 0.01, FOOT, fontsize=7, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(IMG / name, dpi=150)
    plt.close(fig)


def monthly():
    m = pd.read_csv(P / "monthly_trend.csv")
    fig, ax = plt.subplots(figsize=(10, 4))
    x = range(len(m))
    ax.plot(x, m.complaints, color=GREY, lw=1.5, label="Complaints per month")
    ax.plot(x, m.rolling_3m_avg, color=ACCENT, lw=2.2, label="Rolling 3-month average")
    ticks = [i for i, v in enumerate(m.year_month) if v.endswith("-01")]
    ax.set_xticks(ticks, [m.year_month[i][:4] for i in ticks])
    ax.set_title("Complaint volume grew 62% from 2013 to 2016, peaking at 4,611 in Sep 2016")
    ax.set_ylabel("Complaints")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "1_monthly_trend.png")


def themes():
    t = pd.read_csv(P / "theme_summary.csv").sort_values("complaints")
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.barh(t.risk_theme, t.complaints, color=[ACCENT if v >= 40000 else GREY for v in t.complaints])
    for i, (v, s, dp) in enumerate(zip(t.complaints, t.share_pct, t.dispute_pct)):
        ax.text(v + 600, i, f"{v:,} ({s}%)  |  disputed {dp}%", va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0, t.complaints.max() * 1.45)
    ax.set_title("Three risk themes make up 77% of complaints")
    ax.set_xlabel("Complaints")
    save(fig, "2_risk_themes.png")


def pareto():
    p = pd.read_csv(P / "issue_pareto.csv").head(15)
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.bar(range(len(p)), p.complaints, color=[ACCENT if c <= 50.1 else GREY for c in p.cumulative_pct])
    ax.set_xticks(range(len(p)), [s if len(s) < 26 else s[:24] + "..." for s in p.issue], rotation=40,
                  ha="right", fontsize=8)
    ax.set_ylabel("Complaints")
    ax2 = ax.twinx()
    ax2.plot(range(len(p)), p.cumulative_pct, color=RED, marker="o", ms=3.5, lw=1.6)
    ax2.axhline(80, color=RED, ls="--", lw=0.8)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("Cumulative % of complaints")
    ax2.spines["right"].set_visible(True)
    ax.set_title("Root cause: 4 of 38 issues drive half of all complaints; 13 issues reach 80%")
    save(fig, "3_issue_pareto.png")


def emerging():
    e = pd.read_csv(P / "emerging_risk_firm.csv")
    e = e[e.year_month >= "2015-01"].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(e.index, e.top_firm_sla_breach_pct, color=RED, lw=2.2, label="Firm with most SLA breaches")
    ax.plot(e.index, e.other_firms_sla_breach_pct, color=GREY, lw=2, label="All other firms")
    ticks = [i for i, v in enumerate(e.year_month) if v.endswith(("-01", "-07"))]
    ax.set_xticks(ticks, [e.year_month[i] for i in ticks], fontsize=8)
    ax.set_ylabel("Late responses (% of complaints)")
    ax.set_title("Emerging risk: one firm's late-response rate went from 4-8% in mid-2016 to 25-78% from Sep 2016")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "4_emerging_risk_sla.png")


def responses():
    r = pd.read_csv(P / "response_outcomes.csv").dropna(subset=["dispute_pct"]).sort_values("dispute_pct")
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.barh(r.response, r.dispute_pct, color=[ACCENT if "relief" in s and "without" not in s else GREY
                                               for s in r.response])
    for i, v in enumerate(r.dispute_pct):
        ax.text(v + 0.4, i, f"{v}%", va="center", fontsize=9)
    ax.set_xlim(0, 30)
    ax.set_xlabel("Customers who disputed the firm's response (%)")
    ax.set_title("Remediation works: relief cuts disputes from 25% to 10-13%")
    save(fig, "5_dispute_by_response.png")


def channels():
    c = pd.read_csv(P / "channel_summary.csv")
    c = c[c.channel != "Unknown"].sort_values("late_routing_pct")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.barh(c.channel, c.late_routing_pct, color=[RED if v >= 10 else GREY for v in c.late_routing_pct])
    for i, (v, n) in enumerate(zip(c.late_routing_pct, c.complaints)):
        ax.text(v + 0.3, i, f"{v}%  (n = {n:,})", va="center", fontsize=9)
    ax.set_xlim(0, 26)
    ax.set_xlabel("Complaints taking more than 7 days to reach the firm (%)")
    ax.set_title("Control gap: post and fax complaints are routed late 2.7-3.2x as often as web")
    save(fig, "6_channel_late_routing.png")


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    for fn in (monthly, themes, pareto, emerging, responses, channels):
        fn()
    print("Saved 6 preview charts to images/")
