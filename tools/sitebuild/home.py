"""The home page: centred headline, one large media panel, then rows of cards that scroll sideways."""
from .entries import EntryError, where
from .media import is_video, picture, video
from .pages import news_brief
from .pubs import listing
from .text import MEDIA, blocks, esc, inline

# (field in entries/site.md, heading, where the link goes, link text)
DOORS = [("door_researchers", "For researchers", "publications/", "Papers and open data"),
         ("door_students", "For students", "people/#join", "Join the lab"),
         ("door_industry", "For industry", "contact/#industry", "Work with the lab")]

BUTTONS = ('<div class="rail-buttons" hidden>'
           '<button type="button" data-dir="-1" aria-label="Scroll back">&#8249;</button>'
           '<button type="button" data-dir="1" aria-label="Scroll forward">&#8250;</button></div>')


def _media(rel, alt, prefix, sizes):
    """Clips loop silently with no player; pictures are plain images."""
    if is_video(rel):
        return video(rel, alt, prefix, 'preload="none" data-inview')
    return picture(rel, alt, prefix, sizes)


def _hero(entry, prefix):
    """The main panel: one clip or picture, or several to click through with dots.
    Several are written as:   hero: file | what it shows; file | what it shows"""
    sizes = "(min-width: 84rem) 84rem, 100vw"
    if "|" not in entry.require("hero"):
        return _media(entry.require("hero"), entry.require("hero_alt"), prefix, sizes)
    parts = entry.items("hero")
    slides, dots = [], []
    for number, part in enumerate(parts, 1):
        rel, _, alt = [x.strip() for x in part.partition("|")]
        if not rel or not alt:
            raise EntryError("%s: each item in 'hero' should be written as: file | what it shows" % where(entry.path))
        if is_video(rel):
            media = video(rel, alt, prefix, 'preload="none" data-inview', loop=False)
        else:
            media = picture(rel, alt, prefix, sizes, lazy=False)
        slides.append('<div class="slide"%s>%s</div>' % ("" if number == 1 else " hidden", media))
        dots.append('<button type="button" class="dot"%s aria-label="%s"><span><i></i></span></button>' % (
            ' aria-current="true"' if number == 1 else "", esc("Clip %d of %d: %s" % (number, len(parts), alt))))
    return ('<div class="slides">%s</div><div class="dots" role="group" aria-label="Choose a clip" hidden>%s</div>'
            % ("".join(slides), "".join(dots)))


def _card(rel, alt, caption, prefix, entry):
    if not caption:
        return False, '<li class="thumb reveal">%s</li>' % _media(rel, alt, prefix, "15rem")
    parts = [part.strip() for part in caption.split("|")]
    if len(parts) < 2 or not parts[0] or not parts[1] or (len(parts) > 2 and parts[2].lower() != "light"):
        raise EntryError('%s: the text in quotes should be written as "Label | Headline" '
                         '(or "Label | Headline | light"), but is "%s".' % (where(entry.path), caption))
    light = " feature-light" if len(parts) > 2 else ""
    return True, ('<li class="feature reveal%s"><div class="feature-text"><p class="feature-label">%s</p>'
                  "<h3>%s</h3></div>%s</li>") % (light, esc(parts[0]), esc(parts[1]),
                                                _media(rel, alt, prefix, "27rem"))


def _rails(entry, prefix):
    rails = []
    for line in entry.body.splitlines():
        line = line.strip()
        if line.startswith("## "):
            rails.append((line[3:].strip(), []))
        elif line and not line.startswith("#"):
            m = MEDIA.match(line)
            if not m or not m.group(1).strip():
                raise EntryError("%s: this line is not written correctly: %s\n  It should look like: "
                                 "![What it shows](folder/file.mp4)" % (where(entry.path), line))
            if not rails:
                raise EntryError("%s: put a heading line (## Title) before the first picture." % where(entry.path))
            rails[-1][1].append((m.group(2), m.group(1), m.group(3) or ""))
    out = []
    for number, (title, items) in enumerate(rails, 1):
        if not items:
            raise EntryError("%s: the row '%s' has no pictures under it." % (where(entry.path), title))
        cards = [_card(rel, alt, caption, prefix, entry) for rel, alt, caption in items]
        grey = " band-grey" if any(big for big, _ in cards) else ""
        # number_tiles: yes in home.md numbers the small squares and shows them all at once
        numbered = " rail-numbered" if entry.flag("number_tiles") and not grey else ""
        out.append('<section class="band%s rail-wrap" aria-labelledby="rail-%d">'
                   '<div class="wrap section-head"><h2 id="rail-%d">%s</h2>%s</div>'
                   '<ul class="rail%s" role="list" tabindex="0" aria-label="%s">%s</ul></section>' % (
                       grey, number, number, esc(title), BUTTONS, numbered, esc(title),
                       "".join(html for _, html in cards)))
    return "\n".join(out)


def body(ctx, prefix):
    site, home = ctx["site"], ctx["home"]
    doors = "".join(
        '<div class="door"><h2>%s</h2><p>%s</p><p><a class="more" href="%s%s">%s</a></p></div>'
        % (esc(title), inline(site.require(key)), prefix, target, esc(label))
        for key, title, target, label in DOORS)
    selected = [p for p in ctx["pubs"] if p.selected]
    slugs = {p.slug for p in ctx["projects"]}
    return """<section class="hero">
<div class="wrap">
<p class="eyebrow">%s</p>
<h1>%s</h1>
<p class="lede">%s</p>
<p class="actions"><a class="button" href="%sresearch/">See the research</a>
<a class="button button-quiet" href="%scontact/">Get in touch</a></p>
</div>
</section>
<div class="hero-panel reveal">%s</div>
%s
<section class="band band-grey home-doors" aria-label="Where to start"><div class="wrap doors-grid">%s</div></section>
<section class="wrap section two-col">
<div aria-labelledby="h-news"><div class="section-head"><h2 id="h-news">Latest news</h2>
<a class="more" href="%snews/">All news</a></div>%s</div>
<div aria-labelledby="h-pubs"><div class="section-head"><h2 id="h-pubs">Selected publications</h2>
<a class="more" href="%spublications/">All publications</a></div>%s</div>
</section>
<section class="wrap section about" aria-labelledby="h-about">
%s
<div class="prose"><h2 id="h-about">About</h2>%s
<p><a class="more" href="%speople/">Meet the lab</a></p></div>
</section>""" % (
        esc(site.require("eyebrow")), esc(site.require("headline")), inline(site.require("intro")),
        prefix, prefix,
        _hero(home, prefix),
        _rails(home, prefix), doors,
        prefix, news_brief(ctx, prefix),
        prefix, listing(selected, site, prefix, slugs, full=False),
        picture(site.require("portrait"), site.require("portrait_alt"), prefix, "16rem", cls="portrait"),
        blocks(site.body, lambda items: "", "h3"), prefix)
