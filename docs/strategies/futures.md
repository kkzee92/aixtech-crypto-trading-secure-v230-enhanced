# Perpetual Futures Strategies (v230 Enhanced)

**Warning**: Leverage amplifies both gains and losses. Educational mode limits leverage.

## Momentum + Funding Awareness
- Combine multi-factor signal (EMA, StochRSI, VWAP) with funding rate monitoring.
- Prefer long when funding is negative (shorts pay longs) and signal is bullish.
- Position sizing reduced by leverage factor.

## Basis / Cash-and-Carry (simplified)
- Monitor spot vs perpetual premium.
- Educational stub only — requires careful execution and funding tracking.

## Volatility Regime Trading
- Use ATR to detect high-vol periods; reduce size or prefer mean-reversion.

**Risk Controls**: Max leverage 3–5× in educational mode, daily loss limit, liquidation buffer, correlated exposure cap, anomaly checks on rapid signals.
