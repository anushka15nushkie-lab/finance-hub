"""Market data from Yahoo Finance (via yfinance). Free, no API key; quotes can lag a few minutes."""
from datetime import datetime, time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yfinance as yf

IST = ZoneInfo("Asia/Kolkata")
NY = ZoneInfo("America/New_York")
LDN = ZoneInfo("Europe/London")

# label -> (yfinance period, interval, bars per year for volatility or None)
RANGES = {
    "1D": ("1d", "5m", None),
    "5D": ("5d", "15m", None),
    "1M": ("1mo", "1d", 252),
    "6M": ("6mo", "1d", 252),
    "1Y": ("1y", "1d", 252),
    "5Y": ("5y", "1wk", 52),
}


def _frame_for(data: pd.DataFrame, sym: str) -> pd.DataFrame | None:
    if data is None or data.empty:
        return None
    if isinstance(data.columns, pd.MultiIndex):
        if sym not in data.columns.get_level_values(0):
            return None
        df = data[sym]
    else:
        df = data
    df = df.dropna(subset=["Close"]) if "Close" in df else None
    return df if df is not None and not df.empty else None


def snapshot(symbols: list[str]) -> dict[str, dict]:
    """Latest price, change vs previous close, and a 1-month sparkline for each symbol."""
    symbols = list(dict.fromkeys(s for s in symbols if s))
    if not symbols:
        return {}
    data = yf.download(symbols, period="3mo", interval="1d", group_by="ticker",
                       auto_adjust=False, progress=False, threads=True)
    out = {}
    for sym in symbols:
        df = _frame_for(data, sym)
        if df is None or len(df) < 2:
            continue
        close = df["Close"].astype(float)
        price, prev = close.iloc[-1], close.iloc[-2]
        out[sym] = {
            "price": float(price),
            "prev": float(prev),
            "chg": float(price - prev),
            "pct": float((price / prev - 1) * 100) if prev else 0.0,
            "spark": [round(float(x), 4) for x in close.iloc[-22:]],
            "high_3m": float(df["High"].max()),
            "low_3m": float(df["Low"].min()),
            "asof": close.index[-1].strftime("%d %b"),
        }
    return out


def history(symbol: str, rng: str) -> pd.DataFrame:
    period, interval, _ = RANGES[rng]
    df = yf.download(symbol, period=period, interval=interval, auto_adjust=False,
                     progress=False, threads=False)
    df = _frame_for(df, symbol)
    if df is None:
        return pd.DataFrame()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(IST)
    return df


def stats(df: pd.DataFrame, rng: str) -> dict:
    """Return, range and (for daily/weekly bars) annualised volatility over the window."""
    if df.empty:
        return {}
    close = df["Close"].astype(float)
    first = df["Open"].iloc[0] if rng == "1D" else close.iloc[0]
    out = {
        "return": (close.iloc[-1] / first - 1) * 100,
        "high": float(df["High"].max()),
        "low": float(df["Low"].min()),
    }
    bars_per_year = RANGES[rng][2]
    rets = np.log(close).diff().dropna()
    if bars_per_year and len(rets) > 5:
        out["vol"] = float(rets.std() * np.sqrt(bars_per_year) * 100)
    return out


def _open(now: datetime, tz: ZoneInfo, start: time, end: time) -> bool:
    local = now.astimezone(tz)
    return local.weekday() < 5 and start <= local.time() <= end


def market_status(now: datetime | None = None) -> dict[str, bool]:
    """Regular trading hours only; exchange holidays aren't accounted for."""
    now = now or datetime.now(IST)
    return {
        "NSE/BSE": _open(now, IST, time(9, 15), time(15, 30)),
        "London": _open(now, LDN, time(8, 0), time(16, 30)),
        "New York": _open(now, NY, time(9, 30), time(16, 0)),
    }


def fmt_price(x: float) -> str:
    if x is None or pd.isna(x):
        return "—"
    if abs(x) >= 1000:
        return f"{x:,.2f}"
    if abs(x) >= 1:
        return f"{x:,.2f}" if abs(x) >= 10 else f"{x:,.3f}"
    return f"{x:.4f}"
