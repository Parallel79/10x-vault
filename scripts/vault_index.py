"""Rebuild the folder indexes of a 10x Vault (layout 3.0) from page frontmatter.

    python3 vault_index.py [--vault PATH] [--check] [--json]

Writes memory/index.md and every memory/**/index.md, and creates a missing
log.md (heading only). Never touches pages, logs that exist, or raw/.
--check changes nothing and exits 1 if any index is out of date.

Exit code: 0 done (or up to date), 1 out of date (--check), 2 could not run.
Python 3.9+, standard library only.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from vault_lib import (OKF_VERSION, FrontmatterError, folder_descriptions,  # noqa: E402
                       folder_title, is_page, is_text, link_target, list_files,
                       memory_folders, plain, read_page, router)

NEEDS_FIXING = "(this page needs fixing)"


def _pages_in(files, folder):
    prefix = folder + "/"
    return sorted(p for p in files if is_page(p) and p.startswith(prefix)
                  and "/" not in p[len(prefix):])


def _page_line(root, path, folder):
    rel = path[len(folder) + 1:]
    try:
        meta = read_page(root, path)[0]
    except FrontmatterError:
        meta = {}
    title, description = meta.get("title"), meta.get("description")
    if is_text(title) and is_text(description):
        return (str(title).casefold(), rel), f"- [{plain(title)}](./{link_target(rel)}): {plain(description)}"
    return (rel.casefold(), rel), f"- [{plain(rel)}](./{link_target(rel)}): {NEEDS_FIXING}"


def _is_system(root, path):
    try:
        return read_page(root, path)[0].get("type") == "system"
    except FrontmatterError:
        return False


def _subfolders(folders, folder):
    """Direct subfolders, alphabetical, with archive last."""
    prefix = folder + "/"
    subs = [f for f in folders if f.startswith(prefix) and "/" not in f[len(prefix):]]
    return sorted(subs, key=lambda f: (f.endswith("/archive"), f))


def _folder_line(sub, parent, descriptions):
    rel = sub[len(parent) + 1:] + "/index.md"
    desc = descriptions.get(sub, "")
    line = f"- [{plain(folder_title(sub))}](./{link_target(rel)})"
    return line + (f": {plain(desc)}" if desc else "")


def build_folder_index(root, folder, files, folders, descriptions):
    lines = [f"# {plain(folder_title(folder))}", ""]
    pages = sorted(_page_line(root, p, folder) for p in _pages_in(files, folder))
    lines += [line for _, line in pages]
    subs = _subfolders(folders, folder)
    if subs:
        if pages:
            lines.append("")
        lines += ["## Folders", ""]
        lines += [_folder_line(s, folder, descriptions) for s in subs]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def build_root_index(root, files, folders, descriptions):
    lines = ["---", f'okf_version: "{OKF_VERSION}"', "---", "", "# Memory", "",
             "The map of this vault, with when to open each folder, is "
             "[memory.md](../memory.md).", ""]
    subs = _subfolders(folders, "memory")
    lines += [_folder_line(s, "memory", descriptions) for s in subs]
    root_pages = _pages_in(files, "memory")
    system = sorted(_page_line(root, p, "memory") for p in root_pages if _is_system(root, p))
    other = sorted(_page_line(root, p, "memory") for p in root_pages if not _is_system(root, p))
    for heading, group in (("Pages", other), ("System files", system)):
        if group:
            lines += ["", f"## {heading}", ""] + [line for _, line in group]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


LOG_GUIDE = ("<!-- Newest first. One \"## YYYY-MM-DD\" heading per day. One line per change: "
             "- **Updated** [Page](./page.md): what changed (/skill). "
             "Verbs: Created, Updated, Decided, Archived, Moved, Deleted. -->")


def log_stub(folder):
    return f"# Log: {plain(folder_title(folder))}\n\n{LOG_GUIDE}\n"


def expected(root):
    """{path: text} for every index the vault should have."""
    root = Path(root)
    files = list_files(root)
    folders = memory_folders(root)
    descriptions = folder_descriptions(root)
    out = {}
    for folder in folders:
        if folder == "memory":
            out["memory/index.md"] = build_root_index(root, files, folders, descriptions)
        else:
            out[f"{folder}/index.md"] = build_folder_index(root, folder, files, folders,
                                                           descriptions)
    return out


def stale(root):
    """Index paths whose content differs from what would be built."""
    root = Path(root)
    out = []
    for path, text in expected(root).items():
        target = root / path
        try:
            current = target.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        except OSError:
            current = None
        if current != text:
            out.append(path)
    return out


def rebuild(root):
    """Write every out-of-date index and missing log. Returns the paths written."""
    root = Path(root)
    written = []
    for path in stale(root):
        (root / path).write_text(expected(root)[path], encoding="utf-8")
        written.append(path)
    for folder in memory_folders(root):
        log = root / folder / "log.md"
        if not log.exists():
            log.write_text(log_stub(folder), encoding="utf-8")
            written.append(f"{folder}/log.md")
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description="Rebuild a vault's folder indexes.")
    parser.add_argument("--vault", default=".", help="the vault folder (default: here)")
    parser.add_argument("--check", action="store_true", help="report only; change nothing")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = Path(args.vault)
    if not (root / "memory").is_dir():
        print(f"vault_index could not run: no memory/ folder in {root}", file=sys.stderr)
        return 2
    meta, _, problem = router(root)
    if meta and str(meta.get("layout", "")) not in ("3.0",):
        print(f"vault_index could not run: this vault is layout {meta.get('layout') or 'unknown'}, "
              "not 3.0. Upgrade it first.", file=sys.stderr)
        return 2
    if args.check:
        paths = stale(root)
        if args.json:
            print(json.dumps({"ok": not paths, "stale": paths}, indent=2))
        else:
            print("\n".join(f"out of date: {p}" for p in paths) or "All indexes are up to date.")
        return 1 if paths else 0
    written = rebuild(root)
    if args.json:
        print(json.dumps({"ok": True, "written": written}, indent=2))
    else:
        print("\n".join(f"wrote {p}" for p in written) or "All indexes are up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
