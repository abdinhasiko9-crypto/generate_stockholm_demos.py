import os
import re
import unicodedata
from datetime import datetime

OUT_DIR = "demos"

# Format: (omrade, foretag, bransch, gata, postort, telefon_visas, telefon_tel)
FORETAG_STOCKHOLM = [
    ("Södermalm", "Söder Pizzeria & Kök", "matstalle", "Götgatan 45", "118 26 Stockholm", "08-501 201 10", "0850120110"),
    ("Vasastan", "Oden Bil & Service", "verkstad_butik", "Odengatan 62", "113 22 Stockholm", "08-501 202 20", "0850120220"),
    ("Östermalm", "Atelier Östermalm Hair & Spa", "salong_lyx", "Biblioteksgatan 18", "111 46 Stockholm", "08-501 203 30", "0850120330"),
    ("Kungsholmen", "Kungsholmens Café & Bageri", "matstalle", "Fleminggatan 34", "112 32 Stockholm", "08-501 204 40", "0850120440"),
    ("Solna", "Solna Däck & Verkstad", "verkstad_butik", "Solnavägen 29", "171 35 Solna", "08-501 205 50", "0850120550"),
    ("Sundbyberg", "Sundbyberg Barber & Beauty", "salong_lyx", "Sturegatan 12", "172 31 Sundbyberg", "08-501 206 60", "0850120660"),
    ("Nacka", "Nacka Trädgård & Butik", "verkstad_butik", "Värmdövägen 110", "131 41 Nacka", "08-501 207 70", "0850120770"),
    ("Huddinge", "Huddinge Grill & Kebab", "matstalle", "Kommunalvägen 14", "141 35 Huddinge", "08-501 208 80", "0850120880"),
    ("Täby", "Täby Hud & Klinik", "salong_lyx", "Biblioteksgången 5", "183 30 Täby", "08-501 209 90", "0850120990"),
    ("Kista", "Kista Street Food", "matstalle", "Kistagången 16", "164 40 Kista", "08-501 210 10", "0850121010"),
    ("Upplands Väsby", "Väsby Salong & Barber", "salong_lyx", "Dragonvägen 8", "194 61 Upplands Väsby", "08-501 211 11", "0850121111"),
    ("Upplands Väsby", "Väsby Bil & Reservdelar", "verkstad_butik", "Stockholmsvägen 42", "194 35 Upplands Väsby", "08-501 212 12", "0850121212"),
]

POSTER_PER_NIVA = {
    "qr": [
        ("Dagens rätt", "129 kr", "Serveras med sallad, bröd och dryck."),
        ("Husets special", "159 kr", "Nyklagat med råvaror för säsongen."),
        ("Barnportion", "89 kr", "Mindre portion för yngre gäster."),
        ("Dryck & tillbehör", "29 kr", "Läsk, kaffe eller extra sås."),
    ],
    "basic": [
        ("Standardservice & kontroll", "890 kr", "Tydlig genomgång och fast pris."),
        ("Felsökning & rådgivning", "650 kr", "Snabb diagnos innan åtgärd."),
        ("Butikssortiment & delar", "Enligt prislista", "Direkt i butik eller på förfrågan."),
        ("Säsongskontroll", "490 kr", "Genomgång inför ny säsong."),
    ],
    "premium": [
        ("Signaturbehandling", "950 kr", "Skräddarsydd helhetsbehandling med konsultation."),
        ("Detalj & styling", "590 kr", "Noggrann finish med utvalda produkter."),
        ("VIP-paket", "1 450 kr", "Förlängd sittning i lugn miljö."),
        ("Konsultation", "Vid förfrågan", "Personlig rådgivning anpassad efter behov."),
    ],
}

TIDER = [
    ("Måndag – Fredag", "09:00–18:00"),
    ("Lördag", "10:00–15:00"),
    ("Söndag", "Stängt"),
]

BRANSCH_TILL_NIVA = {
    "matstalle": "qr",
    "restaurang": "qr",
    "pizzeria": "qr",
    "cafe": "qr",
    "verkstad": "basic",
    "butik": "basic",
    "affar": "basic",
    "verkstad_butik": "basic",
    "salong": "premium",
    "lyx": "premium",
    "salong_lyx": "premium",
}


def slugify(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(text or ""))
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii").lower()
    cleaned = re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
    return cleaned or "post"


def resolve_niva(bransch: str) -> str:
    key = slugify(bransch).replace("-", "_")
    return BRANSCH_TILL_NIVA.get(key, "basic")


def build_qr_html(foretag: str, omrade: str, gata: str, postort: str, tel_visas: str, tel_url: str) -> str:
    items_html = "\n".join(
        f'<div class="item"><div><strong>{titel}</strong><small>{note}</small></div><span>{pris}</span></div>'
        for titel, pris, note in POSTER_PER_NIVA["qr"]
    )
    hours_html = "\n".join(
        f'<div class="row"><span>{dag}</span><strong>{tid}</strong></div>'
        for dag, tid in TIDER
    )
    return f"""<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{foretag} — QR-meny</title>
<style>
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  padding: 20px;
  font-family: system-ui, -apple-system, sans-serif;
  background: #141413;
  color: #f6f6f4;
}}
.wrap {{
  max-width: 440px;
  margin: 0 auto;
  background: #1e1e1c;
  border: 1px solid #33332f;
  border-radius: 12px;
  padding: 22px;
}}
h1 {{ margin: 0 0 4px; font-size: 1.5rem; }}
.sub {{ margin: 0 0 18px; color: #b5b5ae; font-size: 0.9rem; }}
.item {{
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 0;
  border-top: 1px solid #2f2f2b;
}}
.item small {{ display: block; color: #a1a19a; margin-top: 2px; font-size: 0.82rem; }}
.item span {{ font-weight: 700; white-space: nowrap; }}
.hours {{ margin-top: 18px; padding-top: 14px; border-top: 1px solid #3a3a35; font-size: 0.85rem; color: #c7c7c0; }}
.row {{ display: flex; justify-content: space-between; padding: 4px 0; }}
.cta {{
  display: block;
  margin-top: 18px;
  text-align: center;
  padding: 12px;
  border-radius: 8px;
  background: #f6f6f4;
  color: #141413;
  font-weight: 700;
  text-decoration: none;
}}
</style>
</head>
<body>
  <div class="wrap">
    <h1>{foretag}</h1>
    <p class="sub">Meny &amp; priser · {omrade} ({gata}, {postort})</p>
    {items_html}
    <div class="hours">
      {hours_html}
    </div>
    <a class="cta" href="tel:{tel_url}">Ring {tel_visas}</a>
  </div>
</body>
</html>
"""


def build_basic_html(foretag: str, omrade: str, gata: str, postort: str, tel_visas: str, tel_url: str) -> str:
    cards_html = "\n".join(
        f"""<article class="card">
<div class="card-top"><h3>{titel}</h3><span class="tag">{pris}</span></div>
<p>{note}</p>
</article>"""
        for titel, pris, note in POSTER_PER_NIVA["basic"]
    )
    hours_html = "\n".join(
        f'<div class="hours-row"><span>{dag}</span><strong>{tid}</strong></div>'
        for dag, tid in TIDER
    )
    return f"""<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{foretag} — Basic</title>
<style>
:root {{
--bg: #f6f6f4;
--surface: #ffffff;
--ink: #181818;
--muted: #666666;
--line: #dddddd;
--accent: #222222;
--max: 980px;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
margin: 0;
background: var(--bg);
color: var(--ink);
font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
line-height: 1.6;
}}
a {{ color: inherit; text-decoration: none; }}
img {{ display: block; max-width: 100%; }}
.wrap {{ width: min(var(--max), calc(100% - 32px)); margin-inline: auto; }}

header {{
background: var(--surface);
border-bottom: 1px solid var(--line);
position: sticky;
top: 0;
z-index: 10;
}}
.nav {{
min-height: 64px;
display: flex;
align-items: center;
justify-content: space-between;
gap: 16px;
}}
.brand {{ font-weight: 700; font-size: 18px; }}
.nav-links {{ display: flex; gap: 20px; font-size: 14px; }}
.nav-links a:hover {{ text-decoration: underline; }}
.menu-btn {{
display: none;
padding: 8px 12px;
border: 1px solid var(--line);
background: var(--surface);
font-size: 14px;
cursor: pointer;
}}

.hero {{ padding: 64px 0; border-bottom: 1px solid var(--line); }}
.hero h1 {{ margin: 0 0 12px; font-size: clamp(32px, 6vw, 52px); line-height: 1.1; }}
.hero p {{ margin: 0 0 24px; max-width: 560px; color: var(--muted); }}
.btn {{
display: inline-block;
padding: 12px 18px;
background: var(--accent);
color: #ffffff;
border-radius: 4px;
font-size: 14px;
font-weight: 600;
}}

section {{ padding: 56px 0; border-bottom: 1px solid var(--line); }}
h2 {{ margin: 0 0 8px; font-size: 28px; }}
.lead {{ margin: 0 0 28px; color: var(--muted); }}

.list-grid {{
display: grid;
grid-template-columns: repeat(2, minmax(0, 1fr));
gap: 16px;
}}
.card {{
background: var(--surface);
border: 1px solid var(--line);
border-radius: 4px;
padding: 20px;
}}
.card-top {{
display: flex;
justify-content: space-between;
align-items: baseline;
gap: 12px;
margin-bottom: 8px;
}}
.card h3 {{ margin: 0; font-size: 18px; }}
.tag {{ font-weight: 700; white-space: nowrap; }}
.card p {{ margin: 0; color: var(--muted); font-size: 14px; }}

.gallery-grid {{
display: grid;
grid-template-columns: repeat(3, minmax(0, 1fr));
gap: 16px;
}}
.gallery-grid figure {{ margin: 0; background: var(--surface); border: 1px solid var(--line); padding: 10px; }}
.gallery-grid img {{ width: 100%; height: 180px; object-fit: cover; background: #e5e5e2; }}
.gallery-grid figcaption {{ margin-top: 8px; font-size: 13px; color: var(--muted); }}

.two-col {{
display: grid;
grid-template-columns: repeat(2, minmax(0, 1fr));
gap: 24px;
}}
.box {{
background: var(--surface);
border: 1px solid var(--line);
border-radius: 4px;
padding: 20px;
}}
.hours-row {{
display: flex;
justify-content: space-between;
padding: 8px 0;
border-bottom: 1px solid var(--line);
font-size: 14px;
}}
.hours-row:last-child {{ border-bottom: 0; }}

footer {{ padding: 28px 0; color: var(--muted); font-size: 14px; }}
.footer-inner {{ display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}

@media (max-width: 720px) {{
.menu-btn {{ display: inline-block; }}
.nav-links {{
display: none;
position: absolute;
top: 64px;
left: 0;
right: 0;
background: var(--surface);
border-bottom: 1px solid var(--line);
flex-direction: column;
padding: 16px;
gap: 12px;
}}
.nav-links.open {{ display: flex; }}
.list-grid, .gallery-grid, .two-col {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<header>
<div class="wrap nav">
<a class="brand" href="#top">{foretag}</a>
<button class="menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="nav-links">Meny</button>
<nav class="nav-links" id="nav-links" aria-label="Huvudmeny">
<a href="#erbjudanden">Erbjudanden</a>
<a href="#galleri">Galleri</a>
<a href="#info">Info</a>
</nav>
</div>
</header>

<main id="top">
<section class="hero">
<div class="wrap">
<h1>{foretag} — {omrade}</h1>
<p>Enkel introduktionstext som beskriver tjänster och butik i {omrade}.</p>
<a class="btn" href="#erbjudanden">Visa poster</a>
</div>
</section>

<section id="erbjudanden">
<div class="wrap">
<h2>Poster &amp; alternativ</h2>
<p class="lead">Kort beskrivning av listan nedan.</p>
<div class="list-grid">
{cards_html}
</div>
</div>
</section>

<section id="galleri">
<div class="wrap">
<h2>Bilder</h2>
<p class="lead">Byt ut bildfilerna mot egna bilder.</p>
<div class="gallery-grid">
<figure>
<img src="bild-1.jpg" alt="Platshållarbild 1">
<figcaption>Bildtext ett</figcaption>
</figure>
<figure>
<img src="bild-2.jpg" alt="Platshållarbild 2">
<figcaption>Bildtext två</figcaption>
</figure>
<figure>
<img src="bild-3.jpg" alt="Platshållarbild 3">
<figcaption>Bildtext tre</figcaption>
</figure>
</div>
</div>
</section>

<section id="info">
<div class="wrap two-col">
<div class="box">
<h2>Kontakt &amp; plats</h2>
<p class="lead">Fyll i valfri kontaktinfo eller plats här.</p>
<p><strong>Plats:</strong> {gata}, {postort}</p>
<p><strong>Kontakt:</strong> {tel_visas}</p>
</div>
<div class="box">
<h2>Tider</h2>
{hours_html}
</div>
</div>
</section>
</main>

<footer>
<div class="wrap footer-inner">
<span>{foretag} · {omrade}</span>
<span>© <span id="year"></span></span>
</div>
</footer>

<script>
document.getElementById("year").textContent = new Date().getFullYear();
const menuBtn = document.getElementById("menu-btn");
const navLinks = document.getElementById("nav-links");
menuBtn.addEventListener("click", () => {{
const open = navLinks.classList.toggle("open");
menuBtn.setAttribute("aria-expanded", String(open));
}});
navLinks.addEventListener("click", (e) => {{
if (e.target.tagName === "A") {{
navLinks.classList.remove("open");
menuBtn.setAttribute("aria-expanded", "false");
}}
}});
</script>
</body>
</html>
"""


def build_premium_html(foretag: str, omrade: str, gata: str, postort: str, tel_visas: str, tel_url: str) -> str:
    return f"""<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{foretag} — Premium</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Manrope:wght@500;700;800&display=swap" rel="stylesheet">
<style>
:root {{
color-scheme: light;
--paper: #f5f0e6;
--paper-deep: #ece3d4;
--ink: #211c18;
--muted: #5d5045;
--red: #a33329;
--red-dark: #81271f;
--line: #cfc2b0;
--night-muted: #d5c6b3;
--serif: "DM Serif Display", Georgia, serif;
--sans: Manrope, "Segoe UI", sans-serif;
--gutter: clamp(1.125rem, 5vw, 4rem);
--mobile-bar: 4rem;
}}

*, *::before, *::after {{ box-sizing: border-box; }}
[hidden] {{ display: none !important; }}
html {{ scroll-behavior: smooth; scroll-padding: 1.25rem 0 calc(var(--mobile-bar) + env(safe-area-inset-bottom) + 1rem); }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font: 500 1rem/1.6 var(--sans); padding-bottom: calc(var(--mobile-bar) + env(safe-area-inset-bottom)); }}
h1, h2, h3, p, figure, dl, dd, ul {{ margin: 0; }}
img {{ display: block; max-width: 100%; }}
a {{ color: inherit; text-underline-offset: .24em; }}
button {{ font: inherit; color: inherit; }}
button, summary {{ cursor: pointer; }}
:focus-visible {{ outline: 2px solid currentColor; outline-offset: 4px; }}
.wrap {{ width: min(100%, 90rem); margin-inline: auto; padding-inline: var(--gutter); }}
.sr-only, .skip:not(:focus) {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.skip:focus {{ position: absolute; top: .5rem; left: .5rem; z-index: 4; background: var(--paper); padding: .65rem 1rem; }}

.site-header {{ position: relative; z-index: 2; border-bottom: 1px solid var(--line); }}
.header-inner {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; min-height: 5rem; }}
.brand {{ display: inline-flex; align-items: center; gap: .72rem; text-decoration: none; line-height: 1; flex: none; }}
.brand strong {{ display: block; font: 400 1.7rem/.95 var(--serif); }}
.brand small {{ display: block; margin-top: .28rem; font-size: .61rem; font-weight: 800; letter-spacing: .115em; text-transform: uppercase; }}
.desktop-nav {{ display: none; }}
.site-header .header-book {{ display: none; }}
.mobile-nav summary {{ display: flex; min-height: 44px; align-items: center; gap: .6rem; font-size: .84rem; font-weight: 800; list-style: none; }}
.mobile-nav summary::-webkit-details-marker {{ display: none; }}
.menu-icon {{ width: .95rem; height: .55rem; border-block: 1.5px solid currentColor; }}
.mobile-nav[open] .menu-icon {{ height: .15rem; }}
.mobile-nav nav {{ position: absolute; top: 100%; left: 0; right: 0; padding: .35rem var(--gutter) .8rem; background: var(--paper); border-bottom: 1px solid var(--line); }}
.mobile-nav a, .desktop-nav a {{ display: flex; min-height: 44px; align-items: center; font-size: .89rem; font-weight: 800; text-decoration: none; }}
.mobile-nav a + a {{ border-top: 1px solid var(--line); }}
.site-header nav a:hover {{ color: var(--red); text-decoration: underline; }}

.button {{ display: inline-flex; min-height: 3.125rem; align-items: center; justify-content: space-between; gap: .65rem; padding: .65rem 1rem; border: 1px solid transparent; font-size: .87rem; font-weight: 800; text-decoration: none; }}
.button span {{ font-size: 1rem; line-height: 1; transition: transform 180ms ease; }}
.button:hover span {{ transform: translate(2px, -2px); }}
.button:focus-visible {{ outline-color: var(--red); }}
.button-red {{ background: var(--red); color: var(--paper); }}
.button-red:hover {{ background: var(--red-dark); }}
.button-dark {{ background: var(--ink); color: var(--paper); }}
.button-dark:hover {{ background: var(--red-dark); }}
.button-outline {{ border-color: var(--ink); }}
.button-outline:hover {{ background: var(--paper-deep); }}

.hero {{ display: grid; gap: clamp(1.5rem, 4vw, 4.125rem); align-items: center; padding-block: clamp(2.4rem, 5vw, 4.5rem); }}
.eyebrow, .strip-label, .hero-photo figcaption, .gallery figcaption {{ font-size: .73rem; font-weight: 800; letter-spacing: .15em; text-transform: uppercase; }}
.eyebrow {{ display: flex; align-items: center; gap: .65rem; color: var(--red-dark); }}
.barber-rule {{ flex: 0 0 1.65rem; height: .52rem; background: repeating-linear-gradient(-45deg, var(--red) 0 3px, transparent 3px 6px); }}
h1, h2, h3 {{ font: 400 1rem/1.02 var(--serif); }}
h1 {{ margin-block: .95rem 1.15rem; font-size: clamp(2.65rem, 8.7vw, 5.65rem); letter-spacing: -.045em; }}
h1 em {{ color: var(--red); }}
h2 {{ font-size: clamp(2.3rem, 5vw, 4.5rem); letter-spacing: -.035em; }}
h3 {{ font-size: clamp(1.55rem, 3vw, 2.1rem); }}
.lead {{ max-width: 32ch; color: var(--muted); font-size: clamp(1rem, 1.5vw, 1.17rem); }}
.actions {{ display: flex; flex-wrap: wrap; gap: .65rem; margin-top: 1.5rem; }}
.hours-note {{ display: flex; align-items: center; gap: .55rem; margin-top: 1.25rem; color: var(--muted); font-size: .82rem; font-weight: 750; }}
.status-dot {{ width: .56rem; height: .56rem; flex: none; border-radius: 50%; background: #84715c; }}
.status-dot[data-open="true"] {{ background: #36633e; }}
.status-dot[data-open="false"] {{ background: var(--red); }}
.hero-photo {{ min-width: 0; background: var(--ink); color: var(--paper); }}
.hero-photo img {{ width: 100%; height: auto; aspect-ratio: 1.17; object-fit: cover; object-position: 50% 56%; filter: saturate(.87); }}
.hero-photo figcaption {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: .3rem .9rem; padding: .68rem .9rem; color: var(--night-muted); font-size: .64rem; }}

.info-strip {{ background: var(--ink); color: var(--paper); }}
.strip-inner {{ display: grid; }}
.strip-inner > div {{ padding-block: .75rem; }}
.strip-inner > div + div {{ border-top: 1px solid #5a4c40; }}
.strip-label {{ display: block; margin-bottom: .22rem; color: var(--night-muted); font-size: .65rem; }}
.strip-inner a, .strip-inner p {{ font-weight: 750; }}
.strip-inner a {{ display: inline-block; text-decoration: none; }}
.strip-inner a:hover {{ text-decoration: underline; }}
.strip-inner a span {{ margin-left: .2rem; }}

.section {{ padding-block: clamp(3.8rem, 8vw, 7rem); }}
.section-head {{ display: grid; gap: 1rem 2.5rem; align-items: end; margin-bottom: clamp(1.6rem, 3.5vw, 2.8rem); }}
.section-head h2, .review-layout h2 {{ margin-top: .55rem; }}
.section-head > p, .review-intro {{ color: var(--muted); max-width: 34ch; }}
.filters {{ display: flex; flex-wrap: wrap; gap: .5rem; padding-bottom: 1.5rem; }}
.filters button {{ min-height: 44px; padding: .38rem .8rem; border: 1px solid var(--line); background: transparent; font-size: .82rem; font-weight: 800; }}
.filters button:hover {{ border-color: var(--ink); }}
.filters [aria-pressed="true"] {{ background: var(--ink); border-color: var(--ink); color: var(--paper); }}
.filters button:focus-visible {{ outline-color: var(--red); }}
.service-group {{ display: grid; align-items: start; gap: .7rem 1.5rem; border-top: 1px solid var(--ink); padding-block: 1.15rem; }}
.service-group:last-child, .service-board[data-filtered] .service-group {{ border-bottom: 1px solid var(--ink); }}
.service-group h3 {{ color: var(--red-dark); }}
.service-list > div {{ display: grid; grid-template-columns: minmax(0, 1fr) fit-content(9rem); gap: .1rem .75rem; align-items: baseline; padding-block: .72rem; }}
.service-list > div:first-child {{ padding-top: 0; }}
.service-list > div:last-child {{ padding-bottom: 0; }}
.service-list > div + div {{ border-top: 1px solid var(--line); }}
.service-list dt {{ overflow-wrap: anywhere; font: 400 clamp(1.15rem, 2.3vw, 1.65rem)/1.16 var(--serif); }}
.price {{ font-weight: 800; text-align: right; font-variant-numeric: tabular-nums; }}
.price-text {{ font-size: .81rem; }}
.service-note {{ grid-column: 1 / -1; color: var(--muted); font-size: .85rem; }}

.gallery-section {{ background: var(--ink); color: var(--paper); }}
.gallery-section .eyebrow, .gallery-section .section-head > p {{ color: var(--night-muted); }}
.gallery {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.2rem .75rem; }}
.gallery-wide {{ grid-column: span 2; }}
.gallery img {{ width: 100%; height: auto; aspect-ratio: 1; object-fit: cover; filter: saturate(.8); background: #41362c; }}
.gallery-wide img {{ aspect-ratio: 1.55; }}
.gallery figcaption {{ margin-top: .48rem; color: var(--night-muted); font-size: .64rem; }}

.reviews-section {{ background: var(--paper-deep); }}
.review-layout {{ display: grid; gap: 1.75rem 3rem; }}
.review-intro {{ margin-top: .9rem; }}
.text-link {{ display: inline-block; margin-top: .8rem; padding-block: .4rem; color: var(--red-dark); font-weight: 800; }}
.review-list, .more-reviews ul {{ list-style: none; padding: 0; }}
.review-list li {{ display: grid; grid-template-columns: 6rem minmax(0, 1fr) 1.8rem; align-items: center; gap: .5rem; min-height: 3rem; border-bottom: 1px solid var(--line); font-weight: 750; }}
.review-list li > span:last-child {{ text-align: right; }}
.review-list meter {{ appearance: none; width: 100%; height: .82rem; border: none; background: #d4c7b5; }}
.review-list meter::-webkit-meter-bar {{ border: none; border-radius: 0; background: #d4c7b5; }}
.review-list meter::-webkit-meter-optimum-value {{ background: var(--red); }}
.review-list meter::-moz-meter-bar {{ background: var(--red); }}
.more-reviews {{ margin-top: .5rem; }}
.more-reviews summary {{ min-height: 44px; padding-block: .55rem; color: var(--red-dark); font-size: .86rem; font-weight: 800; }}
.more-reviews li, .week > div {{ display: flex; justify-content: space-between; gap: .75rem; padding-block: .45rem; border-bottom: 1px solid var(--line); }}

.visit-grid {{ display: grid; border-top: 1px solid var(--ink); }}
.visit-address, .visit-hours {{ padding-block: 1.4rem; }}
.visit-hours {{ border-top: 1px solid var(--line); }}
.visit-address address {{ margin-top: .6rem; font-style: normal; }}
.visit-address strong {{ font: 400 clamp(1.85rem, 4vw, 3rem)/1.2 var(--serif); }}
.visit-phone {{ display: table; margin-block: .6rem 1rem; color: var(--red-dark); font: 400 1.85rem/1.25 var(--serif); }}
.payments {{ margin-top: 1.3rem; color: var(--muted); font-size: .83rem; }}
.week {{ margin-top: .7rem; }}
.week dd {{ flex-shrink: 0; font-variant-numeric: tabular-nums; }}
.week [aria-current="date"] {{ color: var(--red-dark); font-weight: 800; border-color: var(--red-dark); }}
.site-footer {{ background: var(--ink); color: var(--night-muted); }}
.footer-inner {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: .6rem 1.5rem; padding-block: 1.35rem; font-size: .83rem; }}
.footer-inner strong {{ color: var(--paper); }}
.footer-inner a {{ display: inline-flex; align-items: center; gap: .35rem; min-height: 44px; }}
.mobile-actions {{ position: fixed; inset: auto 0 0; z-index: 3; display: grid; grid-template-columns: 1fr 1fr; gap: .55rem; padding: .5rem var(--gutter) calc(.5rem + env(safe-area-inset-bottom)); background: var(--paper); border-top: 1px solid var(--line); }}
.mobile-actions .button {{ min-height: 46px; }}

@media (min-width: 43rem) {{
.hero {{ grid-template-columns: 1.08fr 1fr; }}
h1 {{ font-size: clamp(2.65rem, 6.35vw, 6.05rem); }}
.hero-photo img {{ aspect-ratio: 1.04; }}
.strip-inner {{ grid-template-columns: 1.25fr .9fr 1fr; }}
.strip-inner > div {{ padding: 1rem .85rem; }}
.strip-inner > div:first-child {{ padding-left: 0; }}
.strip-inner > div + div {{ border-top: 0; border-left: 1px solid #5a4c40; }}
.section-head {{ grid-template-columns: 1.7fr 1fr; }}
.section-head > p {{ padding-bottom: .2rem; }}
.service-group {{ grid-template-columns: minmax(8rem, 1fr) 2.5fr; }}
.gallery {{ grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.4rem; }}
.gallery img, .gallery-wide img {{ height: clamp(12rem, 26vw, 23rem); aspect-ratio: auto; }}
.review-layout {{ grid-template-columns: 1.15fr 1fr; }}
.visit-grid {{ grid-template-columns: 1fr 1fr; gap: 2rem; }}
.visit-hours {{ border-top: 0; border-left: 1px solid var(--line); padding-left: 2rem; }}
}}

@media (min-width: 55rem) {{
:root {{ --mobile-bar: 0rem; }}
body {{ padding-bottom: 0; }}
.desktop-nav {{ display: flex; gap: clamp(1rem, 2.7vw, 2.75rem); }}
.site-header .header-book {{ display: inline-flex; }}
.mobile-nav, .mobile-actions {{ display: none; }}
}}

@media (prefers-reduced-motion: reduce) {{
html {{ scroll-behavior: auto; }}
.button span {{ transition: none; }}
.button:hover span {{ transform: none; }}
}}
</style>
</head>
<body>
<a class="skip" href="#main">Hoppa till huvudinnehåll</a>

<header class="site-header">
<div class="wrap header-inner">
<a class="brand" href="#top">
<span>
<strong>{foretag}</strong>
<small>{omrade}</small>
</span>
</a>

<nav class="desktop-nav" aria-label="Huvudnavigation">
<a href="#erbjudanden">Erbjudanden</a>
<a href="#galleri">Galleri</a>
<a href="#omdomen">Omdömen</a>
<a href="#besok">Kontakt</a>
</nav>

<a class="button button-red header-book" href="#besok">Boka <span>↗</span></a>

<details class="mobile-nav">
<summary aria-label="Öppna meny">
<span class="menu-icon" aria-hidden="true"></span>
<span>Meny</span>
</summary>
<nav aria-label="Mobilnavigation">
<a href="#erbjudanden">Erbjudanden</a>
<a href="#galleri">Galleri</a>
<a href="#omdomen">Omdömen</a>
<a href="#besok">Kontakt</a>
</nav>
</details>
</div>
</header>

<main id="main" tabindex="-1">
<section class="hero wrap" id="top">
<div>
<p class="eyebrow">
<span class="barber-rule" aria-hidden="true"></span>
<span>{omrade}</span>
</p>
<h1>{foretag} <em>i {omrade}.</em></h1>
<p class="lead">Noggrann service och utvald upplevelse i {omrade}.</p>

<div class="actions">
<a class="button button-red" href="#erbjudanden">Se utbud <span>↗</span></a>
<a class="button button-outline" href="#besok">Kontakt &amp; tider <span>↗</span></a>
</div>

<p class="hours-note">
<span class="status-dot" data-status-dot aria-hidden="true"></span>
<span data-status>Status laddas…</span>
</p>
</div>

<figure class="hero-photo">
<img src="placeholder-hero.jpg" alt="Platshållarbild för huvudsektion">
<figcaption>
<span>01 / HUVUDBILD</span>
<span>{omrade}</span>
</figcaption>
</figure>
</section>

<section class="info-strip" aria-label="Snabbinfo">
<div class="wrap strip-inner">
<div>
<span class="strip-label">Plats</span>
<p>{gata}, {postort}</p>
</div>
<div>
<span class="strip-label">Kontakt</span>
<a href="#besok">{tel_visas} <span>↗</span></a>
</div>
<div>
<span class="strip-label">Område</span>
<p>{omrade}</p>
</div>
</div>
</section>

<section class="section" id="erbjudanden">
<div class="wrap">
<div class="section-head">
<div>
<p class="eyebrow">
<span class="barber-rule" aria-hidden="true"></span>
<span>Sektion 01</span>
</p>
<h2>Behandlingar &amp; priser</h2>
</div>
<p>Filtrera efter kategori nedan.</p>
</div>

<div class="filters" id="filters" hidden>
<button type="button" data-filter="alla" aria-pressed="true">Alla</button>
<button type="button" data-filter="kategori-a" aria-pressed="false">Kategori A</button>
<button type="button" data-filter="kategori-b" aria-pressed="false">Kategori B</button>
</div>
<p class="sr-only" id="filter-status" aria-live="polite"></p>

<div class="service-board" id="services">
<div class="service-group" data-category="kategori-a">
<h3>Kategori A</h3>
<dl class="service-list">
<div>
<dt>{POSTER_PER_NIVA['premium'][0][0]}</dt>
<dd class="price">{POSTER_PER_NIVA['premium'][0][1]}</dd>
<dd class="service-note">{POSTER_PER_NIVA['premium'][0][2]}</dd>
</div>
<div>
<dt>{POSTER_PER_NIVA['premium'][1][0]}</dt>
<dd class="price">{POSTER_PER_NIVA['premium'][1][1]}</dd>
<dd class="service-note">{POSTER_PER_NIVA['premium'][1][2]}</dd>
</div>
</dl>
</div>

<div class="service-group" data-category="kategori-b">
<h3>Kategori B</h3>
<dl class="service-list">
<div>
<dt>{POSTER_PER_NIVA['premium'][2][0]}</dt>
<dd class="price">{POSTER_PER_NIVA['premium'][2][1]}</dd>
<dd class="service-note">{POSTER_PER_NIVA['premium'][2][2]}</dd>
</div>
<div>
<dt>{POSTER_PER_NIVA['premium'][3][0]}</dt>
<dd class="price price-text">{POSTER_PER_NIVA['premium'][3][1]}</dd>
<dd class="service-note">{POSTER_PER_NIVA['premium'][3][2]}</dd>
</div>
</dl>
</div>
</div>
</div>
</section>

<section class="section gallery-section" id="galleri">
<div class="wrap">
<div class="section-head">
<div>
<p class="eyebrow">
<span class="barber-rule" aria-hidden="true"></span>
<span>Sektion 02</span>
</p>
<h2>Bildgalleri</h2>
</div>
<p>Byt ut bildfilerna mot egna foton eller grafik.</p>
</div>

<div class="gallery">
<figure class="gallery-wide">
<img src="placeholder-1.jpg" alt="Platshållarbild 1">
<figcaption>01 / BILDTEXT</figcaption>
</figure>
<figure>
<img src="placeholder-2.jpg" alt="Platshållarbild 2">
<figcaption>02 / BILDTEXT</figcaption>
</figure>
<figure>
<img src="placeholder-3.jpg" alt="Platshållarbild 3">
<figcaption>03 / BILDTEXT</figcaption>
</figure>
<figure>
<img src="placeholder-4.jpg" alt="Platshållarbild 4">
<figcaption>04 / BILDTEXT</figcaption>
</figure>
</div>
</div>
</section>

<section class="section reviews-section" id="omdomen">
<div class="wrap review-layout">
<div>
<p class="eyebrow">
<span class="barber-rule" aria-hidden="true"></span>
<span>Sektion 03</span>
</p>
<h2>Sammanfattning</h2>
<p class="review-intro">Kort förklaring av mätvärden och omdömen.</p>
<a class="text-link" href="#besok">Länk till mer info ↗</a>
</div>

<div>
<ul class="review-list">
<li>
<span>Kvalitet</span>
<meter min="0" max="20" value="18" aria-label="Kvalitet: 18"></meter>
<span>18</span>
</li>
<li>
<span>Detalj</span>
<meter min="0" max="20" value="15" aria-label="Detalj: 15"></meter>
<span>15</span>
</li>
<li>
<span>Service</span>
<meter min="0" max="20" value="16" aria-label="Service: 16"></meter>
<span>16</span>
</li>
</ul>

<details class="more-reviews">
<summary>Visa fler punkter</summary>
<ul>
<li><span>Återkommande gäster</span><span>12</span></li>
<li><span>Rekommendationer</span><span>9</span></li>
</ul>
</details>
</div>
</div>
</section>

<section class="section" id="besok">
<div class="wrap">
<div class="section-head">
<div>
<p class="eyebrow">
<span class="barber-rule" aria-hidden="true"></span>
<span>Sektion 04</span>
</p>
<h2>Kontakt &amp; tider</h2>
</div>
<p>Adress, kontaktväg och öppettider i {omrade}.</p>
</div>

<div class="visit-grid">
<div class="visit-address">
<p class="eyebrow">Adress &amp; kontakt</p>
<address>
<strong>{gata}</strong><br>
{postort}
</address>
<a class="visit-phone" href="tel:{tel_url}">{tel_visas}</a>
<a class="button button-outline" href="#top">Till toppen <span>↗</span></a>
<p class="payments">Tidsbokning via telefon eller på plats.</p>
</div>

<div class="visit-hours">
<p class="eyebrow">Öppettider</p>
<dl class="week">
<div data-day="Mon"><dt>Måndag</dt><dd><time datetime="09:00">09:00</time>–<time datetime="18:00">18:00</time></dd></div>
<div data-day="Tue"><dt>Tisdag</dt><dd><time datetime="09:00">09:00</time>–<time datetime="18:00">18:00</time></dd></div>
<div data-day="Wed"><dt>Onsdag</dt><dd><time datetime="09:00">09:00</time>–<time datetime="18:00">18:00</time></dd></div>
<div data-day="Thu"><dt>Torsdag</dt><dd><time datetime="09:00">09:00</time>–<time datetime="18:00">18:00</time></dd></div>
<div data-day="Fri"><dt>Fredag</dt><dd><time datetime="09:00">09:00</time>–<time datetime="18:00">18:00</time></dd></div>
<div data-day="Sat"><dt>Lördag</dt><dd><time datetime="10:00">10:00</time>–<time datetime="15:00">15:00</time></dd></div>
<div data-day="Sun"><dt>Söndag</dt><dd><time datetime="10:00">10:00</time>–<time datetime="15:00">15:00</time></dd></div>
</dl>
</div>
</div>
</div>
</section>
</main>

<footer class="site-footer">
<div class="wrap footer-inner">
<div><strong>{foretag}</strong> · {omrade}</div>
<a href="#top">Till toppen ↑</a>
</div>
</footer>

<div class="mobile-actions" aria-label="Snabbåtgärder">
<a class="button button-red" href="#besok">Kontakt <span>↗</span></a>
<a class="button button-outline" href="#erbjudanden">Priser <span>↗</span></a>
</div>

<script>
const mobileMenu = document.querySelector('.mobile-nav');
const menuToggle = mobileMenu?.querySelector('summary');
const desktop = matchMedia('(min-width: 55rem)');

mobileMenu?.addEventListener('click', (event) => {{
const link = event.target.closest('a');
if (!link || !link.hash) return;

const section = document.getElementById(link.hash.slice(1));
mobileMenu.open = false;
section?.focus({{ preventScroll: true }});
}});

mobileMenu?.addEventListener('keydown', (event) => {{
if (event.key !== 'Escape' || !mobileMenu.open) return;
mobileMenu.open = false;
menuToggle?.focus();
}});

desktop.addEventListener('change', (event) => {{
if (event.matches && mobileMenu) mobileMenu.open = false;
}});

const filters = document.getElementById('filters');
const services = document.getElementById('services');
const filterStatus = document.getElementById('filter-status');

if (filters && services) {{
const filterButtons = [...filters.querySelectorAll('button')];
const serviceGroups = [...services.querySelectorAll('[data-category]')];

filters.addEventListener('click', (event) => {{
const button = event.target.closest('button[data-filter]');
if (!button || button.getAttribute('aria-pressed') === 'true') return;

const category = button.dataset.filter;
const showAll = category === 'alla';
services.toggleAttribute('data-filtered', !showAll);
filterButtons.forEach((filter) => filter.setAttribute('aria-pressed', String(filter === button)));

let count = 0;
serviceGroups.forEach((group) => {{
const show = showAll || group.dataset.category === category;
group.hidden = !show;
if (show) count += group.querySelectorAll('dt').length;
}});

if (filterStatus) {{
filterStatus.textContent = `${{button.textContent}}: ${{count}} ${{count === 1 ? 'post' : 'poster'}}.`;
}}
}});

filters.hidden = false;
}}

const minutes = (hour, minute) => Number(hour) * 60 + Number(minute);
const schedule = [...document.querySelectorAll('.week [data-day]')].map((row) => {{
const [opens, closes] = row.querySelectorAll('time');
return {{
row,
day: row.dataset.day,
label: row.querySelector('dt').textContent,
opensAt: minutes(...opens.dateTime.split(':')),
closesAt: minutes(...closes.dateTime.split(':')),
opensLabel: opens.textContent,
closesLabel: closes.textContent,
}};
}});

const statusText = document.querySelector('[data-status]');
const statusDot = document.querySelector('[data-status-dot]');
const stockholmTime = new Intl.DateTimeFormat('en-GB', {{
timeZone: 'Europe/Stockholm',
weekday: 'short',
hour: '2-digit',
minute: '2-digit',
hourCycle: 'h23',
}});

function updateHours() {{
if (!schedule.length) return;

const now = new Date();
const parts = Object.fromEntries(stockholmTime.formatToParts(now).map(({{ type, value }}) => [type, value]));
const index = schedule.findIndex((entry) => entry.day === parts.weekday);
if (index === -1) return;

const today = schedule[index];
const tomorrow = schedule[(index + 1) % schedule.length];
const current = minutes(parts.hour, parts.minute);
const open = current >= today.opensAt && current < today.closesAt;
const nextOpening = current < today.opensAt ? `${{today.opensLabel}} idag` : `${{tomorrow.opensLabel}} imorgon`;

if (statusText) {{
statusText.textContent = open ? `Öppet nu · stänger ${{today.closesLabel}}` : `Stängt nu · öppnar ${{nextOpening}}`;
}}
if (statusDot) {{
statusDot.dataset.open = String(open);
}}

schedule.forEach(({{ row, label }}) => {{
const dt = row.querySelector('dt');
if (row === today.row) {{
row.setAttribute('aria-current', 'date');
if (dt) dt.ariaLabel = `${{label}}, idag`;
}} else {{
row.removeAttribute('aria-current');
if (dt) dt.removeAttribute('aria-label');
}}
}});
}}

let hoursTimer;
function refreshHours() {{
clearTimeout(hoursTimer);
updateHours();
if (!document.hidden && schedule.length) {{
hoursTimer = setTimeout(refreshHours, 60000 - (Date.now() % 60000));
}}
}}

document.addEventListener('visibilitychange', refreshHours);
window.addEventListener('pageshow', refreshHours);
refreshHours();
</script>
</body>
</html>
"""


def write_file(path: str, html: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


def main() -> None:
    counts = {"qr": 0, "basic": 0, "premium": 0}
    errors = 0

    for item in FORETAG_STOCKHOLM:
        try:
            omrade, foretag, bransch, gata, postort, tel_visas, tel_url = item
            niva = resolve_niva(bransch)
            target_dir = os.path.join(OUT_DIR, slugify(omrade), slugify(foretag))

            if niva == "qr":
                html = build_qr_html(foretag, omrade, gata, postort, tel_visas, tel_url)
                write_file(os.path.join(target_dir, "qr.html"), html)
            elif niva == "premium":
                html = build_premium_html(foretag, omrade, gata, postort, tel_visas, tel_url)
                write_file(os.path.join(target_dir, "premium.html"), html)
            else:
                html = build_basic_html(foretag, omrade, gata, postort, tel_visas, tel_url)
                write_file(os.path.join(target_dir, "basic.html"), html)

            counts[niva] += 1
        except Exception as exc:
            errors += 1
            print(f"[VARNING] Hoppade över post {item!r}: {exc}")

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(
        f"[{stamp}] Klart — QR (matställen): {counts['qr']}, "
        f"Basic (verkstad/butik): {counts['basic']}, "
        f"Premium (salong/lyx): {counts['premium']}, fel: {errors}"
    )

    if sum(counts.values()) == 0 and errors > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
