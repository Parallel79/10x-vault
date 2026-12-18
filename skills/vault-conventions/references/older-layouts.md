# Working in older vaults

`layout` in the frontmatter of `memory.md` says which format a vault uses. Until `health-check` upgrades it, read it as it is and write in its own format. Never convert pages on the side: a half-converted vault is harder to fix than an old one.

The checker and the index script only work on layout 3.0. In an older vault, don't run them; keep the folder indexes up to date by hand, as that layout expects.

## AI Chief of Staff, layout 2.2 (`layout: "2.2"`)

- Sources are in `data/`, not `raw/`. Generated files are in `outputs/` (minutes in `outputs/meetings/`, reviews in `outputs/reviews/`, weekly goals in `outputs/goals/`). Removed files are in `trash/`.
- Pages have `type`, `title`, `description`, `tags`, `generated` (`by`, `at`), `aliases`, `sources` (`- resource:` entries), and `next` on projects. No `origin`.
- `generated.by` may be `"executive"` (a hand edit).
- Profile pages may cite `session:onboard-YYYY-MM-DD`.
- Each folder has `index.md` (a heading, a one-line description, then `- [Title](./file.md): description`, 150 characters or fewer) and `log.md` (same as 3.0). Add or refresh the index line for every page you write.
- The router `memory.md` has no `review`, `persona` or `git` settings. Treat it as `review: auto`, `persona` set if `CLAUDE.md` has a "Who You Are" section, `git` on only if the vault folder is a Git repository.
- Meeting settings use `review: always | external-only | never`. Treat `never` as `external-only`: anything sent to another app still waits for a yes.

Some pages in a 2.2 vault may still be in an older shape: `summary` instead of `description`, `updated` instead of `generated.at`, free-text `status` instead of `next`, plain-string `sources`, history below a `<!-- history -->` line. Read them as the same thing.

## AI Chief of Staff, before 2.2 (no `layout`)

- `layout` missing and `memory.md` has a folders table: layout 2.0. Folder indexes are called `_index.md`.
- `memory.md` lists files rather than folders: older than 2.0.
- Read what's there, write in the same shape, and suggest `health-check` once.

## 10x Brain bundle

A folder with `raw/`, `memory/` and a Brain-style `memory/index.md` (one line per page across the whole bundle) or a `.github/brain/` folder.

- `origin` is `sync`, `save` or `query`. `sources` are plain strings. `generated.at` is a date.
- `memory/index.md` and `memory/log.md` were written by a bot. Don't edit them.
- Suggest `health-check`, which offers to import the bundle as a 3.0 vault.

## Telling the owner

Say once, in one line, that the vault uses an older format and `health-check` can bring it up to date. Don't repeat it in the same session, and don't block their request on it.
