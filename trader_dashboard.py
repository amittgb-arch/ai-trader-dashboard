
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from ta.momentum import RSIIndicator
from ta.trend import MACD
import numpy as np

st.set_page_config(layout="wide")
st.title("📊 Professional AI Trader Dashboard")

stocks = {
    "HEG": "HEG.NS",
    "Jubilant Ingrevia": "JUBLINGREA.NS",
    "Tejas Networks": "TEJASNET.NS",
    "IOC": "IOC.NS",
    "HAL": "HAL.NS",
    "Elecon": "ELECON.NS"
}

selected_stock = st.selectbox("Select Stock", list(stocks.keys()))
symbol = stocks[selected_stock]

ticker = yf.Ticker(symbol)
hist = ticker.history(period="1y")

hist["50DMA"] = hist["Close"].rolling(50).mean()
hist["200DMA"] = hist["Close"].rolling(200).mean()
hist["RSI"] = RSIIndicator(hist["Close"], window=14).rsi()

macd = MACD(hist["Close"])
hist["MACD"] = macd.macd()
hist["MACD_signal"] = macd.macd_signal()

latest = hist.iloc[-1]

# AI Score Calculation
score = 0
total_weight = 5

if latest["RSI"] < 30:
    score += 1
elif latest["RSI"] > 70:
    score -= 1

if latest["50DMA"] > latest["200DMA"]:
    score += 1
else:
    score -= 1

if latest["Close"] > latest["50DMA"]:
    score += 1
else:
    score -= 1

if latest["MACD"] > latest["MACD_signal"]:
    score += 1
else:
    score -= 1

if latest["Volume"] > hist["Volume"].rolling(20).mean().iloc[-1]:
    score += 1
else:
    score -= 1

ai_score = int(((score + total_weight) / (2 * total_weight)) * 100)

if ai_score >= 70:
    signal = "STRONG BUY"
elif ai_score >= 55:
    signal = "BUY"
elif ai_score <= 30:
    signal = "STRONG SELL"
elif ai_score <= 45:
    signal = "SELL"
else:
    signal = "HOLD"

col1, col2, col3 = st.columns(3)
col1.metric("Current Price", f"₹{round(latest['Close'],2)}")
col2.metric("RSI", f"{round(latest['RSI'],2)}")
col3.metric("AI Score", f"{ai_score}/100")

st.subheader(f"🤖 Signal: {signal}")

# Chart
fig = go.Figure()
fig.add_trace(go.Scatter(x=hist.index, y=hist["Close"], name="Price"))
fig.add_trace(go.Scatter(x=hist.index, y=hist["50DMA"], name="50 DMA"))
fig.add_trace(go.Scatter(x=hist.index, y=hist["200DMA"], name="200 DMA"))

fig.update_layout(height=600)
st.plotly_chart(fig, use_container_width=True)

# Backtest
hist["Signal"] = np.where(hist["Close"] > hist["50DMA"], 1, -1)
hist["Strategy_Return"] = hist["Close"].pct_change() * hist["Signal"].shift(1)

total_return = (hist["Strategy_Return"] + 1).cumprod().iloc[-1] - 1
buy_hold_return = (hist["Close"].pct_change() + 1).cumprod().iloc[-1] - 1

st.subheader("📈 Backtest (1 Year)")
col4, col5 = st.columns(2)
col4.metric("AI Strategy Return", f"{round(total_return*100,2)}%")
col5.metric("Buy & Hold Return", f"{round(buy_hold_return*100,2)}%")
