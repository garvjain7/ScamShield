import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import spacy
from services.nlp_engine import extract_signals

nlp = spacy.load("en_core_web_md")


def test_detects_payment_request():
    text = "Please pay a registration fee of Rs 500 to confirm your internship."
    sigs = extract_signals(text, nlp)
    assert any(s["type"] == "PAYMENT_REQUEST" for s in sigs)


def test_detects_sensitive_data():
    text = "Please provide your Aadhar number and bank account details."
    sigs = extract_signals(text, nlp)
    assert any(s["type"] == "SENSITIVE_DATA_REQUESTED" for s in sigs)


def test_clean_text_has_no_signals():
    text = "We are hiring software interns. Stipend: Rs 15000/month. No fees required."
    sigs = extract_signals(text, nlp)
    assert len(sigs) == 0
