from src.db import fetch_all
from src.nlp.tfidf import TfIdf
from src.search.vector_store import save_vectors

def run():
    docs = fetch_all("SELECT id, issue, comment FROM complaints ORDER BY id")
    texts = [(d["issue"] or "") + " " + (d["comment"] or "") for d in docs]
    model = TfIdf().fit(texts)
    X = model.transform(texts)
    save_vectors([d["id"] for d in docs], X)
    # Persist model vocab & idf as a JSON row or local file if needed (kept simple here)
