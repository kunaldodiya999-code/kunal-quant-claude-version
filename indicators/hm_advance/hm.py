"""Python twin of HM_Advance_System.pine: the same RSI, averages, states, reverse-RSI price and divergences."""

from __future__ import annotations

from typing import Optional, Sequence


def rma(values: Sequence[float], n: int) -> list[Optional[float]]:
    """TradingView ta.rma: seeded with the simple average of the first n values."""
    out: list[Optional[float]] = []
    cur = None
    for i, v in enumerate(values):
        if i + 1 < n:
            out.append(None)
            continue
        cur = sum(values[i + 1 - n:i + 1]) / n if cur is None else (cur * (n - 1) + v) / n
        out.append(cur)
    return out


def rsi_parts(closes: Sequence[float], n: int = 9) -> tuple[list, list, list]:
    ch = [0.0] + [b - a for a, b in zip(closes, closes[1:])]
    up = rma([max(c, 0.0) for c in ch[1:]], n)
    dn = rma([max(-c, 0.0) for c in ch[1:]], n)
    up, dn = [None] + up, [None] + dn
    r = []
    for u, d in zip(up, dn):
        r.append(None if u is None else (100.0 if d == 0 else 100 - 100 / (1 + u / d)))
    return r, up, dn


def ema(values: Sequence[Optional[float]], n: int) -> list[Optional[float]]:
    out, cur, k, seen = [], None, 2 / (n + 1), []
    for v in values:
        if v is None:
            out.append(None)
            continue
        seen.append(v)
        if cur is None:
            if len(seen) < n:
                out.append(None)
                continue
            cur = sum(seen[-n:]) / n
        else:
            cur = v * k + cur * (1 - k)
        out.append(cur)
    return out


def wma(values: Sequence[Optional[float]], n: int) -> list[Optional[float]]:
    out = []
    for i in range(len(values)):
        w = values[max(0, i - n + 1):i + 1]
        if len(w) < n or any(x is None for x in w):
            out.append(None)
            continue
        out.append(sum(x * (j + 1) for j, x in enumerate(w)) / (n * (n + 1) / 2))
    return out


def price_for(level: float, close: float, up: float, dn: float, n: int = 9) -> float:
    """The next close that would put the RSI exactly at `level` (reverse RSI), as the Pine priceFor()."""
    rs = level / (100 - level)
    up_move = rs * dn * (n - 1) - up * (n - 1)
    return close + up_move if up_move >= 0 else close - (up * (n - 1) / rs - dn * (n - 1))


def state(rsi: float, ema_r: float, wma_r: float) -> str:
    return "bull" if rsi > ema_r and rsi > wma_r else "bear" if rsi < ema_r and rsi < wma_r else "mixed"


def bar_colour(mode: str, rsi: float, ema_r: float, wma_r: float) -> str:
    up = ema_r > wma_r
    if mode == "RSI, EMA & WMA crossover":
        return "bull" if rsi > ema_r and up else "bear" if rsi < ema_r and not up else "weak" if up else "neutral"
    if mode == "RSI 50 & HM crossover":
        return "bull" if rsi > 50 and up else "bear" if rsi < 50 and not up else "weak"
    return "off"


def divergences(rsi: Sequence[Optional[float]], highs: Sequence[float], lows: Sequence[float], left: int = 9,
                right: int = 9, rmin: int = 0, rmax: int = 60) -> list[tuple[int, str]]:
    """(pivot index, kind) with kind in Bull / H Bull / Bear / H Bear, as the Pine script finds them."""
    out = []
    lows_p, highs_p = [], []
    for i in range(left, len(rsi) - right):
        w = rsi[i - left:i + right + 1]
        if any(x is None for x in w):
            continue
        if rsi[i] == min(w) and w.count(rsi[i]) == 1:
            if lows_p and rmin <= i - lows_p[-1] - 1 <= rmax:
                j = lows_p[-1]
                if rsi[i] > rsi[j] and lows[i] < lows[j]:
                    out.append((i, "Bull"))
                elif rsi[i] < rsi[j] and lows[i] > lows[j]:
                    out.append((i, "H Bull"))
            lows_p.append(i)
        if rsi[i] == max(w) and w.count(rsi[i]) == 1:
            if highs_p and rmin <= i - highs_p[-1] - 1 <= rmax:
                j = highs_p[-1]
                if rsi[i] < rsi[j] and highs[i] > highs[j]:
                    out.append((i, "Bear"))
                elif rsi[i] > rsi[j] and highs[i] < highs[j]:
                    out.append((i, "H Bear"))
            highs_p.append(i)
    return out


__all__ = ["bar_colour", "divergences", "ema", "price_for", "rma", "rsi_parts", "state", "wma"]
