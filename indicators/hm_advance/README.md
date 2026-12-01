# HM advance system (owner, 1 Dec 2026)

Pine Script v6 indicator built on the Hilega-Milega idea (Nitin Bhatia, NK Stock Talk), with the extra features of
the "#BelieveX2" screenshots the owner sent. Our own code. It places no orders.

**In its own pane:**
- RSI 9: green when it is above both its EMA 3 and WMA 21, red when below both, white in between.
- Fill between the RSI and the 50 line: green above, red below.
- The 60 / 50 / 40 lines, and the VWMA 21 of the RSI.
- Small rings where the RSI crosses 60, 50 or 40.
- Divergence labels: Bull, H Bull, Bear, H Bear. The pivots use 9 bars on the left and 9 on the right, looking up to 60 bars back.

**Higher timeframe (15 minutes by default), to the right of the last bar:**
- On the price chart: the 15-minute candles (green = HM bullish, red = HM bearish, blue = mixed) and their price EMA 9.
- In the pane: the 15-minute HM (RSI with its fill, EMA and WMA).

**Extras:**
- Price candle colours (two modes).
- Labels showing the price needed for the RSI to reach 80 / 60 / 50 / 40 / 20.
- A small table.
- Opacity sliders for the lines, the fill and the candle colours.
- 4 alerts.

To load it: open the Pine editor, paste the whole file, save, and add it to the chart.
