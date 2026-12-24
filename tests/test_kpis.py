import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kpis  # noqa: E402


def df():
    return pd.DataFrame({"channel": ["A", "A", "B"], "spend": [100.0, 300.0, 50.0], "impressions": [10_000, 30_000, 1_000],
                         "clicks": [100, 100, 50], "sessions": [90, 90, 45], "engaged_sessions": [45, 45, 30],
                         "leads": [9, 1, 5], "won_deals": [1, 0, 1], "won_value": [2_000.0, 0.0, 500.0]})


def test_ratios_use_summed_components():
    k = kpis.kpis(df(), ["channel"]).loc["A"]
    assert k.ctr == pytest.approx(200 / 40_000)
    assert k.cpl == pytest.approx(40.0)          # 400 / 10, not mean(100/9, 300/1)
    assert k.roas == pytest.approx(5.0)


def test_recommendations():
    camp = kpis.kpis(df(), ["channel"]).reset_index()
    rec = kpis.recommendations(camp, target_cpl=20).set_index("channel").recommendation
    assert rec["B"].startswith("Scale")
    assert rec["A"].startswith("Keep")
