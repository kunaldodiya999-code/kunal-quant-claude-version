"""HVN Profile and Heavy Absorption (Pine for Dhan / TradingView charts) and their Python twin."""

from pathlib import Path

import pytest

from indicators.orderflow.orderflow import Bar, absorption, hvn_zones

HERE = Path(__file__).resolve().parents[1] / "indicators" / "orderflow"


def flat(price, n, vol=100.0):
    return [Bar(price, price + 0.5, price - 0.5, price, vol) for _ in range(n)]


def test_hvn_zones_sit_where_most_volume_traded():
    bars = flat(100, 40, 50) + flat(110, 60, 400) + flat(120, 40, 50) + flat(130, 30, 300)
    z = hvn_zones(bars, rows=60, top_n=2)
    assert len(z) >= 2
    assert z[0]["bottom"] <= 110 <= z[0]["top"] and z[0]["volume"] == max(x["volume"] for x in z)
    assert any(x["bottom"] <= 130 <= x["top"] for x in z)
    assert not any(x["bottom"] <= 100 <= x["top"] for x in z)            # thin areas are not HVNs


def test_hvn_needs_volume_above_average():
    assert hvn_zones(flat(100, 50) + flat(101, 50), rows=20, min_mult=3.0) == []


def test_absorption_at_a_low_and_at_a_high():
    base = [Bar(100, 101, 99, 100, 100) for _ in range(25)]
    hammer = Bar(100, 100.5, 96, 100.2, 400)          # 4x volume, long lower wick, close in the upper half
    star = Bar(100, 104, 99.8, 99.9, 400)             # 4x volume, long upper wick, close in the lower half
    quiet = Bar(100, 100.5, 96, 100.2, 150)           # same shape, normal volume
    res = absorption(base + [hammer] + base + [star] + base + [quiet])
    assert (25, "low") in res and (51, "high") in res and len(res) == 2


def test_small_body_at_a_new_low_counts_and_can_be_switched_off():
    base = [Bar(100, 101, 99, 100, 100) for _ in range(25)]
    doji = Bar(98.0, 98.45, 97.6, 98.05, 400)         # new low, tiny body, equal wicks (not a long-wick hammer)
    assert absorption(base + [doji]) == [(25, "low")]
    assert absorption(base + [doji], use_body=False) == []


def test_pine_files_have_the_same_defaults():
    hvn = (HERE / "HVN_Profile.pine").read_text(encoding="utf-8")
    absn = (HERE / "Heavy_Absorption.pine").read_text(encoding="utf-8")
    for text in ('"Price rows", minval=10', "input.int(3, \"Number of HVN zones\"", "input.float(1.5,",
                 "input.float(0.7,", "//@version=6"):
        assert text in hvn
    for text in ("input.int(20, \"Average volume", "input.float(2.5,", "input.float(0.5,", "input.float(0.3,",
                 "input.int(5, \"New low", "label.style_circle", "barstate.isconfirmed", "//@version=6"):
        assert text in absn
    assert "strategy(" not in hvn + absn                        # drawing tools only, never orders


def test_footprint_split_poc_value_area_and_imbalance():
    from indicators.orderflow.orderflow import footprint
    bars = [Bar(100, 101, 99, 100.9, 1000)] * 5 + [Bar(105, 106, 104, 104.1, 300)] * 2   # buying at 100, selling at 105
    fp = footprint(bars, rows=14)
    assert sum(fp["buy"]) + sum(fp["sell"]) == pytest.approx(5 * 1000 + 2 * 300)
    assert fp["val"] <= 100 <= fp["vah"] and 99 <= fp["poc_price"] <= 101
    low_rows = range(0, 4)
    assert sum(fp["buy"][r] for r in low_rows) > sum(fp["sell"][r] for r in low_rows)       # closes near the highs
    by_colour = footprint(bars, rows=14, split="Candle colour")
    assert sum(by_colour["sell"]) == pytest.approx(600)                                    # the red candles only


def test_footprint_pine_never_recolours_candles_and_never_trades():
    s = (HERE / "Footprint_Profile.pine").read_text(encoding="utf-8")
    assert "barcolor(" not in s and "strategy(" not in s
    for text in ('"Visible window", "Profile of"', 'input.timeframe("1"', 'input.int(40, "Price rows"',
                 'input.float(70, "Value area %"', 'input.float(3.0, "Imbalance', "request.security_lower_tf"):
        assert text in s, text
