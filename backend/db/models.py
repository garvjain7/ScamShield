from sqlalchemy import Column, Integer, Text, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from db.database import Base


class Company(Base):
    __tablename__ = "companies"

    id               = Column(Integer, primary_key=True, index=True)
    name             = Column(Text, nullable=False)
    name_normalized  = Column(Text, index=True)
    email_domain     = Column(Text)
    contact_phone    = Column(Text, index=True)   # for self-join graph queries
    contact_email    = Column(Text, index=True)
    mca21_registered = Column(Boolean)
    domain_age_days  = Column(Integer)
    risk_score       = Column(Integer, default=0)
    verdict          = Column(Text, default="UNKNOWN")
    first_seen       = Column(DateTime(timezone=True), server_default=func.now())
    last_updated     = Column(DateTime(timezone=True), onupdate=func.now())


class Report(Base):
    __tablename__ = "reports"

    id           = Column(Integer, primary_key=True, index=True)
    company_name = Column(Text, index=True)
    source       = Column(Text)         # 'reddit' | 'google_cse' | 'user_report'
    source_url   = Column(Text)
    snippet      = Column(Text)
    ingested_at  = Column(DateTime(timezone=True), server_default=func.now())


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id             = Column(Integer, primary_key=True, index=True)
    company_name   = Column(Text, index=True)
    form_text      = Column(Text)        # raw — seeds future spaCy retraining
    nlp_signals    = Column(JSON)
    system_verdict = Column(Text)
    user_verdict   = Column(Text)        # CONFIRM_SCAM | FALSE_POSITIVE | CONFIRMED_PROCEED
    action_taken   = Column(Text)        # PANEL_FEEDBACK | USER_OVERRIDE | HEEDED_WARNING
    created_at     = Column(DateTime(timezone=True), server_default=func.now())
