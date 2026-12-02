from pathlib import Path

from landscape_agents.email_message import MAX_BODY_CHARS, Email
from landscape_agents.triage.agent import build_triage_agent
from landscape_agents.triage.models import Category, TriageResult

SAMPLES = Path(__file__).parent / "samples"


def test_eml_is_parsed():
    email = Email.from_eml(SAMPLES / "e_transfer__deposit.eml")
    assert email.sender_address == "notify@payments.interac.ca"
    assert email.sender_domain == "payments.interac.ca"
    assert email.sender_name == "Interac e-Transfer"
    assert "PRIYA NAIR" in email.subject
    assert "$245.00" in email.body


def test_prompt_truncates_long_bodies():
    email = Email("", "a@b.example", "s", "#" * (MAX_BODY_CHARS * 2))
    assert email.as_prompt().count("#") == MAX_BODY_CHARS


def test_every_sample_is_named_for_a_real_category():
    names = {p.name.split("__")[0] for p in SAMPLES.glob("*.eml")}
    assert names == {c.value for c in Category}


def test_agent_is_built_with_instructions_and_no_tools():
    agent = build_triage_agent()
    assert agent.output_type is TriageResult
    assert "landscaping" in agent.instructions
    assert agent.tools == []
    assert agent.handoffs == []
