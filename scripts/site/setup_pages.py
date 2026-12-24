"""The setup guides.

"How do I self-host a Slack standup bot" is a question with intent behind it
and no good answer on the open web: every result is a hosted product's signup
page. These pages are the answer. The three guides carry HowTo schema; Google
stopped showing HowTo rich results in 2023, so it is there for other readers
of structured data, not for a step carousel.
"""

from __future__ import annotations

import diagrams

import json

from shell import INSTALL, REPO, SITE, SLACK_MARK, breadcrumbs, cta_band, faq, footer, head, nav


def howto(name, description, steps, total_time="PT20M"):
    return json.dumps({
        "@context": "https://schema.org", "@type": "HowTo", "name": name,
        "description": description, "totalTime": total_time,
        "step": [{"@type": "HowToStep", "position": i + 1, "name": s[0], "text": s[1]}
                 for i, s in enumerate(steps)],
    })


def guide(prose_html, toc):
    """Contents beside the text. Built from the same list the headings use."""
    links = "".join(f'<a href="#{slug}">{label}</a>' for label, slug in toc)
    return (f'<section class="section"><div class="wrap"><div class="guide">'
            f'<nav class="toc" aria-label="On this page"><strong>On this page</strong>'
            f'<div class="toc-links">{links}</div></nav>'
            f'<div class="prose">{prose_html}</div></div></div></section>')


def page(*, path, title, description, h1, lede, body, schema=(), trail=(), current=""):
    crumb_html, crumb_schema = breadcrumbs(trail)
    schemas = list(schema) + ([crumb_schema] if crumb_schema else [])
    return (head(title=title, description=description, path=path, schema=schemas)
            + nav(current) + crumb_html
            + f'''<main>
<header class="page-head"><div class="wrap">
  <h1>{h1}</h1>
  <p class="lede">{lede}</p>
</div></header>
{body}
</main>''' + cta_band() + footer())


HUB_FAQ = [
    ("How long does it take to set up?",
     "About twenty minutes end to end: ten to create the Slack app from the manifest, five to start "
     "the containers, and five to point it at a channel. Migrations run as their own step before "
     "the app starts (a one-shot service in Compose, an init container in Helm), so an empty "
     "database is enough."),
    ("What do I actually need?",
     "A machine that can run Docker or a Kubernetes cluster, a Postgres database, and an HTTPS URL "
     "Slack can reach. A Cloudflare tunnel covers the last one without opening a port."),
    ("Can I try it without a server?",
     "Yes. Add to Slack installs it on the free hosted instance CloudDrove runs, in about two "
     "minutes. To try the self-hosted route, run it on your laptop with Docker Compose and expose it "
     "with a tunnel. Nothing about that is different from the production path except where it "
     "runs."),
    ("Do I need a paid Slack plan?",
     "No. Morgenruf uses the standard Slack app APIs available on the free plan."),
]


def hub():
    body = '''<section class="section"><div class="wrap">
  <span class="eyebrow">Three ways in</span>
  <h2 id="pick-a-way-to-run-it">Pick a way to run it</h2>
  <div class="tiles" style="margin-top:24px">
    <a class="tile" href="/setup/docker/">
      <h3>Docker Compose</h3>
      <p>The shortest path. One file, one command, runs on a laptop, a VPS or a spare Mac mini.</p>
      <span class="go">Set it up with Docker →</span>
    </a>
    <a class="tile" href="/setup/kubernetes/">
      <h3>Kubernetes and Helm</h3>
      <p>A published chart, an external Postgres, and an ingress or a tunnel. For clusters you already run.</p>
      <span class="go">Set it up with Helm →</span>
    </a>
    <a class="tile" href="/setup/slack-app/">
      <h3>The Slack app</h3>
      <p>Creating the app from the manifest, the scopes it asks for and why, and installing it.</p>
      <span class="go">Create the Slack app →</span>
    </a>
  </div>

  <div class="prose" style="margin-top:54px">
    ''' + diagrams.architecture() + '''
    <h2 id="what-you-need-before-you-start">What you need before you start</h2>
    <ul>
      <li><strong>Somewhere to run it.</strong> Any machine with Docker, or a Kubernetes cluster.
      It is a Python backend, a small frontend and a Postgres database, plus Redis on Helm; it is
      not demanding.</li>
      <li><strong>Postgres.</strong> Migrations run as a separate step before the app starts, so an
      empty database is enough.</li>
      <li><strong>An HTTPS URL Slack can reach.</strong> Slack posts events to your app, so it needs
      a public address. A Cloudflare tunnel works and needs no open port.</li>
      <li><strong>A Slack workspace where you can install apps.</strong> Whoever installs it becomes
      the first admin.</li>
    </ul>

    <h2 id="the-shape-of-it">The shape of it</h2>
    <p>Three things talk to each other: Slack, the app, and your database. Slack sends events to
    your URL, the app writes to Postgres, and a scheduler inside the app sends the messages that
    start standups and coffee chats. A self-hosted install talks to Slack only, plus Zoom, email
    (Resend), an AI provider or PostHog analytics if the operator turns those on.</p>

    <div class="note"><p><strong>One value people miss:</strong> <code>FLASK_SECRET_KEY</code> signs
    dashboard sessions. Generate a real one with <code>openssl rand -hex 32</code>. The app will not
    start without it.</p></div>

    <h2 id="after-it-is-running">After it is running</h2>
    <ol>
      <li>Open your app URL and sign in with Slack. You are the first admin.</li>
      <li>Create <a href="/standups/">a standup</a>: pick a channel, the questions, the hour, and
      who takes part.</li>
      <li><a href="/kudos/">Kudos</a> is on from the start. Turn on
      <a href="/coffee-chats/">coffee chats</a> and <a href="/celebrations/">celebrations</a> when
      you want them; both are off until you say so.</li>
      <li>Optional: connect Zoom so coffee chats book a real meeting, and set up a digest email.</li>
    </ol>
  </div>
</div></section>
'''
    faq_html, faq_schema = faq(HUB_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span>
  <h2 id="before-you-begin">Before you begin</h2>
  <div style="margin-top:24px">{faq_html}</div>
</div></section>'''
    return page(
        path="/setup/",
        title="Self-host Morgenruf: Docker Compose or Helm",
        description="Run Morgenruf yourself with Docker Compose, or on Kubernetes with Helm: what you "
                    "need, the Slack app, and about twenty minutes from start to finish.",
        h1="Set it up yourself, in about twenty minutes",
        lede="Morgenruf is a backend, a small frontend and a Postgres database. Pick whichever of these you already "
             "have, and the Slack side is the same either way. Would rather not run anything? "
             f'<a href="{INSTALL}">Add to Slack</a> puts it on the free hosted instance in about two '
             "minutes.",
        body=body, schema=[faq_schema],
        trail=[("Home", "/"), ("Set up", None)], current="/setup/")


DOCKER_STEPS = [
    ("Create the Slack app", "Create an app from the manifest in the repository, add your redirect "
     "URL under OAuth and Permissions, and copy the client id, client secret and signing secret."),
    ("Clone and configure", "Clone the repository, copy .env.example to .env, and fill in the three "
     "Slack values, DB_PASSWORD, APP_URL and a generated FLASK_SECRET_KEY."),
    ("Start the containers", "Run docker compose up -d. A one-shot migrate service applies the "
     "migrations, then the app and the frontend start."),
    ("Give Slack a URL it can reach", "Expose the app over HTTPS, with a reverse proxy or a "
     "Cloudflare tunnel, and set that address as APP_URL."),
    ("Install it into Slack", "Open your app URL, authorise the workspace, and create your first "
     "standup. Whoever installs it becomes the first admin."),
]

DOCKER_FAQ = [
    ("Can I run this on a Mac mini or a Raspberry Pi?",
     "A Mac mini yes, and it is a good home for it. On a Pi you would need an arm64 image; the "
     "published image is amd64, so build it yourself on the Pi or use a small cloud VM instead."),
    ("Does Docker Compose bring its own Postgres?",
     "Yes, the bundled compose file starts one for you. The compose file sets DATABASE_URL for the "
     "app and migrate services itself, so to use a managed Postgres, change it there, not in .env."),
    ("How do I upgrade?",
     "Pull the new image and restart: docker compose pull && docker compose up -d. The migrate "
     "service applies any new migrations before the app starts again."),
    ("How do I back it up?",
     "It is one Postgres database, so pg_dump is the whole backup story. No state lives in the "
     "container."),
]


def docker():
    prose = '''<h2 id="what-you-need">What you need</h2>
<ul>
  <li>Docker and Docker Compose</li>
  <li>A Slack workspace where you can install an app</li>
  <li>A way to give Slack an HTTPS URL. A Cloudflare tunnel is fine and needs no open port.</li>
</ul>
<p>Nothing on this page costs money beyond the machine it runs on, which is the point of
<a href="/blog/async-standups-slack-free/">running async standups in Slack for free</a>.</p>

<h2 id="1-create-the-slack-app">1. Create the Slack app</h2>
<p>Do this first, because the next step wants three values from it. The
<a href="/setup/slack-app/">Slack app page</a> covers it properly; the short version is: create an
app from the manifest, add <code>https://your-domain/oauth/callback</code> as a redirect URL, and
copy the client id, client secret and signing secret.</p>

<h2 id="2-clone-and-configure">2. Clone and configure</h2>
<pre><code>git clone https://github.com/morgenruf/morgenruf.git
cd morgenruf/app
cp .env.example .env</code></pre>
<p>Open <code>.env</code> and set at least these:</p>
<pre><code>DB_PASSWORD=...
SLACK_CLIENT_ID=...
SLACK_CLIENT_SECRET=...
SLACK_SIGNING_SECRET=...
APP_URL=https://standups.your-domain.com
FLASK_SECRET_KEY=...   # paste the output of: openssl rand -hex 32</code></pre>
<p>There is no <code>DATABASE_URL</code> to set: the compose file builds it from
<code>DB_PASSWORD</code> for the bundled Postgres, and a value in <code>.env</code> would be
overridden. The app will not start without <code>FLASK_SECRET_KEY</code>.</p>

<div class="note"><p><strong>APP_URL has to be the address Slack will call</strong>, not localhost.
If you are using a tunnel, put the tunnel's URL here and restart after it changes.</p></div>

<h2 id="3-start-it">3. Start it</h2>
<pre><code>docker compose up -d
docker compose logs migrate
docker compose logs -f app</code></pre>
<p>Four services start: Postgres, a one-shot <code>migrate</code> service, the app and the
frontend. The migrate log shows the migrations applying; it exits when they are done, and only then
does the app start. The app log then shows <code>Scheduler started</code>. There is no seed data to
load.</p>

<h2 id="4-let-slack-reach-it">4. Let Slack reach it</h2>
<p>Slack posts events to your app, so it needs a public HTTPS address. If you already run a reverse
proxy, point it at port 3000. If you do not:</p>
<pre><code>cloudflared tunnel --url http://localhost:3000</code></pre>
<p>Copy the <code>https://….trycloudflare.com</code> address it prints, set it as
<code>APP_URL</code>, and apply it with <code>docker compose up -d</code> (a plain restart does not
pick up a changed <code>.env</code>). For anything
permanent, use a named tunnel rather than a quick one, because the quick URL changes each run.</p>

<h2 id="5-install-it">5. Install it</h2>
<p>Open your app URL in a browser and authorise the workspace. You become the first admin, and the
dashboard opens on an empty Standups page. Create one: channel, questions, the hour, and who takes
part. What <a href="/standups/">a standup does once it is running</a> is described separately, as are
<a href="/coffee-chats/">coffee chats</a>, which stay off until you turn them on.</p>

<h2 id="keeping-it-running">Keeping it running</h2>
<ul>
  <li><strong>Upgrades:</strong> <code>docker compose pull &amp;&amp; docker compose up -d</code>.
  The migrate service applies new migrations before the app starts.</li>
  <li><strong>Backups:</strong> it is one Postgres database. <code>pg_dump</code> is the whole
  story.</li>
  <li><strong>Logs:</strong> <code>docker compose logs -f app</code>. Standups, coffee chat rounds
  and delivery failures all appear there. <code>docker compose logs migrate</code> shows the
  migrations.</li>
</ul>

<div class="note"><p><strong>Stuck?</strong> The
<a href="https://github.com/morgenruf/morgenruf/issues">issue tracker</a> and
<a href="https://github.com/morgenruf/morgenruf/discussions">discussions</a> are where setup
questions get answered, and <a href="/support/">CloudDrove will do the whole thing for you</a> if you
would rather not.</p></div>

<div class="next">
  <a class="tile" href="/setup/slack-app/"><h3>The Slack app</h3><p>The manifest, the scopes and why each one is asked for.</p><span class="go">Read it →</span></a>
  <a class="tile" href="/setup/kubernetes/"><h3>Kubernetes instead</h3><p>The Helm chart, an external database, and ingress or tunnel.</p><span class="go">Read it →</span></a>
</div>
'''
    body = guide(prose, [("What you need", "what-you-need"), ("1. Create the Slack app", "1-create-the-slack-app"),
                         ("2. Clone and configure", "2-clone-and-configure"), ("3. Start it", "3-start-it"),
                         ("4. Let Slack reach it", "4-let-slack-reach-it"), ("5. Install it", "5-install-it"),
                         ("Keeping it running", "keeping-it-running")])
    faq_html, faq_schema = faq(DOCKER_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="running-it-with-docker">Running it with Docker</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/setup/docker/",
        title="Install Morgenruf with Docker Compose",
        description="Self-host Morgenruf with Docker Compose: environment variables, starting the "
                    "containers, giving Slack an HTTPS URL with a tunnel, upgrades and backups.",
        h1="Set it up with Docker Compose",
        lede="The shortest path, and the one to use if you are trying it out. One compose file, one "
             "command, and a tunnel if you have nowhere public to put it.",
        body=body,
        schema=[howto("Set up Morgenruf with Docker Compose",
                      "Self-host an open-source Slack standup bot using Docker Compose.",
                      DOCKER_STEPS), faq_schema],
        trail=[("Home", "/"), ("Set up", "/setup/"), ("Docker", None)], current="/setup/")


K8S_STEPS = [
    ("Add the chart repository", "helm repo add morgenruf https://charts.morgenruf.dev and run helm repo update."),
    ("Prepare a database", "Point externalDatabase.url at a Postgres you control. Migrations run in an init container on every rollout."),
    ("Install the release", "helm upgrade --install with your Slack credentials, app URL and a generated Flask secret key."),
    ("Expose it", "Use an ingress, a Gateway API HTTPRoute, or a Cloudflare tunnel if the cluster has no ingress controller."),
    ("Install into Slack", "Open the app URL, authorise the workspace, and create the first standup."),
]

K8S_FAQ = [
    ("Does the chart ship a database?",
     "It can, but do not use it for anything you care about. Point externalDatabase.url at a managed "
     "Postgres so the data outlives the release."),
    ("How do migrations run?",
     "An init container runs them before the app container starts, so a rollout is also a migration. "
     "When you pin an image, image.tag or image.digest covers both the app and the init container; "
     "pin frontend.image.tag to the same release."),
    ("Can it run without an ingress controller?",
     "Yes. Set ingress.enabled=false and run a Cloudflare tunnel in the same namespace, pointed at "
     "the morgenruf Service. The chart does not deploy the tunnel for you. Nothing needs a public "
     "load balancer."),
    ("How many replicas?",
     "One is the default and plenty. Every scheduled firing is claimed in the database first, so "
     "pods that overlap during a rollout do not send the morning standup twice. The chart runs Redis "
     "by default, which more than one replica needs for standup sessions."),
]


def kubernetes():
    prose = '''<h2 id="install">Install</h2>
<pre><code>helm repo add morgenruf https://charts.morgenruf.dev
helm repo update

helm upgrade --install morgenruf morgenruf/morgenruf \\
  --namespace morgenruf --create-namespace \\
  --set slack.clientId="YOUR_CLIENT_ID" \\
  --set slack.clientSecret="YOUR_CLIENT_SECRET" \\
  --set slack.signingSecret="YOUR_SIGNING_SECRET" \\
  --set externalDatabase.url="postgresql://user:pass@host:5432/morgenruf" \\
  --set flaskSecretKey="$(openssl rand -hex 32)" \\
  --set app.url="https://standups.your-domain.com"</code></pre>

<div class="note"><p><strong>Use a real database.</strong> The chart can start one for you, which is
fine for a look, but point <code>externalDatabase.url</code> at managed Postgres for anything you
intend to keep. The data outliving the release is the point.</p></div>
<p>A release runs the backend (with a <code>migrate</code> init container), a small frontend that
serves the dashboard and proxies everything else to the backend, and a Redis that holds standup
sessions across restarts. Set <code>redis.enabled=false</code> and <code>externalRedis.url</code> to
use a managed Redis instead.</p>

<h2 id="exposing-it">Exposing it</h2>
<p>Slack has to reach the app over HTTPS. Three ways, in order of how common they are:</p>
<ul>
  <li><strong>Ingress.</strong> On by default, with the nginx class and a cert-manager
  annotation. Set <code>ingress.hosts</code> and <code>ingress.tls</code> to your own domain, since
  the defaults name <code>api.morgenruf.dev</code>.</li>
  <li><strong>Gateway API.</strong> An HTTPRoute is supported for clusters that have moved on from
  Ingress.</li>
  <li><strong>Cloudflare tunnel.</strong> No ingress controller, no public load balancer, no open
  port. Useful on a homelab cluster or anywhere the cluster is not internet-facing.</li>
</ul>

<h2 id="one-replica-on-purpose">One replica, on purpose</h2>
<p>The scheduler that fires <a href="/standups/">standups</a>, <a href="/coffee-chats/">coffee chat
rounds</a> and the midnight <a href="/kudos/">kudos</a> reset runs inside the app process. Each pod
runs its own, and every scheduled firing is claimed in the database before it runs, so two pods
overlapping during a rollout do not both send the morning message. One replica is still the default
and enough for most teams; let Kubernetes restart it, and a restart mid-round resumes rather than
repeating, because delivery is recorded per person as it happens.</p>

<h2 id="upgrades">Upgrades</h2>
<pre><code>helm repo update
helm upgrade morgenruf morgenruf/morgenruf --reuse-values</code></pre>
<p>Migrations run in an init container before the new app container starts. If you pin an image tag
rather than using the chart's, <code>image.tag</code> (or <code>image.digest</code>) covers both the
app and the migrate container; set <code>frontend.image.tag</code> to the same release.</p>

<h2 id="what-to-watch">What to watch</h2>
<ul>
  <li><code>kubectl logs deploy/morgenruf -c migrate</code> after a rollout, to see which migrations
  applied.</li>
  <li><code>Scheduler started with N jobs</code> in the app log. N should grow when you add a
  standup.</li>
  <li>The status page endpoint, if you run your own monitoring.</li>
</ul>

<div class="note"><p><strong>Stuck?</strong> Ask in
<a href="https://github.com/morgenruf/morgenruf/discussions">discussions</a>, or have
<a href="/support/">CloudDrove run the cluster for you</a>.</p></div>

<div class="next">
  <a class="tile" href="/setup/slack-app/"><h3>The Slack app</h3><p>The manifest, the scopes, and installing it.</p><span class="go">Read it →</span></a>
  <a class="tile" href="https://github.com/morgenruf/helm-charts"><h3>Chart values</h3><p>Every value the chart takes, with defaults.</p><span class="go">Open the chart →</span></a>
</div>
'''
    body = guide(prose, [("Install", "install"), ("Exposing it", "exposing-it"),
                         ("One replica, on purpose", "one-replica-on-purpose"),
                         ("Upgrades", "upgrades"), ("What to watch", "what-to-watch")])
    faq_html, faq_schema = faq(K8S_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="running-it-on-kubernetes">Running it on Kubernetes</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/setup/kubernetes/",
        title="Install Morgenruf on Kubernetes with Helm",
        description="Install Morgenruf on Kubernetes with the published Helm chart: values, "
                    "external Postgres, ingress or Cloudflare tunnel, migrations, and why one "
                    "replica.",
        h1="Set it up on Kubernetes",
        lede="A published chart, an external Postgres, and whichever way you already expose things. "
             "Migrations run themselves on every rollout.",
        body=body,
        schema=[howto("Install Morgenruf on Kubernetes with Helm",
                      "Self-host an open-source Slack standup bot on Kubernetes using the published "
                      "Helm chart.", K8S_STEPS, "PT15M"), faq_schema],
        trail=[("Home", "/"), ("Set up", "/setup/"), ("Kubernetes", None)], current="/setup/")


SLACK_STEPS = [
    ("Create the app from the manifest", "At api.slack.com/apps choose Create New App, then From an "
     "app manifest, and paste slack-manifest.yaml from the repository."),
    ("Add the redirect URL", "Under OAuth and Permissions add https://your-domain/oauth/callback."),
    ("Copy the credentials", "From Basic Information, copy the client id, client secret and signing "
     "secret into your environment or Helm values."),
    ("Install it into the workspace", "Open your app URL and authorise. Whoever installs it becomes "
     "the first admin."),
    ("Invite the bot to a channel", "Invite the bot to the channel a standup posts in, and to any "
     "channel coffee chats pair from."),
]

SLACK_FAQ = [
    ("Why does it ask for so many scopes?",
     "Each one has a single job, listed on this page. Standups need the basics: reading channel "
     "membership, writing messages, and opening DMs. Coffee chats add three more, because a group "
     "introduction is a multi-person DM. Kudos needs emoji read access to use your own token. All of "
     "them are requested at install, so a feature switched on later works without reinstalling."),
    ("What are the three extra coffee chat scopes?",
     "mpim:write and mpim:history, to open and follow the group DM an introduction lives in, and "
     "users.profile:read, to read each person's working hours so a suggested time suits both."),
    ("Can I restrict it to one channel?",
     "Yes. The bot only acts in channels it has been invited to, and each standup names its own "
     "channel. Nothing happens anywhere it has not been asked."),
    ("Does it read our messages?",
     "Only in channels you invite it to, and only to spot a kudos: a message that mentions a "
     "teammate and carries your kudos emoji, or that emoji as a reaction. Anything else in the "
     "channel is discarded and never stored. It also reads replies to its own DMs, which is how "
     "standup answers arrive."),
    ("Who becomes the admin?",
     "Whoever installs the app. That person can promote others, hand out per-feature grants, and "
     "always counts as an admin even if their member row is removed, so a workspace cannot lock "
     "itself out."),
]


def slack_app():
    prose = '''<h2 id="1-create-the-app-from-the-manifest">1. Create the app from the manifest</h2>
<p>Go to <a href="https://api.slack.com/apps">api.slack.com/apps</a>, choose <strong>Create New
App</strong>, then <strong>From an app manifest</strong>, pick your workspace, and paste the
contents of <a href="https://github.com/morgenruf/morgenruf/blob/main/slack-manifest.yaml">slack-manifest.yaml</a>
from the repository.</p>
<p>The manifest sets the scopes, the slash commands, the event subscriptions and the App Home tab in
one go, which is why it is worth using rather than clicking through the settings.</p>

<h2 id="2-add-your-redirect-url">2. Add your redirect URL</h2>
<p>Under <strong>OAuth &amp; Permissions</strong>, add:</p>
<pre><code>https://your-domain/oauth/callback</code></pre>
<p>This has to match the <code>APP_URL</code> you configured, including https.</p>

<h2 id="3-copy-three-values">3. Copy three values</h2>
<p>From <strong>Basic Information</strong>, copy the <strong>client id</strong>,
<strong>client secret</strong> and <strong>signing secret</strong> into your environment or Helm
values. The signing secret is what lets the app verify a request genuinely came from Slack; without
it every event is rejected.</p>

<h2 id="4-what-it-asks-for-and-why">4. What it asks for, and why</h2>
<p>Scopes are the part people read carefully, so here is each group and what it is for.</p>
<ul>
  <li><code>app_mentions:read</code>: so the bot can answer when somebody @-mentions it in a
  channel.</li>
  <li><code>team:read</code>: the workspace name, shown in the dashboard and the digest.</li>
  <li><code>channels:read</code>, <code>groups:read</code>: to see who is in the channel a standup
  or a coffee chat draws from.</li>
  <li><code>chat:write</code>: to post the summary and the introductions.</li>
  <li><code>im:write</code>, <code>im:history</code>: to ask each person their questions in a DM and
  read their answers to it.</li>
  <li><code>im:read</code>: to list the app's own direct message conversations.</li>
  <li><code>users:read</code>: names and timezones, so nobody is asked at midnight.</li>
  <li><code>users:read.email</code>: the address a digest email is sent to.</li>
  <li><code>users.profile:read</code>: working hours, for suggesting a coffee chat time both people
  can make.</li>
  <li><code>mpim:write</code>, <code>mpim:history</code>: the group DM a
  <a href="/coffee-chats/">coffee chat</a> introduction happens in, and following it so a pair who
  are already talking is not nudged. Only coffee chats use them.</li>
  <li><code>emoji:read</code>: so <a href="/kudos/">kudos</a> can use a custom token from your
  workspace.</li>
  <li><code>reactions:write</code>: the 🎉 under each <a href="/celebrations/">celebration</a>
  post, and the check mark on a channel message that gave a kudos. A workspace that has not granted it
  still gets the posts and the kudos, without the reaction.</li>
  <li><code>reactions:read</code>: so reacting to a message with the kudos emoji gives its author a
  <a href="/kudos/">kudos</a>.</li>
  <li><code>channels:history</code>, <code>groups:history</code>: so a kudos typed in a channel the
  bot is in counts. Nothing else in the channel is stored.</li>
  <li><code>mpim:read</code>: Slack requires it to tell the app when someone joins a channel the bot
  is in.</li>
  <li><code>commands</code>: the slash commands.</li>
</ul>
<p>The two history scopes deliver messages only from channels the bot has been invited to. A message
that is not a kudos is discarded and never stored.</p>

<div class="note"><p><strong>If you installed before coffee chats existed</strong>, your workspace
will not have granted the three mpim scopes. Coffee chats stay dark until you reinstall, rather than
failing at runtime, and the dashboard tells you which scopes are missing.</p></div>

<h2 id="5-install-and-invite">5. Install and invite</h2>
<p>Open your app URL, authorise, and you are the first admin. Then invite the bot to the channel the
summary posts in, and to any channel you want coffee chats to pair from. The bot has to be in the
channel before <a href="/standups/">a standup</a> can post there:</p>
<pre><code>/invite @Morgenruf</code></pre>

<h2 id="slash-commands-you-get">Slash commands you get</h2>
<ul>
  <li><code>/standup</code> (or <code>/morgenruf-standup</code>): start your standup now</li>
  <li><code>/skip</code> (or <code>/morgenruf-skip</code>): skip today</li>
  <li><code>/kudos @teammate a reason</code> (or <code>/morgenruf-kudos</code>): give
  recognition</li>
  <li><code>/morgenruf</code>: what the bot can do</li>
  <li><code>/morgenruf profile</code>: your member profile, the birthday and start date
  <a href="/celebrations/">celebrations</a> read</li>
</ul>

<div class="next">
  <a class="tile" href="/setup/docker/"><h3>Docker Compose</h3><p>Get the app itself running in a few minutes.</p><span class="go">Read it →</span></a>
  <a class="tile" href="/setup/kubernetes/"><h3>Kubernetes</h3><p>The Helm chart, values and rollouts.</p><span class="go">Read it →</span></a>
</div>
'''
    body = guide(prose, [("Create from the manifest", "1-create-the-app-from-the-manifest"),
                         ("Add your redirect URL", "2-add-your-redirect-url"),
                         ("Copy three values", "3-copy-three-values"),
                         ("What it asks for, and why", "4-what-it-asks-for-and-why"),
                         ("Install and invite", "5-install-and-invite"),
                         ("Slash commands", "slash-commands-you-get")])
    faq_html, faq_schema = faq(SLACK_FAQ)
    body += f'''<section class="section"><div class="wrap" style="max-width:820px">
  <span class="eyebrow">Questions</span><h2 id="about-the-slack-app">About the Slack app</h2>
  <div style="margin-top:24px">{faq_html}</div></div></section>'''
    return page(
        path="/setup/slack-app/",
        title="Create the Slack app: manifest, scopes, install",
        description="Create a Slack app from the Morgenruf manifest, add the redirect URL, and see "
                    "every scope it asks for, including the three extra ones coffee chats need.",
        h1="Create the Slack app",
        lede="Ten minutes, and the only part that touches Slack's settings. The manifest does most "
             "of it; the rest is three values and an invite.",
        body=body,
        schema=[howto("Create a Slack app for Morgenruf",
                      "Create and install the Slack app for a self-hosted standup bot.",
                      SLACK_STEPS, "PT10M"), faq_schema],
        trail=[("Home", "/"), ("Set up", "/setup/"), ("Slack app", None)], current="/setup/")
