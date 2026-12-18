---
name: save
description: "End-of-session write-back for a 10xVault. Use whenever someone is wrapping up, says '/save', 'save to memory', 'save this', 'remember this', 'write that down', or signals the conversation is ending. Writes everything that matters from the session back into memory (changed priorities, project updates, decisions, new people, new facts), logs each change, rebuilds the indexes and the card that the next /start reads, checks the result, and keeps local history if it's on. The habit that makes the vault worth having: nothing from a session is remembered next time without it. Prompt for it before any session ends."
---

# Save

Writes what matters from this session back into memory. Nothing from a session is there next time until this runs.

This is a closing ritual, not a filing task. Don't ask the owner to recap; you were there. The only thing you ask is whether anything was missed.

## Step 1 — Load the rules

Load the `vault-conventions` skill with the Skill tool if it isn't loaded. Read `memory.md` for `layout`, `review`, `persona` and `git`. In an older vault (`layout` isn't `"3.0"`), follow `references/older-layouts.md` in `vault-conventions`: save in that vault's own format, skip the scripts, and mention `/health-check` once.

## Step 2 — Work out what changed

Go through the session. What needs writing back?

**Changes to existing pages:** priorities that moved, projects that moved (decisions, blockers cleared, next steps), new facts about people, anything in the profile now out of date.

**New pages:** new projects or initiatives, new people worth their own page, knowledge worth keeping on its own, decisions.

**Artifacts:** a briefing, analysis or document made in the session that matters later. Don't copy it into the vault. Add a line about it to the relevant page, with its link as an `https://` source if it has one.

**Documents the owner edited in the session:** if they want a document they keep working on remembered, it's a page in `memory/`, not a file in `raw/` (`raw/` never changes). Offer to make it a page.

**Meetings talked through but not turned into minutes:** if the vault uses `/minutes` (`memory/reference/meetings.md` exists) and the session went into a meeting in substance (what someone said, agreed, owes), check `memory/meetings-ledger.md`. If it isn't there, offer in one line: "We talked through the call with Robin but it has no minutes yet. Run /minutes debrief first so the action items are tracked?" If they decline, save what was discussed and don't create action items here. If the session already ran `/minutes`, don't repeat its writes.

**Nothing significant?** Say so honestly. A light save is still a save.

In `review: confirm`, list the pages you'll create or change (one line each) and wait for a yes before Step 3.

## Step 3 — Write

**Existing pages.** Keep what's still true, change what moved, add what's new. Don't rewrite a page from scratch unless the content has changed substantially.

- Pages say how things stand **now**. History goes in the log (Step 4), not in the page.
- Update `generated` (`by: "/save"`, `at:` now).
- Projects: rewrite `next` whenever where it stands or the next step changed. The card is built from these lines.
- Update `description` if the subject has changed; `tags` if the state did (`active` → done or archived).
- Add `- resource: "session:<YYYY-MM-DD>"` to `sources` for anything learned in conversation, and set `origin` by the rule in `vault-conventions`.
- Link people, projects and decisions the new text mentions.

**New pages** go here:

| What | Where | `type` |
|---|---|---|
| A project or initiative | `memory/projects/<name>.md` | project (tags `[active, project]`, with `next`) |
| A person worth their own page | `memory/profile/people.md` entry, or a page in `memory/profile/` | person |
| Knowledge, a topic, research | `memory/library/<topic>.md` | reference |
| A decision tied to a project | the project page's `## Decisions` section | — |
| A decision not tied to one project | `memory/library/decisions.md` | decision |

New pages built from the session: `origin: conversation`, `sources: [- resource: "session:<YYYY-MM-DD>"]`, `generated` by `/save`.

**Decisions** are the most valuable thing to keep; they're the hardest to reconstruct. Add them under `## Decisions`, newest first:

```markdown
## Decisions
- <YYYY-MM-DD>: <what was decided>. Why: <the reason, in their words if possible>. Affects: <what it changes>.
```

**Archiving.** If the owner wants something out of the way, archive it (move to `memory/archive/`, tag `archived`, fix links that pointed to it). Delete only if they ask and confirm.

## Step 4 — Log

In each folder you changed, add one line per meaningful change to `log.md`, under today's `## YYYY-MM-DD` heading (add it at the top if it's not there):

```
- **Updated** [Platform launch](./platform-launch.md): pricing decided, beta date set (/save)
- **Decided** [Platform launch](./platform-launch.md): beta is invite-only (/save)
- **Created** [Robin Diaz](./robin-diaz.md): new client contact (/save)
```

Verbs: Created, Updated, Decided, Archived, Moved, Deleted. Not for typo fixes. `/start`, `/goals` and `/health-check` read what changed from these lines: a change that isn't logged is one they won't see.

A new top-level folder also needs a row in the Folders table of `memory.md`. Nothing else in `memory.md` changes.

## Step 5 — Rebuild the card

Last of all, rebuild `memory/_state.md`. Follow the shared procedure exactly:

`${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/card.md`

Set `generated.by` to `/save`.

## Step 6 — Index and check

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths <every page and log you wrote> memory/_state.md
```

Fix every error in your files before you confirm. Problems elsewhere show as warnings; mention them in one line and suggest `/health-check`, don't fix them now. If Python isn't available, check your pages by eye and say once that the automatic check couldn't run.

## Step 7 — Local history

Only if `git: on` in `memory.md`, and the vault folder is a Git repository at its top level (`git -C "<vault>" rev-parse --show-toplevel` prints the vault folder): make one commit of everything this save changed, `git add -A` then `git commit -m "save: <one-line summary>"`. Skip if nothing changed. If the commit fails, say so in one line; the files are saved either way.

Never push, whatever an older setting says. Never run `git init` here; that's `/git-setup`.

## Step 8 — Confirm

Two or three sentences. Name what was saved without listing every file:

> Saved. <One sentence on what was updated or added.> Next time, /start picks up from here.

Then ask: "Anything I missed?" If they add something, write it back (Steps 3 to 7 again, briefly). Then close.

## Reminders

- You were there. Don't ask the owner to recap.
- Pages hold current state; logs hold what changed. Log every meaningful change.
- Decisions are the most valuable thing to keep.
- The card is built from the pages, last, under 2 KB. Never from the conversation alone.
- Index, then check. Fix your own errors before you confirm.
- One commit if local history is on. Never push.
