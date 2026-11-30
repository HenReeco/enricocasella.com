"""The frame shared by every page: head, header, navigation and footer."""
import datetime

from .text import esc

# (address, label in the menu)
NAV = [("", "Home"), ("research/", "Research"), ("publications/", "Publications"),
       ("teaching/", "Teaching"), ("people/", "Lab"), ("news/", "News"), ("contact/", "Contact")]

# (field in entries/site.md, label)
PROFILES = [("scholar", "Google Scholar"), ("orcid", "ORCID"), ("github", "GitHub"),
            ("linkedin", "LinkedIn"), ("x", "X"), ("directory", "Penn State directory")]


def href(prefix, target):
    return (prefix + target) or "./"


def profile_links(site):
    return [(label, site.get(key)) for key, label in PROFILES if site.get(key)]


def page(site, path, title, description, body, version, prefix=None, image="", head=""):
    """path is '' for the home page and e.g. 'research/' for the others."""
    if prefix is None:
        prefix = "../" * path.count("/")
    name = site.require("name")
    base = site.require("url").rstrip("/")
    full_title = title if path == "" else "%s | %s" % (title, name)
    image = image or site.get("share_image")
    nav = []
    for target, label in NAV:
        current = ' aria-current="page"' if target == path else ""
        nav.append('<li><a href="%s"%s>%s</a></li>' % (href(prefix, target), current, esc(label)))
    links = ['<li><a href="mailto:%s">%s</a></li>' % (esc(site.require("email")), esc(site.require("email")))]
    links += ['<li><a href="%s" rel="me">%s</a></li>' % (esc(url), esc(label))
              for label, url in profile_links(site)]
    share = ""
    if image:
        share = '<meta property="og:image" content="%s/assets/media/%s">\n' % (base, esc(image))
    return """<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{base}/{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{name}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{base}/{path}">
{share}<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/atom+xml" title="{name}: news" href="{prefix}feed.xml">
<link rel="stylesheet" href="{prefix}assets/site.css?v={version}">
<script>document.documentElement.className = "js";</script>
<script src="{prefix}assets/site.js?v={version}" defer></script>
{head}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="wrap bar">
<a class="brand" href="{home}"><span class="brand-name">{name}</span> <span class="brand-sub">{brand_sub}</span></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" hidden>Menu</button>
<nav id="site-nav" class="site-nav" aria-label="Main"><ul>{nav}</ul></nav>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
<div class="wrap footer-grid">
<div>
<p class="footer-name">{name}</p>
<p>{role}<br>{department}, {university}</p>
</div>
<ul class="footer-links">{links}</ul>
</div>
<div class="wrap"><p class="small-print">&copy; {year} {name}. Photos and video from the {lab}.</p></div>
</footer>
</body>
</html>
""".format(title=esc(full_title), description=esc(description), base=esc(base), path=esc(path),
           name=esc(name), share=share, prefix=prefix, version=version, head=head,
           home=href(prefix, ""), brand_sub=esc(site.get("brand_sub")), nav="".join(nav), body=body,
           role=esc(site.require("role")), department=esc(site.require("department")),
           university=esc(site.require("university")), links="".join(links),
           year=datetime.date.today().year, lab=esc(site.require("lab")))
