
import os
import time
import streamlit as st
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv

# Load .env from project root (walks upward)
load_dotenv()

# Local imports
from connectors.reddit import search_reddit
from connectors.youtube import fetch_comments
try:
    from connectors.twitter import search_recent as search_x
    HAS_X = True
except Exception:
    HAS_X = False

from utils import analyze_rows

st.set_page_config(page_title="Social Sentiment Analyzer", layout="wide")
st.title("📊 Social Media Sentiment Analyzer")

with st.sidebar:
    st.header("Data sources")
    use_reddit = st.checkbox("Reddit", value=True)
    use_youtube = st.checkbox("YouTube", value=True)
    use_x = st.checkbox("X / Twitter (API)", value=False and HAS_X, disabled=not HAS_X)

    st.markdown("---")
    st.subheader("Query")
    query = st.text_input("Keyword (for Reddit/X search)", value="open source")
    yt_url = st.text_input("YouTube video URL (optional)")
    limit = st.slider("Max items per source", 10, 200, 50, 10)

    st.markdown("---")
    st.caption("Tip: provide either a keyword, a YouTube link, or both.")

col1, col2 = st.columns([2,1])

with col1:
    if st.button("Fetch & Analyze", type="primary", use_container_width=True):
        rows = []

        if use_reddit and query:
            with st.spinner("Fetching Reddit…"):
                try:
                    rows += search_reddit(query, limit=limit)
                except Exception as e:
                    st.error(f"Reddit error: {e}")

        if use_youtube and yt_url:
            with st.spinner("Fetching YouTube comments…"):
                try:
                    rows += fetch_comments(yt_url, max_results=limit)
                except Exception as e:
                    st.error(f"YouTube error: {e}")

        if use_x and query and HAS_X:
            with st.spinner("Fetching X (Twitter)…"):
                try:
                    rows += search_x(query, max_results=limit)
                except Exception as e:
                    st.warning(f"X fetch error: {e}")

        if not rows:
            st.warning("No data fetched. Add a keyword or a YouTube URL, and enable at least one source.")
        else:
            df = analyze_rows(rows)

            # --- NEW: safe timestamp column for trends ---
            # created_utc may be 0 for some sources; fallback to "now"
            now_ts = time.time()
            df["created_at"] = pd.to_datetime(
                df.get("created_utc", 0).where(df.get("created_utc", 0) > 0, other=now_ts),
                unit="s",
                utc=True
            ).dt.tz_convert("UTC")  # keep UTC; Streamlit will render nicely

            st.session_state["df"] = df
            st.success(f"Fetched {len(df)} items.")

with col2:
    if "df" in st.session_state:
        df = st.session_state["df"]
        st.metric("Total items", len(df))
        pos = int((df["sent_label"] == "pos").sum())
        neu = int((df["sent_label"] == "neu").sum())
        neg = int((df["sent_label"] == "neg").sum())
        st.metric("Positive", pos)
        st.metric("Neutral", neu)
        st.metric("Negative", neg)

        st.markdown("### Distribution")
        st.bar_chart(df["sent_label"].value_counts())

if "df" in st.session_state:
    df = st.session_state["df"]

    # --- NEW: Trends controls ---
    st.markdown("## 📈 Trends")
    left, right = st.columns([1,1])
    with left:
        freq = st.selectbox("Time bucket", ["Hourly", "Daily", "Weekly"], index=1,
                            help="Resample by time bucket to see sentiment over time.")
    with right:
        window = st.slider("Rolling window (for smoothing)", 1, 14, 3, 1,
                           help="Applies a moving average to the trend lines.")

    freq_map = {"Hourly": "H", "Daily": "D", "Weekly": "W"}
    rule = freq_map[freq]

    # Ensure created_at exists (for older sessions)
    if "created_at" not in df.columns:
        now_ts = time.time()
        df["created_at"] = pd.to_datetime(
            df.get("created_utc", 0).where(df.get("created_utc", 0) > 0, other=now_ts),
            unit="s",
            utc=True
        )

    ts = (
        df.set_index("created_at")
          .sort_index()
          .resample(rule)
    )

    trend_mean = ts["sent_score"].mean().fillna(method="ffill")
    trend_cnt = ts["sent_score"].count()

    if window > 1:
        trend_mean = trend_mean.rolling(window=window, min_periods=1).mean()
        trend_cnt = trend_cnt.rolling(window=window, min_periods=1).mean()

    st.markdown("### Average sentiment over time")
    st.line_chart(trend_mean)

    st.markdown("### Volume over time (# items)")
    st.line_chart(trend_cnt)

    # --- Existing tables ---
    st.markdown("### Top positive")
    st.dataframe(df.sort_values("sent_score", ascending=False)[["source","author","text","sent_score","permalink"]].head(10), use_container_width=True)

    st.markdown("### Top negative")
    st.dataframe(df.sort_values("sent_score", ascending=True)[["source","author","text","sent_score","permalink"]].head(10), use_container_width=True)

    st.download_button(
        "Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="sentiment_results.csv",
        mime="text/csv",
        use_container_width=True
    )

st.markdown("---")
st.caption("Models: VADER + DistilBERT (SST-2). For X/Twitter you need API access; for Reddit/YouTube, set keys in .env. Trends use UTC timestamps.")
