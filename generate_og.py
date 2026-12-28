#!/usr/bin/env python3
"""Generate 1200x630 editorial Open Graph PNG cards for The Cricket Economist."""
from __future__ import annotations

import html
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "site"
OG_DIR = SITE / "assets" / "og"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def render_card_html(kicker: str, title_html: str, deck: str, footer_right: str) -> str:
    serif = (SITE / "assets" / "source-serif-4.woff2").resolve().as_uri()
    serif_it = (SITE / "assets" / "source-serif-4-italic.woff2").resolve().as_uri()
    sans = (SITE / "assets" / "source-sans-3.woff2").resolve().as_uri()
    ball_svg = (SITE / "assets" / "ball.svg").resolve().as_uri()
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:'Source Serif 4';src:url('{serif}') format('woff2');font-weight:400 700;font-style:normal}}
@font-face{{font-family:'Source Serif 4';src:url('{serif_it}') format('woff2');font-weight:400 700;font-style:italic}}
@font-face{{font-family:'Source Sans 3';src:url('{sans}') format('woff2');font-weight:400 700;font-style:normal}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;height:630px;background:#ffffff;color:#113e34;font-family:'Source Sans 3',Arial,sans-serif;overflow:hidden;position:relative;display:flex;flex-direction:column;justify-content:space-between;padding:54px 72px 48px}}
body:before{{content:'';position:absolute;top:0;left:0;right:0;height:12px;background:#113e34}}
body:after{{content:'';position:absolute;top:12px;left:0;right:0;height:4px;background:#943629}}
.top{{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #d5d8d5;padding-bottom:20px}}
.brand{{display:flex;align-items:center;gap:14px;font:700 30px/1 'Source Serif 4',Georgia,serif;letter-spacing:-.03em;color:#113e34}}
.brand img{{width:28px;height:28px}}
.domain{{font:700 14px/1 'Source Sans 3',Arial,sans-serif;letter-spacing:.15em;text-transform:uppercase;color:#55625a}}
.mid{{margin:auto 0;padding:24px 0}}
.kicker{{display:flex;align-items:center;gap:12px;font:700 14px/1 'Source Sans 3',Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#943629;margin-bottom:22px}}
.kicker:before{{content:'';width:34px;height:2.5px;background:#943629}}
h1{{font:600 60px/1.06 'Source Serif 4',Georgia,serif;letter-spacing:-.028em;color:#113e34;max-width:20ch;margin-bottom:22px}}
h1 em{{color:#943629;font-style:italic}}
p{{font:400 23px/1.48 'Source Serif 4',Georgia,serif;color:#1f2b26;max-width:54ch}}
.foot{{display:flex;align-items:center;justify-content:space-between;border-top:3px double #113e34;padding-top:18px;font:16px/1 'Source Sans 3',Arial,sans-serif;color:#53605a}}
.foot strong{{color:#113e34}}
.pill{{font:700 13px/1 'Source Sans 3',Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#943629}}
</style></head><body>
<div class="top">
  <div class="brand"><img src="{ball_svg}" alt="">The Cricket Economist</div>
  <div class="domain">cricketeconomist.com</div>
</div>
<div class="mid">
  <div class="kicker">{html.escape(kicker)}</div>
  <h1>{title_html}</h1>
  <p>{html.escape(deck)}</p>
</div>
<div class="foot">
  <div>By <strong>Venkat Prabhu</strong> &nbsp; · &nbsp; Data, economics &amp; the game</div>
  <div class="pill">{html.escape(footer_right)}</div>
</div>
</body></html>"""


def screenshot(html_text: str, out_path: Path) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as tmp:
        tmp.write(html_text)
        tmp_path = Path(tmp.name)
    try:
        subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1200,630",
                f"--screenshot={out_path}",
                tmp_path.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> None:
    OG_DIR.mkdir(parents=True, exist_ok=True)
    articles = json.loads((SITE / "data" / "articles.json").read_text())

    cards = [
        (
            OG_DIR / "home.png",
            "Data-driven cricket journalism",
            "Cricket, through the <em>lens of data</em>",
            "Evidence-led investigations, interactive tools, and a curated global briefing on the game’s biggest storylines.",
            "Articles · World Briefing",
        ),
        (
            OG_DIR / "articles.png",
            "The archive",
            "All <em>articles</em>",
            "Investigations into cricket’s margins, incentives, and economics—built from ball-by-ball records and auction ledgers.",
            f"{len(articles)} investigations",
        ),
    ]

    for a in articles:
        out = SITE / a["ogImage"]
        cards.append(
            (
                out,
                f'{a["kicker"]} / {a["league"]}',
                a["titleHtml"],
                a["deck"],
                a["readTime"],
            )
        )

    for out_path, kicker, title_html, deck, right in cards:
        screenshot(render_card_html(kicker, title_html, deck, right), out_path)
        print(f"Generated {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
