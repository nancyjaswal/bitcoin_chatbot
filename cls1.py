# # variable => imp => data store 

# # a = 10 

# # _1name = "nancy"
# # print(_1name)

# # a = 10 
# # b = 10 
# # c = 10 

# # assign single value to multiple variable  

# # a = b = c = 10 
# # print(c)
# # print(b)
# # print(a)

# # assign multiple values to multiple variables  

# # a = 10 
# # b = 20 
# # c = 30 
# # del c
# # print(a)
# # del a 
# # print(a)

# # a,b,c = 10,20,30
# # print(b)

# # variable type  
# # local  =>inside the function
# # gloabl  => outside the function


# # num = int(input("enter the number : "))

# # if num % 2 == 0 :
# #     print("even number")
# # else:
# #     print("odd number")    

import streamlit as st
import numpy as np
import pandas as pd
import ccxt

# Page config
st.set_page_config(page_title="Crypto Trading Bot", layout="centered")

st.title("🤖 Crypto Trading Bot (RSI + MA)")
st.write("Powered by Binance OHLCV data")

exchange = ccxt.binance()

# ---------------- Functions ---------------- #

def fetch_data(symbol='BTC/USDT', timeframe='1h', limit=50):
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
    df = pd.DataFrame(
        ohlcv,
        columns=['time', 'open', 'high', 'low', 'close', 'volume']
    )
    return df

def calculate_rsi(data, period=14):
    delta = data.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = -delta.where(delta < 0, 0).rolling(period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def trading_signal(symbol):
    df = fetch_data(symbol)

    df['MA'] = df['close'].rolling(20).mean()
    df['RSI'] = calculate_rsi(df['close'])

    last_price = df['close'].iloc[-1]
    last_ma = df['MA'].iloc[-1]
    last_rsi = df['RSI'].iloc[-1]

    if last_rsi < 30 and last_price < last_ma:
        signal = "BUY 📈"
    elif last_rsi > 70 and last_price > last_ma:
        signal = "SELL 📉"
    else:
        signal = "HOLD ⏸"

    return signal, last_price, last_rsi, last_ma, df

# ---------------- UI ---------------- #

symbol = st.selectbox(
    "Select Cryptocurrency",
    ["BTC/USDT", "ETH/USDT", "BNB/USDT"]
)

timeframe = st.selectbox(
    "Select Timeframe",
    ["1m", "5m", "15m", "1h", "4h", "1d"]
)

if st.button("🔍 Get Trading Signal"):
    signal, price, rsi, ma, df = trading_signal(symbol)

    st.subheader("📊 Market Summary")
    st.write(f"**Current Price:** {price}")
    st.write(f"**RSI:** {round(rsi, 2)}")
    st.write(f"**Moving Average:** {round(ma, 2)}")

    if "BUY" in signal:
        st.success(signal)
    elif "SELL" in signal:
        st.error(signal)
    else:
        st.warning(signal)

    st.subheader("📈 Price Data")
    st.line_chart(df['close'])

    st.subheader("📉 RSI Indicator")
    st.line_chart(df['RSI'])
