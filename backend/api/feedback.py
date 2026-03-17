from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from db.queries import insert_feedback, get_scam_report_count
from services.cache_service import invalidate_cache

router = APIRouter()


class FeedbackRequest(BaseModel):
    company_name:   str
    system_verdict: str
    user_verdict:   str    # CONFIRM_SCAM | FALSE_POSITIVE | CONFIRMED_PROCEED
    action_taken:   str    # PANEL_FEEDBACK | USER_OVERRIDE | HEEDED_WARNING
    form_hash:      str


@router.post("/feedback")
async def feedback(body: FeedbackRequest, db: AsyncSession = Depends(get_db)):
    await insert_feedback(db, body.model_dump())

    # If 3+ users confirmed a scam, bust the Redis cache so the next
    # request re-scores with the updated DB data factored in.
    count = await get_scam_report_count(db, body.company_name)
    if count >= 3:
        await invalidate_cache(body.form_hash)

    return {"ok": True}
