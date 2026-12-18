---
name: goals
description: "Optional: set your goals with your 10xVault assistant: the year's targets as OKRs (objectives with measurable key results) and each week's goals tied to them. Use whenever someone says '/goals', 'set my goals', 'set my OKRs', 'goals for this year', 'what should I focus on this week', 'set this week's goals', 'plan my week', 'how are my goals going', or wants to revise a target. Asks one short question at a time, checks how last week went, and keeps a page for the year and one per week. Nothing is created until you use it."
argument-hint: "[year | week | check]"
allowed-tools: [Read, Write, Edit, Bash]
---

# Goals

Sets the year's targets as OKRs (a few objectives, each measured by two to four key results) and each week's goals, tied back to them. The week is where the year gets done; linking the two keeps the week honest.

It's optional. A vault that never uses it has no goals folder. Without it, `/start` and `/review` fall back to `memory/profile/goals.md` or the priorities page.

The owner talks to you; the `goal-setter` agent writes the pages once they've agreed what goes in them.

## Hard rules for every question

1. **One question per message**, three sentences or fewer, with a why-line and two or three example answers separated by " / ".
2. **Plain words.** Never "frontmatter", "index", "OKR page", "ISO week". "Objectives" and "key results" are fine; explain them once, in a line, the first time.
3. **Rough answers are fine.** Help make a key result measurable ("How will you know? A number, a date, a yes or no"), once. If they don't want a number, keep their words.
4. **Don't sound like software.** With a persona, use its voice and tone rule.

## Step 0 — Read where things stand

Load the `vault-conventions` skill with the Skill tool. Read `memory.md`. If `layout` isn't `"3.0"`, say `/health-check` should bring the vault up to date first, and stop.

Get today's date and ISO week: `date "+%Y-%m-%d %G-w%V"`.

Read quietly, whatever exists:
- `memory/goals/okrs-<this year>.md`
- the newest weekly page in `memory/goals/` (`yyyy-www.md`)
- `memory/profile/goals.md` and `memory/profile/priorities.md`

Work out what they want: **the year** (no OKRs yet, or "revise my targets"), **the week** ("this week's goals"), or **a check** ("how are my goals going"). If unclear and there are no OKRs, offer both in one line: *"Start with the year, or just this week?"* A week without OKRs is fine.

## The year

1. If `memory/profile/goals.md` or priorities exist, start from them: *"You told me your goals are [x, y, z]. Turn those into this year's objectives, or start fresh?"*
2. Objectives, one message: *"What two or three things do you want to be true by the end of [year]?"* Why: "These become the objectives everything else ties back to." Examples from their own pages where you can.
3. For each objective, one message: *"How will we know [objective] happened? One to three measures, with a target."* Examples: "revenue at $1.2M / two new clients signed / launched by June". Ask the current value only if they'd know it offhand.
4. Recap in one message, every objective and its key results, ending *"Is that right?"* A plain yes means write it.

## The week

1. **Last week first**, if last week's page exists and has no Results section: *"Last week: [goal 1], [goal 2], [goal 3]. Which got done?"* One message, all goals. Turn the answer into met / missed / partial.
2. **This week:** *"What are up to three things you'll get done this week? Put the most important first."* Why: "The first one is your #1; /start keeps pointing at it." Examples from the OKRs and what's active on the card.
3. Tie each goal to a key result yourself where it obviously fits. Ask only if it's unclear, once, for all of them: *"Which of your targets does [goal] move, or none?"*
4. Recap in one message, ending *"Is that right?"*

## A check

Read only. Say in a few lines where each key result stands (from the OKRs page and recent weekly pages), which weekly goals are on track or at risk, and the one most at risk. Offer to set the week if this week has no page. Write nothing.

## Write (the goal-setter agent)

After the recap is confirmed, spawn the `10x-vault:goal-setter` agent with:
- the vault's absolute path, today's date and ISO week;
- exactly what was agreed: the OKRs (year, objectives, key results with targets and current values, and whether this revises an existing year), this week's goals (in order, #1 first, the key result each moves, status), last week's results;
- `session:goals-<YYYY-MM-DD>`, and whether they built on `memory/profile/goals.md`.

It writes the pages in their set shapes, creates `memory/goals/` (with its log and a row in `memory.md`) only the first time, links goals to key results, logs, indexes and checks. It doesn't commit or touch the card.

**If agents aren't available** (no Agent tool here, or the agent can't be found, as in an ordinary claude.ai chat), read `${CLAUDE_PLUGIN_ROOT}/agents/goal-setter.md` and do its job yourself (you'll need Write and Edit).

Then:

1. Check its files: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths <the files it wrote>`. Fix what's left.
2. Rebuild the card (its This week section comes from the new weekly page), following:

   `${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/card.md`

3. If `git: on`, commit once: `goals: <week or year>`. Never push.
4. Confirm in two lines: what's set, and the #1 for the week. Raise any flag from the agent (a key result with no number) as one short question, once.

## Reminders

- Optional. Nothing is created until they use it, and `memory/goals/` only on the first write.
- One question per message. Recap, then "Is that right?", then write.
- The week ties to the year; a goal with no key result is allowed, just noted.
- Last week's results before this week's goals.
- The agent writes; you talk, check, rebuild the card and commit.
- Never touch `memory/profile/goals.md`; it belongs to the persona setup.
