# 04 — Skills and agents

## The set

| Tier | Skill | Comes from | Change |
|---|---|---|---|
| Shared | `vault-conventions` | Brain `brain-conventions` + the "Which Format to Write" block copied across five Chief of Staff skills | New. Loaded by every other skill. Holds the 3.0 format and rules so they live in one place. Local only: no GitHub tools table, no branches. |
| Core | `setup` | CoS `onboard` Part 2 + its layout-creation step; Brain `setup` (layout only) | New. Creates the vault, asks a few one-at-a-time questions about you and what you're working on, writes profile pages and the first card, recommends local Git once. Keeps the onboarding UX rules (one question per message, why-line, example answers, resumable progress, fast first reply). |
| Core | `start` | CoS `start` | Neutral summary without a persona; full brief in the persona's voice with one (D12). Review-overdue and goals checks only with a persona. |
| Core | `capture` | CoS `capture` + Brain rules | Writes to `raw/`, adds `origin`, non-text stubs, skipped sources, contradictions surfaced. No `outputs/`. |
| Core | `sync` | CoS `sync` + Brain `sync` | Same, batch. Uses the compiler agent. |
| Core | `query` | CoS `query` + Brain `query` | Answer in the reply or as an artifact. Files into memory only when the user says so, with `origin: derived`. No `outputs/`. |
| Core | `save` | CoS `save` + Brain `save` | Writes the session back. Drops "save outputs". Can link an artifact via a URL source. Commits once if Git is on; never pushes. |
| Core | `health-check` | CoS `health-check` + Brain `health-check` + checker | Runs `vault_check` and `vault_index` via the diagnosis agent. Offers upgrades (2.x → 3.0) and the Brain import. Archive instead of trash. |
| Optional | `minutes` | CoS `minutes` | Minutes go to `memory/meetings/`; follow-ups fallback to `memory/reference/follow-ups.md`. Uses the minutes agent (D13). |
| Optional | `git-setup` | CoS `git-vault-setup` | Local history only. Remove the GitHub remote and push steps. Sets `git: on` in the router. |
| Optional | `undo` | Brain undo procedure | New. Only when Git is on: restore the pages a change touched from the parent commit, delete pages it added, leave `raw/` alone, refuse if a later commit touched the same pages. |
| Persona | `persona-setup` | CoS `onboard` Part 1 | New. Name, help areas, doer / thinking partner, tone rule, pushback. Chief of Staff is the built-in template; "make my own" asks for a role and builds the section from it. Writes the marked `CLAUDE.md` section, `style.md`, `wishlist.md`, sets `persona:` in the router. Also: replace or remove a persona. |
| Persona | `review` | CoS `review` | Weekly review shown as an artifact or reply. A short record (intentions, #1 priority, patterns) saved to `memory/reviews/`. |
| Persona | `recenter` | CoS `recenter` | Unchanged in purpose. Reads the persona section and `style.md`. |

Retired: CoS `onboard` (split into `setup` and `persona-setup`), CoS `git-vault-setup` (becomes `git-setup`), Brain `intake` and Brain `setup`.

### Persona skills when no persona exists

Plugins can't hide skills, so each persona skill's description says it applies only when a persona has been set up, and its first step checks `persona:` in `memory.md`. If it's `none`, the skill says in one line that this needs a persona and offers `persona-setup`.

### Language across skills

Replace "executive" with "you" / "the owner" everywhere. Skills still read `generated.by: "executive"` in old pages.

## Agents

Agents live in `agents/<name>.md` at the plugin root. Each skill stays the user-facing front door.

| Agent | Called by | Tools | Returns |
|---|---|---|---|
| `vault-doctor` | `health-check` | Read, Bash (to run `vault_check`), Glob/Grep. No Write/Edit at first. | Findings: fixed-safe list (to apply in the skill), needs-your-call list, sizes. |
| `source-compiler` | `sync` (optionally `capture`) | Read, Write, Edit, Bash | What it compiled, what changed, contradictions, sources it couldn't process. Sequential, oldest first; never parallel (shared files). |
| `minutes-writer` | `minutes` | Read + the meeting connector's read tools; Write/Edit/Bash disallowed | Draft minutes, action items (mine / waiting on / FYI with confidence), planned memory updates, preserved speaker labels. |

What the skill must pass to each agent, because agents start cold: vault root, layout, review mode, relevant config (aliases, working language, never-record rules, meeting date), and the list of files to touch or read.

Check before relying on it: whether plugin agents can preload a skill (`skills:` in the agent frontmatter) so they get `vault-conventions` directly, and which restrictions apply to plugin-shipped agents (hooks, MCP servers).
