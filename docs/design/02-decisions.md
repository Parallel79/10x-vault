# 02 — Decisions

**Decided** means Shahed made the call. **Proposed** means Claude recommended it during planning and Shahed hasn't confirmed it; check before treating it as final where it matters. Add new decisions at the bottom with a date.

---

### D1 — One product: 10x Vault · Decided · 2026-12-18
10x Vault replaces AI Chief of Staff and 10x Brain. Single user, local setup. Both old products are deprecated once 10x Vault is released.
**Why:** three overlapping products with the same verbs (`save`, `sync`, `query`, `health-check`) confuse users and collide when installed together.

### D2 — No GitHub workflow · Decided · 2026-12-18
No bundles, repos-per-subject, branches, pull requests, GitHub Actions, or permission management. Optional local Git for history and undo only; nothing is pushed.
**Why:** the vault is local and single-user; GitHub's machinery solved a multi-user access problem this product doesn't have.

### D3 — Format: OKF v0.2 + LLM wiki, layout 3.0 · Decided · 2026-12-18
Keep 10x Brain's and AI Chief of Staff's shared base (OKF, Karpathy's raw → compiled wiki) and merge their two dialects into one layout, versioned `"3.0"`. Spec: `03-vault-format-3.0.md`.

### D4 — `raw/`, not `data/` · Decided · 2026-12-18
Sources live in `raw/`. The Chief of Staff upgrade renames `data/` and rewrites every path.

### D5 — No `outputs/` folder · Decided · 2026-12-18
Markdown is written to the vault only when it is memory. Answers, briefs, reports go in the reply, as an artifact, or in a format the user names. On platforms without artifacts, the reply or a file where the user says.
Things that were in `outputs/` but are memory move into `memory/` (see `03`): meeting minutes, weekly reviews, weekly goals, follow-ups.
**Why:** a folder of generated Markdown is a poor user experience; artifacts and user-chosen formats work better.

### D6 — No `trash/` folder · Proposed · 2026-12-18
"Remove" means archive: tag `archived` and move to `memory/archive/`, still searchable. Real deletion only when the user asks, after a confirmation. `setup` recommends local Git once, for undo. Without Git, a deletion is permanent and the confirmation says so.
Shahed was leaning towards dropping `trash/`; the archive-instead approach is Claude's proposal.

### D7 — Default review mode: write and report · Decided · 2026-12-18
`review: auto` is the default in a new vault: skills write, then report what changed. `review: confirm` (show each change, wait for a yes) is available. Writes to external systems (task tools, CRM) always need approval, whatever the mode.

### D8 — Persona is optional, in the same plugin · Decided · 2026-12-18
One plugin. Persona skills ship in it but do nothing until `persona-setup` has run. The Chief of Staff is the built-in template; users can create their own.
The persona lives in a marked section of the vault's `CLAUDE.md`, plus `memory/profile/style.md` and `memory/profile/wishlist.md`, so it can be removed cleanly.

### D9 — Agents for heavy, self-contained work · Proposed · 2026-12-18
- `health-check`: a read-only diagnosis agent; the skill shows the report and acts on the user's decisions.
- `sync` (and optionally `capture`): one compiler agent works the backlog oldest first, sequentially, and returns a report; the skill asks about anything unclear.
- `minutes`: an agent reads the transcript and drafts minutes, action items and planned memory updates; the skill picks the meeting, shows the review card and writes.
Onboarding/setup, `start`, `save`, `recenter` stay skills: they need the live conversation.
**Why:** agents keep large reads (whole vault, transcripts, source backlogs) out of the main context, and a read-only agent can't break the "ask before writing" rules.

### D10 — Build from `parallel79-cos` in a new private repo · Decided · 2026-12-18
The full history of `pifpof/parallel79-cos` (all branches and tags) was pushed into a new private repo, `Parallel79/10x-vault`, which is `origin` for `repo/`. The public `pifpof/parallel79-cos` is left untouched as `upstream` and is deprecated later as planned. 10x Brain's pieces are ported in.
**Why:** keeps the history, sits next to 10x Brain and 10x Wiki in the Parallel79 org, and keeps work in progress private until release. Install command: `/plugin marketplace add Parallel79/10x-vault`. Whether to make the repo public at release is open: see `07`.

### D11 — `origin` describes how knowledge entered · Decided · 2026-12-18
Values: `source` (compiled from `raw/` or a meeting), `conversation` (from a session), `derived` (synthesized only from other memory pages; every `sources` entry must then be a `memory/` path). Which skill wrote it is already in `generated.by`.
10x Brain used skill names (`sync`, `save`, `query`); this generalizes them so new skills don't add new values. Migration maps sync → source, save → conversation, query → derived.

### D12 — One `/start` for everyone · Proposed · 2026-12-18
`start` is a core skill: it loads the hot set and gives a short neutral summary. If a persona exists, it opens in the persona's voice with the full brief (where things stand, on my radar, suggested focus). One command, two behaviours, instead of separate `start` and `brief` skills.

### D13 — `minutes` is optional core, not persona · Proposed · 2026-12-18
Turning a meeting into memory and action items is useful with or without a persona. It activates on first run (asks where meetings and to-dos live).

### D14 — Deterministic index rebuild · Proposed · 2026-12-18
Port 10x Brain's index builder as a local script. Folder `index.md` files are rebuilt from frontmatter by the script, not hand-written by the model. Logs stay model-written, because each line says what changed and why.

### D15 — Checker and index scripts: Python, stdlib only · Decided · 2026-12-18
`vault_check` and `vault_index` are Python 3 with no third-party packages. A small built-in frontmatter parser replaces PyYAML.
**Why:** works on a stock Mac with nothing to install, and keeps the port and its tests close to 10x Brain's originals.

### D16 — Public at release · Decided · 2026-12-18
`Parallel79/10x-vault` stays private during development and is made public when 1.0 is released, so `/plugin marketplace add Parallel79/10x-vault` works for anyone.
**Why:** installing from a private repo only works for people with access.
