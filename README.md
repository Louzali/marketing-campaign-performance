# Marketing Campaign Performance Analysis

Analyses six months of B2B marketing campaigns for a firm selling to architects, developers and interior designers. Daily ad-platform data (spend, impressions, clicks) is joined with web-analytics sessions and CRM outcomes (leads, won projects) to show which channels and campaigns bring business, not just clicks.

## What it produces

`outputs/campaign_dashboard.html`: a self-contained interactive dashboard (open it in any browser):
- KPI cards: spend, leads, cost per lead, lead conversion rate, won deals, ROAS
- Spend vs won project value by channel
- Campaign efficiency scatter (CPL vs ROAS, sized by spend) against the average CPL
- Weekly leads by channel
- Full-funnel view from impressions to won deals
- Campaign table with a budget recommendation for each (scale / keep / review)

`outputs/campaign_kpis.csv`: the campaign-level KPI table for Power BI or a spreadsheet.

## KPIs

CTR, CPC, engagement rate, lead conversion rate, cost per lead, lead-to-win rate, ROAS. Ratios are always computed from summed components (total spend / total leads), never by averaging daily ratios, which would weight a day with one lead the same as a day with fifty.

## Run it

```bash
pip install -r requirements.txt
python generate_data.py   # sample data
python dashboard.py
pytest -q
```

## Stack

Python, pandas, Plotly, digital marketing analytics (GA4-style metrics), pytest
