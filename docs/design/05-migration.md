# 05 — Migration

Both migrations run through `health-check`, which offers them, explains what changes, shows a count of files affected, and runs only on a yes. Rules for every migration:

- Rename with `mv` (or `git mv` if the vault is a Git repo). Never delete and recreate.
- Keep every unknown frontmatter field as it is.
- Leave anything that doesn't fit the new layout in place and report it. The user decides.
- Set `layout: "3.0"` in `memory.md` last, so a half-finished run still reads as the old layout.
- Run `vault_check` on the result and report what's left.
- Test every migration on a copy in `test-vaults/` first.

## A. AI Chief of Staff 2.2 → 3.0

Older Chief of Staff vaults (pre-2.0, 2.0) first take the existing upgrade steps to 2.2, then this one.

1. **`data/` → `raw/`.** Move the folder. Rewrite every `sources` entry `data/…` → `raw/…` in every page, and every path in `memory/sync-ledger.md`.
2. **Minutes.** Move `outputs/meetings/*` → `memory/meetings/`. Add `type: meeting`, `origin: source`, and keep `source_id`. Rewrite `sources` entries `outputs/meetings/…` → `memory/meetings/…` everywhere, and the paths in `memory/meetings-ledger.md`.
3. **Reviews.** Move `outputs/reviews/*` → `memory/reviews/` with `type: review`, `origin: derived` or `conversation`. (Trim later if wanted; don't rewrite content in the migration.)
4. **Goals.** Move `outputs/goals/*` → `memory/goals/` with `type: goals`.
5. **Follow-ups.** Move `outputs/follow-ups.md` → `memory/reference/follow-ups.md`, `type: system`.
6. **`origin` on every page.** Infer: any `raw/` or `memory/meetings/` source → `source`; only `session:` sources → `conversation`; only `memory/` sources → `derived`. Ask about any page that can't be inferred.
7. **Persona carry-over.** Move the vault `CLAUDE.md` sections Who You Are, Tone and Staying in Character between the persona markers. Set `persona: chief-of-staff`. `style.md` and `wishlist.md` stay in `memory/profile/`. Replace the rest of `CLAUDE.md` with the 3.0 vault rules, keeping any section the user added themselves.
8. **Router.** Add `review: auto` (or `confirm` if the user prefers), `persona`, `git` (`on` if the vault root is a Git repo). Update the Folders table for new folders.
9. **Indexes and logs.** Create `index.md` and `log.md` for each new folder; run `vault_index`. One `Moved` log line per moved file.
10. **Leftovers.** Report what's still in `outputs/` and `trash/` (anything not moved above). Offer to move pages that are clearly memory into `memory/`, to archive them, or to leave the folders as they are.
11. **Card.** Rebuild `memory/_state.md` in the 3.0 shape.
12. Set `layout: "3.0"`.

## B. 10x Brain bundle → 3.0

The bundle is a GitHub repo. The user clones it to a local folder first (Shahed's Parallel79 Brain: one repo, already at `~/p79-brain`).

1. **`raw/`** stays `raw/`. Stubs for non-text sources are already in the right shape.
2. **Pages.** For every page under `memory/`:
   - `sources`: plain strings → `- resource:` entries.
   - `origin`: `sync` → `source`, `save` → `conversation`, `query` → `derived`.
   - `generated.at`: date → ISO 8601 at local midnight with the local offset. `generated.by` stays.
   - `type`: keep. Free text is allowed; the checker warns on unknown values.
3. **Folders.** Brain allowed any subfolders. Keep them as they are. Add `index.md` and `log.md` to each, and a row in the router.
4. **Index.** Brain's single generated `memory/index.md` becomes the bundle map (folder list, `okf_version`). Run `vault_index` for folder indexes.
5. **Log.** Split Brain's single `memory/log.md` into per-folder logs by the path each line links to. Lines that link to several folders go into each. Keep dates.
6. **Front page → router.** Brain's `memory.md` (title, owner, review mode, review cadence) becomes the 3.0 router. Map Brain `review: required` → `confirm`, `none` → `auto`. Drop owner, deputy and cadence (or keep cadence as a note for `health-check`).
7. **`CLAUDE.md`.** Replace with the 3.0 vault rules, keeping the bundle's description of what it holds as the vault description.
8. **GitHub pieces.** Remove `.github/` (checks and workflows). If the folder is a clone, keep `.git/` for local history and set `git: on`, but tell the user the remote is no longer used and offer to remove it.
9. **System files.** Create `memory/_state.md` and `memory/sync-ledger.md` (every `raw/` file that appears in a page's `sources` gets a row with the migration time). `memory/skipped-sources.md` stays.
10. Set `layout: "3.0"`. Run `vault_check`.

Several bundles into one vault: out of scope for 1.0 (single user, single vault). Note it in open questions if it comes up.
