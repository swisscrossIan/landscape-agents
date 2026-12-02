"""The triage agent: reads one email and reports what kind it is.

It has no tools. It cannot send, delete, or click anything; it only
fills in a TriageResult.
"""

from __future__ import annotations

import os

from agents import Agent, Runner

from landscape_agents.email_message import Email
from landscape_agents.paths import INSTRUCTIONS_DIR
from landscape_agents.triage.models import TriageResult


def build_triage_agent() -> Agent:
    instructions = (INSTRUCTIONS_DIR / "triage.md").read_text()
    kwargs = {}
    if model := os.environ.get("TRIAGE_MODEL"):
        kwargs["model"] = model
    return Agent(
        name="Email triage",
        instructions=instructions,
        output_type=TriageResult,
        **kwargs,
    )


async def classify(email: Email, agent: Agent | None = None) -> TriageResult:
    result = await Runner.run(agent or build_triage_agent(), email.as_prompt())
    return result.final_output_as(TriageResult)
