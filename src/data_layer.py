"""Data Layer: Market data collection (educational, read-only)."""
import os
from typing import Dict, Any
import ccxt
from dotenv import load_dotenv

load_dotenv()

class MarketDataClient:
    def __init__(self, exchange_id: str = "binance", sandbox: bool = True):
        exchange_class = getattr(ccxt, exchange_id)
        self.exchange = exchange_class({
            "apiKey": os.getenv("EXCHANGE_API_KEY"),
            "secret": os.getenv("EXCHANGE_SECRET"),
            "enableRateLimit": True,
            "options": {"defaultType": "spot"},
        })
        if sandbox:
            try:
                self.exchange.set_sandbox_mode(True)
            except Exception:
                pass  # some exchanges may not support

    def fetch_ticker(self, symbol: str) -> Dict[str, Any]:
        """Fetch latest ticker (price, volume, etc.)."""
        return self.exchange.fetch_ticker(symbol)

    def fetch_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 100):
        """Fetch OHLCV candles."""
        return self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)

# Example usage (paper / research only)
if __name__ == "__main__":
    client = MarketDataClient()
    print(client.fetch_ticker("BTC/USDT"))
