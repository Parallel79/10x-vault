# 01 — Product

## One line

10x Vault turns a folder on your computer into a memory your AI keeps for you: sources go in as they arrived, knowledge is compiled into a readable wiki, and it stays true over time. An optional persona, such as a Chief of Staff, can sit on top.

## Who it's for

One person, working locally. A founder, an executive, a consultant, anyone who wants their AI to remember their world across sessions without a database, a server or a GitHub workflow.

## What it is

- **A vault format.** Plain Markdown, aligned with the Open Knowledge Format (OKF) v0.2 and Andrej Karpathy's LLM-wiki pattern: `raw/` holds sources untouched, `memory/` holds the compiled wiki, every claim traces to a source.
- **A set of skills** that set up the vault, feed it (`capture`, `sync`, `minutes`), read from it (`start`, `query`), write conversations back to it (`save`), and keep it healthy (`health-check`, with a deterministic checker).
- **An optional persona layer.** `persona-setup` creates an assistant with a name, a job, a tone and pushback rules, stored as a removable section of the vault's instructions. The Chief of Staff is the built-in template; people can make their own (a coach, a General Counsel).

## What it isn't

- Not multi-user, not shared, not synced through GitHub. (Optional local Git gives history and undo. Nothing is pushed.)
- Not a vector database or RAG. Knowledge is compiled ahead of time into pages a person can read.
- Not an output folder. Briefs, answers and reports go in the reply, as an artifact, or in a format the user asks for. The vault holds memory only.

## What it replaces

| Old product | What moves into 10x Vault | What is dropped |
|---|---|---|
| AI Chief of Staff (`ai-chief-of-staff`, v2.2.0) | All vault skills and mechanics; the persona becomes the optional layer | `outputs/`, `trash/`, `data/` (renamed `raw/`), persona baked into the core |
| 10x Brain (`10x-brain`, v0.1.1) | Page format discipline, `origin`, non-text stubs, skipped sources, the checker, the index builder, undo | Bundles, multiple repos, owners and deputies, branches, pull requests, Actions, permissions, `intake`, `setup` as it was |

## How it's sold

The workshop ("Build Your Own AI Assistant / Chief of Staff") keeps selling the Chief of Staff. It is now delivered as the persona layer on 10x Vault. Session 1 sets up the vault; Session 2 adds the Chief of Staff or builds a custom persona; Session 3 runs it on real work.

Positioning to test: "Everyone can now have a memory their AI keeps for them. Add a Chief of Staff on top if you want one."
