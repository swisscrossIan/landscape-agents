# landscape-agents

AI agents that help run a landscaping business, built on the
**OpenAI Agents SDK** (Python). First agent: **lead management**,
target April 2027. More focused agents (scheduling, follow-ups) are
added one at a time.

Status: email triage is written and tested on made-up emails. It is not
yet connected to a real inbox or run against a real model.

## How it works

```
website form / email / phone
            |
            v
      Lead agent  <---- reads ----  settings sheet (Google Sheet)
   (qualify, reply,                 e.g. "Snow removal: accepting? Yes/No"
  decline or waitlist)
            |
            v
         Zapier
            |
            v
   LMN (contact + ToDo)
```

- **Agents** are small and focused. A front-desk agent hands work to a
  specialist (handoff), or one agent asks another for an answer
  (agent-as-tool). SDK tracing logs which agent did what.
- **OpenAI** runs the models. This code runs on a small managed host
  (to be chosen, e.g. Render or Railway) and calls OpenAI with an API key.
- **LMN** (Landscape Management Network, Pro plan) has no open API, so
  records go in and out through **Zapier**.

## Email triage (first build)

Not every email is a lead, so every email is sorted first.

1. **Triage agent** reads one email and reports a category, whether it
   is urgent, and how confident it is. It has no tools: it cannot send,
   delete, or click anything.
2. **Rules in code** turn that into Gmail labels. Low confidence goes to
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
| Services accepted, seasons, waitlist limits, integration on/off | Settings sheet | Business owner |
| Agent wording, rules, qualifying questions | Plain-text instruction files, one per agent | Business owner |
| Agent code, tools, integrations | This repo | Developer |
| API keys and passwords | Host secrets — **never in this repo** | Developer |

A change in the settings sheet takes effect on the next lead, with no
code change and no redeploy.

## Lead sources

| Source | Approach | Phase |
|---|---|---|
| Website form | Form posts each submission to the agent app | 1 |
| Email (Google) | Agent watches an inbox, picks out leads, drafts replies | 1 |
| Phone | Voicemail transcription or text first; live voice later if wanted | Later |

## Open questions

- Which LMN actions Zapier offers on this account (create contact and
  ToDo look available; a dedicated "create lead" is unconfirmed).
- Which host to run on.
- Whether the agent sends replies itself or drafts them for approval.
- How phone leads come in today (voicemail, text, answered calls).

## Needed before the first agent runs

Step-by-step instructions for the owner: [docs/owner-setup.md](docs/owner-setup.md).

- An OpenAI API account (platform.openai.com — separate from a ChatGPT
  subscription, billed by usage).
- A Zapier account connected to LMN.
- The settings sheet.
