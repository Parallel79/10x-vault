---
name: query
description: "Answer a question from your 10x Vault memory, citing the pages it came from. Use whenever someone says '/query', asks about their own work, projects, people, decisions or history, says 'what do we know about X', 'what did we decide on Y', 'when did we last talk to Z', 'pull together everything on…', or wants an answer from their own notes rather than the open internet. Answers in the reply, or as an artifact for anything long. Writes nothing to memory unless asked ('save this', 'keep this answer'), and then files it as a page built from other pages."
argument-hint: "<your question>"
---

# Query

Answers a question from the owner's own memory. Because the pages are already compiled, the answer is grounded and traceable: it comes from what the vault knows, not from scattered files or the open web.

This is the payoff. Every capture, sync and save has been building toward the moment the owner asks a question and gets an answer that reflects everything they've told you.

## Step 1 — Load the rules

Load the `vault-conventions` skill with the Skill tool. Read `memory.md` if it isn't in context. In an older vault (`layout` isn't `"3.0"`), read it as `references/older-layouts.md` describes; answering works the same way.

## Step 2 — Understand the question

What do they actually want to know? Which parts of memory are likely relevant: projects, people, decisions, topics, meetings? Is it a lookup ("what did we decide about pricing") or a synthesis ("what are the risks across our active projects")?

## Step 3 — Gather from memory

Read efficiently:

1. Use "Where to look" in `memory.md` to pick the folder.
2. Search, don't browse: grep the `aliases:`, `description:` and `tags:` lines across `memory/` for the names and terms in the question. If that finds nothing, read the folder's `index.md`.
3. Open the best hits in full. Then follow their links to the people, projects and decisions they name before searching again: a link is a direct route; a search is a guess.
4. For a synthesis across many pages, read frontmatter first and open in full only the pages that bear on the answer.
5. "When did", "what changed", "how did this get here": read the folder's `log.md`.
6. If a detail matters and the page cites a source, check the source in `raw/`.
7. Meetings, what someone said, agreed or owes: `memory/meetings-ledger.md`, the minutes in `memory/meetings/`, and open items in `memory/reference/follow-ups.md` or the task tool named in `memory/reference/meetings.md`.

Never read a whole folder.

## Step 4 — Answer

Lead with the answer. Then support it.

- **A lookup:** a sentence or two, and the page it came from.
- **A synthesis:** the bottom line first, then the detail, organised the way the question needs (by project, by risk, by date). Draw connections across pages the owner might not have made.

Throughout:
- Ground every claim in what the pages say, and name the page when it matters ("from your pricing page", "decided on 10 Dec, per the launch page").
- Keep what the vault knows apart from what you're inferring.
- If the vault disagrees with itself, say so and show both.
- If memory is thin, say so: "Here's what I have, but it's limited." Offer `/capture` to add more. Don't fill gaps with general knowledge unless they ask, and then label it.

**Where the answer goes:** in the reply. For anything long or that they'll want to reuse (a briefing, a comparison table, a timeline), make it an artifact if the app supports artifacts; otherwise put it in the reply, or in a file where the owner says. Never write it into the vault on your own.

## Step 5 — Saving an answer (only when asked)

If the owner says "save this", "keep this answer" or similar, file the answer as a page:

- Usually `memory/library/<topic-slug>.md`, `type: reference`.
- `origin: derived`. `sources`: only the `memory/` pages the answer was built from (`- resource: "memory/projects/launch.md"`). If the answer also rests on something said in this session or a file in `raw/`, it isn't derived: use `conversation` or `source` and list those too.
- If the answer was an artifact with a link, you may add the link as an `https://` source.
- `generated`: `by: "/query"`, `at:` now. A one-sentence `description`.
- One **Created** line in the folder's `log.md`.

Then run:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths memory/library/<topic-slug>.md memory/library/log.md
```

Fix any error, commit once if `git: on` (`query: <title>`), and confirm in one line where it went. In `review: confirm`, show the page first and wait for a yes.

## Step 6 — Offer the next step

If the answer surfaced a gap, a decision to make or a thread worth pulling, say so in one line.

## Reminders

- Lead with the answer.
- Ground everything in the owner's pages, and say where it came from.
- Honest gaps beat confident filler.
- Answers go in the reply or an artifact. Write to memory only when asked.
- A saved answer built only from pages is `derived`, with `memory/` sources only.
