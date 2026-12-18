---
layout: "3.0"
okf_version: "0.2"
review: auto
persona: none
git: off
---

# Memory router

The map of this vault. It lists folders, not pages. Each folder has an `index.md` (one line per page, rebuilt from the pages) and a `log.md` (what changed, newest first). Open a folder's index only when the conversation needs that folder. Keep this file under 6 KB.

Settings above: `review` is `auto` (write, then report what changed) or `confirm` (show each change and wait for a yes). `persona` is `none` or the name of the assistant persona. `git` is `on` when this folder keeps local history.

## Start here

- `memory/_state.md`: the card. What's active, open decisions, what's overdue, what changed recently. Read first.

## Folders

| Folder | What lives there | Open when |
|---|---|---|
| `memory/profile/` | About the owner, written when an assistant persona is set up: about, priorities, people, workflows, goals, working style; plus things to set up later | Every session for about and priorities, if they exist; people when a name comes up |
| `memory/projects/` | One page per project or initiative, each with a next line and a Decisions section | A project, client or initiative is named, or a decision is asked about |
| `memory/library/` | Reference knowledge, topics, captured sources, decisions not tied to one project | A topic, source or "what do we know about" question |
| `memory/reference/` | Settings and lookups the skills use | A skill needs its settings |
| `memory/archive/` | Pages taken out of everyday use, still searchable | Only when asked about something old or archived |

## Where to look

| The conversation mentions... | Look here first |
|---|---|
| What this vault is for | "This vault" in `CLAUDE.md`, then `memory/reference/about-this-vault.md` |
| A person | `aliases` across `memory/` (and `memory/profile/people.md` if it exists), then pages that link to them |
| A project, client or initiative | `memory/projects/index.md`, then the page, then its links |
| A past decision | The project page's Decisions section, then `memory/library/` |
| A source or document | `memory/library/index.md`, then `memory/sync-ledger.md`, then `raw/` |
| Priorities or goals | `memory/_state.md`, then `memory/profile/priorities.md` or `goals.md` if they exist |
| What changed recently, or when | The folder's `log.md` |

## System files

- `memory/_state.md`: the card (rebuilt from the pages)
- `memory/sync-ledger.md`: when each `raw/` source was last compiled (created when first needed)
- `memory/skipped-sources.md`: sources deliberately not used (created when first needed)

## Rules

- New page: run the index script; never edit an `index.md` by hand.
- Any meaningful change: one line in the folder's `log.md`.
- New top-level folder: add a row to the Folders table above.
- Finding something: follow links in the page you have open first. Otherwise search frontmatter `aliases` and `description` across `memory/` and open the top 1 to 3 hits. Never read a whole folder.
