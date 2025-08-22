# Social Media Sentiment Analyzer

A production-ready, Streamlit-based social sentiment analyzer that fetches data from Reddit and YouTube (with optional X/Twitter if you have API access), cleans it, scores sentiment using an ensemble (VADER + DistilBERT), and visualizes results with simple charts and exports.

## Features
- Connectors: **Reddit**, **YouTube**, (optional **X/Twitter** if you have API access)
- Text normalization (links, mentions, emoji)
- Ensemble sentiment: VADER (lexical) + DistilBERT (transformer)
- Dashboard: label distribution, top positive/negative posts, CSV export
- Dockerfile for containerized deployment

---

## Quickstart (Local)

### 1) Python Environment
```bash
python -m venv .venv
# Windows PowerShell
. .venv/Scripts/Activate.ps1
# macOS/Linux
# source .venv/bin/activate
```

### 2) Install Dependencies
```bash
pip install -r requirements.txt
```

### 3) Environment Variables
Copy `.env.example` to `.env` and fill your API keys:
```bash
cp .env.example .env
```

### 4) Run the App
```bash
streamlit run src/app.py
```

Open the URL Streamlit prints (e.g., http://localhost:8501).

---

## Deployment

### Option A: Streamlit Community Cloud
1. Push this repo to GitHub.
2. Create a new Streamlit Cloud app.
3. **App file**: `src/app.py`.
4. Add secrets from `.env` in the cloud app's settings.
5. Deploy.

### Option B: Docker → Render/Railway/Fly.io
```bash
docker build -t sentiment-app .
docker run -p 8501:8501 --env-file .env sentiment-app
```
Then create a Web Service on your host and set port **8501**.

---

## Project Layout
```
sentiment-analyzer/
├─ src/
│  ├─ app.py
│  ├─ sentiment.py
│  ├─ preprocess.py
│  ├─ connectors/
│  │  ├─ reddit.py
│  │  ├─ youtube.py
│  │  └─ twitter.py   # optional
│  ├─ utils.py
│  ├─ __init__.py
│  └─ connectors/__init__.py
├─ requirements.txt
├─ .env.example
├─ .gitignore
├─ Dockerfile
└─ README.md
```

---

## Notes
- The first run will download the transformer model weights.
- If you cannot use the X/Twitter API, simply leave `X_BEARER_TOKEN` empty and keep the toggle off in the UI.
- Respect platform Terms of Service and rate limits.
- For improvements: multilingual models, topic clustering (BERTopic), trend lines, alerts, and persistence.
