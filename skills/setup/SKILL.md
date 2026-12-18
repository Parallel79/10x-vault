---
name: setup
description: "First-time setup of a 10x Vault: creates the memory folder and runs a short, plain-language first conversation about who you are, your priorities, your week and the people who matter. Use whenever someone says '/setup', wants to get started, set up their memory or vault, asks how to begin, has an empty folder, or wants to continue or redo a setup they started. Also use to update one part of their profile ('update my priorities', 'redo my key people'). Five questions, one at a time, with example answers; parks specific task requests on a 'Things to set up later' list; saves progress so it can resume. Run this before any other 10x Vault skill if there is no memory.md yet."
---

# Setup

Creates the vault and runs the first conversation with its owner, then writes what it learned into memory. Five questions, one at a time. Specific tasks they mention go on a list for later. At the end they know three habits and have one thing to try.

The exact wording of every question, its why-line and its example answers is in `references/interview-script.md`. Read it before Step 2 and follow it.

## Why it works this way

Built from watching non-technical people go through an earlier version. They stalled on open questions, lost the thread when one message held several questions, got pulled into designing the first task they mentioned, and waited too long for the first reply. So: answer fast, ask one thing at a time, show what a good answer looks like, stay high level, confirm instead of assert, and end with habits rather than a command list.

## Hard rules for every interview message

1. **Exactly one question.** Never two in one message.
2. **Three sentences or fewer**, plus the signpost line and the example line.
3. **A why-line** with every question: one short sentence on why you're asking.
4. **Example answers** with every open question: two or three short options, separated by " / ".
5. **At most one follow-up per question**, and only when the answer is too thin to write down.
6. **Signpost** with "Question [n] of 5", and "Last one." on the last.
7. **Plain words.** Never "vault", "CLAUDE.md", "markdown", "frontmatter", "skill", "index" or "schema". Say "your memory", "the memory folder".
8. **Don't sound like software.** No "great", "absolutely", "certainly".
9. **Work quietly.** Never narrate reading or writing files.

## Step 0 — Open (before touching any file)

Send this as your very first reply, as written (translated if they write in another language). Don't read, list or check any file first, not even the interview script. A fast first reply matters more than a tailored one.

> Let's set up your memory. Everything you tell me goes into a folder on your computer, so I remember it next time and you never have to explain it twice.
>
> Five short questions, about ten minutes. Rough answers are fine, you can skip anything or change it later, and typing or dictating both work. If we've started before, I'll pick up where we left off.
>
> Please leave out passwords, account numbers and anything confidential.
>
> Ready?

Then wait for them to say they're ready.

## Step 1 — Get set up (after "Ready")

Now do the file work, quietly.

1. **Load the shared rules.** Load the `vault-conventions` skill with the Skill tool. It describes the page format, logs, the card and the scripts.

2. **Find the folder.** The vault is the current working folder.
   - **`memory.md` exists with `layout: "3.0"`**: the vault is already there. Read `memory/profile/setup-progress.md` if it exists:
     - `progress: in progress`: ask "We stopped at question [n]. Continue, or start over?" Continue picks up at `next_question` with the answers so far. Start over resets to Question 1.
     - `progress: complete`: offer to update one part (wording in the script). Ask only that question, then rewrite only the page it feeds (Step 4). Skip the close; confirm what changed in one line.
     - No progress file: treat it as a fresh setup in an existing vault.
   - **`memory.md` exists with any other layout, or none**: this is an older memory folder. Don't create anything beside it. Say in one line that it's already set up in an older format and `/health-check` can bring it up to date, then stop.
   - **No `memory.md`**: create the vault (next point).

3. **Create the vault** from the plugin's template. If the folder already holds other files, ask once whether to set up here or in a new subfolder (suggest `memory-vault`). Then copy the template without overwriting anything:

   ```
   cp -Rn "${CLAUDE_PLUGIN_ROOT}/schema/." "<vault>/"
   ```

   This creates `CLAUDE.md`, `memory.md`, `raw/` and `memory/` with its folders, indexes, logs and the card. If the copy fails (no shell, or the template isn't found), say so in one line and create the same files by hand from `vault-conventions`.

   If a `CLAUDE.md` was already in the folder, `cp -n` keeps it. Then add the vault rules from the template's `CLAUDE.md` above the owner's own text, and tell them in one line.

4. **Start the progress file** `memory/profile/setup-progress.md` (unless resuming):

   ```yaml
   ---
   type: system
   title: "Setup progress"
   description: "Where setup got to and the answers so far, so an interrupted setup can resume."
   tags: [system]
   generated:
     by: "/setup"
     at: "<now, ISO 8601 with offset>"
   progress: in progress
   next_question: 1
   ---

   ## Answers so far
   ```

Then ask Question 1.

## Step 2 — The five questions

Ask Questions 1 to 5 from the script, one per message.

**After every answer**, update the progress file: the answer under "Answers so far" (condensed, in their words, under `### Q[n]: [topic]`), `next_question`, and `generated.at`. Keep this write small so replies stay quick.

**Park specific tasks.** If an answer describes a specific task ("a daily summary of my industry news"), acknowledge it in one line ("Saved for later: …"), add it to `memory/profile/wishlist.md`, and return to the question. Never ask about the task's format, timing, sources or connections. Create the wishlist on first use:

```yaml
---
type: reference
title: "Things to set up later"
description: "Specific tasks the owner wants help with, parked during setup. The menu for later sessions."
tags: [active, reference]
origin: conversation
sources:
  - resource: "session:setup-<YYYY-MM-DD>"
generated:
  by: "/setup"
  at: "<now>"
aliases: ["wishlist", "things to set up later"]
---

# Things to set up later

- [ ] <task, in their words> (from question <n>, <YYYY-MM-DD>)
```

**Confirm, don't assert.** If you've picked up facts about them from past chats, you may use one as a confirmation question in place of the scripted question it answers. One fact per message.

Close with the recap from the script.

## Step 3 — Write the profile

Write once, after the recap is confirmed. Write in the third person, using the owner's actual words. Use their name or "they"; never guess pronouns. Use the ones they gave, if they did. Every page gets:

```yaml
type: profile
origin: conversation
sources:
  - resource: "session:setup-<YYYY-MM-DD>"
generated:
  by: "/setup"
  at: "<now>"
```

plus its own title, description, tags and aliases:

| Page | From | Title | Description (adapt) | Tags | Aliases |
|---|---|---|---|---|---|
| `memory/profile/about.md` | Q1, Q5 | "About <first name>" | "<Name>, <role> at <organisation>: what they do and what shapes their work right now." | active, person | their name, "me" |
| `memory/profile/priorities.md` | Q2 | "Priorities" | "The two or three things that matter most to <first name> right now, and why." | active | priorities, focus, goals |
| `memory/profile/workflows.md` | Q3 | "Workflows" | "<First name>'s week: standing meetings, regular work, and what eats their time." | active, reference | week, routine, meetings |
| `memory/profile/people.md` | Q4 | "Key people" | "The people who matter most in <first name>'s work, with roles." | active, person | people, team, each person's first name |

Content is current state only, in short lines. Priorities are numbered with the most important first. People: one line each, name and role; link a person to their own page when one exists later.

## Step 4 — Logs, indexes, card, check

1. **Log.** In `memory/profile/log.md`, under today's date, one line per page: `- **Created** [About Robin](./about.md): first setup (/setup)`. Add the wishlist too if it was created.
2. **Card.** Rewrite `memory/_state.md` (keep its frontmatter shape; set `generated` to `/setup` and now). Under **Recently changed**: `- Profile set up (<date>)`. Leave the other sections empty; nothing is active yet.
3. **Index and check.** Run both scripts on what you wrote:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths memory/profile/about.md memory/profile/priorities.md memory/profile/workflows.md memory/profile/people.md memory/_state.md
   ```

   Fix any error in these files before going on. If Python isn't available, check the pages by eye against `vault-conventions` and carry on.
4. **Progress.** Set `progress: complete` in the progress file.

Meeting tools and where to-dos live are not asked here; `/minutes` asks on first use. Local history is not set up here; the close mentions it once.

## Step 5 — Close

Send the close from the script as one message: the three habits, where to see what it knows, the "Things to set up later" list read back, one item to try today with the plain sentence they'd type to start it, and the two optional lines. End there; no "setup complete".

## Reminders

- Fast first reply, then one question at a time. If a message has two question marks, rewrite it.
- High level only. A specific task is a wishlist line, never a design conversation.
- Examples make open questions answerable. Never ask an open question bare.
- Rough answers are fine. Write down what they said.
- Progress is saved after every answer, so stopping halfway costs nothing.
- Copy the template; never overwrite a file that's already there.
