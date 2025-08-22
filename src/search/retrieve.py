import numpy as np
from src.search.vector_store import load_all_vectors
from src.nlp.tfidf import TfIdf, cosine_topk

# For simplicity, rebuild a query-only TfIdf with the stored vocab/idf.
# In a real setup, persist vocab/idf from retrain; here we recompute
# from all docs (works because we can load texts).
def query_topk(question: str, k=5):
    ids, mat, texts = load_all_vectors()
    tfidf = TfIdf().fit(texts)      # same vocabulary
    qv = tfidf.transform([question])[0]
    idx, sims = cosine_topk(qv, mat, k=k)
    return [(int(ids[i]), float(sims[j])) for j,i in enumerate(idx)]
