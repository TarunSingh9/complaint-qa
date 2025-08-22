from src.db import exec_many

def save_feedback(question, accepted_complaint_id=None, accepted_rule_id=None, helpful=True, user_notes=None):
    exec_many("""
      INSERT INTO feedback(question, accepted_complaint_id, accepted_rule_id, helpful, user_notes)
      VALUES(%s,%s,%s,%s,%s)
    """, [(question, accepted_complaint_id, accepted_rule_id, 1 if helpful else 0, user_notes)])
