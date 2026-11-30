"""Teaching, Lab, News, Contact and the not-found page."""
from .layout import profile_links
from .media import gallery, picture
from .text import blocks, esc, inline


def _head(title, lede, eyebrow=""):
    eyebrow = '<p class="eyebrow">%s</p>' % esc(eyebrow) if eyebrow else ""
    return '<div class="wrap page-head">%s<h1>%s</h1><p class="lede">%s</p></div>' % (
        eyebrow, esc(title), inline(lede))


def _text(entry, prefix, heading="h3"):
    return blocks(entry.body, lambda items: gallery(items, prefix), heading)


def news_brief(ctx, prefix, limit=3):
    rows = []
    for e in ctx["news"][:limit]:
        _, shown, machine = e.date()
        rows.append('<li><time datetime="%s">%s</time> <a href="%snews/#%s">%s</a></li>' % (
            machine, shown, prefix, esc(e.slug), esc(e.require("title"))))
    return '<ul class="news-brief" role="list">%s</ul>' % "".join(rows)


def news_body(ctx, prefix):
    posts = []
    for e in ctx["news"]:
        _, shown, machine = e.date()
        link = ""
        if e.get("link"):
            link = '<p><a class="more" href="%s">%s</a></p>' % (
                esc(e.get("link")), esc(e.get("link_text") or "Read more"))
        posts.append('<article class="post" id="%s"><time datetime="%s">%s</time><h2>%s</h2>%s%s</article>'
                     % (esc(e.slug), machine, shown, esc(e.require("title")), _text(e, prefix), link))
    return "%s<div class=\"wrap prose posts\">%s</div>" % (
        _head("News", ctx["site"].require("news_intro")), "\n".join(posts))


def teaching_body(ctx, prefix):
    courses = []
    for e in ctx["courses"]:
        offered = '<p class="course-meta">Offered: %s</p>' % esc(e.get("offered")) if e.get("offered") else ""
        courses.append('<article class="course"><p class="course-code">%s <span class="tag">%s</span></p>'
                       '<h2>%s</h2>%s%s</article>' % (
                           esc(e.require("code")), esc(e.require("level")), esc(e.require("title")),
                           _text(e, prefix), offered))
    return "%s<div class=\"wrap prose courses\">%s</div>" % (
        _head("Teaching", ctx["site"].require("teaching_intro")), "\n".join(courses))


def _person(e, prefix):
    name = e.require("name")
    if e.get("photo"):
        face = picture(e.get("photo"), e.get("photo_alt") or "Portrait of %s" % name, prefix,
                       "10rem", cls="avatar")
    else:
        initials = "".join(part[0] for part in name.split()[:3]).upper()
        face = '<div class="avatar avatar-blank" aria-hidden="true">%s</div>' % esc(initials)
    shown = '<a href="%s">%s</a>' % (esc(e.get("link")), esc(name)) if e.get("link") else esc(name)
    return '<li class="person">%s<div><h3>%s</h3><p class="person-role">%s</p>%s</div></li>' % (
        face, shown, esc(e.require("role")), _text(e, prefix, "h4"))


def people_body(ctx, prefix):
    site = ctx["site"]
    current = [e for e in ctx["people"] if e.require("group").lower() == "current"]
    alumni = [e for e in ctx["people"] if e.get("group").lower() == "alumni"]
    photo = ""
    if site.get("people_photo"):
        photo = '<figure class="wrap wide-photo">%s</figure>' % picture(
            site.get("people_photo"), site.require("people_photo_alt"), prefix, "(min-width: 70rem) 68rem, 100vw")
    former = ""
    if alumni:
        rows = []
        for e in alumni:
            details = ", ".join(x for x in (e.require("role"), e.get("period")) if x)
            now = " %s" % inline(e.get("now")) if e.get("now") else ""
            rows.append("<li><strong>%s</strong>, %s.%s</li>" % (esc(e.require("name")), esc(details), now))
        former = "<h2>Alumni and visitors</h2><ul class=\"alumni\">%s</ul>" % "".join(rows)
    return """%s
%s
<div class="wrap">
<h2>Current members</h2>
<ul class="people" role="list">%s</ul>
<div class="prose">%s
<h2 id="join">Join the lab</h2>
<p>%s</p>
<p><a class="button" href="%scontact/#students">How to get in touch</a></p>
</div>
</div>""" % (_head("Lab", site.require("people_intro"), site.require("lab")), photo,
             "".join(_person(e, prefix) for e in current), former, inline(site.require("join")), prefix)


def contact_body(ctx, prefix):
    site = ctx["site"]
    email = esc(site.require("email"))
    routes = "".join(
        '<section class="door" id="%s"><h2>%s</h2><p>%s</p></section>' % (anchor, title, inline(site.require(key)))
        for key, anchor, title in (("contact_students", "students", "Prospective students"),
                                   ("contact_research", "research", "Researchers"),
                                   ("contact_industry", "industry", "Companies and producers")))
    address = "<br>".join(esc(line.strip()) for line in site.require("address").split(";"))
    profiles = "".join('<li><a href="%s" rel="me">%s</a></li>' % (esc(url), esc(label))
                       for label, url in profile_links(site))
    return """%s
<div class="wrap doors-grid">%s</div>
<div class="wrap contact-grid">
<section><h2>Email</h2><p><a class="email" href="mailto:%s">%s</a></p>
<h2>Address</h2><address>%s<br>%s</address></section>
<section><h2>Profiles</h2><ul class="plain">%s</ul></section>
</div>""" % (_head("Contact", site.require("contact_intro")), routes, email, email,
             esc(site.require("name")), address, profiles)


def notfound_body(ctx, prefix):
    return ('<div class="wrap page-head"><h1>Page not found</h1><p class="lede">That address does not '
            'exist on this site. Try the <a href="/">home page</a> or the <a href="/research/">research '
            'overview</a>.</p></div>')
