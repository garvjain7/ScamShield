from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import UserFeedback, Company


async def insert_feedback(db: AsyncSession, data: dict) -> None:
    fb = UserFeedback(**data)
    db.add(fb)
    await db.commit()


async def get_scam_report_count(db: AsyncSession, company_name: str) -> int:
    result = await db.execute(
        select(func.count()).where(
            UserFeedback.company_name == company_name,
            UserFeedback.user_verdict == "CONFIRM_SCAM",
        )
    )
    return result.scalar() or 0


async def find_connected_scams(db: AsyncSession, phone: str, email: str) -> list:
    """Self-join on phone / email — poor man's graph query for MVP."""
    rows = await db.execute(
        text("""
            SELECT DISTINCT c2.name, c2.verdict, 'shared_phone' AS via
            FROM companies c1
            JOIN companies c2 ON c1.contact_phone = c2.contact_phone AND c1.id != c2.id
            WHERE c1.contact_phone = :phone AND c2.verdict = 'SCAM'

            UNION

            SELECT DISTINCT c2.name, c2.verdict, 'shared_email' AS via
            FROM companies c1
            JOIN companies c2 ON c1.contact_email = c2.contact_email AND c1.id != c2.id
            WHERE c1.contact_email = :email AND c2.verdict = 'SCAM'
        """),
        {"phone": phone or "", "email": email or ""},
    )
    return rows.mappings().all()


async def fuzzy_lookup_company(db: AsyncSession, name: str) -> dict | None:
    """pg_trgm fuzzy match. Requires pg_trgm extension (see migrations)."""
    rows = await db.execute(
        text("""
            SELECT *, similarity(name_normalized, :name) AS sim
            FROM companies
            WHERE name_normalized % :name
            ORDER BY sim DESC
            LIMIT 1
        """),
        {"name": name.lower()},
    )
    row = rows.mappings().first()
    return dict(row) if row else None
