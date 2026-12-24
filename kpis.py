"""Marketing KPIs. Ratios are always computed from summed components, never averaged."""
import pandas as pd

SUMS = ["spend", "impressions", "clicks", "sessions", "engaged_sessions", "leads", "won_deals", "won_value"]


def kpis(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    g = df.groupby(by)[SUMS].sum() if by else df[SUMS].sum().to_frame().T
    out = g.copy()
    out["ctr"] = g.clicks / g.impressions
    out["cpc"] = g.spend / g.clicks
    out["engagement_rate"] = g.engaged_sessions / g.sessions
    out["lead_cvr"] = g.leads / g.sessions
    out["cpl"] = g.spend / g.leads
    out["win_rate"] = g.won_deals / g.leads
    out["roas"] = g.won_value / g.spend
    return out.replace([float("inf")], float("nan")).round(4)


def recommendations(camp: pd.DataFrame, target_cpl: float) -> pd.DataFrame:
    """Simple budget guidance: scale campaigns that beat the CPL target with a healthy ROAS, review the rest."""
    c = camp.copy()

    def advise(r):
        if r.cpl <= target_cpl and r.roas >= 3:
            return "Scale: below target CPL with strong return"
        if r.cpl <= target_cpl:
            return "Keep: efficient lead cost, watch lead quality"
        if r.roas >= 3:
            return "Keep: expensive leads but they convert to high-value projects"
        return "Review: above target CPL and weak return"

    c["recommendation"] = c.apply(advise, axis=1)
    return c


def weekly_trend(df: pd.DataFrame) -> pd.DataFrame:
    d = df.assign(week=pd.to_datetime(df.date).dt.to_period("W").dt.start_time)
    return kpis(d, ["week", "channel"]).reset_index()
