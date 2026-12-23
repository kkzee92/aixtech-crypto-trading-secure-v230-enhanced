"""Signal Layer: Enhanced multi-factor technical and adaptive signal generation (educational).

Supports trend, mean-reversion, StochRSI, ATR volatility, VWAP proxy, volume confirmation.
All signals are suggestions only — must pass RiskGate before any action.
"""
from typing import Dict, Any, List
import numpy as np

class SignalGenerator:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.rsi_period = self.config.get("rsi_period", 14)
        self.stoch_period = self.config.get("stoch_period", 14)
        self.ema_fast = self.config.get("ema_fast", 20)
        self.ema_slow = self.config.get("ema_slow", 50)
        self.atr_period = self.config.get("atr_period", 14)

    def _rsi(self, closes: List[float], period: int = 14) -> float:
        if len(closes) < period + 1:
            return 50.0
        deltas = np.diff(closes[-period-1:])
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        avg_gain = np.mean(gains) if np.any(gains) else 0
        avg_loss = np.mean(losses) if np.any(losses) else 1e-8
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def _stoch_rsi(self, closes: List[float], period: int = 14) -> float:
        """Simplified Stochastic RSI (0-100)."""
        if len(closes) < period * 2:
            return 50.0
        rsi_values = []
        for i in range(period, len(closes)):
            rsi_values.append(self._rsi(closes[:i+1], period))
        if not rsi_values:
            return 50.0
        min_rsi = min(rsi_values[-period:])
        max_rsi = max(rsi_values[-period:])
        if max_rsi == min_rsi:
            return 50.0
        current_rsi = rsi_values[-1]
        return 100 * (current_rsi - min_rsi) / (max_rsi - min_rsi)

    def _ema(self, closes: List[float], period: int) -> float:
        if len(closes) < period:
            return closes[-1] if closes else 0.0
        k = 2 / (period + 1)
        ema = closes[0]
        for price in closes[1:]:
            ema = price * k + ema * (1 - k)
        return ema

    def _atr(self, ohlcv: List[List[float]], period: int = 14) -> float:
        """Average True Range."""
        if len(ohlcv) < period + 1:
            return 0.0
        trs = []
        for i in range(1, len(ohlcv)):
            high = ohlcv[i][2]
            low = ohlcv[i][3]
            prev_close = ohlcv[i-1][4]
            tr = max(high - low, abs(high - prev_close), abs(low - prev_close))
            trs.append(tr)
        return float(np.mean(trs[-period:])) if trs else 0.0

    def _vwap_proxy(self, ohlcv: List[List[float]], window: int = 20) -> float:
        """Simple VWAP proxy using typical price * volume."""
        if len(ohlcv) < window:
            return ohlcv[-1][4] if ohlcv else 0.0
        recent = ohlcv[-window:]
        typical = [(c[2] + c[3] + c[4]) / 3 for c in recent]
        vols = [c[5] for c in recent]
        total_vol = sum(vols)
        if total_vol == 0:
            return typical[-1]
        return sum(t * v for t, v in zip(typical, vols)) / total_vol

    def generate(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a multi-factor signal from OHLCV data.

        Expected market_data keys: 'ohlcv' (list of [ts, o, h, l, c, v]), 'symbol', optional 'asset_class'
        """
        ohlcv = market_data.get("ohlcv", [])
        if len(ohlcv) < 50:
            return {
                "action": "hold",
                "confidence": 0.0,
                "size_suggestion": 0.0,
                "reason": "Insufficient data",
                "indicators": {}
            }

        closes = [c[4] for c in ohlcv]
        volumes = [c[5] for c in ohlcv]
        rsi = self._rsi(closes, self.rsi_period)
        stoch_rsi = self._stoch_rsi(closes, self.stoch_period)
        ema_fast = self._ema(closes, self.ema_fast)
        ema_slow = self._ema(closes, self.ema_slow)
        atr = self._atr(ohlcv, self.atr_period)
        vwap = self._vwap_proxy(ohlcv)
        last_close = closes[-1]
        avg_vol = np.mean(volumes[-20:]) if len(volumes) >= 20 else np.mean(volumes)
        volatility_regime = "high" if atr / last_close > 0.03 else "normal"

        # Multi-factor scoring
        score = 0.0
        reasons = []

        trend_up = ema_fast > ema_slow and last_close > ema_fast
        trend_down = ema_fast < ema_slow and last_close < ema_fast
        if trend_up:
            score += 0.3
            reasons.append("trend_up")
        if trend_down:
            score -= 0.3
            reasons.append("trend_down")

        if stoch_rsi < 20:
            score += 0.25
            reasons.append(f"stoch_rsi_oversold({stoch_rsi:.1f})")
        elif stoch_rsi > 80:
            score -= 0.25
            reasons.append(f"stoch_rsi_overbought({stoch_rsi:.1f})")

        if last_close > vwap:
            score += 0.15
            reasons.append("above_vwap")
        else:
            score -= 0.15
            reasons.append("below_vwap")

        volume_confirm = volumes[-1] > avg_vol * 1.15
        if volume_confirm:
            score += 0.1 if score > 0 else -0.1
            reasons.append("volume_confirm")

        # Volatility adjustment
        if volatility_regime == "high":
            score *= 0.7  # reduce confidence in high vol
            reasons.append("high_vol_regime")

        indicators = {
            "rsi": round(rsi, 2),
            "stoch_rsi": round(stoch_rsi, 2),
            "ema_fast": round(ema_fast, 2),
            "ema_slow": round(ema_slow, 2),
            "atr": round(atr, 2),
            "vwap": round(vwap, 2),
            "volatility": volatility_regime
        }

        if score > 0.45:
            return {
                "action": "buy",
                "confidence": min(0.85, 0.4 + score),
                "size_suggestion": 0.008 if volatility_regime == "normal" else 0.005,
                "reason": "; ".join(reasons),
                "indicators": indicators
            }
        elif score < -0.45:
            return {
                "action": "sell",
                "confidence": min(0.85, 0.4 + abs(score)),
                "size_suggestion": 0.008 if volatility_regime == "normal" else 0.005,
                "reason": "; ".join(reasons),
                "indicators": indicators
            }

        return {
            "action": "hold",
            "confidence": 0.25,
            "size_suggestion": 0.0,
            "reason": f"Neutral score ({score:.2f}): " + "; ".join(reasons),
            "indicators": indicators
        }
