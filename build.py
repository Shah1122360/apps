"""Builds <app>/index.html for every app in apps.json.

Run:  python build.py
Each app folder also keeps its own privacy.html, terms.html and img/ (icon.png, shot1..N.webp).
"""
import json
import html
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).parent
PLAY_ICON = ('<svg viewBox="0 0 24 24" fill="currentColor"><path d="M3.6 1.8 13.8 12 3.6 22.2c-.4-.2-.6-.6-.6-1.1V2.9c0-.5.2-.9.6-1.1Z'
             'm11.3 11.3 2.4 2.4-11 6.3 8.6-8.7Zm3.6-4.2 2.6 1.5c.9.5.9 1.8 0 2.3l-2.6 1.5-2.6-2.6 2.6-2.7ZM6.3 2.2l11 6.3-2.4 2.4-8.6-8.7Z"/></svg>')
E = html.escape
STATS_URL = "https://raw.githubusercontent.com/Shah1122360/apps/main/stats.json"


def S(text, a):
    """Escape text and turn {downloads}/{rating}/{reviews} into live-updating spans."""
    out = E(text)
    for k in ("downloads", "rating", "reviews"):
        out = out.replace("{" + k + "}", f'<span data-stat="{k}">{E(a.get(k) or "")}</span>')
    return out


def play_btn(url):
    # Google's official, unmodified "Get it on Google Play" badge.
    return (f'<a class="gp-badge" href="{url}" target="_blank" rel="noopener">'
            '<img src="../assets/google-play-badge.png" alt="Get it on Google Play" width="646" height="250"></a>')


def review_card(name, text):
    return (f'<div class="review"><div class="stars">★★★★★</div><p>"{E(text)}"</p>'
            f'<div class="who"><span class="av">{E(name[0])}</span><span>{E(name)}<br>'
            '<small>Google Play review</small></span></div></div>')


def page(key, a):
    url = f"https://play.google.com/store/apps/details?id={a['package']}"
    name = E(a["name"])
    feats = "".join(
        f'<div class="card reveal" data-delay="{(i % 4) * 80}"><div class="emoji">{ic}</div><h3>{E(t)}</h3><p>{E(d)}</p></div>'
        for i, (ic, t, d) in enumerate(a["features"]))
    stats = "".join(f'<div class="stat"><b>{S(v, a)}</b><span>{E(l)}</span></div>' for v, l in a["stats"])
    strip = "".join(f"<span>{E(s)}</span>" for s in a["strip"])
    about = "".join(f"<p>{E(p)}</p>" for p in a["about"])
    chips = "".join(
        f'<h3>{E(h)}</h3><div class="chips">' + "".join(f"<span>{E(c)}</span>" for c in items) + "</div>"
        for h, items in a["chips"])
    notice = f'<div class="notice">{a["notice"]}</div>' if a["notice"] else ""
    steps = "".join(
        f'<div class="step reveal" data-delay="{i * 100}"><h3>{E(t)}</h3><p>{E(d)}</p></div>'
        for i, (t, d) in enumerate(a["steps"]))
    shots = "".join(
        f'<div class="phone"><img src="img/shot{i}.webp" alt="{name} screenshot {i}" width="506" height="900" loading="lazy"></div>'
        for i in range(1, a["shots"] + 1))
    faq = "".join(f"<details class=\"reveal\"><summary>{E(q)}</summary><p>{E(ans)}</p></details>" for q, ans in a["faq"])

    five = a["five"]
    half = (len(five) + 1) // 2
    row1 = "".join(review_card(n, t) for n, t in five[:half])
    row2 = "".join(review_card(n, t) for n, t in five[half:])
    quotes = "".join(f"<span><b>★★★★★</b>\"{E(t if len(t) < 70 else t[:67].rsplit(' ', 1)[0] + '…')}\" <i>– {E(n)}</i></span>"
                     for n, t in five)
    if a["rating"]:
        score = (f'<div class="score reveal"><div class="big">{S("{rating}", a)}</div><div><div class="stars">★★★★★</div>'
                 f'<div style="color:var(--text2)">{S("{reviews}", a)} reviews on Google Play</div></div></div>')
    else:
        score = ""
    rows = f'<div class="review-row"><div class="track">{row1}</div></div>'
    if row2:
        rows += f'<div class="review-row rev"><div class="track">{row2}</div></div>'

    n_ui = a.get("ui", 0)
    if n_ui:
        screens = "".join(f'<img class="{'on' if i == 1 else ''}" src="img/ui{i}.webp" alt="{name} app screen {i}"{'' if i == 1 else ' loading="lazy"'}>'
                          for i in range(1, n_ui + 1))
    else:
        screens = f'<img class="on" src="img/shot1.webp" alt="{name} on a phone">'
    dots = ('<div class="dots">' + "".join(f'<i class="{"on" if i == 0 else ""}"></i>' for i in range(n_ui)) + "</div>") if n_ui > 1 else ""
    about_img = "img/ui2.webp" if n_ui >= 2 else ("img/ui1.webp" if n_ui else "img/shot2.webp")
    c1, c2 = a["chip1"], a["chip2"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | TechBee</title>
<meta name="description" content="{E(a['description'])}">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{E(a['description'])}">
<meta property="og:image" content="img/icon.png">
<meta name="theme-color" content="{a['colors'].split('--bg:')[1].split(';')[0]}">
<link rel="icon" href="img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/style.css">
<style>:root{{{a['colors']}}}</style>
</head>
<body data-app="{key}" data-stats="{STATS_URL}">

<header><div class="wrap">
  <a class="brand" href="#"><img src="img/icon.png" alt="">{E(a['short'])}</a>
  <nav><a href="#features">Features</a><a href="#screenshots">Screenshots</a><a href="#reviews">Reviews</a><a href="#faq">FAQ</a><a class="btn-sm" href="{url}" target="_blank" rel="noopener">Download</a></nav>
</div></header>

<section class="hero">
  <div class="blob b1"></div><div class="blob b2"></div>
  <div class="wrap">
    <div class="reveal">
      <div class="pill"><img src="img/icon.png" alt=""><span>by <b>TechBee</b> · Free on Google Play</span></div>
      <h1>{a['h1']}</h1>
      <p class="lead">{E(a['lead'])}</p>
      <div class="btns">{play_btn(url)}<a class="btn ghost" href="#features">See features</a></div>
      <div class="stats">{stats}</div>
    </div>
    <div class="device reveal" data-delay="150">
      <div class="phone"><div class="screens">{screens}</div></div>{dots}
      <div class="chip c1"><span class="ic">{c1[0]}</span><span>{S(c1[1], a)}<small>{S(c1[2], a)}</small></span></div>
      <div class="chip c2"><span class="ic">{c2[0]}</span><span>{S(c2[1], a)}<small>{S(c2[2], a)}</small></span></div>
    </div>
  </div>
</section>

<div class="quote-strip"><div class="track">{quotes}</div></div>

<section id="features" class="alt"><div class="wrap">
  <div class="head reveal"><span class="eyebrow grad-text">Features</span><h2 class="title">{E(a['features_title'])}</h2><p class="sub">{E(a['features_sub'])}</p></div>
  <div class="grid">{feats}</div>
</div></section>

<section id="about"><div class="wrap split">
  <div class="reveal"><div class="phone"><img src="{about_img}" alt="{name} screenshot" loading="lazy"></div></div>
  <div class="about reveal" data-delay="120">
    <span class="eyebrow grad-text">About the app</span>
    <h2 class="title" style="color:var(--text);margin-bottom:18px">Why people love {E(a['short'])}</h2>
    {about}{chips}{notice}
  </div>
</div></section>

<section class="alt"><div class="wrap">
  <div class="head reveal"><span class="eyebrow grad-text">How it works</span><h2 class="title">Get Started in 3 Easy Steps</h2></div>
  <div class="steps">{steps}</div>
</div></section>

<section id="screenshots"><div class="wrap">
  <div class="head reveal"><span class="eyebrow grad-text">Screenshots</span><h2 class="title">See It in Action</h2><p class="sub">Swipe or use the arrows to look around the app.</p></div>
  <div class="carousel reveal"><div class="shots">{shots}</div>
  <div class="arrows"><button data-dir="-1" aria-label="Previous">←</button><button data-dir="1" aria-label="Next">→</button></div></div>
</div></section>

<section id="reviews" class="alt">
  <div class="wrap"><div class="head reveal"><span class="eyebrow grad-text">Reviews</span><h2 class="title">Loved by Our Users</h2>
  <div class="badge5">★★★★★ &nbsp;Real 5-star reviews from Google Play</div></div>
  {score}</div>
  {rows}
</section>

<section id="faq"><div class="wrap">
  <div class="head reveal"><span class="eyebrow grad-text">FAQ</span><h2 class="title">Questions? We've Got Answers</h2></div>
  <div class="faq">{faq}</div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="cta-box reveal"><img src="img/icon.png" alt=""><h2>{E(a['cta'])}</h2><p>Free to download on Google Play.</p>{play_btn(url)}</div>
</div></section>

<footer><div class="wrap">
  <div class="foot">
    <div><div class="brand"><img src="img/icon.png" alt="">{name}</div><p>{E(a['description'])}</p></div>
    <div><h4>App</h4><a href="#features">Features</a><a href="#screenshots">Screenshots</a><a href="#reviews">Reviews</a><a href="{url}" target="_blank" rel="noopener">Google Play</a></div>
    <div><h4>Support</h4><a href="mailto:shahkhan7713@gmail.com">shahkhan7713@gmail.com</a><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms of Use</a></div>
  </div>
  <div class="copy">© 2026 TechBee. All rights reserved.<br><small>Google Play and the Google Play logo are trademarks of Google LLC.</small></div>
</div></footer>

<script src="../assets/site.js"></script>
</body>
</html>
"""


def asset_version():
    h = hashlib.sha1()
    for f in ("style.css", "site.js"):
        h.update((ROOT / "assets" / f).read_bytes())
    return h.hexdigest()[:8]


def versioned(text, v):
    # Point pages at ../assets/style.css?v=<hash> so browsers load new styles after every change.
    return re.sub(r"\.\./assets/(style\.css|site\.js)(\?v=\w+)?",
                  lambda m: f"../assets/{m.group(1)}?v={v}", text)


def main():
    v = asset_version()
    apps = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    for key, a in apps.items():
        out = ROOT / key / "index.html"
        out.write_text(versioned(page(key, a), v), encoding="utf-8", newline="\n")
        for legal in ("privacy.html", "terms.html"):
            f = ROOT / key / legal
            if f.exists():
                f.write_text(versioned(f.read_text(encoding="utf-8"), v), encoding="utf-8", newline="\n")
        print("built", out.relative_to(ROOT), "assets v=" + v)


if __name__ == "__main__":
    main()
