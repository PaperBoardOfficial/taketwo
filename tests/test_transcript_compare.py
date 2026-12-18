"""A transcript match must not certify speech, or hide a short but material error."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "helpers"))
from transcribe import compare


def check(heard, script):
    return compare([{"text": word} for word in heard.split()], script)


def test_high_similarity_does_not_hide_wrong_brand():
    script = "Read what people say about the service on Trustpilot before you decide whether to try it today"
    result = check(script.replace("Trustpilot", "Trustpilor"), script)
    assert result["similarity"] > .88
    assert result["verdict"] == "listen"
    assert [(d["script"], d["heard"]) for d in result["differences"]] == [("trustpilot", "trustpilor")]


def test_exact_asr_match_does_not_certify_pronunciation():
    result = check("Read the reviews on Trustpilot", "Read the reviews on Trustpilot")
    assert result["verdict"] == "transcript_match"
    assert result["scope"] == "transcript_text_only"
    assert result["pronunciation"] == "unverified"


def test_normal_formatting_does_not_create_a_repair_request():
    result = check("Bright Ledger could help find five thousand dollars", "BrightLedger could help find $5,000.")
    assert result["verdict"] == "transcript_match"
    assert not result["differences"]


@pytest.mark.parametrize(("heard", "script"), [
    ("If you qualify you can check today", "If you qualify you can claim today"),
    ("You can check and can claim today", "You can check and you can claim today"),
    ("You you can check today", "You can check today"),
    ("Check before you pay", "Pay before you check"),
    ("You do qualify today", "You do not qualify today"),
    ("One hundred thousand users", "Two hundred thousand users"),
])
def test_each_ordered_difference_needs_inspection(heard, script):
    result = check(heard, script)
    assert result["verdict"] == "listen"
    assert result["differences"]


@pytest.mark.parametrize(("heard", "script"), [("", ""), ("", "Read this"), ("Read this", "")])
def test_empty_input_cannot_match(heard, script):
    assert check(heard, script)["verdict"] == "listen"
