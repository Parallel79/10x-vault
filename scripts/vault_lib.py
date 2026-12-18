"""Shared helpers for vault_check.py and vault_index.py.

Python 3.9+, standard library only (D15). The frontmatter reader handles the
YAML subset vault pages use: scalars (plain, "double" or 'single' quoted),
block lists and maps, flow lists [..] and maps {..}, comments, and | or >
blocks. Plain scalars stay text: `off` is "off", `2026-12-01` is "2026-12-01".
"""

import json
import os
import re
from pathlib import Path
from urllib.parse import quote

LAYOUT = "3.0"
OKF_VERSION = "0.2"
RESERVED = ("index.md", "log.md")
OLD_FOLDERS = ("outputs", "trash", "data")


class FrontmatterError(ValueError):
    """Frontmatter that can't be read. The message is for people."""


# ---------------------------------------------------------------- YAML subset

def _strip_comment(text):
    """Drop a trailing ` # comment` that isn't inside quotes."""
    quote_char = None
    for i, c in enumerate(text):
        if quote_char:
            if c == "\\" and quote_char == '"':
                continue
            if c == quote_char:
                quote_char = None
        elif c in "\"'":
            if i == 0 or text[i - 1] in " \t[{,:":
                quote_char = c
        elif c == "#" and (i == 0 or text[i - 1] in " \t"):
            return text[:i].rstrip()
    return text.rstrip()


def _scalar(text):
    text = text.strip()
    if not text:
        return None
    if text[0] == '"':
        if len(text) < 2 or text[-1] != '"':
            raise FrontmatterError("has a quoted value with no closing quote")
        try:
            return json.loads(text)
        except ValueError:
            raise FrontmatterError("has a quoted value that can't be read") from None
    if text[0] == "'":
        if len(text) < 2 or text[-1] != "'":
            raise FrontmatterError("has a quoted value with no closing quote")
        return text[1:-1].replace("''", "'")
    if text in ("~", "null", "Null", "NULL"):
        return None
    return text


class _Flow:
    """Parser for flow collections: [a, "b", {k: v}]."""

    def __init__(self, text):
        self.text, self.i = text, 0

    def ws(self):
        while self.i < len(self.text) and self.text[self.i] in " \t\n":
            self.i += 1

    def value(self):
        self.ws()
        if self.i >= len(self.text):
            raise FrontmatterError("has a list or map that isn't closed")
        c = self.text[self.i]
        if c == "[":
            return self.seq()
        if c == "{":
            return self.map()
        if c in "\"'":
            return self.quoted(c)
        start = self.i
        while self.i < len(self.text) and self.text[self.i] not in ",]}":
            if self.text[self.i] == ":" and self.i + 1 < len(self.text) \
                    and self.text[self.i + 1] in " \t":
                break
            self.i += 1
        return _scalar(self.text[start:self.i])

    def quoted(self, q):
        start = self.i
        self.i += 1
        while self.i < len(self.text):
            c = self.text[self.i]
            if q == '"' and c == "\\":
                self.i += 2
                continue
            if c == q:
                if q == "'" and self.text[self.i + 1:self.i + 2] == "'":
                    self.i += 2
                    continue
                self.i += 1
                return _scalar(self.text[start:self.i])
            self.i += 1
        raise FrontmatterError("has a quoted value with no closing quote")

    def seq(self):
        self.i += 1
        out = []
        self.ws()
        if self.text[self.i:self.i + 1] == "]":
            self.i += 1
            return out
        while True:
            out.append(self.value())
            self.ws()
            c = self.text[self.i:self.i + 1]
            self.i += 1
            if c == "]":
                return out
            if c != ",":
                raise FrontmatterError("has a list that can't be read")
            self.ws()
            if self.text[self.i:self.i + 1] == "]":
                self.i += 1
                return out

    def map(self):
        self.i += 1
        out = {}
        self.ws()
        if self.text[self.i:self.i + 1] == "}":
            self.i += 1
            return out
        while True:
            key = self.value()
            self.ws()
            if self.text[self.i:self.i + 1] != ":":
                raise FrontmatterError("has a map that can't be read")
            self.i += 1
            out[str(key)] = self.value()
            self.ws()
            c = self.text[self.i:self.i + 1]
            self.i += 1
            if c == "}":
                return out
            if c != ",":
                raise FrontmatterError("has a map that can't be read")
            self.ws()
            if self.text[self.i:self.i + 1] == "}":
                self.i += 1
                return out


def _inline(text):
    text = text.strip()
    if text[:1] in "[{":
        flow = _Flow(text)
        value = flow.value()
        flow.ws()
        if flow.i != len(text):
            raise FrontmatterError("has text after a list or map")
        return value
    return _scalar(text)


_KEY = re.compile(r"""^("(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[^\s"'#\-\[\]{}][^:]*?|-[^\s:][^:]*?)\s*:(?:\s+(.*)|\s*)$""")


def _lines(text):
    out = []
    for raw in text.split("\n"):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise FrontmatterError("uses tabs for indentation")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            out.append(None)
            continue
        out.append((len(raw) - len(raw.lstrip(" ")), raw))
    return out


def _block_scalar(lines, i, parent_indent, style):
    """Collect a | or > block starting at lines[i]."""
    body, indent = [], None
    while i < len(lines):
        item = lines[i]
        if item is None:
            body.append("")
            i += 1
            continue
        ind, raw = item
        if ind <= parent_indent:
            break
        indent = ind if indent is None else indent
        body.append(raw[indent:])
        i += 1
    while body and body[-1] == "":
        body.pop()
    if style.startswith(">"):
        return " ".join(b for b in body if b) + "\n", i
    return "\n".join(body) + "\n", i


def _skip_blank(lines, i):
    while i < len(lines) and lines[i] is None:
        i += 1
    return i


def _parse_block(lines, i, indent):
    """Parse the block at `indent` starting at lines[i]. Returns (value, i)."""
    i = _skip_blank(lines, i)
    if i >= len(lines):
        return None, i
    ind, raw = lines[i]
    content = _strip_comment(raw[ind:])
    if content == "-" or content.startswith("- "):
        return _parse_seq(lines, i, ind)
    return _parse_map(lines, i, ind)


def _value_after(rest, lines, i, indent):
    """The value of `key: rest` or `- rest`, which may continue on later lines."""
    rest = rest.strip() if rest else ""
    if rest in ("|", "|-", ">", ">-", "|+", ">+"):
        return _block_scalar(lines, i, indent, rest)
    if rest:
        return _inline(rest), i
    j = _skip_blank(lines, i)
    if j < len(lines) and lines[j][0] > indent:
        return _parse_block(lines, j, lines[j][0])
    if j < len(lines) and lines[j][0] == indent:
        c = _strip_comment(lines[j][1][indent:])
        if c == "-" or c.startswith("- "):
            return _parse_seq(lines, j, indent)
    return None, i


def _parse_map(lines, i, indent):
    out = {}
    while True:
        i = _skip_blank(lines, i)
        if i >= len(lines):
            return out, i
        ind, raw = lines[i]
        if ind < indent:
            return out, i
        if ind > indent:
            raise FrontmatterError("has a line indented more than it should be")
        content = _strip_comment(raw[ind:])
        if content == "-" or content.startswith("- "):
            return out, i
        m = _KEY.match(content)
        if not m:
            raise FrontmatterError(f"has a line that isn't `name: value`: {content[:40]}")
        key = _scalar(m.group(1))
        if key in out:
            raise FrontmatterError(f"lists {key} twice")
        out[key], i = _value_after(m.group(2), lines, i + 1, indent)


def _parse_seq(lines, i, indent):
    out = []
    while True:
        i = _skip_blank(lines, i)
        if i >= len(lines):
            return out, i
        ind, raw = lines[i]
        if ind != indent:
            if ind > indent:
                raise FrontmatterError("has a list item indented more than it should be")
            return out, i
        content = _strip_comment(raw[ind:])
        if not (content == "-" or content.startswith("- ")):
            return out, i
        rest = content[1:].lstrip(" ")
        item_indent = ind + (len(content) - len(content[1:].lstrip(" ")))
        if rest and _KEY.match(rest) and rest[:1] not in "[{\"'":
            # "- key: value" starts a map; more keys may follow at item_indent.
            fake = list(lines)
            fake[i] = (item_indent, " " * item_indent + rest)
            value, i = _parse_map(fake, i, item_indent)
            out.append(value)
        else:
            value, i = _value_after(rest, lines, i + 1, indent)
            out.append(value)


def parse_yaml(text):
    """Parse a frontmatter block. Raises FrontmatterError."""
    lines = _lines(text)
    if all(item is None for item in lines):
        return {}
    value, i = _parse_block(lines, 0, 0)
    if _skip_blank(lines, i) < len(lines):
        raise FrontmatterError("has a line that can't be read")
    if not isinstance(value, dict):
        raise FrontmatterError("has frontmatter that isn't a list of fields")
    return value


FRONTMATTER = re.compile(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", re.DOTALL | re.MULTILINE)


def split_frontmatter(text):
    """(meta or None, body). Raises FrontmatterError if the block is broken."""
    match = FRONTMATTER.match(text)
    if not match:
        return None, text
    return parse_yaml(match.group(1)), text[match.end():]


def read_text(path):
    path = Path(path)
    if path.is_symlink():
        raise FrontmatterError("is a link to another file, not a page")
    try:
        return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError:
        raise FrontmatterError("is not plain text") from None
    except OSError:
        raise FrontmatterError("can't be read") from None


def read_page(root, rel):
    """(meta, body) for a page. Raises FrontmatterError with a message for people."""
    meta, body = split_frontmatter(read_text(Path(root, rel)))
    if meta is None:
        raise FrontmatterError("must open with frontmatter between two --- lines")
    return meta, body


# ---------------------------------------------------------------- the vault

def list_files(root):
    """Every file's path from the vault root, with forward slashes.

    Folders starting with a dot (.git, .obsidian) are skipped. A linked
    folder is listed as a file, never entered.
    """
    found = set()
    root = Path(root)
    for folder, dirs, names in os.walk(root):
        links = [d for d in dirs if os.path.islink(os.path.join(folder, d))]
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in links)
        for name in names + links:
            if name == ".DS_Store":
                continue
            found.add(Path(folder, name).relative_to(root).as_posix())
    return found


def memory_folders(root):
    """Every folder under memory/, from the vault root ('memory', 'memory/projects', ...)."""
    root = Path(root)
    out = []
    if not (root / "memory").is_dir():
        return out
    for folder, dirs, _ in os.walk(root / "memory"):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")
                         and not os.path.islink(os.path.join(folder, d)))
        out.append(Path(folder).relative_to(root).as_posix())
    return sorted(out)


def is_page(path):
    return (path.startswith("memory/") and path.endswith(".md")
            and posixpath_name(path) not in RESERVED)


def posixpath_name(path):
    return path.rsplit("/", 1)[-1]


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def one_line(text):
    text = str(text).encode("utf-8", "replace").decode("utf-8")
    return "".join(c if c.isprintable() else "?" for c in text)


def plain(text):
    """One line of text that markdown shows as it is."""
    text = one_line(" ".join(str(text).split()))
    return re.sub(r"([\\`*_\[\]<>])", r"\\\1", text)


def link_target(path):
    return quote(path, safe="/-._~")


def folder_title(folder):
    """'memory/client-work' -> 'Client work'."""
    name = folder.rsplit("/", 1)[-1].replace("-", " ").replace("_", " ").strip()
    return (name[:1].upper() + name[1:]) if name else "Memory"


ROUTER_ROW = re.compile(r"^\|\s*`?(memory/[^`|]*?)/?`?\s*\|\s*([^|]*?)\s*\|")


def router(root):
    """(meta or None, body, problem) for memory.md."""
    path = Path(root, "memory.md")
    if not path.exists():
        return None, "", "memory.md is missing"
    try:
        meta, body = split_frontmatter(read_text(path))
    except FrontmatterError as e:
        return None, "", f"memory.md {e}"
    if meta is None:
        return None, body, "memory.md has no frontmatter"
    return meta, body, None


def folder_descriptions(root):
    """{'memory/projects': 'One page per project...'} from the router's Folders table."""
    _, body, _ = router(root)
    out = {}
    for line in body.split("\n"):
        m = ROUTER_ROW.match(line)
        if m:
            out[m.group(1).rstrip("/")] = m.group(2).strip()
    return out
