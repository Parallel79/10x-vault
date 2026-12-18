# Upgrading AI Chief of Staff vaults older than 2.2

Older vaults reach 3.0 in steps: pre-2.0 → 2.0 → 2.2 → 3.0. Offer only the next step, say what it changes and that nothing is deleted, show a count of files affected, and run it only on a yes. The 2.2 → 3.0 step is in `upgrade-3.0.md`.

General rules for every step:
- Rename with `mv` (or `git mv` if the vault folder is its own Git repository). Never delete and recreate.
- Move history; don't summarise it away.
- Keep every frontmatter field you don't recognise, as it is.
- Change `layout` in `memory.md` last, only when every folder is done, so a half-finished run still reads as the old layout.
- Work folder by folder. After the step, check the result against the layout's rules and report what's left.

## Pre-2.0 → 2.0

Signs: no `layout` in `memory.md`, and `memory.md` lists every file rather than folders.

1. For each folder under `memory/`, create `_index.md` with one line per file: `` `memory/<folder>/<file>.md`: <its summary> ``, 150 characters or fewer.
2. Move each file line out of `memory.md` into its folder's `_index.md` (nothing is lost; it changes place).
3. Rewrite `memory.md` as a router: a Folders table (folder, what lives there, when to open it, its index), a "Where to look" table, and the system files.
4. If there's no `memory/_state.md`, build one (the 2.2 card shape: This week, Active projects, Open decisions, Overdue or stale, Review).

Say how much smaller the start will be.

## 2.0 → 2.2

Signs: no `layout`, `memory.md` has a Folders table, folders have `_index.md`.

1. In each folder, rename `_index.md` to `index.md` and rewrite it: no frontmatter, a heading, the folder's one-line description, then one line per file, `- [Title](./file.md): description`.
2. Add a `log.md` to each folder (no frontmatter, newest first, `## YYYY-MM-DD` headings). Move each file's history (below a `<!-- history -->` line) into it as dated lines, `- **Updated** [Title](./file.md): <entry>`. Remove the marker when nothing is left below it.
3. Add `memory/index.md`: frontmatter `okf_version: "0.2"`, a heading, one line per folder linking to its `index.md`, and the system files.
4. In every file under `memory/` (except `index.md` and `log.md`): add `type` (from the folder: projects → project, profile → profile, library → reference or source, the card and ledgers → system), rename `summary` → `description`, `updated` → `generated` (`by: "executive"` unless known, `at:` that date at 00:00 with the owner's offset), a project's `status` → `next`, and plain-string `sources` → `- resource:` entries.
5. Set `layout: "2.2"` and `okf_version: "0.2"` in `memory.md`.

Then offer the next step, 2.2 → 3.0.
