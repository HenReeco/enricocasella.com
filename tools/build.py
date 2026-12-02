#!/usr/bin/env python3
"""Build the website from the files in entries/ into the folder _site/.

    python3 tools/build.py            build the site
    python3 tools/build.py --serve    build, then preview at http://localhost:8000
    python3 tools/build.py --internal --serve    the internal preview, at http://localhost:8001

Needs only Python 3. GitHub runs this automatically every time a file is saved.
"""
import functools
import hashlib
import http.server
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitebuild import entries, extras, home, layout, media, pages, pubpage, pubs, research  # noqa: E402
from sitebuild.entries import EntryError  # noqa: E402
from sitebuild.text import plain  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "entries"
# internal/entries/ and internal/media/ are private and never uploaded. With --internal they are added
# on top of the public site; a file with the same name replaces the public one.
INTERNAL = "--internal" in sys.argv
EXTRA = ROOT / "internal" / "entries"
OUT = ROOT / ("_internal_site" if INTERNAL else "_site")
BANNER = ('<p style="margin:0;padding:.4rem 1rem;background:#7a1f1f;color:#fff;font:600 .85rem system-ui,'
          'sans-serif;text-align:center">Internal preview. This is not the public site.</p>')
if INTERNAL:
    media.ROOTS.append(ROOT / "internal" / "media")


def one(name):
    """A single settings file. In an internal build the copy in internal/entries/ wins."""
    extra = EXTRA / name
    return entries.parse(extra if INTERNAL and extra.is_file() else SRC / name)


def many(folder, required=()):
    found = {e.path.name: e for e in entries.load(SRC / folder, required)}
    if INTERNAL and (EXTRA / folder).is_dir():
        found.update({e.path.name: e for e in entries.load(EXTRA / folder, required)})
    return list(found.values())


def load_topics():
    """entries/topics.md holds lines of the form   key: Title | One-sentence description"""
    topics = {}
    for key, value in one("topics.md").fields.items():
        title, _, blurb = value.partition("|")
        topics[key] = (title.strip(), blurb.strip())
    return topics


def load_categories():
    """entries/categories.md holds lines of the form   group key: Label
    Returns {group: {key: label}} for the groups in pubs.GROUPS."""
    found = {group: {} for group, _ in pubs.GROUPS}
    entry = one("categories.md")
    for name, label in entry.fields.items():
        group, _, key = name.partition(" ")
        if group not in found or not key.strip() or not label:
            raise EntryError("entries/categories.md: '%s: %s' should look like   animal turkeys: Turkeys\n"
                             "  (the group is one of: %s)." % (name, label, ", ".join(found)))
        found[group][key.strip()] = label
    return found


def load_all():
    site = one("site.md")
    topics = load_topics()
    categories = load_categories()
    by_order = lambda field: (lambda e: (e.number("order", 50), e.get(field).lower()))  # noqa: E731
    return {
        "site": site,
        "home": one("home.md"),
        "topics": topics,
        "categories": categories,
        "projects": research.load(many("research"), topics),
        "pubs": pubs.load(many("publications"), site, topics, categories),
        "news": sorted(many("news", ("title", "date")),
                       key=lambda e: e.date()[0], reverse=True),
        "people": sorted(many("people", ("name", "role", "group")), key=by_order("name")),
        "courses": sorted(many("teaching", ("code", "title", "level")), key=by_order("code")),
    }


def write(rel, text):
    if INTERNAL and rel.endswith(".html"):
        text = text.replace("<body>", "<body>\n" + BANNER, 1)
    path = OUT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build():
    ctx = load_all()
    site = ctx["site"]
    name = site.require("name")
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store"))
    if INTERNAL and (ROOT / "internal" / "media").is_dir():
        shutil.copytree(ROOT / "internal" / "media", OUT / "assets" / "media", dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(".DS_Store"))
    digest = hashlib.sha1()
    for asset in ("site.css", "site.js"):
        digest.update((ROOT / "assets" / asset).read_bytes())
    version = digest.hexdigest()[:8]
    paths = []

    def emit(path, title, description, body, image="", head=""):
        prefix = "../" * path.count("/")
        write(path + "index.html", layout.page(site, path, title, description, body(ctx, prefix),
                                               version, image=image, head=head))
        paths.append(path)

    emit("", "%s | %s" % (name, site.require("tagline")), site.require("description"), home.body,
         head=extras.person_json(site))
    emit("research/", "Research", plain(site.require("research_intro")), research.index_body)
    for project in ctx["projects"]:
        emit("research/%s/" % project.slug, project.title, plain(project.summary),
             lambda c, p, project=project: research.project_body(project, c, p), image=project.image)
    emit("publications/", "Publications",
         "Journal articles, conference papers, datasets and abstracts by %s." % name, pubpage.body)
    emit("teaching/", "Teaching", plain(site.require("teaching_intro")), pages.teaching_body)
    emit("people/", "Lab", plain(site.require("people_intro")), pages.people_body)
    emit("news/", "News", plain(site.require("news_intro")), pages.news_body)
    emit("contact/", "Contact", plain(site.require("contact_intro")), pages.contact_body)
    write("404.html", layout.page(site, "404.html", "Page not found", "Page not found.",
                                  pages.notfound_body(ctx, "/"), version, prefix="/"))
    write("feed.xml", extras.feed(ctx))
    write("sitemap.xml", extras.sitemap(site, paths))
    write("robots.txt", extras.robots(site))

    problems = extras.check_links(OUT)
    if problems:
        raise EntryError("The site was built, but some links lead nowhere:\n  " + "\n  ".join(problems))
    print(("INTERNAL preview. " if INTERNAL else "") + "Built %d pages: %d projects, %d publications, %d news items, %d people, %d courses."
          % (len(paths), len(ctx["projects"]), len(ctx["pubs"]), len(ctx["news"]),
             len(ctx["people"]), len(ctx["courses"])))


def main():
    try:
        build()
    except EntryError as problem:
        sys.exit("\nCould not build the site.\n%s\n" % problem)
    except FileNotFoundError as problem:
        sys.exit("\nCould not build the site. A file is missing: %s\n" % problem.filename)
    if "--serve" in sys.argv:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        port = 8001 if INTERNAL else 8000
        print("Preview at http://localhost:%d  (press Ctrl+C to stop)" % port)
        try:
            http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
        except KeyboardInterrupt:
            print()


if __name__ == "__main__":
    main()
