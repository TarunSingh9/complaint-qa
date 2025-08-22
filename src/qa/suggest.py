import json
from src.db import fetch_all
from src.search.retrieve import query_topk

def apply_rules(question):
    rules = fetch_all("SELECT id, name, include_keywords, exclude_keywords, solution_steps, weight FROM solution_rules WHERE is_active=1")
    q = question.lower()
    candidates = []
    for r in rules:
        inc = set(json.loads(r["include_keywords"]))
        exc = set(json.loads(r["exclude_keywords"] or "[]"))
        if all(k in q for k in inc) and not any(k in q for k in exc):
            candidates.append((r["id"], r["name"], json.loads(r["solution_steps"]), r["weight"]))
    candidates.sort(key=lambda x: -x[3])
    return candidates

def answer(question, k=5):
    # 1) retrieve similar complaints
    top = query_topk(question, k=k)
    if not top:
        return {"answer": "No similar complaints found.", "matches": [], "rules": []}

    ids_str = ",".join(str(cid) for cid,_ in top)
    rows = fetch_all(f"""
      SELECT c.id, p.plant_code, c.issue, c.comment
      FROM complaints c JOIN plants p ON p.id=c.plant_id
      WHERE c.id IN ({ids_str})
    """)

    # 2) rule-based suggestions
    rules = apply_rules(question)

    # 3) compose final suggestion
    best = sorted(rows, key=lambda r: next(s for (cid,s) in top if cid==r["id"]), reverse=True)
    suggestion = []
    if rules:
        suggestion.append("Rule-based fix:\n- " + "\n- ".join(rules[0][2]))
    suggestion.append("Similar past cases (Issue → Comment):")
    for r in best:
        suggestion.append(f"- [{r['plant_code']}] {r['issue']} → {r['comment'] or '(no comment)'}")
    return {"answer": "\n".join(suggestion), "matches": best, "rules": rules}
