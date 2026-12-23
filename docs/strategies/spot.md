# Spot Trading Strategies (v230 Enhanced)

## Multi-Factor Adaptive Trend + Mean Reversion
- Indicators: EMA crossover (20/50), Stochastic RSI (oversold <20 / overbought >80), VWAP proxy, volume confirmation, ATR for volatility regime.
- Entry: Positive multi-factor score > 0.45 (trend up + StochRSI not extreme + above VWAP + volume).
- Exit: Opposite score, trailing ATR stop (e.g., 1.5–2× ATR), or fixed risk-reward 1:2.
- Position sizing: ≤ 0.5–1.5% of portfolio equity per trade; reduced in high-volatility regime.

## Classic Trend Following
- Indicators: EMA crossover, ADX > 25, volume confirmation.
- Entry: EMA fast crosses above slow + higher highs + volume > 1.15× average.
- Exit: Opposite crossover or ATR trailing stop.

## Mean Reversion
- Indicators: StochRSI extremes, RSI(14) < 30 / > 70, price vs VWAP.
- Entry: Extreme StochRSI with reversal confirmation and not against strong trend.
- Avoid in high-volatility or strong trending regimes.

## Dollar-Cost Averaging (DCA)
- Systematic purchases at fixed intervals or price levels.
- Volatility-adjusted size using ATR.

**Risk Controls**: Hard stop-loss, maximum daily loss (e.g., 5%), correlation limits, anomaly detection on signal frequency, kill switch on feed anomalies.
