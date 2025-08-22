import io, numpy as np
from src.db import exec_many, fetch_all

def save_vectors(complaint_ids, vectors):
    # store as .npy bytes per row
    rows = []
    for cid, v in zip(complaint_ids, vectors):
        buf = io.BytesIO()
        np.save(buf, v.astype(np.float32))
        rows.append((cid, vectors.shape[1], buf.getvalue()))
    exec_many("""
        REPLACE INTO complaint_vectors(complaint_id, dim, vector)
        VALUES(%s,%s,%s)
    """, rows)

def load_all_vectors():
    rows = fetch_all("""
      SELECT cv.complaint_id, cv.dim, cv.vector, c.issue, c.comment
      FROM complaint_vectors cv JOIN complaints c ON c.id=cv.complaint_id
    """)
    ids, texts, mats = [], [], []
    for r in rows:
        vec = np.load(io.BytesIO(r["vector"]))
        mats.append(vec)
        ids.append(r["complaint_id"])
        texts.append((r["issue"] or "") + " " + (r["comment"] or ""))
    return np.array(ids), np.vstack(mats), texts
