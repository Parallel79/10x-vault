---
name: git-setup
description: "Optional: keep a local history of the vault with Git, so changes can be looked back on and undone. Use whenever someone says '/git-setup', 'keep a history of my vault', 'version my vault', 'I want to be able to undo changes', 'use Git', 'turn on history', or asks how to get back something that was changed or deleted. Explains the choice in plain words, turns the vault folder into a local Git repository with a sensible ignore list and a first version, and switches history on so every save makes one version. Everything stays on this computer: nothing is ever uploaded or pushed. Can be run any time after setup."
allowed-tools: [Read, Write, Edit, Bash]
---

# Git setup

## What this skill does

Turns the owner's vault into a local Git repository. From then on, every skill that writes to the vault ends with one commit: a dated version of what the vault knew and when. That's what makes `/undo-change` possible, and it lets the checker confirm that nothing in `raw/` was ever changed.

It's optional. Nothing else in the vault depends on it. Without it, a deletion is permanent.

It's **local only**. This skill never adds a remote, never uploads, never pushes. The vault holds the owner's private business; keeping its history on their own computer keeps it that way.

## Tone

Plain words. The owner may never have used Git. Explain each step in one line before doing it, and stop whenever they want to.

---

## Step 0 — Load the rules

Load the `vault-conventions` skill with the Skill tool if it isn't loaded. Read `memory.md`. If `layout` isn't `"3.0"`, say that `/health-check` should upgrade the vault first, and stop. If `git` is already `on`, check the repository exists (Step 2, check 3) and say history is already on.

---

## Step 1 — Explain the choice

In three or four sentences:

- **Without history (what you have now):** simple, nothing to learn. If something gets overwritten or deleted, it's gone.
- **With history:** every change is kept as a version, so `/undo-change` can put things back. It's kept in a hidden folder on this computer.
- **It works wherever the vault is,** including iCloud Drive, OneDrive, Dropbox or Google Drive. In a synced folder the history is kept in a folder outside it, so the sync service never touches it. Your files stay where they are.
- **Nothing leaves this computer.** No upload, no account.

Ask whether to go ahead. If not, stop; nothing changes.

---

## Step 2 — Check the ground

Run these quietly. Only a missing Git stops the skill; everything else adjusts the setup.

1. **Git is installed:** `git --version`. If not, on a Mac suggest `xcode-select --install`, and stop until it's done.
2. **Is the vault in a synced folder?** Yes if its real path (`pwd -P` inside the vault) contains `Mobile Documents` (iCloud Drive), `Library/CloudStorage`, `OneDrive`, `Dropbox` or `Google Drive`. Check the path, not the folder's name. If yes, Step 3 keeps the history outside it. Never move the vault.
3. **Is it already a repository?** Look for `.git` at the vault root. It can be a folder, or a one-line file (`gitdir: …`) pointing to history kept elsewhere, such as `~/.vault-git/`. Then run `git -C "<vault>" rev-parse --show-toplevel`:
   - It prints the vault path: a repository already exists. Skip to Step 3's last item (first version), then Step 4.
   - It prints a parent folder: the vault sits inside another repository. The vault gets its own; say so in one line, and suggest adding the vault's path to the parent's `.gitignore` so the two histories stay apart. Continue on a yes.
   - It fails: not a repository. Continue.
4. **An existing remote.** If the repository already has one (`git -C "<vault>" remote -v`), say in plain words: 10xVault never uploads or pushes, so that copy won't be kept up to date by any skill. Offer to remove the link with `git -C "<vault>" remote remove <name>`. Do it only on a yes. Never push.
5. **Repositories inside the vault:** `find "<vault>" -mindepth 2 -name .git -prune` lists folders that already have their own history. Add each one's path to `.gitignore`.
6. **Big or private files:** list anything over 50 MB, and any file whose name suggests passwords or keys (`.env`, `*.key`, `*credentials*`, `*secret*`). Propose adding them to `.gitignore`. History keeps every version forever, so leave them out before the first version, not after.

---

## Step 3 — Create the history

1. Write `.gitignore` at the vault root from the template below, plus anything agreed in Step 2. Keep any lines already in an existing `.gitignore`.

   `${CLAUDE_PLUGIN_ROOT}/skills/git-setup/references/gitignore-template`

2. Create the repository:
   - **Ordinary folder:** `git -C "<vault>" init -b main`.
   - **Synced folder:** `git init -b main --separate-git-dir "$HOME/.vault-git/<vault-folder-name>.git" "<vault>"`. The history lives in that folder; the vault holds only a one-line `.git` file pointing to it. Tell the owner where the history is, in one line. If that folder name is taken, add a number.
3. **A name for the versions.** If `git -C "<vault>" config user.email` prints nothing, set one for this vault only: `git -C "<vault>" config user.name "10xVault"` and `git -C "<vault>" config user.email "vault@localhost"`. It never leaves the computer.
4. **Switch history on.** Set `git: on` in the frontmatter of `memory.md`, then rebuild the indexes and run the checker on `memory.md`:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_index.py" --vault "<vault>"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vault_check.py" --vault "<vault>" --paths memory.md
```

5. **First version:** `git -C "<vault>" add -A` and `git -C "<vault>" commit -m "git-setup: first version"`.

---

## Step 4 — Confirm

Two lines: history is on and kept on this computer (say where if it's outside the vault), and from now on every change is a version that `/undo-change` can put back.

---

## Turning it off

Only when the owner asks. Say first that the history will be lost. Set `git: off` in `memory.md`, then delete `.git` at the vault root and, if it was a pointer file, the history folder it points to. Every file in the vault stays in place.

---

## Reminders

- Optional and local. Never add a remote, upload or push.
- Plain words, one step at a time. The owner can stop anywhere.
- In a synced folder, history lives outside it. Never move the vault.
- Secrets and huge files go in `.gitignore` before the first version.
- `git: on` in `memory.md` is what tells every other skill to commit once after writing.
