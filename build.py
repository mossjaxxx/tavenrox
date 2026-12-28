#!/usr/bin/env python3
"""Tavenrox static site generator. Edit content here, run: python3 build.py
Output: plain HTML/CSS/JS for GitHub Pages (no build step needed on GitHub)."""
import pathlib

ROOT = pathlib.Path(__file__).parent
BRAND = "TAVENROX"
EMAIL = "jaxmo@tavenrox.com"
PHONE_DISPLAY = "+86 158 1185 4803"
WA = "https://wa.me/8615811854803"

NAV = [("Home", "index.html"), ("Products", "products.html"),
       ("Filling Machines", "filling-machines.html"), ("Capping Machines", "capping-machines.html"),
       ("Labeling", "labeling-machines.html"), ("Packaging Lines", "packaging-lines.html"),
       ("About", "about.html"), ("Contact", "contact.html")]

ICONS = {
 "fill": '<svg viewBox="0 0 24 24"><path d="M12 3v4M8 7h8l-1 4H9L8 7zM9 11v7a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2v-7M12 15v3"/></svg>',
 "cap": '<svg viewBox="0 0 24 24"><path d="M8 4h8v4H8zM9 8v3h6V8M7 21v-6a5 5 0 0 1 10 0v6M4 21h16"/></svg>',
 "label": '<svg viewBox="0 0 24 24"><path d="M4 7a2 2 0 0 1 2-2h4l8 8-6 6-8-8V7z"/><circle cx="8.5" cy="8.5" r="1.6"/></svg>',
 "line": '<svg viewBox="0 0 24 24"><path d="M3 17h18M5 17v-6h4v6M11 17V7h4v10M17 17v-4h3v4"/><circle cx="7" cy="20" r="1.4"/><circle cx="13" cy="20" r="1.4"/><circle cx="19" cy="20" r="1.4"/></svg>',
 "gear": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3.2"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/></svg>',
 "shield": '<svg viewBox="0 0 24 24"><path d="M12 3l7 3v6c0 4.4-3 7.4-7 9-4-1.6-7-4.6-7-9V6l7-3z"/><path d="M9 12l2 2 4-4"/></svg>',
}

CSS = (ROOT / "assets/css/style.css").read_text(encoding="utf-8")
JS = (ROOT / "assets/js/main.js").read_text(encoding="utf-8")

def header(active, title, desc):
    canonical = "https://tavenrox.com/" if active == "index.html" else f"https://tavenrox.com/{active}"
    menu = "\n".join(
        f'<a href="{href}"{" class=active" if href == active else ""}>{name}</a>' for name, href in NAV)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tavenrox | {title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="Tavenrox | {title}">
<meta property="og:site_name" content="Tavenrox">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<link rel="canonical" href="{canonical}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://tavenrox.com/assets/img/packaging-line-1024.webp">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="apple-touch-icon" href="assets/img/favicon.png">
<style>__INLINE_CSS__</style>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Organization","name":"{BRAND}","email":"{EMAIL}","telephone":"{PHONE_DISPLAY}","description":"Automatic filling machines, capping machines, labeling machines and complete packaging lines."}}</script>
</head>
<body>
<div class="topbar"><div class="wrap">
<span>Automatic Filling · Capping · Labeling · Complete Packaging Lines</span>
<span><a href="mailto:{EMAIL}">{EMAIL}</a> &nbsp;|&nbsp; <a href="{WA}" target="_blank" rel="noopener">WhatsApp {PHONE_DISPLAY}</a></span>
</div></div>
<header class="site"><div class="wrap nav">
<a href="index.html" aria-label="Tavenrox home"><img class="logo-img" src="assets/img/logo.png" alt="TAVENROX Packaging Machinery" width="420" height="96"></a>
<nav class="menu">{menu}</nav>
<a class="btn btn-quote nav-cta" href="contact.html">Get a Quote</a>
<button class="burger" aria-label="Menu">☰</button>
</div></header>
<main>
"""

FOOTER = f"""
</main>
<footer><div class="wrap">
<div class="foot-grid">
<div><a href="index.html" aria-label="Tavenrox home"><img class="logo-img-footer" src="assets/img/logo-white.png" alt="TAVENROX Packaging Machinery" width="420" height="96" loading="lazy" decoding="async"></a>
<p style="margin-top:16px">Automatic filling machines, capping machines, labeling machines and complete packaging lines — configured around your product, bottle and capacity.</p></div>
<div><p class="foot-title">Products</p><ul>
<li><a href="filling-machines.html">Filling Machines</a></li>
<li><a href="capping-machines.html">Capping Machines</a></li>
<li><a href="labeling-machines.html">Labeling Machines</a></li>
<li><a href="packaging-lines.html">Packaging Lines</a></li></ul></div>
<div><p class="foot-title">Company</p><ul>
<li><a href="about.html">About Tavenrox</a></li>
<li><a href="products.html">All Products</a></li>
<li><a href="contact.html">Contact &amp; Quote</a></li></ul></div>
<div><p class="foot-title">Contact</p><ul>
<li>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>WhatsApp / Tel: <a href="{WA}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></li>
<li>Send your material, bottle and target capacity — we reply with a configuration and quotation.</li></ul></div>
</div>
<div class="copy"><span>© <span id="year">2026</span> {BRAND} Packaging Machinery. All rights reserved.</span>
<span>Filling · Capping · Labeling · Packaging Lines</span></div>
</div></footer>
<a class="wa-float" href="{WA}?text=Hello%20Tavenrox%2C%20I%20would%20like%20a%20quotation%20for%20packaging%20machinery." target="_blank" rel="noopener">💬 WhatsApp Us</a>
<script>__INLINE_JS__</script>
</body></html>"""

def page(active, title, desc, body):
    html = (header(active, title, desc) + body + FOOTER)
    html = html.replace("__INLINE_CSS__", CSS).replace("__INLINE_JS__", JS)
    (ROOT / active).write_text(html, encoding="utf-8")
    print("built", active)

def card(icon, title, text, items, href, cta="View machines →", img=None):
    lis = "".join(f"<li>{i}</li>" for i in items)
    if cta.lower().startswith("get a quote"):
        cta_html = f'<a class="btn btn-quote btn-sm" href="{href}" aria-label="Get a Quote for {title}">Get a Quote</a>'
    else:
        cta_html = f'<a class="more" href="{href}" aria-label="{cta} {title}">{cta}</a>'
    stem = img.rsplit('.', 1)[0] if img else ''
    img_html = (f'<img class="card-img" src="assets/img/{stem}-640.webp" '
                f'srcset="assets/img/{stem}-640.webp 640w, assets/img/{stem}-1024.webp 1024w" '
                f'sizes="(max-width:620px) 100vw, (max-width:960px) 50vw, 360px" '
                f'alt="{title}" width="640" height="480" loading="lazy" decoding="async">') if img else f'<div class="icon">{ICONS[icon]}</div>'
    return f"""<article class="card">{img_html}
<h2 class="card-title">{title}</h2><p>{text}</p><ul>{lis}</ul>{cta_html}</article>"""

def page_hero(crumb, title, text):
    return f"""<div class="page-hero"><div class="wrap">
<div class="crumb"><a href="index.html">Home</a> / {crumb}</div>
<h1>{title}</h1><p>{text}</p></div></div>"""

def cta_band(title="Tell us your product. We configure the machine."):
    return f"""<section class="dark"><div class="wrap" style="text-align:center">
<h2>{title}</h2>
<p class="lead" style="margin:18px auto 34px">Send your material, bottle type, filling volume and target capacity.
We reply with a machine configuration and quotation — no obligation.</p>
<div class="hero-actions" style="justify-content:center">
<a class="btn btn-quote" href="contact.html">Get a Quote</a>
<a class="btn btn-ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>
</div></div></section>"""

def spec_table(rows):
    trs = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f'<table class="spec">{trs}</table>'

# ---------------- Home ----------------
home = f"""
<div class="hero-premium"><div class="wrap">
<div>
<div class="eyebrow">Premium Packaging Machinery · Factory Direct</div>
<h1>Stable Filling. Clean Sealing. <em>Zero Production Headaches.</em></h1>
<p class="sub">For brands that cannot afford downtime: Tavenrox automatic filling, capping and
complete packaging lines — engineered in our large-scale China factory, configured around your
product, bottle and capacity.</p>
<ul class="pain-list">
<li><span class="tick">✓</span><span><b>Inconsistent filling volume?</b> Precise dosing, bottle after bottle — no giveaway, no underfill complaints.</span></li>
<li><span class="tick">✓</span><span><b>Slow changeovers eating your shift?</b> Quick size adjustment for new bottles, caps and volumes.</span></li>
<li><span class="tick">✓</span><span><b>Leaking caps and messy lines?</b> Consistent sealing torque and anti-drip filling keep every bottle shelf-ready.</span></li>
<li><span class="tick">✓</span><span><b>Rising labor costs?</b> Automate from unscrambling to labeling — one line, minimal operators.</span></li>
</ul>
<div class="hero-actions">
<a class="btn btn-quote" href="contact.html">Get a Quote</a>
<a class="btn btn-outline" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>
</div>
<p class="hero-trust">Trusted by producers in <b>80+ countries</b> who have visited our factory</p>
</div>
<div class="poster">
<div class="poster-frame">
<div class="carousel" aria-label="Tavenrox machinery showcase">
<div class="carousel-track">
<figure class="carousel-slide"><img src="assets/img/packaging-line-1024.webp" srcset="assets/img/packaging-line-640.webp 640w, assets/img/packaging-line-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Tavenrox automatic filling and capping packaging line" width="1024" height="746" fetchpriority="high" decoding="async"></figure>
<figure class="carousel-slide"><img src="assets/img/filling-machine-1024.webp" srcset="assets/img/filling-machine-640.webp 640w, assets/img/filling-machine-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Tavenrox automatic filling machine" width="1024" height="781" loading="lazy" decoding="async"></figure>
<figure class="carousel-slide"><img src="assets/img/capping-machine-1024.webp" srcset="assets/img/capping-machine-640.webp 640w, assets/img/capping-machine-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Tavenrox automatic capping machine" width="1024" height="770" loading="lazy" decoding="async"></figure>
<figure class="carousel-slide"><img src="assets/img/labeling-machine-1024.webp" srcset="assets/img/labeling-machine-640.webp 640w, assets/img/labeling-machine-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Tavenrox automatic labeling machine" width="1024" height="762" loading="lazy" decoding="async"></figure>
</div>
<button class="carousel-btn carousel-prev" aria-label="Previous image">‹</button>
<button class="carousel-btn carousel-next" aria-label="Next image">›</button>
<div class="carousel-dots"></div>
</div>
</div>
<div class="poster-badge badge-a"><b>80+ Countries</b><span>Customers visited our factory</span></div>
<div class="poster-badge badge-b"><b>100% Tested</b><span>Before shipment</span></div>
</div>
</div></div>


<div class="stats"><div class="wrap"><div class="grid grid-4">
<div class="stat"><b>80<em>+</em></b><span>Countries — customers visited our factory</span></div>
<div class="stat"><b>4</b><span>Core product lines, one supplier</span></div>
<div class="stat"><b>100<em>%</em></b><span>Tested before shipment</span></div>
<div class="stat"><b>1</b><span>Partner from layout to training</span></div>
</div></div></div>

<section><div class="wrap"><div class="factory">
<div>
<div class="eyebrow">The Factory Behind Tavenrox</div>
<h2 style="margin:14px 0 18px">A Large-Scale Packaging Machinery Factory in China</h2>
<p class="lead">Customers from more than 80 countries have visited our factory to see machines
running, inspect build quality and discuss their production lines face to face.</p>
<ul class="checks">
<li><b>Factory-direct engineering</b>Design, machining, assembly and testing under one roof — configured around your bottle, material and capacity.</li>
<li><b>See it run before you buy</b>Visit the factory or join a live video inspection: your machine tested with your container parameters before shipment.</li>
<li><b>Complete-line capability</b>Unscrambling, filling, capping, labeling, coding and packing integrated as one line, one responsibility.</li>
<li><b>Support after delivery</b>Layout guidance, installation support, operator training and spare parts for stable long-term production.</li>
</ul>
<div style="margin-top:32px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-accent" href="about.html">Visit Our Factory Story</a>
<a class="btn btn-outline" href="contact.html">Book a Factory Visit</a>
</div></div>
<img src="assets/img/automatic-line-1024.webp" srcset="assets/img/automatic-line-640.webp 640w, assets/img/automatic-line-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Tavenrox automatic packaging production line in the factory" width="1024" height="762" loading="lazy" decoding="async">
</div></div></section>

<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Customer Trust</div>
<h2>Trusted by producers in 80+ countries</h2>
<p>From first-time bottlers to established plants, customers come to Tavenrox for one reason:
a machine — or a complete line — that matches their product and keeps running.</p></div>
<div class="grid grid-3">
<article class="card case-card"><div class="where">Beverage &amp; Food Plants</div>
<h3 style="margin:10px 0">Filling &amp; capping lines for drinks, oil and sauces</h3>
<p>Hygienic filling, consistent sealing and fast changeover between flavors and bottle sizes —
the configuration most visiting food and beverage customers choose.</p>
<a class="more" href="packaging-lines.html">See line solutions →</a></article>
<article class="card case-card"><div class="where">Daily Chemical Brands</div>
<h3 style="margin:10px 0">Shampoo, detergent &amp; cosmetics with pump closures</h3>
<p>Viscous-liquid filling matched with pump-head and trigger capping, so the finished bottle
looks as good as it performs on the shelf.</p>
<a class="more" href="capping-machines.html">See capping machines →</a></article>
<article class="card case-card"><div class="where">Growing Producers</div>
<h3 style="margin:10px 0">Start semi-automatic, scale to a full line</h3>
<p>Many customers begin with a single filling or capping machine, then expand into a complete
automatic line with the same supplier as volume grows.</p>
<a class="more" href="filling-machines.html">See filling machines →</a></article>
</div>
<p class="note" style="margin-top:28px;text-align:center">Planning a factory visit or a live video inspection?
<a class="more" href="contact.html">Tell us your product</a> — we will prepare the right machine for you to see.</p>
</div></section>

<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Product Range</div>
<h2>One supplier for the whole packaging line</h2>
<p>Start with a single machine or a complete line. Every configuration is matched to your
material, container and target output — not sold off a fixed shelf.</p></div>
<div class="grid grid-4">
{card("fill","Filling Machines","Accurate, clean filling for liquids, pastes, powders and granules — from tabletop semi-automatic units to high-speed rotary lines.",
 ["Liquid, paste, powder &amp; granule","Semi-automatic to fully automatic","Anti-drip, easy changeover"],"filling-machines.html", img="filling-machine.jpg")}
{card("cap","Capping Machines","Consistent torque and sealing for screw caps, press caps, pump heads and foil seals, matched to your closure.",
 ["Screw &amp; press capping","Pump-head &amp; trigger caps","Induction foil sealing"],"capping-machines.html", img="capping-machine.jpg")}
{card("label","Labeling Machines","Precise, wrinkle-free labeling for round, flat and special-shaped containers at line speed.",
 ["Round &amp; flat bottles","Double-side labeling","Print-and-apply options"],"labeling-machines.html", img="labeling-machine.jpg")}
{card("line","Packaging Lines","Turnkey lines integrating unscrambling, filling, capping, labeling, coding and packing — one layout, one responsibility.",
 ["Turnkey line design","Industry-specific layouts","Installation &amp; training support"],"packaging-lines.html", img="packaging-line.jpg")}
</div></div></section>

<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Industries</div>
<h2>Built for your industry</h2>
<p>Different materials demand different filling principles, contact materials and cleaning routines.
We configure accordingly.</p></div>
<div class="grid grid-4">
{card("fill","Food &amp; Beverage","Drinks, edible oil, sauces, honey, condiments and more.",["Hygienic contact parts","Fast flavor changeover"],"packaging-lines.html","See line solutions →")}
{card("cap","Daily Chemicals","Shampoo, detergent, cosmetics and disinfectants.",["Viscous &amp; foaming liquids","Pump &amp; trigger closures"],"packaging-lines.html","See line solutions →")}
{card("shield","Pharma &amp; Healthcare","Oral liquids, supplements and health products.",["Precise small-volume dosing","Clean, enclosed filling"],"packaging-lines.html","See line solutions →")}
{card("gear","Chemical &amp; Agrochemical","Pesticides, lubricants, coatings and industrial liquids.",["Corrosion-resistant options","Sealed, safe filling"],"packaging-lines.html","See line solutions →")}
</div></div></section>

<section><div class="wrap">
<div class="section-head"><div class="eyebrow">How It Works</div>
<h2>From inquiry to production in four steps</h2></div>
<div class="grid grid-4 steps">
<div class="step"><h3>Share your product</h3><p>Material, bottle, filling volume and target capacity — a photo of your container helps.</p></div>
<div class="step"><h3>Configuration &amp; quote</h3><p>We propose the machine or line configuration with a clear quotation.</p></div>
<div class="step"><h3>Build &amp; test</h3><p>Your machine is built and tested with your bottle and material parameters before shipment.</p></div>
<div class="step"><h3>Install &amp; support</h3><p>Layout guidance, operation training and spare-parts support after delivery.</p></div>
</div></div></section>
{cta_band()}
"""
page("index.html", "Automatic Filling & Capping Machines",
     "Tavenrox automatic filling machines, capping machines, labeling machines and complete packaging lines for food, beverage, daily chemical, pharma and chemical industries.", home)

# ---------------- Products ----------------
products = page_hero("Products", "Products",
    "Filling, capping, labeling and complete lines — every machine configured around your material, container and capacity.") + f"""
<section><div class="wrap"><div class="grid grid-2">
{card("fill","Filling Machines","Liquid, paste, powder and granule filling — semi-automatic to fully automatic rotary lines.",
 ["Automatic liquid filling machines","Paste &amp; sauce filling machines","Powder &amp; granule filling machines","Tabletop semi-automatic fillers"],"filling-machines.html")}
{card("cap","Capping Machines","Screw capping, press capping, pump-head capping and induction foil sealing.",
 ["Automatic screw capping machines","Press cap &amp; pump-head capping","Foil induction sealing machines"],"capping-machines.html")}
{card("label","Labeling Machines","Round-bottle, flat-bottle and double-side labeling with print-and-apply options.",
 ["Round bottle labeling","Flat &amp; square bottle labeling","Double-side labeling"],"labeling-machines.html")}
{card("line","Complete Packaging Lines","Unscrambling → filling → capping → labeling → coding → packing, designed as one line.",
 ["Food &amp; beverage lines","Daily chemical lines","Pharma &amp; chemical lines"],"packaging-lines.html")}
</div></div></section>
{cta_band("Not sure which machine fits your product?")}"""
page("products.html", "Products — Filling, Capping, Labeling, Packaging Lines",
     "Browse Tavenrox filling machines, capping machines, labeling machines and complete packaging lines.", products)

# ---------------- Category pages ----------------
def category(fname, crumb, title, desc, intro, cards, specs, tags, img=None):
    cards_html = "".join(card(*c) for c in cards)
    tags_html = "".join(f'<span class="tag">{t}</span>' for t in tags)
    stem = img.rsplit('.', 1)[0] if img else ''
    hero_img = (f'<div class="wrap"><img class="page-hero-img" src="assets/img/{stem}-1024.webp" '
                f'srcset="assets/img/{stem}-640.webp 640w, assets/img/{stem}-1024.webp 1024w" '
                f'sizes="(max-width:1240px) 100vw, 1152px" alt="{title}" width="1024" height="768" '
                f'fetchpriority="high" decoding="async"></div>') if img else ""
    body = page_hero(crumb, title, intro) + hero_img + f"""
<section><div class="wrap">
<div class="tags">{tags_html}</div>
<div class="grid grid-3">{cards_html}</div>
</div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Configuration</div>
<h2>Configured around your production</h2>
<p>Final specifications are confirmed against your material, container and target output before quotation.</p></div>
{spec_table(specs)}
<div style="margin-top:34px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?machine={title.replace(' ', '%20')}">Get a Quote</a>
<a class="btn btn-outline" href="{WA}?text=Hello%20Tavenrox%2C%20I%20am%20interested%20in%20{title.replace(' ', '%20')}." target="_blank" rel="noopener">Ask on WhatsApp</a>
</div></div></section>
{cta_band()}"""
    page(fname, title, desc, body)

category("filling-machines.html", "Filling Machines", "Filling Machines",
 "Automatic liquid, paste, powder and granule filling machines — semi-automatic to fully automatic lines, configured per project.",
 "Accurate, clean and repeatable filling for liquids, pastes, powders and granules — from a single tabletop unit to a high-speed automatic line.",
 [("fill","Automatic Liquid Filling Machine","For water-like to viscous liquids: beverages, oil, detergent, disinfectant.",
   ["Multi-head inline or rotary","Anti-drip filling nozzles","Touch-screen control"],"contact.html?machine=Automatic%20Liquid%20Filling%20Machine","Get a quote →"),
  ("fill","Paste Filling Machine","Piston filling for sauces, creams, honey and other thick products.",
   ["Adjustable filling volume","Heating / stirring options","Easy-clean product path"],"contact.html?machine=Paste%20Filling%20Machine","Get a quote →"),
  ("fill","Powder &amp; Granule Filling Machine","Auger and weighing filling for powders, granules and small solids.",
   ["Auger dosing for powders","Weighing for granules","Dust-controlled filling"],"contact.html?machine=Powder%20Filling%20Machine","Get a quote →"),
  ("fill","Semi-Automatic Filling Machine","Tabletop and floor-standing units for start-ups and small batches.",
   ["Low investment, fast payback","Simple operation","Upgrade path to automatic"],"contact.html?machine=Semi-Automatic%20Filling%20Machine","Get a quote →"),
  ("line","Filling Production Line","Filling integrated with capping, labeling and coding as one line.",
   ["Single line layout","Matched line speed","One supplier responsibility"],"packaging-lines.html","See packaging lines →"),
  ("gear","Custom Filling Solutions","Special materials, containers or processes — engineered per project.",
   ["Corrosion / explosion-proof options","Special container handling","Process integration"],"contact.html?machine=Custom%20Filling%20Solution","Discuss your project →")],
 [("Filling materials","Liquid · Paste · Powder · Granule"),
  ("Filling range &amp; accuracy","Configured to your volume and tolerance"),
  ("Speed","Matched to your target bottles per hour"),
  ("Containers","Plastic / glass bottles, jars, cans, pouches"),
  ("Contact materials","Food-grade stainless options (e.g. 304 / 316L)"),
  ("Control","PLC + touch screen options"),
  ("Utilities","Power and compressed-air requirements confirmed per configuration")],
 ["Liquid Filling","Paste Filling","Powder Filling","Granule Filling","Semi-Automatic","Fully Automatic"], img="filling-machine.jpg")

category("capping-machines.html", "Capping Machines", "Capping Machines",
 "Automatic screw capping, press capping, pump-head capping and induction foil sealing machines, matched to your closure.",
 "Consistent sealing torque and clean presentation for screw caps, press caps, pump heads and foil seals.",
 [("cap","Automatic Screw Capping Machine","For threaded caps on bottles and jars across food, chemical and pharma.",
   ["Consistent capping torque","Automatic cap sorting &amp; feeding","Quick size changeover"],"contact.html?machine=Automatic%20Screw%20Capping%20Machine","Get a quote →"),
  ("cap","Pump-Head Capping Machine","For pump dispensers, trigger sprayers and lotion pumps.",
   ["Pump orientation handling","Gentle, damage-free capping"],"contact.html?machine=Pump-Head%20Capping%20Machine","Get a quote →"),
  ("cap","Press Capping Machine","For press-on caps and lids with controlled pressing force.",
   ["Adjustable pressing pressure","Stable, repeatable sealing"],"contact.html?machine=Press%20Capping%20Machine","Get a quote →"),
  ("shield","Induction Foil Sealing Machine","Tamper-evident aluminum foil sealing under the cap.",
   ["Leak-proof, tamper-evident","Suitable for many container types"],"contact.html?machine=Induction%20Sealing%20Machine","Get a quote →"),
  ("line","Filling &amp; Capping Monoblock","Filling and capping combined in one compact machine.",
   ["Space-saving layout","Synchronized operation"],"packaging-lines.html","See packaging lines →"),
  ("gear","Custom Capping Solutions","Special closures or containers engineered per project.",
   ["Special cap handling","Line integration"],"contact.html?machine=Custom%20Capping%20Solution","Discuss your project →")],
 [("Cap types","Screw caps · Press caps · Pump heads · Trigger sprayers · Foil seals"),
  ("Containers","Plastic / glass bottles and jars"),
  ("Speed","Matched to your filling line output"),
  ("Torque / pressure","Adjustable per closure specification"),
  ("Changeover","Tooling matched to your cap and bottle sizes")],
 ["Screw Capping","Press Capping","Pump Heads","Foil Sealing","Monoblock"], img="capping-machine.jpg")

category("labeling-machines.html", "Labeling Machines", "Labeling Machines",
 "Round-bottle, flat-bottle and double-side automatic labeling machines with print-and-apply options.",
 "Precise, wrinkle-free labels at line speed — for round, flat, square and special-shaped containers.",
 [("label","Round Bottle Labeling Machine","Wrap-around labeling for round bottles and jars.",
   ["Accurate label placement","Wrinkle-free application"],"contact.html?machine=Round%20Bottle%20Labeling%20Machine","Get a quote →"),
  ("label","Flat Bottle Labeling Machine","Front, back or double-side labeling for flat and square bottles.",
   ["Double-side in one pass","Adjustable for bottle sizes"],"contact.html?machine=Flat%20Bottle%20Labeling%20Machine","Get a quote →"),
  ("label","Print &amp; Apply Labeling","Print variable data and apply in one step for cartons and products.",
   ["Date / batch / barcode printing","Line integration"],"contact.html?machine=Print%20and%20Apply%20Labeling","Get a quote →")],
 [("Containers","Round · Flat · Square bottles and jars"),
  ("Label types","Self-adhesive labels; print-and-apply options"),
  ("Speed","Matched to your line output"),
  ("Accuracy","Placement tolerance confirmed per container")],
 ["Round Bottles","Flat Bottles","Double-Side","Print &amp; Apply"], img="labeling-machine.jpg")

category("packaging-lines.html", "Packaging Lines", "Complete Packaging Lines",
 "Turnkey automatic packaging lines: unscrambling, filling, capping, labeling, coding and packing for food, daily chemical, pharma and chemical industries.",
 "One layout, one responsibility: unscrambling → filling → capping → labeling → coding → packing, designed around your product and output.",
 [("fill","Food &amp; Beverage Line","Drinks, oil, sauces and condiments with hygienic product contact.",
   ["Hygienic filling &amp; sealing","Fast changeover"],"contact.html?machine=Food%20and%20Beverage%20Packaging%20Line","Get a quote →"),
  ("cap","Daily Chemical Line","Shampoo, detergent and cosmetics, including pump and trigger closures.",
   ["Viscous-liquid filling","Pump-head capping"],"contact.html?machine=Daily%20Chemical%20Packaging%20Line","Get a quote →"),
  ("shield","Pharma &amp; Healthcare Line","Oral liquids and supplements with precise, enclosed filling.",
   ["Precise dosing","Clean operation"],"contact.html?machine=Pharma%20Packaging%20Line","Get a quote →"),
  ("gear","Chemical &amp; Agrochemical Line","Pesticides, lubricants and coatings with resistant materials.",
   ["Corrosion-resistant options","Sealed filling"],"contact.html?machine=Chemical%20Packaging%20Line","Get a quote →"),
  ("line","Small-Batch Starter Line","Semi-automatic stations that grow with your production.",
   ["Lower initial investment","Upgrade path built in"],"contact.html?machine=Starter%20Packaging%20Line","Get a quote →"),
  ("line","Custom Automation","Special processes integrated into your existing production.",
   ["Process engineering","Existing-line integration"],"contact.html?machine=Custom%20Packaging%20Line","Discuss your project →")],
 [("Line composition","Unscrambler · Filling · Capping · Labeling · Coding · Packing (as required)"),
  ("Capacity","Designed to your bottles-per-hour target"),
  ("Layout","Matched to your workshop floor plan"),
  ("Support","Layout guidance, training and spare parts")],
 ["Turnkey Lines","Food &amp; Beverage","Daily Chemicals","Pharma","Chemicals"], img="automatic-line.jpg")

# ---------------- About ----------------
about = page_hero("About", "About Tavenrox",
 "Automatic packaging equipment configured around your product — filling, capping, labeling and complete lines.") + f"""
<section><div class="wrap"><div class="grid grid-2" style="align-items:start">
<div>
<div class="eyebrow">Who We Are</div>
<h2 style="margin:14px 0 18px">Packaging machinery, configured — not just sold</h2>
<p class="lead">Tavenrox focuses on automatic production equipment for packaging:
filling machines, capping machines, labeling machines and complete packaging lines.</p>
<p style="color:var(--muted);margin-top:16px">Every project starts with your material, container and target output.
From that we configure the machine or line, confirm the specification with you, test before shipment,
and support installation, training and spare parts after delivery.</p>
<div style="margin-top:30px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-accent" href="products.html">See Our Machines</a>
<a class="btn btn-outline" href="contact.html">Talk to Us</a></div>
</div>
<div class="grid" style="gap:22px">
{card("gear","Configured Per Project","Filling principle, contact materials, speed and automation level matched to your product.",
 [],"contact.html","Start with your product →")}
{card("shield","Tested Before Shipment","Machines are tested against your bottle and material parameters before dispatch.",
 [],"contact.html","Ask about testing →")}
{card("line","Support After Delivery","Layout guidance, operation training and spare-parts support for stable production.",
 [],"contact.html","Contact support →")}
</div></div></div></section>
{cta_band()}"""
page("about.html", "About Us",
     "About Tavenrox packaging machinery: automatic filling, capping, labeling machines and complete packaging lines configured per project.", about)

# ---------------- Contact ----------------
contact = page_hero("Contact", "Request a Quotation",
 "Tell us your material, bottle, filling volume and target capacity — we reply with a configuration and quotation.") + f"""
<section><div class="wrap"><div class="grid grid-2" style="align-items:start">
<div>
<div class="eyebrow">Contact</div>
<h2 style="margin:14px 0 18px">Talk to Tavenrox</h2>
<p class="lead">The fastest way to an accurate quote: send your product material, a photo of your
bottle/container, filling volume and target bottles per hour.</p>
<div class="grid" style="gap:20px;margin-top:36px">
{card("fill","WhatsApp / Telephone",f'<a href="{WA}" target="_blank" rel="noopener"><b>{PHONE_DISPLAY}</b></a><br>Tap to chat — send bottle photos directly.',[],WA,"Chat now →")}
{card("label","Email",f'<a href="mailto:{EMAIL}"><b>{EMAIL}</b></a><br>Send drawings, bottle samples info or line requirements.',[],f"mailto:{EMAIL}","Write an email →")}
</div></div>
<form class="form" onsubmit="return false">
<h3 style="margin-bottom:22px">Quotation Request</h3>
<div class="form-grid">
<div class="field full"><label for="machine">Machine / Line</label>
<input id="machine" placeholder="e.g. Automatic liquid filling machine"></div>
<div class="field"><label for="material">Product / Material *</label>
<input id="material" placeholder="e.g. Shampoo, edible oil, sauce"></div>
<div class="field"><label for="bottle">Bottle / Container *</label>
<input id="bottle" placeholder="e.g. 500ml PET round bottle"></div>
<div class="field"><label for="volume">Filling Volume</label>
<input id="volume" placeholder="e.g. 500 ml"></div>
<div class="field"><label for="capacity">Target Capacity</label>
<input id="capacity" placeholder="e.g. 2000 bottles/hour"></div>
<div class="field"><label for="capline">Cap Type / Line Needs</label>
<input id="capline" placeholder="e.g. Pump head, need labeling too"></div>
<div class="field"><label for="country">Destination Country</label>
<input id="country" placeholder="e.g. United States"></div>
<div class="field"><label for="name">Your Name</label>
<input id="name" placeholder="Name / Company"></div>
<div class="field"><label for="contact">WhatsApp / Email</label>
<input id="contact" placeholder="How we reply to you"></div>
<div class="field full"><label for="message">Message</label>
<textarea id="message" rows="4" placeholder="Anything else about your product or production"></textarea></div>
</div>
<div class="form-actions">
<button class="btn btn-quote wa" id="send-whatsapp" type="button">Send via WhatsApp</button>
<button class="btn btn-quote" id="send-email" type="button">Send via Email</button>
</div>
<p class="note">Submitting opens WhatsApp or your email app with the details filled in — nothing is stored on this website.</p>
</form>
</div></div></section>"""
page("contact.html", "Contact & Request a Quotation",
     f"Contact Tavenrox packaging machinery: email {EMAIL}, WhatsApp {PHONE_DISPLAY}. Send material, bottle and capacity for a quotation.", contact)

# ---------------- SEO / misc files ----------------
pages = ["index.html", "products.html", "filling-machines.html", "capping-machines.html",
         "labeling-machines.html", "packaging-lines.html", "about.html", "contact.html"]
# Custom domain: tavenrox.com (CNAME file preserved from existing site).
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap += "".join(f"  <url><loc>{'https://tavenrox.com/' if p=='index.html' else f'https://tavenrox.com/{p}'}</loc></url>\n" for p in pages) + "</urlset>\n"
(ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
(ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://tavenrox.com/sitemap.xml\n", encoding="utf-8")
(ROOT / "llms.txt").write_text(
 f"# {BRAND} Packaging Machinery\n\nAutomatic filling machines, capping machines, labeling machines and complete packaging lines, configured per project.\n"
 f"Contact: {EMAIL} / WhatsApp {PHONE_DISPLAY}\n\n## Pages\n" +
 "".join(f"- {p}\n" for p in pages), encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
for old, new in [("filling-machine.html","filling-machines.html"),("capping-machine.html","capping-machines.html"),
                 ("labeling-machine.html","labeling-machines.html"),("automated-line.html","packaging-lines.html")]:
    (ROOT / old).write_text(
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Redirecting…</title>'
        f'<link rel="canonical" href="https://tavenrox.com/{new}">'
        f'<meta http-equiv="refresh" content="0; url={new}"></head>'
        f'<body><p>This page has moved to <a href="{new}">{new}</a>.</p></body></html>', encoding="utf-8")
print("done:", len(pages), "pages + 4 legacy redirects")
