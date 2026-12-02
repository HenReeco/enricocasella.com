"""The Publications page: every entry, grouped by year, with filters."""
from .pubs import GROUPS, TYPES, item
from .text import esc


def _select(name, label, options):
    opts = '<option value="">All</option>' + "".join(
        '<option value="%s">%s</option>' % (esc(value), esc(text)) for value, text in options)
    return '<label>%s <select name="%s">%s</select></label>' % (esc(label), name, opts)


def body(ctx, prefix):
    pubs, site, categories = ctx["pubs"], ctx["site"], ctx["categories"]
    slugs = {p.slug for p in ctx["projects"]}
    years = sorted({p.year for p in pubs}, reverse=True)
    # One filter per group in entries/categories.md, offering only the options some paper uses
    groups = "".join(_select(group, label, [(key, text) for key, text in categories[group].items()
                                            if any(key in p.tags[group] for p in pubs)])
                     for group, label in GROUPS)
    used_types = [(key, label) for key, label in TYPES.items() if any(p.kind == key for p in pubs)]
    form = ('<form class="pub-filter" hidden aria-label="Filter publications">%s%s%s%s'
            '<button type="reset" class="button button-quiet">Clear filters</button></form>') % (
        groups,
        _select("type", "Type", used_types),
        _select("year", "Year", [(str(y), str(y)) for y in years]),
        _select("role", "Authorship", [("lead", "First or senior author"), ("coauthor", "Co-author")]))
    sections = []
    for year in years:
        rows = "".join(item(p, site, prefix, slugs) for p in pubs if p.year == year)
        sections.append('<section class="pub-year" aria-labelledby="y%d"><h2 id="y%d">%d</h2>'
                        '<ul class="pubs" role="list">%s</ul></section>' % (year, year, year, rows))
    scholar = ""
    if site.get("scholar"):
        scholar = ' Citation counts are on <a href="%s">Google Scholar</a>.' % esc(site.get("scholar"))
    return """<div class="wrap page-head">
<h1>Publications</h1>
<p class="lede">Journal articles, conference papers, datasets and abstracts. %s is shown in bold.%s</p>
</div>
<div class="wrap">
%s
<p class="pub-count" role="status" aria-live="polite">%d publications</p>
%s
</div>""" % (esc(site.require("name")), scholar, form, len(pubs), "\n".join(sections))
