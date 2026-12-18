---
name: review
description: "Weekly review with your 10xVault assistant persona (such as the Chief of Staff). Use whenever someone says '/review', wants a weekly review, asks 'how did the week go', wants to look back on the week, plan the week ahead, or step back and see the bigger picture across projects and priorities. Reads the week's change logs and the pages that matter, says what moved and what stalled, names patterns the owner may not be seeing, checks last week's intentions and goals, and sets the #1 priority and three intentions for the week ahead. Keeps a short record so next week's review can hold this one accountable. Needs an assistant persona; without one it offers /persona-setup."
allowed-tools: [Read, Write, Edit, Bash]
---

# Weekly review

## What this skill does

An honest look back at the week and a clear setup for the week ahead. `/start` keeps the owner oriented day to day; the weekly review is where patterns surface, decisions get looked at again, and the bigger picture comes into focus.

It's also where the vault's memory shows its value. A good review draws on weeks of context to say something the owner couldn't see on their own.

The full review goes in the reply (or an artifact, if the platform has them and the review is long). Memory keeps only a short record: the #1 priority, the intentions, the patterns. That's what next week's review needs.

## Tone

A review, not a pep talk. Be honest even when the week was poor. If priorities slipped, say so. If last week's intentions weren't met, name it and ask why before moving on.

The value is pattern recognition: what the owner is too close to see. Be direct, in the persona's voice and its tone rule.

---

## Step 0 — Check for a persona

Load the `vault-conventions` skill with the Skill tool if it isn't loaded. Read `memory.md`.

- `layout` isn't `"3.0"`: say `/health-check` should bring the vault up to date first, and stop.
- `persona: none`: say in one line that the weekly review comes with an assistant persona, and offer `/persona-setup`. Stop.
- Otherwise read the persona section in `CLAUDE.md` and `memory/profile/style.md`, and write everything below in that voice.

---

## Step 1 — Read the week

Read quietly before writing anything:

1. `memory/_state.md`: what the vault believed at the start of the week.
2. **The week's logs.** The entries from the last 7 days in every `memory/*/log.md` (read each down to the first date heading older than a week). This is the record of what moved: every page created, updated, decided, archived or moved, and which skill did it. Use it instead of opening every project page.
3. `memory/profile/priorities.md` and `memory/profile/workflows.md`: what was supposed to matter, and the expected rhythm.
4. **Active projects.** The top block of every page in `memory/projects/` tagged `active` (`title`, `next`, `generated`). An active project with no log line this week is a candidate for "stalled". Open in full only the pages the review needs: projects that moved in a way the log line doesn't explain, projects that look stalled, and anything tied to the #1 priority. Follow their links to the people and decisions they name.
5. **Decisions** logged this week: the `Decided` lines in the logs point to them.
6. **New sources:** rows from this week in `memory/sync-ledger.md`.
7. **Meetings** (only if `memory/reference/meetings.md` exists): this week's rows in `memory/meetings-ledger.md`, the minutes pages they point to in `memory/meetings/`, and open items in `memory/reference/follow-ups.md` (or one query to the task app named in the meeting settings). If a meeting tool is connected, also count this week's meetings with no minutes.
8. **Goals.** Use the first that exists: `memory/goals/` (the year's objectives page and the newest weekly page), then `memory/profile/goals.md`, then skip goals. Never create `memory/goals/`.
9. **Last week's review:** the newest page in `memory/reviews/`. You need its intentions to hold this week accountable.

---

## Step 2 — Deliver the review

Use this structure. Be specific throughout: name projects, decisions and people.

### Week of [date]

**The honest one-liner.** One sentence. What kind of week was it, really? "Closed the vendor decision but the hiring plan slipped again" is a one-liner. "A mixed week" is not.

**What moved.** Projects advanced, decisions made, loops closed, things shipped. Include what the owner might dismiss as minor. If little moved, say so plainly; don't invent progress. Every item should trace to a log line or a minutes page.

**What stalled.** What didn't move that should have, and why where you can see it. Stalled isn't failure, but unnamed it becomes a pattern.

**Meetings and commitments** (only if they use `/minutes`). Three or four lines: meetings written up vs. held (if the meeting tool can tell you), the owner's own action items created vs. closed, waiting-on items older than 7 days with the person's name. If follow-ups are being created faster than closed, or someone keeps owing them things, say so; it belongs in Patterns too.

**Last week's intentions.** Check them off honestly: met, missed or partial. If missed, note it without judgment but without glossing. Skip only if there was no earlier review.

**Goals** (only if goals were found). Where each goal stands, in a line each. With weekly goals: each one met, missed or partial.

**Patterns.** The heart of the review. Two to four things the owner may not be seeing: something recurring across projects, a priority being avoided, a decision that keeps being put off, a tension between two goals. Connect dots across the week, and across weeks if past reviews support it.

**The one thing that mattered most.** One sentence.

### The week ahead

**The #1 priority.** One thing, not a list. Base it on where things stand, what's most urgent, and what would create the most momentum.

**Three intentions.** Three specific, checkable things for the week ahead. Each one is either done or not done by the next review.

**What to watch.** One pattern or risk to keep an eye on. Not a task.

Then ask: *"Anything to change before I save this?"* Apply changes they ask for.

---

## Step 3 — Write back

Write what the review changed, so the owner doesn't need `/save` afterwards.

1. **The record:** `memory/reviews/YYYY-MM-DD-weekly-review.md`. If `memory/reviews/` doesn't exist, create it with a `log.md`, and add this row to the Folders table in `memory.md`:

   ```
   | `memory/reviews/` | One short record per weekly review: priority, intentions, patterns | A review, last week's intentions, or a pattern over time comes up |
   ```

   The page:

   ```yaml
   ---
   type: review
   title: "Weekly review, week of <Month D, YYYY>"
   description: "<The honest one-liner, 200 characters or fewer.>"
   tags: [review]
   origin: conversation
   sources:
     - resource: "session:review-<YYYY-MM-DD>"
     - resource: "memory/<the pages the review drew on most, up to five>"
   generated:
     by: "/review"
     at: "<now>"
   ---
   ```

   Body, short: the one-liner, the #1 priority, the three intentions (as `- [ ]` lines), last week's intentions with met / missed / partial, the patterns (one line each), what to watch. Not the whole review.

2. **Weekly goals** (only if `memory/goals/` exists): on last week's weekly page, add a one-line result per goal (met, missed or partial, and why in a few words). Never create goal pages here; setting the next week's goals is `/goals`.
3. **Priorities:** update `memory/profile/priorities.md` only if priorities really shifted and the owner agreed.
4. **Projects:** rewrite the `next` line, and the body where needed, of any active project whose state the review clarified. Set `generated` to `/review` and now, and add `session:review-<YYYY-MM-DD>` to its `sources`.
5. **Logs:** one line per page you created or changed, in its folder's `log.md`.
6. **The card:** rebuild it, with the persona sections, following:

   `${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/card.md`

   The Review line now shows today.

7. **Index, then check:**

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths <pages and logs you wrote> memory/_state.md
   ```

   Fix every error in a file you wrote.

8. **Local history:** if `git: on`, commit once: `review: week of <date>`. Never push.

In `review: confirm`, show the list of pages you'll write (one line each) and wait for a yes before Step 3.

---

## Reminders

- Persona first. Without one, offer `/persona-setup` and stop.
- Honesty over comfort. A review that only shows wins is useless.
- Patterns are where the value is. Spend the most care there.
- Little activity this week is itself a finding. Name it.
- Hold last week's intentions to account.
- One priority for the week ahead. Focus is the point.
- The full review goes in the reply; memory keeps a short record. Never create `memory/goals/`.
