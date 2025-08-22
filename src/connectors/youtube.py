import os
from googleapiclient.discovery import build

def get_youtube():
    return build("youtube", "v3", developerKey=os.getenv("YOUTUBE_API_KEY"))

def video_id_from_url(url: str) -> str:
    import re
    m = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{6,})", url)
    return m.group(1) if m else url

def fetch_comments(video: str, max_results: int = 100):
    yt = get_youtube()
    vid = video_id_from_url(video)
    req = yt.commentThreads().list(
        part="snippet",
        videoId=vid,
        maxResults=min(max_results, 100),
        textFormat="plainText",
        order="relevance"
    )
    out = []
    while req and len(out) < max_results:
        resp = req.execute()
        for item in resp.get("items", []):
            top = item["snippet"]["topLevelComment"]["snippet"]
            out.append({
                "id": f"yt_{item['id']}",
                "source": "youtube",
                "author": top.get("authorDisplayName", "unknown"),
                "text": top.get("textDisplay", ""),
                "permalink": f"https://www.youtube.com/watch?v={vid}&lc={item['id']}",
                "created_utc": 0.0
            })
            if len(out) >= max_results:
                break
        req = yt.commentThreads().list_next(req, resp)
    return out
