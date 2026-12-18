#!/usr/bin/env python3
"""Upgrade a vault to layout 3.0: an AI Chief of Staff 2.2 vault, or a 10x Brain bundle.

Python 3.9+, standard library only (D15). Run by the health-check skill, which
offers the upgrade, asks the owner the questions in the plan, and passes the
answers back. The script does the mechanical part; the skill does the talking.

    python3 vault_migrate.py --vault <dir> --plan [--json]
    python3 vault_migrate.py --vault <dir> --apply [--answers answers.json] [--json]

Rules (docs/05-migration.md): files are moved, never deleted; unknown
frontmatter fields are kept; anything that doesn't fit is left in place and
reported; `layout: "3.0"` is written last. Exit codes: 0 done, 1 done with
items left for the owner, 2 couldn't run.
"""

import argparse
import datetime as dt
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault_lib import FrontmatterError, LAYOUT, split_frontmatter  # noqa: E402

SCHEMA = Path(__file__).resolve().parent.parent / "schema"
SKIP_DIRS = {".git", ".github", ".obsidian", "node_modules"}
STANDARD_FOLDERS = ("profile", "projects", "library", "reference", "archive")
NEW_FOLDER_ROWS = {
    "meetings": ("Minutes of meetings, one page per meeting",
                 "A meeting, or what was agreed with someone, comes up"),
    "reviews": ("One short record per weekly review: priority, intentions, patterns",
                "A review, last week's intentions, or a pattern over time comes up"),
    "goals": ("The year's OKRs and each week's goals",
              "Goals, this week's focus, or how the year is going comes up"),
}
PERSONA_HEADINGS = ("who you are", "tone", "staying in character")
SYSTEM_HEADINGS = ("vault structure", "memory file format", "how to read the vault",
                   "available skills", "behavioral rules", "behavioural rules",
                   "on compounding", "version history (git)")
LOG_DAY = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
LINK = re.compile(r"(\]\()([^)\s]+)(\))")
OLD_PATH = re.compile(r"(?<![\w./-])/?((?:data|outputs|trash)/[^\s|)`\"'<>,]*)")
DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")
BECOMES_SYSTEM = ("memory/reference/meetings.md", "memory/profile/onboarding-progress.md",
                  "memory/profile/setup-progress.md", "memory/reference/follow-ups.md")


class MigrationError(Exception):
    """Something that stops the migration. The message is for people."""


# ------------------------------------------------------------ frontmatter out

_BARE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
_RESERVED_WORDS = {"yes", "no", "on", "off", "null", "none", "y", "n"}


def _q(value):
    """A scalar as YAML: bare if it's a simple word, else double-quoted."""
    if value is None:
        return '""'
    text = str(value)
    if _BARE.match(text) and text.lower() not in _RESERVED_WORDS:
        return text
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def dump_frontmatter(meta):
    lines = []
    for key, value in meta.items():
        if isinstance(value, dict):
            lines.append(f"{key}:")
            for k, v in value.items():
                lines.append(f"  {k}: {_q(v)}")
        elif isinstance(value, list):
            if not value:
                lines.append(f"{key}: []")
            elif all(isinstance(v, dict) for v in value):
                lines.append(f"{key}:")
                for item in value:
                    first = True
                    for k, v in item.items():
                        lines.append(f"  {'- ' if first else '  '}{k}: {_q(v)}")
                        first = False
            else:
                lines.append(f"{key}: [{', '.join(_q(v) for v in value)}]")
        elif isinstance(value, str) and "\n" in value:
            lines.append(f"{key}: |")
            lines += [f"  {line}" for line in value.rstrip("\n").split("\n")]
        else:
            lines.append(f"{key}: {_q(value)}")
    return "---\n" + "\n".join(lines) + "\n---\n"


def read_md(path):
    """(meta or None, body). A file without a readable top block gives (None, text)."""
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    try:
        meta, body = split_frontmatter(text)
    except FrontmatterError:
        return None, text
    if meta is None:
        return None, text
    return (meta if isinstance(meta, dict) else {}), body


def write_md(path, meta, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    body = body if body.startswith("\n") else "\n" + body
    path.write_text(dump_frontmatter(meta) + body, encoding="utf-8")


def set_key(meta, key, value, after=None):
    """Set a key, placing a new one after `after` (or at the end)."""
    if key in meta or after not in meta:
        meta[key] = value
        return meta
    out = {}
    for k, v in meta.items():
        out[k] = v
        if k == after:
            out[key] = value
    meta.clear()
    meta.update(out)
    return meta


def rename_key(meta, old, new):
    out = {}
    for k, v in meta.items():
        out[new if k == old else k] = v
    meta.clear()
    meta.update(out)


# ------------------------------------------------------------------- helpers

def iso_at(date_text, now):
    """`2026-12-03` -> ISO 8601 at local midnight with the local offset."""
    text = str(date_text).strip()
    try:
        parsed = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        m = DATE.search(text)
        if not m:
            return now
        parsed = dt.datetime.fromisoformat(m.group(1))
    if parsed.tzinfo is None:
        parsed = parsed.astimezone()
    return parsed.isoformat(timespec="seconds")


def first_heading(body):
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def first_sentence(text, limit=200):
    text = re.sub(r"\s+", " ", text).strip()
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    sentence = m.group(1) if m else text
    if len(sentence) > limit:
        sentence = sentence[:limit - 1].rsplit(" ", 1)[0] + "…"
    return sentence


def section_text(body, heading):
    """The first paragraph under `## heading` (case-insensitive)."""
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$\n+(.+?)(?:\n\s*\n|\n#|\Z)", body,
                  re.IGNORECASE | re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else None


def first_text_line(body):
    for line in body.splitlines():
        s = line.strip().lstrip("-*0-9. ").strip()
        if s and not s.startswith(("#", "<!--", "|", "**Date")):
            return s
    return None


def resources(meta):
    out = []
    for item in meta.get("sources") or []:
        if isinstance(item, dict) and item.get("resource"):
            out.append(str(item["resource"]))
        elif isinstance(item, str) and item.strip():
            out.append(item.strip())
    return out


def infer_origin(srcs):
    if any(s.startswith("raw/") or s.startswith("memory/meetings/") for s in srcs):
        return "source"
    if any(s.startswith("session:") for s in srcs):
        return "conversation"
    if srcs and all(s.startswith("memory/") for s in srcs):
        return "derived"
    return None


def iso_week(date_text):
    y, w, _ = dt.date.fromisoformat(date_text).isocalendar()
    return f"{y}-w{w:02d}"


def walk(root):
    """Every file under root, as posix paths, skipping tool folders."""
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name == ".DS_Store":
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), root)
            out.append(rel.replace(os.sep, "/"))
    return out


# ------------------------------------------------------------------ the vault

class Vault:
    def __init__(self, root, answers=None, now=None):
        self.root = Path(root).resolve()
        self.answers = answers or {}
        self.now = now or dt.datetime.now().astimezone().isoformat(timespec="seconds")
        self.today = self.now[:10]
        self.moves = {}          # old path -> new path (files)
        self.log_events = []     # (folder, date, line)
        self.report = {"moved": [], "converted": [], "left": [], "notes": [], "questions": []}
        self.git = self._is_git_root()
        self.applying = False

    # -- detection
    def kind(self):
        router = self.root / "memory.md"
        if (self.root / ".github" / "brain").is_dir():
            return "brain"
        if not router.exists():
            return "none"
        meta, _ = read_md(router)
        meta = meta or {}
        if meta.get("type") == "bundle":
            return "brain"
        layout = str(meta.get("layout") or "")
        if layout == LAYOUT:
            return "3.0"
        if layout == "2.2":
            return "cos-2.2"
        return "cos-older"

    def _is_git_root(self):
        if not (self.root / ".git").exists():
            return False
        try:
            top = subprocess.run(["git", "-C", str(self.root), "rev-parse", "--show-toplevel"],
                                 capture_output=True, text=True, check=True).stdout.strip()
            return Path(top).resolve() == self.root
        except (OSError, subprocess.CalledProcessError):
            return False

    def git_info(self):
        info = {"repo": self.git, "pointer_file": (self.root / ".git").is_file(),
                "remotes": [], "push_after_save": False}
        if self.git:
            out = subprocess.run(["git", "-C", str(self.root), "remote"],
                                 capture_output=True, text=True).stdout.split()
            info["remotes"] = out
        claude = self.root / "CLAUDE.md"
        if claude.exists() and re.search(r"push after save:\s*yes", claude.read_text(encoding="utf-8"), re.I):
            info["push_after_save"] = True
        return info

    # -- file operations
    def p(self, rel):
        return self.root / rel

    def move(self, old, new, note=True):
        src, dst = self.p(old), self.p(new)
        if dst.exists():
            self.report["left"].append({"path": old, "why": f"{new} already exists"})
            return False
        if self.applying:
            dst.parent.mkdir(parents=True, exist_ok=True)
            tracked = False
            if self.git:
                r = subprocess.run(["git", "-C", str(self.root), "mv", old, new],
                                   capture_output=True, text=True)
                tracked = r.returncode == 0
            if not tracked:
                shutil.move(str(src), str(dst))
        self.moves[old] = new
        if note:
            self.report["moved"].append(f"{old} -> {new}")
        return True

    def remove(self, rel):
        """Remove a tool file (never a page or a source). In a git vault the history keeps it."""
        if self.git and subprocess.run(["git", "-C", str(self.root), "rm", "-r", "-q", rel],
                                       capture_output=True).returncode == 0:
            return
        target = self.p(rel)
        shutil.rmtree(target) if target.is_dir() else target.unlink()

    def pages(self):
        """Every .md under memory/ except index.md and log.md."""
        return [f for f in walk(self.p("memory")) if f.endswith(".md")
                and posixpath.basename(f) not in ("index.md", "log.md")] if self.p("memory").exists() else []

    # -- path mapping
    def map_path(self, path):
        """Map an old vault-root path to its new place, or return it unchanged."""
        clean = path.lstrip("/")
        anchor = ""
        if "#" in clean:
            clean, anchor = clean.split("#", 1)
            anchor = "#" + anchor
        if clean in self.moves:
            return self.moves[clean] + anchor
        for old, new in sorted(self.moves.items(), key=lambda kv: -len(kv[0])):
            if old.endswith("/") and clean.startswith(old):
                return new + clean[len(old):] + anchor
        return path

    def remap_links(self, text, old_file, new_file):
        """Rewrite relative Markdown links for a file that may itself have moved."""
        old_dir, new_dir = posixpath.dirname(old_file), posixpath.dirname(new_file)
        out, fence = [], False
        for line in text.split("\n"):
            if line.lstrip().startswith("```"):
                fence = not fence
            if fence or "](" not in line:
                out.append(line)
                continue

            def fix(m):
                target = m.group(2)
                if re.match(r"^[a-z]+:", target) or target.startswith(("#", "/")):
                    return m.group(0)
                path, _, anchor = target.partition("#")
                resolved = posixpath.normpath(posixpath.join(old_dir, path))
                if resolved.startswith(".."):
                    return m.group(0)
                mapped = self.map_path(resolved)
                rel = posixpath.relpath(mapped, new_dir or ".")
                if rel == target.split("#")[0] and mapped == resolved:
                    return m.group(0)
                return m.group(1) + rel + ("#" + anchor if anchor else "") + m.group(3)
            out.append(LINK.sub(fix, line))
        return "\n".join(out)

    def remap_plain(self, text):
        return OLD_PATH.sub(lambda m: self.map_path(m.group(1)), text)

    # -- logs
    def log(self, folder, date, line):
        self.log_events.append((folder, date, line))

    def write_logs(self):
        by_folder = {}
        for folder, date, line in self.log_events:
            by_folder.setdefault(folder, []).append((date, line))
        for folder, events in by_folder.items():
            path = self.p(f"{folder}/log.md")
            header, days = ["# Log"], {}
            if path.exists():
                header, days = [], {}
                current = None
                for line in path.read_text(encoding="utf-8").split("\n"):
                    m = LOG_DAY.match(line)
                    if m:
                        current = m.group(1)
                        days.setdefault(current, [])
                    elif current is None:
                        header.append(line)
                    elif line.strip():
                        days[current].append(line)
                while header and not header[-1].strip():
                    header.pop()
            for date, line in events:
                if line not in days.setdefault(date, []):
                    days[date].append(line)
            text = "\n".join(header) + "\n"
            for date in sorted(days, reverse=True):
                text += f"\n## {date}\n" + "\n".join(days[date]) + "\n"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def moved_line(self, new, title, old):
        folder = posixpath.dirname(new)
        name = posixpath.basename(new)
        self.log(folder, self.today, f"- **Moved** [{title}](./{name}): from {old} in the upgrade to 3.0 (/health-check)")

    # -- router and CLAUDE.md
    def router_rows(self):
        """Folder rows to add: new standard-ish folders and any other folder under memory/."""
        rows = []
        known = set(STANDARD_FOLDERS)
        for child in sorted(self.p("memory").iterdir()):
            if not child.is_dir() or child.name.startswith(".") or child.name in known:
                continue
            what, when = NEW_FOLDER_ROWS.get(
                child.name, (f"Pages about {child.name.replace('-', ' ')}",
                             f"{child.name.replace('-', ' ').capitalize()} comes up"))
            rows.append(f"| `memory/{child.name}/` | {what} | {when} |")
        return rows

    def write_router(self, review, persona, git_on, extra_system=()):
        text = (SCHEMA / "memory.md").read_text(encoding="utf-8")
        text = text.replace('layout: "3.0"', 'layout: "migrating"')
        text = re.sub(r"^review: .*$", f"review: {review}", text, flags=re.M)
        text = re.sub(r"^persona: .*$", f"persona: {persona}", text, flags=re.M)
        text = re.sub(r"^git: .*$", f"git: {'on' if git_on else 'off'}", text, flags=re.M)
        rows = self.router_rows()
        if rows:
            anchor = "| `memory/archive/` |"
            i = text.index(anchor)
            text = text[:i] + "\n".join(rows) + "\n" + text[i:]
        system = []
        for rel, what in (("memory/meetings-ledger.md", "every meeting processed"),
                          ("memory/reference/meetings.md", "meeting settings"),
                          ("memory/reference/follow-ups.md", "action items from meetings")):
            if self.p(rel).exists():
                system.append(f"- `{rel}`: {what}")
        system += list(extra_system)
        if system:
            text = text.replace("\n\n## Rules\n", "\n" + "\n".join(system) + "\n\n## Rules\n", 1)
        self.p("memory.md").write_text(text, encoding="utf-8")

    def set_layout(self):
        path = self.p("memory.md")
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace('layout: "migrating"', f'layout: "{LAYOUT}"'), encoding="utf-8")

    # -- standard folders and system files
    def ensure_standard(self):
        for name in STANDARD_FOLDERS:
            folder = self.p(f"memory/{name}")
            folder.mkdir(parents=True, exist_ok=True)
        if not self.p("memory/_state.md").exists():
            card = (SCHEMA / "memory" / "_state.md").read_text(encoding="utf-8")
            card = re.sub(r'at: ".*?"', f'at: "{self.now}"', card, count=1)
            card = card.replace('by: "/setup"', 'by: "/health-check"')
            self.p("memory/_state.md").write_text(card, encoding="utf-8")
        if not self.p("raw").exists():
            self.p("raw").mkdir()
            (self.p("raw") / ".gitkeep").write_text("", encoding="utf-8")

    def run_index(self):
        import vault_index
        return vault_index.rebuild(self.root)

    # -------------------------------------------------------- shared: pages
    def fix_page(self, rel, meta, body, default_by="owner"):
        """Old fields, sources shape, generated shape. Returns (meta, body, history)."""
        changed = []
        if "summary" in meta and "description" not in meta:
            rename_key(meta, "summary", "description")
            changed.append("summary->description")
        if "updated" in meta and "generated" not in meta:
            meta["generated"] = {"by": default_by, "at": iso_at(meta.pop("updated"), self.now)}
            changed.append("updated->generated")
        elif "updated" in meta:
            meta.pop("updated")
        if "written_by" in meta:
            by = str(meta.pop("written_by"))
            if isinstance(meta.get("generated"), dict):
                meta["generated"]["by"] = by
        if meta.get("type") == "system" and not isinstance(meta.get("generated"), dict):
            meta["generated"] = {"by": "/health-check", "at": self.now}
            changed.append("generated added")
        if isinstance(meta.get("description"), str):
            meta["description"] = re.sub(r"(?<![\w/])/data\b", "raw/", meta["description"])
        gen = meta.get("generated")
        if isinstance(gen, dict):
            by = str(gen.get("by") or default_by)
            if by == "executive":
                by = "owner"
            elif not by.startswith("/") and by != "owner":
                by = "/" + by if re.fullmatch(r"[a-z][a-z0-9-]*", by) else "owner"
            gen["by"] = by
            gen["at"] = iso_at(gen.get("at") or self.today, self.now)
        if "status" in meta:
            value = meta.pop("status")
            if meta.get("type") == "project" and "next" not in meta:
                meta["next"] = value
                changed.append("status->next")
            else:
                meta["old_status"] = value
                changed.append("status->old_status")
        srcs = meta.get("sources")
        if isinstance(srcs, list) and any(isinstance(s, str) for s in srcs):
            meta["sources"] = [{"resource": s} if isinstance(s, str) else s for s in srcs]
            changed.append("sources->resource")
        elif isinstance(srcs, str):
            meta["sources"] = [{"resource": srcs}]
            changed.append("sources->resource")
        history = []
        m = re.search(r"\n?<!--\s*history\s*-->\s*\n((?:\s*- .*\n?)*)", body)
        if m:
            for line in m.group(1).splitlines():
                hm = re.match(r"\s*-\s*(\d{4}-\d{2}-\d{2})[:\s]+(.*)", line)
                if hm:
                    history.append((hm.group(1), hm.group(2).strip().rstrip(".")))
            body = body[:m.start()] + ("\n" if not body[:m.start()].endswith("\n") else "")
            changed.append("history->log")
        if changed:
            self.report["converted"].append(f"{rel}: {', '.join(changed)}")
        return meta, body, history

    def map_sources(self, meta):
        srcs = meta.get("sources")
        if isinstance(srcs, list):
            for item in srcs:
                if isinstance(item, dict) and "resource" in item:
                    item["resource"] = self.map_path(str(item["resource"]))

    # ============================================================= 2.2 -> 3.0

    def cos_questions(self):
        qs = []
        ledger = self.ledger_times()
        files = [f"data/{f}" for f in walk(self.p("data"))] if self.p("data").exists() else []
        mtimes = {rel: self.p(rel).stat().st_mtime for rel in files}
        if len(files) > 2 and max(mtimes.values()) - min(mtimes.values()) < 5:
            # Every file has the same time: the vault was copied or cloned, so times say nothing.
            self.report["notes"].append("living-check-skipped")
            mtimes = {}
        for rel, mt in mtimes.items():
            stamp = ledger.get(rel)
            if stamp:
                mtime = dt.datetime.fromtimestamp(mt)
                if mtime > stamp + dt.timedelta(minutes=5):
                    qs.append({"id": f"living:{rel}", "kind": "living", "path": rel,
                               "ask": "This document changed after it was filed. Keep it as a source, or move it into memory as a page you keep updating?",
                               "options": ["keep", "page"], "default": "keep"})
        for rel in self.pages():
            path = f"memory/{rel}"
            meta, _ = read_md(self.p(path))
            if meta is None or meta.get("type") == "system" or meta.get("origin") \
                    or path in BECOMES_SYSTEM:
                continue
            mapped = [self.map_path_preview(s) for s in resources(self.preview_sources(meta))]
            if infer_origin(mapped) is None:
                qs.append({"id": f"origin:{path}", "kind": "origin", "path": path,
                           "ask": "Where did this page come from? 'conversation' if you told me, or leave it for later.",
                           "options": ["conversation", "leave"], "default": "conversation"})
        for rel in self.cos_leftovers():
            qs.append({"id": f"leftover:{rel}", "kind": "leftover", "path": rel,
                       "ask": "This file doesn't fit the new layout. Archive it in memory, or leave it where it is?",
                       "options": ["archive", "leave"], "default": "archive"})
        return qs

    def preview_sources(self, meta):
        srcs = meta.get("sources")
        if isinstance(srcs, list):
            return {"sources": [{"resource": s} if isinstance(s, str) else s for s in srcs]}
        if isinstance(srcs, str):
            return {"sources": [{"resource": srcs}]}
        return {"sources": []}

    def map_path_preview(self, path):
        clean = path.lstrip("/")
        for old, new in (("data/", "raw/"), ("outputs/meetings/", "memory/meetings/"),
                         ("outputs/reviews/", "memory/reviews/")):
            if clean.startswith(old):
                return new + clean[len(old):]
        return clean

    def ledger_times(self):
        out = {}
        path = self.p("memory/sync-ledger.md")
        if not path.exists():
            return out
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0].startswith(("data/", "/data/")):
                try:
                    out[cells[0].lstrip("/")] = dt.datetime.fromisoformat(cells[1].replace(" ", "T"))
                except ValueError:
                    pass
        return out

    def cos_leftovers(self):
        """Files in outputs/ and trash/ that no step moves."""
        left = []
        for top in ("outputs", "trash"):
            for f in walk(self.p(top)) if self.p(top).exists() else []:
                rel = f"{top}/{f}"
                if rel.startswith("outputs/meetings/") or rel.startswith("outputs/reviews/") \
                        or rel == "outputs/follow-ups.md":
                    continue
                if rel.startswith("outputs/goals/") and not posixpath.basename(rel).startswith("_"):
                    continue
                left.append(rel)
        return left

    def cos_plan(self):
        count = lambda d: len(walk(self.p(d))) if self.p(d).exists() else 0  # noqa: E731
        goals = [f for f in (walk(self.p("outputs/goals")) if self.p("outputs/goals").exists() else [])
                 if not posixpath.basename(f).startswith("_")]
        pointers = []
        for idx in walk(self.p("memory")) if self.p("memory").exists() else []:
            if idx.endswith("index.md"):
                for line in self.p(f"memory/{idx}").read_text(encoding="utf-8").splitlines():
                    m = re.match(r"^- \[([^\]]+)\]\(([^)]*data/[^)]*#[^)]*)\)", line)
                    if m:
                        pointers.append({"index": f"memory/{idx}", "title": m.group(1),
                                         "target": self.map_path_preview(posixpath.normpath(
                                             posixpath.join("memory/" + posixpath.dirname(idx), m.group(2)))),
                                         "line": line})
        questions = self.cos_questions()
        return {
            "kind": "cos-2.2",
            "notes": list(self.report["notes"]),
            "counts": {"pages": len(self.pages()), "sources (data/ -> raw/)": count("data"),
                       "minutes": count("outputs/meetings"), "reviews": count("outputs/reviews"),
                       "weekly goals": len(goals),
                       "follow-ups": int(self.p("outputs/follow-ups.md").exists())},
            "questions": questions,
            "heading_pointers": pointers,
            "git": self.git_info(),
            "claude_md": self.claude_sections_preview(),
        }

    def claude_sections_preview(self):
        path = self.p("CLAUDE.md")
        if not path.exists():
            return {"persona": [], "dropped": [], "kept": []}
        sections = self.split_sections(path.read_text(encoding="utf-8"))
        out = {"persona": [], "dropped": [], "kept": [], "behavioral_rules": None}
        for title, text in sections:
            key = title.lower()
            if key in PERSONA_HEADINGS:
                out["persona"].append(title)
            elif key in SYSTEM_HEADINGS:
                out["dropped"].append(title)
                if key.startswith("behavio"):
                    out["behavioral_rules"] = text.strip()
            elif title:
                out["kept"].append(title)
        return out

    @staticmethod
    def split_sections(text):
        """[(heading, body)] for each `## ` section; the part before the first is ('', text)."""
        parts, title, buf = [], "", []
        for line in text.split("\n"):
            m = re.match(r"^##\s+(.+?)\s*$", line)
            if m:
                parts.append((title, "\n".join(buf)))
                title, buf = m.group(1), []
            else:
                buf.append(line)
        parts.append((title, "\n".join(buf)))
        return parts

    def answer(self, qid, default):
        return (self.answers.get("choices") or {}).get(qid, default)

    def cos_apply(self):
        plan = self.cos_plan()
        self.applying = True
        qs = {q["id"]: q for q in plan["questions"]}

        # 0. Old fields, every page (before anything moves)
        histories = {}
        for rel in self.pages():
            path = f"memory/{rel}"
            meta, body = read_md(self.p(path))
            if meta is None:
                self.report["left"].append({"path": path, "why": "no readable top block"})
                continue
            meta, body, history = self.fix_page(path, meta, body)
            if history:
                histories[path] = (meta.get("title") or posixpath.basename(path), history)
            write_md(self.p(path), meta, body)

        # 0b. Living documents the owner wants as pages
        living_pages = []
        for qid, q in qs.items():
            if q["kind"] == "living" and self.answer(qid, q["default"]) == "page":
                old = q["path"]
                new = "memory/library/" + posixpath.basename(old)
                if self.move(old, new):
                    living_pages.append((old, new))

        # 1. data/ -> raw/
        if self.p("data").exists():
            if self.p("raw").exists():
                for f in walk(self.p("data")):
                    self.move(f"data/{f}", f"raw/{f}", note=False)
                self.moves["data/"] = "raw/"
            else:
                self.move("data", "raw", note=False)
                self.moves["data/"] = "raw/"
            self.report["moved"].append("data/ -> raw/")

        # 2-5. Minutes, reviews, goals, follow-ups
        made = {"meetings": [], "reviews": [], "goals": []}
        for f in walk(self.p("outputs/meetings")) if self.p("outputs/meetings").exists() else []:
            if self.move(f"outputs/meetings/{f}", f"memory/meetings/{f}"):
                made["meetings"].append(f"memory/meetings/{f}")
        for f in walk(self.p("outputs/reviews")) if self.p("outputs/reviews").exists() else []:
            if self.move(f"outputs/reviews/{f}", f"memory/reviews/{f}"):
                made["reviews"].append(f"memory/reviews/{f}")
        for f in walk(self.p("outputs/goals")) if self.p("outputs/goals").exists() else []:
            if posixpath.basename(f).startswith("_"):
                continue
            m = DATE.search(f)
            if not m:
                self.report["left"].append({"path": f"outputs/goals/{f}", "why": "no date in its name"})
                continue
            new = f"memory/goals/{iso_week(m.group(1))}.md"
            if self.move(f"outputs/goals/{f}", new):
                made["goals"].append(new)
        if self.p("outputs/follow-ups.md").exists():
            self.move("outputs/follow-ups.md", "memory/reference/follow-ups.md")

        # 10 (moves). Leftovers the owner wants archived
        archived = []
        for qid, q in qs.items():
            if q["kind"] == "leftover":
                if self.answer(qid, q["default"]) == "archive":
                    new = "memory/archive/" + posixpath.basename(q["path"])
                    if self.move(q["path"], new):
                        archived.append((q["path"], new))
                else:
                    self.report["left"].append({"path": q["path"], "why": "left in place by the owner"})

        # 6b. Onboarding progress -> setup progress
        if self.p("memory/profile/onboarding-progress.md").exists() and \
                not self.p("memory/profile/setup-progress.md").exists():
            self.move("memory/profile/onboarding-progress.md", "memory/profile/setup-progress.md")

        reverse = {v: k for k, v in self.moves.items() if not k.endswith("/")}

        # Frontmatter for moved files
        for new in made["meetings"]:
            self.frontmatter_minutes(new)
        for new in made["reviews"]:
            self.frontmatter_simple(new, "review", "/review", "review")
        for new in made["goals"]:
            self.frontmatter_goals(new)
        for old, new in living_pages:
            self.frontmatter_simple(new, "reference", "owner", "import", origin="source")
            self.drop_ledger_row(old)
        for old, new in archived:
            self.frontmatter_simple(new, "reference", "owner", "import", archived=True)
        self.frontmatter_followups()
        self.frontmatter_meetings_config()
        self.frontmatter_setup_progress()

        # 5c. Rewrite paths everywhere: sources, links, tables, .gitignore
        for path in ["memory/" + r for r in self.pages()] + \
                    [f"memory/{f}" for f in walk(self.p("memory")) if f.endswith(("index.md", "log.md"))]:
            self.rewrite_file(path, reverse.get(path, path))
        if self.p(".gitignore").exists():
            g = self.p(".gitignore")
            g.write_text(self.remap_plain(g.read_text(encoding="utf-8"))
                         .replace("/git-vault-setup", "/git-setup"), encoding="utf-8")

        # History blocks -> logs (paths may have moved)
        for old_path, (title, history) in histories.items():
            path = self.moves.get(old_path, old_path)
            folder, name = posixpath.dirname(path), posixpath.basename(path)
            for date, text in history:
                self.log(folder, date, f"- **Updated** [{title}](./{name}): {text} (owner)")

        # 6. origin on every page
        for rel in self.pages():
            self.set_origin(f"memory/{rel}")

        # Moved log lines
        for old, new in self.moves.items():
            if old.endswith("/") or not new.startswith("memory/") or not new.endswith(".md"):
                continue
            meta, body = read_md(self.p(new))
            title = (meta or {}).get("title") or posixpath.basename(new)
            if posixpath.dirname(new) == "memory/archive" and (old, new) in archived:
                self.log("memory/archive", self.today,
                         f"- **Archived** [{title}](./{posixpath.basename(new)}): was {old}, archived in the upgrade to 3.0 (/health-check)")
            else:
                self.moved_line(new, title, old)

        # 7. Persona carry-over
        persona = self.carry_persona()

        # 7b. Git
        info = self.git_info()
        if info["remotes"] or info["push_after_save"]:
            self.report["notes"].append("git-remote")

        # 8-9. Router, standard folders, logs, card
        self.ensure_standard()
        review = self.answers.get("review", "auto")
        self.write_router(review, persona, self.git)
        self.write_logs()
        self.remove_empty_dirs(("outputs/meetings", "outputs/reviews", "outputs/goals", "outputs", "trash"))
        for left in self.cos_leftovers_after():
            if not any(item["path"] == left for item in self.report["left"]):
                self.report["left"].append({"path": left, "why": "not moved"})

        # 12. Layout last, then the indexes
        self.set_layout()
        self.run_index()
        self.report["heading_pointers"] = plan["heading_pointers"]
        self.report["git"] = info
        self.report["claude_md"] = plan["claude_md"]
        return self.report

    def cos_leftovers_after(self):
        out = []
        for top in ("outputs", "trash", "data"):
            out += [f"{top}/{f}" for f in (walk(self.p(top)) if self.p(top).exists() else [])]
        return out

    def remove_empty_dirs(self, dirs):
        for d in dirs:
            path = self.p(d)
            if path.is_dir():
                for junk in (".DS_Store",):
                    if (path / junk).exists() and len(list(path.iterdir())) == 1:
                        (path / junk).unlink()
                try:
                    path.rmdir()
                except OSError:
                    pass

    def rewrite_file(self, path, old_path):
        file = self.p(path)
        if not file.exists():
            return
        meta, body = read_md(file)
        if meta is not None:
            self.map_sources(meta)
            body = self.remap_plain(self.remap_links(body, old_path, path))
            write_md(file, meta, body)
        else:
            text = file.read_text(encoding="utf-8")
            new = self.remap_plain(self.remap_links(text, old_path, path))
            if new != text:
                file.write_text(new, encoding="utf-8")

    def set_origin(self, path):
        meta, body = read_md(self.p(path))
        if meta is None or meta.get("type") == "system" or meta.get("origin"):
            return
        srcs = resources(meta)
        origin = infer_origin(srcs)
        if origin is None:
            choice = self.answer(f"origin:{path}", "conversation")
            if choice == "conversation":
                date = str((meta.get("generated") or {}).get("at") or self.today)[:10]
                meta["sources"] = (meta.get("sources") or []) + [{"resource": f"session:{date}"}]
                origin = "conversation"
            else:
                self.report["left"].append({"path": path, "why": "origin left for the owner"})
                return
        set_key(meta, "origin", origin, after="tags" if "tags" in meta else "description")
        write_md(self.p(path), meta, body)

    def drop_ledger_row(self, old):
        path = self.p("memory/sync-ledger.md")
        if path.exists():
            lines = [l for l in path.read_text(encoding="utf-8").split("\n")
                     if not re.match(rf"^\|\s*/?{re.escape(old)}\s*\|", l)]
            path.write_text("\n".join(lines), encoding="utf-8")

    def frontmatter_minutes(self, path):
        meta, body = read_md(self.p(path))
        meta = meta or {}
        date = str(meta.get("date") or (DATE.search(path).group(1) if DATE.search(path) else self.today))
        title = meta.get("title") or first_heading(body) or posixpath.basename(path)
        summary = section_text(body, "Summary")
        link = str(meta.get("source_link") or "")
        new = {"type": "meeting", "title": title,
               "description": meta.get("description") or first_sentence(summary or title),
               "tags": meta.get("tags") or ["meeting"], "origin": "source",
               "sources": [{"resource": link if link.startswith("https://") else f"session:minutes-{date}"}],
               "generated": {"by": "/minutes", "at": iso_at(date, self.now)}}
        for k, v in meta.items():
            if k in new or k in ("type",):
                continue
            new["meeting_source" if k == "source" else k] = v
        write_md(self.p(path), new, body)
        self.report["converted"].append(f"{path}: minutes page")

    def frontmatter_simple(self, path, type_, by, label, origin=None, archived=False):
        meta, body = read_md(self.p(path))
        meta = meta or {}
        mdate = DATE.search(posixpath.basename(path))
        date = mdate.group(1) if mdate else dt.date.fromtimestamp(self.p(path).stat().st_mtime).isoformat()
        name = re.sub(r"^\d{4}-\d{2}-\d{2}-?", "", posixpath.basename(path)[:-3]).strip("_-")
        title = meta.get("title") or first_heading(body) or \
            (name.replace("-", " ").capitalize() + (f" ({mdate.group(1)})" if mdate else ""))
        old = next((o for o, n in self.moves.items() if n == path), path)
        desc = meta.get("description") or meta.get("summary") or \
            (f"Archived in the upgrade to 3.0. It was {old}." if archived else first_text_line(body)) or title
        meta.pop("summary", None)
        tags = list(meta.get("tags") or ([type_] if type_ in ("review",) else []))
        if archived and "archived" not in tags:
            tags.append("archived")
        new = {"type": meta.get("type") if archived and meta.get("type") else type_,
               "title": title, "description": first_sentence(str(desc)), "tags": tags,
               "origin": origin or "conversation",
               "sources": meta.get("sources") or [{"resource": f"session:{label}-{date}"}],
               "generated": {"by": by, "at": iso_at(date, self.now)}}
        for k, v in meta.items():
            if k not in new and k not in ("updated", "status"):
                new[k] = v
        if new["type"] == "system":
            new["type"] = "reference"
        write_md(self.p(path), new, body)
        self.report["converted"].append(f"{path}: {type_} page")

    def frontmatter_goals(self, path):
        meta, body = read_md(self.p(path))
        week = posixpath.basename(path)[:-3]
        y, w = week.split("-w")
        goal = None
        m = re.search(r"^1\.\s*(.+)$", body, re.M)
        if m:
            goal = re.sub(r"\s*\(#1\)", "", m.group(1)).strip()
        old_date = None
        for o, n in self.moves.items():
            if n == path:
                d = DATE.search(o)
                old_date = d.group(1) if d else None
        new = {"type": "goals", "title": f"Week {int(w)}, {y}",
               "description": first_sentence(f"Goals for week {int(w)} of {y}" + (f": #1 is {goal}." if goal else ".")),
               "tags": [], "origin": "conversation",
               "sources": [{"resource": f"session:goals-{old_date or self.today}"}],
               "generated": {"by": "/review", "at": iso_at(old_date or self.today, self.now)}}
        for k, v in (meta or {}).items():
            if k not in new:
                new[k] = v
        write_md(self.p(path), new, body)
        self.report["converted"].append(f"{path}: weekly goals page")

    def frontmatter_followups(self):
        path = self.p("memory/reference/follow-ups.md")
        if not path.exists():
            return
        meta, body = read_md(path)
        meta = meta or {}
        new = {"type": "system", "title": meta.get("title") or "Follow-ups",
               "description": meta.get("description") or meta.get("summary") or "Action items from meetings, newest first. Written by /minutes.",
               "tags": ["system"], "generated": {"by": "/minutes", "at": self.now}}
        for k, v in meta.items():
            if k not in new and k not in ("summary",):
                new[k] = v
        write_md(path, new, body)

    def frontmatter_meetings_config(self):
        path = self.p("memory/reference/meetings.md")
        if not path.exists():
            return
        meta, body = read_md(path)
        meta = meta or {}
        meta["type"] = "system"
        meta.pop("sources", None)
        meta.pop("origin", None)
        meta["tags"] = ["system"]
        if not isinstance(meta.get("generated"), dict):
            meta["generated"] = {"by": "/minutes", "at": self.now}
        def review_line(m):
            value = m.group(2).strip()
            value = "external-only" if value.split()[0] == "never" else value
            return f"minutes_review:{m.group(1)}{value}"
        body = re.sub(r"^review:(\s*)(.+)$", review_line, body, flags=re.M)
        write_md(path, meta, body)
        self.report["converted"].append("memory/reference/meetings.md: settings (review -> minutes_review)")

    def frontmatter_setup_progress(self):
        path = self.p("memory/profile/setup-progress.md")
        if not path.exists():
            return
        meta, body = read_md(path)
        meta = meta or {}
        if "progress" not in meta:
            done = str(meta.get("next_question", "")) == "done" or str(meta.pop("status", "")) == "complete"
            meta["progress"] = "complete" if done else "in progress"
        meta["title"] = "Setup progress"
        meta["type"] = "system"
        write_md(path, meta, body)

    def carry_persona(self):
        path = self.p("CLAUDE.md")
        schema = (SCHEMA / "CLAUDE.md").read_text(encoding="utf-8")
        if not path.exists():
            path.write_text(schema, encoding="utf-8")
            return "none"
        old = path.read_text(encoding="utf-8")
        if "10x-vault:persona:start" in old:
            return "none"
        sections = self.split_sections(old)
        persona, kept = [], []
        for title, text in sections:
            key = title.lower()
            text = re.sub(r"\n-{3,}\s*$", "", text.rstrip()).rstrip()
            text = re.sub(r"^\s*\*Last updated by:.*$|^\s*\*Vault owner:.*$|^\s*\*Role:.*$", "", text, flags=re.M).rstrip()
            if key in PERSONA_HEADINGS:
                persona.append(f"## {title}\n{text}\n")
            elif key in SYSTEM_HEADINGS or not title:
                continue
            else:
                kept.append(f"## {title}\n{text}\n")
        slug = "chief-of-staff" if persona else "none"
        if persona:
            block = (f"<!-- 10x-vault:persona:start {slug} -->\n" + "\n".join(persona).rstrip()
                     + "\n<!-- 10x-vault:persona:end -->")
            schema = re.sub(r"<!-- 10x-vault:persona:start none -->.*?<!-- 10x-vault:persona:end -->",
                            lambda m: block, schema, flags=re.S)
        if kept:
            schema = schema.rstrip() + "\n\n" + "\n".join(kept).rstrip() + "\n"
        path.write_text(schema, encoding="utf-8")
        self.report["converted"].append(
            f"CLAUDE.md: 3.0 vault rules; persona sections {[s.split(chr(10))[0][3:] for s in persona]}; kept {[s.split(chr(10))[0][3:] for s in kept]}")
        return slug

    # ============================================================= Brain -> 3.0

    def brain_plan(self):
        pages = self.pages()
        folders = sorted({posixpath.dirname(p) for p in pages if "/" in p})
        meta, _ = read_md(self.p("memory.md")) if self.p("memory.md").exists() else ({}, "")
        meta = meta or {}
        review = {"required": "confirm", "none": "auto"}.get(str(meta.get("review", "none")), "auto")
        return {"kind": "brain",
                "counts": {"pages": len(pages), "sources in raw/": len([f for f in walk(self.p("raw")) if not f.startswith(".")]) if self.p("raw").exists() else 0,
                           "subfolders": len(folders)},
                "folders": folders, "review": review,
                "dropped_settings": {k: meta.get(k) for k in ("owner", "deputy", "review_every") if meta.get(k)},
                "questions": [], "git": self.git_info(),
                "github_folder": self.p(".github").exists()}

    def brain_apply(self):
        plan = self.brain_plan()
        self.applying = True
        meta, body = read_md(self.p("memory.md")) if self.p("memory.md").exists() else ({}, "")
        meta = meta or {}
        title = str(meta.get("title") or "This vault")
        description = str(meta.get("description") or "").strip()
        old_claude = self.p("CLAUDE.md").read_text(encoding="utf-8") if self.p("CLAUDE.md").exists() else ""
        old_router = self.p("memory.md").read_text(encoding="utf-8") if self.p("memory.md").exists() else ""
        old_log = self.p("memory/log.md").read_text(encoding="utf-8") if self.p("memory/log.md").exists() else ""

        cited = {}
        for rel in self.pages():
            path = f"memory/{rel}"
            pmeta, pbody = read_md(self.p(path))
            if pmeta is None:
                self.report["left"].append({"path": path, "why": "no readable top block"})
                continue
            pmeta, pbody, _ = self.fix_page(path, pmeta, pbody, default_by="owner")
            origin = str(pmeta.get("origin") or "")
            mapped = {"sync": "source", "save": "conversation", "query": "derived"}.get(origin)
            if mapped:
                pmeta["origin"] = mapped
            elif origin not in ("source", "conversation", "derived"):
                inferred = infer_origin(resources(pmeta))
                if inferred:
                    set_key(pmeta, "origin", inferred, after="sources")
            at = str((pmeta.get("generated") or {}).get("at") or self.now)
            for s in resources(pmeta):
                if s.startswith("raw/"):
                    cited.setdefault(s, []).append((at, path))
            write_md(self.p(path), pmeta, pbody)
            folder = posixpath.dirname(path)
            self.log(folder, self.today,
                     f"- **Updated** [{pmeta.get('title') or posixpath.basename(path)}](./{posixpath.basename(path)}): brought over from 10x Brain in the upgrade to 3.0 (/health-check)")

        # Old front page, instructions and log kept as one history page
        history = self.p("memory/reference/brain-history.md")
        history.parent.mkdir(parents=True, exist_ok=True)
        log_body = self.remap_links(old_log, "memory/log.md", "memory/reference/brain-history.md") if old_log else ""
        log_body = re.sub(r"^#+ .*$", "", log_body, count=1, flags=re.M)
        log_body = re.sub(r"^## ", "### ", log_body, flags=re.M)
        log_body = re.sub(r"<!--.*?-->", "", log_body, flags=re.S)
        log_body = "\n" + re.sub(r"\n{3,}", "\n\n", log_body).strip() + "\n" if log_body.strip() else ""
        hist = {"type": "system", "title": "History from 10x Brain",
                "description": f"What {title} looked like in 10x Brain: its front page, its instructions and its change log, kept as they were.",
                "tags": ["system"], "generated": {"by": "/health-check", "at": self.now}}
        hbody = ("\n# History from 10x Brain\n\nKept from the 10x Brain bundle when it was imported into 10xVault. "
                 "Paths and links in the old log were updated to their new places.\n\n"
                 "## Front page\n\n```\n" + old_router.strip() + "\n```\n\n"
                 "## Instructions\n\n```\n" + old_claude.strip() + "\n```\n\n"
                 "## Change log\n" + log_body.rstrip() + "\n")
        write_md(history, hist, hbody)
        if self.p("memory/log.md").exists():
            self.p("memory/log.md").write_text("# Log\n", encoding="utf-8")
        if self.p("memory/index.md").exists():
            self.remove("memory/index.md")   # generated file; vault_index writes the 3.0 one
        self.log("memory/reference", self.today,
                 "- **Created** [History from 10x Brain](./brain-history.md): old front page, instructions and change log (/health-check)")

        # System files
        self.ensure_standard()
        ledger = self.p("memory/sync-ledger.md")
        if cited and not ledger.exists():
            # When it was compiled: the earliest page that cites it, as health-check does.
            rows = "\n".join(f"| {src} | {min(a for a, _ in hits)[:16].replace('T', ' ')} | "
                             f"{', '.join(sorted({p for _, p in hits}))} |"
                             for src, hits in sorted(cited.items()))
            write_md(ledger, {"type": "system", "title": "Sync ledger",
                              "description": "When each source in raw/ was compiled into memory, and which pages it fed.",
                              "tags": ["system"], "generated": {"by": "/health-check", "at": self.now}},
                     "\n| Source | Compiled | Pages it fed |\n|---|---|---|\n" + rows + "\n")

        # CLAUDE.md and router
        schema = (SCHEMA / "CLAUDE.md").read_text(encoding="utf-8")
        if description:
            schema = re.sub(r"(<!-- 10x-vault:vault:start -->\n## This vault\n\n).*?(\n<!-- 10x-vault:vault:end -->)",
                            lambda m: f"{m.group(1)}What it's for: {title}. {description}\n\n"
                                      f"Rules for what's kept here: none yet. (Imported from 10x Brain.){m.group(2)}",
                            schema, count=1, flags=re.S)
        self.p("CLAUDE.md").write_text(schema, encoding="utf-8")
        self.write_router(plan["review"], "none", self.git,
                          extra_system=["- `memory/reference/brain-history.md`: the bundle's history from 10x Brain"])
        self.write_logs()
        self.set_layout()
        self.run_index()
        for rel in (".github/brain", ".github/workflows/brain.yml"):
            if self.p(rel).exists():
                self.remove(rel)
                self.report["removed"] = self.report.get("removed", []) + [rel]
        self.remove_empty_dirs((".github/workflows", ".github"))
        if self.p(".github").exists():
            self.report["left"].append({"path": ".github/", "why": "holds files that weren't 10x Brain's"})
        info = self.git_info()
        if info["remotes"]:
            self.report["notes"].append("git-remote")
        self.report["git"] = info
        self.report["dropped_settings"] = plan["dropped_settings"]
        return self.report


# ------------------------------------------------------------------------ CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description="Upgrade a vault to layout 3.0.")
    ap.add_argument("--vault", required=True)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="say what would change; write nothing")
    mode.add_argument("--apply", action="store_true", help="do it")
    ap.add_argument("--answers", help="JSON file: {review, choices: {question id: option}}")
    ap.add_argument("--now", help="timestamp to use (tests)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.vault)
    if not root.is_dir():
        print(f"No folder at {root}.", file=sys.stderr)
        return 2
    answers = json.loads(Path(args.answers).read_text(encoding="utf-8")) if args.answers else {}
    vault = Vault(root, answers, args.now)
    kind = vault.kind()
    if kind == "3.0":
        out = {"kind": kind, "message": "Already at layout 3.0. Nothing to do."}
    elif kind == "none":
        print("This folder has no memory.md, so it isn't a vault.", file=sys.stderr)
        return 2
    elif kind == "cos-older":
        print("This is an AI Chief of Staff vault from before 2.2. Take the older upgrade steps to 2.2 first.",
              file=sys.stderr)
        return 2
    else:
        try:
            if kind == "cos-2.2":
                out = vault.cos_plan() if args.plan else {"kind": kind, **vault.cos_apply()}
            else:
                out = vault.brain_plan() if args.plan else {"kind": kind, **vault.brain_apply()}
        except (MigrationError, OSError) as e:
            print(f"Stopped: {e}", file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps(out, indent=2, default=str))
    else:
        for key, value in out.items():
            print(f"{key}: {json.dumps(value, default=str)}")
    if args.apply and out.get("left"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
