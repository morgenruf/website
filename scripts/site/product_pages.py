"""A page per module.

The home page has to sell three things at once, so it says a little about each.
These pages say everything about one, which is also what somebody searching for
"slack coffee chat bot" is looking for.
"""

from __future__ import annotations

import pathlib

import diagrams

from shell import (CTA_NOTE, INSTALL, REPO, SLACK_MARK, breadcrumbs, cta_band, definition, faq,
                   footer, head, nav, webpage_schema)


def page(*, path, title, description, h1, lede, body, hero="", schema=(), trail=(), current="",
         define="", reviewed=None):
    crumb_html, crumb_schema = breadcrumbs(trail)
    schemas = list(schema) + ([crumb_schema] if crumb_schema else []) + [webpage_schema(path, title, reviewed)]
    return (head(title=title, description=description, path=path, schema=schemas)
            + nav(current) + crumb_html
            + f'''<main>
<header class="page-head"><div class="wrap"><div class="head-in">
  <div>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
    <div class="head-cta">
      <a class="btn btn-sun" href="{INSTALL}">{SLACK_MARK}Add to Slack</a>
      <a class="btn btn-line" href="/setup/">Self-host in about 20 minutes</a>
    </div>
    {CTA_NOTE}
  </div>
  <div>{hero}</div>
</div></div></header>
{definition(define, reviewed) if define else ""}{body}
</main>''' + cta_band() + footer())


_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent  # the site root


def shot(src, alt, caption, w=None, h=None, lazy=True):
    """Width and height come from the file, so the space is reserved correctly.

    A WebP copy sits beside every screenshot and is offered first. The one
    screenshot in a page header is the largest thing on screen when the page
    loads, so it is fetched eagerly and early instead of lazily."""
    if w is None or h is None:
        try:
            from PIL import Image
            import pathlib as _p
            with Image.open(_p.Path(__file__).resolve().parent.parent.parent / src.lstrip("/")) as im:
                w, h = im.size
        except Exception:
            w, h = 1100, 700
    load = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    webp = src.rsplit(".", 1)[0] + ".webp"
    # Screenshots sit behind a 30-day cache, so a replaced one needs a new URL.
    from shell import asset
    small = src.rsplit(".", 1)[0] + "-720.webp"
    srcset = asset(webp)
    if w > 720 and (_ROOT / small.lstrip("/")).exists():
        srcset = f'{asset(small)} 720w, {asset(webp)} {w}w" sizes="(max-width: 980px) 100vw, 700px'
    return (f'<div class="shot"><picture><source srcset="{srcset}" type="image/webp"/>'
            f'<img src="{asset(src)}" width="{w}" height="{h}" {load} alt="{alt}"/></picture></div>'
            f'<p class="shot-cap">{caption}</p>')


STANDUP_FAQ = [
    ("What time does it ask people?",
     "Whatever hour you set, in each person's own timezone. A team across four continents gets asked "
     "at a sensible local hour rather than yours."),
    ("Can we have more than one standup?",
     "As many as you like, each with its own channel, schedule, questions and participants. A morning "
     "engineering call and a Tuesday design sync can run as two separate standups."),
    ("What happens when somebody is on leave?",
     "They are skipped until they are back. Leave is set from the Slack App Home or the dashboard, and "
     "nobody on leave counts against the completion figure."),
    ("Can people edit an answer after sending it?",
     "Within a window you choose: until the report posts, for four hours, or indefinitely."),
    ("What does the summary look like?",
     "One message in your channel, grouped by person or by question, with blockers pulled out. It can "
     "post in a thread to keep the channel quiet, and can go to a different channel from the one the "
     "questions came from."),
    ("Does it chase people who have not answered?",
     "If you want it to. A nudge goes as a private DM a set number of minutes before the report "
     "posts, to the people who have not filed, and to nobody else."),
]


def standups():
    body = f'''<section class="section"><div class="wrap">
  <div class="mod" style="border-top:0">
    <div class="mod-copy">
      <span class="tag tag-standup">How it works</span>
      <h2 id="questions-arrive-as-a-direct-message">Questions arrive as a direct message</h2>
      <p class="lede">At the hour you choose, each person gets a DM with your questions. They answer
      in their own time. When the window closes, one formatted summary goes to the channel.</p>
      <ul>
        <li>Your own questions, in your own words</li>
        <li>Answers in a thread or the channel, grouped by person or by question</li>
        <li>Blockers highlighted so they are not buried in paragraph three</li>
        <li>A private nudge for whoever has not filed yet</li>
        <li>An optional mood check alongside the questions, to spot a rough week early</li>
      </ul>
    </div>
    <div>{shot("/screenshots/standup-summary.jpg", "The standup summary in Slack: who is blocked at the top, then each person's answers", "One summary in the channel, with blockers pulled to the top.")}</div>
  </div>

  <div class="mod">
    <div class="mod-copy">
      <span class="tag tag-standup">Every morning</span>
      <h2 id="the-page-you-check-with-your-coffee">The page you check with your coffee</h2>
      <p class="lede">Who has answered, who is still to file, and who is blocked, on one screen. The
      blocked list is the point: it is the thing a standup exists to surface and the thing a
      transcript buries.</p>
      <ul>
        <li>Counts that reconcile: expected, answered, waiting, blocked</li>
        <li>Recent recognition, so the good news is not only in a channel nobody scrolled</li>
        <li>When the next coffee chat round goes out, and whether it is overdue</li>
      </ul>
    </div>
    <div>{shot("/screenshots/today.jpg", "The Today page: this morning's answers with each person's mood, one marked blocked, and who is still to answer", "Today, for a team of eight.")}</div>
  </div>
</div></section>

<section class="section"><div class="wrap"><div class="prose">
''' + diagrams.standup_flow() + '''
<h2 id="the-things-that-decide-whether-a-standup-survives">The things that decide whether a standup survives</h2>
<p>Most async standup tools do the same first ten percent. What separates one that a team still uses
in six months is the handling of ordinary human situations. The same list is worked through against
a hosted tool in the <a href="/geekbot-alternative/">Geekbot alternative</a> comparison.</p>
<ul>
  <li><strong>Timezones per person.</strong> Not per workspace. A 9:30 standup in Toronto is 19:00 in
  Kolkata, and a tool that asks at 19:00 gets ignored.</li>
  <li><strong>Leave.</strong> Somebody on holiday should not receive a message, and should not drag
  the completion rate down while they are gone.</li>
  <li><strong>Edits.</strong> People send too early and remember something a minute later.</li>
  <li><strong>Silence.</strong> A private reminder works. A public callout breeds resentment.</li>
  <li><strong>Knowing it is working.</strong> Fourteen days of completion on the card, with a badge
  when it starts slipping, so you find out before the habit dies.</li>
</ul>
<p>Teams that still meet every morning can read <a href="/blog/how-to-replace-daily-standups/">how
to replace daily standups without more meetings</a>, which covers a short switch-over and then cancelling the recurring call.</p>

<h2 id="what-you-can-do-with-the-answers">What you can do with the answers</h2>
<ul>
  <li><strong>A digest email</strong> per standup, to a lead who does not live in Slack.</li>
  <li><strong>Signed webhooks</strong> on every completed standup, and from automation rules when
  a blocker comes up or participation drops.</li>
  <li><strong>Automation rules</strong>: if nobody has answered by ten, post in another channel.</li>
  <li><strong>Ask an assistant.</strong> The MCP server lets Claude or Cursor answer questions like
  "who has been blocked on the same thing for days" against your own history.</li>
  <li><strong>CSV export</strong>, because it is your data.</li>
  <li><strong>Read them next to recognition.</strong> <a href="/insights/">Insights</a> asks the
  questions that need standup answers and kudos at the same time.</li>
</ul>
<p>If the reason you are here is the per-seat bill, <a href="/blog/async-standups-slack-free/">the
write-up on running async standups in Slack for free</a> is the shorter version of this page.</p>
</div></div></section>
'''
    faq_html, faq_schema = faq(STANDUP_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="about-standups">About standups</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/standups/",
        title="Async standups in Slack, free or self-hosted",
        description="Async daily standups in Slack: your own questions, per-person timezones, "
                    "blockers highlighted, and one summary in the channel. Open source and "
                    "self-hosted.",
        h1="Async standups that survive contact with a real team",
        lede="Morgenruf asks each person in a DM at a sensible local hour. One summary lands in the "
             "channel. Nobody sits in a call to hear what they could have read.",
        body=body, schema=[faq_schema],
        hero=shot("/screenshots/today.jpg", "The Today page: this morning's answers with each person's mood, one marked blocked, and who is still to answer", "Today, for a team of eight.", lazy=False),
        trail=[("Home", "/"), ("Standups", None)], current="/standups/",
        define='Morgenruf is a free, open-source (MIT) Slack app for async standups. It asks each person your questions by DM at their own local hour and posts one summary to the channel, with blockers pulled out. It runs free on a hosted instance CloudDrove operates, or on your own servers, and also handles coffee chats and kudos.')


CONNECT_FAQ = [
    ("How does it pick who meets whom?",
     "It avoids whoever you met last, and keeps avoiding them until everyone in the pool has been "
     "met once. With an odd number, one group of three forms so nobody sits out."),
    ("Can we have groups of three or four?",
     "Group size runs from two to eight. A remainder of two or more forms its own group rather than "
     "being folded into a larger one, so ten people in fours are four, four and two."),
    ("How does the pair agree on a time?",
     "The introduction offers hours that fall inside both people's working days, and each presses a "
     "button. When they both pick the same hour, that is the meeting. Nobody's calendar is read, and "
     "the message says so rather than pretending otherwise."),
    ("Does it create the meeting?",
     "With Zoom connected, yes: the meeting is created at the agreed hour on the account of whoever "
     "in the pair linked theirs. Otherwise the programme's own room link is used, or none at all."),
    ("What if somebody does not want to be matched this round?",
     "They can skip a round or pause entirely from the Slack App Home, and ask for a different match "
     "once per round. None of that needs an admin."),
    ("How do we know if it is working?",
     "The round closes by asking whether the pair met, and the answer is recorded four ways: met, did "
     "not meet, never replied, and never delivered. The last one is our bug, not their behaviour, and "
     "folding it into 'did not meet' would blame the wrong party."),
]


def coffee_chats():
    body = f'''<section class="section"><div class="wrap">
  <div class="mod" style="border-top:0">
    <div class="mod-copy">
      <span class="tag tag-connect">How it works</span>
      <h2 id="pick-a-channel-and-a-cadence">Pick a channel and a cadence</h2>
      <p class="lede">Everyone in the channel goes in the pool. On the day, they are paired and
      introduced in a group message with an opener, and the round closes by asking whether they
      actually met.</p>
      <ul>
        <li>Never repeats a pairing until everyone has met</li>
        <li>Groups of two to eight, with a sensible remainder</li>
        <li>An icebreaker, so the first message is not "hi"</li>
        <li>One quiet nudge on day three if nothing has happened</li>
      </ul>
    </div>
    <div>{shot("/screenshots/coffee-chat-intro.jpg", "The coffee chat introduction in Slack: who was matched, a starter question, and hours that suit both timezones", "The introduction each pair gets, previewed live as you change the settings.")}</div>
  </div>
</div></section>

<section class="section"><div class="wrap"><div class="prose">
''' + diagrams.pairing_flow() + '''
<h2 id="the-part-most-pairing-tools-leave-out">The part most pairing tools leave out</h2>
<p>Two people get introduced, say "we should find a time", and never do. The introduction has to
carry the meeting or the meeting does not happen. Where a hosted product still wins on this is set
out in <a href="/donut-alternative/">Donut for Slack alternatives</a>.</p>
<ul>
  <li><strong>Hours that suit both.</strong> Each person's working day comes from their Slack
  timezone. The suggestions are the overlap, not your convenience.</li>
  <li><strong>A button, not a negotiation.</strong> They both press an hour. Matching presses make
  the meeting.</li>
  <li><strong>Zoom books it</strong> at that hour, on the account of whoever linked theirs. Linking
  is per person, from the message, and revoking affects nobody else.</li>
  <li><strong>Honest wording.</strong> The message says nobody has checked your calendars, because
  nobody has. Implying otherwise would be worse than offering nothing.</li>
</ul>
<p><a href="/blog/random-coffee-chat-pairing/">The post on random coffee chat pairing</a> helps you
decide who gets matched and how often, before the first round goes out.</p>

<h2 id="working-hours-matching-and-when-to-leave-it-off">Working hours matching, and when to leave it off</h2>
<p>There is a switch for requiring an hour of overlap between two people's working days. It is off
by default, and worth leaving off for a team spread very wide: a nine-to-five in Toronto and one in
Kolkata share no hours at all, so turning it on stops them being matched entirely. A tool that
silently matched nobody would look broken, so this one tells you what the setting does before you
turn it on.</p>

<h2 id="where-people-manage-their-own-participation">Where people manage their own participation</h2>
<p>From the Morgenruf tab in Slack, which is where people look. Pause, skip a round, snooze for a
fortnight, ask for a different match, connect or disconnect Zoom. It is the same tab where somebody
sets leave for <a href="/standups/">a standup</a> or checks what is left of their
<a href="/kudos/">kudos allowance</a>. An admin can see who is in the pool and why somebody is not,
which is the question the attendance table exists to answer.</p>
<p>Birthdays and work anniversaries come from the same app: the
<a href="/celebrations/">Slack birthday bot</a> posts them in a channel you pick.</p>
</div></div></section>
'''
    faq_html, faq_schema = faq(CONNECT_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="about-coffee-chats">About coffee chats</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/coffee-chats/",
        title="Slack coffee chat bot: random pairings, free or self-hosted",
        description="Pair people from a Slack channel on a cadence, avoid repeat matches, suggest "
                    "hours that suit both timezones, and let Zoom book the meeting. Self-hosted.",
        h1="Introduce the people who never talk",
        lede="Random pairings from a channel, on a cadence, that end in an actual meeting rather than "
             "two people agreeing they should find a time.",
        body=body, schema=[faq_schema],
        hero=shot("/screenshots/coffee-chat-intro.jpg", "The coffee chat introduction in Slack: who was matched, a starter question, and hours that suit both timezones", "The introduction each pair gets.", lazy=False),
        trail=[("Home", "/"), ("Coffee chats", None)], current="/coffee-chats/",
        define='Morgenruf is a free, open-source (MIT) Slack app that runs random coffee chats. It pairs people from a channel on a cadence, avoids repeat matches, suggests hours that suit both timezones and can book the Zoom meeting. It runs on a free hosted instance or on your own servers, alongside async standups and kudos.')


KUDOS_FAQ = [
    ("How many can each person give?",
     "You choose. Five a day is a sensible default. Unused ones do not carry over, which is the "
     "entire mechanic: a budget that resets is what makes people spend it."),
    ("When does the allowance reset?",
     "Midnight in each person's own timezone, not yours. Somebody in Sydney should not get a fresh "
     "allowance in the middle of their afternoon."),
    ("Can we use our own emoji?",
     "Yes. Pick any emoji in your workspace as the token. The Morgenruf icon can be imported as a "
     "custom emoji and the bot picks it up on its own, falling back gracefully if it is ever removed."),
    ("Is there a leaderboard?",
     "Two: who is recognised, and who does the recognising. The second is the one worth watching, "
     "because a recognition habit dies when the givers stop."),
    ("Can somebody give themselves kudos?",
     "No."),
]


def kudos():
    body = f'''<section class="section"><div class="wrap">
  <div class="mod" style="border-top:0">
    <div class="mod-copy">
      <span class="tag tag-kudos">How it works</span>
      <h2 id="a-daily-budget-not-an-applause-button">A daily budget, not an applause button</h2>
      <p class="lede">Everyone gets a handful of tokens a day. Give one by reacting to a message with
      the kudos emoji, by pressing Give kudos on the Home tab, or with a DM or slash command. It posts
      publicly with the reason. What is not spent is gone at midnight.</p>
      <ul>
        <li>React with the emoji to thank someone for a message, nothing to type</li>
        <li>A Give kudos button: pick a person, say why, send</li>
        <li>Your own token: any emoji in your workspace</li>
        <li>Resets at midnight in each person's own timezone</li>
        <li>Leaderboards for giving as well as receiving</li>
        <li>Everything stored in your database, exportable as CSV</li>
      </ul>
    </div>
    <div>{shot("/screenshots/kudos-leaderboards.jpg", "Kudos leaderboards: who was recognised most, and who recognises others most", "Who gets thanked, and who does the thanking.")}</div>
  </div>
</div></section>

<section class="section"><div class="wrap"><div class="prose">
''' + diagrams.allowance() + '''
<h2 id="why-scarcity-is-the-whole-design">Why scarcity is the whole design</h2>
<p>Unlimited praise is worth nothing. If everybody can thank everybody all day, the messages become
noise and people stop reading them. A small daily budget that disappears at midnight does two useful
things: it makes each one mean something, and it creates a mild pressure to spend them, which is
what gets somebody to notice the quiet colleague who fixed the build. Midnight is read per person,
the same way <a href="/standups/">a standup</a> works out when to ask.</p>

<h2 id="setting-up-kudos">How do you set up kudos in Slack?</h2>
<ol>
  <li>Open Kudos in the Morgenruf dashboard. It is on from the start (coffee chats and
  celebrations are the modules that start off), and an admin can switch it off there.</li>
  <li>Pick the token: any emoji in your workspace, including a custom one.</li>
  <li>Set the daily allowance.</li>
  <li>People give one by reacting to a teammate's message with the kudos emoji, by pressing
  <strong>Give kudos</strong> on the Morgenruf Home tab, or with <code>/kudos @teammate a reason</code>
  or a DM. It posts publicly with the reason. Reactions count in channels Morgenruf has been
  invited to.</li>
</ol>

<h2 id="kudos-without-commands">Kudos for people who will never type a command</h2>
<p>Schools, shops and teams outside engineering do not want to learn slash commands. The emoji
reaction needs nothing new: if you can react to a message, you can give kudos, and the person gets
it with a link to what they were thanked for. The Give kudos button covers the rest: a short form
with a person picker and a box for the reason.</p>

<h2 id="choosing-the-allowance">Choosing the daily allowance</h2>
<p>Five a day is a sensible place to start. Fewer makes each one weigh more; more makes it easier to
thank the small things. Watch the givers leaderboard for a few weeks: if most people run out before
lunch, raise it, and if hardly anyone spends more than one, lower it. The number matters less than
the reset, because a budget that disappears at midnight is what gets it spent.</p>

<h2 id="what-it-is-not">What it is not</h2>
<p>There is no points store, no gift card catalogue, no vendor taking a cut of a reward budget.
Recognition here is a message to a channel and a number in a leaderboard. If your programme needs
prizes, this is the wrong tool and an honest answer now saves you a migration later.
<a href="/heytaco-alternative/">HeyTaco alternatives</a> is where that trade is spelled out.
Birthdays and work anniversaries are a separate module, the
<a href="/celebrations/">Slack birthday bot</a>.</p>

<h2 id="reading-the-room">Reading the room</h2>
<p>Recognition data is only interesting next to something else, which is why it feeds
<a href="/insights/">Insights</a>: somebody who answers every standup and has never been thanked is
visible in a way neither dataset shows alone.</p>
</div></div></section>
'''
    faq_html, faq_schema = faq(KUDOS_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="about-kudos">About kudos</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/kudos/",
        title="Slack kudos bot: free peer recognition, daily allowance",
        description="Free Slack kudos bot: peers give thanks with any emoji, a daily allowance that "
                    "resets at local midnight, and leaderboards for giving. Hosted or self-hosted.",
        h1="Praise that means something because it runs out",
        lede="A handful of tokens a day each, given publicly with a reason, gone at midnight if "
             "unspent.",
        body=body, schema=[faq_schema],
        hero=shot("/screenshots/kudos-slack.jpg", "A kudos post in Slack naming the person and quoting the reason", "The thank-you lands in the channel, reason and all.", lazy=False),
        trail=[("Home", "/"), ("Kudos", None)], current="/kudos/",
        define='Morgenruf is a free, open-source (MIT) Slack app whose kudos module gives everyone a small daily allowance of recognition tokens, in any emoji you choose, that resets at midnight in their own timezone. It runs on a free hosted instance or on your own servers, alongside async standups and coffee chats.')


INSIGHTS_FAQ = [
    ("What does Insights actually look at?",
     "Two datasets at once. Standup answers on their own tell you who is blocked today; kudos on "
     "their own tell you who was thanked. Together they answer questions neither can: who is "
     "contributing and going unrecognised, and which blocker has been in someone's answers for days."),
    ("Is this surveillance?",
     "It is the same information already in your channel, counted. It does not read messages it was "
     "not sent, does not score people, and does not produce a ranking of who is 'productive'. If you "
     "want a tool that tells you who to performance-manage, this is not it."),
    ("Can I turn it off?",
     "Yes. Insights is a module like the others and can be switched off per workspace, at which point "
     "it stops running and leaves the sidebar."),
]


def insights():
    body = '''<section class="section"><div class="wrap"><div class="prose">
''' + diagrams.standup_flow("Where the data comes from: the answers each morning, which Insights then reads across days.") + '''
<h2 id="two-questions-worth-asking">Two questions worth asking</h2>
<p>Most dashboards count things you already knew. These two need two datasets at once, which is the
only reason to have <a href="/standups/">standups</a> and <a href="/kudos/">kudos</a> in one app
rather than two subscriptions.</p>

<h3>Who has been blocked on the same thing for days?</h3>
<p>A blocker in today's standup is normal. The same blocker in five consecutive answers is a
different thing, and it is invisible in a channel where each day scrolls away. Insights groups
repeated blockers by person and by how long they have persisted.</p>

<h3>Who answers every standup and is thanked by nobody?</h3>
<p>Recognition data is skewed towards visible work. Somebody who files every morning, unblocks other
people, and never gets a kudo is a retention risk that neither dataset shows on its own.</p>

<h2 id="an-example">What that looks like in practice</h2>
<p>An illustration rather than a screenshot. Say someone has written "waiting on the staging
database" in five standups running. Each morning on its own reads as normal, and each one scrolls
away. Across the week it is one blocker nobody has cleared, which is the pattern Insights groups by
person and by how long it has lasted. The same goes for somebody who has filed every morning for a
month, unblocked two colleagues in their answers, and appears nowhere in the kudos leaderboard.</p>

<h2 id="what-it-deliberately-does-not-do">What it deliberately does not do</h2>
<ul>
  <li>No productivity score, and no ranking of people by output.</li>
  <li>No reading of messages it was not sent.</li>
  <li>No exporting your team's answers anywhere. It reads your database and stops there.</li>
</ul>
<p>It can be switched off per workspace like any other module. Paying two vendors per seat to get one
answer of this kind is most of <a href="/blog/why-i-built-morgenruf/">why this was built in the first
place</a>.</p>
</div></div></section>
'''
    faq_html, faq_schema = faq(INSIGHTS_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="about-insights">About insights</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/insights/",
        title="Standup analytics: stale blockers and unthanked work",
        description="Questions that need two datasets at once: blockers nobody has cleared in days, "
                    "and people who answer every standup and are thanked by nobody. No scores.",
        h1="The questions that need two datasets",
        lede="Standups tell you who is blocked. Kudos tell you who was thanked. Together they tell "
             "you something neither can on its own.",
        body=body, schema=[faq_schema],
        hero=shot("/screenshots/insights.jpg", "Insights: a teammate filing standups with no recognition, and a blocker repeated for three days", "Who shows up without thanks, and which blockers keep coming back.", lazy=False),
        trail=[("Home", "/"), ("Insights", None)], current="/insights/",
        define='Morgenruf Insights reads standup answers and kudos together, to show blockers nobody has cleared in days and people who contribute every morning without being thanked. It is part of Morgenruf, a free, open-source (MIT) Slack app for standups, coffee chats and kudos, hosted free or self-hosted.')


def slack_window(title, messages):
    """A Slack window rebuilt in markup, in the same style as the homepage.
    Each message is (time, html). Celebrations has no screenshot yet, and
    markup keeps any real workspace's names off the page."""
    body = "".join(
        f'''<div class="msg">
  <img class="av" src="/icon-68.png" alt="" width="34" height="34"/>
  <div><div class="msg-who">Morgenruf <small>APP</small> <time>{time}</time></div>
  <div class="msg-text">{text}</div></div>
</div>''' for time, text in messages)
    return (f'<div class="slack"><div class="slack-top"><span class="slack-dots">'
            f'<i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i>'
            f'<i style="background:#28C840"></i></span> {title}</div>'
            f'<div class="slack-body">{body}</div></div>')


# The 🎉 the bot adds under each post, drawn like a Slack reaction.
REACTION = ('<div class="slack-btns"><span class="slack-btn" style="border-radius:999px;'
            'padding:3px 10px;font-weight:600">🎉 1</span></div>')

# Message texts are the ones the app sends, word for word (design doc,
# section 7, and app/tests/test_celebrations.py checks them).
FRIDAY = [
    ("09:00", "🎂 Tomorrow is <strong>@Priya</strong>'s birthday!<br/>"
              "Off for the weekend, so let's celebrate early. 🎈" + REACTION),
    ("09:00", "🎉 Today is <strong>@Tom</strong>'s 3-year work anniversary!<br/>"
              "Thanks for three great years, Tom. 🙌" + REACTION),
]
WEEKDAY = [
    ("09:00", "🎂 Today is a birthday double: <strong>@Priya</strong> and <strong>@Tom</strong>!<br/>"
              "Wishing you both a lovely day. 💛" + REACTION),
    ("09:00", "🎉 Today is <strong>@Tom</strong>'s first work anniversary! 🥳<br/>"
              "One year already. Thanks for everything, Tom." + REACTION),
]
ASK = [
    ("09:00", "👋 Hi Priya! Your team celebrates birthdays and work anniversaries in "
              "<strong>#celebrations</strong>.<br/><br/>Add yours so nobody misses it. Only day "
              "and month are kept."
              '<div class="slack-btns"><span class="slack-btn primary">Add my dates</span>'
              '<span class="slack-btn">Skip me</span></div>'),
]


CELEBRATIONS_FAQ = [
    ("How do I get a birthday bot in Slack?",
     "Follow the five steps under \"Set up a Slack birthday bot\" above. Once Celebrations is on, "
     "birthdays and work anniversaries post in your channel at 09:00, or whatever time you set."),
    ("Does Slack show birthdays?",
     "No. Slack has no birthday field. Its profile celebrations, available on all plans once the "
     "Start date profile field is filled in, show hire dates and work anniversaries in a member's "
     "profile for a few days around the date, and post nothing in a channel. Morgenruf keeps the "
     "birthday (day and month) and start date in its own member profile and posts both in a "
     "channel."),
    ("Is there a free Slack birthday bot?",
     "Yes. Morgenruf is free on the hosted instance at any team size, with no paid tier, and MIT "
     "licensed if you want to run it on your own servers."),
    ("Does it work on the free Slack plan?",
     "Yes. Morgenruf works on the free Slack plan."),
    ("Can it send a reminder before a birthday?",
     "No. It posts in the channel on the day, or the working day before when the date is a day "
     "off, and sends nobody a private heads-up first. The Celebrations page in the dashboard lists "
     "the next 30 days and the day each one will be posted."),
    ("Does it do work anniversaries as well as birthdays?",
     "Yes. Anniversaries are counted from each person's start date, so the post says how many "
     "years it has been. A start date less than a year ago is skipped. Either kind can be switched "
     "off on its own."),
    ("What happens when a birthday falls on a weekend or a holiday?",
     "It is posted on the last working day before it. With a Monday to Friday week, Friday posts "
     "\"Tomorrow is...\" for a Saturday and \"On Sunday it's...\" for a Sunday. The working days "
     "and the holiday list are yours to set, so a Sunday to Thursday week works too."),
    ("Does anyone have to give their birth year?",
     "No. Only the day and month are stored. There is no field for a year, and a full date in an "
     "imported file has its year dropped before it is saved."),
    ("Can someone opt out?",
     "Yes, with one checkbox: \"Don't celebrate me publicly\" in their profile, or \"Skip me\" on "
     "the message that asks for dates. Their dates stay on file and nothing is posted about them."),
    ("Can HR add everyone's dates at once?",
     "Yes. A workspace admin can import a CSV of email, birthday and start date, exported from the "
     "HR tool. It shows matched, unmatched and invalid rows before anything is saved, and does not "
     "overwrite dates a person entered themselves unless the admin ticks overwrite."),
    ("Can we change the wording of the messages?",
     "Not in this version. The text is fixed, short and the same for everyone, with names as "
     "mentions and no pronouns, since the profile does not store them."),
    ("Does it cost anything?",
     "No. Celebrations is part of Morgenruf, which is free on the hosted instance at any team size, "
     "and MIT licensed if you would rather run it on your own servers."),
]


def celebrations():
    body = f'''<section class="section"><div class="wrap">
  <div class="mod" style="border-top:0">
    <div class="mod-copy">
      <span class="tag tag-people">How it works</span>
      <h2 id="a-post-in-the-channel-on-the-day">A post in the channel, on the day</h2>
      <p class="lede">Pick a channel, a timezone and a time. Each working morning, Morgenruf posts
      whoever has a birthday or a work anniversary, and adds a 🎉 so the rest of the team can pile
      on.</p>
      <ul>
        <li>Birthdays and work anniversaries, each on or off</li>
        <li>One post per kind per day: two birthdays are one birthday double</li>
        <li>Anniversaries count the years; under a year is skipped</li>
        <li>Its own timezone and post time, 09:00 unless you change it</li>
        <li>Around your working days and your company holiday list</li>
      </ul>
      <p>Messages are short and the same for everyone. Names are mentions, and there are no
      pronouns, because the profile does not store them. Three or more birthdays on one day are
      listed together, with "Happy birthday to all of you". A 29 February birthday is celebrated on
      28 February in other years.</p>
    </div>
    <div>{slack_window("#celebrations, on a Tuesday", WEEKDAY)}</div>
  </div>
</div></section>

<section class="section"><div class="wrap"><div class="prose">
''' + shot("/screenshots/celebrations.jpg", "Coming up: two birthdays and two work anniversaries, one posted early on Friday", "The next 30 days, and the day each one is posted.") + diagrams.celebration_week() + '''
<h2 id="working-days-and-holidays">Working days and company holidays</h2>
<p>A birthday on a Saturday posted on the Saturday is a birthday nobody sees. So whoever runs
Celebrations sets the working days (Monday to Friday by default, Sunday to Thursday, or any other
week) and keeps a list of company holidays, typed in or imported as <code>date,name</code>. Morgenruf
does not ship a holiday calendar of its own: your list is the only source, so it matches the days
your company actually takes off.</p>
<p>A celebration on a day off is posted on the last working day before it, with wording that says
so:</p>
<ul>
  <li>Saturday, from Friday: "Tomorrow is..."</li>
  <li>Sunday, from Friday: "On Sunday it's..."</li>
  <li>A Monday holiday, from Friday: "On Monday it's..."</li>
  <li>25 December, when 24 to 26 December are all holidays: posted on 23 December, "On 25 December
  it's..."</li>
</ul>
<p>The timezone is its own setting, not borrowed from <a href="/standups/">a standup</a>. The
people who run standups and the people who run celebrations are often different, and a company
celebrates on one clock even when its standup teams span several.</p>

<h2 id="work-anniversaries">Work anniversaries in Slack</h2>
<p>A work anniversary counts the years from each person's start date, and the post says the number:
"Today is @Tom's 3-year work anniversary!" A start date less than a year ago is skipped, so nobody
gets a post six months in. The first year has a line of its own: "Today is @Tom's first work
anniversary! 🥳 One year already. Thanks for everything, Tom."</p>
<p>Start dates come from the same places as birthdays: the profile form each person fills in, or the
HR import, a CSV with <code>email,birthday,start_date</code>, so one export from the HR tool covers
both. Birthdays and anniversaries switch on and off separately. If what you want is a work
anniversary Slack app and nothing else, turn birthdays off and keep the anniversary posts.</p>

<h2 id="set-up">Set up a Slack birthday bot in five steps</h2>
<ol>
  <li>Add Morgenruf to Slack. On the hosted instance this takes about two minutes.</li>
  <li>Open Celebrations in the Morgenruf dashboard.</li>
  <li>Pick a channel, a timezone and a post time. The time is 09:00 unless you change it.</li>
  <li>Invite @Morgenruf to that channel with <code>/invite @Morgenruf</code>.</li>
  <li>Turn Celebrations on, then send "Ask for dates" or import the HR CSV.</li>
</ol>
<p>To keep the data on your own servers instead, you can <a href="/setup/">self-host it in about
twenty minutes</a> with Docker Compose or Helm. The five steps after the install are the same.</p>

<h2 id="where-the-dates-come-from">Where the dates come from: the member profile</h2>
<p>Slack has no birthday field. Its Start date field feeds profile celebrations, which show in a
member's profile and post nothing in a channel (<a href="#does-slack-show-birthdays">more on that
below</a>). So Morgenruf keeps a short member profile of its own: birthday, start date, role, location and "ask me about".
It is part of the core rather than a Celebrations setting, so the features planned next, intros
and onboarding buddies, can read it too.</p>
<ul>
  <li><strong>People add their own</strong> from the Your profile section of the Morgenruf App Home
  in Slack, with <code>/morgenruf profile</code>, or on My profile in the dashboard. All three open
  the same form.</li>
  <li><strong>HR imports the rest.</strong> A workspace admin uploads a CSV with
  <code>email,birthday,start_date</code> from the HR tool's export, sees which rows matched before
  anything is saved, and can edit anyone's profile from Members.</li>
  <li><strong>The bot asks, once,</strong> as shown below.</li>
</ul>
</div></div></section>

<section class="section"><div class="wrap">
  <div class="mod" style="border-top:0">
    <div class="mod-copy">
      <span class="tag tag-people">Asking for dates</span>
      <h2 id="asking-for-dates-once">Asking for dates, once</h2>
      <p class="lede">Nobody has to chase a spreadsheet. When Celebrations is switched on, everyone
      with no dates on file gets one DM, and one tap either opens the profile form or opts them
      out.</p>
      <ul>
        <li>The first DM goes to each person once, not on every run</li>
        <li>Ask for dates, on the Celebrations and Members pages, shows the count and the message
        before it sends</li>
        <li>At most once per person every 30 days</li>
        <li>Joining the celebrations channel with no dates asks too</li>
      </ul>
    </div>
    <div>''' + slack_window("Direct message", ASK) + '''</div>
  </div>
  <p class="shot-cap" style="margin-top:14px">The Slack windows on this page are rebuilt in markup
  rather than screenshotted, so no real workspace's messages are shown.</p>
</div></section>

<section class="section"><div class="wrap"><div class="prose">
<h2 id="privacy">What is kept, and for how long</h2>
<ul>
  <li><strong>Day and month only.</strong> No birth year is ever stored, from the form, the
  dashboard or a CSV. No message needs an age.</li>
  <li><strong>One-click opt out.</strong> "Don't celebrate me publicly" in the profile, or "Skip
  me" on the DM. The dates stay; nothing is posted.</li>
  <li><strong>People can clear their own dates</strong> at any time.</li>
  <li><strong>Gone when someone leaves.</strong> Nobody who has left, and no deactivated member, is
  ever posted, and their profile is deleted 30 days after they leave the workspace. Uninstalling
  removes everything.</li>
</ul>
<p>What is stored, and who can see it, is set out on <a href="/privacy/">the privacy page</a>.</p>

<h2 id="hr-can-run-it">HR can run it without being an admin</h2>
<p>A workspace admin turns Celebrations on and can hand the Celebrations grant to someone in HR
from Members, the same way <a href="/coffee-chats/">coffee chats</a> or <a href="/kudos/">kudos</a>
can have their own owner. That person looks after the channel, the timezone, the working days, the
holiday list and asking for dates, without getting the rest of the workspace.</p>

<h2 id="does-slack-show-birthdays">Does Slack show birthdays on its own?</h2>
<p>No. Slack has no birthday field, so it has no birthdays to show. What it has is
<a href="https://slack.com/help/articles/11200347239827">profile celebrations</a>: hire dates and
work anniversaries shown in a member's profile for a few days before and after the date. They are
available on all Slack plans and need the Start date profile field filled in. They appear when
someone opens that profile, and Slack's help article describes no channel post and no reminder
(checked December 7, 2026).</p>
<p>Morgenruf adds what profile celebrations leave out: birthdays, a post in a channel the whole team
reads, and dates moved off weekends and company holidays.</p>

<h2 id="compare">Morgenruf compared with other Slack birthday bots</h2>
<div class="scroll-x"><table><thead><tr><th></th><th class="us">Morgenruf</th><th>BirthdayBot</th><th>Confetti Bot</th><th>Donut</th><th>A script from GitHub</th></tr></thead><tbody>
<tr><td>Birthdays</td><td class="us yes">Yes</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="yes">Yes</td><td>PostHog's bot: yes</td></tr>
<tr><td>Work anniversaries</td><td class="us yes">Yes, years from the start date</td><td class="yes">Yes</td><td class="yes">Yes, cards at 1, 5, 10, 15 and 20 years</td><td class="yes">Yes</td><td>nversary: yes</td></tr>
<tr><td>Where dates come from</td><td class="us">Profile form, one DM asking for them, HR CSV</td><td>Bulk import, asking in Slack, manual entry</td><td>CSV, manual entry, a DM, HR sync</td><td>HRIS import</td><td>A slash command, a webhook or a file you keep</td></tr>
<tr><td>Live HR system sync</td><td class="us no">No, a CSV export</td><td>Not stated</td><td class="yes">60+ HR systems</td><td>HRIS import</td><td>Whatever you wire up</td></tr>
<tr><td>Weekends and holidays</td><td class="us yes">Last working day before a weekend or your company holidays</td><td>Not stated</td><td>Weekends: Friday before, Monday after or on the day</td><td>Not stated</td><td>nversary: working days only</td></tr>
<tr><td>Birth year stored</td><td class="us yes">No, day and month only</td><td>Not stated</td><td class="no">Date of birth</td><td>Not stated</td><td>Depends on the script</td></tr>
<tr><td>Custom message text</td><td class="us no">No, fixed text</td><td class="yes">Yes: tone, language, content packs</td><td class="yes">Yes</td><td class="yes">Yes</td><td>You edit the code</td></tr>
<tr><td>Gifts or GIFs</td><td class="us">Neither; banner images on posts</td><td class="yes">Gift cards and rewards</td><td>Celebration cards</td><td>Not stated</td><td>Not stated</td></tr>
<tr><td>Open source, self-hostable</td><td class="us yes">Yes, MIT; Docker Compose or Helm</td><td>Not stated</td><td>Not stated</td><td>Not stated</td><td class="yes">Yes, you host it</td></tr>
<tr><td>Price model</td><td class="us yes">Free at any team size, no paid tier</td><td>Free plan for small teams; billed by celebration channels</td><td>Free for teams of up to 40 members; paid plans above</td><td>Free plan; paid from about $74 a month (checked 2026-09-26; see the <a href="/donut-alternative/">Donut alternative</a> page)</td><td>Free; you pay for hosting</td></tr>
</tbody></table></div>
<p class="shot-cap">Each competitor column comes from that vendor's own page, checked December 7,
2026: <a href="https://birthdaybot.io/">BirthdayBot</a>,
<a href="https://slack.com/marketplace/A09SXNAS91C-confetti-bot">Confetti Bot in the Slack
Marketplace</a>, <a href="https://www.donut.com/platform/channels/">Donut Channels</a>, and the
READMEs of <a href="https://github.com/PostHog/birthday-bot">PostHog's birthday bot</a> and
<a href="https://github.com/NitorCreations/nversary">nversary</a>. "Not stated" means their page
does not say.</p>
<p>Confetti Bot syncs dates from more than 60 HR systems and makes
milestone cards. BirthdayBot adds gift cards and lets you set the tone and language. Both let you
write your own messages, and Confetti Bot sends DM reminders before the day. Morgenruf keeps the day
and month only, moves a post off company holidays as well as weekends, costs nothing at any team
size, and its source is yours to read and run. The same app runs async standups, coffee chats and
<a href="/kudos/">peer kudos with a daily allowance</a>.</p>

<h3 id="open-source-vs-diy">An open-source bot vs a DIY script</h3>
<p>A script from GitHub or a Google Sheets automation costs nothing either, and someone still has to
host it, schedule it and keep the date list current. nversary's README, for example, starts with AWS
credentials, an S3 file of employee data and a Terraform deploy, and PostHog's bot takes birthdays
by slash command or from a webhook you wire to your HR tool. Morgenruf is MIT code as well, run for you on the free hosted instance
or self-hosted with Docker Compose or Helm. The bot asks people for their own dates, HR can import
the rest, and opting out is one checkbox.</p>

<h2 id="what-it-does-not-do">What it does not do</h2>
<p>Donut has done celebrations for longer, and <a href="/donut-alternative/">the Donut
comparison</a> says where it still wins, and <a href="#compare">the table above</a> shows the
rest. This first version leaves out:</p>
<ul>
  <li>Weekly or monthly roundups</li>
  <li>GIFs: posts carry a banner image instead</li>
  <li>Custom message text</li>
  <li>Mentioning the person's manager</li>
  <li>A live sync with an HR system: dates come from the profile form or a CSV export</li>
</ul>
<p>The 🎉 needs the <code>reactions:write</code> scope. A workspace that installed before it existed
still gets every post, and gets the reaction once an admin re-authorises Slack.
<a href="/setup/slack-app/">The Slack app page</a> lists every scope and why.</p>
</div></div></section>
'''
    faq_html, faq_schema = faq(CELEBRATIONS_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="about-celebrations">About celebrations</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/celebrations/",
        title="Slack birthday and anniversary bot: free, no birth year",
        description="A free Slack birthday bot and work anniversary app: posts in a channel around "
                    "your working days and holidays. Day and month only, no birth year. Open source.",
        h1="A Slack birthday and work anniversary bot, without the spreadsheet",
        lede="Morgenruf posts them in a channel on the day, or on the last working day before it, "
             "from dates people add themselves or HR imports once.",
        body=body, schema=[faq_schema],
        hero=slack_window("#celebrations, on a Friday", FRIDAY),
        trail=[("Home", "/"), ("Celebrations", None)], current="/celebrations/", reviewed="2026-12-07",
        define='Morgenruf Celebrations is a free, open-source (MIT) Slack birthday and work anniversary bot. It posts birthdays and work anniversaries in a channel you choose, on the last working day before any weekend or company holiday, from a member profile that stores day and month only. It runs on a free hosted instance or on your own servers, alongside async standups, coffee chats and kudos.')
