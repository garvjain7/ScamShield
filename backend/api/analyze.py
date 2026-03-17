from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, field_validator
from services.search_engine import run_full_analysis
from services.cache_service import get_cached_verdict, set_cached_verdict
from config import settings

router = APIRouter()


class AnalyzeRequest(BaseModel):
    text: str
    hash: str

    @field_validator("text")
    @classmethod
    def text_must_be_meaningful(cls, v):
        if len(v.strip()) < 50:
            raise ValueError("text too short")
        return v[:4000]   # hard cap


class VerdictResponse(BaseModel):
    company_name:     str | None
    level:            str
    risk_score:       int
    mca21_registered: bool | None
    domain_age_days:  int | None
    sources:          list
    nlp_signals:      list
    form_hash:        str


@router.post("/analyze", response_model=VerdictResponse)
async def analyze(request: Request, body: AnalyzeRequest):
    # 1. Redis cache hit — return instantly
    cached = await get_cached_verdict(body.hash)
    if cached:
        return cached

    # 2. Full analysis pipeline
    verdict = await run_full_analysis(body.text, body.hash, request.app.state.nlp)

    # 3. Cache result in Redis
    await set_cached_verdict(body.hash, verdict)

    return verdict
