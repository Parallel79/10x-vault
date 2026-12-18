---
name: setup
description: "First-time setup of a 10xVault: creates the memory folder and asks three short questions about the memory itself: what it's for, how it'll be used, and any rules for what's kept in it. Use whenever someone says '/setup', wants to get started, set up their memory or vault, asks how to begin, has an empty folder, or wants to continue or redo a setup they started. Also use to change what the memory is for or its rules ('change what this memory is for', 'add a rule: never keep client names', 'update the rules for this folder'). Asks nothing personal: getting to know the owner belongs to /persona-setup. One question at a time, with example answers; parks specific task requests on a 'Things to set up later' list; saves progress so it can resume. Run this before any other 10xVault skill if there is no memory.md yet."
---

# Setup

Creates the vault and asks its owner three things about it: what it's for, how they'll use it, and whether any rules govern what's kept in it. Then writes those answers where every later session sees them. At the end they know three habits and have one thing to try.

Setup is about the vault, not the person. Don't ask who they are, their role, priorities, week or people. That comes later, from `/persona-setup`, where an assistant gets to know them in its own voice. A vault can be about a client, a project, a topic or a whole business, and none of that needs personal details.

The exact wording of every question, its why-line and its example answers is in `references/interview-script.md`. Read it before Step 2 and follow it.

## Why it works this way

Built from watching non-technical people go through an earlier version. They stalled on open questions, lost the thread when one message held several questions, got pulled into designing the first task they mentioned, and waited too long for the first reply. So: answer fast, ask one thing at a time, show what a good answer looks like, stay high level, and end with habits rather than a command list. Three questions keep it short; the vault learns the rest as it's used.

## Hard rules for every interview message

1. **Exactly one question.** Never two in one message.
2. **Three sentences or fewer**, plus the signpost line and the example line.
3. **A why-line** with every question: one short sentence on why you're asking.
4. **Example answers** with every open question: two or three short options, separated by " / ".
5. **At most one follow-up per question**, and only when the answer is too thin to write down.
6. **Signpost** with "Question [n] of 3", and "Last one." on the last.
7. **Plain words.** Never "vault", "CLAUDE.md", "markdown", "frontmatter", "skill", "index" or "schema". Say "your memory", "the memory folder", "my instructions".
8. **Don't sound like software.** No "great", "absolutely", "certainly".
9. **Work quietly.** Never narrate reading or writing files.

## Step 0 — Open (before touching any file)

Send this as your very first reply, as written (translated if they write in another language). Don't read, list or check any file first, not even the interview script. A fast first reply matters more than a tailored one.

> Let's set up your memory. It's a folder on your computer where I keep what you share with me, so I remember it next time and you never have to explain it twice.
>
> Three short questions about what it's for and how you'll use it, a few minutes. Rough answers are fine, you can change them later, and typing or dictating both work. If we've started before, I'll pick up where we left off.
>
> Ready?

Then wait for them to say they're ready.

## Step 1 — Get set up (after "Ready")

Now do the file work, quietly.

1. **Load the shared rules.** Load the `vault-conventions` skill with the Skill tool. It describes the page format, logs, the card and the scripts.

2. **Find the folder.** The vault is the current working folder.
   - **`memory.md` exists with `layout: "3.0"`**: the vault is already there. Read `memory/profile/setup-progress.md` if it exists:
     - `progress: in progress`: ask "We stopped at question [n]. Continue, or start over?" Continue picks up at `next_question` with the answers so far. Start over resets to Question 1.
     - `progress: complete`: offer to change one part (wording in the script). Ask only that question, then rewrite only what it feeds (Step 3). Skip the close; confirm what changed in one line.
     - No progress file: treat it as a fresh setup in an existing vault. If `memory/profile/about.md` exists, it was set up by an earlier version; leave the profile pages alone.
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

## Step 2 — The three questions

Ask Questions 1 to 3 from the script, one per message: what the memory is for, how they'll use it, and any rules for what's kept.

**After every answer**, update the progress file: the answer under "Answers so far" (condensed, in their words, under `### Q[n]: [topic]`), `next_question`, and `generated.at`. Keep this write small so replies stay quick.

**Personal details.** If they offer facts about themselves (their role, their priorities), don't write them anywhere in this step and don't ask more. Keep only what describes the memory ("it's for my consulting business" is about the memory; "I've run it for ten years" is about them).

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

Close with the recap from the script.

## Step 3 — Write what the memory is for

Write once, after the recap is confirmed. Use the owner's actual words. Write about the memory, in the third person ("the owner"), never about the person.

1. **The "This vault" section of `CLAUDE.md`.** Replace everything between `<!-- 10x-vault:vault:start -->` and `<!-- 10x-vault:vault:end -->` with:

   ```
   <!-- 10x-vault:vault:start -->
   ## This vault

   What it's for: <one or two sentences, from Q1>.
   How it's used: <one or two sentences, from Q2>.

   Rules for what's kept here, set by the owner:
   - <one line per rule, from Q3, in their words>

   These rules add to the ones below. If one would break a rule below (for example, editing `raw/`), follow the rule below and tell the owner.
   <!-- 10x-vault:vault:end -->
   ```

   No rules: write `Rules for what's kept here: none yet.` and leave out the line after it. Write a rule as an instruction you can follow ("Never keep clients' personal details."), not as a wish. If the markers are missing (a vault from an earlier version), add the block just after the opening paragraph of `CLAUDE.md`, above `## The vault`. Never touch anything outside the markers.

2. **`memory/reference/about-this-vault.md`**, a page:

   ```yaml
   ---
   type: reference
   title: "About this vault"
   description: "What this memory is for and how the owner uses it."
   tags: [reference]
   origin: conversation
   sources:
     - resource: "session:setup-<YYYY-MM-DD>"
   generated:
     by: "/setup"
     at: "<now>"
   aliases: ["this vault", "what this memory is for", "purpose"]
   ---
   ```

   Body, short lines, current state only: `## What it's for` (Q1, with any detail that didn't fit the one-line version), `## How it's used` (Q2: what goes in, what they'll ask of it), and one line: `Rules for what's kept here are in the vault's instructions (CLAUDE.md, "This vault").` Don't copy the rules here; one copy can't drift. Adapt the description to the answers, 200 characters or fewer ("What this memory is for: Harbor Design's client work, and how the owner uses it.").

When updating one part later, rewrite only what that answer feeds: the matching line of the section, and the matching heading of the page. Set `generated` and add the session to `sources` on the page.

## Step 4 — Logs, indexes, card, check

1. **Log.** In `memory/reference/log.md`, under today's date: `- **Created** [About this vault](./about-this-vault.md): first setup (/setup)` (or **Updated**, with what changed). If the wishlist was created, add its line to `memory/profile/log.md`.
2. **Card.** Rewrite `memory/_state.md` (keep its frontmatter shape; set `generated` to `/setup` and now). Under **Recently changed**: `- Memory set up (<date>)`. Leave the other sections empty; nothing is active yet. When only updating a part, leave the card alone.
3. **Index and check.** Run both scripts on what you wrote:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths memory/reference/about-this-vault.md memory/_state.md
   ```

   Add `memory/profile/wishlist.md` to `--paths` if you wrote it. Fix any error in these files before going on. If Python isn't available, check the pages by eye against `vault-conventions` and carry on.
4. **Progress.** Set `progress: complete` in the progress file.
5. **Local history.** If `git: on` (an existing vault), commit once: `setup: <what changed>`. Never push.

Meeting tools and where to-dos live are not asked here; `/minutes` asks on first use. Local history is not set up here; the close mentions it once.

## Step 5 — Close

Send the close from the script as one message: the three habits, the `/persona-setup` offer, the "Things to set up later" list read back, one thing to try today with the plain sentence they'd type to start it, and the optional history line. End there; no "setup complete".

## Reminders

- Fast first reply, then one question at a time. If a message has two question marks, rewrite it.
- About the memory, never about the person. Personal questions belong to `/persona-setup`.
- High level only. A specific task is a wishlist line, never a design conversation.
- Examples make open questions answerable. Never ask an open question bare.
- The owner's rules go in "This vault" in `CLAUDE.md`, where every session reads them; the page holds purpose and use only.
- Progress is saved after every answer, so stopping halfway costs nothing.
- Copy the template; never overwrite a file that's already there.
