"""Python twin of HVN_Profile.pine and Heavy_Absorption.pine (same rules and defaults, so they can be tested)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class Bar:
    open: float
    high: float
    low: float
    close: float
    volume: float


def profile(bars: Sequence[Bar], rows: int = 60) -> tuple[float, float, list[float]]:
    lo, hi = min(b.low for b in bars), max(b.high for b in bars)
    step = (hi - lo) / rows
    vols = [0.0] * rows
    for b in bars:
        a = min(rows - 1, int(math.floor((b.low - lo) / step)))
        z = min(rows - 1, int(math.floor((b.high - lo) / step)))
        for r in range(a, z + 1):
            vols[r] += (b.volume or 0.0) / (z - a + 1)
    return lo, step, vols


def hvn_zones(bars: Sequence[Bar], rows: int = 60, top_n: int = 3, min_mult: float = 1.5, gap_rows: int = 3,
              zone_share: float = 0.7) -> list[dict]:
    """The HVN zones exactly as HVN_Profile.pine picks them: strongest rows first, gap_rows apart."""
    lo, step, vols = profile(bars, rows)
    avg = sum(vols) / rows
    picked: list[int] = []
    for _ in range(top_n):
        best, best_v = -1, 0.0
        for r, v in enumerate(vols):
            if all(abs(p - r) >= gap_rows for p in picked) and v >= avg * min_mult and v > best_v:
                best, best_v = r, v
        if best >= 0:
            picked.append(best)
    zones = []
    for p in picked:
        top = bot = p
        while top + 1 < rows and vols[top + 1] >= vols[p] * zone_share:
            top += 1
        while bot - 1 >= 0 and vols[bot - 1] >= vols[p] * zone_share:
            bot -= 1
        zones.append({"bottom": lo + step * bot, "top": lo + step * (top + 1), "volume": sum(vols[bot:top + 1])})
    return zones


def absorption(bars: Sequence[Bar], length: int = 20, mult: float = 2.5, wick_min: float = 0.5,
               use_body: bool = True, body_max: float = 0.3, swing_len: int = 5) -> list[tuple[int, str]]:
    """(index, 'low' / 'high') of every heavy-absorption candle, as Heavy_Absorption.pine marks them."""
    out = []
    for i in range(max(length, swing_len) + 1, len(bars)):
        b = bars[i]
        avg = sum(x.volume for x in bars[i - length:i]) / length
        rng = b.high - b.low
        if rng <= 0 or avg <= 0 or b.volume / avg < mult:
            continue
        body = abs(b.close - b.open)
        lw, uw = min(b.open, b.close) - b.low, b.high - max(b.open, b.close)
        new_low = b.low <= min(x.low for x in bars[i - swing_len:i])
        new_high = b.high >= max(x.high for x in bars[i - swing_len:i])
        if (lw >= rng * wick_min and b.close >= b.low + rng * 0.5) or \
                (use_body and body <= rng * body_max and new_low and lw >= uw):
            out.append((i, "low"))
        elif (uw >= rng * wick_min and b.close <= b.high - rng * 0.5) or \
                (use_body and body <= rng * body_max and new_high and uw > lw):
            out.append((i, "high"))
    return out


__all__ = ["Bar", "absorption", "hvn_zones", "profile"]
