import httpx
from config import settings


async def search_google(company_name: str | None) -> dict:
    if not company_name or not settings.GOOGLE_CSE_API_KEY:
        return {"hits": []}

    query = (
        f'"{company_name}" '
        f'(scam OR fraud OR "fake internship" OR complaint OR cheated OR "registration fee") '
        f'site:reddit.com OR site:quora.com OR site:mouthshut.com OR site:consumercomplaints.in'
    )
    params = {
        "key":         settings.GOOGLE_CSE_API_KEY,
        "cx":          settings.GOOGLE_CSE_ID,
        "q":           query,
        "num":         8,
        "dateRestrict": "y3",
    }

    async with httpx.AsyncClient(timeout=8.0) as client:
        try:
            r = await client.get("https://www.googleapis.com/customsearch/v1", params=params)
            r.raise_for_status()
        except Exception:
            return {"hits": []}

    items = r.json().get("items", [])
    return {
        "hits": [
            {
                "title":   i["title"],
                "url":     i["link"],
                "snippet": i.get("snippet", ""),
                "source":  i.get("displayLink", ""),
            }
            for i in items
        ]
    }
