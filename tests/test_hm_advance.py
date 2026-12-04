"""HM advance system (Hilega-Milega based) - Pine file and its Python twin."""

import math
from pathlib import Path

import pytest

from indicators.hm_advance.hm import bar_colour, divergences, ema, price_for, rsi_parts, state, wma

PINE = Path(__file__).resolve().parents[1] / "indicators" / "hm_advance" / "HM_Advance_System.pine"


def wave(n=200):
    return [100 + 5 * math.sin(i / 6) + 0.05 * i for i in range(n)]


def test_reverse_rsi_gives_the_price_that_hits_the_level():
    closes = wave()
    for level in (80, 60, 50, 40, 20):
        r, up, dn = rsi_parts(closes)
        p = price_for(level, closes[-1], up[-1], dn[-1])
        r2, _, _ = rsi_parts(closes + [p])
        assert r2[-1] == pytest.approx(level, abs=1e-6)


def test_averages_match_tradingview_definitions():
    assert wma([1.0, 2.0, 3.0], 3)[-1] == pytest.approx((1 + 4 + 9) / 6)
    e = ema([1.0, 2.0, 3.0, 4.0], 3)
    assert e[2] == pytest.approx(2.0) and e[3] == pytest.approx(4 * 0.5 + 2 * 0.5)
    r, _, _ = rsi_parts([float(i) for i in range(1, 30)])
    assert r[-1] == pytest.approx(100.0)                      # only rises -> RSI 100


def test_states_and_candle_colours():
    assert state(65, 60, 55) == "bull" and state(35, 40, 45) == "bear" and state(50, 55, 45) == "mixed"
    assert bar_colour("RSI 50 & HM crossover", 55, 52, 50) == "bull"
    assert bar_colour("RSI 50 & HM crossover", 45, 47, 50) == "bear"
    assert bar_colour("RSI 50 & HM crossover", 55, 47, 50) == "weak"
    assert bar_colour("RSI, EMA & WMA crossover", 48, 52, 50) == "weak"
    assert bar_colour("Off", 55, 52, 50) == "off"


def test_regular_bullish_divergence_found():
    # price makes a lower low while the RSI makes a higher low
    rsi = [50.0] * 10 + [30, 28, 25, 28, 30] + [50.0] * 12 + [35, 33, 31, 33, 35] + [50.0] * 12
    lows = [100.0] * 10 + [96, 95, 94, 95, 96] + [100.0] * 12 + [95, 94, 92, 94, 95] + [100.0] * 12
    found = divergences(rsi, [x + 1 for x in lows], lows, left=3, right=3)
    assert (29, "Bull") in found


def test_pine_has_the_owner_defaults_and_no_orders():
    s = PINE.read_text(encoding="utf-8")
    for text in ('indicator("HM advance system"', 'input.timeframe("15"', 'input.int(9, "RSI"', 'input.int(3, "EMA"',
                 'input.int(21, "WMA"', 'input.int(21, "VWMA"', 'input.float(60, "Upper"', 'input.float(40, "Lower"',
                 'input.int(5, "Previous day\'s candles to add"', 'input.int(30, "N (when',  'STYLE_TIME = "Like the original (1 bar each)"', 'input.string(STYLE_TIME, "HTF candle style"', 'xloc=xloc.bar_time', 'input.session("0915-1530"', 'box.new(xL, bodyTop, xR, bodyBot', 'gapCol = input.color(#000000', 'colDivText = input.color(color.white', 'input.int(9, "Gap',
                 'input.int(100, "Bull / Bear tag opacity %"', 'colHidBull = input.color(#00e676', 'colHidBear = input.color(#ff1744',
                 'colHtfMix = input.color(#c8ccd4', 'input.int(50, "H Bull / H Bear tag opacity %"',
                 'input.int(9, "Pivot right"', 'input.int(60, "Bars between pivots', "force_overlay=true",
                 '"RSI 50 & HM crossover", "Colour the price candles by"', "Fill opacity %", "Line opacity %",
                 '"H Bull"', '"H Bear"', "//@version=6"):
        assert text in s, text
    assert "strategy(" not in s


def test_owner_defaults_3_dec_no_status_line_inputs_no_price_scale_labels():
    import re
    s = PINE.read_text(encoding="utf-8")
    inputs = [ln for ln in s.splitlines() if re.match(r"^\w+ = input\.\w+\(", ln)]
    assert inputs and all("display=display.none" in ln for ln in inputs)
    plots = [ln for ln in s.splitlines() if re.match(r"^(p\w+ = )?plot(shape)?\(", ln)]
    assert plots and all("display.all - display.price_scale" in ln for ln in plots)


def test_no_zero_width_candle_boxes():
    # 3 Dec 2026: a zero-width box with a thick border drew huge overlapping blocks on the owner's chart
    s = PINE.read_text(encoding="utf-8")
    assert "box.new(xm, bodyTop, xm, bodyBot" not in s


def test_future_bar_times_follow_market_hours_python_mirror():
    # mirror of the Pine nextBar(): 3-minute bars, 09:15-15:30, weekends skipped
    from datetime import datetime, timedelta
    def next_bar(t, step=timedelta(minutes=3)):
        n = t + step
        close = n.replace(hour=15, minute=30)
        if n + step > close:
            d = n.replace(hour=9, minute=15) + timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
            return d
        return n
    fri = datetime(2026, 12, 4, 15, 21)
    assert next_bar(fri) == datetime(2026, 12, 4, 15, 24)
    assert next_bar(datetime(2026, 12, 4, 15, 24)) == datetime(2026, 12, 4, 15, 27)
    assert next_bar(datetime(2026, 12, 4, 15, 27)) == datetime(2026, 12, 7, 9, 15)     # Friday close -> Monday


def test_xloc_is_never_a_variable():
    # 3 Dec 2026: "xloc=xm0" (a variable) did not compile on the owner's chart; xloc must be a fixed value
    import re
    s = PINE.read_text(encoding="utf-8")
    for m in re.finditer(r"xloc\s*=\s*([\w.]+)", s):
        assert m.group(1) in ("xloc.bar_time", "xloc.bar_index"), m.group(0)


ORIG = Path(__file__).resolve().parents[1] / "indicators" / "hm_advance" / "Hilega_Milega_Advance.pine"


def test_hilega_milega_advance_follows_the_original_pictures():
    import re
    s = ORIG.read_text(encoding="utf-8")
    assert 'indicator("Hilega Milega Advance"' in s and "strategy(" not in s
    assert 'input.string("RSI vs its EMA", "RSI line and fill colour"' in s            # colour by RSI vs EMA 3
    assert "fill(pRsi, pMid, color=bull ?" in s                                         # fill follows the line colour
    assert 'bcMode = input.string("Off"' in s                                          # candles not recoloured
    assert 'colHidBull = input.color(color.white' in s and 'colDivText = input.color(color.black' in s
    assert "sigUp = ta.crossover(rsi, emaR)" in s and "force_overlay=true" in s
    assert "lvl50 = close + (d - u) * (rsiLen - 1)" in s and 'colHtfMid = input.color(color.black' in s
    for m in re.finditer(r"xloc\s*=\s*([\w.]+)", s):
        assert m.group(1) in ("xloc.bar_time", "xloc.bar_index")
    assert "box.new(xm, bodyTop, xm, bodyBot" not in s
    inputs = [ln for ln in s.splitlines() if re.match(r"^\w+ = input\.\w+\(", ln)]
    assert all("display=display.none" in ln for ln in inputs)


def test_rsi_50_price_line_is_the_reverse_rsi_at_50():
    closes = wave()
    r, up, dn = rsi_parts(closes)
    lvl = closes[-1] + (dn[-1] - up[-1]) * (9 - 1)
    assert lvl == pytest.approx(price_for(50, closes[-1], up[-1], dn[-1]))
    r2, _, _ = rsi_parts(closes + [lvl])
    assert r2[-1] == pytest.approx(50, abs=1e-6)
