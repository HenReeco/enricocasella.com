"""News feed, sitemap, search-engine data and the link check."""
import datetime
import json
import re

from .text import esc, first_paragraph, plain


def feed(ctx):
    site = ctx["site"]
    base = site.require("url").rstrip("/")
    rows, newest = [], None
    for e in ctx["news"][:20]:
        stamp = e.date()[0].replace("-00", "-01") + "T12:00:00Z"
        newest = newest or stamp
        address = "%s/news/#%s" % (base, e.slug)
        rows.append('<entry><title>%s</title><link href="%s"/><id>%s</id><updated>%s</updated>'
                    "<summary>%s</summary></entry>" % (
                        esc(e.require("title")), esc(address), esc(address), stamp,
                        esc(plain(first_paragraph(e.body)))))
    newest = newest or datetime.date.today().isoformat() + "T12:00:00Z"
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
            '<title>%s: news</title><link href="%s/news/"/><link rel="self" href="%s/feed.xml"/>'
            "<id>%s/</id><updated>%s</updated><author><name>%s</name></author>\n%s\n</feed>\n") % (
        esc(site.require("name")), base, base, base, newest, esc(site.require("name")), "\n".join(rows))


def sitemap(site, paths):
    base = site.require("url").rstrip("/")
    rows = "".join("<url><loc>%s/%s</loc></url>\n" % (base, esc(p)) for p in paths)
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % rows)


def robots(site):
    return "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % site.require("url").rstrip("/")


def person_json(site):
    """Tells search engines who the site is about."""
    base = site.require("url").rstrip("/")
    same = [site.get(k) for k in ("scholar", "orcid", "github", "linkedin", "x", "directory") if site.get(k)]
    data = {"@context": "https://schema.org", "@type": "Person", "name": site.require("name"),
            "jobTitle": site.require("role"), "url": base + "/", "email": "mailto:" + site.require("email"),
            "image": "%s/assets/media/%s" % (base, site.require("portrait")),
            "affiliation": {"@type": "CollegeOrUniversity", "name": site.require("university")},
            "sameAs": same}
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return '<script type="application/ld+json">%s</script>\n' % text


def check_links(out):
    """Every link, picture and video on every page must lead somewhere on the site."""
    problems = []
    texts = {p: p.read_text(encoding="utf-8") for p in out.rglob("*.html")}
    for page, text in texts.items():
        targets = re.findall(r'(?:href|src|poster)="([^"]+)"', text)
        for group in re.findall(r'srcset="([^"]+)"', text):
            targets += [part.strip().split(" ")[0] for part in group.split(",")]
        for target in targets:
            if re.match(r"(https?:|mailto:|data:)", target):
                continue
            address, _, anchor = target.partition("#")
            address = address.split("?")[0]
            if not address:
                dest = page
            elif address.startswith("/"):
                dest = out / address.lstrip("/")
            else:
                dest = page.parent / address
            if dest.is_dir():
                dest = dest / "index.html"
            shown = "%s -> %s" % (page.relative_to(out), target)
            if not dest.exists():
                problems.append("broken link: " + shown)
            elif anchor and dest.suffix == ".html":
                if 'id="%s"' % anchor not in texts.get(dest.resolve(), texts.get(dest, "")):
                    problems.append("link to a missing section: " + shown)
    return sorted(set(problems))
