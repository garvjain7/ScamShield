import asyncio
from scrapers.google_cse  import search_google
from scrapers.reddit      import search_reddit
from scrapers.whois_check import check_domain_age
from scrapers.mca21       import check_mca21
from services.nlp_engine  import extract_signals
from services.scorer      import compute_verdict
from utils.extract_meta   import extract_company_name, extract_domain


async def run_full_analysis(text: str, form_hash: str, nlp) -> dict:
    company_name = extract_company_name(text)
    domain       = extract_domain(text)

    # All IO-bound calls run concurrently
    results = await asyncio.gather(
        search_google(company_name),
        search_reddit(company_name),
        check_domain_age(domain),
        check_mca21(company_name),
        return_exceptions=True,
    )

    google_r, reddit_r, whois_r, mca21_r = [
        r if not isinstance(r, Exception) else None
        for r in results
    ]

    # NLP is CPU-bound and fast (~30–80 ms) — run synchronously
    nlp_signals = extract_signals(text, nlp)

    return compute_verdict(
        company_name  = company_name,
        google_result = google_r,
        reddit_result = reddit_r,
        whois_result  = whois_r,
        mca21_result  = mca21_r,
        nlp_signals   = nlp_signals,
        form_hash     = form_hash,
    )
