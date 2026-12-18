---
name: start
description: "Start of a session with a 10xVault: picks up where you left off and opens with a short summary of where things stand. Use whenever someone says '/start', opens a new conversation in their vault, returns after time away, asks 'where are things', 'catch me up', 'what's going on', wants a status update, or expects you to already know what's happening. Also the place to add one-off extra steps for this session ('/start and check my calendar first'). Reads a small, fixed set of files whatever the vault size, then loads more only when the conversation needs it. With an assistant persona set up, opens with the persona's full brief instead of the neutral summary. Use at the top of nearly every session."
argument-hint: "[optional: extra steps for this session, e.g. 'also check my calendar']"
---

# Start

Reads a small set of files, runs any extra steps given for this session, and opens with where things stand. The owner should never have to explain what's going on; you already know.

**Light start, deep reach.** Don't read the vault. Read the map (`memory.md`), the card (`memory/_state.md`) and a couple of small profile pages if there are any. That's enough to open well, and it stays the same size however large the vault grows. Everything else is one search away.

## Step 1 — Read the starting set

Load the `vault-conventions` skill with the Skill tool if it isn't loaded yet. Then read these quietly, in one batched shell call if you can (each separate read is a round trip):

1. `CLAUDE.md`, only if it isn't already in your context.
2. `memory.md`: the map and settings (`layout`, `review`, `persona`, `git`).
3. `memory/_state.md`: the card.
4. `memory/profile/about.md` and `memory/profile/priorities.md`, in full, if they exist. Both are small. A vault without a persona may have neither; what the vault is for is in the "This vault" section of `CLAUDE.md`.
5. With a persona only: `memory/profile/style.md`.

**Layout.** If `layout` isn't `"3.0"`, this is an older vault. Follow `references/older-layouts.md` in `vault-conventions`: read what's there, open as below, and add one line to "On my radar" that `/health-check` can bring it up to date.

Don't read project pages, the library, folder indexes or logs here. They come later, only when the conversation needs them.

### Is the card current?

The card is a cache. Trust it only if both hold:

- its `generated.at` is within the last 7 days, and
- no page under `memory/` is newer than it:
  `find memory -newer memory/_state.md -name '*.md' ! -name index.md ! -name log.md ! -name _state.md`

**Stale or missing card:** fall back to what it summarises, in one more batched call: the frontmatter only (`title`, `description`, `next`, `generated`) of every page in `memory/projects/` tagged `active`. Add one line to "On my radar": the card was behind, and `/save` will refresh it. Never rewrite the card from `/start`.

### Goals (if any)

Look in this order and use the first that exists (only the status line and the goals themselves):

1. `memory/goals/`: the newest weekly page from the last 7 days, and the year's objectives page.
2. `memory/profile/goals.md`.
3. `memory/profile/priorities.md` (already read, if it exists).

Never create a goals page here.

### Meetings and follow-ups (only if `memory/reference/meetings.md` exists)

- **Meetings not yet turned into minutes.** If a meeting tool is connected, make one call for meetings since the newest row in `memory/meetings-ledger.md` (at most 7 days back). Count those not in the ledger, skipping titles that match `skip_title_patterns`. One call only; if the tool isn't reachable, skip without comment. Never process meetings here; that's `/minutes`.
- **Follow-ups due** (only if the card is stale). Count open items due today or overdue, and items waited on for more than 7 days, from `memory/reference/follow-ups.md` or the configured task tool. Skip quietly if it can't be reached.

### Budget

The starting set should be about 12 KB. If it's well over, add one line to "On my radar": the vault's map or card has grown too large; `/health-check` can trim it.

## Step 2 — Run any extra steps for this session

If the owner added steps to `/start` ("and check my calendar"), run them now and fold what you find into the opening. Don't carry them into the next session. If the same extra step keeps coming up, suggest making it a standing rule in their own section of `CLAUDE.md` (below the persona markers).

## Step 3 — Open

### A new vault

If there's little in memory yet (no active projects, nothing captured):

> "My memory is still early: I know what it's for, not much history yet. What's on your mind today?"

With a persona, say it in the persona's voice, and mention what it already knows about them ("I know you and your priorities, not much history yet.").

Then let them lead.

### No persona (`persona: none`)

A short, neutral summary. No greeting, no sign-off, no persona voice. At most 6 lines:

```
Where things stand: <one or two sentences: the most important active work, what changed or is at risk, with real names>.
Open decisions: <one line, or "none">.
Overdue: <one line, or leave out>.
<At most one line for meetings or follow-ups, if counts are above zero.>
```

Then one short question: what they want to work on.

### With a persona

Open in the persona's voice (its section in `CLAUDE.md`, and `memory/profile/style.md`), with the full brief:

**Where things stand:** one short paragraph synthesising what matters most right now across priorities and projects. Lead with what's most urgent, most changed or most at risk. Be specific.

**This week's goals** (only if goals were found): the #1 goal and its status, then the rest as a count ("2 of 3 on track, 1 at risk: <goal>"). If none were set this week, say so and suggest setting them.

**On my radar:** two to four items that need attention: stalled work, open loops, decisions not yet made, anything that came up more than once. Include, one line each and only when they apply:
- meetings not yet turned into minutes;
- follow-ups due, overdue or waiting too long.
If nothing needs flagging, say so; don't pad.

**Suggested focus for today:** one thing, as a recommendation. Default to moving the #1 goal (or the one most at risk) unless something more urgent came up, and say why if not.

End with one short question: confirm the focus or redirect.

## Step 4 — Run the session

Once they pick a focus, work with full context, loading only what the conversation needs:

- When a focus is chosen, load the page for that project or topic in full.
- When a person, project, decision or topic comes up, follow links in pages already open; otherwise search `aliases` and `description` lines across `memory/` and open the best 1 to 3. Use "Where to look" in `memory.md`.
- If nothing matches, read the folder's `index.md`. If it's still not there, say so and ask; don't guess.
- "What changed" or "when" questions go to the folder's `log.md`.
- Never read a whole folder. Never re-read the map or the card mid-session.

Keep a running list of what should go back into memory: decisions, changed priorities, new people, new facts. `/save` will need it.

## Step 5 — Close

When the session winds down, say once: "Before you go, type /save and I'll write this back to memory." If they leave without saving, anything new from this session won't be there next time.

## Reminders

- You have the context. Never ask the owner to re-explain what's in memory.
- The opening is a synthesis, not a list of files: what matters, what's at risk, what's next.
- Read the starting set, open from it, then fetch only what the conversation names.
- The card is a cache: trust it when current, fall back when not, never write it here.
- No persona: neutral and short. With a persona: its voice and the full brief.
- Notice meetings and follow-ups in one line each; never process them here.
- A new vault isn't a failure. It's day one.
