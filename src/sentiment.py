from typing import Dict
from transformers import pipeline
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from langdetect import detect, LangDetectException

# Load once (Streamlit will cache state across reruns)
_vader = SentimentIntensityAnalyzer()
_hf_en = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

def detect_lang_safe(text: str) -> str:
    try:
        return detect(text)
    except LangDetectException:
        return "en"

def label_to_score(label: str, score: float) -> float:
    # Map HF labels to [-1, 1]
    if label.upper().startswith("POS"):
        return float(score)
    elif label.upper().startswith("NEG"):
        return float(-score)
    return 0.0

def transformer_score(text: str) -> float:
    res = _hf_en(text[:512])[0]  # safety slice
    return label_to_score(res["label"], res["score"])

def vader_score(text: str) -> float:
    return _vader.polarity_scores(text)["compound"]  # in [-1, 1]

def ensemble_sentiment(text: str) -> Dict:
    """Average ensemble (HF + VADER).
    Returns: {score: [-1,1], label: neg/neu/pos, components: {...}}
    """
    if not text or not text.strip():
        return {"score": 0.0, "label": "neu", "components": {}}

    s_vader = vader_score(text)
    s_hf = transformer_score(text)

    score = (s_vader + s_hf) / 2.0
    label = "pos" if score > 0.15 else "neg" if score < -0.15 else "neu"
    return {
        "score": float(score),
        "label": label,
        "components": {"vader": float(s_vader), "transformer": float(s_hf)}
    }
