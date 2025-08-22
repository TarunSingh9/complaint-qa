import re
TOKEN = re.compile(r"[a-z0-9]+")
STOP = set(["the","and","a","an","of","to","for","in","on","at","is","are","was","were","by"])

def tokenize(text: str):
    return [t for t in TOKEN.findall(text) if t not in STOP and len(t) > 1]
