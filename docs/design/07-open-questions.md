# 07 — Open questions

Resolve each with Shahed, then record the answer in `02-decisions.md` and remove it here.

1. **Public at release?** The repo is `Parallel79/10x-vault`, private (D10). `/plugin marketplace add` from a private repo only works for people with access. Make it public at release, or keep it private and distribute another way? Needed before Phase 7.

2. **Checker language.** `brain_check.py` is Python and needs PyYAML, which a Mac doesn't have by default. Options:
   - Python, stdlib only, with a small frontmatter parser (keeps the port and tests close to the original). *Recommended.*
   - Node (the installer is already Node).
   Needed in Phase 1.

3. **`origin` values.** D11 proposes `source | conversation | derived`. Confirm, or keep Brain's skill names. Needed in Phase 1.

4. **`trash/` replacement.** D6 proposes archive-in-place with `memory/archive/`, delete on request only. Confirm. Needed in Phase 1.

5. **Where weekly goals live.** Proposed `memory/goals/` (one page per week). Alternative: a single `memory/profile/goals.md` kept current, with history in the log. Needed in Phase 3.

6. **Persona skill names.** `persona-setup` is functional but dry. Options: `persona`, `assistant`, `hire`. The workshop language ("build your own assistant") may suggest one.

7. **`type` values.** Free text with a recommended list (current spec), or a fixed list the checker enforces? Brain allowed free text; Chief of Staff had a fixed list.

8. **Platform claims.** The current README says the skills run in Gemini CLI, Codex, Antigravity, Copilot. Keep those claims for 1.0 (agents and artifacts behave differently there), or say "built for Claude, portable elsewhere"?

9. **One marketplace or several.** Should the `parallel79` marketplace list the deprecated plugins during the transition, or only 10x Vault?

10. **Description length.** Chief of Staff capped index lines at 150 characters; Brain capped descriptions at 200. The spec uses 200 for descriptions with no separate index-line cap. Confirm.
