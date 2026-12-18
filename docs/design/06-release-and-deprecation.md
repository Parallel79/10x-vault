# 06 — Release and deprecation

## Repo

- The code lives in `Parallel79/10x-vault` (private), seeded with the full history of `pifpof/parallel79-cos` (D10). `pifpof/parallel79-cos` stays as the deprecated public repo for AI Chief of Staff.
- Port from `Parallel79/10x-brain`: `brain_check.py` → `vault_check`, `brain_index.py` → `vault_index`, their tests, the undo procedure, the page rules.
- Remove what 3.0 drops: `schema/outputs/`, `schema/trash/`, `schema/data/` (→ `schema/raw/`), GitHub push logic in Git setup.

## Packaging

| Item | Change |
|---|---|
| `.claude-plugin/plugin.json` | `name: "10x-vault"`, version `1.0.0`, new description and keywords. No `skills` field (auto-discovered). |
| `.claude-plugin/marketplace.json` | Marketplace `parallel79`, plugin `10x-vault`. Keep the version in step with `plugin.json`. Decide whether this marketplace also lists the deprecated plugins during the transition. |
| `agents/` | New folder with the three agents. |
| `package.json`, `bin/install.js` | New package name (check npm availability first) and output names. Installer copies `agents/` where the platform supports them. |
| `install.sh` | Builds `dist/10x-vault.zip` and one `.skill` per skill. |
| `schema/` | The 3.0 vault template. Skills that create files carry copies in `references/`; keep them identical (or have `setup` read one shared template). |
| `docs/index.html` | Rewritten for 10x Vault. |
| `README.md` | User guide, rewritten around the vault, with the persona as an optional section. |
| `HowTo.md` | Maintainer guide, rewritten. |
| `CLAUDE.md` (repo) | Developer reference, rewritten from `docs/` in this workspace. Copy this workspace's `docs/` into `repo/docs/design/`. |

Install commands after release:

```
/plugin marketplace add Parallel79/10x-vault
/plugin install 10x-vault@parallel79
```

## Release checklist

- [ ] `vault_check` passes on a fresh vault from `setup`.
- [ ] Both migrations pass on copies of real vaults (a 2.2 Chief of Staff vault; the Parallel79 Brain clone).
- [ ] Persona added, replaced and removed on a test vault leaves a clean `CLAUDE.md`.
- [ ] Grep `skills/`, `agents/`, `schema/` for client names, IDs and personal paths. None.
- [ ] Versions match in `plugin.json`, `marketplace.json`, `package.json`.
- [ ] Tag `v1.0.0`, GitHub release with notes.

## Deprecating the old two

Only after 10x Vault 1.0 is released and installable.

**AI Chief of Staff** — final release `2.3.0`:
- `plugin.json` description starts "Deprecated: replaced by 10x Vault."
- README top: what replaced it, the install commands, and "your vault keeps working; run `/health-check` in 10x Vault to upgrade it."
- No further changes.

**10x Brain** — final release `0.2.0`:
- Same pattern. README explains: clone your bundle locally, install 10x Vault, run `/health-check` to import it.
- Archive the GitHub repo after Shahed's own Brain is migrated.

**Workshop** — update session materials: Session 1 sets up 10x Vault, Session 2 adds the Chief of Staff persona or builds a custom one.

Uninstall both old plugins from Shahed's own setup once migrated, so their skills stop colliding with 10x Vault's.
