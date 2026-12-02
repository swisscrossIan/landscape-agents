"""Business rules applied to the agent's reading of an email.

The agent judges language. Everything here is a fixed rule, driven by
settings/triage.toml, so the outcome is the same every time.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from landscape_agents.email_message import Email
from landscape_agents.paths import SETTINGS_DIR
from landscape_agents.triage.models import Category, TriageDecision, TriageResult


@dataclass(frozen=True)
class TriageSettings:
    confidence_threshold: float
    etransfer_sender_domains: frozenset[str]
    labels: dict[str, str]

    @classmethod
    def load(cls, path: Path | None = None) -> TriageSettings:
        raw = tomllib.loads((path or SETTINGS_DIR / "triage.toml").read_text())
        labels = raw["labels"]
        missing = {c.value for c in Category} | {"needs_review", "urgent"}
        missing -= labels.keys()
        if missing:
            raise ValueError(f"triage.toml [labels] is missing: {sorted(missing)}")
        return cls(
            confidence_threshold=float(raw["confidence_threshold"]),
            etransfer_sender_domains=frozenset(
                d.lower() for d in raw["etransfer_sender_domains"]
            ),
            labels=labels,
        )


def decide(email: Email, result: TriageResult, settings: TriageSettings) -> TriageDecision:
    notes: list[str] = []
    needs_review = False

    if result.confidence < settings.confidence_threshold:
        needs_review = True
        notes.append(
            f"Confidence {result.confidence:.2f} is below "
            f"{settings.confidence_threshold:.2f}."
        )

    if (
        result.category is Category.E_TRANSFER
        and email.sender_domain not in settings.etransfer_sender_domains
    ):
        needs_review = True
        notes.append(
            f"E-transfer notice from unexpected sender {email.sender_address!r}: "
            "possible phishing. Do not click links; check the banking app."
        )

    labels = [settings.labels[result.category.value]]
    if needs_review:
        labels.append(settings.labels["needs_review"])
    if result.urgent:
        labels.append(settings.labels["urgent"])

    return TriageDecision(
        category=result.category,
        labels=labels,
        needs_review=needs_review,
        urgent=result.urgent,
        notes=notes,
    )
