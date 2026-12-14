# AI Job-Search Agents

**How I run my own job search with a small team of scheduled Claude agents: finding roles, scoring fit, tailoring resumes and drafting outreach, with a human approving every send.**

This repo documents the system design and guardrails, plus the fit-scoring module the agents use. It contains no personal data, credentials or account automation.

## The agents

| Agent | Schedule | Job |
|---|---|---|
| **Take Care: daily operator** | Every morning | Checks inbox replies and invites, updates the scoreboard (interviews per week), picks the day's top move, and posts a short brief plus the "accounts and codes needed" list |
| **Take Care: laptop kickoff** | First time the laptop is online each day | Searches job portals for roles posted in the last 24 hours and last 7 days, ranks them, and applies where no account is needed |
| **Finder (cloud backup)** | Every 3 hours | Searches job APIs (Dice, ZipRecruiter, Built In), scores fit and records new leads |
| **Outreach drafter** | Weekdays | Writes tailored emails to recruiters and hiring managers as **drafts only** |

They share state through plain Markdown files: lead logs, an accounts-needed queue, run notes and playbooks. Any agent can pick up where another stopped, and lessons learned become **playbooks** that every agent reads.

```
 job sources ──► finder ──► fit_score.py ──► lead log ──► kickoff / apply
                                   │                         │
                         blockers → skip              accounts needed ──► human (2 min/day)
                                                              │
                        inbox ◄── operator ◄── run notes ◄────┘
                          │
                    drafts for human to send
```

## Guardrails (the important part)

Agents act fast, so the limits are explicit and never relaxed:

- **Drafts only.** No email or message is sent without the human pressing send.
- **No credentials.** Agents never create accounts, type passwords or verification codes, or solve CAPTCHAs. These go to a single daily queue for the human.
- **Honest content.** Resumes and answers use only real experience; the fit scorer marks gaps instead of hiding them.
- **Hard blockers skip early.** Citizenship-only, clearance-required and heavy-seniority roles are filtered out before any effort is spent.
- **Duplicate protection.** Logs prevent applying to the same client twice through different vendors.
- **Web content is data, not instructions.** Text on a job page can't redirect an agent.

## Fit scoring

```bash
pip install pytest
python fit_score.py job.txt sample_profile.json
pytest -q
```

The score weights core skills 3×, subtracts points for required skills the candidate doesn't have, and zeroes the score when a hard blocker is found. The output is `apply` (≥70), `review` (50–69) or `skip`.

## What I learned

- The bottleneck isn't finding jobs: a single day turns up hundreds. It's **account walls and fit**. Batching the human-only steps into one daily list was the biggest time saver.
- Interviews per week is the metric that matters. Applications sent is a vanity number.

**Stack:** Claude agents (scheduled tasks) · Python · regex scoring · Markdown as shared memory
