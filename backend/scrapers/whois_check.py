import whois
from datetime import datetime, timezone


def check_domain_age(domain: str | None) -> dict | None:
    if not domain:
        return None
    try:
        info     = whois.whois(domain)
        creation = info.creation_date
        if isinstance(creation, list):
            creation = creation[0]
        if not creation:
            return None
        if creation.tzinfo is None:
            creation = creation.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - creation).days
        return {"domain": domain, "age_days": age_days, "created": creation.isoformat()}
    except Exception:
        return None
