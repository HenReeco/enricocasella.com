"""Publications: the citation line, BibTeX, and the Publications page."""
import re

from .entries import EntryError, where
from .media import is_video, picture, video
from .text import esc

TYPES = {"journal": "Journal article", "conference": "Conference paper",
         "abstract": "Conference abstract", "preprint": "Preprint",
         "dataset": "Dataset", "thesis": "Thesis"}
BIBTEX_KIND = {"journal": "article", "conference": "inproceedings", "abstract": "inproceedings",
               "preprint": "misc", "dataset": "misc", "thesis": "phdthesis"}
# The three filters on the Publications page; their options are listed in entries/categories.md
GROUPS = [("animal", "Animal"), ("technology", "Technology"), ("phenotype", "Phenotype")]
BIBTEX_VENUE = {"article": "journal", "inproceedings": "booktitle", "phdthesis": "school"}


class Pub:
    def __init__(self, entry, site, topics, categories):
        self.entry = e = entry
        self.slug = e.slug
        self.title = e.require("title")
        self.authors = e.items("authors")
        if not self.authors:
            e.require("authors")
        self.venue = e.require("venue")
        e.require("year")
        self.year = e.number("year")
        self.date = e.date("date", required=False)[0]
        self.kind = e.require("type").lower()
        if self.kind not in TYPES:
            raise EntryError("%s: 'type' is '%s' but should be one of: %s."
                             % (where(e.path), self.kind, ", ".join(TYPES)))
        self.topics = [t.lower() for t in e.items("topic")]
        for topic in self.topics:
            if topic not in topics:
                raise EntryError("%s: the topic '%s' is not listed in entries/topics.md (%s)."
                                 % (where(e.path), topic, ", ".join(topics)))
        self.tags = {}
        for group, _ in GROUPS:
            keys = [k.lower() for k in e.items(group)]
            for key in keys:
                if key not in categories[group]:
                    raise EntryError("%s: the %s '%s' is not listed in entries/categories.md (%s)."
                                     % (where(e.path), group, key, ", ".join(categories[group])))
            self.tags[group] = keys
        me = site.require("name").lower()
        mine = [a.lower() == me for a in self.authors]
        self.has_me = any(mine)
        self.role = "lead" if mine[0] or mine[-1] else "coauthor"
        self.doi = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", e.get("doi").strip())
        self.url = ("https://doi.org/" + self.doi) if self.doi else e.get("link")
        self.project = e.get("project")
        self.selected = e.flag("selected")

    def authors_html(self, site):
        me = site.require("name").lower()
        return ", ".join("<strong>%s</strong>" % esc(a) if a.lower() == me else esc(a)
                         for a in self.authors)

    def venue_html(self):
        e = self.entry
        out = "<em>%s</em>" % esc(self.venue)
        volume, issue = e.get("volume"), e.get("issue")
        pages = e.get("pages").replace("-", "\u2013")
        if volume:
            out += " " + esc(volume) + ("(%s)" % esc(issue) if issue else "")
        if pages:
            out += ", %s%s" % ("pp. " if not volume and "\u2013" in pages else "", esc(pages))
        return "%s (%d)" % (out, self.year)

    def bibtex(self):
        e = self.entry
        kind = BIBTEX_KIND[self.kind]
        surname = re.sub(r"[^A-Za-z]", "", self.authors[0].split()[-1]).lower()
        word = next((w for w in re.findall(r"[A-Za-z]+", self.title) if len(w) > 3), "paper").lower()
        fields = [("author", " and ".join(self.authors)), ("title", "{%s}" % self.title),
                  (BIBTEX_VENUE.get(kind, "howpublished"), self.venue)]
        if e.get("volume"):
            fields.append(("volume", e.get("volume")))
        if e.get("issue"):
            fields.append(("number", e.get("issue")))
        if e.get("pages"):
            fields.append(("pages", e.get("pages").replace("-", "--")))
        fields.append(("year", str(self.year)))
        if self.doi:
            fields.append(("doi", self.doi))
        elif self.url:
            fields.append(("url", self.url))
        lines = ["  %s = {%s}" % (k, v.replace("&", "\\&")) for k, v in fields]
        return "@%s{%s%d%s,\n%s\n}" % (kind, surname, self.year, word, ",\n".join(lines))


def load(entries, site, topics, categories):
    pubs = [Pub(e, site, topics, categories) for e in entries]
    pubs.sort(key=lambda p: p.title.lower())
    pubs.sort(key=lambda p: (p.year, p.date), reverse=True)
    return pubs


def item(pub, site, prefix, project_slugs, full=True):
    e = pub.entry
    title = esc(pub.title)
    if pub.url:
        title = '<a href="%s">%s</a>' % (esc(pub.url), title)
    hidden = '<span class="sr-only">: %s</span>' % esc(pub.title)
    links = []
    for key, label in (("pdf", "PDF"), ("data", "Data"), ("code", "Code")):
        if e.get(key):
            links.append('<a href="%s">%s%s</a>' % (esc(e.get(key)), label, hidden))
    if pub.project and full:
        if pub.project not in project_slugs:
            raise EntryError("%s: 'project' is '%s', but there is no entries/research/%s.md."
                             % (where(e.path), pub.project, pub.project))
        links.append('<a href="%sresearch/%s/">Project page%s</a>' % (prefix, esc(pub.project), hidden))
    if full:
        links.append('<details class="bibtex"><summary>BibTeX%s</summary><pre>%s</pre></details>'
                     % (hidden, esc(pub.bibtex())))
    note = ' <span class="pub-note">%s</span>' % esc(e.get("note")) if e.get("note") else ""
    extra = '<div class="pub-links">%s</div>' % " ".join(links) if links else ""
    thumb = ""
    if e.get("media"):
        # A picture, or a clip that loops silently, shown beside the citation
        rel, alt = e.get("media"), e.get("media_alt") or "Media from this work"
        if is_video(rel):
            thumb = video(rel, alt, prefix, 'preload="none" data-inview')
        else:
            thumb = picture(rel, alt, prefix, "10rem")
        thumb = '<div class="pub-thumb">%s</div>' % thumb
    tags = "".join(' data-%s="%s"' % (group, esc(" ".join(pub.tags[group]))) for group, _ in GROUPS)
    return ('<li class="pub%s" id="%s" data-year="%d" data-topic="%s" data-type="%s" data-role="%s"%s>'
            '%s<div class="pub-text"><p class="pub-title">%s</p><p class="pub-authors">%s</p>'
            '<p class="pub-venue">%s <span class="tag">%s</span>%s</p>%s</div></li>') % (
        " pub-media" if thumb else "", esc(pub.slug), pub.year, esc(" ".join(pub.topics)), pub.kind,
        pub.role, tags, thumb, title, pub.authors_html(site), pub.venue_html(), TYPES[pub.kind], note, extra)


def listing(pubs, site, prefix, project_slugs, full=True):
    return '<ul class="pubs" role="list">%s</ul>' % "".join(
        item(p, site, prefix, project_slugs, full) for p in pubs)
