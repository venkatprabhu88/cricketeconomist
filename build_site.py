#!/usr/bin/env python3
"""Build The Cricket Economist homepage, archive, SEO metadata, sitemap, RSS feed, and shared nav."""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "site"
DATA = SITE / "data"
SITE_URL = "https://cricketeconomist.com"
SITE_NAME = "The Cricket Economist"
AUTHOR_NAME = "Venkat Prabhu"

ABOUT_HTML = (
    '<section id="about"><div class="label kicker">From the editor</div>\n'
    '<h2>Why The Cricket Economist?</h2>\n'
    '<p>I’m Venkat Prabhu. At 38, I still try to catch every match I can—Tests, T20s, '
    'the IPL, the Big Bash, women’s cricket, all of it. I also love numbers. '
    '<cite>The Cricket Economist</cite> is where those two obsessions meet: data-driven '
    'stories that look at cricket through an analytical lens and test what we think we know '
    'about the game. Eventually, I’d like to build this into a cricket analytics company. '
    'For now, it starts here—one story at a time.</p></section>'
)

FOOTER_HTML = """<footer id="newsletter"><div class="wrap">
<div class="letter"><div><div class="label">The newsletter</div>
<h2>One cricket question at a time.</h2>
<p>Get the next investigation in your inbox.</p></div>
<form name="newsletter" method="POST">
<input type="hidden" name="form-name" value="newsletter">
<label hidden>Leave blank: <input name="website"></label>
<div class="inputs"><input type="email" required autocomplete="email" name="email" aria-label="Email address" placeholder="Your email address" disabled><button disabled>Sign up</button></div>
<small id="notice">Preview only. Signups are closed and no addresses are collected.</small>
</form></div>
<div class="bottom"><a href="index.html">© The Cricket Economist</a><div class="bottom-links"><a href="feed.xml">RSS</a><a href="#top">Back to top ↑</a></div></div></div></footer>"""


def seo_block(
    *,
    canonical_path: str,
    title: str,
    description: str,
    og_type: str,
    og_image: str,
    json_ld: dict,
) -> str:
    canonical = f"{SITE_URL}{canonical_path}"
    img_url = f"{SITE_URL}/{og_image.lstrip('/')}"
    ld = json.dumps(json_ld, ensure_ascii=False)
    return "\n".join([
        "<!-- SEO:START -->",
        f'<link rel="canonical" href="{html.escape(canonical)}">',
        f'<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE_URL}/feed.xml">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:type" content="{html.escape(og_type)}">',
        f'<meta property="og:title" content="{html.escape(title)}">',
        f'<meta property="og:description" content="{html.escape(description)}">',
        f'<meta property="og:url" content="{html.escape(canonical)}">',
        f'<meta property="og:image" content="{html.escape(img_url)}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{html.escape(title)}">',
        f'<meta name="twitter:description" content="{html.escape(description)}">',
        f'<meta name="twitter:image" content="{html.escape(img_url)}">',
        f'<script type="application/ld+json">{ld}</script>',
        "<!-- SEO:END -->",
    ])


def build_header(updated_label: str, active: str = "") -> str:
    links = [
        ("index.html", "Home", "home"),
        ("articles.html", "Articles", "articles"),
        ("index.html#world", "World Briefing", "world"),
        ("index.html#calculator", "Tools", "tools"),
        ("index.html#about", "About", "about"),
    ]
    nav_parts = []
    for href, label, key in links:
        cur = ' aria-current="page"' if key == active else ""
        nav_parts.append(f'<a href="{href}"{cur}>{label}</a>')
    nav = "".join(nav_parts)
    return (
        '<header class="wrap">\n'
        '<div class="mast">\n'
        f'<div class="issue label">Data, economics &amp; the game<br><span>Updated {html.escape(updated_label)}</span></div>\n'
        '<a class="brand" href="index.html">The Cricket Economist</a>\n'
        '<a class="button sub" href="#newsletter"><svg width="18" height="16" viewBox="0 0 22 16" aria-hidden="true">'
        '<path d="M1 1H21V15H1ZM1 1L11 9L21 1" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>Newsletter</a>\n'
        '</div>\n'
        f'<nav aria-label="Main">{nav}</nav>\n'
        '</header>'
    )


def render_filter_bar(articles: list[dict]) -> str:
    counts: dict[str, int] = {}
    for a in articles:
        cat = a["category"]
        counts[cat] = counts.get(cat, 0) + 1
    parts = [
        f'<button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All <span>{len(articles)}</span></button>'
    ]
    for cat, count in counts.items():
        esc = html.escape(cat)
        parts.append(
            f'<button type="button" class="filter-btn" data-filter="{esc}" aria-pressed="false">{esc} <span>{count}</span></button>'
        )
    return '<div class="filters" role="group" aria-label="Filter articles by topic">\n' + "\n".join(parts) + "\n</div>"


def render_article_cards(articles: list[dict]) -> str:
    cards = []
    for a in articles:
        cat = html.escape(a["category"])
        kicker = f'{html.escape(a["kicker"])} &nbsp; / &nbsp; {html.escape(a["league"])}'
        meta = f'{html.escape(a["dateLabel"])} · {html.escape(a["readTime"])}'
        cards.append(
            f'<a class="card" href="{html.escape(a["slug"])}" data-category="{cat}">'
            f'<div class="card-meta"><div class="label kicker">{kicker}</div>'
            f'<span class="card-date">{meta}</span></div>'
            f'<h3>{a["titleHtml"]}</h3>'
            f'<p>{html.escape(a["deck"])}</p>'
            '<span class="storylink">Read article <span>→</span></span></a>'
        )
    return '<div class="article-grid">\n' + "\n".join(cards) + "\n</div>"


def render_related_section(current_slug: str, articles: list[dict]) -> str:
    others = [a for a in articles if a["slug"] != current_slug][:3]
    cards = []
    for a in others:
        cards.append(
            f'<a class="rel-card" href="{html.escape(a["slug"])}">'
            f'<span class="rel-cat">{html.escape(a["category"])} · {html.escape(a["readTime"])}</span>'
            f'<h3>{a["titleHtml"]}</h3>'
            f'<p>{html.escape(a["deck"])}</p>'
            '<span class="rel-more">Read article →</span></a>'
        )
    return (
        '<!-- RELATED:START -->\n'
        '<section class="related" aria-label="More from The Cricket Economist">\n'
        '<div class="label kicker">Keep reading</div>\n'
        '<h2>More from The Cricket Economist</h2>\n'
        '<div class="related-grid">\n'
        + "\n".join(cards)
        + '\n</div>\n</section>\n'
        '<!-- RELATED:END -->'
    )


def build_index(articles: list[dict], world: dict) -> str:
    lead = next((a for a in articles if a.get("featured")), articles[0])
    updated = world["updatedLabel"]
    page_title = "The Cricket Economist · Cricket Data Analysis, Economics & Global Briefing"
    page_desc = (
        "Data-driven cricket articles, IPL analytics, interactive auction tools, and a curated "
        "global cricket briefing by Venkat Prabhu."
    )
    home_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "url": f"{SITE_URL}/",
                "name": SITE_NAME,
                "description": page_desc,
                "publisher": {"@id": f"{SITE_URL}/#org"},
            },
            {
                "@type": "Organization",
                "@id": f"{SITE_URL}/#org",
                "name": SITE_NAME,
                "url": f"{SITE_URL}/",
                "founder": {"@id": f"{SITE_URL}/#author"},
            },
            {
                "@type": "Person",
                "@id": f"{SITE_URL}/#author",
                "name": AUTHOR_NAME,
                "url": f"{SITE_URL}/#about",
            },
        ],
    }
    seo = seo_block(
        canonical_path="/",
        title=page_title,
        description=page_desc,
        og_type="website",
        og_image="assets/og/home.png",
        json_ld=home_ld,
    )

    wire_items = []
    for item in world["aroundTheGrounds"]:
        wire_items.append(
            "<li>"
            f'<span class="wire-tag">{html.escape(item["tag"])}</span>'
            f'<h3>{html.escape(item["headline"])}</h3>'
            f'<p>{html.escape(item["summary"])}</p>'
            "</li>"
        )

    num = world["numberOfTheWeek"]
    money_items = []
    for m in world["moneyAndGovernance"]:
        money_items.append(
            f'<li><strong>{html.escape(m["label"])}</strong>'
            f'<p>{html.escape(m["text"])}</p></li>'
        )

    cal_items = []
    for c in world["onTheCalendar"]:
        cal_items.append(
            f'<li><span class="cal-win">{html.escape(c["window"])}</span>'
            f'<strong>{html.escape(c["title"])}</strong>'
            f'<p>{html.escape(c["detail"])}</p></li>'
        )

    cover = lead.get("cover", "assets/oval.svg")
    cover_alt = lead.get("coverAlt", "An illustrated red cricket ball above a floodlit cricket ground")

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(page_desc)}">
{seo}
<link rel="icon" href="assets/ball.svg">
<link rel="stylesheet" href="style.css">
<link rel="stylesheet" href="issue.css">
<link rel="stylesheet" href="editorial.css">
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
{build_header(updated, active="home")}
<main id="main" class="wrap">

<section class="front" aria-label="Featured article and global cricket briefing">
<div class="lead-story">
<div class="label kicker">Featured article &nbsp; / &nbsp; {html.escape(lead["league"])}</div>
<a href="{html.escape(lead["slug"])}" aria-label="Read {html.escape(lead["plainTitle"])}"><img class="cover" width="840" height="590" src="{html.escape(cover)}" alt="{html.escape(cover_alt)}"></a>
<h1>{lead["titleHtml"]}</h1>
<p class="deck">{html.escape(lead["deck"])}</p>
<div class="by">By <strong>Venkat Prabhu</strong> &nbsp; · &nbsp; {html.escape(lead["readTime"])}</div>
<a class="storylink" href="{html.escape(lead["slug"])}">Read the article <span>→</span></a>
</div>

<aside class="rail" aria-labelledby="rail-title">
<div class="rail-head">
<div class="label kicker">World briefing</div>
<span class="stamp">Updated {html.escape(updated)}</span>
</div>
<h2 id="rail-title">Around the grounds</h2>
<p class="rail-intro">The storylines, results, and numbers moving cricket across the globe right now.</p>
<ul class="wire">
{"".join(wire_items)}
</ul>
<a class="storylink" href="#world">Full global desk <span>↓</span></a>
</aside>
</section>

<section class="articles-band" id="articles" aria-labelledby="articles-title">
<div class="sec-head">
<div>
<div class="label kicker">Data-driven journalism</div>
<h2 id="articles-title">Articles</h2>
</div>
<a class="sec-link" href="articles.html">Browse full archive →</a>
</div>
{render_filter_bar(articles)}
{render_article_cards(articles)}
</section>

<section class="world-band" id="world" aria-labelledby="world-title">
<div class="sec-head">
<div>
<div class="label kicker">Global desk &nbsp; / &nbsp; Updated {html.escape(updated)}</div>
<h2 id="world-title">The world in cricket</h2>
</div>
<span class="stamp">{html.escape(world["editionNote"])}</span>
</div>
<div class="world-grid">
<div class="world-col">
<div class="stat-box">
<div class="world-sub">Number of the week</div>
<div class="stat-num">{html.escape(num["stat"])}</div>
<div class="stat-lead">{html.escape(num["headline"])}</div>
<p class="stat-copy">{html.escape(num["summary"])}</p>
<div class="split-bar">
<div class="split-track" role="img" aria-label="{html.escape(num["barLeftLabel"])} versus {html.escape(num["barRightLabel"])}"><div class="split-fill" style="width:{int(num["barPct"])}%"></div></div>
<div class="split-labels"><span>{html.escape(num["barLeftLabel"])}</span><span>{html.escape(num["barRightLabel"])}</span></div>
</div>
</div>
</div>

<div class="world-col">
<div class="world-sub">Money &amp; governance</div>
<h3>The business of the game</h3>
<ul class="brief-list">
{"".join(money_items)}
</ul>
</div>

<div class="world-col">
<div class="world-sub">On the calendar</div>
<h3>What’s in play &amp; next up</h3>
<ul class="brief-list">
{"".join(cal_items)}
</ul>
</div>
</div>
</section>

<div class="grid">
<section id="calculator" aria-labelledby="calc-title">
<div class="label kicker">Interactive tools</div>
<h2 id="calc-title">The auction calculator</h2>
<p>Give every team the same purse. What would each bid take out of it?</p>
<div class="controls">
<label>Player &amp; season<select id="player">
<option value="0">MS Dhoni · 2008</option><option value="1">Andrew Symonds · 2008</option><option value="2">Rishabh Pant · 2025</option><option value="3">Shreyas Iyer · 2025</option><option value="4">Venkatesh Iyer · 2025</option>
</select></label>
<label>Hypothetical purse <b id="amount">₹120 cr</b><input id="purse" type="range" min="50" max="200" step="5" value="120"></label>
</div>
<div class="result" aria-live="polite">
<div><span id="price">₹36 cr</span> <small id="share">30% of the purse</small></div>
<div class="bar"><div id="portion"></div></div>
<div id="explain">MS Dhoni: $1.5m ÷ $5m × ₹120 cr. That leaves ₹84 cr.</div></div>
<p class="note">2008 uses the contracted-player cap; 2025 uses the full auction purse, before retentions. Different rules, same calculation. This is a budget comparison, not a salary prediction. <a href="dhoni.html#sources">Sources &amp; method</a></p>
<noscript>Enable JavaScript to change the player or purse.</noscript>
</section>
<aside><div class="label kicker">Companion essay</div><h2>Was Dhoni a <em>bigger bet</em> than Pant?</h2><p>Chennai paid $1.5 million. Lucknow paid ₹27 crore. Which bid took a bigger slice of the budget?</p><a class="storylink" href="dhoni.html">Read the auction story <span>→</span></a></aside>
</div>

{ABOUT_HTML}
</main>
<script src="auction.js"></script>
<script src="site.js"></script>
{FOOTER_HTML}
</body></html>
"""


def build_articles_page(articles: list[dict], world: dict) -> str:
    updated = world["updatedLabel"]
    page_title = "All Articles · The Cricket Economist"
    page_desc = (
        "Browse every data-driven cricket investigation, IPL study, and economics essay "
        "published in The Cricket Economist."
    )
    archive_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": page_title,
        "description": page_desc,
        "url": f"{SITE_URL}/articles",
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx + 1,
                    "url": f'{SITE_URL}{a["canonicalPath"]}',
                    "name": a["plainTitle"],
                }
                for idx, a in enumerate(articles)
            ],
        },
    }
    seo = seo_block(
        canonical_path="/articles",
        title=page_title,
        description=page_desc,
        og_type="website",
        og_image="assets/og/articles.png",
        json_ld=archive_ld,
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(page_desc)}">
{seo}
<link rel="icon" href="assets/ball.svg">
<link rel="stylesheet" href="style.css">
<link rel="stylesheet" href="issue.css">
<link rel="stylesheet" href="editorial.css">
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
{build_header(updated, active="articles")}
<main id="main" class="wrap">
<section class="page-intro">
<div class="label kicker">The archive</div>
<h1>All <em>articles</em></h1>
<p class="deck">Evidence-led investigations into cricket’s margins, incentives, and economics—built from ball-by-ball records and public auction ledgers.</p>
</section>
<section class="articles-band" style="border-bottom:0" aria-label="Article archive">
{render_filter_bar(articles)}
{render_article_cards(articles)}
</section>
</main>
<script src="site.js"></script>
{FOOTER_HTML}
</body></html>
"""


def sync_article_pages(articles: list[dict], world: dict) -> None:
    updated = world["updatedLabel"]
    new_header = build_header(updated, active="articles")
    header_re = re.compile(r"<header class=\"wrap\">.*?</header>", re.DOTALL)
    footer_re = re.compile(r"<footer id=\"newsletter\">.*?</footer>", re.DOTALL)
    title_re = re.compile(r"<title>.*?</title>", re.DOTALL)
    desc_re = re.compile(r'<meta name="description" content="[^"]*">')
    seo_re = re.compile(r"<!-- SEO:START -->.*?<!-- SEO:END -->\n?", re.DOTALL)
    related_re = re.compile(r"<!-- RELATED:START -->.*?<!-- RELATED:END -->\n?", re.DOTALL)

    for a in articles:
        path = SITE / a["slug"]
        if not path.exists():
            continue
        text = path.read_text()

        seo_title = a.get("seoTitle", f'{a["plainTitle"]} · {SITE_NAME}')
        seo_desc = a.get("seoDescription", a["deck"])
        canonical_url = f'{SITE_URL}{a["canonicalPath"]}'
        img_url = f'{SITE_URL}/{a["ogImage"].lstrip("/")}'
        article_ld = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": a["plainTitle"],
            "description": seo_desc,
            "image": img_url,
            "datePublished": a["date"],
            "dateModified": a["date"],
            "author": {"@type": "Person", "name": AUTHOR_NAME, "url": f"{SITE_URL}/#about"},
            "publisher": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
            "mainEntityOfPage": {"@type": "WebPage", "@id": canonical_url},
            "keywords": ", ".join(a.get("keywords", [])),
        }
        seo = seo_block(
            canonical_path=a["canonicalPath"],
            title=seo_title,
            description=seo_desc,
            og_type="article",
            og_image=a["ogImage"],
            json_ld=article_ld,
        )

        text = title_re.sub(f"<title>{html.escape(seo_title)}</title>", text, count=1)
        text = desc_re.sub(f'<meta name="description" content="{html.escape(seo_desc)}">', text, count=1)
        text = seo_re.sub("", text)
        text = text.replace('<link rel="icon"', f'{seo}\n<link rel="icon"', 1)

        if 'href="editorial.css"' not in text:
            text = text.replace(
                "</head>",
                '<link rel="stylesheet" href="editorial.css">\n</head>',
                1,
            )
        if '<body id="top">' not in text:
            text = text.replace("<body>", '<body id="top">', 1)

        text = header_re.sub(new_header, text, count=1)
        text = footer_re.sub(FOOTER_HTML, text, count=1)
        text = text.replace(
            '<a class="storylink" href="index.html#stories">Back to the issue <span>→</span></a>',
            '<a class="storylink" href="articles.html">Browse all articles <span>→</span></a>',
        )

        text = related_re.sub("", text)
        related_html = render_related_section(a["slug"], articles)
        text = text.replace("</article>", f"\n{related_html}\n</article>", 1)

        path.write_text(text)


def build_sitemap(articles: list[dict], world: dict) -> str:
    updated = world["updatedDate"]
    entries = [
        (f"{SITE_URL}/", updated, "1.0"),
        (f"{SITE_URL}/articles", updated, "0.9"),
    ]
    for a in articles:
        entries.append((f'{SITE_URL}{a["canonicalPath"]}', a["date"], "0.8"))
    urls = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{mod}</lastmod>\n    <priority>{prio}</priority>\n  </url>"
        for loc, mod, prio in entries
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n"
        "</urlset>\n"
    )


def build_rss(articles: list[dict], world: dict) -> str:
    build_dt = dt.datetime.strptime(world["updatedDate"], "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
    pub_rfc = email.utils.format_datetime(build_dt)
    items = []
    for a in articles:
        item_dt = dt.datetime.strptime(a["date"], "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
        link = f'{SITE_URL}{a["canonicalPath"]}'
        desc = a.get("seoDescription", a["deck"])
        items.append(
            "    <item>\n"
            f'      <title>{html.escape(a["plainTitle"])}</title>\n'
            f"      <link>{link}</link>\n"
            f'      <guid isPermaLink="true">{link}</guid>\n'
            f"      <pubDate>{email.utils.format_datetime(item_dt)}</pubDate>\n"
            f"      <author>editor@cricketeconomist.com ({AUTHOR_NAME})</author>\n"
            f'      <category>{html.escape(a["category"])}</category>\n'
            f"      <description>{html.escape(desc)}</description>\n"
            "    </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{SITE_NAME}</title>\n"
        f"    <link>{SITE_URL}/</link>\n"
        f'    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml" />\n'
        "    <description>Data-driven cricket investigations, economics, and global briefings by Venkat Prabhu.</description>\n"
        "    <language>en</language>\n"
        f"    <lastBuildDate>{pub_rfc}</lastBuildDate>\n"
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n"
    )


def main() -> None:
    articles = json.loads((DATA / "articles.json").read_text())
    world = json.loads((DATA / "world.json").read_text())
    (SITE / "index.html").write_text(build_index(articles, world))
    (SITE / "articles.html").write_text(build_articles_page(articles, world))
    sync_article_pages(articles, world)
    (SITE / "sitemap.xml").write_text(build_sitemap(articles, world))
    (SITE / "feed.xml").write_text(build_rss(articles, world))
    print(f"Built index.html, articles.html, sitemap.xml, feed.xml, and synced {len(articles)} articles.")


if __name__ == "__main__":
    main()
