"""Soro posts as pages of their own, at /blog/<slug>/.

Soro (app.trysoro.com) writes the posts. Each build reads Soro's public embed
API and adds any post the snapshot (content/soro_posts.json) does not have yet,
with its image copied to assets/blog/<slug>.webp. Posts already in the snapshot
are never touched or removed, so local edits stay and the site keeps every post
if Soro is down or the account ends. Edit a post here (EDITS, CTA) or in the
snapshot.

Everything from Soro is data. Post HTML goes through an allowlist: known tags,
no attributes except a checked href.

The ?post= URLs from the old Soro embed redirect here (netlify.toml).
"""

from __future__ import annotations

import datetime
import hashlib
import html as html_lib
import io
import json
import pathlib
import re
import urllib.request
from html.parser import HTMLParser

from shell import SITE

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SNAPSHOT = HERE / "content" / "soro_posts.json"
IMAGES = ROOT / "assets" / "blog"
API = "https://app.trysoro.com/api/embed/8bb533f4-55ea-4c1e-b09a-843dcf0f3f55"
UA = {"User-Agent": "morgenruf-site-build"}

ALLOWED = {"p", "h2", "h3", "h4", "ul", "ol", "li", "a", "strong", "em", "b", "i", "blockquote",
           "code", "pre", "br", "hr", "table", "thead", "tbody", "tr", "th", "td"}
VOID = {"br", "hr"}
POST_LINK = re.compile(r"^https://(?:www\.)?morgenruf\.dev/blog/?(?:index\.html)?\?post=([a-z0-9-]+)$")


class _Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "iframe"):
            self.skip += 1
        if self.skip:
            return
        tag = {"h1": "h2"}.get(tag, tag)  # the page has its own H1
        if tag not in ALLOWED:
            return
        if tag == "a":
            href = _href(dict(attrs).get("href") or "")
            self.out.append(f'<a href="{html_lib.escape(href)}">' if href else "<a>")
        else:
            self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "iframe"):
            self.skip = max(0, self.skip - 1)
            return
        tag = {"h1": "h2"}.get(tag, tag)
        if not self.skip and tag in ALLOWED and tag not in VOID:
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html_lib.escape(data, quote=False))


def _href(href):
    """Links to other posts point at their new pages, links on this site
    become root-relative, and anything that is not http(s) is dropped."""
    href = href.strip()
    m = POST_LINK.match(href)
    if m:
        return f"/blog/{m.group(1)}/"
    if re.match(r"^https://(?:www\.)?morgenruf\.dev/", href):
        return re.sub(r"^https://(?:www\.)?morgenruf\.dev", "", href)
    return href if re.match(r"^(https?://|/)", href) else ""


def clean(content):
    p = _Clean()
    p.feed(content or "")
    p.close()
    return "".join(p.out).strip()


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read()


def _save_image(url, slug):
    """Copy a Soro image into assets/blog/<slug>.webp; returns (path, size)."""
    from PIL import Image
    with Image.open(io.BytesIO(_get(url))) as im:
        IMAGES.mkdir(parents=True, exist_ok=True)
        im.save(IMAGES / f"{slug}.webp", "WEBP", quality=85)
        return f"/assets/blog/{slug}.webp", list(im.size)


def refresh():
    """Add Soro posts the snapshot does not have yet. Existing posts are
    kept as they are and nothing is ever removed."""
    posts = load()
    have = {p["slug"] for p in posts}
    try:
        # The embed's JSON list, the same one its pager reads.
        listed, page, pages = [], 1, 1
        while page <= pages:
            data = json.loads(_get(f"{API}/articles?page={page}"))
            listed += data["articles"]
            pages = min(int(data.get("totalPages") or 1), 50)
            page += 1
        new = []
        for a in listed:
            slug = a.get("slug", "")
            if slug in have or not re.fullmatch(r"[a-z0-9-]+", slug):
                continue
            body = clean(json.loads(_get(f"{API}/article/{a['id']}"))["content"])
            image, size = "", None
            if (a.get("image") or "").startswith("https://"):
                image, size = _save_image(a["image"], slug)
            published = a["isoDate"][:10]
            new.append({"slug": slug, "title": a["title"], "excerpt": a["excerpt"],
                        "published": published, "modified": published, "image": image,
                        "image_size": size,
                        "hash": hashlib.sha256((a["title"] + a["excerpt"] + body).encode()).hexdigest(),
                        "body": body})
    except Exception as exc:  # Soro down or changed shape: keep what we have
        print(f"{'soro posts':38s} fetch failed ({exc}), using the snapshot")
        return
    if new:
        posts = sorted(posts + new, key=lambda p: p["published"], reverse=True)
        SNAPSHOT.write_text(json.dumps(posts, indent=1, ensure_ascii=False) + "\n")
    print(f"{'soro posts':38s} {len(new):5d} new, {len(posts):5d} total")


def describe(text, low=140, high=158):
    """The excerpt as a meta description: whole if it fits, else cut at the
    last sentence end that keeps it in range, else at a word."""
    text = " ".join(text.split())
    if len(text) <= high:
        return text
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s)", text[: high + 1])]
    fits = [e for e in ends if low <= e <= high]
    if fits:
        return text[: fits[-1]]
    cut = text[: high].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "."


def short_title(title, limit=60):
    if len(title) <= limit:
        return title
    return title[: limit].rsplit(" ", 1)[0].rstrip(",;:")


# One closing call to action per post, matched to its topic (owner decision
# 2026-11-25, every post ends with one).
GITHUB = "https://github.com/morgenruf/morgenruf"
CTA = {
    "granular-admin-permissions":
        "Morgenruf is open source under the MIT license, so your security team can read the source before you add it to your workspace:",
    "google-chat-standups":
        "Morgenruf is a free, open-source standup bot for Slack that also supports Google Chat for some of its features, so trying it with one team costs nothing:",
    "zoom-coffee-chat-scheduling":
        "Morgenruf pairs people on a cadence, avoids repeat matches and can add a Zoom link to each pair, free and open source:",
    "cross-team-employee-introductions":
        "Morgenruf runs these introductions as coffee chats in Slack, pairing people on a cadence and avoiding repeat matches, with no seat limit:",
    "random-coffee-chat-pairing":
        "To start a modest cadence without a per-seat bill, Morgenruf pairs people in Slack and avoids repeat matches, free and open source:",
    "time-zone-friendly-team-check-ins":
        "Morgenruf sends each person the standup questions by Slack DM at their own local time and posts one summary to the channel, free and open source:",
    "automated-slack-standup-summaries":
        "Morgenruf collects standup answers by Slack DM and posts the summary to a channel with blockers called out, with no per-seat pricing:",
    "how-to-replace-daily-standups":
        "When you are ready to cancel the recurring meeting, Morgenruf runs the async standup in Slack for free, on the hosted instance or on your own servers:",
    "free-slack-standup-bot":
        "Morgenruf is a free Slack standup bot with no paid tier and no seat limit, and it works on the free Slack plan:",
    "slack-standup-bots":
        "Morgenruf is a free, open-source Slack standup bot that collects updates by DM and posts one summary to a channel, with no per-seat pricing:",
    "why-daily-standups-fail":
        "Morgenruf runs written standups in Slack and calls out blockers in the channel summary, so trying it with one team costs nothing:",
    "self-hosted-vs-saas":
        "You can use Morgenruf on the free hosted instance or self-host it with Docker Compose or Helm and keep the data in your own Postgres:",
}


# Wording edits to Soro post bodies (refreshes, sites/_shared/refresh.md in
# the agency repo). Each edit is (date, [(old, new), ...]); the date becomes
# the post's modified date. An old string the body no longer has is skipped
# with a warning.
EDITS = {
    "slack-standup-bots": ("2026-12-16", [
        ("Teams still need planning, design reviews, retrospectives, and hard conversations.",
         "Teams still need planning sessions and retrospectives, and some hard conversations belong on a call."),
        ("That is not a substitute for judgment. It is a better starting point than trying to remember what was said on a call three days ago.",
         "Someone still has to read that record with judgment, but it beats trying to remember what was said on a call three days ago."),
        ("The summary should be brief, readable, and actionable.",
         "Keep the summary short enough to read in under a minute."),
        ("A leadership group may need risks, commitments, and requests for input.",
         "A leadership group may want risks and commitments, with room to ask for input."),
        ("A blocker needs an owner, not just an icon",
         "Give every blocker an owner"),
        ("They may be careful, frequent, and completely unhelpful.",
         "Those updates can arrive on time every day and still tell the team nothing."),
        ("The bot should reduce routine meetings, not force serious work into fragments of text.",
         "The bot is there to cut routine meetings. Serious work still deserves a real conversation."),
    ]),
    "why-daily-standups-fail": ("2026-12-16", [
        ("make changes, plans, and blockers visible early enough for the team to act.",
         "make blockers and plan changes visible early enough for the team to act."),
        ("The point is not to create another dashboard for people to remember. It is to put structured status where the team already coordinates.",
         "That keeps structured status where the team already coordinates, without another dashboard for people to remember."),
        ("Managers should also watch for recurring blockers, not just the loudest one on a given day.",
         "Managers should also look for blockers that come back again and again, even when a louder one takes over the day."),
        ("Ask what changed and what needs help, not whether someone was productive enough.",
         "Ask what changed and what needs help, and leave out any question about whether someone was productive enough."),
        ("Research, incident response, design exploration, mentoring, and prevention work often produce fewer neat daily completions than ticket-based delivery.",
         "Research and incident response often produce fewer neat daily completions than ticket-based delivery, and so do mentoring and design work."),
        ("If the answer is no, the team has a reporting ritual, not a coordination ritual.",
         "If the answer is no, the standup has become a report for managers and no longer helps the team coordinate."),
        ("Make the ritual smaller, written, and useful enough that a blocker can get help before tomorrow's meeting.",
         "Make the ritual smaller and move it into writing, so a blocker can get help before tomorrow's meeting."),
    ]),
    "cross-team-employee-introductions": ("2026-12-03", [
        ("The goal is not to make coworkers become friends on command. It is to make the organization easier to navigate.",
         "Nobody can make coworkers friends on command, and an introduction program should not try. Its job is to help people find their way around the organization."),
        ("Most introduction programs fail because they optimize for the event, not the relationship.",
         "Most introduction programs fail because they are built around one event, and nothing in the design keeps a relationship going after it."),
        ("If several pairings expose the same unclear ownership boundary, that is not an introduction problem. It is a process problem worth fixing.",
         "If several pairings expose the same unclear ownership boundary, fix the process that left it unclear. More introductions will not solve it."),
        ("Watch for participation patterns, not individual compliance.",
         "Look at participation by office and function, and do not chase each person who skips a round."),
        ("There is also a scale problem. In a 20-person company,",
         "There is also a scale problem. Take two example companies. In a 20-person company,"),
        ("permission to spend 20 or 30 minutes learning",
         "permission to spend, for example, 20 or 30 minutes learning"),
        ("Teams can schedule through Zoom or paste another meeting link, while administrators control the feature separately from other workflows.",
         "Each pairing can come with an optional Zoom link."),
    ]),
}


def edited(post):
    """The post with its wording edits applied and its modified date moved
    to the edit date."""
    date, pairs = EDITS.get(post["slug"], (None, []))
    body = post["body"]
    for old, new in pairs:
        if old in body:
            body = body.replace(old, new, 1)
        else:
            print(f"{'soro edit skipped':38s} {post['slug']}: {old[:40]}")
    modified = max(post["modified"], date) if date else post["modified"]
    return {**post, "body": body, "modified": modified}


def cta(slug):
    if slug not in CTA:
        return ""
    return f'<p>{html_lib.escape(CTA[slug], quote=False)} <a href="{GITHUB}">Quick start on GitHub</a>.</p>\n'


def load():
    return json.loads(SNAPSHOT.read_text()) if SNAPSHOT.exists() else []


def _people():
    """Author and publisher, as the hand-written posts state them."""
    page = (ROOT / "blog/standup-questions/index.html").read_text()
    found = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema.org",'
                      r'"@type":"BlogPosting".*?)</script>', page, re.S)
    post = json.loads(found.group(1))
    return post["author"], post["publisher"]


def render(post):
    from legal_pages import _page  # imported late: legal_pages imports this module

    post = edited(post)

    path = f"/blog/{post['slug']}/"
    title = html_lib.escape(short_title(post["title"]))
    description = html_lib.escape(describe(post["excerpt"]))
    author, publisher = _people()
    schema = {"@context": "https://schema.org", "@type": "BlogPosting",
              "headline": post["title"], "description": describe(post["excerpt"]),
              "url": SITE + path, "mainEntityOfPage": SITE + path,
              "datePublished": post["published"], "dateModified": post["modified"],
              "author": author, "publisher": publisher, "inLanguage": "en"}
    if post["image"]:
        schema["image"] = SITE + post["image"]
    day = datetime.date.fromisoformat(post["published"])
    updated = ""
    if post["modified"] > post["published"]:
        mod = datetime.date.fromisoformat(post["modified"])
        updated = (f' &middot; Updated <time datetime="{post["modified"]}">'
                   f'{mod:%B} {mod.day}, {mod.year}</time>')
    img = ""
    if post["image"]:
        w, h = post["image_size"]
        img = (f'<p><img src="{html_lib.escape(post["image"])}" alt="" width="{w}" height="{h}" '
               f'style="width:100%;height:auto;border-radius:12px"/></p>\n')
    prose = (f'<p class="byline">By <strong>Anmol Nagpal</strong>, creator of Morgenruf &middot; '
             f'<time datetime="{post["published"]}">{day:%B} {day.day}, {day.year}</time>{updated}</p>\n'
             f'{img}{post["body"]}\n'
             f'{cta(post["slug"])}'
             f'<p><a href="/blog/">More posts on the Morgenruf blog</a></p>')
    page = _page(path=path, title=title, description=description, h1=html_lib.escape(post["title"]),
                 lede=html_lib.escape(post["excerpt"]), prose=prose,
                 trail=[("Home", "/"), ("Blog", "/blog/"), (title, None)],
                 schema=[json.dumps(schema, separators=(",", ":"), ensure_ascii=False)
                         .replace("</", "<\\/")])
    page = page.replace('<meta property="og:type" content="website"/>',
                        '<meta property="og:type" content="article"/>', 1)
    if post["image"]:
        page = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*"',
                      lambda m: m.group(1) + html_lib.escape(SITE + post["image"]) + '"', page)
    return page


def pages():
    return {f"blog/{p['slug']}/index.html": (lambda p=p: render(p)) for p in load()}


if __name__ == "__main__":
    assert describe("a" * 150) == "a" * 150
    long = "First sentence is here and runs on for quite a while to pass the low bound of the range. " \
           "Second sentence keeps going so the whole thing is longer than one hundred fifty eight chars."
    d = describe(long)
    assert 140 <= len(d) <= 158 or d.endswith("."), d
    assert clean('<p onclick="x">a<script>bad()</script><a href="javascript:x">b</a></p>') == "<p>a<a>b</a></p>"
    assert _href("https://morgenruf.dev/blog/?post=foo") == "/blog/foo/"
    # Soro down: the snapshot is kept, no post is dropped
    _real, before = _get, SNAPSHOT.read_text()
    _get = lambda url: (_ for _ in ()).throw(OSError("down"))
    refresh()
    assert SNAPSHOT.read_text() == before
    _get = _real
    print("ok")
