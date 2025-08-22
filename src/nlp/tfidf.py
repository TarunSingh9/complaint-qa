import numpy as np
from collections import Counter
from src.nlp.tokenize import tokenize

class TfIdf:
    def __init__(self):
        self.vocab = {}       # token -> idx
        self.idf = None       # (V,)
        self.dim = 0

    def fit(self, texts):
        # build vocab and document frequencies
        df = Counter()
        tokenized = []
        for t in texts:
            toks = tokenize(t)
            tokenized.append(set(toks))
            df.update(set(toks))
        self.vocab = {tok:i for i,(tok,_) in enumerate(sorted(df.items()))}
        self.dim = len(self.vocab)
        N = len(texts)
        # idf = log((N+1)/(df+1)) + 1
        idf_vals = np.zeros(self.dim)
        for tok, i in self.vocab.items():
            idf_vals[i] = np.log((N + 1) / (df[tok] + 1)) + 1.0
        self.idf = idf_vals
        return self

    def transform(self, texts):
        X = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, t in enumerate(texts):
            toks = tokenize(t)
            if not toks:
                continue
            tf = Counter(toks)
            for tok, cnt in tf.items():
                idx = self.vocab.get(tok)
                if idx is not None:
                    X[row, idx] = cnt
            # tf-idf
            X[row] *= self.idf
            # L2 normalize
            norm = np.linalg.norm(X[row]) + 1e-9
            X[row] /= norm
        return X

def cosine_topk(query_vec: np.ndarray, doc_matrix: np.ndarray, k=5):
    # doc_matrix and query_vec are L2-normalized
    sims = doc_matrix @ query_vec  # (D,)
    idx = np.argpartition(-sims, min(k, len(sims)-1))[:k]
    idx = idx[np.argsort(-sims[idx])]
    return idx, sims[idx]
