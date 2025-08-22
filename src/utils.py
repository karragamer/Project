from typing import List, Dict
import pandas as pd
from .preprocess import clean_text
from .sentiment import ensemble_sentiment

def analyze_rows(rows: List[Dict]) -> pd.DataFrame:
    """
    rows: list of {"id","source","author","text","permalink","created_utc"}
    returns DataFrame with sentiment columns
    """
    records = []
    for r in rows:
        raw = r.get("text", "") or ""
        cleaned = clean_text(raw)
        s = ensemble_sentiment(cleaned if cleaned else raw)
        records.append({
            **r,
            "text_clean": cleaned,
            "sent_score": s["score"],
            "sent_label": s["label"],
            "s_vader": s["components"].get("vader", 0.0),
            "s_transformer": s["components"].get("transformer", 0.0),
        })
    return pd.DataFrame.from_records(records)
