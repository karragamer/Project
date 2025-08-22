import os
import praw

def get_reddit_client():
    return praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        user_agent=os.getenv("REDDIT_USER_AGENT", "sentiment-app/0.1"),
    )

def search_reddit(query: str, limit: int = 50):
    """Search Reddit posts via PRAW.
    Returns list[dict]: {id, source, author, text, permalink, created_utc}
    """
    reddit = get_reddit_client()
    items = []
    for post in reddit.subreddit("all").search(query, limit=limit, sort="relevance"):
        body = f"{post.title or ''}\n{post.selftext or ''}".strip()
        items.append({
            "id": f"reddit_{post.id}",
            "source": "reddit",
            "author": str(post.author) if post.author else "unknown",
            "text": body,
            "permalink": f"https://reddit.com{post.permalink}",
            "created_utc": float(getattr(post, "created_utc", 0.0) or 0.0),
        })
    return items
