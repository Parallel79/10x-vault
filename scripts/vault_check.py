"""Check a 10xVault (layout 3.0) against the page format and vault rules.

    python3 vault_check.py [--vault PATH] [--paths FILE ...] [--json]

Without --paths, every problem counts at its full severity. With --paths
(the files a skill just wrote), problems in those files keep their severity
and problems anywhere else are reported as warnings.

Exit code: 0 no errors, 1 errors found, 2 the check could not run.
Python 3.9+, standard library only (D15).
"""

import argparse
import datetime
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

import vault_index  # noqa: E402
from vault_lib import (LAYOUT, OKF_VERSION, OLD_FOLDERS, RESERVED,  # noqa: E402
                       FrontmatterError, is_page, is_text, list_files, memory_folders,
                       one_line, posixpath_name, read_page, read_text, router,
                       split_frontmatter)

MAX_DESCRIPTION = 200
MAX_RAW_BYTES = 25 * 1024 * 1024
MAX_CARD_BYTES = 2 * 1024
MAX_ROUTER_BYTES = 6 * 1024
TYPES = ("profile", "person", "project", "client", "decision", "source", "reference",
         "meeting", "review", "goals", "system")
ORIGINS = ("source", "conversation", "derived")
LOG_VERBS = ("Created", "Updated", "Decided", "Archived", "Moved", "Deleted")
CARD_SECTIONS = ("Active", "Open decisions", "Overdue or stale", "Recently changed")
# Plain-text source formats kept in raw/ as they are; anything else gets a .md stub (docs/03 rule 5).
TEXT_SOURCES = (".md", ".markdown", ".txt", ".vtt", ".srt", ".csv", ".tsv", ".json")
ROUTER_VALUES = {"review": ("auto", "confirm"), "git": ("off", "on")}

# Every rule the checker can report. Documented in
# skills/vault-conventions/references/page-format.md (a test keeps them in step).
RULES = ("layout", "router", "frontmatter", "type", "type-unknown", "title", "description",
         "sources", "origin", "generated", "aliases", "tags", "status", "next", "archive-tag",
         "links", "filename", "raw-size", "raw-non-text", "raw-immutable", "git",
         "index-stale", "index-missing", "log-missing", "index-shape", "log-shape", "card",
         "card-sections", "old-folder")

# Rules whose problems are warnings even in a touched file.
WARN_RULES = {"filename", "type-unknown", "next", "raw-non-text", "log-shape",
              "card-sections", "archive-tag", "git"}


class CheckError(Exception):
    """The check can't run. The message is for people."""


# ---------------------------------------------------------------- pages

def is_datetime_with_offset(value):
    if not isinstance(value, str) or "T" not in value:
        return False
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.datetime.fromisoformat(text)
    except ValueError:
        return False
    return parsed.tzinfo is not None


SESSION = re.compile(r"session:(?:[a-z0-9]+(?:-[a-z0-9]+)*-)?(\d{4}-\d{2}-\d{2})")


def is_date(text):
    try:
        datetime.date.fromisoformat(text)
        return True
    except ValueError:
        return False


def source_problem(resource, files):
    if not is_text(resource):
        return "every source needs a resource: a path, session:YYYY-MM-DD or https:// link"
    resource = resource.strip()
    if resource.startswith("session:"):
        m = SESSION.fullmatch(resource)
        return None if m and is_date(m.group(1)) else \
            f"{resource}: use session:YYYY-MM-DD or session:<label>-YYYY-MM-DD"
    if resource.startswith("https://"):
        return None
    if posixpath_name(resource) in RESERVED:
        return f"{resource}: an index or log can't be a source"
    if not resource.startswith(("raw/", "memory/")) or posixpath.normpath(resource) != resource:
        return f"{resource}: must be a path under raw/ or memory/, session:YYYY-MM-DD, or https://"
    if resource in files or any(f.startswith(resource.rstrip("/") + "/") for f in files):
        return None
    return f"{resource} does not exist"


def check_frontmatter(path, meta, files):
    kind = meta.get("type")
    system = kind == "system"
    if not is_text(kind):
        yield "type", "type is missing"
    elif str(kind).strip() not in TYPES:
        yield "type-unknown", f"type '{kind}' isn't one of the usual ones ({', '.join(TYPES)})"
    if not is_text(meta.get("title")):
        yield "title", "title is missing or isn't text"
    description = meta.get("description")
    if not is_text(description):
        yield "description", "description is missing or isn't text"
    elif len(description) > MAX_DESCRIPTION:
        yield "description", f"description is longer than {MAX_DESCRIPTION} characters"

    sources = meta.get("sources")
    resources = []
    if sources is None or sources == []:
        if not system:
            yield "sources", "sources must list at least one source"
        sources = []
    elif not isinstance(sources, list):
        yield "sources", "sources must be a list of '- resource:' entries"
        sources = []
    for entry in sources:
        if isinstance(entry, dict):
            resource = entry.get("resource")
            resources.append(resource if isinstance(resource, str) else "")
            problem = source_problem(resource, files)
        elif isinstance(entry, str):
            problem = f"{entry}: write it as '- resource: \"{entry}\"'"
        else:
            problem = "every source must be a '- resource:' entry"
        if problem:
            yield "sources", problem

    origin = meta.get("origin")
    if origin is None and system:
        pass
    elif origin not in ORIGINS:
        yield "origin", "origin must be source, conversation or derived"
    elif origin == "derived" and not all(
            isinstance(r, str) and r.startswith("memory/") for r in resources):
        yield "origin", "a derived page may only use memory/ pages as sources"

    made = meta.get("generated")
    made = made if isinstance(made, dict) else {}
    by = made.get("by")
    if not (is_text(by) and (by == "owner" or re.fullmatch(r"/[a-z0-9]+(?:-[a-z0-9]+)*", by))):
        yield "generated", "generated.by must be the skill (like /save) or owner"
    if not is_datetime_with_offset(made.get("at")):
        yield "generated", "generated.at must be a date and time with offset, " \
                           "like 2026-12-10T16:20:00-08:00"

    aliases = meta.get("aliases", [])
    if aliases is not None and (not isinstance(aliases, list)
                                or not all(is_text(a) for a in aliases)):
        yield "aliases", "aliases must be a list of text"
    tags = meta.get("tags", [])
    if tags is not None and (not isinstance(tags, list) or not all(is_text(t) for t in tags)):
        yield "tags", "tags must be a list of text"
        tags = []
    tags = [str(t).strip() for t in (tags or [])]

    if "status" in meta:
        yield "status", "status is reserved; use next for where a project stands"
    nxt = meta.get("next")
    if kind == "project" and "active" in tags and not is_text(nxt):
        yield "next", "an active project should have a next line"
    elif nxt is not None and kind != "project":
        yield "next", "next is only for projects"
    elif nxt is not None and (not isinstance(nxt, str) or "\n" in nxt.strip()):
        yield "next", "next must be one line of text"

    in_archive = path.startswith("memory/archive/")
    if in_archive and "archived" not in tags:
        yield "archive-tag", "pages in archive/ should be tagged archived"
    elif not in_archive and "archived" in tags:
        yield "archive-tag", "pages tagged archived belong in memory/archive/"


DEST = r"(<[^<>\n]*>|(?:[^\s()<>]|\([^\s()]*\))+)"
INLINE_LINK = re.compile(r"\]\(\s*" + DEST + r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)")
LINK_DEFINITION = re.compile(r"^ {0,3}\[[^\]\n]+\]:[ \t]*" + DEST, re.MULTILINE)
WIKI_LINK = re.compile(r"\[\[[^\[\]\n]+\]\]")


def without_code(body):
    lines, fence = [], None
    for line in body.split("\n"):
        mark = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if fence:
            if mark and mark.group(1).startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
            continue
        if mark:
            fence = mark.group(1)
            continue
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return re.sub(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)", "", text)


def check_links(path, body, files):
    text = without_code(body)
    for match in WIKI_LINK.finditer(text):
        yield "links", f"{match.group(0)}: use a relative markdown link"
    for match in [*INLINE_LINK.finditer(text), *LINK_DEFINITION.finditer(text)]:
        dest = match.group(1)
        dest = dest[1:-1] if dest.startswith("<") else dest
        target = unquote(re.split(r"[#?]", dest)[0])
        if not target or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", dest) or dest.startswith("//"):
            continue
        if target.startswith("/"):
            yield "links", f"{dest}: links must be relative"
            continue
        full = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        if full == ".." or full.startswith("../"):
            yield "links", f"{dest}: points outside this vault"
        elif full != "." and full not in files and not any(
                f.startswith(full + "/") for f in files):
            yield "links", f"{dest}: no such file"


NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def check_page(root, path, files):
    """Yields (rule, message)."""
    if not re.fullmatch(rf"memory/(?:{NAME}/)*_?{NAME}\.md", path):
        yield "filename", "file and folder names should be lowercase with hyphens"
    try:
        meta, body = read_page(root, path)
    except FrontmatterError as problem:
        yield "frontmatter", str(problem)
        return
    yield from check_frontmatter(path, meta, files)
    yield from check_links(path, body, files)


# ---------------------------------------------------------------- indexes, logs, card

LOG_DAY = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
LOG_LINE = re.compile(r"^- \*\*(\w+)\*\* .+$")


def check_log(root, path, files):
    try:
        text = read_text(Path(root, path))
    except FrontmatterError as e:
        yield "log-shape", f"log {e}"
        return
    if text.startswith("---"):
        yield "log-shape", "a log has no frontmatter"
    body = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    days = []
    for n, line in enumerate(body.split("\n"), 1):
        if not line.strip() or (line.startswith("# ") and not days):
            continue
        day = LOG_DAY.match(line)
        if day:
            if not is_date(day.group(1)):
                yield "log-shape", f"line {n}: {day.group(1)} isn't a real date"
            days.append(day.group(1))
            continue
        entry = LOG_LINE.match(line)
        if not days:
            yield "log-shape", f"line {n}: entries go under a ## YYYY-MM-DD heading"
        elif not entry:
            yield "log-shape", f"line {n}: use '- **Verb** [Page](./page.md): what changed (/skill)'"
        elif entry.group(1) not in LOG_VERBS:
            yield "log-shape", f"line {n}: '{entry.group(1)}' isn't a log verb " \
                               f"({', '.join(LOG_VERBS)})"
        if entry and entry.group(1) != "Deleted":
            for rule, message in check_links(path, line, files):
                yield rule, f"line {n}: {message}"
    if days != sorted(days, reverse=True):
        yield "log-shape", "dates should be newest first"


def check_card(root, files):
    path = "memory/_state.md"
    if path not in files:
        yield path, "card", "the card (memory/_state.md) is missing"
        return
    size = Path(root, path).stat().st_size
    if size > MAX_CARD_BYTES:
        yield path, "card", f"the card is {size} bytes; keep it under {MAX_CARD_BYTES}"
    try:
        meta, body = read_page(root, path)
    except FrontmatterError:
        return  # reported as a page problem
    if meta.get("type") != "system":
        yield path, "card", "the card must be type: system"
    headings = {h.strip() for h in re.findall(r"^## (.+)$", body, re.MULTILINE)}
    missing = [s for s in CARD_SECTIONS if s not in headings]
    if missing:
        yield path, "card-sections", f"the card is missing: {', '.join(missing)}"


def check_structure(root, files):
    """Yields (path, rule, message) for vault-level problems."""
    root = Path(root)
    for old in OLD_FOLDERS:
        if (root / old).is_dir():
            yield f"{old}/", "old-folder", f"{old}/ isn't part of layout 3.0; " \
                                           "health-check can move what's in it"
    for folder in memory_folders(root):
        for name in RESERVED:
            if f"{folder}/{name}" not in files:
                yield f"{folder}/{name}", f"{name[:-3]}-missing", \
                    f"every memory folder needs a {name}"
    for path in vault_index.stale(root):
        if path in files:
            yield path, "index-stale", "out of date with the pages; run vault_index"
    if "memory/index.md" in files:
        try:
            meta, _ = split_frontmatter(read_text(root / "memory/index.md"))
        except FrontmatterError as e:
            meta = None
            yield "memory/index.md", "index-shape", f"memory/index.md {e}"
        if meta is not None and set(meta) != {"okf_version"}:
            yield "memory/index.md", "index-shape", \
                "memory/index.md frontmatter holds only okf_version"
    for folder in memory_folders(root):
        path = f"{folder}/index.md"
        if folder != "memory" and path in files:
            try:
                if split_frontmatter(read_text(root / path))[0] is not None:
                    yield path, "index-shape", "a folder index has no frontmatter"
            except FrontmatterError:
                yield path, "index-shape", "a folder index has no frontmatter"
    for path in sorted(p for p in files if posixpath_name(p) == "log.md"
                       and p.startswith("memory/")):
        for rule, message in check_log(root, path, files):
            yield path, rule, message
    yield from check_card(root, files)


def check_router(root):
    """(meta, findings). Findings are (path, rule, message)."""
    found = []
    meta, body, problem = router(root)
    if problem:
        return None, [("memory.md", "router", problem)]
    size = Path(root, "memory.md").stat().st_size
    if size > MAX_ROUTER_BYTES:
        found.append(("memory.md", "router", f"memory.md is {size} bytes; "
                                             f"keep it under {MAX_ROUTER_BYTES}"))
    if str(meta.get("okf_version", "")) != OKF_VERSION:
        found.append(("memory.md", "router", f'okf_version must be "{OKF_VERSION}"'))
    for key, allowed in ROUTER_VALUES.items():
        if str(meta.get(key, "")).lower() not in allowed:
            found.append(("memory.md", "router", f"{key} must be {' or '.join(allowed)}"))
    if not is_text(meta.get("persona")):
        found.append(("memory.md", "router", "persona must be none or the persona's name"))
    for rule, message in check_links("memory.md", body, list_files(root)):
        found.append(("memory.md", rule, message))
    return meta, found


# ---------------------------------------------------------------- raw/

def git_out(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True)
    if done.returncode:
        return None
    return done.stdout.decode("utf-8", "replace")


def raw_changes(root):
    """[(path, what)] for raw/ files that were changed or removed. None if not a repo."""
    prefix = git_out(root, "rev-parse", "--show-prefix")
    if prefix is None:
        return None
    prefix = prefix.strip()
    found = {}
    history = git_out(root, "log", "--format=", "--name-status", "--no-renames",
                      "--diff-filter=MDT", "--relative", "--", "raw/") or ""
    for line in history.split("\n"):
        parts = line.split("\t")
        if len(parts) == 2:
            found.setdefault(parts[1], "deleted" if parts[0] == "D" else "changed")
    status = git_out(root, "status", "--porcelain", "--no-renames", "--", "raw/") or ""
    for line in status.split("\n"):
        if len(line) > 3 and line[:2] != "??" and ("M" in line[:2] or "D" in line[:2]
                                                     or "T" in line[:2]):
            path = line[3:]
            path = path[len(prefix):] if prefix and path.startswith(prefix) else path
            found.setdefault(path, "deleted" if "D" in line[:2] else "changed")
    return sorted(found.items())


def check_raw(root, files, git_on):
    root = Path(root)
    for path in sorted(p for p in files if p.startswith("raw/")):
        target = root / path
        if target.is_symlink() or posixpath_name(path).startswith("."):
            continue
        if target.stat().st_size > MAX_RAW_BYTES:
            yield path, "raw-size", "over 25 MB; keep a short .md stub with a link instead"
        elif not path.lower().endswith(TEXT_SOURCES):
            yield path, "raw-non-text", "keep a short .md stub here and the original elsewhere"
    if git_on:
        changes = raw_changes(root)
        if changes is None:
            yield "memory.md", "git", "git is on, but this folder isn't a Git repository"
        else:
            for path, what in changes:
                yield path, "raw-immutable", f"a source was {what}; sources never change"


# ---------------------------------------------------------------- the whole check

def _clean(path):
    path = path.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path


def finding(severity, path, rule, message):
    if rule not in RULES:
        raise CheckError(f"internal: unknown rule {rule}")
    return {"severity": severity, "file": path, "rule": rule, "message": one_line(message)}


def run_checks(root, paths=None):
    root = Path(root)
    if not root.is_dir():
        raise CheckError(f"{root} is not a folder")
    meta, router_found = check_router(root)
    if meta is not None and str(meta.get("layout", "")) != LAYOUT:
        layout = meta.get("layout") or "older than 2.2"
        return [finding("error", "memory.md", "layout",
                        f"this vault is layout {layout}, not {LAYOUT}; "
                        "health-check can upgrade it")]
    files = list_files(root)
    raw = []
    for path, rule, message in router_found:
        raw.append((path, rule, message))
    git_on = bool(meta) and str(meta.get("git", "")).lower() == "on"
    raw += list(check_raw(root, files, git_on))
    for path in sorted(filter(is_page, files)):
        for rule, message in check_page(root, path, files):
            raw.append((path, rule, message))
    raw += list(check_structure(root, files))

    touched = None if paths is None else {_clean(p) for p in paths}
    out = []
    for path, rule, message in raw:
        severe = rule not in WARN_RULES and (touched is None or path in touched)
        out.append(finding("error" if severe else "warn", path, rule, message))
    unique = {tuple(f.values()): f for f in out}
    return list(unique.values())


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a vault's pages and rules.")
    parser.add_argument("--vault", default=".", help="the vault folder (default: here)")
    parser.add_argument("--paths", nargs="+", metavar="FILE",
                        help="files just written, from the vault root")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        found = run_checks(Path(args.vault), args.paths)
    except CheckError as problem:
        print(f"vault_check could not run: {one_line(str(problem))}", file=sys.stderr)
        return 2
    failed = any(f["severity"] == "error" for f in found)
    if args.json:
        print(json.dumps({"ok": not failed, "findings": found}, indent=2))
    else:
        for f in found:
            print(f"{f['severity']}: {f['file']}: {f['message']} ({f['rule']})")
        if not found:
            print("No problems found.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
