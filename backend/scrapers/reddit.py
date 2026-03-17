import httpx


async def search_reddit(company_name: str | None) -> dict:
    if not company_name:
        return {"posts": []}

    params  = {"q": f"{company_name} scam internship", "limit": 10, "t": "all", "sort": "relevance"}
    headers = {"User-Agent": "ScamShield/1.0 (internship scam detector)"}

    async with httpx.AsyncClient(timeout=8.0) as client:
        try:
            r = await client.get("https://www.reddit.com/search.json",
                                 params=params, headers=headers)
            r.raise_for_status()
        except Exception:
            return {"posts": []}

    children = r.json().get("data", {}).get("children", [])
    posts = []
    for child in children:
        d = child["data"]
        if d.get("score", 0) < 1:
            continue
        posts.append({
            "title":   d["title"],
            "url":     f"https://reddit.com{d['permalink']}",
            "snippet": d.get("selftext", "")[:200],
            "source":  "reddit.com",
            "score":   d["score"],
        })
    return {"posts": posts}
