
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Silicon Ratio Dashboard", layout="wide")
st.title("📊 Silicon Relative Value & Ratio Dashboard (Weekly)")

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.lower()
    df["date"] = pd.to_datetime(df.iloc[:, 0])
    df.set_index("date", inplace=True)
    return df[["open", "high", "low", "close"]]

data = {
    "Silicon": load_data("data/CSE_SI_1W.csv"),
    "Gold": load_data("data/CAPITALCOM_GOLD_1W.csv"),
    "Silver": load_data("data/CAPITALCOM_SILVER_1W.csv"),
    "Copper": load_data("data/CAPITALCOM_COPPER_1W.csv"),
}

tab1, tab2, tab3 = st.tabs(["📈 Price Charts","🔁 Ratio Charts","📊 Rolling Correlation"])

with tab1:
    asset = st.selectbox("Select Asset", list(data.keys()))
    df = data[asset]
    fig = go.Figure(go.Candlestick(
        x=df.index, open=df.open, high=df.high, low=df.low, close=df.close,
        increasing_line_color="#00ff66", increasing_fillcolor="#00ff66",
        decreasing_line_color="#ff1744", decreasing_fillcolor="#ff1744"
    ))
    fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    compare = st.selectbox("Compare Silicon With", ["Gold","Silver","Copper"])
    si, ot = data["Silicon"], data[compare]
    m = si.join(ot, lsuffix="_si", rsuffix="_ot", how="inner")
    ratio = pd.DataFrame({
        "open": m.open_si/m.open_ot,
        "high": m.high_si/m.high_ot,
        "low": m.low_si/m.low_ot,
        "close": m.close_si/m.close_ot
    }, index=m.index)
    fig = go.Figure(go.Candlestick(
        x=ratio.index, open=ratio.open, high=ratio.high,
        low=ratio.low, close=ratio.close,
        increasing_line_color="#00ff66", increasing_fillcolor="#00ff66",
        decreasing_line_color="#ff1744", decreasing_fillcolor="#ff1744"
    ))
    fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    window = st.slider("Rolling Window (weeks)", 8, 104, 26)
    corr_asset = st.selectbox("Correlation Asset", ["Gold","Silver","Copper"])
    corr = data["Silicon"].close.rolling(window).corr(data[corr_asset].close)
    fig = go.Figure(go.Scatter(x=corr.index, y=corr))
    fig.update_layout(template="plotly_dark", yaxis_range=[-1,1])
    st.plotly_chart(fig, use_container_width=True)
