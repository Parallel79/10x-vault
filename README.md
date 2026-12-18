# 10xVault

**A memory your AI keeps for you.** 10xVault turns a folder on your computer into a memory that Claude reads at the start of every conversation and adds to as you work. Tell it something once, and it's there next week. Hand it a document, and what matters is written up in plain pages you can open and read yourself. Everything stays on your computer.

You can add an assistant on top, such as a Chief of Staff, a coach or one you describe yourself. That part is optional.

## Install

In Claude Code:

```
/plugin marketplace add Parallel79/10x-vault
/plugin install 10x-vault@parallel79
```

Already have AI Chief of Staff installed? You have the `parallel79` marketplace already, so run `/plugin marketplace update parallel79` instead of the `add` line, then the `install` line.

In the Claude desktop app (Cowork), add the marketplace `Parallel79/10x-vault` under Customize → Plugins, then install 10xVault.

You'll need Python 3.9 or later on your computer (macOS and most Linux systems have it). The plugin uses it to check your memory and keep its lists up to date. Git is optional; see "History and undo" below.

## Your first ten minutes

1. Make an empty folder for your memory, and open it in Claude.
2. Type `/setup`. It creates the folder's layout, then asks three short questions about the memory: what it's for, how you'll use it, and any rules for what's kept in it. Answer in your own words. You can stop at any point and pick up later.
3. When it's done, type `/start` at the beginning of each conversation from then on.

## The one habit

> **The conversation is short-term memory. The vault is long-term memory. `/save` is the save button.**

While you talk, everything is live but temporary. When you say `/save` (or "save this", or just "that's all for today"), what mattered is written down: decisions, new facts, changed plans, people. Next time, it's still there.

## What you can ask for

| Type | What it does |
|---|---|
| `/start` | Picks up where you left off: what's active, what's overdue, what changed |
| `/save` | Writes what mattered from this conversation into memory |
| `/capture` | Adds one source: a link, a document, an email, pasted text |
| `/sync` | Files everything you've dropped into the `raw/` folder |
| `/query` | Answers a question from your memory and says which pages it used |
| `/minutes` | Turns a meeting (a transcript, notes, or a quick debrief) into minutes, action items and memory updates |
| `/health-check` | Checks the memory is in good shape, fixes what's safe, asks about the rest |
| `/undo-change` | Puts things back the way they were before a change (needs history, see below) |
| `/git-setup` | Optional: keeps a history of every change on your computer |
| `/goals` | Optional: the year's targets and each week's goals |
| `/persona-setup` | Optional: gives your assistant a role and a name, then it gets to know you |
| `/recenter` | With an assistant: brings it back in character if it starts to sound generic |

You don't have to remember the names. Saying "save this", "what do we know about the website relaunch?" or "write up my call with Sam" works too.

## What's in the folder

```
your-vault/
  CLAUDE.md     how the vault works, and your assistant's instructions if you have one
  memory.md     the map: what each folder holds
  raw/          sources exactly as they arrived; never changed
  memory/       what's been learned, one page per topic
    profile/    about you, once an assistant has got to know you
    projects/   one page per project
    library/    reference knowledge and captured sources
    meetings/   minutes, once you use /minutes
    archive/    pages taken out of everyday use, still searchable
```

It's all plain text. Open any page in a text editor or in [Obsidian](https://obsidian.md), which also shows how pages link to each other. If 10xVault ever went away, your memory would still be there, readable.

Two rules keep it trustworthy. Sources in `raw/` are never edited, so you can always check where something came from. And every page says where it came from: a source, a conversation, or other pages.

## An assistant on top

`/persona-setup` gives your assistant a role and a name. Pick the Chief of Staff, or describe your own: a coach, a general counsel, a sales partner. Then the assistant gets to know you, in its own voice: who you are, what you want help with, what matters to you, how you like to work. It asks what that role needs, one question at a time. It adds `/recenter`, which brings it back in character if it starts to sound generic. You can change or remove it any time, and your memory stays as it is.

## Meetings

`/minutes` works with a meeting tool you've connected (such as Granola, Fireflies or Otter), with a transcript file, with notes you paste in, or with a two-minute spoken debrief. It drafts the minutes, shows you a card to check, then saves them, updates the related pages, and sends action items where you keep tasks (or keeps a follow-up list in memory). The first time, it asks two questions about how you'd like it to work.

## History and undo

`/git-setup` keeps a history of every change on your computer, using Git. Nothing is uploaded anywhere. With history on, `/undo-change` (or just "undo that") can take back any single change: a save, a sync, a set of minutes. Without it, 10xVault still works; you just can't undo.

## Keeping it healthy

Run `/health-check` every week or two. It checks every page, rebuilds the lists and the summary card, and asks you about things only you can decide: a project that hasn't moved in a month, two pages that disagree, sources waiting to be filed. It never deletes anything without asking. Old pages go to the archive, where they can still be found.

## Coming from AI Chief of Staff or 10x Brain

Install 10xVault (if you have AI Chief of Staff, see the note under Install), open your existing folder, and run `/health-check`. It shows what will change and asks before doing anything:

- **AI Chief of Staff vaults** (any version) are brought up to date step by step. Your sources, minutes, reviews and goals move into the new layout, and your Chief of Staff instructions and your own notes come across as they were.
- **10x Brain bundles**: clone the bundle to a folder first. It becomes your own vault; the shared bundle online isn't touched.

Nothing is deleted. If your folder keeps a history, it saves a restore point first; if not, it offers to make a copy.

Uninstall the old plugin afterwards, so its commands don't clash with 10xVault's.

## Privacy

Your memory is a folder on your computer. 10xVault doesn't send it anywhere and has no server. Claude reads the pages it needs during a conversation, the same as any file you share with it. Meeting tools and task tools are used only if you've connected them yourself. See the [privacy policy](https://parallel79.com/10x-vault/privacy).

## Help

Questions or problems: [parallel79.com/10x-vault/support](https://parallel79.com/10x-vault/support).

## License

MIT. Made by [Parallel79](https://parallel79.com).
