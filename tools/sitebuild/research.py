"""Research: the overview page and one page per project."""
from .entries import EntryError, where
from .media import gallery, picture, video
from .pubs import listing
from .text import blocks, esc, inline

STATUS = {
    "published": ("Published", "Peer reviewed and in print."),
    "preliminary": ("Preliminary", "Presented or submitted, not yet peer reviewed."),
    "ongoing": ("Ongoing", "Data are still being collected or analysed."),
}


class Project:
    def __init__(self, entry, topics):
        self.entry = e = entry
        self.slug = e.slug
        self.title = e.require("title")
        self.summary = e.require("summary")
        self.theme = e.require("theme").lower()
        if self.theme not in topics:
            raise EntryError("%s: the theme '%s' is not listed in entries/topics.md (%s)."
                             % (where(e.path), self.theme, ", ".join(topics)))
        self.status = e.require("status").lower()
        if self.status not in STATUS:
            raise EntryError("%s: 'status' is '%s' but should be one of: %s."
                             % (where(e.path), self.status, ", ".join(s[0] for s in STATUS.values())))
        self.image = e.require("image")
        self.image_alt = e.require("image_alt")
        self.order = e.number("order", 50)



def load(entries, topics):
    projects = [Project(e, topics) for e in entries]
    projects.sort(key=lambda p: (list(topics).index(p.theme), p.order, p.title.lower()))
    return projects


def badge(project):
    return '<span class="status status-%s">%s</span>' % (project.status, STATUS[project.status][0])


def card(project, prefix, heading="h3"):
    e = project.entry
    result = '<p class="card-result">%s</p>' % inline(e.get("result")) if e.get("result") else ""
    return ('<article class="card"><div class="card-media">%s</div><div class="card-body">'
            '<p class="card-meta">%s</p><%s class="card-title"><a href="%sresearch/%s/">%s</a></%s>'
            '<p>%s</p>%s</div></article>') % (
        picture(project.image, project.image_alt, prefix,
                "(min-width: 60rem) 22rem, (min-width: 36rem) 50vw, 100vw"),
        badge(project), heading, prefix, esc(project.slug), esc(project.title), heading,
        inline(project.summary), result)


def index_body(ctx, prefix):
    site, topics, projects = ctx["site"], ctx["topics"], ctx["projects"]
    sections = []
    for key, (title, blurb) in topics.items():
        mine = [p for p in projects if p.theme == key]
        if not mine:
            continue
        sections.append('<section class="theme" aria-labelledby="theme-%s"><div class="wrap">'
                        '<h2 id="theme-%s">%s</h2><p class="theme-blurb">%s</p>'
                        '<div class="cards">%s</div></div></section>' % (
                            key, key, esc(title), inline(blurb),
                            "".join(card(p, prefix) for p in mine)))
    legend = "".join('<li><span class="status status-%s">%s</span> %s</li>' % (k, label, esc(text))
                     for k, (label, text) in STATUS.items() if any(p.status == k for p in projects))
    support = ""
    if site.get("support"):
        support = ('<section class="wrap support"><h2>Support</h2><p>This work has been supported by '
                   '%s.</p></section>') % inline(site.get("support"))
    return """<div class="wrap page-head">
<p class="eyebrow">%s</p>
<h1>Research</h1>
<p class="lede">%s</p>
<ul class="legend" role="list">%s</ul>
</div>
%s
%s""" % (esc(site.require("lab")), inline(site.require("research_intro")), legend,
         "\n".join(sections), support)


def project_body(project, ctx, prefix):
    e, site = project.entry, ctx["site"]
    theme_title = ctx["topics"][project.theme][0]
    band = ""
    if e.get("video"):
        caption = e.get("video_caption") or project.title
        band = ('<div class="band-dark"><figure class="wrap band-figure">%s'
                '<figcaption>%s</figcaption></figure></div>') % (
            video(e.get("video"), caption, prefix), inline(caption))
    result = ""
    if e.get("result"):
        source = '<span class="result-source">%s</span>' % inline(e.get("result_source")) \
            if e.get("result_source") else ""
        result = '<aside class="result" aria-label="Key result"><p>%s</p>%s</aside>' % (
            inline(e.get("result")), source)
    text = blocks(e.body, lambda items: gallery(items, prefix), "h2")
    papers = [p for p in ctx["pubs"] if p.project == project.slug]
    slugs = {p.slug for p in ctx["projects"]}
    papers_html = ""
    if papers:
        papers_html = "<h2>Papers and data</h2>%s" % listing(papers, site, prefix, slugs, full=False)
    if e.get("slides"):
        # A PDF in assets/slides/. The build stops if the file is missing.
        papers_html += ('<p><a class="button button-quiet" href="%sassets/slides/%s">'
                        'Slides for this project (PDF)</a></p>') % (prefix, esc(e.get("slides")))
    return """<article>
<div class="wrap page-head">
<p class="crumb"><a href="%sresearch/">Research</a> <span aria-hidden="true">/</span> %s</p>
<h1>%s</h1>
<p class="lede">%s</p>
<p class="status-line">%s <span>%s</span></p>
</div>
%s
<div class="wrap prose">
%s
%s
%s
<p class="next-step">Want to use this, test it on your farm, or build on it?
<a href="%scontact/">Get in touch</a>, or go back to <a href="%sresearch/">all research</a>.</p>
</div>
</article>""" % (prefix, esc(theme_title), esc(project.title), inline(project.summary),
                 badge(project), esc(STATUS[project.status][1]), band, result, text, papers_html,
                 prefix, prefix)
