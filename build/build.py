#!/usr/bin/env python3
"""Generates the static site for buchert-immobilien.de into ../site (relative to this file)."""
import json, os, html, re

import uebersetzung as en

SITE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site"))
DOMAIN = "https://buchert-immobilien.de"
PHONE_DISPLAY = "0151 44241999"
PHONE_INTL = "+4915144241999"
EMAIL = "matthias.buchert@evernest.com"
TODAY = "2026-12-29"  # Änderungsdatum in der Sitemap, bei inhaltlichen Änderungen anpassen
# Google Ads: erst eintragen, wenn das Konto steht. Leer = kein Cookie-Banner, kein Tracking.
GOOGLE_ADS_ID = "AW-18592537973"          # z. B. "AW-123456789"
GOOGLE_ADS_CONV_VERKAUF = "m8vVCIz9icgdEPW6zqFF"  # Conversion-Label für Bewertungsanfragen, z. B. "AbCdEfGh123"
ADS_PATH = "/wohnung-bewerten-mitte/"
# Statistik: erst eintragen, wenn die Konten stehen. Leer = aus. Laufen nur mit Einwilligung im Cookie-Hinweis.
GA4_ID = "G-88NZJ95JMR"          # Google Analytics 4, Mess-ID, z. B. "G-ABC123XYZ"
CLARITY_ID = "zwo60gb054"      # Microsoft Clarity, Projekt-ID, z. B. "abcd1234ef"
TRACKING = bool(GOOGLE_ADS_ID or GA4_ID or CLARITY_ID)
ASSET_VERSION = "20261229-4"  # bei jeder Design- oder Script-Änderung erhöhen

ORG = {
    "@type": ["RealEstateAgent", "LocalBusiness"],
    "@id": DOMAIN + "/#organisation",
    "name": "Buchert Immobilien",
    "alternateName": ["Der Mitte-Makler", "The Mitte Agent"],
    "description": "Matthias Buchert ist Immobilienmakler in Berlin-Mitte und verkauft Eigentumswohnungen in Berlin-Mitte.",
    "url": DOMAIN + "/",
    "telephone": PHONE_INTL,
    "email": EMAIL,
    "image": DOMAIN + "/assets/img/matthias-buchert.jpg",
    "address": {"@type": "PostalAddress", "streetAddress": "Granseer Straße 8", "postalCode": "10435", "addressLocality": "Berlin", "addressRegion": "Berlin", "addressCountry": "DE"},
    "areaServed": [
        {"@type": "Place", "name": "Berlin-Mitte", "containedInPlace": {"@type": "City", "name": "Berlin"}, "geo": {"@type": "GeoCoordinates", "latitude": 52.5308, "longitude": 13.3988}},
    ],
    "knowsAbout": ["Immobilienmarkt Berlin-Mitte", "Wohnungsverkauf in Berlin-Mitte", "Immobilienbewertung", "Eigentumswohnungen in Berlin-Mitte", "Altbauwohnungen in Berlin", "Verkauf vermieteter Wohnungen"],
    "founder": {"@id": DOMAIN + "/#matthias-buchert"},
    "employee": {"@id": DOMAIN + "/#matthias-buchert"},
}
PERSON = {
    "@type": "Person",
    "@id": DOMAIN + "/#matthias-buchert",
    "name": "Matthias Buchert",
    "jobTitle": "Immobilienmakler",
    "worksFor": {"@id": DOMAIN + "/#organisation"},
    "image": DOMAIN + "/assets/img/matthias-buchert.jpg",
    "homeLocation": {"@type": "Place", "name": "Berlin-Mitte"},
    "knowsLanguage": ["de", "en"],
    "knowsAbout": ["Immobilienmarkt Berlin-Mitte", "Wohnungsverkauf in Berlin-Mitte", "Altbauwohnungen in Berlin-Mitte"],
}
WEBSITE = {"@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/", "name": "Buchert Immobilien – Der Mitte-Makler", "inLanguage": ["de-DE", "en"], "publisher": {"@id": DOMAIN + "/#organisation"}}


def esc(s):
    return html.escape(s, quote=True)


def page_schema(url, title, desc):
    """Beschreibt die Seite für Google und KI-Suchen. "de" wird auf der englischen Seite zu "en" (uebersetzung.py)."""
    return {"@type": "WebPage", "@id": url + "#seite", "url": url, "name": title, "description": desc, "inLanguage": "de", "dateModified": TODAY,
            "isPartOf": {"@id": DOMAIN + "/#website"}, "about": {"@id": DOMAIN + "/#organisation"}}


def jsonld(extra):
    graph = [ORG, PERSON, WEBSITE] + extra
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")) + "</script>"


def faq_schema(url, faqs):
    return {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": faq_text(a)}} for q, a in faqs]}


def crumbs_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate(items)]}


def head(title, desc, path, extra_schema=(), robots="index,follow"):
    url = DOMAIN + path
    # Vorschau beim Teilen auf X, nur für Seiten, die in die Google-Suche sollen
    x_card = "" if robots.startswith("noindex") else f'''
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{DOMAIN}/assets/img/og-buchert-immobilien.jpg">'''
    # Nicht auf der Anzeigen-Seite: dort soll kein Installationshinweis des Browsers vom Formular ablenken
    manifest = "" if path == ADS_PATH else '\n<link rel="manifest" href="/manifest.json">'
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<!--HREFLANG-->
<meta property="og:type" content="website">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="Buchert Immobilien">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/assets/img/og-buchert-immobilien.jpg">{x_card}
<meta name="theme-color" content="#000000">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon-32x32.png" type="image/png" sizes="32x32">
<link rel="icon" href="/assets/img/icon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">{manifest}
<link rel="preload" href="/assets/fonts/geist-sans-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/geist-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_VERSION}">
<script>document.documentElement.classList.add("js")</script>{ads_config()}
{jsonld([page_schema(url, title, desc)] + list(extra_schema))}
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
'''


def ads_config():
    if not TRACKING:
        return ""
    return f'\n<script>window.BI_ADS={{id:"{GOOGLE_ADS_ID}",verkauf:"{GOOGLE_ADS_CONV_VERKAUF}",ga:"{GA4_ID}",clarity:"{CLARITY_ID}"}}</script>'


def consent_banner():
    if not TRACKING:
        return ""
    stat = bool(GA4_ID or CLARITY_ID)
    tools = " und ".join(n for n, on in (("Google Analytics", GA4_ID), ("Microsoft Clarity", CLARITY_ID)) if on)
    firmen = "Google und Microsoft" if (CLARITY_ID and (GA4_ID or GOOGLE_ADS_ID)) else ("Microsoft" if CLARITY_ID else "Google")
    zwecke = []
    if stat:
        zwecke.append(f"zur Statistik ({tools}), damit wir sehen, wie die Website genutzt wird,")
    if GOOGLE_ADS_ID:
        zwecke.append("zur Messung, ob unsere Google-Anzeigen zu Anfragen führen")
    opts = '<label class="cc-opt"><input type="checkbox" checked disabled><span><strong>Notwendig</strong> Speichert nur Ihre Auswahl.</span></label>'
    if stat:
        opts += f'<label class="cc-opt"><input type="checkbox" data-cc-stat><span><strong>Statistik</strong> {tools}: welche Seiten besucht und was angeklickt wird. Formulareingaben werden nicht erfasst.</span></label>'
    if GOOGLE_ADS_ID:
        opts += '<label class="cc-opt"><input type="checkbox" data-cc-ads><span><strong>Werbung</strong> Google Ads: ob eine Anzeige zu einer Anfrage geführt hat.</span></label>'
    return f'''<div class="cc" role="dialog" aria-modal="false" aria-labelledby="cc-h" data-cc hidden>
<div class="cc-box">
<p class="cc-h" id="cc-h">Ihre Privatsphäre</p>
<p>Mit Ihrer Einwilligung nutzen wir Cookies und ähnliche Techniken {" sowie ".join(zwecke)}. Dabei werden Daten an {firmen} übermittelt, auch in die USA. Widerruf jederzeit möglich. <a href="/datenschutz/#cookies">Datenschutz</a> · <button type="button" class="linkbtn cc-open" data-cc-more>Einzeln auswählen</button></p>
<div class="cc-opts" data-cc-opts hidden>{opts}</div>
<div class="cc-btns"><button type="button" class="btn" data-cc-deny>Nur notwendige</button><button type="button" class="btn" data-cc-ok>Alle akzeptieren</button></div>
</div>
</div>
'''


def header(current=""):
    def nav(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f'''<header class="site-header">
<div class="wrap">
<a class="brand" href="/" aria-label="Buchert Immobilien, Der Mitte-Makler, zur Startseite">
<span class="brand-name"><strong>Buchert Immobilien</strong><span>Der Mitte-Makler</span></span>

</a>
<nav class="nav" aria-label="Hauptnavigation">
{nav("/verkaufen/", "Verkaufen", "verkaufen")}
{nav("/kaufen/", "Kaufen", "kaufen")}
<a class="nav-tel" href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a>
<a class="btn btn-small" href="/verkaufen/#bewertung">Wohnung bewerten &gt;&gt;</a>
</nav>
<!--SPRACHWAHL-->
</div>
</header>
<main id="inhalt">
'''


FOOTER = f'''</main>
<footer class="site-footer">
<div class="wrap">
<address>
<strong>Buchert Immobilien · Matthias Buchert · Der Mitte-Makler</strong>
<span>Granseer Straße 8, 10435 Berlin</span>
<span><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></span>
<span>Erlaubnis nach § 34c GewO, zuständige Behörde: Bezirksamt Mitte von Berlin</span>

</address>
<nav aria-label="Rechtliches und Bezirke">
<a href="/verkaufen-oder-vermieten/">Verkaufen oder vermieten?</a>
<a href="/wohnung-verkaufen-berlin-mitte/">Mitte</a>
<a href="/vermietete-wohnung-verkaufen/">Vermietete Wohnung verkaufen</a>
<a href="/impressum/">Impressum</a>
<a href="/datenschutz/">Datenschutz</a>
{'<button type="button" class="linkbtn cc-open" data-cc-open>Cookie-Einstellungen</button>' if TRACKING else ''}
</nav>
</div>
</footer>
{consent_banner()}
<script src="/assets/js/site.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
'''


def contact_bar(href="/verkaufen/#bewertung"):
    """Feste Leiste am unteren Handyrand. Blendet sich aus, solange das Bewertungsformular sichtbar ist (site.js)."""
    return f'<div class="lp-bar" role="group" aria-label="Schnellkontakt"><a class="btn" href="tel:{PHONE_INTL}">Anrufen</a><a class="btn lp-bar-go" href="{href}">Bewerten</a></div>'


def footer_bar(href="/verkaufen/#bewertung"):
    return FOOTER.replace("</main>", "</main>\n" + contact_bar(href), 1)


PORTRAIT = '''<div class="portrait">
<picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="Matthias Buchert, Immobilienmakler in Berlin-Mitte" fetchpriority="high"></picture>
</div>'''

FASSADE = '''<div class="hero-photo">
<picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="Matthias Buchert, Immobilienmakler in Berlin-Mitte" loading="eager"></picture>
</div>'''


def choices(current=""):
    a = ' aria-current="page"' if current == "verkaufen" else ""
    b = ' aria-current="page"' if current == "kaufen" else ""
    return f'''<div class="stack" style="gap:12px">
<p class="kicker">Wie können wir Ihnen helfen?</p>
<div class="choices">
<a class="choice" href="/verkaufen/"{a}><strong>Verkaufen</strong><span>Was ist meine Wohnung wert?</span></a>
<p class="choices-note">Sie sind noch nicht sicher, ob Verkaufen oder Vermieten die beste Option ist? <a href="/verkaufen-oder-vermieten/">Finden Sie es jetzt heraus.</a></p>
<a class="choice" href="/kaufen/"{b}><strong>Kaufen</strong><span>Ich suche eine Wohnung</span></a>
</div>
</div>'''


def sprachwahl(path, sprache):
    """Auswahl DE / ENG oben rechts, führt immer zur selben Seite in der anderen Sprache."""
    def a(s, label, ziel, name):
        cur = ' aria-current="true"' if s == sprache else ""
        return f'<a href="{ziel}" lang="{s}" hreflang="{s}" aria-label="{name}"{cur} data-sprache>{label}</a>'
    return ('<div class="lang" role="group" aria-label="' + ("Sprache" if sprache == "de" else "Language") + '">'
            + a("de", "DE", path, "Deutsch") + '<span aria-hidden="true">/</span>' + a("en", "ENG", en.PFADE[path], "English") + "</div>")


def hreflang(path):
    return (f'<link rel="alternate" hreflang="de" href="{DOMAIN}{path}">\n<link rel="alternate" hreflang="en" href="{DOMAIN}{en.PFADE[path]}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{path}">')


def write(path, content):
    """Schreibt die deutsche Seite und daraus die englische unter /en/ (siehe uebersetzung.py)."""
    for sprache, ziel, seite in (("de", path, content), ("en", en.PFADE[path], en.uebersetze(content, path))):
        seite = seite.replace("<!--SPRACHWAHL-->", sprachwahl(path, sprache)).replace("<!--HREFLANG-->", hreflang(path))
        seite = seite.replace("<!--UEBERSETZT-->", " · translated" if sprache == "en" else "")
        # Impressum und Datenschutz: rechtlich maßgeblich bleibt die deutsche Fassung
        seite = seite.replace("\n<!--FASSUNG-->", f'\n<p>This is a translation. The <a href="{path}" hreflang="de">German version</a> is legally binding.</p>' if sprache == "en" else "")
        full = os.path.join(SITE, ziel.strip("/"), "index.html")
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(seite)


# ---------- shared content ----------
VALUES_SELL = [
    ("Netzwerk", "Ein über Jahre gewachsenes Netzwerk im Kiez: Kaufinteressenten, Hausverwaltungen, Finanzierungspartner und Notare."),
    ("Erfahrung", "Über 15 Jahre im Verkauf. Herausragende Marktkenntnis in Berlin-Mitte."),
    ("Ehrliche Beratung", "Wir berechnen Ihnen einen realistischen Marktwert, mit dem wir selbstbewusst und erfolgreich vermarkten können. Kein Wunschpreis, der sich am Markt nicht erzielen lässt, nur um Sie in einen Vertrag zu locken."),
]
VALUES_BUY = [
    ("Erfahrung", "Über 15 Jahre im Verkauf. Herausragende Marktkenntnis in Berlin-Mitte."),
    ("Netzwerk", "Ein über Jahre gewachsenes Netzwerk im Kiez: Kaufinteressenten, Hausverwaltungen, Finanzierungspartner und Notare."),
    ("Klartext", "Ich nenne Ihnen den realistischen Preis. Auch wenn Sie eine andere Zahl erwartet haben."),
]
INTRO = "Ich lebe und makle seit vielen Jahren in Berlin-Mitte."  # Über mich (Kaufen)
INTRO_WIR = "Wir sind in Berlin-Mitte zu Hause und verkaufen Wohnungen dort, wo wir leben."  # Verkaufen, Kiez-Seiten


# ---------- Google-Bewertungen ----------
# Nur Bewertungen mit Text, nur Initialen. Text unverändert aus Google übernehmen.
# sprache = Sprache der Bewertung; deutsche werden auf der englischen Seite übersetzt (en.json) und so gekennzeichnet.
UEBERSETZT = "<!--UEBERSETZT-->"
GOOGLE_PROFIL = "https://maps.google.com/?cid=2364724622923170145"  # Google-Unternehmensprofil
ORG["sameAs"] = [GOOGLE_PROFIL]
# Note, Anzahl und Zeitraum stehen aus rechtlichen Gründen immer zusammen (Kurzcheck vom 22.12.2026).
# Bei neuen Bewertungen alle Werte bei Google nachsehen und gemeinsam aktualisieren, auch GOOGLE_STAND.
GOOGLE_NOTE = 5.0
GOOGLE_ANZAHL = 10
GOOGLE_ZEITRAUM = "November bis Dezember 2026"
GOOGLE_STAND = "22.12.2026"
GOOGLE_ANGABE = f"von 5 Sternen bei Google aus {GOOGLE_ANZAHL} Bewertungen von {GOOGLE_ZEITRAUM}, Stand {GOOGLE_STAND}"
REVIEWS = [
    {"initialen": "C. K.", "sprache": "de", "sterne": 5, "datum": "Dezember 2026", "text": "Matthias hat uns dabei geholfen, unsere Wohnung in Mitte sogar über dem Marktpreis zu verkaufen. Klare und unkomplizierte Kommunikation. Genau so stelle ich mir die Zusammenarbeit mit einem Makler vor!"},
    {"initialen": "C. B.", "sprache": "de", "sterne": 5, "datum": "November 2026", "text": "Sehr netter Kontakt. Herr Buchert war stets erreichbar und ansprechbar. Schneller, professioneller Verkauf. Stets lösungsorientiert bei plötzlichen Herausforderungen. Jederzeit wieder."},
    {"initialen": "J. T.", "sprache": "de", "sterne": 5, "datum": "Dezember 2026", "text": "Wenn Berlin Mitte - dann Matthias Buchert. Matthias hat uns super geholfen. Bester Makler in Mitte."},
    {"initialen": "A. L.", "sprache": "en", "sterne": 5, "datum": "November 2026", "text": "Working with Matthias was a pleasure. Everything was super professional, smooth, always informed of all the details, and what’s next. Great collaboration, perfect outcomes in my case. Just exactly as I expected, even though the market is volatile and unpredictable. Highly recommend him as an agent."},
    {"initialen": "J. O.", "sprache": "de", "sterne": 5, "datum": "Dezember 2026", "text": "Habe eine durchweg sehr gute Erfahrung mit Hr Buchert gemacht. Konnte Dank seiner kompetenten Unterstützung endlich die Wohnung finden, bei der ich keine Abstriche mehr machen musste. Und das erfreulicherweise auch zu einem sehr fairen Preis."},
    {"initialen": "C. C.", "sprache": "en", "sterne": 5, "datum": "Dezember 2026", "text": "Matthias is a great real estate agent. He’s reliable and patient to answer all of your questions. He goes beyond on helping you find the right apartment. I would totally recommend him and the agency."},
    {"initialen": "T. R.", "sprache": "en", "sterne": 5, "datum": "November 2026", "text": "Competent, super friendly and in the most possible way not annoying."},
]
STAR_SVG = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.5l2.6 5.6 6.1.7-4.5 4.2 1.2 6-5.4-3-5.4 3 1.2-6L1.3 7.8l6.1-.7z"/></svg>'
REVIEW_NOTE = "Die Bewertungen stammen aus unserem Google-Unternehmensprofil und sind unverändert übernommen, Namen auf Initialen gekürzt. Eine eigene Prüfung, ob sie von tatsächlichen Kunden stammen, findet nicht statt."


def reviews_band(extra=""):
    """Laufband mit allen Bewertungen (Startseite)."""
    def card(r, hidden):
        w = " lb-wide" if len(r["text"]) > 190 else ""
        ah = ' aria-hidden="true"' if hidden else ""
        return (f'<figure class="lb-card{w}"{ah}><div class="lb-stars" aria-label="{r["sterne"]} von 5 Sternen">{STAR_SVG * r["sterne"]}</div>'
                f'<blockquote><p>{esc(r["text"])}</p></blockquote>'
                f'<figcaption><b>{esc(r["initialen"])}</b><span>{esc(r["datum"])} · Google{UEBERSETZT if r["sprache"] == "de" else ""}</span></figcaption></figure>')
    def row(items, cls):
        html = "".join(card(r, k > 0) for k in range(4) for r in items)
        return f'<div class="lb-row{cls}">{html}</div>'
    a = [REVIEWS[i] for i in (0, 2, 4, 6)]
    b = [REVIEWS[i] for i in (1, 3, 5)]
    note = f"{GOOGLE_NOTE:.1f}".replace(".", ",")
    stars = "".join(f'<span style="--d:{k}">{STAR_SVG}</span>' for k in range(5))
    return f'''<section class="lb{extra}" aria-labelledby="lb-h">
<div class="lb-grid">
<div class="lb-intro">
<p class="eyebrow">Bewertungen I Google</p>
<h2 id="lb-h">Ausgewählte Google-Bewertungen</h2>
<div class="lb-score"><strong>{note}</strong><div><span class="lb-big" aria-label="{note} von 5 Sternen">{stars}</span><span style="max-width:250px;font-size:13px;line-height:1.45">{GOOGLE_ANGABE}</span></div></div>
<a class="rv-link lb-link" href="{esc(GOOGLE_PROFIL)}" target="_blank" rel="noopener">Alle Bewertungen auf Google &gt;&gt;</a>
</div>
<div class="lb-track">
{row(a, "")}
{row(b, " rev")}
</div>
</div>
<p class="lb-note">{REVIEW_NOTE}</p>
</section>
'''


def reviews_html(uid):
    if not REVIEWS:
        return ""
    n = len(REVIEWS)
    star = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.5l2.6 5.6 6.1.7-4.5 4.2 1.2 6-5.4-3-5.4 3 1.2-6L1.3 7.8l6.1-.7z"/></svg>'
    slides = ""
    for i, r in enumerate(REVIEWS):
        stars = "".join(f'<span class="rv-star" style="--d:{k}">{star}</span>' for k in range(r["sterne"]))
        slides += f'''<figure class="rv-slide{' is-active' if i == 0 else ''}" data-rv-slide aria-roledescription="Bewertung" aria-label="{i + 1} von {n}"{'' if i == 0 else ' aria-hidden="true"'}>
<div class="rv-stars" aria-label="{r["sterne"]} von 5 Sternen">{stars}</div>
<blockquote><p>{esc(r["text"])}</p></blockquote>
<figcaption><span class="rv-who">{esc(r["initialen"])}</span><span class="rv-when">{esc(r["datum"])} · Google{UEBERSETZT if r["sprache"] == "de" else ""}</span></figcaption>
</figure>'''
    dots = "".join(f'<button type="button" class="rv-dot{" is-active" if i == 0 else ""}" data-rv-dot="{i}" aria-label="Bewertung {i + 1} anzeigen"><span></span></button>' for i in range(n)) if n > 1 else ""
    link = f'<a class="rv-link" href="{esc(GOOGLE_PROFIL)}" target="_blank" rel="noopener">Alle Bewertungen auf Google &gt;&gt;</a>' if GOOGLE_PROFIL else ""
    score = ""
    if GOOGLE_NOTE:
        note = f"{GOOGLE_NOTE:.1f}".replace(".", ",")
        score = f'<div class="rv-score"><strong>{note}</strong><span><span class="rv-score-stars" aria-hidden="true">{star * 5}</span><span style="max-width:250px;font-size:13px;line-height:1.45">{GOOGLE_ANGABE}</span></span></div>'
    return f'''<section class="section rv" aria-labelledby="rv-h-{uid}" data-rv>
<div class="wrap rv-grid">
<div class="rv-intro stack" style="gap:18px">
<p class="eyebrow">Bewertungen I Google</p>
<h2 id="rv-h-{uid}">Ausgewählte Google-Bewertungen</h2>
{score}
{link}
</div>
<div class="rv-stage" aria-live="polite">
<span class="rv-mark" aria-hidden="true">&ldquo;</span>
<div class="rv-slides">{slides}</div>
<div class="rv-nav">{dots}</div>
</div>
</div>
<p class="wrap rv-note">{REVIEW_NOTE}</p>
</section>'''

# ---------- Marktdaten Mitte (Gutachterausschuss) ----------
# Bei neuem Immobilienmarktbericht Zahlen, Jahr und Seiten hier aktualisieren.
MARKT = {
    "jahr": "2025",
    "bericht": "Immobilienmarktbericht Berlin 2025/2026",
    "spanne_von": 4346, "spanne_bis": 7920, "spanne_anzahl": 1726, "anzahl": 779, "anzahl_vj": 450,
    "altbau_vermietet": 4270, "altbau_frei": 6082,
}


def eur(n):
    return f"{n:,}".replace(",", ".")


def markt_html():
    m = MARKT
    frei = round((m["altbau_frei"] / m["altbau_vermietet"] - 1) * 100)
    return f'''<section class="kiez" aria-label="Der Kiez" data-kiez>
<picture><source type="image/webp" srcset="/assets/img/berlin-mitte-800.webp 800w, /assets/img/berlin-mitte-1448.webp 1448w" sizes="100vw"><img src="/assets/img/berlin-mitte-1448.jpg" srcset="/assets/img/berlin-mitte-800.jpg 800w, /assets/img/berlin-mitte-1448.jpg 1448w" sizes="100vw" width="1448" height="1086" alt="Altbauten und Dächer in Berlin-Mitte im Abendlicht" loading="lazy"></picture>
<div class="kiez-shade"></div>
<div class="wrap kiez-inner">
<p class="kiez-tag">Berlin-Mitte</p>
<p class="kiez-text">Galerien, Start-ups, Cafés und Weltkulturerbe auf ein paar Quadratkilometern: Mitte zieht Menschen aus der ganzen Welt an. Sie kommen wegen der Altbauten mit hohen Decken, der kurzen Wege und einer Nachbarschaft, die nie stillsteht. Genau deshalb sind gute Wohnungen hier selten lange auf dem Markt.</p>
</div>
</section>
<section class="band mk" aria-labelledby="mk-h" data-mk>
<div class="wrap stack" style="gap:34px">
<div class="stack" style="gap:14px;max-width:760px">
<p class="eyebrow">Marktdaten I Mitte {m["jahr"]}</p>
<h2 id="mk-h">Der Wohnungsmarkt in Mitte in Zahlen</h2>
<p class="lead">Keine Angebotspreise aus Portalen, sondern tatsächlich bezahlte Kaufpreise aus der Kaufpreissammlung des Gutachterausschusses.</p>
</div>
<div class="mk-grid">
<div class="mk-tile mk-main"><span class="mk-num mk-range"><span><span data-count="{m["spanne_von"]}">{eur(m["spanne_von"])}</span> –</span><span><span data-count="{m["spanne_bis"]}">{eur(m["spanne_bis"])}</span><small class="mk-unit">€/m²</small></span></span><span class="mk-lbl">Preisspanne für bezugsfreie Altbauwohnungen (bis Baujahr 1919) in der Berliner Innenstadt {m["jahr"]}, ermittelt aus {eur(m["spanne_anzahl"])} Verkäufen. Das Segment der klassischen Altbauwohnung, wie sie für Mitte typisch ist.</span></div>
<div class="mk-tile"><span class="mk-num"><span data-count="{m["anzahl"]}">{m["anzahl"]}</span></span><span class="mk-lbl">verkaufte Eigentumswohnungen in Mitte {m["jahr"]}, nach {m["anzahl_vj"]} im Vorjahr</span></div>
<div class="mk-tile"><span class="mk-num">+<span data-count="{frei}">{frei}</span><small class="mk-unit">%</small></span><span class="mk-lbl">höherer Preis für bezugsfreie gegenüber vermieteten Altbauwohnungen (bis Baujahr 1919) in der Berliner Innenstadt: {eur(m["altbau_frei"])} statt {eur(m["altbau_vermietet"])} €/m²</span></div>
</div>
<p class="mk-text">Was das für Ihre Wohnung heißt: Die Spanne zeigt, wie unterschiedlich Wohnungen in Mitte gehandelt werden, von Neubau bis Altbau, vom Penthouse bis zum Hinterhaus. Entscheidend für Ihren Preis sind Mikrolage, Zustand, Etage und ob die Wohnung vermietet ist. Genau das bewerten wir einzeln. <a href="/verkaufen/#bewertung">Wohnung bewerten &gt;&gt;</a></p>
<p class="mk-src">Quelle: Gutachterausschuss für Grundstückswerte in Berlin, {m["bericht"]}, S. 61 (Verkäufe im Ortsteil Mitte) und S. 67 (Stadtgebiet City, umgewandelte Altbauwohnungen bis 1919, bezugsfrei und vermietet).</p>
</div>
</section>

'''

# ---------- Marktentwicklung Ortsteil Mitte (Gutachterausschuss) ----------
# Quelle je Jahr: Immobilienmarktbericht Berlin (Tabelle Eigentumswohnungen nach Ortsteilen).
TREND = [
    # Jahr, Kauffälle, Spanne von, Spanne bis, Mittel €/m², Bericht
    (2021, 662, 3824, 10398, 7001, "2022/2023"),
    (2022, 443, 4638, 10447, 7446, "2022/2023"),
    (2023, 391, 4316, 9831, 7108, "2024/2025"),
    (2024, 450, 4540, 9834, 7070, "2024/2025"),
    (2025, 779, 3501, 15914, 9374, "2025/2026"),
]
MARKT_STAND = "Dezember 2026"


def pct(a, b):
    v = round((b / a - 1) * 100)
    return ("+" if v > 0 else "−" if v < 0 else "±") + f"{abs(v)} %"


def trend_svg():
    W, H, L, R, T, B = 1000, 400, 70, 70, 30, 60
    n = len(TREND)
    cw = (W - L - R) / n
    maxc = 1150
    pmin, pmax = 5600, 9800
    bars, labels, pts, dots = "", "", [], ""
    for i, (j, c, _, _, m, _) in enumerate(TREND):
        cx = L + cw * i + cw / 2
        bh = (H - T - B) * c / maxc
        bars += f'<rect class="tr-bar" x="{cx - cw * 0.28:.0f}" y="{H - B - bh:.0f}" width="{cw * 0.56:.0f}" height="{bh:.0f}" style="--i:{i}"/><text class="tr-c" x="{cx:.0f}" y="{H - B - 18:.0f}">{c} Verk.</text>'
        labels += f'<text class="tr-y" x="{cx:.0f}" y="{H - B + 30}">{j}</text>'
        py = T + (H - T - B) * (1 - (m - pmin) / (pmax - pmin))
        pts.append(f"{cx:.0f},{py:.0f}")
        dots += f'<circle class="tr-dot" cx="{cx:.0f}" cy="{py:.0f}" r="7" style="--i:{i}"/><text class="tr-p" x="{cx:.0f}" y="{py - 18:.0f}">{eur(m)} €</text>'
    return (f'<svg class="tr-svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="tr-t tr-d">'
            f'<title id="tr-t">Eigentumswohnungen im Ortsteil Mitte 2021 bis 2025</title>'
            f'<desc id="tr-d">Balken: Anzahl der Verkäufe pro Jahr. Linie: mittlerer Kaufpreis in Euro pro Quadratmeter Wohnfläche. Werte in der Tabelle darunter.</desc>'
            f'<line class="tr-base" x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}"/>{bars}{labels}'
            f'<polyline class="tr-line" points="{" ".join(pts)}" pathLength="1"/>{dots}</svg>')


def trend_html():
    rows = "".join(f"<tr><th scope=\"row\">{j}</th><td>{c}</td><td>{eur(a)} – {eur(b)} €/m²</td><td><strong>{eur(m)} €/m²</strong></td></tr>" for j, c, a, b, m, _ in TREND)
    t = TREND
    return f'''<section class="section tr" aria-labelledby="tr-h" data-reveal>
<div class="wrap stack" style="gap:30px">
<div class="stack" style="gap:14px;max-width:800px">
<p class="eyebrow">Marktbericht I Entwicklung {t[0][0]} bis {t[-1][0]}</p>
<h2 id="tr-h">Wie sich der Wohnungsmarkt in Mitte entwickelt hat</h2>
<p class="lead">Fünf Jahre Eigentumswohnungen im Ortsteil Mitte, nach tatsächlich beurkundeten Kaufpreisen des Gutachterausschusses.</p>
</div>
<div class="tr-legend" aria-hidden="true"><span class="tr-k tr-k-bar">Verkäufe pro Jahr</span><span class="tr-k tr-k-line">Mittlerer Kaufpreis €/m²</span></div>
<figure class="tr-fig">{trend_svg()}</figure>
<div class="tr-table-wrap"><table class="tr-table">
<caption>Eigentumswohnungen im Ortsteil Mitte: Verkäufe und Kaufpreise je m² Wohnfläche</caption>
<thead><tr><th scope="col">Jahr</th><th scope="col">Verkäufe</th><th scope="col">Preisspanne</th><th scope="col">Mittlerer Kaufpreis</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<div class="tr-notes">
<div><h3>{t[0][0]} bis {t[1][0]}: hohes Niveau</h3><p>{t[1][0]} erreichte der mittlere Kaufpreis {eur(t[1][4])} €/m² ({pct(t[0][4], t[1][4])} zum Vorjahr), obwohl schon deutlich weniger Wohnungen verkauft wurden ({t[1][1]} statt {t[0][1]}).</p></div>
<div><h3>{t[2][0]} bis {t[3][0]}: Zinswende</h3><p>Mit den gestiegenen Zinsen sank die Zahl der Verkäufe {t[2][0]} auf {t[2][1]}, {t[3][0]} waren es {t[3][1]}. Die Preise gaben nur leicht nach: {eur(t[2][4])} und {eur(t[3][4])} €/m². Mitte blieb das teuerste Pflaster Berlins.</p></div>
<div><h3>{t[4][0]}: Belebung</h3><p>Die Zahl der Verkäufe stieg auf {t[4][1]} ({pct(t[3][1], t[4][1])}). Der Mittelwert sprang auf {eur(t[4][4])} €/m², die Spanne reicht erstmals bis {eur(t[4][3])} €/m². Mehr Verkäufe im obersten Preissegment heben den Durchschnitt. Für eine einzelne Wohnung zählen deshalb Lage, Zustand und Haus mehr als jeder Mittelwert.</p></div>
</div>
<p class="mk-src">Quelle: Gutachterausschuss für Grundstückswerte in Berlin, Immobilienmarktberichte 2022/2023 (S. 62), 2024/2025 (S. 61) und 2025/2026 (S. 61), Tabelle Eigentumswohnungen nach Ortsteilen. Stand der Auswertung: {MARKT_STAND}.</p>
</div>
</section>
'''


KIEZE = [
    ("Spandauer Vorstadt", "Hackesche Höfe, Sophienstraße und die Galerien der Auguststraße: Gründerzeit, Hinterhöfe und das dichteste Kulturangebot der Stadt."),
    ("Rosenthaler Vorstadt", "Arkonaplatz, Zionskirchplatz und Weinbergspark: ruhige Altbaustraßen mit Spielplätzen, Wochenmarkt und kurzen Wegen zur Torstraße."),
    ("Friedrich-Wilhelm-Stadt", "Zwischen Spree, Charité und Friedrichstraße: Wohnen am Wasser, Theater am Schiffbauerdamm und das Regierungsviertel um die Ecke."),
]


def kiez_html():
    cards = "".join(f'<div class="kz-card"><h3>{esc(n)}</h3><p>{esc(t)}</p></div>' for n, t in KIEZE)
    return f'''<section class="section kz" aria-labelledby="kz-h">
<div class="wrap kz-grid">
<div class="stack" style="gap:20px">
<p class="eyebrow">Mein Kiez I Berlin-Mitte</p>
<h2 id="kz-h">Mitte ist mein Lebensmittelpunkt.</h2>
<p class="lead">Ich lebe seit vielen Jahren in Berlin-Mitte. Hier wohne ich, hier arbeite ich, hier trinke ich morgens meinen Kaffee. Ich kenne die Straßen, die Hinterhöfe, die Cafés und die Menschen, die in Mitte kaufen und verkaufen.</p>
<p>Diese Nähe ist mein Vorteil für Sie: Ich weiß, welche Straßenseite ruhiger ist, welches Haus gerade saniert wird und warum zwei Wohnungen im selben Block unterschiedlich viel wert sind. Das fließt in jede Bewertung ein.</p>
</div>
<div class="kz-cards">{cards}</div>
</div>
</section>
'''


def values_html(vals):
    return '<div class="values">' + "".join(f'<div class="value"><h3>{t}</h3><p>{x}</p></div>' for t, x in vals) + "</div>"


LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def faq_text(a):
    return LINK_RE.sub(lambda m: m.group(1), a)


def faq_answer(a):
    def link(m):
        ziel = m.group(2)
        extra = ' data-contact="Finanzierung"' if ziel == "#kontakt" else ""
        return f'<a href="{esc(ziel)}"{extra}>{esc(m.group(1))}</a>'
    out, pos = "", 0
    for m in LINK_RE.finditer(a):
        out += esc(a[pos:m.start()]) + link(m)
        pos = m.end()
    return out + esc(a[pos:])


def faq_html(faqs, heading):
    items = "".join(f"<details><summary>{esc(q)}</summary><p>{faq_answer(a)}</p></details>" for q, a in faqs)
    return f'<section class="section" id="fragen" aria-labelledby="faq-h"><div class="wrap faq stack"><h2 id="faq-h">{heading}</h2><div>{items}</div></div></section>'


def contact_modal():
    return f'''<div class="modal" id="kontakt" data-modal>
<div class="more-box" role="dialog" aria-modal="true" aria-labelledby="ko-h">
<div class="more-head"><div><p class="eyebrow">Kontakt</p><h3 id="ko-h">Sprechen Sie uns an.</h3></div><a class="more-x" href="#fragen" data-modal-close aria-label="Fenster schließen">&times;</a></div>
<p class="small muted more-hint">Wir melden uns persönlich. Oder rufen Sie direkt an: <a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></p>
<form data-clarity-mask="True" method="post" action="/anfrage.php" class="stack" style="gap:16px" novalidate data-contact-form>
<input type="hidden" name="typ" value="kontakt">
<input type="hidden" name="thema" value="Allgemeine Anfrage" data-contact-thema>
{HIDDEN.format(p="c")}
{contact_fields("c", "für unsere Antwort", "für einen Rückruf")}
<div class="field"><label for="c-nachricht">Ihre Nachricht (optional)</label><textarea id="c-nachricht" name="nachricht" rows="3" placeholder="z. B. Budget, Eigenkapital, gewünschter Zeitpunkt"></textarea></div>
{consent("c", "zur Bearbeitung meiner Anfrage")}
<div class="errors" role="alert" data-errors hidden></div>
<button class="btn" type="submit">Nachricht senden &gt;&gt;</button>
</form>
</div>
</div>'''


def consent(idp, purpose):
    return f'''<div class="consent"><input id="{idp}-einwilligung" name="einwilligung" type="checkbox" value="ja" required><label for="{idp}-einwilligung">Ich willige ein, dass meine Angaben {purpose} verarbeitet werden und ich dazu per E-Mail und Telefon kontaktiert werde, auch durch meinen Kooperationspartner Evernest GmbH. Widerruf jederzeit möglich. Details in der <a href="/datenschutz/">Datenschutzerklärung</a>.</label></div>'''


def contact_fields(idp, email_hint, phone_hint):
    return f'''<div class="field"><label for="{idp}-name">Ihr Name *</label><input id="{idp}-name" name="name" type="text" autocomplete="name" placeholder="Vor- und Nachname" required minlength="3"></div>
<div class="field"><label for="{idp}-email">E-Mail-Adresse * <span>{email_hint}</span></label><input id="{idp}-email" name="email" type="email" autocomplete="email" placeholder="name@beispiel.de" required></div>
<div class="field"><label for="{idp}-tel">Telefonnummer * <span>{phone_hint}</span></label><input id="{idp}-tel" name="telefon" type="tel" autocomplete="tel" placeholder="z. B. 0170 1234567" required pattern="[0-9+ ()/\\-]{{6,}}"></div>'''


def contact_choice(idp):
    """Kurzer Kontaktteil der Bewertungsformulare: Name und nur ein Kontaktweg, E-Mail oder Telefon.
    site.js blendet das nicht gewählte Feld aus und sendet es nicht mit, anfrage.php verlangt mindestens eines."""
    return f'''<div class="field"><label for="{idp}-name">Ihr Name *</label><input id="{idp}-name" name="name" type="text" autocomplete="name" placeholder="Nachname genügt" required minlength="2"></div>
<div class="field" data-kontaktwahl><p class="label" id="{idp}-weg">Wie darf ich Sie erreichen? <span>Eine Angabe genügt.</span></p>
<div class="chips weg" role="radiogroup" aria-labelledby="{idp}-weg"><label class="chip"><input type="radio" name="kontaktweg" value="E-Mail" checked><span>E-Mail</span></label><label class="chip"><input type="radio" name="kontaktweg" value="Telefon"><span>Telefon</span></label></div></div>
<div class="field" data-weg="E-Mail"><label for="{idp}-email">E-Mail-Adresse *</label><input id="{idp}-email" name="email" type="email" autocomplete="email" placeholder="name@beispiel.de" required></div>
<div class="field" data-weg="Telefon" hidden><label for="{idp}-tel">Telefonnummer *</label><input id="{idp}-tel" name="telefon" type="tel" autocomplete="tel" placeholder="z. B. 0170 1234567" required disabled pattern="[0-9+ ()/\\-]{{6,}}"></div>'''


HIDDEN = '<div class="hp" aria-hidden="true"><label for="{p}-website">Website</label><input id="{p}-website" name="website" type="text" tabindex="-1" autocomplete="off"></div><input type="hidden" name="ts" value=""><input type="hidden" name="quelle" value="">'


def stepnav(last=False, label="Weiter &gt;&gt;"):
    return f'<div class="actions"><button class="btn" type="{"submit" if last else "button"}" data-next>{label}</button><button class="linkbtn" type="button" data-back>Zurück</button></div>'


def opt(name, value, label, typ="radio", sub=""):
    s = f"<small>{sub}</small>" if sub else ""
    req = " required" if typ == "radio" else ""
    return f'<label class="opt"><input type="{typ}" name="{name}" value="{esc(value)}"{req}><span>{label}{s}</span></label>'


# ---------- Leitfaden-Pop-up (nur Startseite) ----------
# Dateien: site/assets/leitfaden/ (PDF, 2 Vorschaubilder, leitfaden.css, leitfaden.js).
# Kein Formular, keine Datenerfassung; das Skript merkt sich nur per sessionStorage, dass es geschlossen wurde.
LEITFADEN_POPUP_AN = False  # False: kein Pop-up, der Textlink auf der Startseite öffnet das PDF direkt
LEITFADEN_VERSION = "20261221-4"  # bei Änderung an leitfaden.css/.js erhöhen
LEITFADEN_PDF = "/assets/leitfaden/Leitfaden_Moeblierte_Vermietung_Berlin.pdf"
LEITFADEN_CSS = f'<link rel="stylesheet" href="/assets/leitfaden/leitfaden.css?v={LEITFADEN_VERSION}">'
LEITFADEN_POPUP = f'''<div class="bi-lg-overlay" id="bi-lg" role="dialog" aria-modal="true" aria-labelledby="bi-lg-h" hidden>
<div class="bi-lg-modal" id="bi-lg-modal">
<button class="bi-lg-close" type="button" aria-label="Fenster schließen" data-bi-lg-close>
<svg viewBox="0 0 16 16" fill="none" stroke="#000" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M2 2l12 12M14 2L2 14"/></svg>
</button>
<div class="bi-lg-main">
<span class="bi-lg-tag">Achtung · Neue Regeln</span>
<h2 class="bi-lg-title" id="bi-lg-h">Neue Regeln für Kurzzeitmiete und möbliertes Vermieten.</h2>
<p class="bi-lg-lead"><strong>Unser Weihnachtsgeschenk an Sie:</strong> der kostenlose Leitfaden. Ohne E-Mail-Adresse. Einfach herunterladen.</p>
<a class="bi-lg-btn" href="{LEITFADEN_PDF}" download data-bi-lg-close>Leitfaden herunterladen (PDF) &raquo;</a>
<p class="bi-lg-fine">PDF, 3 Seiten · Stand 21.12.2026 · ersetzt keine Rechtsberatung</p>
<button class="bi-lg-skip" type="button" data-bi-lg-close>Nein danke</button>
</div>
<div class="bi-lg-teaser" aria-hidden="true">
<div class="bi-lg-page"><img data-src="/assets/leitfaden/teaser-seite1.jpg" width="827" height="1170" alt=""></div>
<div class="bi-lg-page bi-lg-page2"><img data-src="/assets/leitfaden/teaser-seite2.jpg" width="827" height="1170" alt=""></div>
</div>
</div>
</div>
<script src="/assets/leitfaden/leitfaden.js?v={LEITFADEN_VERSION}" defer></script>
'''


# ---------- Startseite ----------
def page_home():
    out = head("Buchert Immobilien – Der Mitte-Makler | Immobilienmakler Berlin-Mitte",
               "Matthias Buchert, Ihr Immobilienmakler in Berlin-Mitte. Wohnung kostenlos bewerten lassen, verkaufen oder kaufen. Über 15 Jahre Erfahrung im Verkauf.",
               "/")
    out = out.replace('<body>', '<body class="home">', 1)
    out += '''<div class="bgvideo" aria-hidden="true">
<video autoplay muted loop playsinline preload="metadata" poster="/assets/img/startseite-mitte-poster.jpg"><source src="/assets/video/startseite-mitte.mp4" type="video/mp4"></video>
<div class="bgvideo-shade"></div>
</div>
'''
    out += header()
    out += f'''<section class="hero hero-video" aria-labelledby="h1">
<div class="hero-panel"><div class="hero-inner">
{PORTRAIT}
<div class="hero-text">
<p class="kicker">Matthias Buchert</p>
<h1 id="h1">Der Mitte-Makler. <span class="h1-sub">Immobilienmakler in Berlin-Mitte</span></h1>
<div class="rule" aria-hidden="true"></div>
{choices()}
<p class="choices-note"><a href="{LEITFADEN_PDF}"{' data-bi-leitfaden' if LEITFADEN_POPUP_AN else ' target="_blank" rel="noopener"'}>Kostenloser Leitfaden: Möblierte Vermietung</a></p>
</div>
</div></div>
</section>
'''
    out += reviews_band()
    out += flow_section("/verkaufen/#bewertung")
    out += footer_bar()
    if LEITFADEN_POPUP_AN:
        out = out.replace('</head>', LEITFADEN_CSS + '\n</head>', 1)
        out = out.replace('</body>', LEITFADEN_POPUP + '</body>', 1)
    write("/", out)


# ---------- Verkaufen ----------
FAQ_SELL = [
    ("Wie bewerten Sie meine Wohnung?", "Wir vergleichen Ihre Wohnung mit tatsächlich erzielten Preisen ähnlicher Wohnungen in der Umgebung. Entscheidend sind Lage, Etage, Zustand, Ausstattung und die Situation der Eigentümergemeinschaft."),
    ("Was kostet die Bewertung?", "Nichts. Sie ist kostenlos und unverbindlich."),
    ("Wer bekommt meine Daten?", "Ihre Anfrage bearbeite ich persönlich. Sie wird an mein Geschäftspostfach übermittelt. Einzelheiten stehen in der Datenschutzerklärung."),
    ("Welche Unterlagen brauche ich für den Verkauf?", "In der Regel Grundbuchauszug, Teilungserklärung, Energieausweis, Wirtschaftspläne, Hausgeldabrechnungen und die letzten Protokolle der Eigentümerversammlung. Fehlendes beschaffen wir."),
    ("Kann ich eine vermietete Wohnung verkaufen?", "Ja. Der Mietvertrag geht auf den Käufer über. Das spricht vor allem Kapitalanleger an und beeinflusst Preis und Vermarktung. Mehr dazu: [Vermietete Wohnung verkaufen](/vermietete-wohnung-verkaufen/)"),
    ("Was kostet mich ein Makler?", "Beim Verkauf von Wohnungen an Privatkäufer teilen sich Käufer und Verkäufer die Provision in der Regel zu gleichen Teilen. Die genaue Höhe vereinbaren wir vor Beginn der Vermarktung schriftlich."),
    ("Muss ich auf den Gewinn Steuern zahlen?", "Wurde die Wohnung innerhalb von zehn Jahren nach dem Kauf verkauft und nicht selbst genutzt, kann der Gewinn steuerpflichtig sein. Bei Eigennutzung gelten Ausnahmen. Lassen Sie den Einzelfall von Ihrem Steuerberater prüfen."),
]

STACK = [
    ("Unterlagen-Service", "Teilungserklärung, Wirtschaftsplan, Protokolle und Energieausweis fordern wir bei Hausverwaltung und Ämtern an."),
    ("Vermarktung", "Bestmögliche Anbindung an alle relevanten Immobilien-Marktplätze."),
    ("Exposé und Fotos", "Fotos vom professionellen Fotografen und ein hochwertiges Exposé, das Ihre Wohnung von ihrer besten Seite zeigt."),
    ("Geprüfte Interessenten", "Wir führen die Besichtigungen und prüfen die Finanzierung vorab."),
    ("Wöchentlicher Bericht", "Anfragen, Besichtigungen und ihre Bedeutung für den Preis."),
    ("Begleitung bis zum Notar", "Wir koordinieren Käufer, Notar und Hausverwaltung bis zur Schlüsselübergabe."),
]

DISTRICTS = [("Mitte", "/wohnung-verkaufen-berlin-mitte/")]


def areas_html():
    return '<div class="areas">' + "".join(f'<a class="area" href="{u}"><strong>{n}</strong><span>Wohnung verkaufen &gt;&gt;</span></a>' for n, u in DISTRICTS) + "</div>"


def photo_body(out):
    """Fester Hintergrund (Dächer in Mitte) für Verkaufen und Kaufen."""
    return out.replace("<body>", '<body class="photo">\n<div class="bgphoto" aria-hidden="true"></div>', 1)


def miete_felder(p):
    """Zusatzfelder auf /verkaufen/, sichtbar nur mit ?nutzung=vermietet, also von der Seite „Vermietete Wohnung“ aus (site.js, data-miete)."""
    def f(name, label, ph, extra="", hint=""):
        h = f' <span>{hint}</span>' if hint else ""
        return f'<div class="field"><label for="{p}-{name}">{label}{h}</label><input id="{p}-{name}" name="{name}" type="text" inputmode="decimal" placeholder="{ph}" maxlength="20"{extra}></div>'
    pflicht = " data-miete-pflicht"
    return f'''<div class="reveal-field miete-box" data-miete><div>
<input type="hidden" name="nutzung" value="Vermietet" disabled>
<p class="miete-h">Angaben zur Vermietung</p>
<div class="row2">{f("kaltmiete", "Nettokaltmiete im Monat in € *", "z. B. 950", pflicht)}{f("hausgeld", "Hausgeld im Monat in € *", "z. B. 320", pflicht)}</div>
<div class="row2">{f("nicht_umlagefaehig", "Davon nicht umlagefähig in €", "z. B. 110")}{f("vermietet_seit", "Vermietet seit (Jahr)", "z. B. 2016")}</div>
<p class="note">Ungefähre Werte genügen. Das Hausgeld steht in Ihrem Wirtschaftsplan.</p>
</div></div>'''


def digital_form(lp=False):
    p = "v"
    if lp:
        nxt = "Weiter &gt;&gt;"
        def chips(name, items, cls=""):
            return f'<div class="chips{cls}" role="radiogroup">' + "".join(
                f'<label class="chip"><input type="radio" name="{name}" value="{esc(v)}"><span>{l}</span></label>' for v, l in items) + '</div>'
        return f'''<form data-clarity-mask="True" class="panel lp-panel" id="bewertung-form" data-auswahl="digital" method="post" action="/anfrage.php" data-steps novalidate>
<input type="hidden" name="typ" value="verkauf">
{HIDDEN.format(p=p)}
<div class="panel-head"><h3 data-step-title>Wie viele Zimmer hat Ihre Wohnung?</h3><span class="progress-label" data-step-label>Schritt 1 von 5</span></div>
<div class="progress" aria-hidden="true"><span data-progress></span></div>
<div class="errors" role="alert" data-errors hidden></div>

<fieldset class="step active" data-title="Wie viele Zimmer hat Ihre Wohnung?" data-autonext>
<legend>1. Zimmer</legend>
<div class="options options-grid">
{opt("zimmer", "1 Zimmer", "1 Zimmer")}
{opt("zimmer", "2 Zimmer", "2 Zimmer")}
{opt("zimmer", "3 Zimmer", "3 Zimmer")}
{opt("zimmer", "4 Zimmer oder mehr", "4 oder mehr")}
</div>
{stepnav(label=nxt)}
</fieldset>

<fieldset class="step" data-title="Größe und Baujahr">
<legend>2. Wohnung</legend>
<div class="field"><label for="v-flaeche">Wohnfläche in m² *</label><input id="v-flaeche" name="flaeche" type="text" inputmode="numeric" placeholder="z. B. 72" required></div>
<div class="field"><p class="label">Baujahr des Hauses</p>{chips("baujahr", [("Altbau bis 1918", "Altbau bis 1918"), ("1919 bis 1949", "1919–1949"), ("1950 bis 1989", "1950–1989"), ("1990 bis 2009", "1990–2009"), ("Ab 2010", "ab 2010"), ("Weiß ich nicht", "Weiß ich nicht")])}</div>
{stepnav(label=nxt)}
</fieldset>

<fieldset class="step" data-title="Zustand und Zeitpunkt">
<legend>3. Zustand und Zeitpunkt</legend>
<div class="field"><p class="label">Zustand</p>{chips("zustand", [("Neuwertig oder frisch saniert", "Neuwertig"), ("Gepflegt", "Gepflegt"), ("Renovierungsbedürftig", "Renovierungsbedürftig")])}</div>
<p class="label">Wann planen Sie den Verkauf? *</p>
<div class="options">
{opt("zeitpunkt", "In den nächsten 3 Monaten", "In den nächsten 3 Monaten")}
{opt("zeitpunkt", "Innerhalb eines Jahres", "Innerhalb eines Jahres")}
{opt("zeitpunkt", "Zunächst nur den Wert erfahren", "Zunächst nur den Wert erfahren")}
</div>
{stepnav(label=nxt)}
</fieldset>

<fieldset class="step" data-title="Wo liegt Ihre Wohnung?">
<legend>4. Adresse</legend>
<div class="field"><label for="v-adresse">Adresse der Wohnung *</label><input id="v-adresse" name="adresse" type="text" autocomplete="off" placeholder="Straße, Hausnummer, PLZ" required minlength="6"></div>
{stepnav(label=nxt)}
</fieldset>

<fieldset class="step" data-title="Wohin darf ich die Bewertung schicken?">
<legend>5. Kontakt</legend>
{contact_choice(p)}
{consent(p, "zur Erstellung der Bewertung")}
{stepnav(True, "Bewertung kostenlos anfordern")}
<p class="note">* Pflichtfeld. Sie erhalten Ihre Bewertung innerhalb von 24 Stunden. Ich bearbeite jede Anfrage persönlich.</p>
</fieldset>
</form>
<p class="lp-micro"><span>Kostenlos</span><span>Persönlich bearbeitet</span></p>'''
    return f'''<form data-clarity-mask="True" class="panel" id="bewertung-form" data-auswahl="digital" method="post" action="/anfrage.php" data-steps novalidate>
<input type="hidden" name="typ" value="verkauf">
{HIDDEN.format(p=p)}
<div class="panel-head"><h3 data-step-title>Wie groß ist Ihre Wohnung?</h3><span class="progress-label" data-step-label>Schritt 1 von 4</span></div>
<div class="progress" aria-hidden="true"><span data-progress></span></div>
<div class="errors" role="alert" data-errors hidden></div>

<fieldset class="step active" data-title="Wie groß ist Ihre Wohnung?">
<legend>1. Wohnung</legend>
<div class="row2">
<div class="field"><label for="v-zimmer">Zimmer</label><input id="v-zimmer" name="zimmer" type="text" inputmode="decimal" placeholder="z. B. 2,5"></div>
<div class="field"><label for="v-flaeche">Wohnfläche m² *</label><input id="v-flaeche" name="flaeche" type="text" inputmode="numeric" placeholder="z. B. 72" required></div>
</div>
<div class="field"><label for="v-baujahr">Baujahr des Hauses</label><select id="v-baujahr" name="baujahr"><option value="">Bitte wählen</option><option>Altbau bis 1918</option><option>1919 bis 1949</option><option>1950 bis 1989</option><option>1990 bis 2009</option><option>Ab 2010</option><option>Weiß ich nicht</option></select></div>
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Zustand der Wohnung">
<legend>2. Zustand</legend>
<div class="field"><label for="v-zustand">Zustand</label><select id="v-zustand" name="zustand"><option value="">Bitte wählen</option><option>Neuwertig oder frisch saniert</option><option>Gepflegt</option><option>Renovierungsbedürftig</option></select></div>
{miete_felder(p)}
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Wann planen Sie den Verkauf?" data-autonext>
<legend>3. Zeitpunkt</legend>
<p class="label">Wann planen Sie den Verkauf?</p>
<div class="options">
{opt("zeitpunkt", "In den nächsten 3 Monaten", "In den nächsten 3 Monaten")}
{opt("zeitpunkt", "Innerhalb eines Jahres", "Innerhalb eines Jahres")}
{opt("zeitpunkt", "Zunächst nur den Wert erfahren", "Zunächst nur den Wert erfahren")}
</div>
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Fast fertig: Angaben bestätigen">
<legend>4. Adresse und Kontakt</legend>
<p class="small" style="color:#333">Bestätigen Sie Ihre Angaben, damit die Bewertung exakt zu Ihrer Wohnung passt. Für Rückfragen und Ihre Bewertung genügt mir ein Kontaktweg.</p>
<div class="field"><label for="v-adresse">Adresse der Wohnung *</label><input id="v-adresse" name="adresse" type="text" autocomplete="street-address" placeholder="Straße, Hausnummer, PLZ" required></div>
{contact_choice(p)}
{consent(p, "zur Erstellung der Bewertung")}
{stepnav(True, "Angaben bestätigen &gt;&gt;")}
<p class="note">* Pflichtfeld. Ihre Anfrage bearbeitet Matthias Buchert persönlich.</p>
</fieldset>
</form>'''


def termin_form():
    """Telefontermin statt Online-Formular: nächste 3 Werktage (site.js füllt sie), Tageszeit oder Uhrzeit, dann Kontakt."""
    zeiten = "".join(f'<option value="{h:02d}:{m}">{h}:{m}</option>' for h in range(8, 20) for m in ("00", "30"))
    return f'''<form data-clarity-mask="True" class="panel lp-panel" id="termin-form" method="post" action="/anfrage.php" data-steps data-auswahl="telefon" novalidate>
<input type="hidden" name="typ" value="termin">
{HIDDEN.format(p="t")}
<div class="panel-head"><h3 data-step-title>Wann darf ich Sie anrufen?</h3><span class="progress-label" data-step-label>Schritt 1 von 2</span></div>
<div class="progress" aria-hidden="true"><span data-progress></span></div>
<div class="errors" role="alert" data-errors hidden></div>

<fieldset class="step active" data-title="Wann darf ich Sie anrufen?">
<legend>1. Termin</legend>
<div class="gruppe"><p class="label" id="t-tag">Tag *</p><div class="options tage" role="radiogroup" aria-labelledby="t-tag" data-tage></div></div>
<div class="gruppe"><p class="label">Uhrzeit *</p>
<div class="options tageszeit">
{opt("tageszeit", "Vormittag", "Vormittag", "radio", "8 bis 12 Uhr")}
{opt("tageszeit", "Nachmittag", "Nachmittag", "radio", "12 bis 20 Uhr")}
{opt("tageszeit", "Uhrzeit", "Genaue Uhrzeit wählen")}
</div></div>
<div class="field" data-termin-zeit hidden><label for="t-zeit">Ihre Wunschzeit *</label><select id="t-zeit" name="uhrzeit" required disabled><option value="">Bitte wählen</option>{zeiten}</select></div>
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Unter welcher Nummer erreiche ich Sie?">
<legend>2. Kontakt</legend>
<p class="termin-text" data-termin-text></p>
<div class="field"><label for="t-name">Ihr Name *</label><input id="t-name" name="name" type="text" autocomplete="name" placeholder="Nachname genügt" required minlength="2" data-kurzname></div>
<div class="field"><label for="t-tel">Telefonnummer *</label><input id="t-tel" name="telefon" type="tel" autocomplete="tel" placeholder="z. B. 0170 1234567" required pattern="[0-9+ ()/\\-]{{6,}}"></div>
<div class="field"><label for="t-email">E-Mail-Adresse <span>freiwillig, für die Terminbestätigung</span></label><input id="t-email" name="email" type="email" autocomplete="email" placeholder="name@beispiel.de"></div>
{consent("t", "zur Bearbeitung meiner Anfrage")}
{stepnav(True, "Telefontermin vereinbaren")}
<p class="note">* Pflichtfeld. Ich rufe Sie persönlich an.</p>
</fieldset>
</form>'''


def sell_form(lp=False):
    """Erst die Wahl: digital oder Telefontermin. site.js öffnet danach das passende Formular. Ohne JavaScript erscheint das digitale."""
    return f'''<div class="wahl-box" data-wahl-box>
<div class="panel wahl" data-wahl>
<div class="panel-head"><h3 tabindex="-1">Wie möchten Sie starten?</h3></div>
<button class="wahl-btn" type="button" data-wahl-zu="digital"><strong>Jetzt digital</strong><span>{"5" if lp else "4"} kurze Schritte, dauert etwa 2 Minuten</span></button>
<button class="wahl-btn" type="button" data-wahl-zu="telefon"><strong>Telefontermin vereinbaren</strong><span>Ich rufe Sie an und wir besprechen alles persönlich</span></button>
</div>
{digital_form(lp)}
{termin_form()}
</div>'''


def page_sell():
    path = "/verkaufen/"
    url = DOMAIN + path
    service = {"@type": "Service", "@id": url + "#leistung", "name": "Wohnungsverkauf und kostenlose Wohnungsbewertung in Berlin", "serviceType": "Immobilienvermittlung", "provider": {"@id": DOMAIN + "/#organisation"}, "areaServed": ORG["areaServed"], "url": url}
    out = head("Wohnung verkaufen in Berlin-Mitte | Buchert Immobilien",
               "Kostenlose, marktgerechte Wohnungsbewertung in vier Schritten. Matthias Buchert verkauft Eigentumswohnungen in Berlin-Mitte. Über 15 Jahre Erfahrung.",
               path, [service, faq_schema(url, FAQ_SELL), crumbs_schema([("Startseite", "/"), ("Verkaufen", path)])])
    out = photo_body(out)
    out += header("verkaufen")
    out += f'''<section class="band" id="bewertung" aria-labelledby="h1">
<div class="wrap section lp-grid sell-grid" style="padding-bottom:88px">
<div class="stack lp-intro" style="gap:18px">
<p class="eyebrow">Bewertung I Marktwert</p>
<h1 id="h1">Was ist Ihre Wohnung wert?</h1>
<p>Sie erhalten eine persönliche, schriftliche Bewertung. Kostenlos und unverbindlich.</p>
<div><p class="lp-stars"><span class="lp-stars-i" aria-hidden="true">★★★★★</span> <strong>5,0</strong> von 5 bei Google</p><p class="lp-stars-q">{GOOGLE_ANZAHL} Bewertungen von {GOOGLE_ZEITRAUM}, Stand {GOOGLE_STAND}</p></div>
</div>
<div class="stack lp-more" style="gap:22px">
<p>Grundlage sind die tatsächlichen Verkaufspreise aus der Kaufpreissammlung des Gutachterausschusses, aktuelle Vergleichsangebote und unsere Erfahrung aus Berlin-Mitte.</p>
<a class="unsure" href="/verkaufen-oder-vermieten/"><span>Noch unentschlossen?</span><strong>Verkaufen oder vermieten: jetzt durchrechnen &gt;&gt;</strong></a>
</div>
<div class="lp-form">{sell_form()}</div>
</div>
</section>

<section class="section" aria-labelledby="warum-h">
<div class="wrap stack" style="gap:24px">
<h2 id="warum-h">Warum mit uns verkaufen?</h2>
<p class="lead">{INTRO_WIR}</p>
{values_html(VALUES_SELL)}
</div>
</section>

{reviews_html("v")}

<section class="section" id="kerngebiete" aria-labelledby="kg-h">
<div class="wrap stack" style="gap:28px">
<div class="stack" style="gap:12px;max-width:720px"><h2 id="kg-h">Unser Gebiet: Berlin-Mitte</h2><p>Hier leben wir, hier arbeiten wir, hier kennen wir die Käufer.</p></div>
{areas_html()}
</div>
</section>

<section class="band" id="rechner" style="margin-top:56px" aria-labelledby="nr-h">
<div class="wrap section formwrap" style="padding-bottom:80px">
<div class="stack">
<p class="eyebrow">Verkauf I Netto-Rechner</p>
<h2 id="nr-h">Was bleibt am Ende bei Ihnen?</h2>
<p>Der Verkaufspreis ist nicht der Betrag auf Ihrem Konto. Rechnen Sie nach, ohne Kontaktdaten.</p>
<p class="small muted">Orientierungsrechnung vor Steuern. Eine mögliche Steuerpflicht prüft Ihr Steuerberater. Der Provisionssatz ist ein Beispielwert.</p>
</div>
<div class="calc" data-calc="netto">
<div class="field"><label for="n-preis">Erwarteter Verkaufspreis in €</label><input id="n-preis" type="text" inputmode="numeric" value="450.000" data-in="preis"></div>
<div class="field"><label for="n-schuld">Restschuld bei der Bank in €</label><input id="n-schuld" type="text" inputmode="numeric" value="150.000" data-in="schuld"></div>
<div class="field"><label for="n-vfe">Vorfälligkeitsentschädigung in € (falls bekannt)</label><input id="n-vfe" type="text" inputmode="numeric" value="0" data-in="vfe"></div>
<div class="field"><label for="n-prov">Maklerprovision Verkäuferanteil in %</label><input id="n-prov" type="text" inputmode="decimal" value="3,57" data-in="prov"></div>
<div class="calc-result" aria-live="polite">
<div><span>Maklerprovision</span><span data-out="prov">− 16.065 €</span></div>
<div><span>Restschuld und Vorfälligkeit</span><span data-out="debt">− 150.000 €</span></div>
<div class="total"><strong>Verbleibt vor Steuern</strong><strong data-out="net">283.935 €</strong></div>
</div>
</div>
</div>
</section>

<section class="section" aria-labelledby="svc-h">
<div class="wrap stack" style="gap:32px">
<h2 id="svc-h" style="max-width:720px">Sie liefern drei Dinge. Den Rest erledigen wir.</h2>
<div class="cards">{"".join(f'<div class="card"><h3>{t}</h3><p>{x}</p></div>' for t, x in STACK)}</div>
</div>
</section>

{faq_html(FAQ_SELL, "Häufige Fragen zum Wohnungsverkauf in Berlin")}

<section class="dark cta" aria-label="Bewertung anfordern">
<div class="wrap"><h2>Was ist Ihre Wohnung heute wert? Finden wir es heraus.</h2><a class="btn btn-light" href="#bewertung">Wohnung bewerten &gt;&gt;</a></div>
</section>
'''
    out += footer_bar("#bewertung")
    write(path, out)


# ---------- Kaufen ----------
FAQ_BUY = [  # Links in Antworten: [Text](Ziel)
    ("Wie erfahre ich von neuen Angeboten?", "Über Ihr [Suchprofil](#suchprofil). Passende Wohnungen senden wir Ihnen direkt."),
    ("Brauche ich eine Finanzierungsbestätigung?", "Für die Besichtigung nicht zwingend. Bei ernsthaftem Kaufinteresse fragen Verkäufer in der Regel danach. Klären Sie Ihre Finanzierung deshalb früh. Gern helfen wir Ihnen, den richtigen Finanzierungspartner zu finden. [Sprechen Sie uns dafür direkt an.](#kontakt)"),
    ("Wie läuft der Kauf ab?", "Besichtigung, Kaufangebot, Finanzierungszusage, Kaufvertragsentwurf vom Notar, Beurkundung, Zahlung des Kaufpreises und Schlüsselübergabe. Zwischen der notariellen Beurkundung und der Übergabe der Wohnung vergehen in der Regel 4 bis 8 Wochen. Wir begleiten Sie bei jedem Schritt."),
]


# ---------- Angebote in der Vermarktung ----------
# Pflege: neues Angebot hier eintragen (url = öffentliche Evernest-Angebotsseite), Foto als assets/img/angebote/<id>.webp ablegen, build.py ausführen.
# bezirk = einer der 12 Bezirke, ortsteil = Mitte / Prenzlauer Berg / Kreuzberg / … (für den Abgleich mit dem Suchprofil)
ANGEBOTE = [
    {"id": "schlegelstrasse", "url": "https://www.evernest.com/de/listing/4g97xWo5QOnYLe9ObAaCUd/",
     "titel": "Sanierter Altbau mit Balkon und Aufzug", "lage": "Mitte · Romantikerviertel",
     "bezirk": "Mitte", "ortsteil": "Mitte", "preis": 279900, "flaeche": "41,88", "zimmer": 1, "etage": "3. OG",
     "merkmale": ["Altbau 1910", "Balkon", "Aufzug"], "frei": "bezugsfrei"},
    {"id": "boeckhstrasse", "url": "https://www.evernest.com/de/listing/BPdVaHibkjANZEJYyrF4T/",
     "titel": "Altbauwohnung im Graefekiez", "lage": "Kreuzberg · Graefekiez",
     "bezirk": "Friedrichshain-Kreuzberg", "ortsteil": "Kreuzberg", "preis": 200000, "flaeche": "33", "zimmer": 1, "etage": "2. OG",
     "merkmale": ["Altbau 1900", "Südlage", "Holzdielen"], "frei": "bezugsfrei"},
]


def angebot_bild(a):
    f = f"/assets/img/angebote/{a['id']}.webp"
    if os.path.exists(SITE + f):
        return f'<img src="{f}" alt="{esc(a["titel"])}, {esc(a["lage"])}" loading="lazy" width="1200" height="900">'
    return '<span class="offer-ph">Foto folgt</span>'


def angebot_karte(a):
    preis = f'{a["preis"]:,.0f} €'.replace(",", ".")
    zi = "1 Zimmer" if a["zimmer"] == 1 else f'{a["zimmer"]} Zimmer'
    tags = "".join(f"<li>{esc(m)}</li>" for m in a["merkmale"])
    return f'''<a class="offer" href="{a["url"]}" target="_blank" rel="noopener">
<div class="offer-img">{angebot_bild(a)}</div>
<div class="offer-body"><p class="offer-lage">{esc(a["lage"])}</p><h3>{esc(a["titel"])}</h3>
<p class="offer-facts">{zi} · ca. {a["flaeche"]} m² · {a["etage"]}</p><ul class="offer-tags">{tags}</ul>
<p class="offer-price">{preis}<span>Exposé ansehen &gt;&gt;</span></p></div></a>'''


def angebote_json():
    os.makedirs(SITE + "/assets/data", exist_ok=True)
    for datei, karte in (("angebote.json", angebot_karte), ("angebote-en.json", lambda a: en.fragment(angebot_karte(a), "/kaufen/"))):
        out = []
        for a in ANGEBOTE:
            d = {k: a[k] for k in ("id", "bezirk", "ortsteil", "preis", "zimmer")}
            d["html"] = karte(a)
            out.append(d)
        with open(SITE + "/assets/data/" + datei, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False)


# ---------- Bezirkskarte (Suchprofil) ----------
BEZ_LABEL = {  # Kartenbeschriftung: Zeilen, x, y (im 1000er-Raster der Karte)
    "Mitte": (["Mitte"], 400, 335),
    "Friedrichshain-Kreuzberg": (["F’hain-", "Kreuzberg"], 524, 420),
    "Pankow": (["Pankow"], 517, 189),
    "Charlottenburg-Wilmersdorf": (["Charlotten-", "burg-", "Wilmersdorf"], 272, 420),
    "Spandau": (["Spandau"], 110, 360),
    "Steglitz-Zehlendorf": (["Steglitz-", "Zehlendorf"], 235, 600),
    "Tempelhof-Schöneberg": (["Tempelhof-", "Schöneberg"], 432, 610),
    "Neukölln": (["Neukölln"], 560, 650),
    "Treptow-Köpenick": (["Treptow-", "Köpenick"], 799, 631),
    "Marzahn-Hellersdorf": (["Marzahn-", "Hellersdorf"], 765, 330),
    "Lichtenberg": (["Lichten-", "berg"], 628, 372),
    "Reinickendorf": (["Reinickendorf"], 297, 171),
}
BEZ_ORDER = ["Charlottenburg-Wilmersdorf", "Friedrichshain-Kreuzberg", "Lichtenberg", "Marzahn-Hellersdorf",
             "Neukölln", "Pankow", "Reinickendorf", "Spandau", "Steglitz-Zehlendorf",
             "Tempelhof-Schöneberg", "Treptow-Köpenick"]


def bezirk_map():
    geo = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bezirke-svg.json"), encoding="utf-8"))
    paths, labels = [], []
    for b in geo["b"]:
        paths.append(f'<path data-b="{esc(b["name"])}" d="{b["d"]}"><title>{esc(b["name"])}</title></path>')
        lines, lx, ly = BEZ_LABEL.get(b["name"], ([b["name"]], b["lx"], b["ly"]))
        y0 = ly - (len(lines) - 1) * 12
        tsp = "".join(f'<tspan x="{lx}" y="{y0 + i * 24}">{esc(t)}</tspan>' for i, t in enumerate(lines))
        sm = ' class="sm"' if b["name"] == "Friedrichshain-Kreuzberg" else ""
        labels.append(f'<text data-l="{esc(b["name"])}"{sm}>{tsp}</text>')
    checks = "\n".join(opt("bezirke[]", n, n.replace("-", "-<wbr>"), "checkbox") for n in BEZ_ORDER)
    return f'''<details class="more" data-more>
<summary class="more-tile"><span>Weitere Bezirke<small data-more-label>Auf der Karte wählen</small></span></summary>
<div class="more-panel" data-more-panel>
<div class="more-box" role="dialog" aria-modal="true" aria-labelledby="more-h">
<div class="more-head"><div><p class="eyebrow">Kauf I Lage</p><h3 id="more-h">Wo in Berlin suchen Sie?</h3></div><button type="button" class="more-x" data-more-close aria-label="Karte schließen">&times;</button></div>
<p class="small muted more-hint">Tippen Sie auf einen oder mehrere Bezirke.</p>
<svg class="bmap" viewBox="0 0 {geo["w"]} {geo["h"]}" aria-hidden="true" focusable="false"><g class="bmap-areas">{"".join(paths)}</g><g class="bmap-labels">{"".join(labels)}</g></svg>
<div class="options grid3 more-list">
{checks}
</div>
<div class="more-foot"><button type="button" class="btn" data-more-close>Auswahl übernehmen</button></div>
</div>
</div>
</details>'''


def buy_form():
    p = "k"
    return f'''<form data-clarity-mask="True" class="panel" id="suchprofil-form" method="post" action="/anfrage.php" data-steps novalidate>
<input type="hidden" name="typ" value="kauf">
{HIDDEN.format(p=p)}
<div class="panel-head"><h3 data-step-title>Wo suchen Sie?</h3><span class="progress-label" data-step-label>Schritt 1 von 5</span></div>
<div class="progress" aria-hidden="true"><span data-progress></span></div>
<div class="errors" role="alert" data-errors hidden></div>

<fieldset class="step active" data-title="Wo suchen Sie?" data-min-checked="bezirke[]">
<legend>1. Lage</legend>
<p class="label">Bezirke (Mehrfachauswahl)</p>
<div class="options grid2">
{opt("bezirke[]", "Mitte", "Mitte", "checkbox")}
{opt("bezirke[]", "Prenzlauer Berg", "Prenzlauer Berg", "checkbox")}
{opt("bezirke[]", "Kreuzberg", "Kreuzberg", "checkbox")}
</div>
{bezirk_map()}
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Was suchen Sie?">
<legend>2. Wohnung</legend>
<div class="row2">
<div class="field"><label for="k-zimmer">Zimmer ab</label><select id="k-zimmer" name="zimmer"><option>1</option><option selected>2</option><option>3</option><option>4 und mehr</option></select></div>
<div class="field"><label for="k-flaeche">Wohnfläche ab m²</label><input id="k-flaeche" name="flaeche" type="text" inputmode="numeric" placeholder="z. B. 60"></div>
</div>
<div class="field"><label for="k-wuensche">Wünsche (optional)</label><input id="k-wuensche" name="wuensche" type="text" placeholder="z. B. Altbau, Balkon, Aufzug"></div>
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Budget und Finanzierung">
<legend>3. Budget und Finanzierung</legend>
<div class="field"><label for="k-budget">Kaufpreis bis € *</label><input id="k-budget" name="budget" type="text" inputmode="numeric" placeholder="z. B. 650.000" required></div>
<div class="field"><label for="k-fin">Finanzierung</label><select id="k-fin" name="finanzierung"><option value="">Bitte wählen</option><option>Finanzierungsbestätigung liegt vor</option><option>Finanzierung in Klärung</option><option>Kauf ohne Finanzierung</option><option>Bitte um Beratung</option></select></div>
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Ihr Umzugszeitpunkt" data-autonext>
<legend>4. Umzugszeitpunkt</legend>
<p class="label">Wann möchten Sie einziehen?</p>
<div class="options">
{opt("umzug", "So schnell wie möglich", "So schnell wie möglich")}
{opt("umzug", "In 3 bis 6 Monaten", "In 3 bis 6 Monaten")}
{opt("umzug", "In 6 bis 12 Monaten", "In 6 bis 12 Monaten")}
{opt("umzug", "In mehr als 12 Monaten", "In mehr als 12 Monaten")}
{opt("umzug", "Kein Einzug geplant (Kapitalanlage)", "Kein Einzug geplant (Kapitalanlage)")}
</div>
{stepnav()}
</fieldset>

<fieldset class="step" data-title="Angaben bestätigen">
<legend>5. Bestätigung</legend>
<p class="small" style="color:#333">Bestätigen Sie Ihre Angaben. Passende Angebote erhalten Sie per E-Mail. Rückfragen zu Ihrem Suchprofil klären wir telefonisch.</p>
{contact_fields(p, "für passende Angebote", "für Rückfragen")}
{consent(p, "zur Suche passender Wohnungen")}
{stepnav(True, "Suchprofil anlegen &gt;&gt;")}
<p class="note">* Pflichtfeld. Ihre Anfrage bearbeitet Matthias Buchert persönlich.</p>
</fieldset>
</form>'''


def page_buy():
    path = "/kaufen/"
    url = DOMAIN + path
    out = head("Wohnung kaufen in Berlin-Mitte | Buchert Immobilien",
               "Wohnung kaufen in Berlin-Mitte: Suchprofil anlegen und passende Angebote direkt erhalten, teilweise schon vor dem Onlinegang. Mit Kaufnebenkosten-Rechner.",
               path, [faq_schema(url, FAQ_BUY), crumbs_schema([("Startseite", "/"), ("Kaufen", path)])])
    out = photo_body(out)
    out += header("kaufen")
    out += f'''<section class="band" id="suchprofil" aria-labelledby="h1">
<div class="wrap section formwrap" style="padding-bottom:88px">
<div class="stack" style="gap:22px">
<p class="eyebrow">Kauf I Suchprofil</p>
<h1 id="h1" style="font-size:clamp(40px,5vw,52px)">Ihre Wohnung im Zentrum Berlins.</h1>
<p>Gute Wohnungen im Zentrum Berlins sind schnell vergeben. Legen Sie Ihr Suchprofil an. Passende Angebote erhalten Sie direkt von uns, teilweise schon bevor sie online gehen.</p>
</div>
{buy_form()}
</div>
</section>

<section class="section" aria-labelledby="an-h">
<div class="wrap stack" style="gap:28px">
<p class="eyebrow">Kauf I Angebote</p>
<h2 id="an-h">Aktuell in der Vermarktung</h2>
<div class="offers">{"".join(angebot_karte(a) for a in ANGEBOTE)}</div>
<p class="small muted">Weitere Wohnungen bieten wir vorab unseren Suchkunden an. <a href="#suchprofil">Suchprofil anlegen</a></p>
</div>
</section>

{reviews_html("k")}

<section class="section" aria-labelledby="um-h">
<div class="wrap stack" style="gap:24px">
<p class="eyebrow">Ihr Partner I Über mich</p>
<h2 id="um-h">Erfahrung, Netzwerk, Klartext.</h2>
<p class="lead">{INTRO}</p>
{values_html(VALUES_BUY)}
</div>
</section>

<section class="section" aria-labelledby="km-h">
<div class="wrap stack" style="gap:32px">
<h2 id="km-h">Kaufen mit dem Mitte-Makler</h2>
<div class="cards">
<div class="card"><h3>Lagekenntnis</h3><p>Wir kennen Häuser, Straßen und Mikrolagen in Berlin-Mitte.</p></div>
<div class="card"><h3>Vollständige Unterlagen</h3><p>Teilungserklärung, Protokolle, Wirtschaftsplan und Energieausweis erhalten Sie vor Ihrer Kaufentscheidung.</p></div>
<div class="card"><h3>Netzwerk</h3><p>Über unser Netzwerk erfahren Sie früh von neuen Angeboten.</p></div>
</div>
</div>
</section>

<section class="band" style="margin-top:56px" aria-labelledby="nk-h">
<div class="wrap section formwrap" style="padding-bottom:80px">
<div class="stack">
<p class="eyebrow">Kauf I Nebenkosten</p>
<h2 id="nk-h">Was kostet der Kauf zusätzlich?</h2>
<p>Zum Kaufpreis kommen Steuer, Notar und Grundbuch. Rechnen Sie nach, ohne Kontaktdaten.</p>
<p class="small muted">Orientierungsrechnung. Grunderwerbsteuer Berlin 6,0 %, Notar und Grundbuch als Schätzwert rund 2 %. Der Provisionssatz ist ein Beispielwert.</p>
</div>
<div class="calc" data-calc="neben">
<div class="field"><label for="kn-preis">Kaufpreis in €</label><input id="kn-preis" type="text" inputmode="numeric" value="500.000" data-in="preis"></div>
<div class="field"><label for="kn-prov">Maklerprovision Käuferanteil in %</label><input id="kn-prov" type="text" inputmode="decimal" value="3,57" data-in="prov"></div>
<div class="calc-result" aria-live="polite">
<div><span>Grunderwerbsteuer 6,0 %</span><span data-out="grest">30.000 €</span></div>
<div><span>Notar und Grundbuch ca. 2 %</span><span data-out="notar">10.000 €</span></div>
<div><span>Maklerprovision</span><span data-out="prov">17.850 €</span></div>
<div class="total"><strong>Nebenkosten gesamt</strong><strong data-out="total">57.850 €</strong></div>
</div>
</div>
</div>
</section>

{faq_html(FAQ_BUY, "Häufige Fragen zum Wohnungskauf in Berlin")}
{contact_modal()}

<section class="dark cta" aria-label="Suchprofil anlegen">
<div class="wrap"><h2>Die richtige Wohnung kommt selten zweimal.</h2><a class="btn btn-light" href="#suchprofil">Suchprofil anlegen &gt;&gt;</a></div>
</section>
'''
    out += FOOTER
    write(path, out)


# ---------- Bezirksseiten ----------
DIST = {
    "mitte": {
        "path": "/wohnung-verkaufen-berlin-mitte/",
        "name": "Berlin-Mitte",
        "short": "Mitte",
        "title": "Immobilienmakler Berlin-Mitte: Marktbericht & Wohnung verkaufen",
        "desc": "Matthias Buchert, Makler in Berlin-Mitte: Marktbericht mit Kaufpreisen 2021 bis 2025, kostenlose Wohnungsbewertung und Begleitung bis zum Notar.",
        "lead": "Mitte ist mein Lebensmittelpunkt und unser Spezialgebiet. Wir bewerten Ihre Wohnung auf Basis tatsächlicher Verkäufe in Ihrer Nachbarschaft und begleiten den Verkauf bis zur Schlüsselübergabe.",
        "kieze": "Spandauer Vorstadt, Rosenthaler Vorstadt, Friedrich-Wilhelm-Stadt und die Gegend um den Arkonaplatz",
        "points": [
            ("Altbau und Neubau", "In Mitte stehen Gründerzeithäuser neben Neubauten der letzten Jahrzehnte. Baujahr, Sanierungsstand und Ausstattung führen zu deutlichen Preisunterschieden auf engem Raum."),
            ("Mikrolage", "Ruhige Seitenstraße oder Hauptverkehrsstraße, Vorderhaus oder Hinterhaus, Blick in den Hof oder auf die Straße: In Mitte entscheiden oft einzelne Meter über den Preis."),
            ("Hausgemeinschaft", "Höhe der Instandhaltungsrücklage, anstehende Sanierungen und Beschlüsse der Eigentümerversammlung prüfen Käufer genau. Wir bereiten diese Unterlagen vorab auf."),
        ],
        "faq": [
            ("Was kostet eine Eigentumswohnung in Berlin-Mitte pro Quadratmeter?", "2025 lag der mittlere Kaufpreis für Eigentumswohnungen im Ortsteil Mitte bei 9.374 €/m² Wohnfläche, bei 779 Verkäufen. Das ist das höchste Preisniveau Berlins. Bezugsfreie Altbauwohnungen (bis Baujahr 1919) wurden in der Berliner Innenstadt zwischen 4.346 und 7.920 €/m² verkauft. Quelle: Gutachterausschuss für Grundstückswerte in Berlin, Immobilienmarktbericht 2025/2026. Für Ihre Wohnung erstellen wir eine eigene Bewertung."),
            ("Wie hat sich der Wohnungsmarkt in Mitte seit 2021 entwickelt?", "Nach einem Hoch 2022 mit 7.446 €/m² sanken mit der Zinswende die Verkaufszahlen deutlich, von 662 Verkäufen 2021 auf 391 im Jahr 2023. Die Preise gaben nur leicht nach. 2025 belebte sich der Markt: 779 Verkäufe und ein mittlerer Kaufpreis von 9.374 €/m². Quelle: Gutachterausschuss für Grundstückswerte in Berlin."),
            ("Verkauft sich eine Wohnung in Mitte vermietet oder bezugsfrei besser?", "Bezugsfrei erzielt in der Regel deutlich mehr. Bei Altbauwohnungen in der Berliner Innenstadt lag der mittlere Kaufpreis 2025 bezugsfrei bei 6.082 €/m², vermietet bei 4.270 €/m². Ob sich ein Verkauf erst nach Auszug lohnt, prüfen wir mit Ihnen im Einzelfall. Mehr dazu: [Vermietete Wohnung verkaufen](/vermietete-wohnung-verkaufen/)"),
            ("Wie lange dauert der Verkauf einer Wohnung in Mitte?", "Das hängt vor allem vom Angebotspreis ab. Mit einem Preis auf Marktniveau ist eine Vermarktung in wenigen Monaten realistisch. Ein zu hoher Einstiegspreis verlängert die Vermarktung meist deutlich."),
            ("Lohnt sich eine Renovierung vor dem Verkauf?", "Oft nicht im großen Stil. Kleine Maßnahmen wie Streichen, Reparaturen und gutes Licht für die Fotos lohnen sich fast immer. Größere Investitionen prüfen wir vorab mit Ihnen."),
            ("Warum ein Makler, der selbst in Mitte lebt?", "Weil der Preis einer Wohnung in Mitte oft an Details hängt, die man nur vor Ort kennt: ruhige oder laute Straßenseite, Vorderhaus oder Hinterhof, der Zustand des Hauses und die Pläne der Eigentümergemeinschaft. Matthias Buchert lebt und arbeitet in Mitte und bewertet jede Wohnung mit diesem Wissen."),
        ],
    },
}


def page_district(key):
    d = DIST[key]
    path = d["path"]
    url = DOMAIN + path
    service = {"@type": "Service", "@id": url + "#leistung", "name": f"Wohnung verkaufen in {d['name']}", "serviceType": "Immobilienvermittlung", "provider": {"@id": DOMAIN + "/#organisation"}, "areaServed": {"@type": "Place", "name": d["name"] if d["name"].startswith("Berlin") else "Berlin-" + d["name"]}, "url": url}
    extra = []
    out = head(d["title"], d["desc"], path, extra + [service, faq_schema(url, d["faq"]), crumbs_schema([("Startseite", "/"), ("Verkaufen", "/verkaufen/"), (f"Wohnung verkaufen in {d['short']}", path)])])
    out += header("verkaufen")
    others = "".join(f'<a class="area" href="{u}"><strong>{n}</strong><span>Wohnung verkaufen &gt;&gt;</span></a>' for n, u in DISTRICTS if u != path)
    out += f'''<section class="hero compact" aria-labelledby="h1">
<div class="hero-panel solo"><div class="hero-inner">
{PORTRAIT}
<div class="hero-text">
<nav class="breadcrumb" aria-label="Brotkrumen" style="color:#BFBFBF;padding-top:0"><a href="/" style="color:#BFBFBF">Startseite</a> / <a href="/verkaufen/" style="color:#BFBFBF">Verkaufen</a> / {d["short"]}</nav>
<h1 id="h1" style="font-size:clamp(40px,5vw,60px)">Immobilienmakler in {d["name"]}</h1>
<div class="rule" aria-hidden="true"></div>
<p style="color:#E2E2E2">{d["lead"]}</p>
<a class="btn btn-light" href="/verkaufen/#bewertung" style="align-self:flex-start">Wohnung kostenlos bewerten &gt;&gt;</a>
</div>
</div></div>

</section>

{kiez_html() if key == "mitte" else ""}{markt_html() if key == "mitte" else ""}{trend_html() if key == "mitte" else ""}<section class="section" aria-labelledby="preis-h">
<div class="wrap stack" style="gap:28px">
<p class="eyebrow">Marktwert I {d["short"]}</p>
<h2 id="preis-h">Was den Preis Ihrer Wohnung in {d["short"]} bestimmt</h2>
<p class="lead">Wir verkaufen Wohnungen unter anderem in {d["kieze"]}. Diese drei Punkte prüfen wir bei jeder Bewertung zuerst.</p>
<div class="cards">{"".join(f'<div class="card"><h3>{t}</h3><p>{x}</p></div>' for t, x in d["points"])}</div>
</div>
</section>

<section class="section" aria-labelledby="warum-h">
<div class="wrap stack" style="gap:24px">
<h2 id="warum-h">Warum mit uns verkaufen?</h2>
<p class="lead">{INTRO_WIR}</p>
{values_html(VALUES_SELL)}
</div>
</section>

{reviews_html("m")}

{faq_html(d["faq"], f"Häufige Fragen zu Immobilien in {d['short']}")}

<section class="dark cta" aria-label="Bewertung anfordern">
<div class="wrap"><h2>Was ist Ihre Wohnung in {d["short"]} heute wert?</h2><a class="btn btn-light" href="/verkaufen/#bewertung">Wohnung bewerten &gt;&gt;</a></div>
</section>
'''
    out += footer_bar()
    write(path, out)


# ---------- Ratgeber: Vermietete Wohnung verkaufen ----------
# Rechtsstand Dezember 2026: § 566, § 577, § 577a BGB; Kündigungsschutzklausel-Verordnung Berlin (01.10.2023 bis 30.09.2033).
VERMIETET_PATH = "/vermietete-wohnung-verkaufen/"
VERMIETET_FORM = "/verkaufen/?nutzung=vermietet#bewertung"
VERMIETET_WEGE = [
    ("Käufer: Kapitalanleger", "Vermietet verkaufen", "Der Mietvertrag läuft unverändert weiter. Käufer achten vor allem auf die Miete, die Rücklagen und den Zustand des Hauses. Sie müssen nicht auf einen Auszug warten."),
    ("Käufer: Ihr Mieter", "An Ihre Mieter verkaufen", "Wer schon in der Wohnung lebt, kennt sie gut. Ein Gespräch lohnt sich oft, bevor die Wohnung auf den Markt kommt. Wir klären vorab mit Ihnen, welcher Preis realistisch ist."),
    ("Käufer: Eigennutzer", "Bezugsfrei verkaufen", "Zieht der Mieter selbst aus oder einigen Sie sich freiwillig auf einen Auszug, erreichen Sie auch Eigennutzer. Der Preis liegt dann meist höher, dafür dauert es länger und es können Kosten entstehen."),
]
# Mietrecht-Abschnitt und Rechtsfragen erst zeigen, wenn ein Anwalt sie geprüft hat (Matthias, 22.12.2026)
VERMIETET_RECHT_GEPRUEFT = False
VERMIETET_RECHT = [
    ("Der Mietvertrag bleibt bestehen", "Der Käufer übernimmt den Mietvertrag mit allen Rechten und Pflichten (§ 566 BGB). Miete, Kaution und Vereinbarungen gelten weiter. Der Verkauf allein ist kein Kündigungsgrund."),
    ("Vorkaufsrecht prüfen", "Wurde das Haus erst nach dem Einzug Ihres Mieters in Eigentumswohnungen aufgeteilt, hat er beim ersten Verkauf in der Regel ein Vorkaufsrecht. Nach der vollständigen Mitteilung über den Kaufvertrag hat er zwei Monate Zeit (§§ 577, 469 BGB)."),
    ("Zehn Jahre Kündigungssperre", "Wurde die Wohnung während des laufenden Mietverhältnisses umgewandelt, können Käufer in Berlin erst zehn Jahre nach dem ersten Verkauf wegen Eigenbedarfs kündigen (§ 577a BGB). Für Eigennutzer ist das oft entscheidend."),
]
VERMIETET_UNTERLAGEN = [
    ("Zur Vermietung", ["Mietvertrag mit Nachträgen", "Aktuelle Miethöhe und letzte Erhöhungen", "Nachweis der Kaution", "Letzte Betriebskostenabrechnungen"]),
    ("Zur Wohnung", ["Grundbuchauszug", "Teilungserklärung mit Aufteilungsplan", "Grundriss und Wohnfläche", "Energieausweis"]),
    ("Zum Haus", ["Wirtschaftsplan und Hausgeldabrechnungen", "Stand der Erhaltungsrücklage", "Letzte Protokolle der Eigentümerversammlung"]),
]
FAQ_VERMIETET_RECHT = [
    ("Muss mein Mieter dem Verkauf zustimmen?", "Nein. Sie können Ihre Wohnung ohne Zustimmung des Mieters verkaufen. Besichtigungen müssen Sie aber rechtzeitig ankündigen und abstimmen. Ein offenes Gespräch zu Beginn macht den Ablauf für alle leichter."),
    ("Kann der Käufer wegen Eigenbedarfs kündigen?", "Das hängt davon ab, wann das Haus aufgeteilt wurde. Geschah das erst nach dem Einzug des Mieters, gilt in Berlin eine Sperrfrist von zehn Jahren ab dem ersten Verkauf. War die Wohnung schon vor dem Einzug eine Eigentumswohnung, gilt diese Sperrfrist nicht. Die übrigen Regeln zum Mieterschutz gelten immer. Lassen Sie den Einzelfall rechtlich prüfen."),
]
FAQ_VERMIETET = [
    ("Wie viel weniger bringt eine vermietete Wohnung?", "Bei Altbauwohnungen in der Berliner Innenstadt lag der mittlere Kaufpreis 2025 vermietet bei 4.270 €/m² und bezugsfrei bei 6.082 €/m². Das sind rund 30 % weniger. Quelle: Gutachterausschuss für Grundstückswerte in Berlin, Immobilienmarktbericht 2025/2026. Das sind Durchschnittswerte, Ihre Wohnung kann abweichen, je nach Miethöhe, Mietvertrag und Lage."),
    ("Sollte ich warten, bis die Wohnung frei ist?", "Das lässt sich nur mit Zahlen beantworten: möglicher Mehrpreis, Zeit bis zum Auszug, laufende Kosten und Steuern. Eine erste Orientierung gibt unser Rechner [Verkaufen oder vermieten](/verkaufen-oder-vermieten/)."),
]
if VERMIETET_RECHT_GEPRUEFT:
    FAQ_VERMIETET = FAQ_VERMIETET_RECHT + FAQ_VERMIETET


def page_vermietet():
    path, url, m = VERMIETET_PATH, DOMAIN + VERMIETET_PATH, MARKT
    abschlag = round((1 - m["altbau_vermietet"] / m["altbau_frei"]) * 100)
    service = {"@type": "Service", "@id": url + "#leistung", "name": "Vermietete Wohnung verkaufen in Berlin-Mitte", "serviceType": "Immobilienvermittlung", "provider": {"@id": DOMAIN + "/#organisation"}, "areaServed": {"@type": "Place", "name": "Berlin-Mitte"}, "url": url}
    out = head("Vermietete Wohnung verkaufen in Berlin-Mitte | Buchert Immobilien", "Vermietete Wohnung in Berlin-Mitte verkaufen: Was sie wert ist, " + ("was für Ihre Mieter gilt" if VERMIETET_RECHT_GEPRUEFT else "welche Wege es gibt") + " und welche Unterlagen Sie brauchen. Mit kostenloser Bewertung.", path,
               [service, faq_schema(url, FAQ_VERMIETET), crumbs_schema([("Startseite", "/"), ("Verkaufen", "/verkaufen/"), ("Vermietete Wohnung verkaufen", path)])])
    out = photo_body(out).replace('<body class="photo">', '<body class="photo vm">', 1)
    out += header("verkaufen").replace("/verkaufen/#bewertung", VERMIETET_FORM)
    wege = "".join(f'<li class="vm-weg" data-reveal style="--i:{i}"><span class="vm-nr" aria-hidden="true">{i + 1}</span><p class="vm-tag">{k}</p><h3>{t}</h3><p>{x}</p></li>' for i, (k, t, x) in enumerate(VERMIETET_WEGE))
    recht = "".join(f'<li><span class="lp-tl-dot">{i + 1}</span><div><h3>{t}</h3><p>{x}</p></div></li>' for i, (t, x) in enumerate(VERMIETET_RECHT))
    unterlagen = "".join(f'<div class="vm-liste" data-reveal style="--i:{i}"><h3>{t}</h3><ul>' + "".join(f'<li style="--k:{k}">{x}</li>' for k, x in enumerate(xs)) + '</ul></div>' for i, (t, xs) in enumerate(VERMIETET_UNTERLAGEN))
    recht_html = f'''<section class="section vm-recht" id="vm-recht" aria-labelledby="recht-h">
<div class="wrap vm-recht-g">
<div class="stack vm-recht-k" style="gap:20px">
<p class="eyebrow">Mietrecht I Das sollten Sie vorher wissen</p>
<h2 id="recht-h">Was für Ihre Mieter gilt</h2>
<p class="lead">Diese drei Punkte entscheiden oft darüber, wer Ihre Wohnung kauft. Lassen Sie sie am besten vor dem ersten Inserat anwaltlich klären.</p>
<p class="note">Stand: {MARKT_STAND}. Bitte beachten Sie den <a href="#hinweis">Hinweis am Ende der Seite</a>.</p>
</div>
<ol class="lp-tl" data-vm-tl>{recht}</ol>
</div>
</section>''' if VERMIETET_RECHT_GEPRUEFT else ""
    out += f'''<section class="vm-hero" aria-labelledby="h1">
<div class="wrap vm-hero-in">
<nav class="breadcrumb" aria-label="Brotkrumen"><a href="/">Startseite</a> / <a href="/verkaufen/">Verkaufen</a> / Vermietet</nav>
<h1 id="h1">Vermietete Wohnung verkaufen in Berlin-Mitte</h1>
<div class="rule" aria-hidden="true"></div>
<p class="vm-lead">Ja, Sie können Ihre Wohnung verkaufen, auch wenn sie vermietet ist. Der Mietvertrag geht auf den Käufer über. Wir sagen Ihnen ehrlich, was die Wohnung vermietet wert ist und ob sich Warten lohnt.</p>
<a class="btn btn-light" href="{VERMIETET_FORM}">Wohnung kostenlos bewerten &gt;&gt;</a>
<div class="vm-ich"><picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="Matthias Buchert"></picture><p><strong>Matthias Buchert</strong><span>Immobilienmakler in Berlin-Mitte</span></p></div>
</div>
</section>

<section class="section vm-wege" id="vm-wege" aria-labelledby="wege-h">
<div class="wrap stack" style="gap:28px">
<p class="eyebrow">Verkauf I Ihre Möglichkeiten</p>
<h2 id="wege-h">Drei Wege, Ihre vermietete Wohnung zu verkaufen</h2>
<p class="lead">Welcher Weg passt, hängt von Ihrem Mietvertrag, Ihrem Zeitplan und dem Preisunterschied ab.</p>
<ol class="vm-wege-l">{wege}</ol>
</div>
</section>

<section class="vm-wert" id="vm-wert" aria-labelledby="wert-h">
<div class="vm-scene" data-vm style="--hb:{m["altbau_vermietet"] / m["altbau_frei"]:.4f}">
<div class="vm-pin"><div class="wrap vm-pin-in">
<div class="vm-text">
<p class="eyebrow">Marktwert I Berliner Innenstadt {m["jahr"]}</p>
<h2 id="wert-h">Was ist meine vermietete Wohnung wert?</h2>
<p>Vermietete Wohnungen erzielen meist weniger als bezugsfreie. So groß war der Unterschied bei tatsächlich bezahlten Kaufpreisen für Altbauwohnungen bis Baujahr 1919.</p>
<p class="vm-diff" aria-hidden="true"><strong>−<span data-vm-n="c" data-end="{abschlag}">{abschlag}</span><small>%</small></strong><span>mittlerer Kaufpreis vermietet<br>gegenüber bezugsfrei</span></p>
</div>
<p class="vm-sr">Mittlerer Kaufpreis bezugsfrei {eur(m["altbau_frei"])} Euro pro Quadratmeter, vermietet {eur(m["altbau_vermietet"])} Euro pro Quadratmeter, also rund {abschlag} Prozent weniger.</p>
<div class="vm-chart" aria-hidden="true">
<div class="vm-col vm-col-a"><p class="vm-zahl"><span data-vm-n="a" data-end="{m["altbau_frei"]}">{eur(m["altbau_frei"])}</span><small>€/m²</small></p><i></i><b>Bezugsfrei</b></div>
<div class="vm-col vm-col-b"><div class="vm-luecke"></div><p class="vm-zahl"><span data-vm-n="b" data-end="{m["altbau_vermietet"]}">{eur(m["altbau_vermietet"])}</span><small>€/m²</small></p><i></i><b>Vermietet</b></div>
</div>
</div></div>
</div>
<div class="wrap vm-fazit">
<p><span class="vm-nur-mobil">Die Zahlen stammen aus tatsächlich bezahlten Kaufpreisen für Altbauwohnungen bis Baujahr 1919.</span> Das sind Durchschnittswerte, Ihre Wohnung kann abweichen. Entscheidend sind die aktuelle Miete, der Mietvertrag, die Lage und der Zustand des Hauses.</p>
<a class="btn btn-light" href="{VERMIETET_FORM}">Meinen Wert erfahren &gt;&gt;</a>
<p class="vm-src">Quelle: Gutachterausschuss für Grundstückswerte in Berlin, {m["bericht"]}, S. 67 (Stadtgebiet City, umgewandelte Altbauwohnungen bis 1919, bezugsfrei und vermietet).</p>
</div>
</section>

{recht_html}

<section class="section vm-unt" id="vm-unt" aria-labelledby="unt-h">
<div class="wrap stack" style="gap:28px">
<h2 id="unt-h">Diese Unterlagen brauchen Sie</h2>
<p class="lead">Fehlt etwas? Unterlagen von Hausverwaltung und Ämtern fordern wir für Sie an.</p>
<div class="vm-listen" tabindex="0" role="group" aria-label="Unterlagen">{unterlagen}</div>
</div>
</section>

<section class="section" aria-labelledby="warum-h">
<div class="wrap stack" style="gap:24px;padding-bottom:48px">
<h2 id="warum-h">Warum mit uns verkaufen?</h2>
<p class="lead">{INTRO_WIR}</p>
{values_html(VALUES_SELL)}
</div>
</section>

{reviews_html("vm")}

{faq_html(FAQ_VERMIETET, "Häufige Fragen zum Verkauf vermieteter Wohnungen")}

<section class="cta vm-cta" id="vm-cta" aria-label="Bewertung anfordern">
<div class="wrap"><h2>Was ist Ihre vermietete Wohnung heute wert?</h2><a class="btn btn-light" href="{VERMIETET_FORM}">Wohnung bewerten &gt;&gt;</a></div>
</section>

<section class="section" id="hinweis" aria-labelledby="hinweis-h">
<div class="wrap stack" style="gap:12px;padding-bottom:56px">
<h2 id="hinweis-h" style="font-size:22px;font-weight:500">Keine Rechts- oder Steuerberatung</h2>
<p style="max-width:820px;font-size:16px;line-height:1.6">Die Informationen auf dieser Seite sind allgemeiner Art und dienen einer ersten Orientierung (Stand: {MARKT_STAND}). Sie berücksichtigen nicht Ihren Einzelfall und ersetzen keine rechtliche oder steuerliche Beratung. Als Immobilienmakler beraten wir nicht zu Rechts- und Steuerfragen.</p>
<p style="max-width:820px;font-size:16px;line-height:1.6">Bitte klären Sie rechtliche Fragen, zum Beispiel zu Mietvertrag, Kündigung oder Vorkaufsrecht, immer mit einer Rechtsanwältin oder einem Rechtsanwalt, bevor Sie eine Entscheidung treffen. Für steuerliche Fragen wenden Sie sich bitte an eine Steuerberatung.</p>
</div>
</section>
'''
    out += footer_bar(VERMIETET_FORM)
    write(path, out)


# ---------- Danke ----------
def done_card(title, text, steps=()):
    """Abschluss nach dem Absenden: animiertes Häkchen, Überschrift, nächste Schritte."""
    dots = "".join(f'<i style="--a:{a}deg"></i>' for a in range(0, 360, 36))
    li = "".join(f'<li{" class=\"is-done\"" if i == 0 else ""}><span aria-hidden="true">{"✓" if i == 0 else i + 1}</span>{t}</li>' for i, t in enumerate(steps))
    return f'''<div class="done">
<div class="done-mark" aria-hidden="true">{dots}<svg viewBox="0 0 96 96"><circle class="done-ring" cx="48" cy="48" r="44"/><circle class="done-fill" cx="48" cy="48" r="44"/><path class="done-tick" d="M29 49.5 42.5 63 68 35.5"/></svg></div>
<h1>{title}</h1>
{text}
{f'<ol class="done-steps">{li}</ol>' if steps else ""}
<p class="done-home"><a href="/">Zur Startseite</a></p>
</div>'''


def page_thanks():
    out = head("Vielen Dank | Buchert Immobilien", "Ihre Anfrage ist eingegangen.", "/danke/", robots="noindex,follow")
    out += header()
    out += f'''<section class="band">
<div class="wrap section formwrap" style="padding-bottom:88px">
{done_card("Geschafft!<br>Ihre Anfrage ist eingegangen.", '<p data-thanks-text>Eine Bestätigung erhalten Sie per E-Mail.</p>', ("Anfrage eingegangen", "Wir sehen uns Ihre Angaben persönlich an", "Wir melden uns bei Ihnen"))}
<form data-clarity-mask="True" class="panel" id="rueckruf-form" method="post" action="/anfrage.php" data-callback novalidate>
<input type="hidden" name="typ" value="rueckruf">
<input type="hidden" name="ref" value="">
<input type="hidden" name="name" value="">
{HIDDEN.format(p="r")}
<div class="panel-head"><h3>Wann passt Ihnen unser Rückruf?</h3></div>
<div class="errors" role="alert" data-errors hidden></div>
<div class="field"><label for="r-datum">Tag *</label><input id="r-datum" name="datum" type="date" required></div>
<fieldset data-period>
<legend class="label" style="font-family:var(--sans);font-size:15px">Tageszeit</legend>
<div class="options grid2">
{opt("tageszeit", "Vormittag", "Vormittag", "radio", "8 bis 12 Uhr")}
{opt("tageszeit", "Nachmittag", "Nachmittag", "radio", "12 bis 20 Uhr")}
</div>
<button class="linkbtn" type="button" data-toggle-exact style="color:var(--ink);align-self:flex-start">Genaue Uhrzeit wählen</button>
</fieldset>
<div class="field" data-exact hidden><label for="r-zeit">Uhrzeit</label><input id="r-zeit" name="uhrzeit" type="time" min="08:00" max="20:00" step="900">
<button class="linkbtn" type="button" data-toggle-exact style="color:var(--ink);align-self:flex-start">Zurück zu Vormittag oder Nachmittag</button></div>
<div class="field" data-callback-mail><label for="r-email">E-Mail-Adresse * <span>für die Terminbestätigung</span></label><input id="r-email" name="email" type="email" autocomplete="email" placeholder="name@beispiel.de" required></div>
<div class="field" data-callback-tel><label for="r-tel">Telefonnummer * <span>für den Rückruf</span></label><input id="r-tel" name="telefon" type="tel" autocomplete="tel" placeholder="z. B. 0170 1234567" required></div>
<button class="btn" type="submit">Rückruftermin festlegen &gt;&gt;</button>
<p class="note" data-callback-note>Montag bis Samstag, 8 bis 20 Uhr. Die Bestätigung erhalten Sie per E-Mail.</p>
</form>
</div>
</section>

<section class="section" data-offers hidden aria-labelledby="pa-h">
<div class="wrap stack" style="gap:28px">
<p class="eyebrow">Ihr Suchprofil I Angebote</p>
<h2 id="pa-h" data-offers-title>Passende Angebote</h2>
<p data-offers-text></p>
<div class="offers" data-offers-list></div>
</div>
</section>
'''
    out += FOOTER
    write("/danke/", out)


def page_thanks_callback():
    out = head("Rückruftermin bestätigt | Buchert Immobilien", "Ihr Rückruftermin ist eingetragen.", "/danke/rueckruf/", robots="noindex,follow")
    out += header()
    out += f'''<section class="band"><div class="wrap section" style="padding-bottom:88px">
{done_card("Alles erledigt!<br>Ihr Rückruftermin ist eingetragen.", "<p class=\"termin-text\" data-termin-ok hidden></p><p data-callback-done>Wir rufen Sie zur gewählten Zeit an. Die Bestätigung erhalten Sie per E-Mail.</p>")}
</div></section>
'''
    out += FOOTER
    write("/danke/rueckruf/", out)


def page_error():
    out = head("Anfrage nicht gesendet | Buchert Immobilien", "Ihre Anfrage konnte nicht gesendet werden.", "/fehler/", robots="noindex,follow")
    out += header()
    out += f'''<section class="band"><div class="wrap section stack" style="padding-bottom:88px;gap:20px">
<h1 style="font-size:clamp(40px,5vw,52px)">Ihre Anfrage konnte nicht gesendet werden.</h1>
<p>Bitte prüfen Sie Ihre Angaben und versuchen Sie es erneut, oder rufen Sie uns direkt an: <a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a>.</p>
<p><a href="javascript:history.back()">Zurück zum Formular</a></p>
</div></section>
'''
    out += FOOTER
    write("/fehler/", out)


# ---------- Rechtliches ----------
def page_imprint():
    out = head("Impressum | Buchert Immobilien", "Impressum von Buchert Immobilien, Matthias Buchert, Immobilienmakler in Berlin.", "/impressum/")
    out += header()
    out += f'''<section class="section"><div class="wrap prose">
<h1 style="font-size:clamp(40px,5vw,52px)">Impressum</h1>
<!--FASSUNG-->
<h2>Angaben gemäß § 5 DDG</h2>
<p>Matthias Buchert<br>Buchert Immobilien – Der Mitte-Makler<br>Granseer Straße 8<br>10435 Berlin</p>
<h2>Kontakt</h2>
<p>Telefon: <a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a><br>E-Mail: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<h2>Berufsbezeichnung und Erlaubnis</h2>
<p>Berufsbezeichnung: Immobilienmakler<br>Erlaubnis nach § 34c Gewerbeordnung<br>Zuständige Aufsichtsbehörde: Bezirksamt Mitte von Berlin</p>
<!-- TODO: Wortlaut der Behörde mit der Erlaubnisurkunde abgleichen. -->
<h2>Umsatzsteuer-ID</h2>
<p>Umsatzsteuer-Identifikationsnummer gemäß § 27a UStG: DE458148821</p>
<h2>Kooperation</h2>
<p>Ich arbeite als selbstständiger Immobilienmakler und als Kooperationspartner der Evernest GmbH.</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Ich bin nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
<h2>Bildnachweise</h2>
<p>Hintergrundvideo der Startseite: KI-generiert.</p>
</div></section>
'''
    out += FOOTER
    write("/impressum/", out)


def datenschutz_cookies():
    if not TRACKING:
        return '<h2>3. Keine Cookies, keine Analyse-Werkzeuge</h2>'
    out = '''<h2 id="cookies">3. Cookies, Statistik und Werbemessung</h2>
<p>Die folgenden Dienste werden nur geladen, wenn Sie im Cookie-Hinweis zustimmen, entweder mit „Alle akzeptieren“ oder einzeln über „Einzeln auswählen“. Rechtsgrundlage ist Ihre Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO und § 25 Abs. 1 TDDDG. Ohne Einwilligung wird keiner dieser Dienste geladen, und die Website funktioniert uneingeschränkt. Ihre Auswahl selbst speichere ich ohne Ablaufdatum in Ihrem Browser, damit der Hinweis nicht bei jedem Besuch erscheint.</p>
<p>Sie können Ihre Einwilligung jederzeit mit Wirkung für die Zukunft widerrufen oder ändern, über den Link „Cookie-Einstellungen“ unten auf jeder Seite. Die Inhalte Ihrer Formulareingaben werden an keinen dieser Dienste übertragen.</p>'''
    if GA4_ID:
        out += '''
<h3 id="google-analytics">Statistik: Google Analytics</h3>
<p>Mit Google Analytics 4 der Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland, werte ich aus, wie die Website genutzt wird: welche Seiten aufgerufen werden, über welchen Weg Besucher kommen (zum Beispiel über eine Anzeige oder die Google-Suche), wie lange sie bleiben, welche Schaltflächen sie anklicken, ob sie ein Formular beginnen und an welchem Schritt sie es verlassen. Dabei werden Cookies gespeichert und Angaben wie gekürzte IP-Adresse, ungefährer Standort (Stadt), Gerät, Browser, Zeitpunkt und Herkunftsseite verarbeitet. Ich erhalte nur zusammengefasste Auswertungen, keine Namen. Google-Signale und Werbepersonalisierung sind ausgeschaltet. Die Cookies werden höchstens zwei Jahre gespeichert, die Auswertungsdaten nach 14 Monaten gelöscht. Mit Google besteht ein Vertrag zur Auftragsverarbeitung. Weitere Informationen: <a href="https://policies.google.com/privacy" rel="noopener">Datenschutzerklärung von Google</a>.</p>'''
    if CLARITY_ID:
        out += '''
<h3 id="clarity">Statistik: Microsoft Clarity</h3>
<p>Mit Microsoft Clarity der Microsoft Ireland Operations Limited, One Microsoft Place, South County Business Park, Leopardstown, Dublin 18, Irland, sehe ich, wie Besucher die Seiten bedienen: Mausbewegungen, Klicks und Scrollen werden als Wärmebilder und als anonyme Sitzungsaufzeichnungen dargestellt. So erkenne ich, wo die Website unklar ist. Eingaben in Formularfelder werden dabei unkenntlich gemacht und nicht übertragen. Verarbeitet werden außerdem Gerät, Browser, ungefährer Standort und Zeitpunkt. Clarity speichert die Cookies _clck (ein Jahr) und _clsk (ein Tag). Sitzungsaufzeichnungen werden nach 30 Tagen gelöscht, zusammengefasste Auswertungen spätestens nach 13 Monaten. Weitere Informationen: <a href="https://privacy.microsoft.com/de-de/privacystatement" rel="noopener">Datenschutzerklärung von Microsoft</a>.</p>'''
    if GOOGLE_ADS_ID:
        out += '''
<h3 id="google-ads">Werbung: Google Ads Conversion-Tracking</h3>
<p>Ich schalte Anzeigen über Google Ads und möchte messen, ob diese zu Anfragen führen. Wenn Sie der Kategorie „Werbung“ zustimmen, wird der Google-Tag der Google Ireland Limited geladen. Dabei werden Cookies auf Ihrem Gerät gespeichert und Informationen wie Ihre IP-Adresse, die Kennung des angeklickten Werbelinks, die aufgerufenen Seiten und der Zeitpunkt einer Anfrage an Google übermittelt. Die Cookies werden höchstens 90 Tage gespeichert.</p>'''
    out += '''
<p>Google und Microsoft können Daten auch in die USA übermitteln. Google LLC und Microsoft Corporation sind unter dem EU-US Data Privacy Framework zertifiziert, auf dessen Grundlage ein Angemessenheitsbeschluss der EU-Kommission besteht.</p>
<h2>3a. Schriftarten</h2>'''
    return out


def page_privacy():
    out = head("Datenschutzerklärung | Buchert Immobilien", "Datenschutzerklärung von Buchert Immobilien, Matthias Buchert.", "/datenschutz/")
    out += header()
    out += f'''<section class="section"><div class="wrap prose">
<!-- ENTWURF: vor Veröffentlichung rechtlich prüfen lassen. -->
<h1 style="font-size:clamp(40px,5vw,52px)">Datenschutzerklärung</h1>
<p>Stand: Dezember 2026</p>
<!--FASSUNG-->
<h2>1. Verantwortlicher</h2>
<p>Matthias Buchert, Buchert Immobilien, Granseer Straße 8, 10435 Berlin, Telefon {PHONE_DISPLAY}, E-Mail {EMAIL}.</p>
<h2>2. Hosting und Server-Protokolle</h2>
<p>Diese Website wird bei der IONOS SE, Elgendorfer Str. 57, 56410 Montabaur, auf Servern in Deutschland betrieben. Beim Aufruf der Website verarbeitet der Server technisch notwendige Daten wie IP-Adresse, Datum und Uhrzeit, aufgerufene Seite und Browsertyp in Protokolldateien. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO, unser berechtigtes Interesse am sicheren und stabilen Betrieb der Website. Mit IONOS besteht ein Vertrag zur Auftragsverarbeitung.</p>
{datenschutz_cookies()}
{'<p>Schriftarten werden vom eigenen Server geladen, es werden keine Daten an Google Fonts übertragen.</p>' if TRACKING else '<p>Diese Website setzt keine Cookies und verwendet keine Analyse- oder Werbewerkzeuge. Schriftarten werden vom eigenen Server geladen, es werden keine Daten an Google Fonts übertragen.</p>'}
<h2>4. Bewertungs-, Suchprofil- und Rückrufformular</h2>
<p>Wenn Sie ein Formular absenden, verarbeite ich Ihre Angaben zur Wohnung oder zu Ihrer Suche sowie Name, E-Mail-Adresse, Telefonnummer und gegebenenfalls Ihren Wunschtermin für einen Rückruf. Zweck ist die Erstellung der Bewertung, die Zusendung passender Angebote und die Kontaktaufnahme dazu. Rechtsgrundlage ist Ihre Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO sowie die Durchführung vorvertraglicher Maßnahmen nach Art. 6 Abs. 1 lit. b DSGVO.</p>
<p>Mit dem Formular wird außerdem übermittelt, über welche Seite und gegebenenfalls über welche Anzeige oder Kampagne Sie auf die Website gekommen sind. Diese Angabe stammt aus der aufgerufenen Webadresse, dafür werden keine Cookies gesetzt.</p>
<p>Die Formulardaten werden nicht auf dem Webserver gespeichert, sondern per E-Mail an mein Geschäftspostfach übermittelt. Dieses Postfach wird mir im Rahmen meiner Kooperation von der Evernest GmbH bereitgestellt und über Google Workspace (Google Ireland Limited) betrieben. Google verarbeitet die Daten dabei als Dienstleister. Zur Zusammenarbeit mit Evernest siehe Abschnitt 4a. Eine Übermittlung in Drittländer kann im Rahmen von Google Workspace nicht ausgeschlossen werden; sie erfolgt auf Grundlage geeigneter Garantien, insbesondere des EU-US Data Privacy Framework beziehungsweise der Standardvertragsklauseln der EU-Kommission.</p>
<p>Sie erhalten eine Bestätigung Ihrer Anfrage per E-Mail. Damit Sie Name und E-Mail-Adresse für einen Rückruftermin nicht erneut eingeben müssen, merkt sich Ihr Browser beides, bis Sie den Tab schließen. Ich speichere Ihre Angaben, bis Ihre Anfrage abgeschlossen ist oder Sie Ihre Einwilligung widerrufen, soweit keine gesetzlichen Aufbewahrungspflichten bestehen.</p>
<h2 id="evernest">4a. Zusammenarbeit mit der Evernest GmbH</h2>
<p>Ich bin als selbstständiger Immobilienmakler Kooperationspartner der Evernest GmbH, Mönkedamm 9–11, 20457 Hamburg. Damit ich Ihre Anfrage bearbeiten und Sie bei Bewertung, Kauf oder Verkauf betreuen kann, erfasse ich Ihre Angaben im Kundenverwaltungssystem (CRM) der Evernest GmbH. Dort sind sie auch für die Evernest GmbH zugänglich, die Sie im Zusammenhang mit Ihrer Anfrage ebenfalls per E-Mail oder Telefon kontaktieren kann.</p>
<p>Rechtsgrundlage ist Ihre Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO sowie die Durchführung vorvertraglicher Maßnahmen nach Art. 6 Abs. 1 lit. b DSGVO. Für die Verarbeitung in ihrem eigenen Verantwortungsbereich ist die Evernest GmbH selbst verantwortlich. Näheres finden Sie in deren <a href="https://www.evernest.com/de/datenschutz/" rel="noopener">Datenschutzhinweisen</a>. Sie können Ihre Einwilligung jederzeit widerrufen und einer Kontaktaufnahme durch die Evernest GmbH widersprechen. Eine kurze Nachricht an mich genügt, ich gebe sie weiter.</p>
<h2>5. Kontakt per E-Mail oder Telefon</h2>
<p>Wenn Sie mich per E-Mail oder Telefon kontaktieren, verarbeite ich Ihre Angaben zur Bearbeitung Ihres Anliegens nach Art. 6 Abs. 1 lit. b oder f DSGVO.</p>
<h2>6. Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie das Recht, eine erteilte Einwilligung jederzeit mit Wirkung für die Zukunft zu widerrufen. Eine formlose Nachricht an die oben genannte E-Mail-Adresse genügt.</p>
<p>Sie können sich bei einer Datenschutz-Aufsichtsbehörde beschweren, zum Beispiel bei der Berliner Beauftragten für Datenschutz und Informationsfreiheit.</p>
</div></section>
'''
    out += FOOTER
    write("/datenschutz/", out)


# ---------- Werbe-Zielseite (Google Ads) ----------
LP_PHONE = '''<div class="ph" aria-hidden="true"><div class="ph-body"><div class="ph-scr">
<div class="ph-st" style="color:#000"><b>9:41</b><span><i></i><i></i><i></i></span></div>
<div class="ph-in">
<p class="ph-k">Bewertung · Granseer Straße</p>
<p class="ph-big">7.850 €<small>/m²</small></p>
<p class="ph-t">6 % über den Vergleichsverkäufen</p>
<div class="ph-bars">
<div><span>Ihre Wohnung</span><b>7.850</b><i style="--w:100%;background:#FF7A2F"></i></div>
<div><span>Vergleich 1</span><b>7.560</b><i style="--w:96%"></i></div>
<div><span>Vergleich 2</span><b>7.410</b><i style="--w:94%"></i></div>
<div><span>Vergleich 3</span><b>7.250</b><i style="--w:92%"></i></div>
</div>
<div class="ph-grid"><div><b>14</b><span>Vergleichs-<br>verkäufe</span></div><div><b>Altbau</b><span>Baujahr<br>1895</span></div><div><b>612 T€</b><span>Marktwert<br>gesamt</span></div></div>
<div class="ph-by"><span>MB</span><p><b>Persönlich geprüft</b>von Matthias Buchert</p><i></i></div>
<p class="ph-note">Beispielwohnung · Werte zur Veranschaulichung</p>
</div></div></div></div>'''


def flow_section(href):
    """Ablauf mit Fassadenfoto, Smartphone und Zeitleiste (Landingpage + Startseite)."""
    return f'''<section class="lp-flow" data-flow aria-labelledby="lp-ablauf-h">
<div class="wrap lp-flow-grid">
<div class="lp-flow-vis">
<div class="lp-flow-media">
<picture><source media="(max-width:700px)" srcset="/assets/img/fassade-mitte-s.webp" type="image/webp"><source srcset="/assets/img/fassade-mitte.webp" type="image/webp"><img src="/assets/img/fassade-mitte.jpg" width="2000" height="1125" alt="Altbaufassade in Berlin-Mitte im Abendlicht" loading="lazy"></picture>
<div class="lp-flow-clock" aria-hidden="true"><strong><span data-h>0</span><small>h</small></strong><span>bis zu Ihrem Marktwert</span></div>
</div>
{LP_PHONE}
</div>
<div class="lp-flow-body">
<p class="eyebrow">Ablauf I In drei Schritten</p>
<h2 id="lp-ablauf-h">So kommen Sie zu Ihrer Bewertung</h2>
<ol class="lp-tl">
<li><span class="lp-tl-dot">1</span><div><p class="lp-tl-time">Jetzt · rund 2 Minuten</p><h3>Angaben machen</h3><p>Zimmer, Größe und Zustand Ihrer Wohnung, bequem online.</p></div></li>
<li><span class="lp-tl-dot">2</span><div><p class="lp-tl-time">Noch am selben Tag</p><h3>Kurze Rückfrage</h3><p>Ich melde mich bei Ihnen und kläre Details, die sich online nicht erfassen lassen.</p></div></li>
<li><span class="lp-tl-dot">3</span><div><p class="lp-tl-time">Innerhalb von 24 Stunden</p><h3>Ihre Bewertung</h3><p>Ein realistischer Marktwert, schriftlich und nachvollziehbar begründet.</p></div></li>
</ol>
<a class="btn btn-light lp-flow-cta" href="{href}">Jetzt Wohnung bewerten &gt;&gt;</a>
</div>
</div>
</section>
'''


def page_ads():
    path = ADS_PATH
    out = head("Wohnung in Berlin-Mitte kostenlos bewerten | Buchert Immobilien",
               "Was ist Ihre Wohnung in Berlin-Mitte wert? Persönliche Bewertung in 24 Stunden vom Makler aus Mitte, berechnet aus notariell beurkundeten Verkäufen. Kostenlos.",
               path, robots="noindex,follow")
    out = photo_body(out).replace('<body class="photo">', '<body class="photo lp">', 1)
    out += f'''<header class="site-header lp-header">
<div class="wrap">
<span class="brand"><span class="brand-name"><strong>Buchert Immobilien</strong><span>Der Mitte-Makler</span></span></span>
<nav class="nav" aria-label="Kontakt"><a class="btn btn-small" href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></nav>
<!--SPRACHWAHL-->
</div>
</header>
<main id="inhalt">
<section class="band" id="bewertung" aria-labelledby="h1">
<div class="wrap section lp-grid" style="padding-bottom:88px">
<div class="stack lp-intro" style="gap:16px">
<p class="eyebrow">Kostenlose Wohnungsbewertung I Berlin-Mitte</p>
<h1 id="h1" style="font-size:clamp(32px,4.6vw,54px)">Was ist Ihre Wohnung in Mitte wert?</h1>
<p class="lp-sub">Ihre persönliche Bewertung <strong>innerhalb von 24&nbsp;Stunden</strong>, vom Makler aus Ihrer Nachbarschaft.</p>
<div class="lp-who"><picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="Matthias Buchert" loading="eager"></picture><span><strong>Matthias Buchert</strong> · Makler aus der Granseer Straße, am Arkonaplatz</span></div>
</div>
<div class="stack lp-more" style="gap:22px">
<ul class="lp-checks">
<li><strong>In 24 Stunden</strong>, kostenlos und unverbindlich</li>
<li><strong>Persönlich von mir erstellt</strong>, nicht von einem Online-Rechner</li>
<li><strong>Berechnet aus echten Daten</strong>: notariell beurkundete Verkäufe, Marktberichte, Big-Data-Analysen und meine Erfahrung aus Mitte</li>
</ul>
<div class="lp-me">
<picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="Matthias Buchert, Immobilienmakler in Berlin-Mitte" loading="eager"></picture>
<p><strong>Matthias Buchert</strong><span>Ihr Makler in Berlin-Mitte</span><em>„Ich bewerte Ihre Wohnung persönlich und melde mich direkt bei Ihnen.“</em></p>
</div>
</div>
<div class="lp-form"><p class="lp-stars"><span class="lp-stars-i" aria-hidden="true">★★★★★</span> <strong>5,0</strong> von 5 bei Google</p><p class="lp-stars-q">{GOOGLE_ANZAHL} Bewertungen von {GOOGLE_ZEITRAUM}, Stand {GOOGLE_STAND}</p>{sell_form(True)}</div>
</div>
</section>

<section class="section lp-data" data-reveal aria-labelledby="lp-data-h">
<div class="wrap stack" style="gap:28px">
<h2 id="lp-data-h">Drei Fragen vorab.</h2>
<div class="lp-src lp-src-3">
<div><h3>Muss ich danach verkaufen?</h3><p>Nein. Sie erfahren, was Ihre Wohnung wert ist, und entscheiden in Ruhe.</p></div>
<div><h3>Was kostet die Bewertung?</h3><p>Nichts. Auch dann nicht, wenn Sie nicht verkaufen.</p></div>
<div><h3>Wer ruft mich an?</h3><p>Ich selbst, um Details zu Ihrer Wohnung zu klären. Mit Ihrer Einwilligung darf Sie auch mein Kooperationspartner Evernest kontaktieren. Dem können Sie jederzeit widersprechen.</p></div>
</div>
</div>
</section>

{reviews_band(" lb-lp")}

{flow_section("#bewertung")}

<section class="lp-kiez" data-reveal aria-labelledby="lp-kiez-h">
<div class="lp-kiez-img"><picture><source srcset="/assets/img/arkonaplatz.webp" type="image/webp"><img src="/assets/img/arkonaplatz.jpg" width="1448" height="1086" alt="Altbauten am Arkonaplatz in Berlin-Mitte im Abendlicht" loading="lazy"></picture></div>
<div class="lp-kiez-text">
<p class="eyebrow">Persönlich I Aus der Nachbarschaft</p>
<h2 id="lp-kiez-h">Ich bin keine Landingpage. Ich bin Ihr Nachbar.</h2>
<p>Ich lebe und arbeite seit vielen Jahren in Berlin-Mitte. Ihre Daten werden nicht an drei Callcenter verkauft, sondern von mir persönlich bearbeitet.</p>
<p>Sie bekommen von mir eine fundierte, ehrliche Berechnung über den Marktwert Ihrer Immobilie. Kostenfrei und unverbindlich.</p>
<div class="lp-sign"><picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="" loading="lazy"></picture><p><strong>Matthias Buchert</strong><span>Buchert Immobilien · Der Mitte-Makler</span><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></p></div>
<p class="lp-tags"><span>Arkonaplatz</span><span>Zionskirchplatz</span><span>Weinbergspark</span><span>Rosenthaler Platz</span><span>Hackescher Markt</span><span>Brunnenviertel</span></p>
</div>
</section>



</main>
{contact_bar("#bewertung")}
<footer class="site-footer">
<div class="wrap">
<address><strong>Buchert Immobilien · Matthias Buchert · Der Mitte-Makler</strong><span>Granseer Straße 8, 10435 Berlin</span><span><a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></span></address>
<nav aria-label="Rechtliches"><a href="/">Website</a><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a>{'<button type="button" class="linkbtn cc-open" data-cc-open>Cookie-Einstellungen</button>' if TRACKING else ''}</nav>
</div>
</footer>
{consent_banner()}
<script src="/assets/js/site.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
'''
    write(path, out)


# ---------- SEO / KI files ----------
def seo_files():
    angebote_json()
    urls = [("/", "1.0"), ("/verkaufen/", "0.9"), ("/kaufen/", "0.7"), ("/wohnung-verkaufen-berlin-mitte/", "0.8"), ("/verkaufen-oder-vermieten/", "0.7"), (VERMIETET_PATH, "0.8"), ("/impressum/", "0.2"), ("/datenschutz/", "0.2")]
    def eintrag(ziel, u, p):
        sprachen = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{DOMAIN}{z}"/>' for h, z in (("de", u), ("en", en.PFADE[u]), ("x-default", u)))
        return f"<url><loc>{DOMAIN}{ziel}</loc>{sprachen}<lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n"
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "".join(eintrag(u, u, p) for u, p in urls) + "".join(eintrag(en.PFADE[u], u, p) for u, p in urls) + "</urlset>\n")
    open(os.path.join(SITE, "sitemap.xml"), "w").write(sm)
    bots = ["*", "Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "PerplexityBot", "ClaudeBot", "Claude-User", "Claude-SearchBot", "Applebot", "Google-Extended"]
    regeln = "".join(f"User-agent: {b}\nAllow: /\nDisallow: /danke/\nDisallow: /fehler/\nDisallow: /en/thank-you/\nDisallow: /en/error/\n\n" for b in bots)
    open(os.path.join(SITE, "robots.txt"), "w").write("# Such- und KI-Crawler ausdrücklich erlaubt\n" + regeln + f"Sitemap: {DOMAIN}/sitemap.xml\n")
    llms = f"""# Buchert Immobilien – Der Mitte-Makler

> Matthias Buchert ist Immobilienmakler in Berlin-Mitte. Er verkauft Eigentumswohnungen in Berlin-Mitte und arbeitet als selbstständiger Immobilienmakler. Über 15 Jahre Erfahrung im Verkauf.

Kontakt: Granseer Straße 8, 10435 Berlin · Telefon {PHONE_DISPLAY} · {EMAIL}

## Leistungen für Eigentümer
- [Wohnung verkaufen und kostenlos bewerten]({DOMAIN}/verkaufen/): marktgerechte Bewertung in vier Schritten, Netto-Rechner, Begleitung bis zum Notar
- [Immobilienmakler in Berlin-Mitte mit Marktbericht]({DOMAIN}/wohnung-verkaufen-berlin-mitte/): Matthias Buchert lebt und arbeitet in Berlin-Mitte (Spandauer Vorstadt, Rosenthaler Vorstadt, Friedrich-Wilhelm-Stadt)
- [Vermietete Wohnung verkaufen]({DOMAIN}{VERMIETET_PATH}): Verkaufswege, Preisunterschied zu bezugsfreien Wohnungen, Unterlagen

## Marktdaten Berlin-Mitte (Eigentumswohnungen, Ortsteil Mitte)
Quelle: Gutachterausschuss für Grundstückswerte in Berlin, Immobilienmarktberichte
{chr(10).join(f'- {j}: {c} Verkäufe, mittlerer Kaufpreis {eur(m)} €/m², Spanne {eur(a)} bis {eur(b)} €/m²' for j, c, a, b, m, _ in TREND)}

## Leistungen für Käufer
- [Wohnung kaufen und Suchprofil anlegen]({DOMAIN}/kaufen/): passende Angebote im Berliner Zentrum, Kaufnebenkosten-Rechner

## English version
Matthias Buchert ("The Mitte Agent") is an English-speaking real estate agent in Berlin-Mitte. He sells apartments in Berlin-Mitte and values them free of charge. Over 15 years of sales experience. The whole website is available in English.

Contact: Granseer Straße 8, 10435 Berlin, Germany · Phone {en.TELEFON[1]} · {EMAIL}

- [English-speaking real estate agent in Berlin-Mitte]({DOMAIN}/en/): home page with reviews and contact
- [Sell your apartment in Berlin-Mitte]({DOMAIN}{en.PFADE["/verkaufen/"]}): free valuation in four steps, net proceeds calculator, support through to the notary
- [Berlin-Mitte market report]({DOMAIN}{en.PFADE["/wohnung-verkaufen-berlin-mitte/"]}): purchase prices from {TREND[0][0]} to {TREND[-1][0]}
- [Sell a rented apartment]({DOMAIN}{en.PFADE[VERMIETET_PATH]}): ways to sell, price difference to vacant apartments, documents
- [Sell or rent out?]({DOMAIN}{en.PFADE["/verkaufen-oder-vermieten/"]}): free calculator with rent, costs, loan and taxes
- [Buy an apartment in Berlin-Mitte]({DOMAIN}{en.PFADE["/kaufen/"]}): search profile, closing cost calculator

### Market data for Berlin-Mitte (apartments, locality of Mitte)
Source: Gutachterausschuss für Grundstückswerte in Berlin (official property valuation committee), market reports
{chr(10).join(f'- {j}: {en.zahl(str(c))} sales, average purchase price €{en.zahl(eur(m))} per m², range €{en.zahl(eur(a))} to €{en.zahl(eur(b))} per m²' for j, c, a, b, m, _ in TREND)}

## Rechtliches
- [Impressum]({DOMAIN}/impressum/)
- [Datenschutz]({DOMAIN}/datenschutz/)
"""
    open(os.path.join(SITE, "llms.txt"), "w").write(llms)
    open(os.path.join(SITE, "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#000"/><text x="32" y="46" text-anchor="middle" font-family="Helvetica Neue,Arial,sans-serif" font-size="42" font-weight="600" fill="#fff">B</text><circle cx="50" cy="14" r="5" fill="#FF7A2F"/></svg>')
    manifest = {
        "name": "Buchert Immobilien",
        "short_name": "Buchert",
        "description": "Immobilienmakler in Berlin-Mitte",
        "lang": "de",
        "id": "/",
        "start_url": "/",
        "scope": "/",
        "display": "minimal-ui",
        "background_color": "#ECEAE5",
        "theme_color": "#000000",
        "icons": [{"src": f"/assets/img/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png", "purpose": "any"} for n in (192, 512)],
    }
    open(os.path.join(SITE, "manifest.json"), "w").write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    manifest_en = {**manifest, "description": "Real estate agent in Berlin-Mitte", "lang": "en", "id": "/en/", "start_url": "/en/"}
    open(os.path.join(SITE, "en", "manifest.json"), "w").write(json.dumps(manifest_en, ensure_ascii=False, indent=2) + "\n")
    open(os.path.join(SITE, ".htaccess"), "w").write("""# HTTPS und ohne www erzwingen
RewriteEngine On
RewriteCond %{HTTPS} !=on [OR]
RewriteCond %{HTTP_HOST} ^www\\. [NC]
RewriteRule ^ https://buchert-immobilien.de%{REQUEST_URI} [L,R=301]

AddType video/mp4 .mp4
# Frühere Kiez-Seiten auf Mitte umleiten
Redirect 301 /wohnung-verkaufen-prenzlauer-berg/ https://buchert-immobilien.de/wohnung-verkaufen-berlin-mitte/
Redirect 301 /wohnung-verkaufen-kreuzberg/ https://buchert-immobilien.de/wohnung-verkaufen-berlin-mitte/
ErrorDocument 404 /

# Sicherheit
<IfModule mod_headers.c>
Header always set Strict-Transport-Security "max-age=31536000"
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set X-Frame-Options "SAMEORIGIN"
</IfModule>

# Caching für statische Dateien
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 1 month"
ExpiresByType application/javascript "access plus 1 month"
ExpiresByType text/javascript "access plus 1 month"
ExpiresByType font/woff2 "access plus 1 year"
ExpiresByType image/webp "access plus 6 months"
ExpiresByType image/jpeg "access plus 6 months"
ExpiresByType image/png "access plus 6 months"
ExpiresByType image/svg+xml "access plus 6 months"
ExpiresByType video/mp4 "access plus 6 months"
</IfModule>
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript text/javascript image/svg+xml text/plain application/xml
</IfModule>
""")


RECHNER_PATH = "/verkaufen-oder-vermieten/"

def page_rechner():
    path = RECHNER_PATH
    url = DOMAIN + path
    faq = [
        ("Wann lohnt sich Verkaufen mehr als Vermieten?", "Vor allem dann, wenn die Mietrendite nach Kosten niedrig ist, ein Kredit hohe Zinsen kostet oder der Verkaufserlös heute steuerfrei ist. In Mitte liegen die Mietrenditen wegen der hohen Kaufpreise oft unter dem, was eine sichere Geldanlage bringt."),
        ("Muss ich beim Verkauf Steuern zahlen?", "Verkaufen Sie innerhalb von zehn Jahren nach dem Kauf, ist der Gewinn grundsätzlich steuerpflichtig (Spekulationsfrist). Haben Sie die Wohnung im Verkaufsjahr und in den zwei Jahren davor selbst bewohnt, bleibt der Verkauf steuerfrei. Wer auszieht und vermietet, kann diesen Vorteil verlieren."),
        ("Welche Miete kann ich in Mitte verlangen?", "In Berlin gilt die Mietpreisbremse. Die zulässige Miete richtet sich meist nach dem Mietspiegel plus höchstens zehn Prozent, mit Ausnahmen etwa bei Neubau oder umfassender Modernisierung. Setzen Sie im Rechner lieber eine vorsichtige Miete an."),
        ("Wie genau ist der Rechner?", "Er zeigt die Größenordnung und welche Stellschrauben zählen. Steuern, Finanzierung und Marktwert sind vereinfacht. Für eine verlässliche Entscheidung brauchen Sie einen echten Marktwert und im Zweifel Ihren Steuerberater."),
    ]
    out = head("Verkaufen oder vermieten? Rechner für Ihre Wohnung in Berlin",
               "Wohnung verkaufen oder vermieten? Der kostenlose Rechner vergleicht beides mit Miete, Kosten, Kredit, Steuern und Wertentwicklung. Vom Makler aus Berlin-Mitte.",
               path, [faq_schema(url, faq), crumbs_schema([("Startseite", "/"), ("Verkaufen", "/verkaufen/"), ("Verkaufen oder vermieten", path)])])
    out += header("verkaufen")
    def num(id_, label, val, unit, hint="", ph=""):
        h = f'<small>{hint}</small>' if hint else ""
        pa = f' placeholder="{ph}"' if ph else ""
        return f'<div class="field rf" data-f="{id_}"><label for="r-{id_}">{label}</label><div class="rin"><input id="r-{id_}" name="r_{id_}" data-k="{id_}" type="text" inputmode="decimal" value="{val}"{pa} autocomplete="off"><span>{unit}</span></div>{h}</div>'
    faq_html = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)
    out += f'''<section class="hero compact" aria-labelledby="h1">
<div class="hero-panel solo"><div class="hero-inner">
{PORTRAIT}
<div class="hero-text">
<nav class="breadcrumb" aria-label="Brotkrumen" style="color:#BFBFBF;padding-top:0"><a href="/" style="color:#BFBFBF">Startseite</a> / <a href="/verkaufen/" style="color:#BFBFBF">Verkaufen</a> / Verkaufen oder vermieten</nav>
<h1 id="h1" style="font-size:clamp(38px,5vw,58px)">Verkaufen oder vermieten?</h1>
<div class="rule" aria-hidden="true"></div>
<p style="color:#E2E2E2">Rechnen Sie in zwei Minuten durch, was Ihnen in zehn Jahren mehr bringt: jetzt verkaufen und das Geld anlegen, oder vermieten und später verkaufen. Mit Miete nach Mietspiegel, Kosten, Kredit und Steuern. Ich prüfe Ihr Ergebnis persönlich und sende es Ihnen kostenfrei innerhalb von 24 Stunden per E-Mail.</p>
</div>
</div></div>
</section>

<section class="section band rc-band" aria-labelledby="rc-h">
<div class="wrap">
<div class="rc">
<form data-clarity-mask="True" class="panel rc-in" id="rechner" method="post" action="/anfrage.php" novalidate>
<input type="hidden" name="typ" value="rechner">
{HIDDEN.format(p="rc")}<input type="hidden" name="ergebnis" value="">
<fieldset><legend>Ihre Wohnung</legend>
{num("wert", "Marktwert (geschätzt)", "", "€", ph="z. B. 450.000")}
<div class="field"><p class="label">Woher stammt dieser Wert?</p>
<div class="chips" role="radiogroup"><label class="chip"><input type="radio" name="wertquelle" value="Grob geschätzt" data-v="schaetzung"><span>Grob geschätzt</span></label><label class="chip"><input type="radio" name="wertquelle" value="Aus einer Bewertung" data-v="bewertung"><span>Aus einer Bewertung</span></label></div></div>
<div class="field"><p class="label">Kaltmiete bei Vermietung</p>
<div class="seg" role="radiogroup" data-mseg><span class="seg-pill" aria-hidden="true"></span><label><input type="radio" name="mietmodus" value="Selbst eingetragen" data-v="own" checked><span>Miete eingeben</span></label><label><input type="radio" name="mietmodus" value="Zulässige Miete berechnet" data-v="calc"><span>Miete berechnen</span></label></div></div>
<div class="reveal-field open" data-mown><div>{num("miete", "Ihre Kaltmiete", "", "€ / Monat", "Nettokaltmiete ohne Nebenkosten. Unsicher, was erlaubt ist? Tippen Sie oben auf „Miete berechnen“.", ph="z. B. 950")}</div></div>
<div class="reveal-field" data-mcalc><div><div class="rc-ms">
<p class="rc-ms-intro">Nach dem <b>Berliner Mietspiegel 2026</b> und der Mietpreisbremse: Was dürfen Sie bei einer Neuvermietung höchstens verlangen?</p>
<div class="field"><label for="r-adr">Adresse der Wohnung</label><input id="r-adr" name="r_adresse" type="text" data-ms="adr" placeholder="Straße, Hausnummer, PLZ" autocomplete="off"><small data-ms-adrinfo>Für die Zuordnung im Mietspiegel. Die Postleitzahl genügt.</small></div>
<div class="field" data-ms-ow hidden><p class="label">Lag das Haus vor 1990 in Ost- oder West-Berlin?</p>
<div class="chips" role="radiogroup"><label class="chip"><input type="radio" name="r_ostwest" value="Ost" data-v="ost" checked><span>Ost-Berlin</span></label><label class="chip"><input type="radio" name="r_ostwest" value="West" data-v="west"><span>West-Berlin</span></label></div>
<small>Für Ihre Postleitzahl lässt sich das nicht eindeutig zuordnen.</small></div>
<div class="row2">{num("flaeche", "Wohnfläche", "", "m²", ph="z. B. 75")}<div class="field"><label for="r-bj">Bezugsfertig</label><div class="rsel"><select id="r-bj" name="r_baujahr" data-ms="bj"><option value="1918" selected>bis 1918 (Altbau)</option><option value="1949">1919 bis 1949</option><option value="1964">1950 bis 1964</option><option value="1972">1965 bis 1972</option><option value="1985">1973 bis 1985</option><option value="1990">1986 bis 1990</option><option value="2001">1991 bis 2001</option><option value="2009">2002 bis 2009</option><option value="2015">2010 bis 2015</option><option value="2019">2016 bis 2019</option><option value="2024">2020 bis 2024</option><option value="2025">ab 2025</option></select></div></div></div>
<div class="field"><p class="label">Wohnlage laut Mietspiegel</p>
<div class="chips" role="radiogroup"><label class="chip"><input type="radio" name="r_lage" value="einfach" data-v="e"><span>einfach</span></label><label class="chip"><input type="radio" name="r_lage" value="mittel" data-v="m" checked><span>mittel</span></label><label class="chip"><input type="radio" name="r_lage" value="gut" data-v="g"><span>gut</span></label></div>
<small>Unsicher? <a href="https://mietspiegel.berlin.de/" target="_blank" rel="noopener">Wohnlage Ihrer Adresse nachschlagen</a> (offizielle Abfrage des Senats)</small></div>
<label class="rc-check" data-ms-minder hidden><input type="checkbox" name="r_minder" value="ja"><span>Ohne Sammelheizung oder ohne eigenes Bad</span></label>
<details class="rc-more rc-sub"><summary>Ausstattung einordnen <span>genauer</span></summary>
<p class="rc-ms-help">Für jede Gruppe: Überwiegen Merkmale, die den Wohnwert erhöhen oder mindern? Jede Gruppe verschiebt die Miete um 20 % innerhalb der Mietspiegelspanne.</p>
<div class="rc-grp"><div class="rc-grp-t"><strong>Bad und WC</strong><small><b>+</b> Doppelwaschbecken, hochwertige Ausstattung, Fußbodenheizung, separate Dusche</small><small><b>−</b> kein Handwaschbecken, WC ohne Lüftung, keine Warmwasserversorgung</small></div><div class="tri" role="radiogroup" aria-label="Bad und WC"><label><input type="radio" name="g_bad" value="-1"><span>schlechter</span></label><label><input type="radio" name="g_bad" value="0" checked><span>normal</span></label><label><input type="radio" name="g_bad" value="1"><span>besser</span></label></div></div><div class="rc-grp"><div class="rc-grp-t"><strong>Küche</strong><small><b>+</b> Einbauküche, Dunstabzug, Geschirrspüler, Küche ab 14 m²</small><small><b>−</b> keine Spüle oder Kochmöglichkeit, fensterlos ohne Entlüftung</small></div><div class="tri" role="radiogroup" aria-label="Küche"><label><input type="radio" name="g_kueche" value="-1"><span>schlechter</span></label><label><input type="radio" name="g_kueche" value="0" checked><span>normal</span></label><label><input type="radio" name="g_kueche" value="1"><span>besser</span></label></div></div><div class="rc-grp"><div class="rc-grp-t"><strong>Wohnung</strong><small><b>+</b> großer Balkon oder Terrasse, hochwertiger Boden, Abstellraum</small><small><b>−</b> Einfachverglasung, veraltete Elektrik, kein Balkon, gefangenes Zimmer</small></div><div class="tri" role="radiogroup" aria-label="Wohnung"><label><input type="radio" name="g_wohnung" value="-1"><span>schlechter</span></label><label><input type="radio" name="g_wohnung" value="0" checked><span>normal</span></label><label><input type="radio" name="g_wohnung" value="1"><span>besser</span></label></div></div><div class="rc-grp"><div class="rc-grp-t"><strong>Gebäude</strong><small><b>+</b> Aufzug, Fahrradraum, guter Energiestandard, Videosprechanlage</small><small><b>−</b> schlechter Zustand, Seiten- oder Quergebäude, ab 5. OG ohne Aufzug</small></div><div class="tri" role="radiogroup" aria-label="Gebäude"><label><input type="radio" name="g_gebaeude" value="-1"><span>schlechter</span></label><label><input type="radio" name="g_gebaeude" value="0" checked><span>normal</span></label><label><input type="radio" name="g_gebaeude" value="1"><span>besser</span></label></div></div><div class="rc-grp"><div class="rc-grp-t"><strong>Wohnumfeld</strong><small><b>+</b> ruhige Lage, gepflegtes Umfeld, Parkmöglichkeiten</small><small><b>−</b> starker Verkehrslärm oder Geruchsbelastung</small></div><div class="tri" role="radiogroup" aria-label="Wohnumfeld"><label><input type="radio" name="g_umfeld" value="-1"><span>schlechter</span></label><label><input type="radio" name="g_umfeld" value="0" checked><span>normal</span></label><label><input type="radio" name="g_umfeld" value="1"><span>besser</span></label></div></div>
</details>
<details class="rc-more rc-sub"><summary>Sonderfälle <span>Mietpreisbremse</span></summary>
<label class="rc-check"><input type="checkbox" name="r_neubau" value="ja" data-ms="neubau"><span>Die Wohnung wurde nach dem 1. Oktober 2014 erstmals genutzt und vermietet</span></label>
<label class="rc-check"><input type="checkbox" name="r_modern" value="ja" data-ms="modern"><span>Es ist die erste Vermietung nach einer umfassenden Modernisierung</span></label>
{num("vormiete", "Miete des Vormieters", "", "€ / Monat", "Nettokaltmiete. War sie höher als der Mietspiegel erlaubt, darf sie weiter verlangt werden.")}
</details>
<div class="rc-ms-res" aria-live="polite" data-ms-res></div>
</div></div></div>
{num("kosten", "Nicht umlagefähige Kosten", "", "€ / Monat", "Verwaltung, Rücklage, Reparaturen. Steht in Ihrer Hausgeldabrechnung.", ph="z. B. 120")}
<input type="hidden" name="ms_ergebnis" value="">
<div class="field"><p class="label">Wie nutzen Sie die Wohnung heute?</p>
<div class="chips" role="radiogroup"><label class="chip"><input type="radio" name="nutzung" value="Selbst bewohnt" data-v="selbst"><span>Selbst bewohnt</span></label><label class="chip"><input type="radio" name="nutzung" value="Vermietet" data-v="vermietet"><span>Vermietet</span></label><label class="chip"><input type="radio" name="nutzung" value="Leerstehend" data-v="leer"><span>Leerstehend</span></label></div></div>
<div class="row2">{num("kaufjahr", "Gekauft im Jahr", "", "", ph="z. B. 2018")}{num("kaufpreis", "Kaufpreis damals", "", "€", ph="z. B. 320.000")}</div>
</fieldset>
<details class="rc-more"><summary>Finanzierung <span>optional</span></summary>
<div class="row2">{num("schuld", "Restschuld Kredit", "0", "€")}{num("zins", "Zinssatz", "3,5", "%")}</div>
{num("rate", "Monatliche Kreditrate", "0", "€", "Leer lassen: Zins plus 2 % Tilgung")}
</details>
<details class="rc-more"><summary>Annahmen <span>anpassen</span></summary>
<div class="row2">{num("jahre", "Betrachtungszeitraum", "10", "Jahre")}{num("steuer", "Ihr Steuersatz", "35", "%", "Persönlicher Grenzsteuersatz")}</div>
<div class="row2">{num("wachstum", "Wertsteigerung", "2,0", "% p. a.")}{num("mietplus", "Mietsteigerung", "2,0", "% p. a.")}</div>
<div class="row2">{num("anlage", "Rendite Geldanlage", "4,0", "% p. a.", "vor Abgeltungsteuer")}{num("vk", "Verkaufskosten", "3,6", "%", "Makler und Nebenkosten")}</div>
</details>
<div class="rc-next" data-nextbox>
<p class="rc-next-t" data-o="nexttxt">Noch 5 Angaben bis zu Ihrem Ergebnis.</p>
<div class="reveal-field" data-go-wrap><div><button type="button" class="btn rc-go" data-go>Ergebnis kostenfrei anfordern &gt;&gt;</button></div></div>
</div>
</form>

<div class="rc-out">
<div class="panel rc-gate" id="anfrage" data-lead>
<div class="rc-gate-head"><picture><source srcset="/assets/img/matthias-buchert.webp" type="image/webp"><img src="/assets/img/matthias-buchert.jpg" width="600" height="750" alt="Matthias Buchert" loading="lazy"></picture>
<div><p class="rc-lead-k">Ihr Ergebnis</p><h3 data-o="gateh">Noch 5 Angaben bis zu Ihrem Ergebnis</h3></div></div>
<div class="reveal-field open" data-pending><div><div class="rc-pend">
<div class="rc-prog" aria-hidden="true"><span data-o="prog"></span></div>
<ol class="rc-checks">
<li data-step="wert"><i></i>Marktwert und Herkunft des Werts</li>
<li data-step="miete"><i></i>Kaltmiete, eingegeben oder berechnet</li>
<li data-step="kosten"><i></i>Nicht umlagefähige Kosten</li>
<li data-step="nutzung"><i></i>Aktuelle Nutzung</li>
<li data-step="kauf"><i></i>Kaufjahr und Kaufpreis</li>
</ol>
<p class="rc-pend-t">Füllen Sie Ihre Angaben Schritt für Schritt aus. Danach können Sie Ihr Ergebnis kostenfrei anfordern.</p>
</div></div></div>
<div class="reveal-field" data-ready><div><div class="rc-ready">
<div class="rc-teaser" aria-hidden="true">
<div class="rc-two"><div class="rc-opt"><span>Jetzt verkaufen</span><strong>000.000 €</strong><em data-o="tj1">nach 10 Jahren</em></div><div class="rc-opt"><span>Vermieten</span><strong>000.000 €</strong><em data-o="tj2">nach 10 Jahren</em></div></div>
<span class="rc-lock"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 10V7a5 5 0 0 1 10 0v3" fill="none" stroke="currentColor" stroke-width="2"/><rect x="4" y="10" width="16" height="11" rx="3" fill="currentColor"/></svg>Kostenfrei per E-Mail</span>
</div>
<p class="rc-lead-t" data-o="leadt"></p>
<ul class="rc-lead-list"><li>Ihr Vermögen nach 10 Jahren: Verkaufen und Vermieten im direkten Vergleich</li><li>Die zulässige Miete nach Mietspiegel 2026 und Mietpreisbremse</li><li>Steuern, Mietrendite und monatlicher Überschuss</li><li>Dazu meine persönliche Einschätzung als Makler aus Mitte</li></ul>
<button type="button" class="btn rc-open" data-open>Ergebnis kostenfrei anfordern &gt;&gt;</button>
</div></div></div>
<div class="reveal-field" data-formbox><div>
<div class="rc-lead-body">
<input type="hidden" name="anliegen" value="Marktwertberechnung" form="rechner">
<div class="field"><label for="rc-adresse">Adresse der Wohnung *</label><input id="rc-adresse" form="rechner" name="adresse" type="text" placeholder="Straße, Hausnummer, PLZ" minlength="6" required></div>
<div class="field"><label for="rc-name">Ihr Name *</label><input id="rc-name" form="rechner" name="name" type="text" autocomplete="name" placeholder="Vor- und Nachname" minlength="3" required></div>
<div class="row2"><div class="field"><label for="rc-tel">Telefon *</label><input id="rc-tel" form="rechner" name="telefon" type="tel" autocomplete="tel" placeholder="0170 1234567" required></div><div class="field"><label for="rc-email">E-Mail *</label><input id="rc-email" form="rechner" name="email" type="email" autocomplete="email" placeholder="name@beispiel.de" required></div></div>
<div class="consent"><input id="rc-einwilligung" form="rechner" name="einwilligung" type="checkbox" value="ja" required><label for="rc-einwilligung">Ich willige ein, dass meine Angaben zur Bearbeitung meiner Anfrage verarbeitet werden und ich dazu per E-Mail und Telefon kontaktiert werde, auch durch meinen Kooperationspartner Evernest GmbH. Widerruf jederzeit möglich. Details in der <a href="/datenschutz/">Datenschutzerklärung</a>.</label></div>
<div class="errors" role="alert" data-rc-errors hidden></div>
<button class="btn rc-send" type="submit" form="rechner" data-send>Ergebnis kostenfrei anfordern &gt;&gt;</button>
<p class="rc-micro"><span>Kostenlos</span><span>Innerhalb von 24 Stunden</span><span>Persönlich geprüft</span></p>
</div>
</div></div>
</div>
<p class="note rc-note">Alle Angaben dienen nur der Orientierung und sind ohne Gewähr. Vereinfachte Modellrechnung, keine Steuer-, Rechts- oder Anlageberatung. Nicht berücksichtigt sind unter anderem Vorfälligkeitsentschädigung, Leerstand und größere Sanierungen.</p>
<div class="rc-hidden" hidden>
<div class="panel rc-res">
<p class="rc-k">Ihr Vermögen aus der Wohnung nach <b data-o="jahre">10</b> Jahren</p>
<div class="rc-two">
<div class="rc-opt" data-win="sell"><span>Jetzt verkaufen</span><strong data-o="sell">–</strong><em data-o="sellr">Erlös angelegt</em></div>
<div class="rc-opt" data-win="rent"><span>Vermieten</span><strong data-o="rent">–</strong><em data-o="rentr">danach verkauft</em></div>
</div>
<p class="rc-verdict" data-o="verdict"></p>
<div class="rc-chart" aria-hidden="true"><svg viewBox="0 0 320 140" preserveAspectRatio="none" data-o="chart"></svg><div class="rc-axis" data-o="axis"></div><div class="rc-legend"><span class="l-sell">Verkaufen</span><span class="l-rent">Vermieten</span></div></div>
<dl class="rc-facts">
<div><dt>Nettoerlös bei Verkauf heute</dt><dd data-o="netto">–</dd></div>
<div><dt>Davon Steuer auf den Gewinn</dt><dd data-o="spek">–</dd></div>
<div><dt>Mietrendite nach Kosten</dt><dd data-o="rendite">–</dd></div>
<div><dt>Monatlich bei Vermietung, nach Steuern</dt><dd data-o="cf">–</dd></div>
</dl>
<ul class="rc-hints" data-o="hints"></ul>
</div>
</div>
</div>
</div>
</div>
</section>

<section class="section" aria-labelledby="faq-h">
<div class="wrap prose" style="gap:18px;display:flex;flex-direction:column">
<p class="eyebrow">Verkaufen oder vermieten I Worauf es ankommt</p>
<h2 id="faq-h">Häufige Fragen</h2>
<div class="faq">{faq_html}</div>
</div>
</section>
<button type="button" class="rc-mini" data-mini hidden><span><b>Ihr Ergebnis ist berechnet</b></span><i>Kostenfrei anfordern &gt;&gt;</i></button>
'''
    # nach site.js laden: rechner.js nutzt von dort Sprache und Zahlenformat (window.BI)
    out += FOOTER.replace("</body>", f'<script src="/assets/js/rechner.js?v={ASSET_VERSION}" defer></script>\n</body>')
    write(path, out)


if __name__ == "__main__":
    page_home(); page_sell(); page_buy()
    for k in DIST: page_district(k)
    page_vermietet(); page_ads(); page_rechner(); page_thanks(); page_thanks_callback(); page_error(); page_imprint(); page_privacy(); seo_files()
    en.pruefe()
    print("ok")
