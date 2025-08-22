import re

_ws = re.compile(r"\s+")
def normalize_text(s: str) -> str:
    s = s.strip().lower()
    s = _ws.sub(" ", s)
    return s
