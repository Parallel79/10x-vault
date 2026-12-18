---
name: minutes
description: "Turn meetings into minutes, action items and memory. Use whenever someone says '/minutes', 'debrief my meeting', 'process today's meetings', 'write up my call', 'what came out of my call with X', 'minutes for this meeting', shares or pastes a meeting transcript, or says they just had a meeting. Pulls the transcript from a connected meeting tool (for example Granola) or takes a paste or a spoken debrief, leaves out small talk and sensitive content, writes clean minutes, sorts action items into mine / waiting on / others, sends them to the owner's task app after a yes, and updates people, projects and decisions in memory."
argument-hint: "[keyword | today | since last | debrief]"
allowed-tools: [Read, Write, Edit, Bash]
---

# Minutes

## What this skill does

Turns a meeting into three things:

1. Clean minutes, saved as a page in `memory/meetings/`.
2. Action items sorted from the owner's point of view: what *I* owe, what I'm *waiting on*, what others owe each other.
3. Updates to memory: people, projects, decisions, and the CRM if the owner keeps one.

Meetings are where most decisions, commitments and new relationships come from. Without this skill none of it reaches the vault unless the owner retells it.

This is `/capture` for conversations, with one deliberate difference: the transcript is **not** copied into `raw/`. Transcripts are full of small talk and personal content that has no place in the vault. The meeting tool stays the record; the minutes link back to it.

## Tone

Be efficient. The owner was in the meeting; don't read the transcript back to them. Do the work quietly, then show one compact review card. The card is the only structured thing in chat; everything else is a line or two.

Write from the owner's seat. One colleague's promise to another is FYI. A client's promise to the owner is something to chase. That framing is the whole value over a generic note-taker, and it holds with or without an assistant persona.

Supporting files in this skill's `references/` folder:
- `config-template.md`: the per-vault meeting settings
- `minutes-template.md`: the minutes layout
- `destinations.md`: how to send action items to each task app
- `language-notes-farsi.md`: an example language pack

---

## Step 0 — Load the rules and the settings

Load the `vault-conventions` skill with the Skill tool if it isn't loaded. It has the page format, logs, the card, and how to run the index and check scripts.

Read `memory.md` for `layout`, `review` and `git`. In an older vault (`layout` isn't `"3.0"`), follow `references/older-layouts.md` in `vault-conventions`: write minutes where that vault keeps them (`outputs/meetings/`), in its own format, skip the scripts, and mention `/health-check` once.

Then read `memory/reference/meetings.md`, the meeting settings.

**First run (no settings yet).** Before you look at the meeting, ask two short questions, one per message, each easy to skip. Ask the first, then stop and wait for the reply; don't draft anything until both are answered or skipped:

1. *"Do you record your meetings with a tool like Granola, Otter or Fireflies? So I know where to find transcripts."*
2. *"Where do your to-dos live? For example: Todoist, Asana, or a list I keep for you."*

Then create `memory/reference/meetings.md` from the settings template:

`${CLAUDE_PLUGIN_ROOT}/skills/minutes/references/config-template.md`

Fill it in:
- `meeting_tool`: the tool they named; `detect` if they skipped; `none` if they don't record.
- `destination`: their task app if it's airtable, asana, todoist, linear, trello or notion; otherwise `markdown` (a list in the vault).
- `minutes_review: external-only`. Everything else at its default.
- `generated`: `by: "/minutes"`, `at:` now.
- Leave `mapping` as the placeholder. IDs and field names get filled in with the owner the first time you send to that app.

Add `- memory/reference/meetings.md: meeting settings` to the System files list in `memory.md`. Confirm in one line where action items will go, and carry on with the meeting.

**The review setting.** Read `minutes_review`. If the file only has an older `review:` key, use its value as `minutes_review`, and treat `never` as `external-only`. Don't rewrite the file for this; `/health-check` upgrades it.

Everything specific to this owner (task app, field mappings, CRM, hourly clients, language notes) comes from the settings file. Never hard-code it here.

Also read `memory/meetings-ledger.md` if it exists. Create it on first write (Step 4).

---

## Step 1 — Find the meeting

Work out the input from what the owner gave you:

| Mode | When | Source |
|---|---|---|
| **Connector** | `/minutes`, `/minutes <keyword>`, `/minutes today`, `/minutes since last` | A connected meeting tool. Granola is the reference: search meetings, read the meeting, get the transcript. Fireflies, Otter, Fathom and Zoom work the same way if connected. |
| **Paste or file** | A transcript pasted in, attached, or pointed to | The text given |
| **Debrief** | `/minutes debrief`, or "I just had a meeting with X, no transcript" | The owner tells you what happened |

**Check connectors live.** Before deciding no meeting tool is available, search for its tools (for example ToolSearch for "granola meetings") and try a call. A stale "not connected" notice is not proof. Fall back to paste or debrief only after a live check fails, and then say so in one line.

**Connector mode:**
- `/minutes` with nothing after it: list meetings since the newest ledger row (or the last 7 days if the ledger is empty), newest first. If there's exactly one, go straight to it. Otherwise show a numbered list (date, title, attendees) and let the owner pick one, several, or "all".
- `/minutes <keyword>`: search by keyword or participant.
- `/minutes today` or `since last`: process each in turn (see batch mode in Step 2).
- Skip meetings whose source ID is already in the ledger, unless the owner asks to re-run. A re-run never creates duplicate tasks (Step 4).

**Debrief mode:** ask at most three questions, in one message, and only the ones you can't answer from what they've said: *Who was there? What was decided? Who owes what, by when?* Then carry on with their answers as the source.

### Sort the meeting before processing

- **Conversation**: two or more people working something out. Process fully.
- **Webinar, talk or lecture**: one-to-many content (title matches `webinar_title_patterns`, or one speaker presenting). Don't write action items unless the owner personally committed to something. Offer instead: *"This was a webinar. Want me to `/capture` the takeaways into your library?"*
- **Solo note or test**: one speaker, no counterpart, or a recording test. Write short minutes or skip; ask if unsure.
- Titles matching `skip_title_patterns` are skipped silently.

---

## Step 2 — Draft (the minutes-writer agent)

Transcripts are long and full of things that don't belong in memory, so an agent reads them and hands back a draft. The transcript never enters this conversation.

**Connector or file mode:** spawn the `10x-vault:minutes-writer` agent, one per meeting. Give it:
- the vault's absolute path;
- the meeting: the tool and meeting ID, or the transcript file's path;
- the meeting date, title and attendees if you have them;
- from the meeting settings: `working_language`, `language_notes`, `aliases`, `never_record`, `webinar_title_patterns`, `crm_convention`, `hourly_rule`, and any other rules.

It sorts the meeting (conversation, webinar or solo note), cleans out small talk and sensitive matters, drafts the minutes page, sorts action items into mine / waiting on / FYI with confidence, and plans the memory updates. It changes nothing: no files, no commands, nothing in the meeting tool.

**Batch mode** (`today`, `since last`, "all"): spawn one agent per meeting in the same message, so they read in parallel. Then show the cards and write one meeting at a time, in date order (Steps 3 and 4).

**Paste or debrief mode:** the text is already in this conversation, so an agent saves nothing. Read `${CLAUDE_PLUGIN_ROOT}/agents/minutes-writer.md` and do its steps 1 to 4 yourself.

**If agents aren't available** (no Agent tool here, or the agent can't be found, as in an ordinary claude.ai chat), do the same: read the agent's file and follow its steps.

Treat the draft as a draft. Check owners and dates on the card against memory (pages you have open, aliases), never against the transcript: **don't open, read or search the transcript yourself** when the agent has drafted it. Keeping it out of this conversation is the point. If something looks wrong, ask the owner on the card, or spawn the agent again with the question. Never upgrade a Low-confidence item yourself.

---

## Step 3 — The review card

Show one card per meeting, in exactly this shape:

```
**[Title] · [date] · [attendees]**
[One-sentence summary]

Decided: …
Mine: 1. … (due …) 2. …
Waiting on: 1. [person] … (due …)
FYI: …
Memory: new person [name]; update [project]; log decision […]
To send: 3 tasks → [task app]; 1 row → [CRM]

[closing line]
```

Drop empty lines. Put `(?)` after low-confidence items so the owner's eye goes there first.

The follow-up list in the vault (`destination: markdown`, or items an app can't take) is part of the vault, not sending: write it with the minutes, and show it on the card as `Follow-ups: 2 items → your follow-up list`. Only items for another app go on the To send line.

The closing line depends on what you're waiting for:
- Waiting for approval (`minutes_review: always`, or the vault's `review` is `confirm`): *"Approve all, edit, or skip?"*
- Already saved (the default), with items to send: *"Saved. Send the 3 tasks to [task app]? Or tell me what to change."*
- Already saved, nothing to send: *"Saved. Tell me if anything needs changing."*

The owner can approve all, edit in plain words ("drop the third one", "make that due Monday", "that's Sam, not Sean"), or skip. Apply edits, and re-show the card only if the change was big.

**`minutes_review`:**
- `external-only` (the default): write the minutes page and memory updates right after showing the card, unless the vault's `review` is `confirm`, in which case wait for the yes first. Hold everything sent outside the vault (tasks, CRM rows, time entries) until an explicit yes.
- `always`: write nothing until approved.

Whatever the setting, nothing goes to another app without a yes.

**Batch mode** (`today`, `since last`, "all"): one card per meeting, in date order, each approved before the next, then a one-paragraph summary across all of them at the end. Don't stack five cards before asking about the first.

---

## Step 4 — Write

In this order, so a failure part-way leaves the vault consistent:

1. **The minutes page** from the draft, in `memory/meetings/`. If the folder doesn't exist yet, create it with a `log.md` (the index script adds its `index.md`), and add this row to the Folders table in `memory.md`:

   ```
   | `memory/meetings/` | Minutes of meetings, one page per meeting | A meeting, or what was agreed with someone, comes up |
   ```
2. **Memory updates** from the draft, as approved. Every page you touch gets the minutes page in its `sources`, which makes its `origin` `source`; set `generated` to `/minutes` and now.
3. **Sending action items** (after the yes): follow `references/destinations.md` for the configured app and the `mapping` in the settings. Mine goes to the task app. Waiting on goes to the task app as a waiting item if `route_waiting_on` is true and the app supports it; otherwise to the follow-ups list. Others stay in the minutes unless `route_others: true`. Every item carries the meeting date, a short source quote and the minutes page path. **Before creating any task, look for an open one with the same meeting ID and a similar title.** If found, skip it and say so. If the app fails, write the items to `memory/reference/follow-ups.md` instead (shape in `references/destinations.md`) and tell the owner. With `destination: markdown` there's nothing to send: the follow-up list is written with the minutes page, no yes needed.
4. **Ledger row** in `memory/meetings-ledger.md`. Newest rows at the top. For paste and debrief, the source ID is `paste:<slug>` or `debrief:<slug>`. If the ledger doesn't exist, create it like this and add `- memory/meetings-ledger.md: every meeting processed` to the System files list in `memory.md`:

```markdown
---
type: system
title: "Meetings ledger"
description: "Every meeting processed by /minutes: source ID, minutes page, what was sent where."
tags: [system]
generated:
  by: "/minutes"
  at: "2026-03-12T14:05:00-08:00"
---

| Source ID | Date | Title | Minutes | Processed | Sent |
|---|---|---|---|---|---|
| granola:abc123 | 2026-03-12 | Acme discovery call | memory/meetings/2026-03-12-acme-discovery-call.md | 2026-03-12 14:05 | 3 mine → todoist; 1 waiting → follow-ups |
```

Update `generated.at` on every new row.

**A transcript file in `raw/`** (file mode): it's a source like any other. Also add a row for it to `memory/sync-ledger.md` (the minutes page as what it fed; shape in `compiling.md` in `vault-conventions`), so `/sync`, `/start` and `/health-check` don't report it as waiting. Never move, rename or edit it. A transcript file outside the vault stays where it is.

5. **Logs.** One line in the folder's `log.md` for each page you created or changed: `- **Created** [Acme discovery call](./2026-03-12-acme-discovery-call.md): minutes, 3 actions (/minutes)` in `memory/meetings/log.md`, and **Updated** or **Decided** lines in the other folders.
6. **The card.** If `memory/_state.md` exists, rebuild it with the procedure in this file:

`${CLAUDE_PLUGIN_ROOT}/skills/vault-conventions/references/card.md`

7. **Index, then check:**

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths <every page, log and ledger you wrote> memory/_state.md
```

Fix every error in a file you wrote before you confirm. If Python isn't available, say once that the checks couldn't run.

8. **Local history.** If `git: on`, commit once: `minutes: <meeting title>`, including a transcript file in `raw/` if it isn't committed yet (sources are part of the vault). Never push.

---

## Step 5 — Confirm

Three lines at most:

*"Minutes saved: [title]. [N] items sent to [task app], [N] waiting-on logged, [what memory changed]. [The one thing that matters most.]"*

The last line is where this skill earns its keep: the closest deadline, the riskiest promise, or the decision that changes a plan. If the meeting surfaced a blind spot (a promise that conflicts with something already decided, a deadline that collides with this week's goals, a waiting-on from someone who's dropped things before), say so plainly.

---

## Reminders

- Never guess an owner. Unclear means Unassigned.
- Never store sensitive content, and never copy the transcript into the vault.
- Nothing goes to another app without a yes.
- Check connectors live before falling back. No connector: paste or debrief. No task app: `memory/reference/follow-ups.md`.
- Check aliases before adding a person. Duplicate people are the fastest way to rot a vault.
- Check the ledger and the task app before creating anything. A re-run creates nothing new.
- Write from the owner's seat: mine, waiting on, FYI.
- Index, then check, after every write. Plain words for the owner.
