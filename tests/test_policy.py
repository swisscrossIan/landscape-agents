import pytest

from landscape_agents.email_message import Email
from landscape_agents.triage.models import Category, TriageResult
from landscape_agents.triage.policy import TriageSettings, decide

SETTINGS = TriageSettings.load()
INTERAC = "notify@payments.interac.ca"


def email(sender: str = "someone@mail.example") -> Email:
    return Email(sender_name="", sender_address=sender, subject="s", body="b")


def result(category: Category, confidence: float = 0.95, urgent: bool = False) -> TriageResult:
    return TriageResult(
        category=category, urgent=urgent, confidence=confidence, summary="s", reason="r"
    )


@pytest.mark.parametrize("category", list(Category))
def test_confident_result_gets_only_its_category_label(category):
    sender = INTERAC if category is Category.E_TRANSFER else "someone@mail.example"
    decision = decide(email(sender), result(category), SETTINGS)
    assert decision.labels == [SETTINGS.labels[category.value]]
    assert not decision.needs_review


def test_low_confidence_goes_to_review():
    decision = decide(email(), result(Category.LEAD, confidence=0.5), SETTINGS)
    assert decision.needs_review
    assert decision.labels == ["Agent/Lead", "Agent/Needs review"]


def test_confidence_at_threshold_is_accepted():
    at = SETTINGS.confidence_threshold
    assert not decide(email(), result(Category.LEAD, confidence=at), SETTINGS).needs_review


def test_urgent_adds_urgent_label():
    decision = decide(email(), result(Category.EXISTING_CLIENT, urgent=True), SETTINGS)
    assert decision.labels == ["Agent/Client", "Agent/Urgent"]


def test_etransfer_from_unknown_sender_is_flagged_even_when_confident():
    decision = decide(
        email("notify@interac-deposit-secure.example"),
        result(Category.E_TRANSFER, confidence=0.99),
        SETTINGS,
    )
    assert decision.needs_review
    assert "Agent/Needs review" in decision.labels
    assert any("phishing" in note for note in decision.notes)


def test_etransfer_lookalike_subdomain_is_flagged():
    decision = decide(
        email("notify@payments.interac.ca.evil.example"),
        result(Category.E_TRANSFER),
        SETTINGS,
    )
    assert decision.needs_review


def test_settings_reject_missing_label(tmp_path):
    bad = tmp_path / "triage.toml"
    bad.write_text(
        'confidence_threshold = 0.75\netransfer_sender_domains = []\n[labels]\nlead = "x"\n'
    )
    with pytest.raises(ValueError, match="missing"):
        TriageSettings.load(bad)
