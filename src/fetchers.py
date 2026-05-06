from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import requests
import yfinance as yf

CNN_FG_URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


@dataclass
class Reading:
    name: str
    value: float
    label: str
    timestamp: dt.datetime


def fetch_fear_and_greed() -> Reading:
    """Latest CNN Fear & Greed Index (0–100)."""
    r = requests.get(CNN_FG_URL, headers={"User-Agent": USER_AGENT}, timeout=20)
    r.raise_for_status()
    data = r.json()["fear_and_greed"]
    score = float(data["score"])
    label = data.get("rating", _fg_label(score))
    ts = dt.datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
    return Reading("Fear & Greed Index", score, label, ts)


def fetch_vix() -> Reading:
    """Latest ^VIX close from Yahoo Finance."""
    ticker = yf.Ticker("^VIX")
    hist = ticker.history(period="5d", interval="1d", auto_adjust=False)
    if hist.empty:
        raise RuntimeError("yfinance returned no data for ^VIX")
    last = hist.tail(1)
    value = float(last["Close"].iloc[0])
    ts = last.index[-1].to_pydatetime()
    return Reading("VIX", value, _vix_label(value), ts)


def _fg_label(score: float) -> str:
    if score < 25: return "Extreme Fear"
    if score < 45: return "Fear"
    if score < 55: return "Neutral"
    if score < 75: return "Greed"
    return "Extreme Greed"


def _vix_label(v: float) -> str:
    if v < 15: return "Calm"
    if v < 20: return "Normal"
    if v < 30: return "Elevated"
    return "High Volatility"
