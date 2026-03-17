import re

_COMPANY_PATTERNS = [
    re.compile(
        r'(?:internship\s+at|working\s+at|join\s+us\s+at|company\s*[:\-]\s*)'
        r'([A-Z][A-Za-z\s&.]{2,40})', re.IGNORECASE),
    re.compile(
        r'^([A-Z][A-Za-z\s&.]{2,40}(?:Pvt|Ltd|Limited|Solutions|Technologies))',
        re.MULTILINE),
]


def extract_company_name(text: str) -> str | None:
    for p in _COMPANY_PATTERNS:
        m = p.search(text)
        if m:
            return m.group(1).strip()
    return None


def extract_domain(text: str) -> str | None:
    m = re.search(r'[\w.+-]+@([\w.-]+\.[a-z]{2,})', text, re.IGNORECASE)
    if m:
        return m.group(1).lower()
    m = re.search(r'https?://([\w.-]+)', text)
    if m:
        return m.group(1).lower()
    return None
