"""Privacy, terms, 404 and the blog index, on the same shell as everything else.

Their content was fine. Their stylesheet was a different website.
"""

from __future__ import annotations

import datetime
import html as html_lib
import json
import pathlib
import re

import soro_posts
from shell import INSTALL, REPO, SITE, SLACK_MARK, breadcrumbs, cta_band, footer, head, nav

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def _extract(name):
    """The prose for a legal page, kept beside the generator.

    This used to read the old hand-written page and strip its chrome, which
    worked exactly once: the build then deleted that file and could never run
    again. The copy lives in content/ now.

    The stored copy is still a whole HTML document, head and all. Returning it
    whole put a second <title>, a second meta description and a second
    canonical inside the body of the built page, so only the body comes back,
    without the back-link that the real nav and breadcrumbs already provide.
    """
    raw = (pathlib.Path(__file__).resolve().parent / "content" / name).read_text()
    body = re.search(r"<body[^>]*>(.*)</body>", raw, re.S)
    inner = body[1] if body else raw
    inner = re.sub(r'\s*<a href="/">[^<]*morgenruf\.dev</a>\s*', "\n", inner, count=1)
    return inner.strip()


def _page(*, path, title, description, h1, lede, prose, trail, noindex=False, schema=()):
    crumb_html, crumb_schema = breadcrumbs(trail)
    extra = '\n<meta name="robots" content="noindex, follow"/>' if noindex else ""
    html = head(title=title, description=description, path=path,
                schema=list(schema) + ([crumb_schema] if crumb_schema else []), extra_head=extra)
    if noindex:
        html = html.replace('<meta name="robots" content="index, follow"/>', "")
    return (html + nav() + crumb_html
            + f'''<main>
<header class="page-head"><div class="wrap">
  <h1>{h1}</h1>
  <p class="lede">{lede}</p>
</div></header>
<section class="section"><div class="wrap"><div class="prose">{prose}</div></div></section>
</main>''' + footer())


def privacy():
    return _page(path="/privacy/",
                 title="Privacy: what hosted Morgenruf stores, and where",
                 description="What the free hosted Morgenruf instance stores, where, for how "
                             "long, and which sub-processors are involved. Self-hosted installs "
                             "answer to their operator.",
                 h1="Privacy",
                 lede="This covers the free hosted instance and this website. If you self-host "
                      "Morgenruf, you are the data controller and this policy does not apply to "
                      "your deployment.",
                 prose=_extract("privacy.html"),
                 trail=[("Home", "/"), ("Privacy", None)])


def terms():
    return _page(path="/terms/",
                 title="Terms: morgenruf.dev and the free hosted instance",
                 description="Terms covering this website and the free hosted Morgenruf instance. "
                             "The software itself is MIT licensed and yours to run on your own "
                             "servers.",
                 h1="Terms",
                 lede="These cover this website and the free hosted instance. The software is MIT licensed, "
                      "and running it yourself is governed by that licence, not by this page.",
                 prose=_extract("terms.html"),
                 trail=[("Home", "/"), ("Terms", None)])


def not_found():
    prose = f'''<p>The page you were after is not here. It may have moved when the site was
rebuilt, or the link may have been wrong to begin with.</p>
<h2 id="the-useful-links">Where you were probably going</h2>
<div class="tiles" style="margin:24px 0">
  <a class="tile" href="/setup/"><h3>Set it up</h3><p>Docker, Kubernetes and the Slack app, in about
  twenty minutes.</p><span class="go">Start here →</span></a>
  <a class="tile" href="/standups/"><h3>Standups</h3><p>What the daily check-in does and how it
  behaves.</p><span class="go">Read →</span></a>
  <a class="tile" href="/support/"><h3>Help</h3><p>Email, issues, discussions and commercial support.</p>
  <span class="go">Get help →</span></a>
</div>
<p>If a link on this site brought you here, that is a bug:
<a href="{REPO}/issues/new/choose">please report it</a>.</p>'''
    return _page(path="/404", title="Page not found on morgenruf.dev",
                 description="That page does not exist, so here are the ones people are usually "
                             "looking for. Morgenruf is an open-source, self-hosted Slack app for "
                             "standups and kudos.",
                 h1="That page does not exist",
                 lede="Here is where most people are heading.",
                 prose=prose, trail=[("Home", "/"), ("Not found", None)], noindex=True)


POSTS = [
    ("/blog/why-i-built-morgenruf/", "Why I built Morgenruf in a Tim Hortons in Kitchener",
     "A Saturday at a Tim Hortons in Kitchener, a monthly SaaS bill, and one line on it: $2.50 per "
     "person per month for a bot that DMs three questions and pastes the answers into a channel. "
     "The post works through how small the core loop really is, what the weekend produced, and "
     "which features went in afterwards because they cost nothing once the foundation existed: "
     "mood tracking, webhooks, CSV export and an MCP server."),
    ("/blog/async-standups-slack-free/", "The 12.5 hour standup: taking a team of ten async in Slack",
     "The arithmetic first: a quarter hour a day is 75 minutes a week per person, and 12.5 hours a "
     "week for a team of ten, most of it spent listening. Then what replaces it. A scheduled DM, "
     "short written answers, one summary in a channel, and the five steps to get there. It ends on "
     "the per-seat maths, which is where the case for async stops being about meetings."),
    ("/blog/standup-questions/", "30 async standup questions, by team",
     "Thirty questions to ask in an async standup, in four sets: engineering teams, remote and "
     "async teams, managers and leads, and cross-functional groups. Each set says what it is for "
     "and when to swap it in, because the three default questions stop working once people answer "
     "them on autopilot."),
    ("/blog/geekbot-vs-morgenruf/", "Geekbot and Morgenruf, compared honestly",
     "A feature table, then the section that matters: where Geekbot wins. Zero operations, a Slack "
     "App Directory listing your IT admin already knows how to approve, years of edge cases, and a "
     "funded team behind it. After that, the parts self-hosting wins, and a straight answer on who "
     "should choose which. If you only read one of these before switching, read this one."),
]


def _posting(href):
    """The BlogPosting JSON-LD a hand-written post carries."""
    html = (ROOT / href.strip("/") / "index.html").read_text()
    found = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema.org",'
                      r'"@type":"BlogPosting".*?)</script>', html, re.S)
    return json.loads(found.group(1))


def _blog_schema():
    """Blog with each post as a BlogPosting, read from the posts' own JSON-LD so
    a headline or date changed on a post reaches the listing on the next build."""
    posts = []
    for href, _title, _blurb in POSTS:
        post = _posting(href)
        posts.append({"@type": "BlogPosting", "headline": post["headline"],
                      "url": SITE + href, "datePublished": post["datePublished"],
                      "dateModified": post["dateModified"],
                      "author": {"@id": post["author"]["@id"]}})
    for p in soro_posts.load():
        posts.append({"@type": "BlogPosting", "headline": p["title"],
                      "url": f"{SITE}/blog/{p['slug']}/", "datePublished": p["published"],
                      "dateModified": p["modified"], "author": {"@id": SITE + "/#anmol-nagpal"}})
    return json.dumps({
        "@context": "https://schema.org", "@type": "Blog", "@id": SITE + "/blog/#blog",
        "name": "Morgenruf blog", "url": SITE + "/blog/", "inLanguage": "en",
        "publisher": {"@id": SITE + "/#organization"}, "blogPost": posts,
    }, separators=(",", ":"), ensure_ascii=False)


PER_PAGE = 9  # three rows of three (Enis, 2026-12-02)


def _all_posts():
    """Every post, newest first: the hand-written long reads and the Soro posts."""
    posts = []
    for href, title, _blurb in POSTS:
        post = _posting(href)
        # The meta description, not the long blurb: the grid cards should be about the same height.
        page = (ROOT / href.strip("/") / "index.html").read_text()
        blurb = html_lib.unescape(re.search(r'<meta name="description" content="([^"]*)"', page)[1])
        image = re.search(r'<meta property="og:image" content="([^"]*)"', page)[1]
        posts.append({"href": href, "title": title, "blurb": blurb, "image": image.removeprefix(SITE),
                      "date": post["datePublished"][:10], "author": post["author"]["name"]})
    author = soro_posts._people()[0]["name"]
    for p in soro_posts.load():
        posts.append({"href": f"/blog/{p['slug']}/", "title": p["title"], "blurb": soro_posts.EXCERPTS.get(p["slug"], p["excerpt"]),
                      "image": p["image"], "date": p["published"], "author": author})
    # Stable sort: posts sharing a day keep the order they are listed in.
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def _page_path(n):
    return "/blog/" if n == 1 else f"/blog/page/{n}/"


def _tile(p, eager=False):
    day = datetime.date.fromisoformat(p["date"])
    # Decorative: the title right under it says the same thing, so alt is empty.
    img = (f'<img class="tile-img" src="{html_lib.escape(p["image"])}" alt="" width="1200" height="630"'
           f' loading="{"eager" if eager else "lazy"}" decoding="async"/>' if p.get("image") else "")
    return (f'<a class="tile" href="{p["href"]}">{img}<p class="tile-meta"><time datetime="{p["date"]}">'
            f'{day:%B} {day.day}, {day.year}</time> · By {html_lib.escape(p["author"])}</p>'
            f'<h2 class="tile-title">{html_lib.escape(p["title"])}</h2><p>{html_lib.escape(p["blurb"])}</p>'
            f'<span class="go">Read the post →</span></a>')


def _pager(n, last):
    if last == 1:
        return ""
    parts = []
    if n > 1:
        parts.append(f'<a href="{_page_path(n - 1)}" rel="prev">← Newer posts</a>')
    for i in range(1, last + 1):
        parts.append(f'<span aria-current="page">{i}</span>' if i == n
                     else f'<a href="{_page_path(i)}">{i}</a>')
    if n < last:
        parts.append(f'<a href="{_page_path(n + 1)}" rel="next">Older posts →</a>')
    return f'<nav class="pager" aria-label="Blog pages">{"".join(parts)}</nav>'


def blog_pages():
    """{output path: renderer} for /blog/ and each /blog/page/N/."""
    count = max(1, -(-len(_all_posts()) // PER_PAGE))
    return {_page_path(n).strip("/") + "/index.html": (lambda n=n: blog_index(n))
            for n in range(1, count + 1)}


def blog_index(n=1):
    posts = _all_posts()
    last = max(1, -(-len(posts) // PER_PAGE))
    tiles = "".join(_tile(p, eager=i < 3) for i, p in enumerate(posts[(n - 1) * PER_PAGE:n * PER_PAGE]))
    # The grid is wider than the prose column, so the prose div closes around it.
    grid = (f'</div><div class="tiles" style="margin:24px 0 8px">{tiles}</div>'
            f'{_pager(n, last)}<div class="prose">')
    if n > 1:
        return _page(path=_page_path(n), title=f"Blog, page {n}: async standups and self-hosting",
                     description=f"Older Morgenruf posts, page {n} of {last}: async standups, "
                                 "self-hosting Slack tools and team rituals.",
                     h1="Writing about async standups and self-hosting",
                     lede=f"Page {n} of {last}, newest first.",
                     prose=grid, trail=[("Home", "/"), ("Blog", "/blog/"), (f"Page {n}", None)])
    prose = f'''<p>Short posts go out most days, on the questions people ask when they are picking a
standup tool. Long reads get written when something is concrete enough to be worth a stranger's
time: a decision with a number behind it, a cost that turned out to be real, or a comparison that
is easier to make in long form than in a table. Newest first.</p>
{grid}
<h2 id="what-gets-written">What gets written here, and what does not</h2>
<p>The subjects are the ones this project keeps running into: async standups and whether they
actually replace the meeting, what self-hosting a small Slack app costs in money and in evenings,
and the parts of building an alternative to per-seat software that turned out harder than expected.
Where a post compares Morgenruf with something people pay for, it says where the paid tool wins,
for the same reason the <a href="/compare/">comparison pages</a> do: a page that claims the
competitor is bad at everything convinces nobody.</p>
<p>What you will not find is a list of the ten best standup bots of the year, or an
announcement dressed as an essay. Releases go in the
<a href="/changelog/">changelog</a>, and how each part of the app behaves is documented on the
<a href="/standups/">standups</a>, <a href="/coffee-chats/">coffee chats</a>,
<a href="/kudos/">kudos</a> and <a href="/celebrations/">celebrations</a> pages rather than being
rewritten here.</p>
<p>New posts are announced in <a href="{REPO}/discussions">GitHub discussions</a>, which is also
where to say that one of them is wrong.</p>'''
    # The short posts come from Soro and are built as pages of their own at
    # /blog/<slug>/ (soro_posts.py). The old /blog/?post=<slug> URLs redirect there.
    return _page(path="/blog/", title="Blog: async standups, self-hosting and team rituals",
                 description="Writing on async standups, self-hosting Slack tools and building an "
                             "open-source alternative to per-seat team software. Short posts and "
                             "long reads.",
                 h1="Writing about async standups and self-hosting",
                 lede="On async standups, self-hosting, and what building the alternative actually "
                      "involves.",
                 prose=prose, trail=[("Home", "/"), ("Blog", None)], schema=[_blog_schema()])
