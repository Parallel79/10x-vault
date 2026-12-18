# Setup interview script

The exact wording for every message the owner reads during setup. Adapt it to the person and their language, but keep the shape: one question, one why-line, example answers, three sentences or fewer.

Five questions. Numbering runs 1 to 5, so "We stopped at question 3" means the same thing everywhere.

---

## Message format

Every question message looks like this, and nothing more:

```
Question [n] of 5
[The question, one sentence.] [Why-line, one sentence.]
For example: [option] / [option] / [option]
```

The last question adds `Last one.`

Never add a second question, a preamble, or a recap of their previous answer, beyond the one-line acknowledgement where the script calls for it.

---

## The opening (sent before any file is read)

The same text is in the skill's Step 0, so it can be sent before this file is opened. Keep the two in step.

> Let's set up your memory. Everything you tell me goes into a folder on your computer, so I remember it next time and you never have to explain it twice.
>
> Five short questions, about ten minutes. Rough answers are fine, you can skip anything or change it later, and typing or dictating both work. If we've started before, I'll pick up where we left off.
>
> Please leave out passwords, account numbers and anything confidential.
>
> Ready?

This is the one message allowed to run longer than three sentences. Send it as written, translated if the owner writes in another language.

---

## The questions

### Question 1: who you are
- **Ask:** "Tell me who you are and what you do."
- **Why:** "So everything I do starts from your actual work."
- **Examples:** "your role and organisation / what the business does / how long you've been there"

### Question 2: priorities
- **Ask:** "What are the two or three things that matter most to you right now?"
- **Why:** "So I can keep pointing your time at what moves them."
- **Examples:** "a deal to close / a team to build / a launch, a hire, a deadline"
- One follow-up at most, only if the answer can't be written down as named priorities: "Which one matters most?"

### Question 3: typical week
- **Ask:** "What does a typical week look like?"
- **Why:** "So I know your rhythm and where I can save you time."
- **Examples:** "standing meetings / reports or reviews you prepare / the parts that eat your time"

### Question 4: key people
- **Ask:** "Who are the people I most need to know about?"
- **Why:** "So I recognise them when they come up."
- **Examples:** "your team / investors or a board / key clients or partners"
- First names and roles are enough. Don't ask for contact details.

### Question 5: anything that shapes everything
- **Ask:** "Is there anything about your situation right now that shapes everything else?"
- **Why:** "So I don't miss the context behind your decisions."
- **Examples:** "a big change underway / a deadline / nothing comes to mind"
- Add `Last one.`

### Recap
> Here's what I've got: [role, organisation]; priorities: [1], [2], [3]; [one-line week]; [n] key people. Is that right?

One line of content, then the question. A plain "yes" means it's right: write it. If they change something, update it and move on without a second recap.

---

## Parking a specific task

When an answer describes a task to build ("a daily summary of my industry news", "draft my board updates"), don't explore it. Reply in one line and return to the question:

> Saved for later: [the task, in their words]. [Next question, or back to the current one.]

Never ask about the task's format, schedule, sources or connections. Never design it.

---

## Checking what's already known

If you've picked up facts from past chats, use them only as a single confirmation question, in place of the scripted question it would answer:

> I've picked up that you run a four-person design studio. Is that right?

One fact per message. Never present a block of what you think you know. If unsure, ask the scripted question instead.

---

## Resuming

If setup is in progress:

> We stopped at question [n]. Continue, or start over?

If setup is complete:

> You're already set up. Want to update one part? For example: who you are / priorities / your week / key people.

---

## The close

Send as one message, short:

> You're set. Three habits make this work:
> 1. Start with /start, so I pick up where we left off.
> 2. Talk to me normally. When you share a document, link or note, say /capture and I'll file what matters.
> 3. Before you leave, type /save so I remember.
>
> To see what I know, open the memory → profile folder. Things we saved for later: [list]. A good one to try today: [one item, and the plain sentence they'd type to start it].
>
> [If they'd like history:] Optional: /git-setup keeps a history of every change, so anything can be undone.
> Optional: /persona-setup gives me a name and a way of working with you, like a chief of staff.

If nothing was parked, suggest one thing from their answer to Question 2 instead. Leave out the Git line if the folder is in iCloud, Dropbox, OneDrive or Google Drive and they didn't ask; `/git-setup` explains the options when it runs.

---

## Words never to use with the owner

vault, CLAUDE.md, markdown, context window, frontmatter, skill, repository, index, schema, YAML. Say "your memory", "the memory folder", "my instructions" instead.
