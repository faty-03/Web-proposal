import json
import urllib.request
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Stock:
    symbol: str
    company_name: str
    current_price: float
    last_updated: datetime

    def is_price_stale(self, max_age_minutes: int = 5) -> bool:
        return datetime.utcnow() - self.last_updated > timedelta(minutes=max_age_minutes)


class MarketDataService:
    # Fallback data used automatically if offline or rate-limited
    MOCK_STOCKS = {
        "AAPL": ("Apple Inc.", 228.50),
        "TSLA": ("Tesla, Inc.", 254.20),
        "NVDA": ("NVIDIA Corporation", 138.75),
        "MSFT": ("Microsoft Corporation", 425.10),
        "GOOGL": ("Alphabet Inc.", 176.40),
        "AMZN": ("Amazon.com, Inc.", 208.90),
        "META": ("Meta Platforms, Inc.", 585.30),
    }

    def __init__(self, api_key: str = "", base_url: str = "https://query1.finance.yahoo.com"):
        self.api_key = api_key
        self.base_url = base_url
        self._headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }

    def _fetch_json(self, url: str) -> dict | None:
        try:
            req = urllib.request.Request(url, headers=self._headers)
            with urllib.request.urlopen(req, timeout=5) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception:
            return None

    def get_quote(self, symbol: str) -> Stock | None:
        symbol = symbol.upper().strip()
        encoded_symbol = urllib.parse.quote(symbol)
        url = f"{self.base_url}/v8/finance/chart/{encoded_symbol}?interval=1d&range=1d"

        data = self._fetch_json(url)
        if data:
            try:
                meta = data["chart"]["result"][0]["meta"]
                price = meta.get("regularMarketPrice")
                if price is not None:
                    company_name = meta.get("shortName") or meta.get("longName") or symbol
                    return Stock(
                        symbol=symbol,
                        company_name=company_name,
                        current_price=round(float(price), 2),
                        last_updated=datetime.utcnow(),
                    )
            except (KeyError, IndexError, TypeError):
                pass

        # Fallback if live request fails or is rate-limited
        if symbol in self.MOCK_STOCKS:
            name, fallback_price = self.MOCK_STOCKS[symbol]
            return Stock(
                symbol=symbol,
                company_name=f"{name} (Simulated)",
                current_price=fallback_price,
                last_updated=datetime.utcnow(),
            )

        return None

    def search_ticker(self, query: str) -> list[Stock]:
        stock = self.get_quote(query)
        return [stock] if stock else []

    def get_historical_prices(self, symbol: str, period: str = "1mo") -> list[dict]:
        symbol = symbol.upper().strip()
        encoded_symbol = urllib.parse.quote(symbol)
        url = f"{self.base_url}/v8/finance/chart/{encoded_symbol}?interval=1d&range={period}"

        data = self._fetch_json(url)
        if data:
            try:
                result = data["chart"]["result"][0]
                timestamps = result.get("timestamp", [])
                closes = result["indicators"]["quote"][0].get("close", [])

                history = []
                for ts, close in zip(timestamps, closes):
                    if close is not None:
                        date_str = datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d")
                        history.append({"date": date_str, "close": round(float(close), 2)})
                if history:
                    return history
            except (KeyError, IndexError, TypeError):
                pass

        # Generate a 14-day fallback chart if offline
        if symbol in self.MOCK_STOCKS:
            _, base_price = self.MOCK_STOCKS[symbol]
            today = datetime.utcnow()
            return [
                {
                    "date": (today - timedelta(days=14 - i)).strftime("%Y-%m-%d"),
                    "close": round(base_price * (0.96 + (i * 0.003)), 2),
                }
                for i in range(15)
            ]

        return []