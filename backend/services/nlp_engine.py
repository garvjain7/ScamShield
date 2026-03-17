import re

PAYMENT_VERBS  = {"pay", "submit", "deposit", "transfer", "remit", "send", "contribute"}
AMOUNT_WORDS   = {"fee", "charge", "amount", "payment", "rupees", "\u20b9", "rs", "cost", "deposit"}
VAGUE_ROLES    = {"business development", "digital marketing", "social media",
                  "data entry", "marketing intern", "work from home"}
SENSITIVE_DATA = {"aadhar", "aadhaar", "pan card", "bank account",
                  "ifsc", "upi", "account number", "passport"}
URGENCY_RE     = re.compile(
    r"only\s*\d+\s*seats|last\s+chance|expires\s+today|hurry|"
    r"limited\s+slots|closing\s+soon|apply\s+before", re.IGNORECASE)
REFERRAL_RE    = re.compile(
    r"refer\s+and\s+earn|bring\s+.*friend|downline|upline|network\s+marketing",
    re.IGNORECASE)


def extract_signals(text: str, nlp) -> list:
    doc    = nlp(text[:4000])
    signals = []
    text_l  = text.lower()

    # 1. Payment request via dependency parse
    seen_payment = False
    for token in doc:
        if token.lemma_.lower() in PAYMENT_VERBS and not seen_payment:
            sub = " ".join(t.text.lower() for t in token.subtree)
            if any(w in sub for w in AMOUNT_WORDS):
                signals.append({
                    "type":    "PAYMENT_REQUEST",
                    "context": token.sent.text[:120],
                    "weight":  45,
                })
                seen_payment = True

    # 2. Sensitive data in the initial application form
    for item in SENSITIVE_DATA:
        if item in text_l:
            signals.append({
                "type":    "SENSITIVE_DATA_REQUESTED",
                "context": item,
                "weight":  35,
            })
            break   # one hit is enough

    # 3. Vague job title
    for chunk in doc.noun_chunks:
        if chunk.text.lower() in VAGUE_ROLES:
            signals.append({
                "type":    "VAGUE_ROLE",
                "context": chunk.text,
                "weight":  10,
            })
            break

    # 4. Urgency language
    if URGENCY_RE.search(text):
        signals.append({
            "type":    "URGENCY_LANGUAGE",
            "context": "urgency or scarcity language detected",
            "weight":  8,
        })

    # 5. Referral / MLM scheme
    if REFERRAL_RE.search(text):
        signals.append({
            "type":    "REFERRAL_SCHEME",
            "context": "referral or network marketing language detected",
            "weight":  30,
        })

    # Deduplicate by type
    seen, unique = set(), []
    for s in signals:
        if s["type"] not in seen:
            seen.add(s["type"])
            unique.append(s)

    return unique
