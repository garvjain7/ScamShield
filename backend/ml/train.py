"""
Weekly retraining script — run manually:
    python ml/train.py
Then:
    python -m spacy train ml/config.cfg --output ml/spacy_model

Meaningful results start around 200+ labeled feedback rows.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import spacy
from spacy.tokens import DocBin
import psycopg2
from config import settings


def export_training_data() -> int:
    conn = psycopg2.connect(settings.DATABASE_URL)
    cur  = conn.cursor()
    cur.execute("""
        SELECT form_text, user_verdict
        FROM user_feedback
        WHERE user_verdict IN ('CONFIRM_SCAM', 'FALSE_POSITIVE')
          AND form_text IS NOT NULL
          AND LENGTH(form_text) > 100
    """)
    rows = cur.fetchall()
    conn.close()

    nlp = spacy.blank("en")
    db  = DocBin()

    for form_text, verdict in rows:
        doc = nlp.make_doc(form_text[:2000])
        doc.cats = {
            "SCAM":  1.0 if verdict == "CONFIRM_SCAM"   else 0.0,
            "LEGIT": 1.0 if verdict == "FALSE_POSITIVE" else 0.0,
        }
        db.add(doc)

    os.makedirs("ml", exist_ok=True)
    db.to_disk("ml/train.spacy")
    print(f"Exported {len(rows)} training examples to ml/train.spacy")
    return len(rows)


if __name__ == "__main__":
    n = export_training_data()
    if n < 50:
        print(f"Only {n} examples — collect more user feedback before retraining.")
    else:
        print("Run: python -m spacy train ml/config.cfg --output ml/spacy_model")
