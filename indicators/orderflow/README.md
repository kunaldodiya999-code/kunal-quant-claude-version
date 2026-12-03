# HVN Profile + Heavy Absorption (owner, 30 Nov 2026)

Our own Pine Script v6 versions of the ATAS order-flow setup the owner sent (HVN Profile, Heavy Absorption, MBO DOM).
They are for TradingView-style charts that accept Pine (TradingView, and Dhan's tradingcharts.co if it accepts Pine).

| File | What it draws |
|---|---|
| `HVN_Profile.pine` | Today's (or last N bars') volume profile. The top 3 High Volume Nodes are drawn as orange zones with their volume, plus the whole profile on the right. |
| `Footprint_Profile.pine` | Executed volume at each price over the visible window, today or the last N bars. SELL bars on the left, BUY on the right, built from 1-minute candles inside each candle. Shows POC, VAH and VAL, diagonal imbalances and the totals with the delta. Your candle colours are not changed. |
| `Heavy_Absorption.pine` | A circle where very heavy volume traded but price was rejected. Red at lows = selling absorbed; green at highs = buying absorbed. The volume number is shown, and there is an alert for each. |

**Load:** open the chart's Pine editor, paste the whole file, save, and add it to the chart. Do this once per indicator.

**Use it on a chart that has volume.** For NIFTY or BANK NIFTY, that means the futures chart, because the index has no volume (owner rule).

**The setup from the video:**
1. Price comes down into an HVN zone, where many orders sit.
2. A red absorption circle appears inside the zone: heavy selling, but price did not break lower.
3. Go long (or buy a CALL) above that candle. Stop below the zone; target the next HVN or the last swing.
4. For a short (BUY PUT), the mirror: a green circle inside an HVN zone at the top.

**Limits (please read):**
- Pine has **no tick or bid/ask data and no order book**. Both indicators estimate from candles. Absorption is spotted from volume plus a rejection wick, not from real bid/ask volume. The profile spreads each candle's volume over its range. A 1- or 3-minute chart gives the closest picture.
- **MBO DOM (the order book on the right of the video) cannot be built in Pine at all.** NSE does not give retail traders order-by-order data. A 5-level, or FYERS TBT 50-level, depth view could be added to the Kunal Options Desk later.

These are drawing tools. They place no orders.
