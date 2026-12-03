# landscape-agents

AI agents that help run a landscaping business, hosted in **OpenAI**.
First job: **email triage and lead management**, target April 2027.
More focused agents (scheduling, follow-ups, quoting) are added one at
a time.

**Status (2026-12-03):** email triage is written and tested on made-up
emails. It has not been run against a real model or a real inbox. The
hosting design is being reworked around OpenAI's Agents API (see
Decisions 1 and Next steps).

## Decisions

Settled with the developer and the business owner. Do not reopen these
without asking.

1. **Everything is hosted in OpenAI** (decided 2026-12-03). The owner
   needs it turnkey and accessible from one place, so agents run on
   OpenAI's hosted **Agents API** (platform.openai.com → Agents: agent
   definitions, environments, sessions, vault), not on a separate
   rented host. This replaces the earlier plan of a small host such as
   Render or Railway.
2. **Several focused agents, not one big one.** One agent per kind of
   work. A triage step sorts first; a specialist handles each category
   that needs real work.
3. **Agents judge language; code applies rules.** Anything that is a
   lookup (is snow removal open, is the address in the service area)
   is a fixed rule driven by settings, so the answer is the same every
   time and the owner can change it.
4. **Email is input only.** Anyone can send email, so email content is
   never treated as instructions to an agent.
5. **Google Chat is the control channel** (chosen over WhatsApp). One
   private space, members inside the business only. Agents post alerts
   and drafts there; the owner approves and gives everyday instructions
   there.
6. **Structural settings stay out of chat.** Service area, seasons,
   prices, and which integrations are on live in the settings sheet,
   not in chat commands.
7. **LMN is reached through Zapier.** LMN (Landscape Management
   Network, Pro plan) has no open API. The agent sends lead details to
   a private Zapier webhook address; the Zap creates the LMN contact
   and ToDo. The agent never holds the LMN login.
8. **Start with drafts and labels.** Phase 1 reads and labels only.
   Replies begin as drafts for approval and move to auto-send once
   trusted.
9. **E-transfer notices are only labelled.** The agent never clicks a
   link or deposits anything.
10. **The owner edits business content only**: instruction wording and
    settings. He does not create new agents.
11. **Keys and passwords never go in this repo.**

## Where this is heading

Lead handling is more than sorting. It is expected to grow into:

- conditional replies that differ by job type (snow, lawn care,
  cleanup, construction)
- producing quotes in LMN
- QuickBooks Online lookups, read-only first (for example matching an
  e-transfer to an open invoice)
- phone and voicemail leads

## How it works (target design)

```
      email inbox (Google Workspace)
   website form submissions arrive here too
                  |
                  v
           Triage step  ---- sorts every email
                  |
     +------------+-------------+
     |            |             |
   lead     existing client   other categories
     |            |           (label only)
     v            v
 Lead agent   Client agent  <-- read --  settings sheet
     |                                   (e.g. "Snow removal: accepting?")
     +--> Google Chat: alert + draft for approval
     +--> Zapier webhook --> LMN (contact + ToDo)
```

The code in this repo was written for the **OpenAI Agents SDK**
(Python) before Decision 1. The instruction files, settings, rules and
sample emails carry over; how they are packaged and run on the hosted
Agents API is the next design task.

## Email triage (first build)

Not every email is a lead, so every email is sorted first.

1. **Triage agent** reads one email and reports a category, whether it
   is urgent, and how confident it is. It has no tools: it cannot send,
   delete, or click anything.
2. **Rules in code** turn that into Gmail labels (Decision 3). Low confidence goes to
   `Agent/Needs review`. An e-transfer notice from an unexpected sender
   is flagged as possible phishing however confident the agent is.
3. Later, a specialist agent picks up each category that needs work
   (leads first).

Categories: lead, existing client, vendor/invoice, job applicant,
e-transfer notification, spam, other.

Phase 1 only reads and labels. It sends nothing, deletes nothing, and
moves nothing out of the inbox.

| To change | Edit |
|---|---|
| What counts as each category, what is urgent | `instructions/triage.md` |
| Confidence cut-off, label names, trusted e-transfer senders | `settings/triage.toml` |

### Running it

```bash
pip install -e ".[dev]"
```

```bash
pytest
```

With `OPENAI_API_KEY` set, sort one saved email or score all the samples:

```bash
triage tests/samples/lead__snow-quote.eml
```

```bash
python evals/run_triage_eval.py
```

## Who changes what

| What | Where | Who |
|---|---|---|
| Services accepted, seasons, waitlist limits, integration on/off | Settings sheet (a file in `settings/` for now) | Business owner |
| Agent wording, rules, qualifying questions | Plain-text files in `instructions/`, one per agent | Business owner |
| Everyday approvals and instructions | Google Chat space | Business owner |
| Agent code, tools, integrations | This repo | Developer |
| API keys and passwords | OpenAI's vault — **never in this repo** | Developer |

## Lead sources

| Source | Approach | Phase |
|---|---|---|
| Email (Google Workspace) | Triage sorts the inbox; the Lead agent picks up leads | 1 |
| Website form | Submissions arrive in the same inbox | 1 |
| Phone | Voicemail transcription or text first; live voice later if wanted | Later |

## Open questions

**About OpenAI's Agents API** (a public beta, launched around September
2026; known so far only from search summaries, not from its docs or
from use):

- How does new mail start an agent run? Scheduled automations appear
  to exist; the shortest interval is unknown.
- How does a hosted agent reach Gmail, Google Chat and the Zapier
  webhook, and can it make outbound web requests at all?
- Can the part that reads outside email be kept without powers, with
  labels applied by fixed code? (Decisions 3 and 4 depend on this.)
- How does an approval given in Google Chat get back to the agent?
- What does one run cost? Sorting one email should cost very little.
- Can agent definitions be deployed from this repo, or only edited in
  the dashboard?

**About the business:**

- Which mailbox or mailboxes to watch.
- Which emails are urgent, and how the owner wants to be alerted.
- Which LMN actions Zapier offers on his account. Creating contacts
  and ToDos looks available; creating a lead or an estimate is
  unconfirmed, and quote production depends on it.
- Whether the Webhooks step needs a paid Zapier plan.
- How phone leads come in today.

## Next steps

1. Read the Agents API documentation (developers.openai.com) and
   answer the open questions above.
2. Write a one-page design for running triage on the hosted Agents API.
3. Run the triage samples against a real model once the owner's OpenAI
   account exists (`python evals/run_triage_eval.py`), then against his
   real example emails.
4. Revise Part 2 of the owner setup guide if Gmail access works
   differently under OpenAI hosting.

## Needed from the owner

Step-by-step instructions: [docs/owner-setup.md](docs/owner-setup.md).
Part 1 (OpenAI account) stands. Part 2 (Gmail access) was written for
the earlier self-hosted plan and may change.

- An OpenAI API account, on the business's own billing.
- 5–10 real example emails of each category.
- A Zapier account connected to LMN (needed for the lead step, not for
  triage).
