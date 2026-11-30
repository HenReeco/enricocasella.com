"""Read entry files.

An entry is a text file with a block of "field: value" lines between two --- lines,
followed by optional free text:

    ---
    title: A new paper
    date: 2026-06-19
    ---
    A paragraph of text.
"""
import re
from pathlib import Path

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


class EntryError(Exception):
    """A problem in an entry file, worded for the person editing it."""


def where(path):
    """Short path for messages, e.g. entries/news/2026-06-paper.md"""
    parts = Path(path).parts
    return "/".join(parts[-3:]) if len(parts) >= 3 else str(path)


class Entry:
    def __init__(self, path, fields, body):
        self.path = Path(path)
        self.slug = re.sub(r"[^a-z0-9]+", "-", self.path.stem.lower()).strip("-")
        self.fields = fields
        self.body = body

    def get(self, key, default=""):
        return self.fields.get(key, default)

    def require(self, key):
        value = self.fields.get(key, "")
        if not value:
            raise EntryError("%s: the field '%s' is missing or empty." % (where(self.path), key))
        return value

    def items(self, key):
        """A field holding several values separated by semicolons."""
        return [part.strip() for part in self.get(key).split(";") if part.strip()]

    def flag(self, key):
        return self.get(key).strip().lower() in ("yes", "true", "y", "1")

    def number(self, key, default=0):
        value = self.get(key)
        if not value:
            return default
        try:
            return int(value)
        except ValueError:
            raise EntryError("%s: '%s' should be a whole number, but is '%s'."
                             % (where(self.path), key, value))

    def date(self, key="date", required=True):
        """Returns (sort key, text for readers, machine-readable form).
        Accepts 2026-06-19, 2026-06 or 2026."""
        value = self.require(key) if required else self.get(key)
        if not value:
            return ("", "", "")
        m = re.fullmatch(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", value)
        if not m:
            raise EntryError("%s: '%s' should look like 2026-06-19 (or 2026-06, or 2026), but is '%s'."
                             % (where(self.path), key, value))
        year, month, day = int(m.group(1)), m.group(2), m.group(3)
        if month is None:
            return ("%04d-00-00" % year, str(year), "%04d" % year)
        month = int(month)
        if not 1 <= month <= 12:
            raise EntryError("%s: the month in '%s' is not between 1 and 12." % (where(self.path), value))
        if day is None:
            return ("%04d-%02d-00" % (year, month), "%s %d" % (MONTHS[month - 1], year),
                    "%04d-%02d" % (year, month))
        day = int(day)
        if not 1 <= day <= 31:
            raise EntryError("%s: the day in '%s' is not between 1 and 31." % (where(self.path), value))
        return ("%04d-%02d-%02d" % (year, month, day), "%s %d, %d" % (MONTHS[month - 1], day, year),
                "%04d-%02d-%02d" % (year, month, day))


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        inner = value[1:-1]
        return inner.replace('\\"', '"') if value[0] == '"' else inner.replace("''", "'")
    return value


def parse(path):
    lines = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n")
    if lines[0].strip() != "---":
        raise EntryError("%s: the first line must be three dashes (---)." % where(path))
    fields, end = {}, None
    for number, line in enumerate(lines[1:], start=2):
        text = line.strip()
        if text == "---":
            end = number
            break
        if not text or text.startswith("#"):
            continue
        if ":" not in text:
            raise EntryError("%s, line %d: expected 'field: value' but found '%s'."
                             % (where(path), number, text))
        key, value = text.split(":", 1)
        key = key.strip().lower()
        if key in fields:
            raise EntryError("%s, line %d: the field '%s' appears twice." % (where(path), number, key))
        fields[key] = _unquote(value.strip())
    if end is None:
        raise EntryError("%s: there is no closing --- line after the fields." % where(path))
    return Entry(path, fields, "\n".join(lines[end:]).strip())


def load(folder, required=()):
    """All entries in a folder. Files whose name starts with _ (templates) are skipped."""
    found = []
    for path in sorted(Path(folder).glob("*.md")):
        if path.name.startswith("_"):
            continue
        entry = parse(path)
        for key in required:
            entry.require(key)
        found.append(entry)
    return found
