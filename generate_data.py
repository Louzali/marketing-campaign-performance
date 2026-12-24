"""Daily campaign data as exported from ad platforms joined with web analytics (GA4-style) conversions."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"
CAMPAIGNS = [
    # (campaign, channel, daily budget, ctr, cvr, avg project value of a won lead)
    ("Brand search", "Paid Search", 120, 0.060, 0.050, 9_000),
    ("Generic search - architects", "Paid Search", 200, 0.030, 0.020, 9_000),
    ("LinkedIn - developers", "Paid Social", 250, 0.006, 0.020, 22_000),
    ("LinkedIn - interior designers", "Paid Social", 150, 0.007, 0.015, 8_000),
    ("Instagram - project showcase", "Paid Social", 90, 0.009, 0.004, 6_000),
    ("Display retargeting", "Display", 60, 0.003, 0.010, 7_000),
    ("Newsletter", "Email", 25, 0.035, 0.012, 10_000),
    ("Trade publication", "Sponsorship", 140, 0.002, 0.015, 16_000),
]


def generate(seed: int = 5) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for d in pd.date_range("2025-07-01", "2025-12-31"):
        weekday = d.day_of_week < 5
        for name, channel, budget, ctr, cvr, value in CAMPAIGNS:
            spend = budget * rng.uniform(0.8, 1.1) * (1 if weekday else 0.5)
            cpm = {"Paid Search": 45, "Paid Social": 30, "Display": 4, "Email": 12, "Sponsorship": 25}[channel]
            impressions = int(spend / cpm * 1000)
            clicks = rng.binomial(impressions, ctr)
            sessions = int(clicks * rng.uniform(0.85, 0.95))
            leads = rng.binomial(sessions, cvr)
            won = rng.binomial(leads, 0.05)
            rows.append({"date": d.date(), "campaign": name, "channel": channel, "spend": round(spend, 2),
                         "impressions": impressions, "clicks": clicks, "sessions": sessions,
                         "engaged_sessions": int(sessions * rng.uniform(0.45, 0.7)), "leads": leads,
                         "won_deals": won, "won_value": float(won * value * rng.uniform(0.7, 1.3))})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    df = generate()
    df.to_csv(DATA / "campaign_daily.csv", index=False)
    print(f"{len(df):,} rows -> data/campaign_daily.csv")
