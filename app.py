import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(
    page_title="DERAMZY AI TRADER",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 DERAMZY AI TRADER")
st.subheader("AI-Powered Forex & Gold Analysis")

st.sidebar.title("Trading Settings")

market = st.sidebar.selectbox(
    "Select Market",
    ["Gold (XAUUSD)", "EURUSD", "GBPUSD"]
)

timeframe = st.sidebar.selectbox(
    "Select Timeframe",
    ["1d", "1h"]
)

tickers = {
    "Gold (XAUUSD)": "GC=F",
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X"
}

if st.button("Analyse Market"):

    with st.spinner("Analysing market..."):

        data = yf.download(
            tickers[market],
            period="6mo",
            interval=timeframe,
            auto_adjust=True,
            progress=False
        )

        if data.empty:
            st.error("Unable to retrieve market data.")
        else:
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)

            data["SMA20"] = data["Close"].rolling(20).mean()
            data["SMA50"] = data["Close"].rolling(50).mean()

            change = data["Close"].diff()

            gain = change.clip(lower=0)
            loss = -change.clip(upper=0)

            avg_gain = gain.rolling(14).mean()
            avg_loss = loss.rolling(14).mean()

            rs = avg_gain / avg_loss.replace(0, float("nan"))

            data["RSI"] = 100 - (100 / (1 + rs))

            latest = data.iloc[-1]

            price = float(latest["Close"])
            rsi = float(latest["RSI"])

            st.metric("Latest Available Price", round(price, 3))

            col1, col2 = st.columns(2)

            with col1:
                st.metric("RSI", round(rsi, 2))

            with col2:
                st.metric("SMA 20", round(float(latest["SMA20"]), 3))

            if latest["SMA20"] > latest["SMA50"] and rsi < 70:
                signal = "BUY BIAS"
            elif latest["SMA20"] < latest["SMA50"] and rsi > 30:
                signal = "SELL BIAS"
            else:
                signal = "WAIT"

            st.subheader("Market Analysis")
            st.success(f"Trading Signal: {signal}")

            st.line_chart(data[["Close", "SMA20", "SMA50"]])

            st.caption(
                "Educational prototype. Signals are not guaranteed "
                "trading predictions. Market data may be delayed."
            )