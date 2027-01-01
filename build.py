#!/usr/bin/env python3
"""Tavenrox static site generator. Edit content here, run: python3 build.py
Output: plain HTML/CSS/JS for GitHub Pages (no build step needed on GitHub)."""
import html as _html
import json
import pathlib
import re
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from insights_articles import ARTICLES as INSIGHT_ARTICLES

ROOT = pathlib.Path(__file__).parent
BRAND = "TAVENROX"
EMAIL = "jaxmo@tavenrox.com"
PHONE_DISPLAY = "+86 158 1185 4803"
WA = "https://wa.me/8615811854803"

# --- Phase 1 (2026-12-29): Zoho Forms backend + GA4. Fill these in when provided. ---
GA4_ID = ""  # e.g. "G-XXXXXXXXXX"; empty = no external gtag script, dataLayer helper only
ZOHO_FORM_ACTION = "https://forms.zohopublic.com/jaxmotave1/form/TavenroxRFQ/formperma/-yV9UNlCQT3TBiKk7SpXi4gQMbWlIWwfrdIR5upqC_k/htmlRecords/submit"  # from exported Zoho HTML 2026-12-29
# Maps our field keys to Zoho field names. Placeholder values = keys until the
# exported Zoho HTML is provided; then replace values with Zoho's name attributes.
ZOHO_FIELD_NAMES = {
    "name": "SingleLine",
    "company": "SingleLine1",
    "work_email": "Email",
    "whatsapp": "PhoneNumber_countrycode",  # Zoho phone input name in exported HTML
    "country": "SingleLine2",
    "product_category": "Dropdown",
    "machine_of_interest": "SingleLine3",
    "product_liquid_type": "SingleLine4",
    "filling_volume": "SingleLine5",
    "target_output": "SingleLine6",
    "bottle_material_size": "SingleLine7",
    "cap_type": "SingleLine8",
    "expected_purchase_time": "SingleLine9",
    "additional_requirements": "MultiLine",  # Zoho label renamed to "Requirement" 2026-12-30
    "bottle_photo": "FileUpload",  # Zoho file upload, required, max 20MB
    "source_page": "SingleLine10",
    "utm": "SingleLine11",
}

ADDRESS = "No. 1 Dongsheng Road, Chadong Village, Shiji Town, Panyu District, Guangzhou City, Guangdong Province, China"
HOURS = "Mon–Sat 9:00–18:00 (UTC+8, Beijing time)"  # assumed — confirm with Jaxxx

# (label, href, [(sublabel, subhref), ...] or None)
NAV = [("Products", "products.html", [
           ("Filling Machines", "filling-machines.html"),
           ("Capping Machines", "capping-machines.html"),
           ("Labeling Machines", "labeling-machines.html"),
           ("Packaging Lines", "packaging-lines.html"),
           ("Accessories", "products.html#accessories")]),
       ("Solutions by Industry", "solutions.html", [
           ("All Industries", "solutions.html"),
           ("Food & Beverage", "food-beverage-filling-solutions.html"),
           ("Pharmaceutical", "pharmaceutical-filling-solutions.html"),
           ("Cosmetics & Daily Chemicals", "cosmetic-filling-solutions.html"),
           ("Chemical & Agrochemical", "chemical-filling-solutions.html")]),
       ("Case Studies", "case-studies.html", None),
       ("About Us", "about.html", None),
       ("Insights", "insights/", [
           ("All Insights", "insights/"),
           ("Buying Guides", "insights/?cat=buying-guides"),
           ("Cost & ROI Analysis", "insights/?cat=cost-roi"),
           ("Technical Troubleshooting & Compliance", "insights/?cat=compliance-fat")])]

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

def esc(t):
    return _html.escape(str(t), quote=True)

def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n,
                                 "item": "https://tavenrox.com/" + ("" if h == "index.html" else h)}
                                for i, (n, h) in enumerate(items)]}

def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

def header(active, title, desc, noindex=False, extra_ld=None, og_type="website", og_image=None):
    canonical = ("https://tavenrox.com/" if active == "index.html"
                 else "https://tavenrox.com/insights/" if active == "insights/index.html"
                 else f"https://tavenrox.com/{active}")
    def nav_item(name, href, sub):
        is_active = href == active or (href == "insights/" and active.startswith("insights/"))
        cls = ' class="active"' if is_active else ""
        if not sub:
            return f'<a href="{href}"{cls}>{name}</a>'
        subs = "".join(f'<a href="{h}">{n}</a>' for n, h in sub)
        return f'<span class="has-sub"><a href="{href}"{cls}>{name}</a><span class="sub">{subs}</span></span>'
    menu = "\n".join(nav_item(*item) for item in NAV)
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    full_title = title if "TAVENROX" in title.upper() else f"Tavenrox | {title}"
    ld_blocks = [{"@context": "https://schema.org", "@type": "Organization", "name": BRAND,
                  "url": "https://tavenrox.com/", "email": EMAIL, "telephone": PHONE_DISPLAY,
                  "address": ADDRESS,
                  "description": "Automatic filling machines, capping machines, labeling machines and complete packaging lines."}]
    if active == "index.html":
        ld_blocks.append({"@context": "https://schema.org", "@type": "WebSite", "name": "Tavenrox",
                          "url": "https://tavenrox.com/"})
    ld_blocks += list(extra_ld or [])
    ld_html = "".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + "</script>" for b in ld_blocks)
    ga_loader = (f'\n<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
                 f"\n<script>gtag('js', new Date()); gtag('config', '{GA4_ID}');</script>") if GA4_ID else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{full_title}</title>
<meta name="description" content="{desc}">
{robots}
<meta property="og:title" content="{full_title}">
<meta property="og:site_name" content="Tavenrox">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="{og_type}">
<link rel="canonical" href="{canonical}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image or 'https://tavenrox.com/assets/img/packaging-line-1024.webp'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="apple-touch-icon" href="assets/img/favicon.png">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}</script>{ga_loader}<style>__INLINE_CSS__</style>
{ld_html}
</head>
<body>
<div class="topbar"><div class="wrap">
<span>Automatic Filling · Capping · Labeling · Complete Packaging Lines</span>
<span><a href="mailto:{EMAIL}">{EMAIL}</a> &nbsp;|&nbsp; <a href="{WA}" target="_blank" rel="noopener">WhatsApp {PHONE_DISPLAY}</a></span>
</div></div>
<header class="site"><div class="wrap nav">
<a href="index.html" aria-label="Tavenrox home"><img class="logo-img" src="assets/img/logo.png" alt="TAVENROX Packaging Machinery" width="420" height="96"></a>
<nav class="menu">{menu}</nav>
<a class="btn btn-quote nav-cta" href="contact.html#rfq">Get a Quote</a>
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
<li><a href="packaging-lines.html">Packaging Lines</a></li>
<li><a href="products.html#accessories">Accessories</a></li></ul></div>
<div><p class="foot-title">Company</p><ul>
<li><a href="solutions.html">Solutions by Industry</a></li>
<li><a href="factory-qc.html">Factory &amp; QC</a></li>
<li><a href="case-studies.html">Case Studies</a></li>
<li><a href="about.html">About Tavenrox</a></li>
<li><a href="service-support.html">Service &amp; Support</a></li>
<li><a href="contact.html#rfq">Request a Quote</a></li></ul></div>
<div><p class="foot-title">Resources</p><ul>
<li><a href="insights/">Insights</a></li>
<li><a href="insights/?cat=buying-guides">Buying Guides</a></li>
<li><a href="insights/?cat=cost-roi">Cost &amp; ROI Analysis</a></li>
<li><a href="insights/?cat=compliance-fat">Compliance &amp; FAT</a></li>
<li><a href="factory-qc.html">Factory &amp; QC</a></li>
<li><a href="service-support.html">Service &amp; Support</a></li></ul></div>
<div><p class="foot-title">Contact</p><ul>
<li>{ADDRESS} (<a href="https://www.google.com/maps/search/?api=1&query=No.%201%20Dongsheng%20Road%2C%20Chadong%20Village%2C%20Shiji%20Town%2C%20Panyu%20District%2C%20Guangzhou%20City%2C%20Guangdong%20Province%2C%20China" target="_blank" rel="noopener">View on Google Maps</a>)</li>
<li>Working hours: {HOURS}</li>
<li>We reply within 12-24 hours.</li>
<li>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>WhatsApp / Tel: <a href="{WA}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></li></ul></div>
</div>
<div class="copy"><span>© <span id="year">2026</span> {BRAND} Packaging Machinery. All rights reserved.</span>
<span><a href="privacy.html">Privacy Policy</a> &nbsp;·&nbsp; <a href="terms.html">Terms of Use</a></span></div>
</div></footer>
<a class="email-float" href="mailto:{EMAIL}?subject=Packaging%20machinery%20inquiry" title="Email {EMAIL} — send your bottle photo for a free line layout" aria-label="Email {EMAIL} — send your bottle photo for a free line layout">✉ Email Us</a>
<a class="wa-float" href="{WA}?text=Hello%20Tavenrox%2C%20I%20would%20like%20a%20quotation%20for%20packaging%20machinery." target="_blank" rel="noopener">💬 WhatsApp Us</a>
<script>__INLINE_JS__</script>
</body></html>"""

def page(active, title, desc, body, noindex=False, extra_ld=None, og_type="website", og_image=None):
    html = (header(active, title, desc, noindex=noindex, extra_ld=extra_ld, og_type=og_type, og_image=og_image) + body + FOOTER)
    html = html.replace("__INLINE_CSS__", CSS).replace("__INLINE_JS__", JS)
    if "/" in active:  # subdir page (insights/): prefix relative href/src/srcset with ../
        html = re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|/|data:)([^"]+)"', r'\1="../\2"', html)
        html = re.sub(r'srcset="(?!https?:|/)([^"]+)"',
                      lambda m: 'srcset="' + ", ".join("../" + part.strip() if part.strip() and not part.strip().startswith(("http", "/")) else part
                                                       for part in m.group(1).split(",")) + '"', html)
        (ROOT / active).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / active).write_text(html, encoding="utf-8")
    print("built", active)

def card(icon, title, text, items, href, cta="View machines →", img=None, micro=None, alt=None):
    lis = "".join(f"<li>{i}</li>" for i in items)
    if cta.lower().startswith("get a quote"):
        cta_html = f'<a class="btn btn-quote btn-sm" href="{href}" aria-label="Get a Quote for {title}">Get a Quote</a>'
    else:
        visible = cta
        if cta.lower().startswith("view "):
            visible = "View " + re.sub(r"<[^>]+>", "", title) + " \u2192"
        cta_html = f'<a class="more" href="{href}" aria-label="{cta} {title}">{visible}</a>'
    stem = img.rsplit('.', 1)[0] if img else ''
    img_html = (f'<img class="card-img" src="assets/img/{stem}-640.webp" '
                f'srcset="assets/img/{stem}-640.webp 640w, assets/img/{stem}-1024.webp 1024w" '
                f'sizes="(max-width:620px) 100vw, (max-width:960px) 50vw, 360px" '
                f'alt="{alt or title}" width="640" height="480" loading="lazy" decoding="async">') if img else f'<div class="icon">{ICONS[icon]}</div>'
    micro_html = ""
    if micro:
        rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in micro)
        micro_html = f'<dl class="micro">{rows}</dl>'
    return f"""<article class="card">{img_html}
<h2 class="card-title">{title}</h2><p>{text}</p><ul>{lis}</ul>{micro_html}{cta_html}</article>"""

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
<a class="btn btn-quote" href="contact.html#rfq">Request Line Proposal &amp; Quote</a>
<a class="btn btn-ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>
</div></div></section>"""

def spec_table(rows):
    trs = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f'<table class="spec">{trs}</table>'

# ---------------- Insights helpers ----------------
INSIGHT_CATS = [("all", "All"), ("buying-guides", "Buying Guides"), ("cost-roi", "Cost & ROI"),
                ("application-tips", "Application Tips"), ("compliance-fat", "Compliance & FAT"),
                ("case-studies", "Case Studies")]
INSIGHT_PAGES = ["insights/"] + [f"insights/{a['slug']}.html" for a in INSIGHT_ARTICLES]

def read_minutes(a):
    text = re.sub(r"<[^>]+>", " ", a["body"]) + " " + " ".join(q + " " + x for q, x in a["faq"])
    return max(3, round(len(text.split()) / 200))

def insight_card(a):
    mins = read_minutes(a)
    search = esc((a["title"] + " " + a["summary"] + " " + a["keywords"] + " " + a["cat_label"]).lower())
    return f"""<article class="ins-card" data-cat="{a['cat']}" data-search="{search}">
<a class="ins-cover" href="insights/{a['slug']}.html" aria-label="{esc(a['title'])}">
<img src="assets/img/{a['img']}-640.webp" srcset="assets/img/{a['img']}-640.webp 640w, assets/img/{a['img']}-1024.webp 1024w"
sizes="(max-width:620px) 100vw, (max-width:960px) 50vw, 380px" alt="{esc(a['alt'])}" width="640" height="360" loading="lazy" decoding="async"></a>
<div class="ins-card-body">
<div class="ins-cat">{esc(a['cat_label'].upper())}</div>
<h3 class="ins-card-title"><a href="insights/{a['slug']}.html">{esc(a['title'])}</a></h3>
<p class="ins-summary">{esc(a['summary'])}</p>
<div class="ins-meta">Updated {a.get("date_label", "December 2026")} · {mins} min read</div>
</div></article>"""

def insights_home_module():
    newest = [a for a in INSIGHT_ARTICLES if a["slug"] == "piston-vs-flowmeter-filling-machine"]
    picks = [a for a in INSIGHT_ARTICLES if a.get("featured")] + newest + \
            [a for a in INSIGHT_ARTICLES if not a.get("featured") and a not in newest][:1]
    cards = "".join(insight_card(a) for a in picks)
    return f"""
<section class="soft"><div class="wrap">
<div class="ins-home-head"><div>
<div class="eyebrow">Insights</div>
<h2 style="margin-top:14px">Latest Insights &amp; Technical Guides</h2></div>
<a class="more" href="insights/">View All Insights →</a></div>
<div class="ins-grid">{cards}</div>
</div></section>"""

def lead_magnet_banner():
    return f"""
<section><div class="wrap"><div class="ins-lead">
<div><h2>Not sure which filling &amp; capping machine fits your bottle?</h2>
<p>Send your bottle photo and target output — we reply with a configuration, a free line layout
and a quotation. We reply within 12-24 hours.</p></div>
<div class="ins-lead-actions">
<a class="btn btn-quote" href="contact.html#rfq">Get a Free Line Layout</a>
<p>Or email your bottle photo directly to <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div></div></div></section>"""

# Internal-linking (2026-12-31 audit): contextual guide clusters so Insights articles
# receive body links from product / category / industry pages, not only the hub.
GUIDE_CLUSTERS = {
 "filling": ["piston-vs-flowmeter-filling-machine",
             "piston-vs-gravity-vs-pump-filling-machine",
             "fat-acceptance-checklist-packaging-line"],
 "capping": ["how-to-choose-a-capping-machine-by-cap-type",
             "fat-acceptance-checklist-packaging-line",
             "how-much-does-a-turnkey-beverage-bottling-line-cost"],
 "labeling": ["round-flat-double-side-labeling-machine-guide",
              "fat-acceptance-checklist-packaging-line",
              "how-much-does-a-turnkey-beverage-bottling-line-cost"],
 "packaging-lines": ["monoblock-vs-modular-bottling-lines",
           "how-much-does-a-turnkey-beverage-bottling-line-cost",
           "fat-acceptance-checklist-packaging-line"],
 "food-beverage-filling-solutions": ["piston-vs-gravity-vs-pump-filling-machine",
             "how-much-does-a-turnkey-beverage-bottling-line-cost",
             "fat-acceptance-checklist-packaging-line"],
 "cosmetic-filling-solutions": ["typical-shampoo-filling-line-configuration",
             "how-to-choose-a-capping-machine-by-cap-type",
             "round-flat-double-side-labeling-machine-guide"],
 "pharmaceutical-filling-solutions": ["fat-acceptance-checklist-packaging-line",
             "how-to-choose-a-capping-machine-by-cap-type",
             "piston-vs-gravity-vs-pump-filling-machine"],
 "chemical-filling-solutions": ["piston-vs-gravity-vs-pump-filling-machine",
             "round-flat-double-side-labeling-machine-guide",
             "fat-acceptance-checklist-packaging-line"],
}
GUIDE_CLUSTERS["lines"] = GUIDE_CLUSTERS["packaging-lines"]
ARTICLE_RELATED = {
 "how-much-does-a-turnkey-beverage-bottling-line-cost":
   ["semi-automatic-vs-automatic-filling-line-roi", "piston-vs-gravity-vs-pump-filling-machine",
    "fat-acceptance-checklist-packaging-line"],
 "piston-vs-gravity-vs-pump-filling-machine":
   ["piston-vs-flowmeter-filling-machine", "semi-automatic-vs-automatic-filling-line-roi",
    "typical-shampoo-filling-line-configuration"],
 "how-to-choose-a-capping-machine-by-cap-type":
   ["round-flat-double-side-labeling-machine-guide", "typical-shampoo-filling-line-configuration",
    "fat-acceptance-checklist-packaging-line"],
 "fat-acceptance-checklist-packaging-line":
   ["how-much-does-a-turnkey-beverage-bottling-line-cost", "typical-shampoo-filling-line-configuration",
    "semi-automatic-vs-automatic-filling-line-roi"],
 "semi-automatic-vs-automatic-filling-line-roi":
   ["how-much-does-a-turnkey-beverage-bottling-line-cost", "piston-vs-gravity-vs-pump-filling-machine",
    "typical-shampoo-filling-line-configuration"],
 "round-flat-double-side-labeling-machine-guide":
   ["how-to-choose-a-capping-machine-by-cap-type", "typical-shampoo-filling-line-configuration",
    "how-much-does-a-turnkey-beverage-bottling-line-cost"],
 "typical-shampoo-filling-line-configuration":
   ["how-to-choose-a-capping-machine-by-cap-type", "round-flat-double-side-labeling-machine-guide",
    "semi-automatic-vs-automatic-filling-line-roi"],
 "monoblock-vs-modular-bottling-lines":
   ["how-much-does-a-turnkey-beverage-bottling-line-cost",
    "semi-automatic-vs-automatic-filling-line-roi",
    "fat-acceptance-checklist-packaging-line"],
 "piston-vs-flowmeter-filling-machine":
   ["piston-vs-gravity-vs-pump-filling-machine",
    "fat-acceptance-checklist-packaging-line",
    "how-much-does-a-turnkey-beverage-bottling-line-cost"],
}

def guides_section(slugs, heading="Buying guides &amp; technical resources"):
    by_slug = {a["slug"]: a for a in INSIGHT_ARTICLES}
    cards = "".join(insight_card(by_slug[x]) for x in slugs if x in by_slug)
    if not cards:
        return ""
    return f"""
<section><div class="wrap">
<div class="ins-home-head"><div>
<div class="eyebrow">Insights</div>
<h2 style="margin-top:14px">{heading}</h2></div>
<a class="more" href="insights/">View All Insights \u2192</a></div>
<div class="ins-grid">{cards}</div>
</div></section>"""

MICRO = {
 "filling": [("Suitable for", "Liquids, pastes, powders &amp; granules"),
             ("Capacity", "Configured to your target output"),
             ("Core configuration", "PLC + touch-screen control options; stainless contact parts configurable")],
 "capping": [("Suitable for", "Screw caps, press caps, pump heads &amp; foil seals"),
             ("Capacity", "Matched to your filling line output"),
             ("Core configuration", "Adjustable torque/pressure; automatic cap sorting options")],
 "labeling": [("Suitable for", "Round, flat &amp; square bottles and jars"),
              ("Capacity", "Matched to your line output"),
              ("Core configuration", "Servo labeling options; print-and-apply available")],
 "lines": [("Suitable for", "Liquid &amp; viscous products, multi-SKU production"),
           ("Capacity", "Designed around your bottles-per-hour target"),
           ("Core configuration", "Unscrambling → filling → capping → labeling → packing, one layout")],
}

def line_flow():
    steps = [("Bottle Unscrambling", "Bottles sorted &amp; fed in line"),
             ("Filling", "Accurate, clean dosing"),
             ("Capping", "Consistent sealing torque"),
             ("Labeling", "Precise, wrinkle-free labels"),
             ("Coding &amp; Packing", "Date coding, cartoning &amp; packing options")]
    parts = []
    for i, (t, d) in enumerate(steps):
        if i: parts.append('<div class="line-arrow" aria-hidden="true">→</div>')
        parts.append(f'<div class="line-step"><b>{t}</b><span>{d}</span></div>')
    return f"""<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Complete Line Combination</div>
<h2>From a single machine to a complete line</h2>
<p>Start with the machine you need today, or combine the full sequence in one layout —
matched speeds, one supplier, one responsibility.</p></div>
<div class="line-flow">{''.join(parts)}</div>
<div style="margin-top:34px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?product=packaging-lines#rfq">Request Line Proposal &amp; Quote</a>
<a class="btn btn-outline" href="packaging-lines.html">See Packaging Lines</a>
</div></div></section>"""

# ---------------- Home ----------------
home = f"""
<div class="hero-full">
<div class="slides">
<figure class="slide active" data-caption="Complete Packaging Lines"><img src="assets/img/packaging-line-1024.webp" srcset="assets/img/packaging-line-640.webp 640w, assets/img/packaging-line-1024.webp 1024w" sizes="(max-width:960px) 100vw, 58vw" alt="Complete automatic filling, capping and labeling packaging line" width="1024" height="746" fetchpriority="high" decoding="async"></figure>
<figure class="slide" data-caption="Automatic Filling Machines"><img src="assets/img/filling-machine-1024.webp" srcset="assets/img/filling-machine-640.webp 640w, assets/img/filling-machine-1024.webp 1024w" sizes="(max-width:960px) 100vw, 58vw" alt="Automatic liquid filling machine" width="1024" height="781" loading="lazy" decoding="async"></figure>
<figure class="slide" data-caption="Automatic Capping Machines"><img src="assets/img/capping-machine-1024.webp" srcset="assets/img/capping-machine-640.webp 640w, assets/img/capping-machine-1024.webp 1024w" sizes="(max-width:960px) 100vw, 58vw" alt="Automatic bottle capping machine" width="1024" height="770" loading="lazy" decoding="async"></figure>
<figure class="slide" data-caption="Automatic Labeling Machines"><img src="assets/img/labeling-machine-1024.webp" srcset="assets/img/labeling-machine-640.webp 640w, assets/img/labeling-machine-1024.webp 1024w" sizes="(max-width:960px) 100vw, 58vw" alt="Automatic round bottle labeling machine" width="1024" height="762" loading="lazy" decoding="async"></figure>
</div>
<div class="wrap"><div class="copy">
<div class="eyebrow">Premium Packaging Machinery · Factory Direct</div>
<h1>Turnkey Filling, Capping &amp; Labeling Lines <em>for Liquid &amp; Viscous Products</em></h1>
<p class="sub"><strong>Industrial Filling, Capping &amp; Labeling Machines Manufacturer</strong>
<span>TAVENROX designs and manufactures filling machines, capping machines, labeling machines
and complete packaging lines for liquid and viscous products.</span>
<span>From individual machines to customized production lines, we configure packaging equipment
around your product characteristics, bottle specifications and production capacity.</span></p>
<div class="hero-actions">
<a class="btn btn-quote" href="contact.html#rfq">Get a Custom Quote</a>
<a class="btn btn-outline" href="factory-qc.html">Factory Tour &amp; FAT</a>
</div>
<p class="hero-trust">Trusted by producers in <b>80+ countries</b> who have visited our factory · <b>100% tested</b> before shipment</p>
</div></div>
<button class="arrow prev" aria-label="Previous slide">‹</button>
<button class="arrow next" aria-label="Next slide">›</button>
<div class="dots"></div>
<div class="slide-caption">Complete Packaging Lines</div>
</div>


<div class="stats trust-bar" aria-label="Why buyers trust Tavenrox"><div class="wrap"><div class="grid grid-4">
<div class="stat"><b>80<em>+</em></b><span>Countries Visited Our Factory</span></div>
<div class="stat"><b>100<em>%</em></b><span>Tested Before Shipment</span></div>
<div class="stat"><b>4</b><span>Core Product Lines</span></div>
<div class="stat"><b style="font-size:clamp(24px,3vw,36px);padding-top:10px">Guangzhou Factory</b><span>Video Inspection Available</span></div>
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
<a class="btn btn-accent" href="factory-qc.html">Factory &amp; Quality Control</a>
<a class="btn btn-outline" href="case-studies.html">Typical Line Configurations</a>
<a class="btn btn-outline" href="about.html">About Tavenrox</a>
<a class="btn btn-outline" href="contact.html#rfq">Book a Factory Visit</a>
</div></div>
<img src="assets/img/automatic-line-1024.webp" srcset="assets/img/automatic-line-640.webp 640w, assets/img/automatic-line-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Complete automatic packaging line in the Tavenrox factory" width="1024" height="762" loading="lazy" decoding="async">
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
<a class="more" href="contact.html#rfq">Tell us your product</a> — we will prepare the right machine for you to see.</p>
</div></section>

<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Product Range</div>
<h2>One supplier for the whole packaging line</h2>
<p>Start with a single machine or a complete line. Every configuration is matched to your
material, container and target output — not sold off a fixed shelf.</p></div>
<div class="grid grid-4">
{card("fill","Filling Machines","Industrial filling machines for water-like liquids, viscous products, pastes, powders and granules. Available in semi-automatic and automatic configurations according to your filling volume, container and production requirements.",
 ["Automatic liquid filling machines","Paste filling machines","Powder &amp; granule filling machines","Semi-automatic filling machines"],"filling-machines.html", img="filling-machine.jpg", alt="Automatic liquid filling machine",
 micro=[("Suitable materials","Liquids, pastes, powders &amp; granules"),("Containers","Plastic / glass bottles, jars &amp; cans"),("Core function","Accurate, clean dosing with anti-drip nozzles")])}
{card("cap","Capping Machines","Automatic capping machines matched to your closure — screw caps, press caps, pump heads, trigger sprayers and foil seals — with consistent sealing on every bottle.",
 ["Automatic screw capping machines","Pump-head capping machines","Press capping machines","Induction sealing machines"],"capping-machines.html", img="capping-machine.jpg", alt="Automatic bottle capping machine",
 micro=[("Suitable closures","Screw caps, press caps, pump heads &amp; foil seals"),("Containers","Plastic / glass bottles &amp; jars"),("Core function","Adjustable torque / pressure, automatic cap feeding options")])}
{card("label","Labeling Machines","Automatic labeling machines for round, flat and square containers — single-side, double-side and print-and-apply configurations matched to your label and line speed.",
 ["Round bottle labeling machines","Flat bottle labeling machines","Double-side labeling machines","Print-and-apply labeling"],"labeling-machines.html", img="labeling-machine.jpg", alt="Automatic round bottle labeling machine",
 micro=[("Suitable bottles","Round, flat &amp; square bottles and jars"),("Labels","Self-adhesive; print-and-apply options"),("Core function","Precise, wrinkle-free label placement")])}
{card("line","Packaging Lines","Complete packaging lines integrating bottle unscrambling, filling, capping, labeling, coding and packing — one layout, one supplier, one responsibility.",
 ["Complete liquid filling lines","Filling &amp; capping lines","Filling, capping &amp; labeling lines","Customized packaging lines"],"packaging-lines.html", img="packaging-line.jpg", alt="Complete automatic filling and packaging line",
 micro=[("Suitable materials","Liquid &amp; viscous products"),("Containers","Bottles &amp; jars, multi-SKU changeover options"),("Core function","Matched line speed from unscrambling to packing")])}
</div></div></section>

{line_flow()}

<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Industries</div>
<h2>Built for your industry</h2>
<p>Different materials demand different filling principles, contact materials and cleaning routines.
We configure accordingly.</p></div>
<div class="grid grid-4">
{card("fill","Food &amp; Beverage","Drinks, edible oil, sauces, honey, condiments and more.",["Hygienic contact parts","Fast flavor changeover"],"food-beverage-filling-solutions.html","See industry solution →")}
{card("cap","Cosmetics &amp; Daily Chemicals","Shampoo, detergent, cosmetics and disinfectants.",["Viscous &amp; foaming liquids","Pump &amp; trigger closures"],"cosmetic-filling-solutions.html","See industry solution →")}
{card("shield","Pharma &amp; Healthcare","Oral liquids, supplements and health products.",["Small-volume dosing options","Enclosed filling options to confirm"],"pharmaceutical-filling-solutions.html","See industry solution →")}
{card("gear","Chemical &amp; Agrochemical","Pesticides, lubricants, coatings and industrial liquids.",["Corrosion-resistant options to confirm","Sealed filling options"],"chemical-filling-solutions.html","See industry solution →")}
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
{insights_home_module()}
{cta_band()}
"""
page("index.html", "TAVENROX | Industrial Filling, Capping & Turnkey Packaging Lines Manufacturer",
     "TAVENROX is an industrial filling, capping and labeling machines manufacturer in Guangzhou, China: automatic filling machines, capping machines, labeling machines and turnkey packaging lines for liquid and viscous products, configured per project. Send your product and bottle details — quotation response within 24 hours.", home)

# ---------------- Products ----------------
products = page_hero("Products", "Products",
    "Filling, capping, labeling and complete lines — every machine configured around your material, container and capacity.") + f"""
<section><div class="wrap"><div class="grid grid-2">
{card("fill","Filling Machines","Liquid, paste, powder and granule filling — semi-automatic to fully automatic rotary lines.",
 ["Automatic liquid filling machines","Paste &amp; sauce filling machines","Powder &amp; granule filling machines","Tabletop semi-automatic fillers"],"filling-machines.html", micro=MICRO["filling"])}
{card("cap","Capping Machines","Screw capping, press capping, pump-head capping and induction foil sealing.",
 ["Automatic screw capping machines","Press cap &amp; pump-head capping","Foil induction sealing machines"],"capping-machines.html", micro=MICRO["capping"])}
{card("label","Labeling Machines","Round-bottle, flat-bottle and double-side labeling with print-and-apply options.",
 ["Round bottle labeling","Flat &amp; square bottle labeling","Double-side labeling"],"labeling-machines.html", micro=MICRO["labeling"])}
{card("line","Complete Packaging Lines","Unscrambling → filling → capping → labeling → coding → packing, designed as one line.",
 ["Food &amp; beverage lines","Daily chemical lines","Pharma &amp; chemical lines"],"packaging-lines.html", micro=MICRO["lines"])}
</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Machine Configurations</div>
<h2>Explore machines by type</h2>
<p>Each configuration has its own page with working principle, applicable materials and containers,
parameter fields and FAQs.</p></div>
<div class="grid grid-4">
<div><h3>Filling Machines</h3><ul>
<li><a class="more" href="automatic-liquid-filling-machine.html">Automatic Liquid Filling Machine</a></li>
<li><a class="more" href="piston-filling-machine.html">Piston Filling Machine</a></li>
<li><a class="more" href="paste-filling-machine.html">Paste Filling Machine</a></li>
<li><a class="more" href="semi-automatic-filling-machine.html">Semi-Automatic Filling Machine</a></li></ul></div>
<div><h3>Capping Machines</h3><ul>
<li><a class="more" href="automatic-screw-capping-machine.html">Automatic Screw Capping Machine</a></li>
<li><a class="more" href="pump-head-capping-machine.html">Pump Head Capping Machine</a></li>
<li><a class="more" href="press-capping-machine.html">Press Capping Machine</a></li>
<li><a class="more" href="induction-sealing-machine.html">Induction Sealing Machine</a></li></ul></div>
<div><h3>Labeling Machines</h3><ul>
<li><a class="more" href="round-bottle-labeling-machine.html">Round Bottle Labeling Machine</a></li>
<li><a class="more" href="flat-bottle-labeling-machine.html">Flat Bottle Labeling Machine</a></li>
<li><a class="more" href="double-side-labeling-machine.html">Double Side Labeling Machine</a></li>
<li><a class="more" href="automatic-labeling-machine.html">Automatic Labeling Machine</a></li></ul></div>
<div><h3>Packaging Lines</h3><ul>
<li><a class="more" href="complete-liquid-filling-line.html">Complete Liquid Filling Line</a></li>
<li><a class="more" href="automatic-bottle-filling-capping-line.html">Automatic Bottle Filling and Capping Line</a></li>
<li><a class="more" href="automatic-filling-capping-labeling-line.html">Automatic Filling Capping and Labeling Line</a></li>
<li><a class="more" href="customized-packaging-production-line.html">Customized Packaging Production Line</a></li></ul></div>
</div></div></section>
<section class="soft" id="accessories"><div class="wrap">
<div class="section-head"><div class="eyebrow">Accessories</div>
<h2>Line accessories, configured with your line</h2>
<p>Supporting equipment matched to your bottles and line speed — specified together with
your filling, capping and labeling machines so everything runs as one system.</p></div>
<div class="grid grid-3">
{card("gear","Bottle Unscramblers &amp; Conveyors","Automatic bottle sorting, feeding and conveying between stations.",
 ["Matched to bottle shape &amp; size","Speed synchronized with the line"],"contact.html?product=accessories#rfq","Get a quote →")}
{card("label","Coding &amp; Marking","Date, batch and barcode coding integrated into the line.",
 ["Inkjet / laser options to confirm","Positioned for label or bottle coding"],"contact.html?product=accessories#rfq","Get a quote →")}
{card("line","Packing Equipment","Cartoning, case packing and end-of-line options to complete the line.",
 ["Configured per carton &amp; output","Layout matched to your workshop"],"contact.html?product=accessories#rfq","Get a quote →")}
</div></div></section>
{line_flow()}
{guides_section(["piston-vs-gravity-vs-pump-filling-machine","how-to-choose-a-capping-machine-by-cap-type","round-flat-double-side-labeling-machine-guide"])}
{cta_band("Not sure which machine fits your product?")}"""
page("products.html", "Packaging Machines — Filling, Capping & Labeling | TAVENROX",
     "Browse Tavenrox filling machines, capping machines, labeling machines and complete packaging lines — each configured around your material, container and target output.", products)

# ---------------- Category pages ----------------
def category(fname, crumb, title, desc, intro, cards, specs, tags, img=None, product='other', components=None, sizes=None, seo_title=None, img_alt=None, detail_cards=None):
    cards_html = "".join(card(*c) for c in cards)
    tags_html = "".join(f'<span class="tag">{t}</span>' for t in tags)
    stem = img.rsplit('.', 1)[0] if img else ''
    hero_img = (f'<div class="wrap"><img class="page-hero-img" src="assets/img/{stem}-1024.webp" '
                f'srcset="assets/img/{stem}-640.webp 640w, assets/img/{stem}-1024.webp 1024w" '
                f'sizes="(max-width:1240px) 100vw, 1152px" alt="{img_alt or title}" width="1024" height="768" '
                f'fetchpriority="high" decoding="async"></div>') if img else ""
    components_html = "".join(f"<li><b>{c}</b></li>" for c in (components or []))
    detail_html = ""
    if detail_cards:
        dcards = "".join(card(icon, name, blurb, [], slug + ".html", "View machine →")
                         for icon, name, blurb, slug in detail_cards)
        detail_html = f"""
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Machine Configurations</div>
<h2>Explore {title.lower()} by type</h2>
<p>Each configuration below has its own page with working principle, applicable materials and
containers, parameter fields and FAQs.</p></div>
<div class="grid grid-4">{dcards}</div>
</div></section>"""
    body = page_hero(crumb, title, intro) + hero_img + f"""
<section><div class="wrap">
<div class="tags">{tags_html}</div>
<div class="grid grid-3">{cards_html}</div>
</div></section>{detail_html}
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Configuration</div>
<h2>Configured around your production</h2>
<p>Final specifications are confirmed against your material, container and target output before quotation.</p></div>
{spec_table(specs)}
<p class="note">Need the full parameter table for your configuration?
<a class="more" href="contact.html?product={product}&amp;request=spec-sheet#rfq">Request the spec sheet (PDF)</a>
— issued against your confirmed bottle, material and output.</p>
<div style="margin-top:26px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-outline" href="assets/tavenrox-brochure.pdf" download>Download PDF Brochure</a>
</div>
</div></section>
<section><div class="wrap"><div class="grid grid-2" style="align-items:start">
<div><div class="eyebrow">Key Components</div>
<h2 style="margin:14px 0 18px">What is inside the machine</h2>
<ul class="checks">{components_html}</ul></div>
<div><div class="eyebrow">Applicable Sizes</div>
<h2 style="margin:14px 0 18px">Bottle, cap &amp; label sizes</h2>
<p class="lead">{sizes}</p>
<p style="color:var(--muted);margin-top:14px">Send a photo or drawing of your container and closure —
tooling and change parts are confirmed against your actual sizes before quotation.</p></div>
</div></div></section>
<section class="soft" id="fat"><div class="wrap">
<div class="section-head"><div class="eyebrow">See It Run</div>
<h2>FAT test video, before shipment</h2>
<p>Every machine is tested before dispatch. Request a factory acceptance test (FAT) video of
{title.lower()} running with container parameters like yours, or join a live video inspection —
see exactly what will be shipped to you.</p></div>
<div style="display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?product={product}&amp;request=fat-video#rfq">Request FAT Test Video</a>
<a class="btn btn-outline" href="factory-qc.html#fat">How FAT &amp; QC work</a>
</div></div></section>
<section><div class="wrap" style="text-align:center">
<h2>Configured around your production</h2>
<p class="lead" style="margin:18px auto 34px">Tell us your material, container and target output —
the inquiry form is pre-filled for {title.lower()}.</p>
<div class="hero-actions" style="justify-content:center">
<a class="btn btn-quote" href="contact.html?product={product}#rfq">Get a Quote</a>
<a class="btn btn-outline" href="{WA}?text=Hello%20Tavenrox%2C%20I%20am%20interested%20in%20{title.replace(' ', '%20')}." target="_blank" rel="noopener">Ask on WhatsApp</a>
</div></div></section>
{guides_section(GUIDE_CLUSTERS.get(product, []))}
{cta_band()}"""
    page(fname, seo_title or title, desc, body,
         extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Products", "products.html"), (title, fname)])])

category("filling-machines.html", "Filling Machines", "Filling Machines",
 "Industrial filling machines for liquids, pastes, powders and granules — automatic liquid, piston, paste and semi-automatic filling machines configured per project.",
 "Accurate, clean and repeatable filling for liquids, pastes, powders and granules — from a single tabletop unit to a high-speed automatic line.",
 [("fill","Automatic Liquid Filling Machine","For water-like to viscous liquids: beverages, oil, detergent, disinfectant.",
   ["Multi-head inline or rotary","Anti-drip filling nozzles","Touch-screen control"],"automatic-liquid-filling-machine.html","View machine →"),
  ("fill","Paste Filling Machine","Piston filling for sauces, creams, honey and other thick products.",
   ["Adjustable filling volume","Heating / stirring options","Easy-clean product path"],"paste-filling-machine.html","View machine →"),
  ("fill","Powder &amp; Granule Filling Machine","Auger and weighing filling for powders, granules and small solids.",
   ["Auger dosing for powders","Weighing for granules","Dust-controlled filling"],"contact.html?product=filling&amp;machine=Powder%20Filling%20Machine#rfq","Get a quote →"),
  ("fill","Semi-Automatic Filling Machine","Tabletop and floor-standing units for start-ups and small batches.",
   ["Low investment, fast payback","Simple operation","Upgrade path to automatic"],"semi-automatic-filling-machine.html","View machine →"),
  ("line","Filling Production Line","Filling integrated with capping, labeling and coding as one line.",
   ["Single line layout","Matched line speed","One supplier responsibility"],"packaging-lines.html","See packaging lines →"),
  ("gear","Custom Filling Solutions","Special materials, containers or processes — engineered per project.",
   ["Corrosion / explosion-proof options","Special container handling","Process integration"],"contact.html?product=filling&amp;machine=Custom%20Filling%20Solution#rfq","Discuss your project →")],
 [("Filling materials","Liquid · Paste · Powder · Granule"),
  ("Filling range &amp; accuracy","Configured to your volume and tolerance"),
  ("Speed","Matched to your target bottles per hour"),
  ("Containers","Plastic / glass bottles, jars, cans, pouches"),
  ("Contact materials","Food-grade stainless options (e.g. 304 / 316L)"),
  ("Control","PLC + touch screen options"),
  ("Utilities","Power and compressed-air requirements confirmed per configuration")],
 ["Liquid Filling","Paste Filling","Powder Filling","Granule Filling","Semi-Automatic","Fully Automatic"], img="filling-machine.jpg",
 product="filling",
 components=["Filling heads &amp; anti-drip nozzles matched to your material",
             "PLC + touch-screen control options",
             "Stainless product-contact parts, grade configurable (e.g. 304 / 316L)",
             "Conveyor and bottle-positioning matched to your container"],
 sizes="Bottle and jar sizes are confirmed per project — filling volume, neck finish and container height all affect head and conveyor tooling.",
 seo_title="Industrial Filling Machines | TAVENROX", img_alt="Automatic liquid filling machine",
 detail_cards=[("fill","Automatic Liquid Filling Machine","Inline multi-head filling for water-like to viscous liquids.","automatic-liquid-filling-machine"),
               ("fill","Piston Filling Machine","Volumetric piston dosing for viscous products and pastes.","piston-filling-machine"),
               ("fill","Paste Filling Machine","Thick sauces, creams and honey into bottles and jars.","paste-filling-machine"),
               ("fill","Semi-Automatic Filling Machine","Operator-loaded filling for small batches and start-ups.","semi-automatic-filling-machine")])

category("capping-machines.html", "Capping Machines", "Capping Machines",
 "Automatic screw capping, press capping, pump-head capping and induction foil sealing machines, matched to your closure.",
 "Consistent sealing torque and clean presentation for screw caps, press caps, pump heads and foil seals.",
 [("cap","Automatic Screw Capping Machine","For threaded caps on bottles and jars across food, chemical and pharma.",
   ["Consistent capping torque","Automatic cap sorting &amp; feeding","Quick size changeover"],"automatic-screw-capping-machine.html","View machine →"),
  ("cap","Pump-Head Capping Machine","For pump dispensers, trigger sprayers and lotion pumps.",
   ["Pump orientation handling","Gentle, damage-free capping"],"pump-head-capping-machine.html","View machine →"),
  ("cap","Press Capping Machine","For press-on caps and lids with controlled pressing force.",
   ["Adjustable pressing pressure","Stable, repeatable sealing"],"press-capping-machine.html","View machine →"),
  ("shield","Induction Foil Sealing Machine","Tamper-evident aluminum foil sealing under the cap.",
   ["Leak-proof, tamper-evident","Suitable for many container types"],"induction-sealing-machine.html","View machine →"),
  ("line","Filling &amp; Capping Monoblock","Filling and capping combined in one compact machine.",
   ["Space-saving layout","Synchronized operation"],"packaging-lines.html","See packaging lines →"),
  ("gear","Custom Capping Solutions","Special closures or containers engineered per project.",
   ["Special cap handling","Line integration"],"contact.html?product=capping&amp;machine=Custom%20Capping%20Solution#rfq","Discuss your project →")],
 [("Cap types","Screw caps · Press caps · Pump heads · Trigger sprayers · Foil seals"),
  ("Containers","Plastic / glass bottles and jars"),
  ("Speed","Matched to your filling line output"),
  ("Torque / pressure","Adjustable per closure specification"),
  ("Changeover","Tooling matched to your cap and bottle sizes")],
 ["Screw Capping","Press Capping","Pump Heads","Foil Sealing","Monoblock"], img="capping-machine.jpg",
 product="capping",
 components=["Capping heads with adjustable torque / pressing force",
             "Automatic cap sorting and feeding options",
             "Bottle clamping matched to container shape",
             "Change parts for your cap and bottle sizes"],
 sizes="Cap diameter, cap height and bottle neck finish are confirmed per project — send cap and bottle samples or drawings for exact tooling.",
 seo_title="Automatic Capping Machines | TAVENROX", img_alt="Automatic bottle capping machine",
 detail_cards=[("cap","Automatic Screw Capping Machine","Threaded caps with adjustable, consistent sealing torque.","automatic-screw-capping-machine"),
               ("cap","Pump Head Capping Machine","Pump dispensers, trigger sprayers and lotion pumps.","pump-head-capping-machine"),
               ("cap","Press Capping Machine","Press-on caps and lids with controlled pressing force.","press-capping-machine"),
               ("shield","Induction Sealing Machine","Tamper-evident foil sealing under the cap.","induction-sealing-machine")])

category("labeling-machines.html", "Labeling Machines", "Labeling Machines",
 "Round-bottle, flat-bottle and double-side automatic labeling machines with print-and-apply options.",
 "Precise, wrinkle-free labels at line speed — for round, flat, square and special-shaped containers.",
 [("label","Round Bottle Labeling Machine","Wrap-around labeling for round bottles and jars.",
   ["Accurate label placement","Wrinkle-free application"],"round-bottle-labeling-machine.html","View machine →"),
  ("label","Flat Bottle Labeling Machine","Front, back or double-side labeling for flat and square bottles.",
   ["Double-side in one pass","Adjustable for bottle sizes"],"flat-bottle-labeling-machine.html","View machine →"),
  ("label","Print &amp; Apply Labeling","Print variable data and apply in one step for cartons and products.",
   ["Date / batch / barcode printing","Line integration"],"contact.html?product=labeling&amp;machine=Print%20and%20Apply%20Labeling#rfq","Get a quote →")],
 [("Containers","Round · Flat · Square bottles and jars"),
  ("Label types","Self-adhesive labels; print-and-apply options"),
  ("Speed","Matched to your line output"),
  ("Accuracy","Placement tolerance confirmed per container")],
 ["Round Bottles","Flat Bottles","Double-Side","Print &amp; Apply"], img="labeling-machine.jpg",
 product="labeling",
 components=["Servo-driven label dispensing options",
             "Bottle spacing and orientation matched to container shape",
             "Label sensor and placement adjustment",
             "Print-and-apply module options for variable data"],
 sizes="Label width/height and bottle diameter or flat-side dimensions are confirmed per project — placement tolerance is agreed against your container.",
 seo_title="Automatic Labeling Machines | TAVENROX", img_alt="Automatic round bottle labeling machine",
 detail_cards=[("label","Round Bottle Labeling Machine","Wrap-around self-adhesive labels for round bottles and jars.","round-bottle-labeling-machine"),
               ("label","Flat Bottle Labeling Machine","Front labeling for flat and square bottles.","flat-bottle-labeling-machine"),
               ("label","Double Side Labeling Machine","Front and back labels applied in one pass.","double-side-labeling-machine"),
               ("label","Automatic Labeling Machine","Automatic labeling platform with coding integration options.","automatic-labeling-machine")])

category("packaging-lines.html", "Packaging Lines", "Complete Packaging Lines",
 "Turnkey automatic packaging lines: unscrambling, filling, capping, labeling, coding and packing for food, daily chemical, pharma and chemical industries.",
 "One layout, one responsibility: unscrambling → filling → capping → labeling → coding → packing, designed around your product and output.",
 [("fill","Food &amp; Beverage Line","Drinks, oil, sauces and condiments with hygienic product contact.",
   ["Hygienic filling &amp; sealing","Fast changeover"],"contact.html?product=packaging-lines&amp;machine=Food%20and%20Beverage%20Packaging%20Line#rfq","Get a quote →"),
  ("cap","Daily Chemical Line","Shampoo, detergent and cosmetics, including pump and trigger closures.",
   ["Viscous-liquid filling","Pump-head capping"],"contact.html?product=packaging-lines&amp;machine=Daily%20Chemical%20Packaging%20Line#rfq","Get a quote →"),
  ("shield","Pharma &amp; Healthcare Line","Oral liquids and supplements with precise, enclosed filling.",
   ["Precise dosing","Clean operation"],"contact.html?product=packaging-lines&amp;machine=Pharma%20Packaging%20Line#rfq","Get a quote →"),
  ("gear","Chemical &amp; Agrochemical Line","Pesticides, lubricants and coatings with resistant materials.",
   ["Corrosion-resistant options","Sealed filling"],"contact.html?product=packaging-lines&amp;machine=Chemical%20Packaging%20Line#rfq","Get a quote →"),
  ("line","Small-Batch Starter Line","Semi-automatic stations that grow with your production.",
   ["Lower initial investment","Upgrade path built in"],"contact.html?product=packaging-lines&amp;machine=Starter%20Packaging%20Line#rfq","Get a quote →"),
  ("line","Custom Automation","Special processes integrated into your existing production.",
   ["Process engineering","Existing-line integration"],"contact.html?product=packaging-lines&amp;machine=Custom%20Packaging%20Line#rfq","Discuss your project →")],
 [("Line composition","Unscrambler · Filling · Capping · Labeling · Coding · Packing (as required)"),
  ("Capacity","Designed to your bottles-per-hour target"),
  ("Layout","Matched to your workshop floor plan"),
  ("Support","Layout guidance, training and spare parts")],
 ["Turnkey Lines","Food &amp; Beverage","Daily Chemicals","Pharma","Chemicals"], img="automatic-line.jpg",
 product="packaging-lines",
 components=["Bottle unscrambling and conveying",
             "Filling, capping and labeling stations at matched speed",
             "Coding and packing options to complete the line",
             "Line layout designed to your workshop floor plan"],
 sizes="One bottle and cap format per tooling set as standard; multi-SKU lines use change parts — your bottle, cap and label sizes are confirmed during line design.",
 seo_title="Complete Packaging Lines | TAVENROX", img_alt="Complete automatic filling capping and labeling packaging line",
 detail_cards=[("line","Complete Liquid Filling Line","Unscrambling to packing as one complete liquid line.","complete-liquid-filling-line"),
               ("line","Automatic Bottle Filling and Capping Line","Filling and capping stations integrated at matched speed.","automatic-bottle-filling-capping-line"),
               ("line","Automatic Filling Capping and Labeling Line","Filling, capping and labeling in one line layout.","automatic-filling-capping-labeling-line"),
               ("gear","Customized Packaging Production Line","Special processes and multi-SKU lines engineered per project.","customized-packaging-production-line")])

# ---------------- About ----------------
about = page_hero("About", "About Tavenrox",
 "A packaging machinery manufacturer in Guangzhou, China — filling, capping, labeling and integrated packaging lines.") + f"""
<section><div class="wrap">
<div class="eyebrow">Company Introduction</div>
<h2 style="margin:14px 0 18px">Your Packaging Machinery Manufacturing Partner</h2>
<p class="lead">TAVENROX focuses on the development and manufacturing of industrial packaging
equipment, including liquid filling machines, capping machines, labeling machines and integrated
packaging lines.</p>
<p style="color:var(--muted);margin-top:16px">We work with manufacturers across different industries
to configure packaging equipment according to product characteristics, container requirements and
production targets. From equipment selection and project configuration to assembly, testing and
after-sales support, our goal is to provide practical packaging solutions that fit each customer's
production needs.</p>
<div style="margin-top:30px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-accent" href="factory-qc.html">Factory &amp; Quality Control</a>
<a class="btn btn-outline" href="products.html">See Our Machines</a>
<a class="btn btn-outline" href="service-support.html">Service &amp; Support</a></div>
</div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Capabilities</div>
<h2>Manufacturing and engineering under one roof</h2></div>
<div class="grid grid-3">
{card("gear","Manufacturing Capability","Machine assembly and commissioning at our Guangzhou factory, with customers from more than 80 countries having visited to see machines running.",
 ["Assembly and testing before shipment","Factory visits and live video inspection","Export packing documented with photos"],"factory-qc.html","Factory & QC →")}
{card("fill","Engineering Capability","Equipment selection, line layout and customization engineered around your material, bottle, closure and output requirements.",
 ["Filling principle matched to viscosity","Change parts for multi-SKU production","Line layout matched to your workshop"],"packaging-lines.html","Packaging lines →")}
{card("shield","Quality Management","Every machine is checked against its confirmed configuration before dispatch — configuration check, running test, adjust and re-check.",
 ["FAT testing before shipment","Results shared before dispatch","Packing and loading documentation"],"factory-qc.html#fat","How FAT works →")}
</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Product Portfolio</div>
<h2>Our Manufacturing Focus</h2></div>
<div class="grid grid-4">
{card("fill","Filling &amp; Dosing Equipment","Liquid, paste, powder and granule filling — semi-automatic to fully automatic.",[],"filling-machines.html","Filling machines →")}
{card("cap","Capping &amp; Sealing Equipment","Screw, press and pump-head capping plus induction foil sealing.",[],"capping-machines.html","Capping machines →")}
{card("label","Automatic Labeling Systems","Round, flat and double-side labeling with coding integration options.",[],"labeling-machines.html","Labeling machines →")}
{card("line","Integrated Packaging Lines","Unscrambling to packing designed as one line, one responsibility.",[],"packaging-lines.html","Packaging lines →")}
</div>
<div class="grid grid-2" style="margin-top:44px;align-items:start">
<div><div class="eyebrow">Our Approach</div>
<h2 style="margin:14px 0 18px">Selected around your product, not a catalogue</h2>
<p class="lead">We believe packaging equipment should be selected around the actual product and
production process. Each project starts with understanding the customer's material, bottle, closure
and output requirements before the final machine configuration is confirmed.</p></div>
<div><div class="eyebrow">Global Service</div>
<h2 style="margin:14px 0 18px">Support for overseas producers</h2>
<ul class="checks">
<li><b>Before ordering</b>Factory visits and live video inspection, with FAT video of your configuration.</li>
<li><b>Electrical configuration</b>Voltage and frequency confirmed per order for your country.</li>
<li><b>After delivery</b>Layout guidance, remote commissioning by video call, operator training and spare parts.</li>
</ul></div>
</div>
<p class="note" style="margin-top:28px">See <a class="more" href="case-studies.html">typical packaging machine applications and project configurations</a>,
how we run <a class="more" href="factory-qc.html">factory quality control and FAT testing</a>, and the
<a class="more" href="insights/fat-acceptance-checklist-packaging-line.html">FAT acceptance checklist</a> we work to before shipment.</p>
</div></section>
{cta_band()}"""
page("about.html", "About TAVENROX | Packaging Machinery Manufacturer",
     "About TAVENROX, a Guangzhou packaging machinery manufacturer: filling machines, capping machines, labeling machines and integrated packaging lines, configured per project.",
     about, extra_ld=[breadcrumb_ld([("Home", "index.html"), ("About Tavenrox", "about.html")])])

# ---------------- Contact / RFQ ----------------
contact = page_hero("Contact", "Request a Line Proposal & Quote",
 "Two quick steps: who you are and what you need first, production details second. We reply with a configuration and quotation.") + f"""
<section id="rfq"><div class="wrap"><div class="grid grid-2" style="align-items:start">
<div>
<div class="eyebrow">Contact</div>
<h2 style="margin:14px 0 18px">Talk to Tavenrox</h2>
<p class="lead">The fastest way to an accurate quote: send your product material, a photo of your
bottle/container, filling volume and target output.</p>
<div class="grid" style="gap:20px;margin-top:36px">
{card("fill","WhatsApp / Telephone",f'<a href="{WA}" target="_blank" rel="noopener"><b>{PHONE_DISPLAY}</b></a><br>Tap to chat — send bottle photos directly.',[],WA,"Chat now →")}
{card("label","Email",f'<a href="mailto:{EMAIL}"><b>{EMAIL}</b></a><br>Send drawings, bottle sample info or line requirements.',[],f"mailto:{EMAIL}","Write an email →")}
{card("gear","Factory Address",ADDRESS + f"<br>Working hours: {HOURS}<br>Factory visits and live video inspection welcome — book via the form.",[],"factory-qc.html","Factory &amp; QC →")}
</div></div>
<form class="form" id="rfq-form" method="post" enctype="multipart/form-data" action="{ZOHO_FORM_ACTION}" novalidate>
<h3 style="margin-bottom:18px">Quotation Request</h3>
<div class="step-indicator"><span id="step-ind-1" class="on">Step 1 · Your details</span><span id="step-ind-2">Step 2 · Production details</span></div>
<div class="hp" aria-hidden="true"><label>Company website<input id="company-website" tabindex="-1" autocomplete="off"></label></div>
<input type="hidden" id="rfq-source-page" name="{ZOHO_FIELD_NAMES['source_page']}" value="">
<input type="hidden" id="rfq-utm" name="{ZOHO_FIELD_NAMES['utm']}" value="">
<input type="hidden" name="zf_referrer_name" value="">
<input type="hidden" name="zf_redirect_url" value="https://tavenrox.com/thank-you.html?lead=zoho">
<input type="hidden" name="zc_gad" value="">
<div class="form-step active" id="rfq-step-1">
<div class="form-grid">
<div class="field"><label for="name">Name *</label>
<input id="name" name="{ZOHO_FIELD_NAMES['name']}" autocomplete="name" required placeholder="e.g. John Smith">
<span class="err">Please tell us your name.</span></div>
<div class="field"><label for="company">Company Name</label>
<input id="company" name="{ZOHO_FIELD_NAMES['company']}" autocomplete="organization" placeholder="e.g. ABC Beverages"></div>
<div class="field"><label for="work-email">Work Email *</label>
<input id="work-email" name="{ZOHO_FIELD_NAMES['work_email']}" type="email" autocomplete="email" required placeholder="you@company.com">
<span class="err">Please enter a valid work email.</span></div>
<div class="field"><label for="whatsapp">WhatsApp / Phone *</label>
<input id="whatsapp" name="{ZOHO_FIELD_NAMES['whatsapp']}" type="tel" autocomplete="tel" required placeholder="+1 555 000 1234">
<span class="err">Please add your WhatsApp / phone number so we can reply quickly.</span></div>
<div class="field"><label for="country">Country</label>
<input id="country" name="{ZOHO_FIELD_NAMES['country']}" autocomplete="country-name" placeholder="e.g. United States"></div>
<div class="field"><label for="category">Product Category</label>
<select id="category" name="{ZOHO_FIELD_NAMES['product_category']}">
<option value="">Select a category…</option>
<option>Filling machine</option><option>Capping machine</option>
<option>Labeling machine</option><option>Complete packaging line</option>
<option>Line accessories</option><option>Other / not sure yet</option>
</select></div>
<div class="field full"><label for="machine">Machine / Line of Interest</label>
<input id="machine" name="{ZOHO_FIELD_NAMES['machine_of_interest']}" placeholder="e.g. Automatic liquid filling machine"></div>
</div>
<div class="form-actions">
<button class="btn btn-quote" id="rfq-next" type="button">Continue — Production Details</button>
</div>
<p class="note">Step 2 asks about your product — only your Requirement and a bottle / product photo are required there. Everything else is optional.</p>
</div>
<div class="form-step" id="rfq-step-2">
<div class="form-grid">
<div class="field"><label for="material">Product / Liquid Type</label>
<input id="material" name="{ZOHO_FIELD_NAMES['product_liquid_type']}" placeholder="e.g. Shampoo, edible oil, sauce (water-like / paste / corrosive)"></div>
<div class="field"><label for="filling-volume">Filling Volume</label>
<input id="filling-volume" name="{ZOHO_FIELD_NAMES['filling_volume']}" placeholder="e.g. 500 ml per bottle"></div>
<div class="field"><label for="capacity">Target Output</label>
<input id="capacity" name="{ZOHO_FIELD_NAMES['target_output']}" placeholder="e.g. your target bottles per hour"></div>
<div class="field"><label for="bottle">Bottle Material / Size</label>
<input id="bottle" name="{ZOHO_FIELD_NAMES['bottle_material_size']}" placeholder="e.g. 500ml PET round bottle"></div>
<div class="field"><label for="capline">Cap Type</label>
<input id="capline" name="{ZOHO_FIELD_NAMES['cap_type']}" placeholder="e.g. Pump head, screw cap, trigger sprayer"></div>
<div class="field"><label for="timeline">Expected Purchase Time</label>
<input id="timeline" name="{ZOHO_FIELD_NAMES['expected_purchase_time']}" placeholder="e.g. New plant, production in 6 months"></div>
<div class="field full"><label for="message">Requirement *</label>
<textarea id="message" name="{ZOHO_FIELD_NAMES['additional_requirements']}" rows="4" required placeholder="Tell us your product, bottle size / material, filling volume and target output — e.g. 500ml PET shampoo bottles, 2,000 bottles/hour, pump cap. Include your voltage / frequency if known."></textarea>
<span class="err">Please describe your requirement — product, bottle and target output.</span></div>
<div class="field full"><label for="bottle-photo">Attach Bottle / Product Photo *</label>
<input id="bottle-photo" name="{ZOHO_FIELD_NAMES['bottle_photo']}" type="file" accept=".jpg,.jpeg,.png,.webp,.gif,.heic,image/*" required>
<p class="note" style="margin-top:6px">Attach a photo of your bottle or product — we will configure the line around it. JPG/PNG/WebP, max 20MB.</p>
<span class="err" id="bottle-photo-err">Please attach a photo of your bottle or product.</span></div>
</div>
<div class="form-actions">
<button class="btn btn-quote" id="submit-request" type="submit">Submit Request</button>
<button class="btn btn-outline" id="send-whatsapp" type="button">Send via WhatsApp</button>
<button class="btn btn-outline" id="send-email" type="button">Send via Email</button>
<button class="btn-link" id="rfq-back" type="button">← Back</button>
</div>
<p class="note" id="rfq-notice" hidden>Online submission is being configured — please send your
request via WhatsApp or email meanwhile, and we will reply the same way.</p>
<p class="note">Prefer WhatsApp or email? No photo upload needed here — just send the bottle photo in the chat.</p>
<p class="note">Your details are used only to prepare your quotation. See our
<a class="more" href="privacy.html">Privacy Policy</a>.</p>
</div>
</form>
</div></div></section>"""
page("contact.html", "Request a Packaging Machine Quote | TAVENROX",
     f"Contact Tavenrox packaging machinery: email {EMAIL}, WhatsApp {PHONE_DISPLAY}. Submit the two-step RFQ form with your material, bottle and target output for a line proposal and quotation.", contact)

# ---------------- Solutions hub + industry pages ----------------
SOLUTION_PAGES = json.loads((ROOT / "content" / "solutions.json").read_text(encoding="utf-8"))
EQUIPMENT_HREF = {
 "Automatic Liquid Filling Machine": "automatic-liquid-filling-machine.html",
 "Piston Filling Machine": "piston-filling-machine.html",
 "Paste Filling Machine": "paste-filling-machine.html",
 "Semi-Automatic Filling Machine": "semi-automatic-filling-machine.html",
 "Automatic Screw Capping Machine": "automatic-screw-capping-machine.html",
 "Pump Head Capping Machine": "pump-head-capping-machine.html",
 "Press Capping Machine": "press-capping-machine.html",
 "Induction Sealing Machine": "induction-sealing-machine.html",
 "Round Bottle Labeling Machine": "round-bottle-labeling-machine.html",
 "Flat Bottle Labeling Machine": "flat-bottle-labeling-machine.html",
 "Double Side Labeling Machine": "double-side-labeling-machine.html",
 "Automatic Labeling Machine": "automatic-labeling-machine.html",
 "Complete Liquid Filling Line": "complete-liquid-filling-line.html",
 "Automatic Bottle Filling and Capping Line": "automatic-bottle-filling-capping-line.html",
 "Automatic Filling Capping and Labeling Line": "automatic-filling-capping-labeling-line.html",
 "Customized Packaging Production Line": "customized-packaging-production-line.html",
}
solutions = page_hero("Solutions", "Solutions by Industry",
 "The same filling, capping and labeling platform, configured differently for each industry's material, hygiene and closure requirements.") + f"""
<section><div class="wrap"><div class="grid grid-2">
{card("fill","Food &amp; Beverage Filling Solutions","Drinks, edible oil, honey, sauces and condiments — hygienic filling, consistent sealing and fast flavor or bottle-size changeover.",
 ["Beverage, oil, honey &amp; sauce filling","Screw capping &amp; foil sealing options"],"food-beverage-filling-solutions.html","Food &amp; beverage solutions →", img="filling-machine.jpg", alt="Automatic liquid filling machine for food and beverage products")}
{card("cap","Cosmetic Filling Solutions","Shampoo, lotion, cream and detergent — viscous and foaming liquids with pump, trigger and flip-top closures.",
 ["Viscous filling for shampoo &amp; creams","Pump-head capping &amp; double-side labeling"],"cosmetic-filling-solutions.html","Cosmetic solutions →", img="capping-machine.jpg", alt="Automatic bottle capping machine for cosmetic and daily chemical products")}
{card("shield","Pharmaceutical Filling Solutions","Oral liquids, supplements and healthcare products — configuration and documentation requirements confirmed per project.",
 ["Small-volume dosing configurations","Closure options confirmed per project"],"pharmaceutical-filling-solutions.html","Pharmaceutical solutions →", img="labeling-machine.jpg", alt="Automatic labeling machine for pharmaceutical and healthcare bottles")}
{card("gear","Chemical Filling Solutions","Agrochemicals, lubricants, coatings and industrial liquids — contact materials selected and confirmed per product.",
 ["Material compatibility reviewed per product","Sealed filling &amp; foil sealing options"],"chemical-filling-solutions.html","Chemical solutions →", img="packaging-line.jpg", alt="Complete automatic filling and packaging line for chemical products")}
</div>
<p class="note" style="margin-top:28px">Not sure which configuration fits your product?
<a class="more" href="contact.html#rfq">Tell us your material and container</a> — we reply with a configuration and quotation.
See <a class="more" href="case-studies.html">typical packaging line configurations by application</a> or
<a class="more" href="about.html">about Tavenrox as your packaging machinery manufacturer</a>.</p>
</div></section>
{line_flow()}
{guides_section(["how-much-does-a-turnkey-beverage-bottling-line-cost","piston-vs-gravity-vs-pump-filling-machine","how-to-choose-a-capping-machine-by-cap-type"])}
{cta_band("Tell us your industry and product.")}"""
page("solutions.html", "Packaging Solutions by Industry | TAVENROX",
     "Packaging solutions by industry: food and beverage, cosmetic, pharmaceutical and chemical filling, capping and labeling equipment configured per project.",
     solutions, extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Solutions by Industry", "solutions.html")])])

def solution_page(d):
    needs = "".join(f"<li>{esc(x)}</li>" for x in d["needs"])
    mats = "".join(f"<li>{esc(x)}</li>" for x in d["materials"])
    scen = "".join(card("gear", esc(t), esc(x), [], "contact.html?machine=" + esc(d["rfq_machine"]).replace(" ", "%20") + "#rfq",
                        "Discuss this application →") for t, x in d["scenarios"])
    equip = "".join(card("line", esc(n), esc(note), [], EQUIPMENT_HREF.get(n, "products.html"),
                         "View equipment →") for n, note in d["equipment"])
    faq_html = "".join(f"<article><h3>{esc(q)}</h3><p>{esc(a)}</p></article>" for q, a in d["faq"])
    intro = "".join(f'<p class="lead">{esc(x)}</p>' for x in d["intro"][1:])
    steps = [("Review your product and container", "Material, viscosity, bottle, cap and label samples or drawings."),
             ("Confirm filling volume and target output", "The numbers that size the whole configuration."),
             ("Select suitable equipment", "Filling, capping and labeling matched to your product."),
             ("Plan the production line layout", "Stations, conveyors and workshop floor plan."),
             ("Test the configuration before shipment", "FAT running test with your container parameters.")]
    steps_html = "".join(f'<div class="step"><h3>{t}</h3><p>{x}</p></div>' for t, x in steps)
    body = f"""
<div class="page-hero"><div class="wrap">
<div class="crumb"><a href="index.html">Home</a> / <a href="solutions.html">Solutions</a> / {esc(d['name'])}</div>
<h1>{esc(d['name'])}</h1><p>{esc(d['intro'][0])}</p></div></div>
<section><div class="wrap">{intro}
<div class="grid grid-2" style="margin-top:40px;align-items:start">
<div><div class="eyebrow">Industry Requirements</div>
<h2 style="margin:14px 0 18px">What this industry demands</h2><ul class="checks">{needs}</ul></div>
<div><div class="eyebrow">Material Characteristics</div>
<h2 style="margin:14px 0 18px">Materials we configure for</h2><ul class="checks">{mats}</ul></div>
</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Applications</div>
<h2>Filling solutions for different products</h2></div>
<div class="grid grid-2">{scen}</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Recommended Equipment</div>
<h2>Equipment for this industry</h2>
<p>Final configuration is determined after reviewing your product sample, container specifications
and production requirements.</p></div>
<div class="grid grid-3">{equip}</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">How We Configure Your Production Line</div>
<h2>From product review to tested line</h2></div>
<div class="grid grid-4 steps">{steps_html}</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">FAQ</div><h2>Common questions</h2></div>
<div class="faq">{faq_html}</div>
<div style="margin-top:38px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?machine={esc(d['rfq_machine']).replace(' ', '%20')}#rfq">Request a Customized Solution</a>
<a class="btn btn-outline" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>
</div></div></section>
{guides_section(GUIDE_CLUSTERS.get(d["slug"], []))}
{cta_band("Send us your product details for a suitable equipment proposal.")}"""
    page(d["slug"] + ".html", d["title"], d["description"], body,
         extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Solutions", "solutions.html"), (d["name"], d["slug"] + ".html")]),
                   faq_ld(d["faq"])])

for _d in SOLUTION_PAGES:
    solution_page(_d)

# ---------------- Factory & QC ----------------
factory_qc = page_hero("Factory & QC", "Factory & Quality Control",
 "See how your machine is built and tested — factory visits, live video inspection and a documented FAT before shipment.") + f"""
<section><div class="wrap">
<img class="page-hero-img" src="assets/img/automatic-line-1024.webp" srcset="assets/img/automatic-line-640.webp 640w, assets/img/automatic-line-1024.webp 1024w" sizes="(max-width:1240px) 100vw, 1152px" alt="Tavenrox automatic packaging production line in the Guangzhou factory" width="1024" height="762" fetchpriority="high" decoding="async">
<div class="stats" style="border-radius:18px;margin-top:44px"><div class="wrap"><div class="grid grid-4">
<div class="stat"><b>80<em>+</em></b><span>Countries — customers visited our factory</span></div>
<div class="stat"><b>4</b><span>Core product lines, one supplier</span></div>
<div class="stat"><b>100<em>%</em></b><span>Tested before shipment</span></div>
<div class="stat"><b>Guangzhou</b><span>Factory — visits &amp; video inspection welcome</span></div>
</div></div></div></div></section>
<section class="soft"><div class="wrap"><div class="factory">
<div>
<div class="eyebrow">Evidence, Not Slogans</div>
<h2 style="margin:14px 0 18px">Verify us before you order</h2>
<p class="lead">Customers from more than 80 countries have visited our Guangzhou factory.
If you cannot travel, we bring the factory to you.</p>
<ul class="checks">
<li><b>Factory visit</b>{ADDRESS}. See machines running, inspect build quality and discuss your line face to face.</li>
<li><b>Live video inspection</b>Join a live call while your machine runs with container parameters like yours — ask questions in real time.</li>
<li><b>FAT before shipment</b>Your machine is tested against the agreed configuration before dispatch; results are shared with you before it leaves.</li>
<li><b>Packing &amp; shipping</b>Export packing and loading are documented with photos, so you can verify condition and completeness on arrival.</li>
</ul>
<div style="margin-top:32px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html#rfq">Book a Factory Visit</a>
<a class="btn btn-outline" href="{WA}" target="_blank" rel="noopener">Video Inspection on WhatsApp</a>
</div></div>
<img src="assets/img/packaging-line-1024.webp" srcset="assets/img/packaging-line-640.webp 640w, assets/img/packaging-line-1024.webp 1024w" sizes="(max-width:960px) 100vw, 560px" alt="Tavenrox complete filling capping and labeling packaging line" width="1024" height="746" loading="lazy" decoding="async">
</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Factory Overview</div>
<h2>From Manufacturing to Final Inspection</h2>
<p>Every packaging machine goes through a production and inspection process based on its confirmed
configuration. Our process covers mechanical assembly, electrical installation, machine commissioning
and pre-shipment testing. Before delivery, the machine is checked against the agreed project
requirements, including the applicable bottle, cap, material and operating conditions. Customers can
request factory visits, live video inspections and available FAT documentation before shipment.</p></div>
<div class="grid grid-3">
{card("gear","Production Workshop","Machines are assembled and commissioned at our Guangzhou factory — see the workshop in person or by live video call.",
 ["Equipment assembly area","Finished machine display","Factory visits welcome"],"contact.html#rfq","Book a visit →")}
{card("line","Assembly &amp; Commissioning","Mechanical assembly, electrical installation and machine commissioning are completed and checked before testing begins.",
 ["Mechanical assembly","Electrical installation","Machine commissioning"],"factory-qc.html#fat","See the FAT process →")}
{card("shield","Inspection &amp; Testing","Component, electrical and running checks are carried out against the confirmed configuration before packing.",
 ["Component inspection","Electrical inspection","Final inspection before packing"],"factory-qc.html#fat","What FAT covers →")}
</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Manufacturing Process</div>
<h2>How your machine is built</h2></div>
<div class="grid grid-4 steps">
<div class="step"><h3>Mechanical Processing</h3><p>Frame, conveyor and machine parts prepared for your configuration.</p></div>
<div class="step"><h3>Machine Assembly</h3><p>Filling, capping or labeling stations assembled with your tooling sizes.</p></div>
<div class="step"><h3>Electrical Installation</h3><p>Control cabinet, sensors and safety circuits wired and checked.</p></div>
<div class="step"><h3>Machine Commissioning</h3><p>Machine powered, adjusted and run before formal inspection.</p></div>
</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Quality Inspection</div>
<h2>Checked before it leaves</h2>
<p>Inspection items follow the configuration agreed in your quotation. A filling accuracy test is
available as a test item confirmed per project, run with your bottle and material parameters.</p></div>
<div class="grid grid-4 steps">
<div class="step"><h3>Component Inspection</h3><p>Key components and change parts verified against the order.</p></div>
<div class="step"><h3>Electrical Inspection</h3><p>Wiring, controls and safety functions checked under power.</p></div>
<div class="step"><h3>Machine Running Test</h3><p>Machine run with container parameters like yours; quality checked.</p></div>
<div class="step"><h3>Final Inspection</h3><p>Complete machine re-checked before cleaning and packing.</p></div>
</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Packaging &amp; Delivery</div>
<h2>Export packing, documented</h2></div>
<div class="grid grid-4 steps">
<div class="step"><h3>Machine Cleaning</h3><p>Product-contact parts cleaned after testing.</p></div>
<div class="step"><h3>Protective Packaging</h3><p>Moisture and impact protection for sea freight.</p></div>
<div class="step"><h3>Export Wooden Case</h3><p>Crated for export transport, confirmed in your quotation.</p></div>
<div class="step"><h3>Container Loading</h3><p>Loading documented with photos before dispatch.</p></div>
</div>
<div style="margin-top:38px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?request=fat-video#rfq">Request FAT Test Video</a>
<a class="btn btn-outline" href="products.html">Browse Machines</a>
</div></div></section>
<section id="fat"><div class="wrap">
<div class="section-head"><div class="eyebrow">Factory Acceptance Test</div>
<h2>What the FAT covers</h2>
<p>Before shipment, your machine or line is run and checked against the configuration agreed in
your quotation. Request the FAT video for the machine you are considering.</p></div>
<div class="grid grid-4 steps">
<div class="step"><h3>Configuration check</h3><p>Stations, tooling and options verified against your order specification.</p></div>
<div class="step"><h3>Running test</h3><p>Machine run with your bottle, cap and label parameters; filling, sealing and labeling quality checked.</p></div>
<div class="step"><h3>Adjust &amp; re-check</h3><p>Settings tuned and re-tested until the agreed performance is demonstrated.</p></div>
<div class="step"><h3>Pack &amp; document</h3><p>Export packing with photo documentation before loading.</p></div>
</div>
<div style="margin-top:38px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?request=fat-video#rfq">Request FAT Test Video</a>
<a class="btn btn-outline" href="products.html">Browse Machines</a>
</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Overseas Buyers Ask</div>
<h2>The three questions every overseas buyer asks</h2></div>
<div class="faq">
<article><h3>Can the machine run on our voltage and frequency?</h3>
<p>Electrical configuration is confirmed per order. Options include 110V / 220V / 380V / 480V at
50Hz or 60Hz — tell us your country and supply in the inquiry form and we configure accordingly.</p></article>
<article><h3>How do commissioning and spare parts work after delivery?</h3>
<p>We support layout guidance and remote commissioning by video call, with operator training
materials for your team. Wear parts and spare parts can be included with your order and reordered
afterwards — the recommended spares list is confirmed in your quotation.</p></article>
<article><h3>What are the lead time and sea-freight packing arrangements?</h3>
<p>Lead time depends on configuration and current production schedule, and is confirmed in your
quotation before you commit. Machines are export-packed for sea freight, with packing documented
by photos before loading.</p></article>
</div></div></section>
<section><div class="wrap" style="text-align:center">
<h2>After your machine ships</h2>
<p class="lead" style="margin:18px auto 30px">Installation and commissioning, operator training, warranty terms,
spare parts and export packing — see how we support your line after delivery.</p>
<a class="btn btn-outline" href="service-support.html">Service &amp; Support →</a>
</div></section>
{guides_section(["fat-acceptance-checklist-packaging-line","how-much-does-a-turnkey-beverage-bottling-line-cost","typical-shampoo-filling-line-configuration"])}
{cta_band("See your machine run before it ships.")}"""
page("factory-qc.html", "Packaging Machine Factory & Quality Control | TAVENROX",
     "Tavenrox packaging machine factory in Guangzhou: manufacturing process, quality inspection, FAT testing before shipment, factory visits and live video inspection.",
     factory_qc, extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Factory & Quality Control", "factory-qc.html")]),
                           faq_ld([("Can the machine run on our voltage and frequency?",
                                    "Electrical configuration is confirmed per order. Options include 110V / 220V / 380V / 480V at 50Hz or 60Hz — tell us your country and supply in the inquiry form and we configure accordingly."),
                                   ("How do commissioning and spare parts work after delivery?",
                                    "We support layout guidance and remote commissioning by video call, with operator training materials for your team. Wear parts and spare parts can be included with your order and reordered afterwards — the recommended spares list is confirmed in your quotation."),
                                   ("What are the lead time and sea-freight packing arrangements?",
                                    "Lead time depends on configuration and current production schedule, and is confirmed in your quotation before you commit. Machines are export-packed for sea freight, with packing documented by photos before loading.")])])

# ---------------- Applications & typical configurations (no invented cases) ----------------
CASE_SCENARIOS = [
 dict(industry="Food &amp; Beverage", title="Sauce Filling and Packaging Configuration",
      req="Sauces and other viscous food products may require controlled filling, anti-drip performance and suitable container handling.",
      material="Thick, variable-viscosity sauce; particles or oil separation possible depending on recipe.",
      container="Glass or plastic bottles and jars with screw caps; foil seal under cap if shelf life requires it.",
      method="Paste/piston filling with anti-drip nozzles; screw capping with adjustable torque; optional induction foil sealing; round-bottle wrap labeling.",
      equipment=[("Paste Filling Machine","paste-filling-machine.html"),("Automatic Screw Capping Machine","automatic-screw-capping-machine.html"),
                 ("Induction Sealing Machine","induction-sealing-machine.html"),("Round Bottle Labeling Machine","round-bottle-labeling-machine.html")],
      flow="Bottle feeding → paste filling → screw capping → foil sealing (if required) → labeling → coding &amp; packing",
      factors=["Sauce viscosity and particle content","Filling volume","Bottle material and dimensions","Cap type","Target production capacity"],
      provide="Product sample or viscosity description, bottle and cap samples or drawings, filling volume and target output.",
      cta="Request a Sauce Filling Solution", slug="paste-filling-machine", solution="food-beverage-filling-solutions.html"),
 dict(industry="Cosmetics &amp; Daily Chemicals", title="Shampoo Filling and Pump Capping Configuration",
      req="Shampoo and body wash are viscous and foaming, and pump closures must sit straight, seal cleanly and look right on shelf.",
      material="Viscous, foaming liquid; filling speed and nozzle design affect foam and drip.",
      container="Flat or round plastic bottles with pump dispensers or flip-top caps.",
      method="Viscous-liquid filling with anti-drip/anti-foam nozzle configuration; pump-head capping with orientation handling; double-side labeling for flat bottles.",
      equipment=[("Piston Filling Machine","piston-filling-machine.html"),("Pump Head Capping Machine","pump-head-capping-machine.html"),
                 ("Double Side Labeling Machine","double-side-labeling-machine.html"),("Automatic Filling Capping and Labeling Line","automatic-filling-capping-labeling-line.html")],
      flow="Bottle unscrambling → viscous filling → pump capping → double-side labeling → coding &amp; packing",
      factors=["Liquid viscosity and foaming behavior","Bottle shape (flat or round)","Pump type and dip-tube length","Label size and placement","Target production capacity"],
      provide="Product description, bottle and pump samples, label artwork size and target output.",
      cta="Request a Shampoo Filling Solution", slug="pump-head-capping-machine", solution="cosmetic-filling-solutions.html"),
 dict(industry="Pharma &amp; Healthcare", title="Small-Volume Liquid Filling Configuration",
      req="Small filling volumes of oral liquids, supplements or healthcare products where dosing repeatability and clean operation matter most. Configuration and documentation requirements are confirmed per project.",
      material="Water-like to moderately viscous liquid, often higher value per bottle; volume tolerance agreed per product.",
      container="Small plastic or glass bottles with screw caps; tamper-evident or child-resistant closure options confirmed per project after closure review.",
      method="Precision filling configuration matched to volume; enclosed filling options confirmed per project; torque-controlled capping; labeling with batch coding integration options.",
      equipment=[("Automatic Liquid Filling Machine","automatic-liquid-filling-machine.html"),("Automatic Screw Capping Machine","automatic-screw-capping-machine.html"),
                 ("Automatic Labeling Machine","automatic-labeling-machine.html"),("Customized Packaging Production Line","customized-packaging-production-line.html")],
      flow="Bottle feeding → precision filling → torque-controlled capping → labeling &amp; batch coding → packing",
      factors=["Filling volume and agreed tolerance","Product characteristics","Bottle and closure specification","Documentation requirements","Target production capacity"],
      provide="Product and volume details, bottle and closure samples, and any documentation requirements for review.",
      cta="Request a Small-Volume Filling Solution", slug="automatic-liquid-filling-machine", solution="pharmaceutical-filling-solutions.html"),
 dict(industry="Chemical &amp; Agrochemical", title="Chemical Liquid Filling Configuration",
      req="Agrochemical, lubricant, coating and industrial liquids can be aggressive to standard contact materials and seals, and must travel leak-proof.",
      material="Product chemistry decides contact materials and sealing; compatibility is reviewed and confirmed per product before quotation.",
      container="HDPE or other plastic bottles and jerricans with screw caps; induction foil sealing for leak-proof transport where compatible.",
      method="Filling configuration with contact materials selected after material compatibility review; sealed filling options; screw capping; foil sealing where container and liner are compatible.",
      equipment=[("Automatic Liquid Filling Machine","automatic-liquid-filling-machine.html"),("Automatic Screw Capping Machine","automatic-screw-capping-machine.html"),
                 ("Induction Sealing Machine","induction-sealing-machine.html"),("Customized Packaging Production Line","customized-packaging-production-line.html")],
      flow="Container feeding → filling (materials per compatibility review) → screw capping → foil sealing (if compatible) → labeling → packing",
      factors=["Product chemistry and corrosiveness","Container material and size","Cap and liner compatibility","Filling volume","Target production capacity"],
      provide="Product name/composition for compatibility review, container and cap samples, filling volume and target output.",
      cta="Request a Chemical Filling Solution", slug="customized-packaging-production-line", solution="chemical-filling-solutions.html"),
 dict(industry="Growing Producers", title="Scalable Semi-Automatic Packaging Configuration",
      req="Limited budget today, growing volume tomorrow — the first equipment must not become a dead end when production scales.",
      material="Any liquid or paste suited to the chosen filling principle; start with the core product and add SKUs later.",
      container="Bottles or jars loaded by the operator; change parts added as formats grow.",
      method="Semi-automatic filling first, with capping and labeling added as volume grows; stations later integrated into an automatic line with the same supplier.",
      equipment=[("Semi-Automatic Filling Machine","semi-automatic-filling-machine.html"),("Press Capping Machine","press-capping-machine.html"),
                 ("Round Bottle Labeling Machine","round-bottle-labeling-machine.html"),("Automatic Bottle Filling and Capping Line","automatic-bottle-filling-capping-line.html")],
      flow="Operator loading → semi-automatic filling → capping → labeling → packing (stations added as volume grows)",
      factors=["Current and planned production volume","Product viscosity","Bottle and cap formats","Workshop space","Upgrade timeline"],
      provide="Product, bottle and cap details, current daily volume and your growth target.",
      cta="Request a Scalable Packaging Solution", slug="semi-automatic-filling-machine", solution="solutions.html"),
]

def case_section(c, soft=False):
    equip = "".join(f'<li><a class="more" href="{h}">{n} →</a></li>' for n, h in c["equipment"])
    factors = "".join(f"<li>{f}</li>" for f in c["factors"])
    return f"""
<section{' class="soft"' if soft else ''}><div class="wrap">
<div class="eyebrow">{c['industry']}</div>
<h2 style="margin:14px 0 18px">{c['title']}</h2>
<div class="grid grid-2" style="align-items:start">
<div>
<h3>Application Requirements</h3><p style="color:var(--muted)">{c['req']}</p>
<h3 style="margin-top:22px">Material &amp; Container</h3>
<p style="color:var(--muted)"><b>Material:</b> {c['material']}<br><b>Container:</b> {c['container']}</p>
<h3 style="margin-top:22px">Filling, Capping &amp; Labeling Method</h3>
<p style="color:var(--muted)">{c['method']}</p>
<h3 style="margin-top:22px">Production Line Flow</h3>
<p style="color:var(--muted)">{c['flow']}</p>
</div>
<div>
<h3>Recommended Equipment Configuration</h3><ul>{equip}</ul>
<h3 style="margin-top:22px">Key Configuration Factors</h3><ul>{factors}</ul>
<h3 style="margin-top:22px">What to Send Us</h3>
<p style="color:var(--muted)">{c['provide']} The final equipment configuration is determined after
reviewing the product sample, container specifications and production requirements.</p>
<div style="margin-top:26px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?product={c['slug']}#rfq">{c['cta']}</a>
<a class="btn btn-outline" href="{c['solution']}">Industry solution</a>
</div></div>
</div></div></section>"""

cases = page_hero("Applications", "Packaging Machine Applications & Project Configurations",
 "Typical equipment configurations for common packaging applications — how filling, capping and labeling are combined for each product type.") + f"""
<section><div class="wrap">
<p class="note">The scenarios below describe typical configurations for each industry — they are
application configurations, not named customer cases. Customer names and production results are
shared only with the customer's permission; ask us for references relevant to your product during
your inquiry.</p>
</div></section>""" + "".join(case_section(c, soft=(i % 2 == 1)) for i, c in enumerate(CASE_SCENARIOS)) + guides_section(["typical-shampoo-filling-line-configuration","how-much-does-a-turnkey-beverage-bottling-line-cost","fat-acceptance-checklist-packaging-line"], heading="Related configuration guides") + cta_band("Your product could be the next configuration.")
page("case-studies.html", "Packaging Machine Applications | TAVENROX",
     "Packaging machine applications and typical project configurations: sauce filling, shampoo pump capping, small-volume liquid filling, chemical filling and scalable semi-automatic lines.",
     cases, extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Applications & Configurations", "case-studies.html")])])


# ---------------- Service & Support ----------------
SERVICE_FAQ = [
 ("How is the machine installed and commissioned overseas?",
  "Installation and commissioning options are confirmed per project: remote commissioning by video call with our engineers guiding your team step by step, or on-site support where agreed in the contract. Before shipment we agree the layout, utilities and bottle/material parameters so commissioning starts from a tested configuration."),
 ("What warranty do Tavenrox machines carry?",
  "Warranty terms are confirmed in your contract and quotation for your specific machine configuration. Tell us your product and production plan in the inquiry and we will state the applicable warranty terms in writing before you order — no vague promises."),
 ("How do spare and wear parts work after delivery?",
  "A recommended spare and wear parts list is provided with your machine and confirmed in your quotation; commonly replaced wear parts can be included in the original shipment and reordered afterwards. Send us your machine details and we confirm availability and supply arrangements per order."),
 ("How is the machine packed and delivered?",
  "Machines are cleaned, protected and packed in export wooden cases for sea freight, with packing documented by photos before container loading. Delivery schedule is confirmed in your quotation against your configuration and current production plan."),
]
service = page_hero("Service & Support", "Service & Support",
 "Installation, training, warranty, spare parts and export delivery — how Tavenrox supports your packaging line after it leaves our Guangzhou factory.") + f"""
<section><div class="wrap">
<div class="eyebrow">After Delivery</div>
<h2 style="margin:14px 0 18px">Support that continues after the machine ships</h2>
<p class="lead">Buying packaging machinery across borders means trusting a supplier you may never
meet in person. This page states plainly how installation, training, warranty, spare parts and
delivery work — every item confirmed in your quotation and contract before you commit.</p>
<p style="color:var(--muted);margin-top:16px">We reply within 12-24 hours. Email
<a class="more" href="mailto:{EMAIL}">{EMAIL}</a> or WhatsApp {PHONE_DISPLAY} with your product
and bottle details — send a bottle photo and we will outline a free line layout for your project.</p>
</div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Installation &amp; Commissioning</div>
<h2>Getting your line running</h2></div>
<div class="grid grid-3">
{card("gear","Remote Commissioning","Our engineers guide your team by video call through installation, parameter setting and first production runs.",["Step-by-step video guidance","Parameter setting for your bottle and material","Troubleshooting during start-up"],"contact.html#rfq","Ask about commissioning →")}
{card("line","On-Site Support Options","Where a project requires it, on-site installation and commissioning support can be arranged and is confirmed per project in the contract.",["Scope agreed before ordering","Layout and utilities checked in advance","Start-up with your own containers"],"contact.html#rfq","Discuss your project →")}
{card("fill","Operator Training","Your operators learn daily operation, changeover between bottle formats, cleaning routines and basic maintenance.",["Operation and changeover training","Cleaning and maintenance routines","Training materials for your team"],"contact.html#rfq","Ask about training →")}
</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Warranty &amp; Spare Parts</div>
<h2>Covered, in writing</h2></div>
<div class="grid grid-3">
{card("shield","Warranty Terms","Warranty terms for your machine configuration are stated in your quotation and contract — confirmed in writing before you order.",["Terms confirmed per configuration","Agreed before payment","No vague promises"],"contact.html#rfq","Request a quotation →")}
{card("gear","Spare &amp; Wear Parts","A recommended spare and wear parts list is provided with your machine. Wear parts can ship with the machine and be reordered afterwards.",["Spares list provided with machine","Wear parts included on request","Reorder supply confirmed per order"],"contact.html#rfq","Ask about spares →")}
{card("label","Remote Troubleshooting","If production stops, send photos or video of the issue — our engineers diagnose remotely and guide your team through the fix.",["Photo/video based diagnosis","Engineer guidance by video call","Reply within 12-24 hours"],WA,"Chat on WhatsApp →")}
</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Delivery &amp; Export Packing</div>
<h2>From FAT test to container loading</h2></div>
<div class="grid grid-3">
{card("shield","FAT Before Shipment","Every machine is tested before dispatch against its confirmed configuration — join a live video inspection or request the FAT test video.",["Configuration check and running test","Adjust and re-check before packing","Results shared before dispatch"],"factory-qc.html#fat","How FAT works →")}
{card("line","Export Wooden-Case Packing","Machines are cleaned, protected against moisture and movement, and packed in export wooden cases for sea freight.",["Protective wrapping and fixing","Export wooden case","Packing documented with photos"],"factory-qc.html","Factory & QC →")}
{card("cap","Delivery Schedule","Your delivery schedule is confirmed in the quotation against your configuration and our production plan, before you commit.",["Schedule stated in quotation","Container loading documented","One supplier, one responsibility"],"contact.html#rfq","Request a quotation →")}
</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">FAQ</div>
<h2>Service &amp; support — common questions</h2></div>
<div class="faq">{"".join(f"<article><h3>{q}</h3><p>{a}</p></article>" for q, a in SERVICE_FAQ)}</div>
</div></section>
{guides_section(["fat-acceptance-checklist-packaging-line","semi-automatic-vs-automatic-filling-line-roi","how-much-does-a-turnkey-beverage-bottling-line-cost"])}
{cta_band("Tell us your product. We configure — and support — the line.")}
"""
page("service-support.html", "Packaging Machine Service & Support | TAVENROX",
     "Tavenrox packaging machine service and support: installation and commissioning options, operator training, warranty terms confirmed in contract, spare parts supply, FAT testing and export wooden-case packing. Reply within 12-24 hours.",
     service, extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Service & Support", "service-support.html")]),
                        faq_ld(SERVICE_FAQ)])

# ---------------- Privacy / Terms / Thank You ----------------
privacy = page_hero("Privacy Policy", "Privacy Policy",
 "How Tavenrox handles the information you send us through this website.") + f"""
<section><div class="wrap"><div class="prose">
<p>Last updated: 2026. This policy covers the Tavenrox website (tavenrox.com) and inquiries sent
through it.</p>
<h2>What we collect</h2>
<p>This website has no user accounts. When you submit the quotation form, your details are
sent to and stored in our Zoho Forms account so we can reply to your inquiry; a notification is
emailed to our sales team. This includes any bottle or product photo you upload with the form,
which is stored in Zoho Forms together with your inquiry and used only to configure and quote
your machine or line. If you choose WhatsApp or email instead, your details are placed into
a message in your own app. We receive only what you choose to send us: typically your
name/company, work email or WhatsApp number, product category and production details.</p>
<h2>How we use it</h2>
<ul><li>To reply to your inquiry with a machine configuration and quotation.</li>
<li>To communicate about your order, delivery, commissioning and spare parts.</li>
<li>We do not sell your contact details to third parties.</li></ul>
<h2>Analytics</h2>
<p>If website analytics are enabled, they collect anonymous usage statistics (pages visited,
approximate region, device type) to help us improve the site. Inquiry contents are never sent to
analytics tools.</p>
<h2>Your choices</h2>
<p>You may ask us at any time to correct or delete the contact details you have sent us.
Write to <a class="more" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>Contact</h2>
<p>Tavenrox Packaging Machinery<br>{ADDRESS}<br>
Email: <a class="more" href="mailto:{EMAIL}">{EMAIL}</a> · WhatsApp: {PHONE_DISPLAY}<br>
Working hours: {HOURS}</p>
<p>See also our <a class="more" href="terms.html">Terms of Use</a> for quotations and orders.</p>
</div></div></section>"""
page("privacy.html", "Privacy Policy | TAVENROX",
     "Tavenrox privacy policy: quotation form submissions are stored in our Zoho Forms account so we can reply to your inquiry.", privacy)

terms = page_hero("Terms of Use", "Terms of Use",
 "The terms that apply to using the Tavenrox website and requesting a quotation.") + f"""
<section><div class="wrap"><div class="prose">
<p>Last updated: 2026.</p>
<h2>Website content</h2>
<p>Product descriptions, images and configuration examples on this website are for general
information. Machines are configured per project: final specifications, capacity, materials,
lead time and price are confirmed in a written quotation for your product, container and output —
website content does not form part of a contract.</p>
<h2>Quotations &amp; orders</h2>
<ul><li>A quotation is valid for the period stated in it.</li>
<li>An order is confirmed only when both parties agree the specification and commercial terms in writing.</li>
<li>Electrical configuration (voltage/frequency), tooling sizes and options must be confirmed before production.</li></ul>
<h2>Testing &amp; acceptance</h2>
<p>Machines are tested before shipment against the agreed configuration (FAT). Any acceptance
criteria beyond the standard test must be agreed in writing before production. See how
<a class="more" href="factory-qc.html#fat">factory acceptance testing and quality control</a> work,
and our <a class="more" href="privacy.html">Privacy Policy</a> for inquiry data.</p>
<h2>Intellectual property</h2>
<p>Website text, images and the Tavenrox name and logo belong to Tavenrox and may not be reused
for competing commercial purposes without permission.</p>
<h2>Contact</h2>
<p>Tavenrox Packaging Machinery<br>{ADDRESS}<br>
Email: <a class="more" href="mailto:{EMAIL}">{EMAIL}</a> · WhatsApp: {PHONE_DISPLAY}</p>
</div></div></section>"""
page("terms.html", "Terms of Use | TAVENROX",
     "Tavenrox terms of use: machines are configured per project and final specifications are confirmed in a written quotation.", terms)

thank_you = f"""
<section><div class="wrap" style="text-align:center;max-width:760px">
<div class="eyebrow">Inquiry Sent</div>
<h1 style="margin:16px 0 20px">Thank you — we have your details.</h1>
<p class="lead" style="margin:0 auto">Your inquiry opened in WhatsApp or your email app.
Press send there if you have not already, and we will reply with a configuration and quotation
during working hours ({HOURS}).</p>
<p style="color:var(--muted);margin-top:18px">Sending a photo of your bottle and cap on WhatsApp
helps us quote accurately the first time.</p>
<div class="hero-actions" style="justify-content:center;margin-top:36px">
<a class="btn btn-quote" href="products.html">Browse Machines</a>
<a class="btn btn-outline" href="factory-qc.html">Factory &amp; QC</a>
</div></div></section>"""
page("thank-you.html", "Thank You",
     "Thank you for your inquiry to Tavenrox packaging machinery. We reply with a configuration and quotation during working hours.",
     thank_you, noindex=True)



# ---------------- Product detail pages (data-driven, content/*.json) ----------------
POWER = "Voltage / frequency confirmed per order (options include 110V / 220V / 380V / 480V, 50Hz or 60Hz)"
DETAIL_CATS = {
 "filling": dict(label="Filling Machines", href="filling-machines.html", img="filling-machine.jpg", icon="fill",
   params=[("Filling Range", "Configured to your filling volume — confirmed per project"),
           ("Filling Speed", "Matched to your target output"),
           ("Filling Accuracy", "Tolerance confirmed per product and filling volume in quotation"),
           ("Number of Filling Heads", "Configured per output and container"),
           ("Applicable Bottle Size", "Confirmed against your bottle sample or drawing"),
           ("Power Supply", POWER),
           ("Machine Dimensions", "Confirmed with the final configuration"),
           ("Machine Weight", "Confirmed with the final configuration")]),
 "capping": dict(label="Capping Machines", href="capping-machines.html", img="capping-machine.jpg", icon="cap",
   params=[("Applicable Cap Types", "Confirmed against your cap sample or drawing"),
           ("Applicable Bottles", "Confirmed against your bottle sample or drawing"),
           ("Capping Heads", "Configured per output and closure"),
           ("Capping Speed", "Matched to your filling line output"),
           ("Torque Adjustment", "Adjustable per closure specification"),
           ("Cap Feeding", "Automatic cap sorting and feeding options"),
           ("Changeover", "Change parts matched to your cap and bottle sizes"),
           ("Power Supply", POWER)]),
 "labeling": dict(label="Labeling Machines", href="labeling-machines.html", img="labeling-machine.jpg", icon="label",
   params=[("Applicable Bottle Types", "Confirmed against your bottle sample or drawing"),
           ("Label Type", "Self-adhesive labels; print-and-apply options"),
           ("Label Width / Height Range", "Confirmed per project against your label sample"),
           ("Labeling Speed", "Matched to your line output"),
           ("Labeling Accuracy", "Placement tolerance confirmed per container and label"),
           ("Sensor Configuration", "Label and bottle sensors matched to container and label"),
           ("Power Supply", POWER)]),
 "lines": dict(label="Packaging Lines", href="packaging-lines.html", img="packaging-line.jpg", icon="line",
   params=[("Line Composition", "Stations selected per your process — unscrambling, filling, capping, labeling, coding, packing"),
           ("Applicable Products", "Liquid and viscous products; material reviewed per project"),
           ("Container Range", "Confirmed against your bottle, cap and label samples"),
           ("Output Configuration", "Designed around your target output"),
           ("Layout", "Matched to your workshop floor plan"),
           ("Power Supply", POWER)]),
}
PARAM_OVERRIDES = {
 "semi-automatic-filling-machine": {"Number of Filling Heads": "Single-head configuration options; multi-head on request",
                                   "Filling Speed": "Operator-paced; matched to your batch size"},
 "induction-sealing-machine": {"Capping Heads": "Sealing head configured per cap size",
                               "Torque Adjustment": "Sealing settings confirmed per foil liner and container",
                               "Cap Feeding": "Not applicable — foil liner is inside the cap"},
 "press-capping-machine": {"Torque Adjustment": "Pressing force adjustable per closure specification"},
 "pump-head-capping-machine": {"Cap Feeding": "Pump feeding and orientation options per pump type"},
 "complete-liquid-filling-line": {"Line Composition": "Bottle unscrambling, filling, capping, labeling, coding and packing as required"},
}
DETAIL_SOLUTION = {
 "automatic-liquid-filling-machine": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "piston-filling-machine": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "paste-filling-machine": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "semi-automatic-filling-machine": ("solutions.html", "Solutions by Industry"),
 "automatic-screw-capping-machine": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "pump-head-capping-machine": ("cosmetic-filling-solutions.html", "Cosmetic Filling Solutions"),
 "press-capping-machine": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "induction-sealing-machine": ("chemical-filling-solutions.html", "Chemical Filling Solutions"),
 "round-bottle-labeling-machine": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "flat-bottle-labeling-machine": ("cosmetic-filling-solutions.html", "Cosmetic Filling Solutions"),
 "double-side-labeling-machine": ("cosmetic-filling-solutions.html", "Cosmetic Filling Solutions"),
 "automatic-labeling-machine": ("pharmaceutical-filling-solutions.html", "Pharmaceutical Filling Solutions"),
 "complete-liquid-filling-line": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "automatic-bottle-filling-capping-line": ("cosmetic-filling-solutions.html", "Cosmetic Filling Solutions"),
 "automatic-filling-capping-labeling-line": ("food-beverage-filling-solutions.html", "Food & Beverage Filling Solutions"),
 "customized-packaging-production-line": ("chemical-filling-solutions.html", "Chemical Filling Solutions"),
}
DETAIL_DATA = []
for _cat in ("filling", "capping", "labeling", "lines"):
    for _d in json.loads((ROOT / "content" / (_cat + ".json")).read_text(encoding="utf-8")):
        _d["_cat"] = _cat
        DETAIL_DATA.append(_d)

def detail_page(d):
    cat = DETAIL_CATS[d["_cat"]]
    stem = cat["img"].rsplit(".", 1)[0]
    overrides = PARAM_OVERRIDES.get(d["slug"], {})
    params = [(k, overrides.get(k, v)) for k, v in cat["params"]]
    feats = "".join(f"<li>{esc(x)}</li>" for x in d["features"])
    intro = "".join(f'<p class="lead" style="margin-top:16px">{esc(x)}</p>' for x in d["intro"][1:])
    steps = ""
    for x in d["how_it_works"]:
        lead, _, rest = x.partition(" — ")
        steps += f'<div class="step"><h3>{esc(lead)}</h3><p>{esc(rest or x)}</p></div>'
    def list_card(icon, title, items):
        return card(icon, title, "", [esc(i) for i in items], "contact.html?product=" + d["slug"] + "#rfq", "Ask about options →")
    apps = "".join(f'<span class="tag">{esc(a)}</span>' for a in d["applications"])
    faq_html = "".join(f"<article><h3>{esc(q)}</h3><p>{esc(a)}</p></article>" for q, a in d["faq"])
    sol_href, sol_label = DETAIL_SOLUTION[d["slug"]]
    related = "".join(card(cat["icon"], esc(r["name"]), esc(r["features"][0]), [], r["slug"] + ".html", "View machine →")
                      for r in DETAIL_DATA if r["_cat"] == d["_cat"] and r["slug"] != d["slug"])
    body = f"""
<div class="page-hero"><div class="wrap">
<div class="crumb"><a href="index.html">Home</a> / <a href="products.html">Products</a> /
<a href="{cat['href']}">{cat['label']}</a> / {esc(d['name'])}</div>
<h1>{esc(d['name'])}</h1><p>{esc(d['intro'][0])}</p></div></div>
<div class="wrap"><img class="page-hero-img" src="assets/img/{stem}-1024.webp"
srcset="assets/img/{stem}-640.webp 640w, assets/img/{stem}-1024.webp 1024w"
sizes="(max-width:1240px) 100vw, 1152px" alt="{esc(d['alt'])}" width="1024" height="768"
fetchpriority="high" decoding="async"></div>
<section><div class="wrap"><div class="grid grid-2" style="align-items:start">
<div><div class="eyebrow">Overview</div>
<h2 style="margin:14px 0 6px">{esc(d['name'])} configured around your product</h2>{intro}
<div style="margin-top:30px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-quote" href="contact.html?product={d['slug']}#rfq">Get a Quote</a>
<a class="btn btn-outline" href="{WA}?text=Hello%20Tavenrox%2C%20I%20am%20interested%20in%20{esc(d['name']).replace(' ', '%20')}." target="_blank" rel="noopener">Ask on WhatsApp</a>
</div></div>
<div><div class="eyebrow">Key Features</div>
<h2 style="margin:14px 0 18px">Why producers choose this configuration</h2>
<ul class="checks">{feats}</ul></div>
</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">How It Works</div>
<h2>Working principle, step by step</h2></div>
<div class="grid grid-4 steps">{steps}</div></div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">Technical Parameters</div>
<h2>Parameter fields, confirmed per project</h2>
<p>Every machine is configured around your product characteristics, bottle specifications and
production capacity. The fields below are confirmed in your quotation after sample review — send
your material, container and target output for the full parameter table of your configuration.</p></div>
{spec_table(params)}
<p class="note">Want the parameter table for your configuration?
<a class="more" href="contact.html?product={d['slug']}&amp;request=spec-sheet#rfq">Request the spec sheet (PDF)</a>
or <a class="more" href="contact.html?product={d['slug']}&amp;request=fat-video#rfq">request a FAT test video</a>.</p>
<div style="margin-top:26px;display:flex;gap:16px;flex-wrap:wrap">
<a class="btn btn-outline" href="assets/tavenrox-brochure.pdf" download>Download PDF Brochure</a>
</div>
</div></section>
<section class="soft"><div class="wrap">
<div class="grid grid-3">
{list_card(cat["icon"], "Applicable Materials", d["materials"])}
{list_card("gear", "Applicable Containers", d["containers"])}
{list_card("shield", "Customization Options", d["customization"])}
</div>
<div style="margin-top:40px"><div class="eyebrow">Applications</div>
<h2 style="margin:14px 0 18px">Where this machine is used</h2>
<div class="tags">{apps}</div>
<p class="note">Planning a complete line for your industry? See
<a class="more" href="{sol_href}">{sol_label} →</a> or browse
<a class="more" href="packaging-lines.html">complete packaging lines</a>.</p></div>
</div></section>
<section><div class="wrap">
<div class="section-head"><div class="eyebrow">FAQ</div>
<h2>{esc(d['name'])} — common questions</h2></div>
<div class="faq">{faq_html}</div></div></section>
<section class="soft"><div class="wrap">
<div class="section-head"><div class="eyebrow">Related Machines</div>
<h2>More {cat['label'].lower()}</h2></div>
<div class="grid grid-3">{related}</div>
<p class="note" style="margin-top:26px">Back to <a class="more" href="{cat['href']}">{cat['label']}</a>
· <a class="more" href="factory-qc.html">Factory &amp; QC</a>
· <a class="more" href="contact.html?product={d['slug']}#rfq">Request a quote</a></p>
</div></section>
{guides_section(GUIDE_CLUSTERS.get(d["_cat"], []))}
{cta_band("Tell us your product. We configure the " + d["name"].lower() + ".")}"""
    page(d["slug"] + ".html", d["title"], d["description"], body,
         extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Products", "products.html"),
                                  (cat["label"], cat["href"]), (d["name"], d["slug"] + ".html")]),
                   faq_ld(d["faq"])])

for _d in DETAIL_DATA:
    detail_page(_d)

# ---------------- Insights hub + article pages ----------------
def insights_hub():
    featured = next(a for a in INSIGHT_ARTICLES if a.get("featured"))
    rest = [a for a in INSIGHT_ARTICLES if a is not featured]
    mins = read_minutes(featured)
    search = esc((featured["title"] + " " + featured["summary"] + " " + featured["keywords"] + " " + featured["cat_label"]).lower())
    pills = "".join(
        f'<button type="button" class="ins-pill{" active" if slug == "all" else ""}" data-filter="{slug}">{label}</button>'
        for slug, label in INSIGHT_CATS)
    cards = "".join(insight_card(a) for a in rest)
    body = f"""
<div class="ins-hero"><div class="wrap">
<div class="crumb"><a href="index.html">Home</a> / Insights</div>
<h1>Insights &amp; Technical Resources</h1>
<p>Practical buying guides, cost breakdowns, and engineering tips for liquid filling, capping, and turnkey packaging lines.</p>
<div class="ins-search"><label class="sr-only" for="ins-search-input">Search guides</label>
<input id="ins-search-input" type="search" placeholder="Search guides, e.g., piston filler, FAT checklist..." autocomplete="off"></div>
</div></div>
<section><div class="wrap">
<article class="ins-featured" data-cat="{featured['cat']}" data-search="{search}">
<a class="ins-featured-img" href="insights/{featured['slug']}.html" aria-label="{esc(featured['title'])}">
<img src="assets/img/{featured['img']}-1024.webp" srcset="assets/img/{featured['img']}-640.webp 640w, assets/img/{featured['img']}-1024.webp 1024w"
sizes="(max-width:960px) 100vw, 640px" alt="{esc(featured['alt'])}" width="1024" height="576" fetchpriority="high" decoding="async"></a>
<div class="ins-featured-body">
<div class="ins-cat">FEATURED GUIDE</div>
<h2>{esc(featured['title'])}</h2>
<p>{esc(featured['summary'])}</p>
<div class="ins-meta">Updated 2026 · {mins} min read</div>
<a class="btn btn-quote" href="insights/{featured['slug']}.html">Read Full Guide</a>
</div></article>
<div class="ins-pills" role="group" aria-label="Filter articles by category">{pills}</div>
<div class="ins-grid" id="ins-grid">{cards}</div>
<p class="ins-empty" id="ins-empty" hidden>No guides match your search yet. Try a different keyword,
or <a class="more" href="contact.html#rfq">ask our engineers directly</a>.</p>
</div></section>
{lead_magnet_banner()}
{cta_band("Tell us your product. We configure the line.")}"""
    page("insights/index.html",
         "Packaging Machinery Insights & Technical Guides | TAVENROX",
         "Practical buying guides, cost breakdowns and engineering tips for liquid filling, capping, labeling and turnkey packaging lines — from the TAVENROX Engineering Team.",
         body, extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Insights", "insights/")])])

def insight_article(a):
    mins = read_minutes(a)
    toc_items = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', a["body"])
    toc = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc_items)
    takeaways = "".join(f"<li>{esc(t)}</li>" for t in a["takeaways"])
    faq_html = "".join(
        f'<details class="ins-faq-item"><summary>{esc(q)}</summary><p>{esc(x)}</p></details>'
        for q, x in a["faq"])
    canonical = f"https://tavenrox.com/insights/{a['slug']}.html"
    article_ld = {"@context": "https://schema.org", "@type": "Article",
                  "headline": a["title"], "description": a["desc"],
                  "author": {"@type": "Organization", "name": "TAVENROX Engineering Team", "url": "https://tavenrox.com/about.html"},
                  "publisher": {"@type": "Organization", "name": BRAND, "url": "https://tavenrox.com/",
                            "logo": {"@type": "ImageObject", "url": "https://tavenrox.com/assets/img/logo.png"}},
                  "datePublished": a.get("published", "2026-12-30"), "dateModified": a.get("modified", "2026-12-31"),
                  "inLanguage": "en", "articleSection": a["cat_label"],
                  "mainEntityOfPage": canonical,
                  "image": f"https://tavenrox.com/assets/img/{a['img']}-1024.webp"}
    body = f"""
<div class="page-hero ins-article-hero"><div class="wrap">
<div class="crumb"><a href="index.html">Home</a> / <a href="insights/">Insights</a> /
<a href="insights/?cat={a['cat']}">{esc(a['cat_label'])}</a> / {esc(a['title'])}</div>
<div class="ins-cat ins-cat-light">{esc(a['cat_label'].upper())}</div>
<h1>{esc(a['title'])}</h1>
<p class="ins-byline">By TAVENROX Engineering Team · Updated {a.get("date_label", "December 2026")} · {mins} min read</p>
</div></div>
<section><div class="wrap"><div class="ins-layout">
<article class="ins-main">
<figure class="ins-article-cover"><img src="assets/img/{a['img']}-1024.webp" srcset="assets/img/{a['img']}-640.webp 640w, assets/img/{a['img']}-1024.webp 1024w" sizes="(max-width:960px) 100vw, 780px" alt="{esc(a['alt'])}" width="1024" height="576" fetchpriority="high" decoding="async"></figure>
<div class="ins-takeaways"><h2>Quick Takeaways</h2><ul>{takeaways}</ul></div>
<div class="ins-body">{a['body']}</div>
<h2 id="faq">Frequently Asked Questions</h2>
<div class="ins-faq">{faq_html}</div>
<p class="note" style="margin-top:30px">More guides: <a class="more" href="insights/">All Insights</a> ·
<a class="more" href="insights/?cat={a['cat']}">{esc(a['cat_label'])}</a> ·
<a class="more" href="products.html">Browse machines</a></p>
</article>
<aside class="ins-sidebar">
<nav class="ins-toc" aria-label="Table of contents"><h2>Table of Contents</h2><ul>{toc}</ul></nav>
<div class="ins-quote-card">
<h2>Need a Custom Quote?</h2>
<p>Send your bottle photo &amp; target output (BPH) for a free layout in 24h.</p>
<a class="btn btn-quote" href="contact.html#rfq">Request Proposal</a>
<p class="ins-quote-email"><a href="mailto:{EMAIL}">{EMAIL}</a><br>
WhatsApp <a href="{WA}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></p>
</div>
</aside>
</div></div></section>
{guides_section(ARTICLE_RELATED.get(a["slug"], []), heading="Related guides")}
{lead_magnet_banner()}"""
    page(f"insights/{a['slug']}.html", a["seo_title"], a["desc"], body, og_type="article",
         og_image=f"https://tavenrox.com/assets/img/{a['img']}-1024.webp",
         extra_ld=[breadcrumb_ld([("Home", "index.html"), ("Insights", "insights/"),
                                  (a["cat_label"], f"insights/?cat={a['cat']}"),
                                  (a["title"], f"insights/{a['slug']}.html")]),
                   article_ld, faq_ld(a["faq"])])

insights_hub()
for _a in INSIGHT_ARTICLES:
    insight_article(_a)

# ---------------- SEO / misc files ----------------
pages = (["index.html", "products.html", "filling-machines.html", "capping-machines.html",
          "labeling-machines.html", "packaging-lines.html", "solutions.html", "factory-qc.html",
          "case-studies.html", "about.html", "service-support.html", "contact.html", "privacy.html", "terms.html"]
         + [d["slug"] + ".html" for d in DETAIL_DATA]
         + [d["slug"] + ".html" for d in SOLUTION_PAGES]
         + INSIGHT_PAGES)
# thank-you.html is generated with noindex and intentionally excluded from the sitemap.
# Custom domain: tavenrox.com (CNAME file preserved from existing site).
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
_insight_lastmod = {f"insights/{a['slug']}.html": a.get("modified", "2026-12-31") for a in INSIGHT_ARTICLES}
sitemap += "".join(
    f"  <url><loc>{'https://tavenrox.com/' if p=='index.html' else f'https://tavenrox.com/{p}'}</loc>"
    f"<lastmod>{_insight_lastmod.get(p, '2026-12-31' if p.startswith('insights/') else '2026-12-30')}</lastmod></url>\n"
    for p in pages) + "</urlset>\n"
(ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
(ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://tavenrox.com/sitemap.xml\n", encoding="utf-8")
(ROOT / "llms.txt").write_text(
 f"# {BRAND} Packaging Machinery\n\nTurnkey filling, capping and labeling lines for liquid and viscous products. "
 f"Automatic filling machines, capping machines, labeling machines, line accessories and complete packaging lines, configured per project.\n"
 f"Factory: {ADDRESS}\nWorking hours: {HOURS}\n"
 f"Contact: {EMAIL} / WhatsApp {PHONE_DISPLAY}\n\n## Pages\n" +
 "".join(f"- https://tavenrox.com/{'' if p == 'index.html' else p}\n" for p in pages), encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
for old, new in [("filling-machine.html","filling-machines.html"),("capping-machine.html","capping-machines.html"),
                 ("labeling-machine.html","labeling-machines.html"),("automated-line.html","packaging-lines.html")]:
    (ROOT / old).write_text(
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Redirecting…</title>'
        f'<link rel="canonical" href="https://tavenrox.com/{new}">'
        f'<meta http-equiv="refresh" content="0; url={new}"></head>'
        f'<body><p>This page has moved to <a href="{new}">{new}</a>.</p></body></html>', encoding="utf-8")
print("done:", len(pages), "pages + 4 legacy redirects")
