"""Orchestration entry point for the educational automated trading information system (v230).

Demonstrates data → signal → risk-gate flow in paper / simulation mode.
No live order placement. Includes anomaly stubs and audit logging.
"""
import logging
from typing import Dict, Any

from data_layer import MarketDataClient
from signal_layer import SignalGenerator
from risk_gate import RiskGate, ProposedTrade, PortfolioState
from security_utils import AuditLogger, validate_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_demo(symbol: str = "BTC/USDT", equity: float = 10000.0, asset_class: str = "spot"):
    logger.info("Starting educational demo (paper / read-only) — v230 enhanced")

    # Config validation (zero-trust stub)
    config = {"max_position_pct": 0.02, "max_daily_loss_pct": 0.05}
    if not validate_config(config):
        logger.error("Config validation failed")
        return

    # Data
    client = MarketDataClient(sandbox=True)
    try:
        ohlcv = client.fetch_ohlcv(symbol, timeframe="1h", limit=200)
        ticker = client.fetch_ticker(symbol)
    except Exception as e:
        logger.warning(f"Market data fetch failed (expected in offline/demo): {e}")
        # Synthetic fallback with some volatility
        base = 60000
        ohlcv = [[i, base + i*5 + (i%10)*20, base + i*5 + 100, base + i*5 - 50, base + i*5 + (i%5)*10, 100 + i*2] for i in range(200)]
        ticker = {"last": ohlcv[-1][4]}

    market_data = {"ohlcv": ohlcv, "symbol": symbol, "ticker": ticker, "asset_class": asset_class}

    # Signal
    sig_gen = SignalGenerator()
    signal = sig_gen.generate(market_data)
    logger.info(f"Signal: {signal}")

    # Audit log stub
    auditor = AuditLogger()
    auditor.log_event("signal_generated", {"symbol": symbol, "action": signal["action"], "confidence": signal["confidence"]})

    # Risk gate
    gate = RiskGate()
    portfolio = PortfolioState(equity=equity, daily_pnl=0.0)
    if signal["action"] in ("buy", "sell") and signal["confidence"] > 0.35:
        trade = ProposedTrade(
            symbol=symbol,
            side=signal["action"],
            size=equity * signal["size_suggestion"] / (ticker.get("last") or 60000),
            price=ticker.get("last"),
            asset_class=asset_class,
            leverage=1.0 if asset_class == "spot" else 2.0,
        )
        approved, reason = gate.evaluate(trade, portfolio)
        logger.info(f"RiskGate: approved={approved}, reason={reason}")
        auditor.log_event("risk_decision", {"approved": approved, "reason": reason, "notional": trade.size * (trade.price or 0)})
        if approved:
            logger.info("Paper trade would be recorded here (no live execution)")
            auditor.log_event("paper_trade", {"symbol": symbol, "side": trade.side, "size": trade.size})
    else:
        logger.info("No actionable signal or low confidence")

    logger.info("Demo complete. See docs/ for strategy and security details.")

if __name__ == "__main__":
    run_demo()
