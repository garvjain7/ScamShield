import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.scorer import compute_verdict


def _verdict(**kwargs):
    defaults = dict(company_name="Test Co", google_result=None, reddit_result=None,
                    whois_result=None, mca21_result=None, nlp_signals=[], form_hash="abc")
    defaults.update(kwargs)
    return compute_verdict(**defaults)


def test_clean_company_is_legit():
    v = _verdict(mca21_result=True, whois_result={"age_days": 800})
    assert v["level"] == "LEGIT"


def test_payment_request_pushes_to_suspicious():
    v = _verdict(nlp_signals=[{"type": "PAYMENT_REQUEST", "context": "pay fee", "weight": 45}])
    assert v["level"] in ("SUSPICIOUS", "SCAM")


def test_multiple_signals_push_to_scam():
    signals = [
        {"type": "PAYMENT_REQUEST",        "context": "pay 500", "weight": 45},
        {"type": "SENSITIVE_DATA_REQUESTED","context": "aadhar",  "weight": 35},
    ]
    v = _verdict(nlp_signals=signals, mca21_result=False,
                 whois_result={"age_days": 20})
    assert v["level"] == "SCAM"
