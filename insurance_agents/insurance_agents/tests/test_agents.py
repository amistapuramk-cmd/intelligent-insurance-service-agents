import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from database import init_db
from agents.router import Router

init_db(reset=True)


def test_policy_lookup():
    r = Router().handle("a", "Show policy POL1001")
    assert "Health" in r.text and r.agent == "Policy Agent"


def test_claim_status():
    r = Router().handle("b", "status of CLM2002")
    assert "Under Review" in r.text


def test_file_claim_flow():
    rt = Router()
    assert "policy number" in rt.handle("c", "I want to file a claim").text
    assert "describe" in rt.handle("c", "POL1002").text.lower()
    r = rt.handle("c", "Car hit a pole, front damage")
    assert "CLM" in r.text


def test_quote_flow():
    rt = Router()
    rt.handle("d", "I need a health quote")
    rt.handle("d", "35")
    r = rt.handle("d", "5 lakh")
    assert "premium" in r.text.lower()


def test_faq():
    assert Router().handle("e", "what is the waiting period?").agent == "FAQ Agent"
