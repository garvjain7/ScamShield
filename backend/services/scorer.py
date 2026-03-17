from config import settings


def compute_verdict(
    company_name, google_result, reddit_result,
    whois_result, mca21_result, nlp_signals, form_hash
) -> dict:
    score   = 0
    sources = []

    # Google search hits
    if google_result and google_result.get("hits"):
        score += min(len(google_result["hits"]) * 10, 50)
        sources += google_result["hits"]

    # Reddit posts
    if reddit_result and reddit_result.get("posts"):
        score += min(len(reddit_result["posts"]) * 12, 40)
        sources += reddit_result["posts"]

    # MCA21 not registered
    if mca21_result is False:
        score += 20

    # Domain age
    domain_age = None
    if isinstance(whois_result, dict):
        domain_age = whois_result.get("age_days")
        if domain_age is not None:
            if   domain_age < 30:  score += 30
            elif domain_age < 90:  score += 20
            elif domain_age < 180: score += 10

    # NLP signals from the form itself
    for sig in (nlp_signals or []):
        score += sig.get("weight", 0)

    # Classification
    if   score >= settings.SCAM_THRESHOLD:       level = "SCAM"
    elif score >= settings.SUSPICIOUS_THRESHOLD: level = "SUSPICIOUS"
    else:                                         level = "LEGIT"

    return {
        "company_name":     company_name or "Unknown",
        "level":            level,
        "risk_score":       score,
        "mca21_registered": mca21_result,
        "domain_age_days":  domain_age,
        "sources":          sources[:6],
        "nlp_signals":      nlp_signals or [],
        "form_hash":        form_hash,
    }
