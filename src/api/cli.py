# src/api/cli.py
import sys
from src.qa.suggest import answer
# from src.qa.feedback import save_feedback  # optional

def main():
    if len(sys.argv) < 2:
        print('Usage: python -m src.api.cli "your question ..."')
        sys.exit(1)
    q = sys.argv[1]
    res = answer(q, k=5)
    print(res["answer"])
    # Optionally record feedback:
    # save_feedback(q, accepted_complaint_id=None, accepted_rule_id=None, helpful=True)

if __name__ == "__main__":
    main()
