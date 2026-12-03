# landscape-agents

AI agents that help run a landscaping business. A small hub program on
**Google Cloud Run** does the plumbing; **OpenAI** does the thinking.
First job: **email triage and lead management**, target April 2027.
More focused agents (scheduling, follow-ups, quoting) are added one at
a time. The longer-term goal is to automate middle-management tasks.

**Status (2026-12-03):** email triage is written and tested on made-up
emails. It has not been run against a real model or a real inbox.
Nothing is connected yet: no Gmail, Google Chat, Zapier or Cloud Run.

## Decisions

Settled with the developer and the business owner. Do not reopen these
without asking.

1. **A hub on Google Cloud Run, with the AI in OpenAI** (decided
   2026-12-03). The hub is one small program that we own. Events come
   to it (new email, Google Chat replies, later QuickBooks and phone),
   it applies the rules, holds the credentials, and calls OpenAI for
   judgement. This replaces a same-day plan to host everything on
   OpenAI's Agents API, which had no way to start on a new email, no
   place for fixed rules, and no path for approvals to come back (see
   What we learned about OpenAI).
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
12. **The hub holds the powers.** Agents act only through a short list
    of allowed actions that the hub offers. An agent that reads outside
    email gets the fewest: the sorting step has none, and the lead
    agent starts with "create a draft" only.
13. **Automatic sending is limited to fixed templates** that an email
    cannot rewrite. Anything else stays a draft for approval.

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
   +------------- HUB (Google Cloud Run) --------------+
   |  1. asks OpenAI to sort the email (no powers)     |
   |  2. applies the rules and Gmail labels in code    |
   |  3. starts an agent only where real work is       |
   |     needed (leads first)                          |
   |  4. keeps a record of what was handled            |
   +---------------------------------------------------+
        |              |                    |
        v              v                    v
   Google Chat    Zapier webhook      settings sheet
   alerts, drafts,  --> LMN           (read by the hub, e.g.
   approvals back   (contact + ToDo)  "Snow removal: accepting?")
```

Planned use of OpenAI: the **Decisions API** for sorting (it answers
fixed questions with probabilities and cannot act), and an agent for
work that needs writing, such as lead replies and quotes.

The code in this repo was written for the OpenAI Agents SDK (Python)
before the hub was decided. The instruction files, settings, rules and
sample emails carry over. The hub itself, and the switch of the sorting
step to the Decisions API, are not written yet.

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
| API keys and passwords | The hub's secret store in Google Cloud — **never in this repo** | Developer |

## Lead sources

| Source | Approach | Phase |
|---|---|---|
| Email (Google Workspace) | Triage sorts the inbox; the Lead agent picks up leads | 1 |
| Website form | Submissions arrive in the same inbox | 1 |
| Phone | Voicemail transcription or text first; live voice later if wanted | Later |

## What we learned about OpenAI

Read from OpenAI's documentation on 2026-12-03. Nothing here has been
tried on a real account.

**Decisions API** (generally available, `POST /v1/decisions`):

- Answers fixed questions about text, images or JSON: yes/no with a
  probability, pick one from a list, or score against levels. Up to
  400 questions per call.
- It has no tools and writes no text, so it cannot act on an email and
  gives no summary.
- $0.10 per million input tokens, output free: roughly 10,000 typical
  emails for a dollar.

**Agents API** (OpenAI runs the agent loop; still under a beta header):

- A run starts only from an API call or a cron schedule. There is no
  "new email" trigger.
- It reaches outside services through MCP servers, or from a hosted
  sandbox with network access limited to named hosts. Credentials sit
  in OpenAI's vault.
- There is no built-in "ask a human" step, and nowhere to run our own
  fixed code on a trigger.
- A helper agent started inside a run inherits the first agent's
  tools; it cannot be given more.
- Agents can be saved and updated through the API.
- Sessions are stored in the United States only, with no
  zero-retention option. The Decisions API does offer zero retention.
- The built-in Gmail connector is deprecated for models released after
  1 September 2026.

## Open questions

**About the build:**

- Whether the lead agent runs on OpenAI's hosted Agents API or is
  driven by the hub calling the model directly.
- How the hub learns of new mail: Gmail's push notifications, or a
  check every minute or so.
- What Cloud Run and its database cost at this volume. Expected to be
  a few dollars a month; not priced.
- Whether storing email content with OpenAI in the United States is
  acceptable to the business.

**About the business:**

- Which mailbox or mailboxes to watch.
- Which emails are urgent, and how the owner wants to be alerted.
- Which LMN actions Zapier offers on his account. Creating contacts
  and ToDos looks available; creating a lead or an estimate is
  unconfirmed, and quote production depends on it.
- Whether the Webhooks step needs a paid Zapier plan.
- How phone leads come in today.

## Next steps

1. Hub on Cloud Run with Gmail read and label plus sorting, run on
   real mail. Label only: nothing sent, deleted or moved.
2. Google Chat alerts and approvals.
3. Lead replies as drafts, with fixed templates for throwaway leads.
4. LMN through Zapier, then quotes.
5. QuickBooks Online, read-only first.
6. Management tasks: scheduled summaries and follow-up chasing.

Before step 1 can run on real mail: the owner's OpenAI account and
Gmail access (see below), and a Google Cloud project for the hub.

## Needed from the owner

Step-by-step instructions: [docs/owner-setup.md](docs/owner-setup.md).
Both parts apply to the hub plan. The client type in Part 2d (Desktop
app) may change once the hub's sign-in step is written.

- An OpenAI API account, on the business's own billing.
- 5–10 real example emails of each category.
- A Zapier account connected to LMN (needed for the lead step, not for
  triage).
