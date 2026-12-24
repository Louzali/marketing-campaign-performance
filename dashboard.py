"""Build a self-contained interactive HTML dashboard: python dashboard.py"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import kpis
from generate_data import DATA, generate

OUT = Path(__file__).parent / "outputs"


def main() -> Path:
    src = DATA / "campaign_daily.csv"
    if not src.exists():
        DATA.mkdir(exist_ok=True)
        generate().to_csv(src, index=False)
    df = pd.read_csv(src)
    total = kpis.kpis(df, []).iloc[0]
    channel = kpis.kpis(df, ["channel"]).sort_values("roas", ascending=False).reset_index()
    camp = kpis.kpis(df, ["campaign", "channel"]).reset_index()
    target_cpl = float(total.cpl)
    camp = kpis.recommendations(camp, target_cpl).sort_values("cpl")
    trend = kpis.weekly_trend(df)

    cards = make_subplots(rows=1, cols=6, specs=[[{"type": "indicator"}] * 6])
    for i, (label, val, fmt) in enumerate([("Spend", total.spend, "$,.0f"), ("Leads", total.leads, ",.0f"),
                                           ("Cost per lead", total.cpl, "$,.0f"), ("Lead conversion", total.lead_cvr * 100, ".2f"),
                                           ("Won deals", total.won_deals, ",.0f"), ("ROAS", total.roas, ".1f")], start=1):
        cards.add_trace(go.Indicator(mode="number", value=val, title={"text": label}, number={"valueformat": fmt}), 1, i)
    cards.update_layout(height=180, margin=dict(t=40, b=0))

    figs = [
        cards,
        px.bar(channel, x="channel", y=["spend", "won_value"], barmode="group", title="Spend vs won project value by channel"),
        px.scatter(camp, x="cpl", y="roas", size="spend", color="channel", hover_name="campaign",
                   title=f"Campaign efficiency (dashed line = average CPL ${target_cpl:,.0f})").add_vline(x=target_cpl, line_dash="dash"),
        px.line(trend, x="week", y="leads", color="channel", title="Weekly leads by channel"),
        px.funnel(pd.DataFrame({"stage": ["Impressions", "Clicks", "Sessions", "Leads", "Won deals"],
                                "value": [total.impressions, total.clicks, total.sessions, total.leads, total.won_deals]}),
                  x="value", y="stage", title="Funnel"),
    ]
    table = camp[["campaign", "channel", "spend", "leads", "cpl", "lead_cvr", "roas", "recommendation"]].copy()
    table["lead_cvr"] = (table.lead_cvr * 100).round(2).astype(str) + "%"
    for c in ("spend", "cpl"):
        table[c] = table[c].map(lambda v: f"${v:,.0f}")
    table["roas"] = table.roas.round(1)

    OUT.mkdir(exist_ok=True)
    path = OUT / "campaign_dashboard.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write("<html><head><meta charset='utf-8'><title>Campaign Performance</title>"
                "<style>body{font-family:Arial,sans-serif;margin:24px;color:#222}table{border-collapse:collapse;font-size:13px}"
                "td,th{border-bottom:1px solid #ddd;padding:6px 10px;text-align:left}th{background:#1f3b57;color:#fff}</style></head><body>")
        f.write(f"<h1>Campaign Performance, {df.date.min()} to {df.date.max()}</h1>")
        for i, fig in enumerate(figs):
            f.write(fig.to_html(full_html=False, include_plotlyjs="cdn" if i == 0 else False))
        f.write("<h2>Campaign table and budget recommendations</h2>" + table.to_html(index=False) + "</body></html>")
    camp.to_csv(OUT / "campaign_kpis.csv", index=False)
    print(f"Total spend ${total.spend:,.0f}, {int(total.leads)} leads, CPL ${total.cpl:,.0f}, ROAS {total.roas:.1f}")
    print(camp[["campaign", "cpl", "roas", "recommendation"]].to_string(index=False))
    return path


if __name__ == "__main__":
    print("dashboard ->", main())
