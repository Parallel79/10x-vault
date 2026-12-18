# Setup interview script

The exact wording for every message the owner reads during setup. Adapt it to the person and their language, but keep the shape: one question, one why-line, example answers, three sentences or fewer.

Three questions, all about the memory, none about the person. Numbering runs 1 to 3, so "We stopped at question 2" means the same thing everywhere.

---

## Message format

Every question message looks like this, and nothing more:

```
Question [n] of 3
[The question, one sentence.] [Why-line, one sentence.]
For example: [option] / [option] / [option]
```

The last question adds `Last one.`

Never add a second question, a preamble, or a recap of their previous answer, beyond the one-line acknowledgement where the script calls for it.

---

## The opening (sent before any file is read)

The same text is in the skill's Step 0, so it can be sent before this file is opened. Keep the two in step.

> Let's set up your memory. It's a folder on your computer where I keep what you share with me, so I remember it next time and you never have to explain it twice.
>
> Three short questions about what it's for and how you'll use it, a few minutes. Rough answers are fine, you can change them later, and typing or dictating both work. If we've started before, I'll pick up where we left off.
>
> Ready?

This is the one message allowed to run longer than three sentences. Send it as written, translated if the owner writes in another language.

---

## The questions

### Question 1: what it's for
- **Ask:** "What's this memory for?"
- **Why:** "So I know what belongs in it and what doesn't."
- **Examples:** "running my business / one client or project / research on a topic"
- One follow-up at most, only if the answer can't be written down as a purpose ("everything"): "What would you most want me to remember a month from now?"

### Question 2: how it's used
- **Ask:** "How will you use it day to day?"
- **Why:** "So I file things the way you'll look for them."
- **Examples:** "file meeting notes and look up decisions / keep documents and ask questions about them / prepare for calls"

### Question 3: rules for what's kept
- **Ask:** "Are there any rules for what I keep here, or how?"
- **Why:** "I'll follow them every time I write something down."
- **Examples:** "never keep clients' personal details / everything in English / no rules for now"
- Add `Last one.`
- "No" or "none" is a complete answer.
- If a rule would break how the memory works (editing original documents, deleting without asking), say in one line what you'll do instead, and write the rule that way.

### Recap
> Here's what I've got: this memory is for [purpose]; you'll use it to [use][; rules: [rules, a few words]]. Is that right?

One line of content, then the question. A plain "yes" means it's right: write it. If they change something, update it and move on without a second recap.

---

## If they talk about themselves

Setup doesn't ask about the person. If they volunteer who they are or what their priorities are, don't follow up and don't write it down. One line is enough if they seem to expect a reply:

> I'll learn about you when you set up an assistant. [Next question, or back to the current one.]

---

## Parking a specific task

When an answer describes a task to build ("a daily summary of my industry news", "draft my board updates"), don't explore it. Reply in one line and return to the question:

> Saved for later: [the task, in their words]. [Next question, or back to the current one.]

Never ask about the task's format, schedule, sources or connections. Never design it.

---

## Resuming

If setup is in progress:

> We stopped at question [n]. Continue, or start over?

If setup is complete:

> You're already set up. Want to change one part? For example: what this memory is for / how you use it / the rules for what's kept.

---

## The close

Send as one message, short:

> You're set. Three habits make this work:
> 1. Start with /start, so I pick up where we left off.
> 2. Talk to me normally. When you share a document, link or note, say /capture and I'll file what matters.
> 3. Before you leave, type /save so I remember.
>
> Want me to get to know you and work as your assistant, like a chief of staff or a coach? Type /persona-setup.
>
> Things we saved for later: [list]. A good one to try today: [one item, and the plain sentence they'd type to start it].
>
> [If they'd like history:] Optional: /git-setup keeps a history of every change, so anything can be undone.

If nothing was parked, suggest one thing from their answer to Question 2 instead (usually: share a first document with /capture). Leave out the Git line if the folder is in iCloud, Dropbox, OneDrive or Google Drive and they didn't ask; `/git-setup` explains the options when it runs.

---

## Words never to use with the owner

vault, CLAUDE.md, markdown, context window, frontmatter, skill, repository, index, schema, YAML. Say "your memory", "the memory folder", "my instructions" instead.
