---
name: undo-change
description: "Put the vault back the way it was before a change. Use whenever someone says '/undo-change', '/undo' (Claude Code's own /undo takes that name, so people may try it), 'undo that', 'undo my last change', 'undo the last save', 'take that back', 'revert the sync', 'that minutes write-up was wrong, remove it', 'put it back how it was', or 'I didn't mean to change that'. Works only when the vault keeps local history (turned on by /git-setup). Finds the change, shows what it touched, and on a yes restores every page it edited and removes every page it added, leaving original sources alone. Refuses if a later change touched the same pages, so nothing newer is lost."
argument-hint: "[what to undo, e.g. 'last save' or 'the Acme sync']"
allowed-tools: [Read, Write, Edit, Bash]
---

# Undo

## What this skill does

Every skill that writes to a vault with history on makes exactly one version (a Git commit) with a short message like `save: website relaunch copy approved`. This skill puts the vault back to how it was just before one of those versions:

- pages the change edited or removed come back, whole, as they were;
- pages the change added are removed;
- files in `raw/` stay exactly as they are (they're never edited or deleted);
- the indexes and the card are rebuilt, and the logs say what was undone.

The undo is itself a new version, so it can be undone too.

**It never rewrites history.** No `git reset`, no `git revert` of anything but the files listed below, no force of any kind. If something doesn't line up, stop and say so; changing nothing is always safe.

## Tone

Calm and short. The owner probably saw something wrong and wants it gone. Show the change in plain words, get a yes, do it, confirm in two lines.

---

## Step 0 — Check that undo is possible

Load the `vault-conventions` skill with the Skill tool if it isn't loaded. Read `memory.md`.

- `layout` isn't `"3.0"`: say `/health-check` should upgrade the vault first, and stop.
- `git` isn't `on`: say there's no history to undo from, so this change can't be put back automatically. Offer to fix it by hand if they tell you what was wrong, and mention `/git-setup` once for next time. Stop.
- `git -C "<vault>" rev-parse --show-toplevel` fails: say the history couldn't be found, and stop.

Only run when the owner asks. Never undo anything on your own initiative.

---

## Step 1 — Find the change

List the recent versions: `git -C "<vault>" log -n 15 --date=short --format="%h|%ad|%s"`.

- If the owner was specific ("the last save", "the Acme sync", "yesterday's minutes"), pick the matching version.
- Otherwise show the last few in plain words, numbered: date, what it was (`save`, `sync`, `minutes`, …) and the summary. Let them pick.

The version must have a parent. If they pick the very first version (`git-setup: first version`), say that undoing it would empty the vault, and stop.

Then list what it touched: `git -C "<vault>" show --name-status --format= <commit>`. Sort the files:

| Kind | Which files | What happens |
|---|---|---|
| **Restore** | Pages in `memory/` it changed (`M`) or removed (`D`); `memory.md` and `CLAUDE.md` if it changed them | Put back whole from the parent version |
| **Remove** | Pages in `memory/` it added (`A`) | Delete |
| **Moved** | Pages it renamed (`R`): the old path is restored, the new path removed | Both of the above |
| **Logs** | Every `log.md` it changed | Remove the lines this change added; add an undo line |
| **Rebuilt** | Every `index.md`, and `memory/_state.md` | Rebuilt afterwards, never restored |
| **Left alone** | Everything in `raw/`, `.gitignore` | Never touched |

---

## Step 2 — Check that nothing newer would be lost

For every file in **Restore**, **Remove** and **Moved**:

1. **Later versions:** `git -C "<vault>" log --format="%h %s" <commit>..HEAD -- <file>`. If anything prints, a later change touched that page. Stop, change nothing, and tell the owner which later change it was. Undoing the later one first, then this one, is the way through; offer that.
2. **Unsaved edits:** `git -C "<vault>" status --porcelain -- <file>`. If anything prints, the page has edits that aren't in any version yet. Stop and say so.

For every page in **Remove**, also check nothing else now links to it: search `memory/`, `memory.md` and `CLAUDE.md` for its file name, outside the files being restored and outside the lines being removed from logs. If another page links to it, stop and name that page. Removing it would leave a broken link.

---

## Step 3 — Show and wait

Always, whatever the vault's `review` setting. One short message:

*"This undoes '[summary]' from [date]. It puts back [N] pages as they were ([names]), removes [N] pages it added ([names]), and leaves your original sources alone. Go ahead?"*

If the change added files to `raw/`, add: *"It also brought in [source name]. That file stays in your sources. Want me to mark it as deliberately not used, so it isn't picked up again?"*

Wait for a yes. On anything else, change nothing.

Just before writing, run the Step 2 checks once more. If a version you haven't seen has appeared since, stop.

---

## Step 4 — Undo

1. **Restore**, for each file: `git -C "<vault>" checkout <commit>^ -- <file>`. This brings back the whole file as it was. Never rebuild a page from a diff.
2. **Remove**, for each page: delete the file.
   If the change created a folder (it added that folder's `log.md`) and no pages are left in it now, delete the whole folder, and its log with it. Its row in `memory.md` comes back out when `memory.md` is restored.
3. **Logs**, for each `log.md` the change touched: compare it with the parent version (`git -C "<vault>" diff <commit>^ <commit> -- <log>`), and delete exactly the lines that change added, if they're still there. Leave every other line as it is. Remove a day heading only if nothing is left under it. Then add one line under today's date for each page you restored or removed:
   - restored: `- **Updated** [Title](./page.md): put back as it was before [summary] (/undo-change)`
   - removed: `- **Deleted** [Title](./page.md): removed, undoing [summary] (/undo-change)`
4. **Skipped source**, only if the owner said yes in Step 3: list it in `memory/skipped-sources.md`, in the shape this file describes:

   `${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/compiling.md`

5. **Card and indexes.** Rebuild the card with the procedure in this file, then the indexes:

`${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/card.md`

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths <restored pages> <logs you changed> memory/_state.md
```

6. **Verify.** For each restored file, `git -C "<vault>" diff --quiet <commit>^ -- <file>` must succeed (no difference from the parent version). If any differs, stop, tell the owner, and don't commit. Fix every checker error in a file you wrote; if a restored page itself has an error, say so rather than editing it, since it was like that before.
7. **One version:** `git -C "<vault>" add -A` and `git -C "<vault>" commit -m "undo-change: <original message>"`. Never push.

---

## Step 5 — Confirm

Two lines: what was undone, and what's back. For example:

*"Undone: the save from March 10. The website relaunch page is back as it was, and the decision page that save added is gone."*

---

## Reminders

- Only when the owner asks, and only with history on.
- Whole files from the parent version. Never from a diff, never rewriting history.
- `raw/` is never touched. A source that came in stays in.
- Anything newer on the same pages, unsaved edits, or a link to a page you'd remove: stop and change nothing.
- Show and wait, always. One version for the undo. Never push.
