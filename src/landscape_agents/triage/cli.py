"""Sort one saved email (.eml file) and print the decision.

    triage path/to/message.eml
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from landscape_agents.email_message import Email
from landscape_agents.triage.agent import classify
from landscape_agents.triage.policy import TriageSettings, decide


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eml", type=Path, help="a saved .eml file")
    args = parser.parse_args()

    email = Email.from_eml(args.eml)
    result = asyncio.run(classify(email))
    decision = decide(email, result, TriageSettings.load())

    print(f"From:       {email.sender_address}")
    print(f"Subject:    {email.subject}")
    print(f"Category:   {result.category.value}  (confidence {result.confidence:.2f})")
    print(f"Summary:    {result.summary}")
    print(f"Reason:     {result.reason}")
    print(f"Labels:     {', '.join(decision.labels)}")
    for note in decision.notes:
        print(f"Note:       {note}")


if __name__ == "__main__":
    main()
