# 07 — Open questions

Resolve each with Shahed, then record the answer in `02-decisions.md` and remove it here.

1. **`trash/` replacement.** D6 proposes archive-in-place with `memory/archive/`, delete on request only. Confirm. Needed in Phase 1.

2. **Where weekly goals live.** Proposed `memory/goals/` (one page per week). Alternative: a single `memory/profile/goals.md` kept current, with history in the log. Needed in Phase 3.

3. **Persona skill names.** `persona-setup` is functional but dry. Options: `persona`, `assistant`, `hire`. The workshop language ("build your own assistant") may suggest one.

4. **`type` values.** Free text with a recommended list (current spec), or a fixed list the checker enforces? Brain allowed free text; Chief of Staff had a fixed list.

5. **Platform claims.** The current README says the skills run in Gemini CLI, Codex, Antigravity, Copilot. Keep those claims for 1.0 (agents and artifacts behave differently there), or say "built for Claude, portable elsewhere"?

6. **One marketplace or several.** Should the `parallel79` marketplace list the deprecated plugins during the transition, or only 10x Vault?

7. **Description length.** Chief of Staff capped index lines at 150 characters; Brain capped descriptions at 200. The spec uses 200 for descriptions with no separate index-line cap. Confirm.
