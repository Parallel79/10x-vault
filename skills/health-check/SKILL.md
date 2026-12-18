---
name: health-check
description: "Check that your 10x Vault memory is in good shape, fix what's safe, and ask about the rest. Use whenever someone says '/health-check', '/lint', asks to 'check my memory', 'clean up', 'tidy things up', 'is everything OK', wants to know if the vault is healthy, or periodically as maintenance. Runs the vault checker over every page (format, sources, broken links, the indexes, logs and card), looks for stale projects, contradictions, sources waiting to be filed and meetings without minutes, rebuilds the indexes and card, and offers to bring an older vault up to date one step at a time. Never deletes anything without asking. Run it weekly or monthly."
---

# Health check

Checks the whole vault, fixes what's mechanical and safe, and brings the judgment calls to the owner. Any memory gathers rough edges over time: pages missing a field, projects marked active that are really done, sources dropped in `raw/` and never filed, two pages that quietly disagree. Left alone, they make every summary and answer worse. Keeping it clean is your job, not the owner's.

Be systematic and honest. Report problems plainly, and keep what you fixed apart from what needs their call. Never make a decision that's theirs.

## Step 1 — Load the rules and check the layout

Load the `vault-conventions` skill with the Skill tool. Read `memory.md`.

- **`layout: "3.0"`**: go on to Step 2.
- **`layout: "2.2"`**: an AI Chief of Staff vault. The upgrade to 3.0 is described in `references/upgrade-3.0.md`; follow what it says.
- **No `layout`**: an older AI Chief of Staff vault (pre-2.0 or 2.0). Offer the next step from `references/upgrade-older.md`, and run it only on a yes.
- **A 10x Brain bundle** (`raw/`, `memory/`, a bundle-wide `memory/index.md` or a `.github/brain/` folder): the import is described in `references/upgrade-3.0.md`; follow what it says.

For any older vault, you can still report obvious problems by reading it as `references/older-layouts.md` (in `vault-conventions`) describes. Don't run the scripts on it; they only understand 3.0.

## Step 2 — Run the checker

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --json
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>" --check --json
```

The checker reads every page and reports `{severity, file, rule, message}`. The rules and what they mean are in `references/page-format.md` in `vault-conventions`. Group the findings by rule; don't read them out one by one.

If Python isn't available, say once that the automatic check couldn't run, and check by eye instead: every page's frontmatter against the field table, links in the pages you open, every folder has `index.md` and `log.md`, the card's size and date. Keep this light; it's a fallback.

## Step 3 — The checks that need judgment

The checker can't see these. Read frontmatter across `memory/` (not every page's body) and the folder logs:

- **Stale projects.** Pages tagged `active` whose `generated.at` is more than 30 days old, or whose `next` line names a date that has passed. They may be done, paused or abandoned.
- **`next` lines that disagree with the page.** A project whose `next` says "waiting on contract" while its Decisions say it was signed.
- **Contradictions.** Two pages stating different facts (dates, numbers, owners, decisions). Check pages that share people, projects or aliases; you don't need to compare every pair.
- **Sources waiting.** Files in `raw/` that are neither in `memory/sync-ledger.md` nor in the `sources` of `memory/skipped-sources.md`. Candidates for `/sync`.
- **Pages with sources that aren't in the ledger.** A `raw/` file named in a page's `sources` but missing from the ledger. Add the ledger row (safe fix).
- **The card.** Older than 7 days, older than any page, a project on it that isn't active, or an active project missing from it. Rebuild it (safe fix).
- **Aliases that collide.** The same alias on two pages makes searches ambiguous.
- **Missing pages.** A person, project or topic named across several pages with no page of its own. Also: names that have a page but aren't linked to it (report a handful, not every case).
- **Size.** `memory.md` near 6 KB, the starting set (`memory.md`, the card, `about.md`, `priorities.md`) well over 12 KB, any profile page over 2 KB.

**Meetings** (only if `memory/reference/meetings.md` exists). Do these yourself, not in a background agent, because they may use the meeting tool:
- The settings: `meeting_tool`, `destination` and `minutes_review` present with allowed values (an old `review` key counts as `minutes_review`), and a real `mapping` when `destination` isn't `markdown`.
- `memory/meetings-ledger.md` rows whose minutes page is gone, and minutes pages in `memory/meetings/` with no ledger row.
- If a meeting tool is connected: meetings older than 7 days not in the ledger, skipping titles that match `skip_title_patterns`. Candidates for `/minutes`.

## Step 4 — Fix what's safe

Do these without asking, and list them in the report:

- **Rebuild the indexes** and create any missing `log.md`:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"`
- **Rebuild the card** with the shared procedure, `generated.by: "/health-check"`:
  `${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/card.md`
- **Create `memory/sync-ledger.md`** if it's missing, and add missing rows for `raw/` files that pages already cite (time: the citing page's `generated.at`).
- **Add a ledger row** for a minutes page that has a `source_id` but no row.
- **Fill a missing `generated`** with `by: owner` and the file's modified time, when everything else on the page is fine.
- **Add a missing `type`** where the folder makes it obvious (`projects/` → project, ledgers and the card → system).
- **Add a missing folder row** to the Folders table in `memory.md`.
- **Fix a broken link** when there's exactly one obvious target (the page was moved to `archive/`, or renamed and the old name is in the log).

Never, without the owner's yes:
- write or change a project's `next` line, a `description`, or any page content;
- archive, delete, rename or move a page;
- resolve a contradiction by picking a side;
- touch anything in `raw/`;
- run `/sync` or `/minutes` (offer them).

After the fixes, run the checker again so the report reflects what's left.

## Step 5 — Report

Short and plain. No rule names or file jargon; say what it means.

> **Memory check · <date>**
>
> **Fixed:** <a few lines: indexes rebuilt, card refreshed, 2 ledger rows added… or "Nothing needed fixing.">
>
> **Needs your call:** <short, specific questions, one per line>
> - <Project> hasn't moved since <date>. Still active, or archive it?
> - <Page A> says the launch is March 3; <Page B> says March 10. Which is right?
> - 4 files in raw/ haven't been filed yet. Run /sync?
> - 2 meetings last week have no minutes: <titles>. Run /minutes?
> - <Page> is missing a next line. Suggest: "<proposed line>". OK to write it?
> - <n> pages have problems I can't fix safely: <one line each, plain words>.
>
> **Overall:** <one line: "Healthy, minor cleanup done", or "A few things need you before your next review.">

A clean vault is a valid result: say so and stop.

## Step 6 — Act on the answers

When the owner answers, do it now:

- **Archive:** move the page to `memory/archive/` (flat), add the `archived` tag, update `generated`, fix every link that pointed to it, in pages and in logs (search `memory/` for its file name), log **Archived** in both the old folder's and the archive's `log.md`.
- **Delete** (only if they ask and confirm): if `git: off`, say first that it's permanent. Remove the page. Fix or remove every link to it, in pages and in logs (in a log line, keep the words and drop the link). Log **Deleted**.
- **Contradiction:** write the version they confirm, add `session:<today>` to `sources`, log **Updated**.
- **`next` lines and other edits:** write them, log **Updated**.
- **`/sync`, `/minutes`, an upgrade:** run that skill or step.

Then rebuild the indexes, rebuild the card, run the checker on what you changed, and, if `git: on`, commit once: `health-check: <summary>`. Never push.

## Reminders

- The checker finds the mechanical problems; you bring judgment to the rest.
- Fix the safe things; ask about everything else. Status, content, archiving and deleting are the owner's call.
- Sources waiting are a `/sync` job; meetings without minutes are a `/minutes` job. Offer, don't run.
- Contradictions are surfaced, never resolved by you.
- Archive, don't delete. Never touch `raw/`.
- Indexes and the card are rebuilt freely; the pages are the truth.
- A clean report is a valid result.
