"""Risk Gate: Enhanced deterministic multi-layer checks with anomaly stubs (educational / paper-trading).

Enforces position limits, daily loss, leverage, correlation, drawdown, and basic anomaly detection.
"""
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import time

@dataclass
class ProposedTrade:
    symbol: str
    side: str  # "buy" or "sell"
    size: float  # base asset quantity
    price: Optional[float] = None
    leverage: float = 1.0
    asset_class: str = "spot"
    timestamp: float = field(default_factory=time.time)

@dataclass
class PortfolioState:
    equity: float
    open_positions: Dict[str, float] = field(default_factory=dict)
    daily_pnl: float = 0.0
    max_drawdown: float = 0.0
    correlated_exposure: float = 0.0  # rough BTC-beta exposure
    last_signal_time: float = 0.0

class RiskGate:
    def __init__(
        self,
        max_position_pct: float = 0.02,
        max_daily_loss_pct: float = 0.05,
        max_leverage: float = 3.0,
        max_correlated_pct: float = 0.15,
        max_drawdown_pct: float = 0.15,
        min_signal_interval_sec: float = 60.0,
    ):
        self.max_position_pct = max_position_pct
        self.max_daily_loss_pct = max_daily_loss_pct
        self.max_leverage = max_leverage
        self.max_correlated_pct = max_correlated_pct
        self.max_drawdown_pct = max_drawdown_pct
        self.min_signal_interval_sec = min_signal_interval_sec

    def _anomaly_check(self, trade: ProposedTrade, portfolio: PortfolioState) -> Optional[str]:
        """Basic anomaly detection stub."""
        # Rapid fire signals
        if portfolio.last_signal_time and (trade.timestamp - portfolio.last_signal_time) < self.min_signal_interval_sec:
            return "Anomaly: signals too frequent (possible loop or feed issue)"

        # Extreme size relative to equity
        notional = trade.size * (trade.price or 0.0)
        if notional > portfolio.equity * 0.1:  # hard anomaly threshold
            return "Anomaly: proposed notional exceeds 10% of equity"

        # Price sanity (very rough)
        if trade.price and (trade.price <= 0 or trade.price > 1e9):
            return "Anomaly: invalid price"

        return None

    def evaluate(
        self, trade: ProposedTrade, portfolio: PortfolioState
    ) -> tuple[bool, str]:
        """Returns (approved: bool, reason: str)"""
        anomaly = self._anomaly_check(trade, portfolio)
        if anomaly:
            return False, anomaly

        # Daily loss hard stop
        if portfolio.daily_pnl < -abs(portfolio.equity * self.max_daily_loss_pct):
            return False, "Daily loss limit breached — kill switch"

        # Max drawdown
        if portfolio.max_drawdown < -abs(portfolio.equity * self.max_drawdown_pct):
            return False, "Max drawdown limit breached"

        # Notional size
        notional = trade.size * (trade.price or 0.0)
        if notional > portfolio.equity * self.max_position_pct:
            return False, f"Position size exceeds {self.max_position_pct*100:.1f}% limit"

        # Leverage
        if trade.leverage > self.max_leverage:
            return False, f"Leverage {trade.leverage} exceeds max {self.max_leverage}"

        # Correlated exposure
        if portfolio.correlated_exposure + notional > portfolio.equity * self.max_correlated_pct:
            return False, "Correlated exposure limit breached"

        # Asset-class specific
        if trade.asset_class == "futures" and trade.leverage > 5.0:
            return False, "Futures leverage too high for educational mode"
        if trade.asset_class == "defi" and notional > portfolio.equity * 0.01:
            return False, "DeFi position size limited (smart contract risk)"

        # Update portfolio state for next check (in real system would be external)
        portfolio.last_signal_time = trade.timestamp

        return True, "Approved by RiskGate (anomaly checks passed)"
