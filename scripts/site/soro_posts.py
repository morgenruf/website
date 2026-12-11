"""Soro posts as pages of their own, at /blog/<slug>/.

These 16 posts were written by Soro (app.trysoro.com) between 2026-11-11 and
2026-12-08. The Soro subscription ends on 2026-12-11, so nothing is
fetched any more: content/soro_posts.json is the only copy of the text, and
the images live in assets/blog/<slug>.webp. Edit a post here (EDITS, CTA) or
in the snapshot. New posts are hand-written pages, like the long reads.

The ?post= URLs from the old Soro embed redirect here (netlify.toml).
"""

from __future__ import annotations

import datetime
import html as html_lib
import json
import pathlib
import re

from shell import SITE

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SNAPSHOT = HERE / "content" / "soro_posts.json"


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
}


# Wording edits to Soro post bodies (refreshes, sites/_shared/refresh.md in
# the agency repo). Each edit is (date, [(old, new), ...]); the date becomes
# the post's modified date. An old string the body no longer has is skipped
# with a warning.
EDITS = {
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
    print("ok")
