import re
import regex as re2

URL_RE = re.compile(r'https?://\S+|www\.\S+')
MENTION_RE = re.compile(r'[@#]\w+')
MULTISPACE_RE = re.compile(r'\s+')

def clean_text(text: str) -> str:
    if not text:
        return ""
    t = text.strip()
    t = URL_RE.sub('', t)
    t = MENTION_RE.sub('', t)
    # Replace emoji with space to avoid OOV oddities; requires 'regex' package
    t = re2.sub(r'\p{Emoji}', ' ', t)
    t = MULTISPACE_RE.sub(' ', t)
    return t.strip().lower()
