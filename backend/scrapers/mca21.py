import httpx
import re


async def check_mca21(company_name: str | None) -> bool | None:
    """True = found, False = not found, None = check failed."""
    if not company_name:
        return None

    clean = re.sub(
        r"\b(pvt|ltd|private|limited|solutions|services|tech|technologies)\b",
        "", company_name, flags=re.IGNORECASE,
    ).strip()

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            r = await client.get(
                "https://www.mca.gov.in/mcafoportal/viewCompanyMasterData.do",
                params={"companyName": clean},
                headers={"User-Agent": "Mozilla/5.0",
                         "Referer": "https://www.mca.gov.in/"},
            )
            return "CIN" in r.text or "Company Identification" in r.text
        except Exception:
            return None
