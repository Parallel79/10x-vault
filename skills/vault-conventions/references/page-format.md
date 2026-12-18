# Page format and checker rules (layout 3.0)

## Fields

| Field | Required | Rule |
|---|---|---|
| `type` | Yes | Text. Usual values: profile, person, project, client, decision, source, reference, meeting, review, goals, system. Anything else is allowed but warned. |
| `title` | Yes | Text. Quote it if it looks like a number or a date. |
| `description` | Yes | One sentence, 200 characters or fewer. |
| `tags` | No | List of text. Common: active, archived, blocked, decision, person, project, reference, system. |
| `origin` | Yes, except `type: system` | `source`, `conversation` or `derived`. With `derived`, every source is a `memory/` path. |
| `sources` | Yes, except `type: system` | At least one `- resource:` entry: a `raw/` path, a `memory/` path, `session:YYYY-MM-DD`, `session:<label>-YYYY-MM-DD`, or an `https://` link. Paths are from the vault root, must exist, and are never an `index.md` or `log.md`. |
| `generated` | Yes | `by`: `/skill-name` or `owner`. `at`: date and time with offset, like `2026-12-10T16:20:00-08:00` (or `Z` for UTC). |
| `aliases` | No | List of text. |
| `next` | Projects | One line of text. Missing on a project tagged active: warning. On anything that isn't a project: warning. |
| `status` | Never | Error. Use `next`. |

Plain values are read as text, so `off`, `on`, `yes` and dates stay as written. Quote anything with a `:` followed by a space, or a ` #`.

## System files

All `type: system`: `generated` required; `origin` and `sources` not required. A leading `_` is allowed in their names.

| File | Written by |
|---|---|
| `memory/_state.md` | save, review, minutes, health-check |
| `memory/sync-ledger.md` | sync, capture, save |
| `memory/skipped-sources.md` | sync, capture (its `sources` list the skipped files) |
| `memory/meetings-ledger.md` | minutes |
| `memory/reference/meetings.md` | minutes |
| `memory/reference/follow-ups.md` | minutes |
| `memory/profile/setup-progress.md` | setup |
| `memory/profile/persona-progress.md` | persona-setup |

## Index files (built by `vault_index.py`)

A folder's `index.md`:

```
# Projects

- [Alpha](./alpha.md): First page's description.
- [Beta launch](./beta-launch.md): Second page's description.

## Folders

- [Clients](./clients/index.md): One page per client.
```

- Heading: the folder name, capitalised, hyphens as spaces.
- One line per page, sorted by title. A page whose frontmatter can't be read is listed as `(this page needs fixing)`.
- `## Folders` only when there are subfolders; the text after the link is the subfolder's description from the router's Folders table, if it has one. `archive` comes last.
- `memory/index.md` has frontmatter with only `okf_version: "0.2"`, a line pointing to `memory.md`, one line per top-level folder, then `## Pages` (any non-system pages directly in `memory/`) and `## System files`.

## Log files

```
# Log: Projects

## 2026-12-10
- **Updated** [Alpha](./alpha.md): beta customers confirmed (/save)
```

No frontmatter. `## YYYY-MM-DD` headings, newest first. Entries `- **Verb** [Page](./page.md): what changed (/skill)`. Verbs: Created, Updated, Decided, Archived, Moved, Deleted. Links must work, except on Deleted lines. HTML comments are ignored.

## Checker rules

`vault_check.py` reports `{severity, file, rule, message}`. Errors stop a write from being reported as done; warnings are worth mentioning.

| Rule | Severity | What it means |
|---|---|---|
| `layout` | error | The vault isn't layout 3.0. Nothing else is checked; `health-check` offers the upgrade. |
| `router` | error | `memory.md` is missing, has no frontmatter, is over 6 KB, or has a bad `okf_version`, `review`, `persona` or `git` value. |
| `frontmatter` | error | A page has no frontmatter, or it can't be read. |
| `type` | error | `type` is missing. |
| `type-unknown` | warning | `type` isn't one of the usual values. |
| `title` | error | `title` is missing or not text. |
| `description` | error | `description` is missing, not text, or over 200 characters. |
| `sources` | error | Missing, not `- resource:` entries, a path that doesn't exist, a bad session date, or an index or log. |
| `origin` | error | Not source, conversation or derived; or derived with a source outside `memory/`. |
| `generated` | error | `by` isn't a skill or `owner`; `at` isn't a date and time with offset. |
| `aliases` | error | Not a list of text. |
| `tags` | error | Not a list of text. |
| `status` | error | The page has a `status` field. |
| `next` | warning | Missing on an active project, on a non-project, or more than one line. |
| `archive-tag` | warning | A page in `archive/` without the `archived` tag, or the other way round. |
| `links` | error | A broken link, a link starting with `/`, a link leaving the vault, or a `[[wiki link]]`. Code and HTML comments are skipped. |
| `filename` | warning | A file or folder name isn't lowercase with hyphens. |
| `raw-size` | error | A file in `raw/` is over 25 MB. |
| `raw-non-text` | warning | A file in `raw/` isn't plain text (`.md`, `.txt`, `.vtt`, `.srt`, `.csv`, `.tsv`, `.json`). Keep a stub; store the original elsewhere. |
| `raw-immutable` | error | With `git: on`: a file in `raw/` was changed or removed, now or in history. |
| `git` | warning | `git: on`, but the folder isn't a Git repository. |
| `index-stale` | error | An `index.md` doesn't match what the index script would build. Run it. |
| `index-missing` | error | A folder under `memory/` has no `index.md`. |
| `log-missing` | error | A folder under `memory/` has no `log.md`. |
| `index-shape` | error | A folder index has frontmatter, or `memory/index.md` has anything but `okf_version`. |
| `log-shape` | warning | A log line or heading isn't in the log format, or dates aren't newest first. |
| `card` | error | `memory/_state.md` is missing, over 2 KB, or not `type: system`. |
| `card-sections` | warning | The card is missing a core section. |
| `old-folder` | error | `outputs/`, `trash/` or `data/` exists at the vault root. |

With `--paths`, any problem outside the listed files is reported as a warning.
