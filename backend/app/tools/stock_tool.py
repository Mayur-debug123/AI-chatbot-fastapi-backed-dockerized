import httpx
from langchain_core.tools import tool

from app.core.config import ALPHA_VANTAGE_API_KEY


@tool
def stock_price(symbol: str) -> str:
    """Get latest stock price for a ticker symbol using Alpha Vantage."""
    if not ALPHA_VANTAGE_API_KEY:
        return "Stock API key not configured."
    symbol = symbol.upper().strip()
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "GLOBAL_QUOTE",
        "symbol": symbol,
        "apikey": ALPHA_VANTAGE_API_KEY,
    }
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        quote = data.get("Global Quote", {})
        price = quote.get("05. price")
        if not price:
            return f"No quote found for {symbol}"
        return f"{symbol} latest price: ${price}"
    except Exception as exc:
        return f"Stock lookup failed: {exc}"
