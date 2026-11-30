"""Turn the light formatting used in entries into safe HTML.

Supported in entry text:
    **bold**, *italic*, [link text](https://address)
    a blank line starts a new paragraph
    lines starting with "- " make a list
    ![Description of the picture](folder/file.webp "Caption shown under it")
"""
import html
import re

from .entries import EntryError

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
MEDIA = re.compile(r'!\[(.*?)\]\((\S+?)(?:\s+"(.*?)")?\)\s*$')
SAFE_URL = re.compile(r"(https?://|mailto:|#|[A-Za-z0-9_./-]+$)")


def esc(value):
    return html.escape(str(value), quote=True)


def _emphasis(escaped):
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)


def inline(value):
    """Escape a line of text and apply bold, italic and links."""
    out, pos = [], 0
    for m in LINK.finditer(value):
        url = m.group(2)
        if not SAFE_URL.match(url):
            raise EntryError("The link address '%s' should start with https:// or mailto:" % url)
        out.append(_emphasis(esc(value[pos:m.start()])))
        out.append('<a href="%s">%s</a>' % (esc(url), _emphasis(esc(m.group(1)))))
        pos = m.end()
    out.append(_emphasis(esc(value[pos:])))
    return "".join(out)


def plain(value):
    """Text with the formatting marks removed, for page descriptions."""
    value = LINK.sub(r"\1", value)
    return re.sub(r"\*+", "", value)


def first_paragraph(body):
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if lines and not lines[0].startswith(("![", "- ", "#")):
            return " ".join(lines)
    return ""


def blocks(body, media_html, heading="h3"):
    """Render entry text. media_html(items) turns a list of (path, alt, caption) into HTML."""
    out = []
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if not lines:
            continue
        if all(line.startswith("![") for line in lines):
            items = []
            for line in lines:
                m = MEDIA.match(line)
                if not m:
                    raise EntryError("This picture line is not written correctly: %s\n"
                                     "  It should look like: ![Description](folder/file.webp \"Caption\")" % line)
                items.append((m.group(2), m.group(1), m.group(3) or ""))
            out.append(media_html(items))
        elif all(line.startswith("- ") for line in lines):
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % inline(line[2:]) for line in lines))
        elif lines[0].startswith("## ") and len(lines) == 1:
            out.append("<%s>%s</%s>" % (heading, inline(lines[0][3:]), heading))
        else:
            out.append("<p>%s</p>" % inline(" ".join(lines)))
    return "\n".join(out)
