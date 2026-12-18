# Rebuilding the card

`memory/_state.md` is the card: a short summary of what matters right now, read first by `/start`. It's rebuilt by `save`, `review`, `minutes` and `health-check`, always the same way.

## Rules

- Rebuild it **last**, after every other write, so it reflects the final state.
- Rewrite it whole. Never append.
- **2 KB at most**, about 15 lines.
- Every line comes from a page in `memory/`. Nothing from the conversation alone, and nothing from live apps (calendar, CRM, task tools). It must be rebuildable from the vault.
- Leave a section empty rather than pad it. Keep the heading.

## Shape

```markdown
---
type: system
title: "Card"
description: "What matters right now: active work, open decisions, overdue items, recent changes. Rebuilt from the pages."
tags: [system]
generated:
  by: "/save"
  at: "<now, ISO 8601 with offset>"
---

<!-- 2 KB at most. Every line comes from a page. Rewritten whole, never appended. Nothing from live connectors. -->

## Active
- [<Project>](./projects/<page>.md): <its next line>

## Open decisions
- <Decision not yet made>, in [<Page>](./<folder>/<page>.md)

## Overdue or stale
- <Item past its date, or an active project untouched for more than 14 days, with the date>

## Recently changed
- <YYYY-MM-DD>: <what changed>, [<Page>](./<folder>/<page>.md)
```

With a persona (`persona` in `memory.md` isn't `none`), add these two sections above **Active**:

```markdown
## This week
- #1 goal: <goal> (<Done | On track | At risk | No evidence>). Others: <n of m on track; at risk: name>.

## Review
- Last review: <YYYY-MM-DD> (<N> days ago<, overdue>)
```

## Where each line comes from

- **Active:** the `next` line of every page in `memory/projects/` tagged `active`, one line each, linked. More than six? Keep the six with the newest `generated.at` and add "and <n> more".
- **Open decisions:** decisions a page says are still open (an "Open questions" or "Open decisions" section, or a `next` line that names a decision to make).
- **Overdue or stale:** dates in pages that have passed (a `next` line's deadline, an open follow-up in `memory/reference/follow-ups.md`), and active projects whose `generated.at` is more than 14 days old.
- **Recently changed:** the newest 3 to 5 lines across the folders' `log.md` files from the last 7 days, shortened.
- **This week** (persona only): goals from `memory/goals/` (the newest weekly page within 7 days), else `memory/profile/goals.md`, else the top of `memory/profile/priorities.md`. Status from what the pages show; if nothing shows progress, it's "No evidence".
- **Review** (persona only): the date of the newest page in `memory/reviews/`, or "none yet". Overdue after about 10 days.

Links on the card are relative to `memory/` (the card lives there): `./projects/launch.md`.
