"""Run every sample email through the real triage agent and score it.

Needs OPENAI_API_KEY. Each file in tests/samples is named
<expected_category>__<description>.eml.

    python evals/run_triage_eval.py [samples_dir]
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from landscape_agents.email_message import Email
from landscape_agents.triage.agent import build_triage_agent, classify
from landscape_agents.triage.policy import TriageSettings, decide

DEFAULT_SAMPLES = Path(__file__).resolve().parents[1] / "tests" / "samples"


async def main(samples_dir: Path) -> int:
    agent = build_triage_agent()
    settings = TriageSettings.load()
    paths = sorted(samples_dir.glob("*.eml"))
    emails = [Email.from_eml(p) for p in paths]
    results = await asyncio.gather(*(classify(e, agent) for e in emails))

    wrong = 0
    for path, email, result in zip(paths, emails, results):
        expected = path.name.split("__")[0]
        decision = decide(email, result, settings)
        ok = result.category.value == expected
        wrong += not ok
        print(
            f"{'ok  ' if ok else 'MISS'} {path.name:42} "
            f"-> {result.category.value:16} {result.confidence:.2f}  "
            f"{', '.join(decision.labels)}"
        )
        if not ok:
            print(f"     expected {expected}; reason given: {result.reason}")
    print(f"\n{len(paths) - wrong}/{len(paths)} correct")
    return 1 if wrong else 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SAMPLES
    sys.exit(asyncio.run(main(target)))
