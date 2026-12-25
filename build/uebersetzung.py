"""Englische Fassung der Website.

build.py erzeugt jede Seite auf Deutsch. uebersetze() macht daraus die englische Seite unter /en/.
Alle Übersetzungen stehen in en.json. Fehlt dort ein Text, bricht der Build ab und nennt ihn.
So kann keine Seite halb deutsch, halb englisch online gehen.

Schlüssel in en.json:
- deutscher Text wie auf der Seite, Auszeichnungen ohne Attribute, z. B. "Details in der <a>Datenschutzerklärung</a>."
- Zahlen, die sich regelmäßig ändern (Marktdaten, Preise, Bewertungen), stehen als {1}, {2} … im Schlüssel.
  Zahlen und Daten werden dann automatisch in englische Schreibweise gebracht.
"""
import html, json, os, re

DOMAIN = "https://buchert-immobilien.de"
PFADE = {
    "/": "/en/",
    "/verkaufen/": "/en/sell/",
    "/kaufen/": "/en/buy/",
    "/wohnung-verkaufen-berlin-mitte/": "/en/sell-apartment-berlin-mitte/",
    "/vermietete-wohnung-verkaufen/": "/en/sell-rented-apartment/",
    "/verkaufen-oder-vermieten/": "/en/sell-or-rent-out/",
    "/wohnung-bewerten-mitte/": "/en/apartment-valuation-mitte/",
    "/danke/": "/en/thank-you/",
    "/danke/rueckruf/": "/en/thank-you/callback/",
    "/fehler/": "/en/error/",
    "/impressum/": "/en/legal-notice/",
    "/datenschutz/": "/en/privacy/",
}
FESTE_LINKS = {  # Adressen mit eigener englischer Fassung, Dateien mit deutscher Sprachangabe
    "https://privacy.microsoft.com/de-de/privacystatement": "https://privacy.microsoft.com/en-gb/privacystatement",
    "https://policies.google.com/privacy": "https://policies.google.com/privacy?hl=en",
    "/manifest.json": "/en/manifest.json",
}
TELEFON = ("0151 44241999", "+49 151 44241999")
MONATE = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
INLINE = {"a", "strong", "b", "em", "br"}
ATTRIBUTE = ("alt", "aria-label", "aria-roledescription", "placeholder", "title", "data-title")
META = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
# Firma, Person und Website behalten Kennung und Adresse, damit Google sie sprachübergreifend erkennt
KENNUNGEN = {DOMAIN + "/#organisation", DOMAIN + "/#matthias-buchert", DOMAIN + "/#website"}
SCHEMA_TEXTE = {"name", "description", "jobTitle", "serviceType", "text", "knowsAbout"}

TOKEN = re.compile(r"<!--.*?-->|<(script|style)\b.*?</\1>|<[^>]+>|[^<]+", re.S)
TAGNAME = re.compile(r"</?([a-zA-Z0-9]+)")
ZAHL = re.compile(r"\d[\d.,]*\d|\d")
BUCHSTABE = re.compile(r"[^\W\d_]")
PFEIL = re.compile(r"\s*(?:>>|»)$")

_daten = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "en.json"), encoding="utf-8"))
_texte = {**{t: t for t in _daten["gleich"]}, **_daten["texte"]}
_ohne_tags = {re.sub(r"</?[a-z]+>", "", k): re.sub(r"</?[a-z]+>", "", v) for k, v in _texte.items()}
fehlend, benutzt = {}, set()


def zahl(z):
    """Deutsche Schreibweise → englische: 9.374 → 9,374 · 41,88 → 41.88 · 22.12.2026 → 22 December 2026"""
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", z)
    if m:
        return f"{int(m[1])} {MONATE[int(m[2]) - 1]} {m[3]}"
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?|\d+,\d+", z):
        return z.translate(str.maketrans(".,", ",."))
    return z


def nur_zahlen(t):
    t = ZAHL.sub(lambda m: zahl(m[0]), t)
    return re.sub(r"(\d[\d.,]*)\s€", r"€\1", t)


def text(t, seite):
    """Einen Text ohne umgebende Leerzeichen übersetzen. Tags sind darin schon ohne Attribute."""
    t = re.sub(r"[ \t\r\n]+", " ", t)
    if not BUCHSTABE.search(re.sub(r"</?[a-z]+>|m²", "", t)):
        return nur_zahlen(t)
    pfeil = PFEIL.search(t)
    if pfeil:
        return text(t[:pfeil.start()], seite) + pfeil[0]
    for liste in (_texte, _ohne_tags):
        if t in liste:
            benutzt.add(t)
            return liste[t]
    zahlen = [m[0] for m in ZAHL.finditer(t)]
    n = iter(range(1, len(zahlen) + 1))
    muster = ZAHL.sub(lambda m: "{%d}" % next(n), t)
    if zahlen and muster in _texte:
        benutzt.add(muster)
        return re.sub(r"\{(\d+)\}", lambda m: zahl(zahlen[int(m[1]) - 1]), _texte[muster])
    fehlend.setdefault(t, seite)
    return t


def _segment(tokens, seite):
    """Folge aus Text und Inline-Tags. Steht Text außerhalb der Tags, wird alles als ein Satz übersetzt."""
    if not any(not t.startswith("<") and t.strip() for t in tokens):
        return "".join(_tag(t, seite) for t in tokens)
    tiefe, freier_text = 0, False
    for t in tokens:
        if t.startswith("</"):
            tiefe -= 1
        elif t.startswith("<"):
            tiefe += TAGNAME.match(t)[1] != "br"
        elif tiefe <= 0 and BUCHSTABE.search(html.unescape(t).replace("m²", "")):
            freier_text = True
    if not freier_text or tiefe != 0:
        aus, i = "", 0
        while i < len(tokens):
            t = tokens[i]
            if not t.startswith("<"):
                aus += _satz([t], seite)
            elif t.startswith("</") or TAGNAME.match(t)[1] == "br":
                aus += t
            else:
                name, offen, j = TAGNAME.match(t)[1], 1, i + 1
                while j < len(tokens) and offen:
                    if tokens[j].startswith("<") and TAGNAME.match(tokens[j])[1] == name:
                        offen += -1 if tokens[j].startswith("</") else 1
                    j += 1
                if offen:  # Ende liegt hinter einem Block-Tag
                    aus += _tag(t, seite)
                else:
                    aus += _tag(t, seite) + _segment(tokens[i + 1:j - 1], seite) + tokens[j - 1]
                    i = j - 1
            i += 1
        return aus
    return _satz(tokens, seite)


def _satz(tokens, seite):
    roh = "".join(tokens)
    if not roh.strip():
        return roh
    vorn, hinten = roh[:len(roh) - len(roh.lstrip(" \n\t"))], roh[len(roh.rstrip(" \n\t")):]
    tags, teile = {}, []
    for t in tokens:
        if t.startswith("<"):
            name = TAGNAME.match(t)[1]
            if t.startswith("</"):
                teile.append(f"</{name}>")
            else:
                tags.setdefault(name, []).append(_tag(t, seite))
                teile.append(f"<{name}>")
        else:
            teile.append(html.unescape(t))
    en = text("".join(teile).strip(" \n\t"), seite)
    aus = ""
    for stueck in re.split(r"(</?(?:%s)>)" % "|".join(INLINE), en):
        m = re.fullmatch(r"<([a-z]+)>", stueck)
        if m:
            aus += tags[m[1]].pop(0)
        elif re.fullmatch(r"</[a-z]+>", stueck):
            aus += stueck
        else:
            aus += html.escape(stueck, quote=False).replace("\u00a0", "&nbsp;")
    if any(tags.values()):
        raise SystemExit(f"en.json: In der Übersetzung fehlen Auszeichnungen (Seite {seite}): {en}")
    return vorn + aus + hinten


def link(u):
    if u in FESTE_LINKS:
        return FESTE_LINKS[u]
    m = re.fullmatch(r"(%s)?(/[^?#]*)([?#].*)?" % re.escape(DOMAIN), u)
    return (m[1] or "") + PFADE[m[2]] + (m[3] or "") if m and m[2] in PFADE else u


def _tag(t, seite):
    if not t.startswith("<") or t.startswith(("</", "<!")):
        return t
    name = TAGNAME.match(t)[1]
    meta = re.search(r'\b(?:name|property)="([^"]*)"', t) if name == "meta" else None

    def attr(m):
        k, v = m[1], html.unescape(m[2])
        if k in ATTRIBUTE or (k == "content" and meta and meta[1] in META):
            v = text(v, seite) if v else v
        elif k == "href" or (k == "content" and meta and meta[1] == "og:url"):
            v = link(v)
        elif k == "value" and name == "input" and "inputmode=" in t:
            v = nur_zahlen(v)
        else:
            return m[0]
        return f' {k}="{html.escape(v, quote=True)}"'
    return re.sub(r'\s([a-zA-Z-]+)="([^"]*)"', attr, t)


def _schema(x, seite, k=""):
    if isinstance(x, dict):
        if x.get("@id") in KENNUNGEN and "url" in x:
            return {a: b if a == "url" else _schema(b, seite, a) for a, b in x.items()}
        return {a: _schema(b, seite, a) for a, b in x.items()}
    if isinstance(x, list):
        return [_schema(b, seite, k) for b in x]
    if isinstance(x, str):
        if k in SCHEMA_TEXTE:
            return text(x, seite)
        if k in ("@id", "url", "item") and x not in KENNUNGEN:
            return link(x)
        if k == "inLanguage" and x == "de":  # Sprache der einzelnen Seite, die Website selbst nennt "de-DE" und "en"
            return "en"
    return x


def fragment(h, seite):
    aus, lauf = [], []

    def leeren():
        if lauf:
            aus.append(_segment(list(lauf), seite))
            lauf.clear()
    for m in TOKEN.finditer(h):
        t = m[0]
        if t.startswith("<!--"):
            leeren()
            if re.fullmatch(r"<!--[A-Z]+-->", t):  # Platzhalter aus build.py
                aus.append(t)
        elif m[1]:
            leeren()
            s = re.fullmatch(r'(<script type="application/ld\+json">)(.*)(</script>)', t, re.S)
            aus.append(s[1] + json.dumps(_schema(json.loads(s[2]), seite), ensure_ascii=False, separators=(",", ":")) + s[3] if s else t)
        elif not t.startswith("<") or TAGNAME.match(t) and TAGNAME.match(t)[1] in INLINE:
            lauf.append(t)
        else:
            leeren()
            aus.append(_tag(t, seite))
    leeren()
    return "".join(aus)


def uebersetze(h, seite):
    # Auswahlfelder senden weiter die deutschen Werte, damit die Anfrage bei Matthias auf Deutsch ankommt
    h = re.sub(r"<option( selected)?>([^<]*)</option>", r'<option value="\2"\1>\2</option>', h)
    h = h.replace(*TELEFON)
    h = fragment(h, seite)
    h = h.replace('<html lang="de">', '<html lang="en">').replace('content="de_DE"', 'content="en_GB"')
    h = re.sub(r'(<form\b[^>]*action="/anfrage\.php"[^>]*>)', r'\1\n<input type="hidden" name="sprache" value="en">', h)
    return h


def pruefe():
    """Am Ende des Builds: Abbruch, wenn Texte ohne Übersetzung übrig sind."""
    if fehlend:
        raise SystemExit("Diese Texte fehlen in build/en.json (deutscher Text, Seite):\n" + "\n".join(f"{json.dumps(t, ensure_ascii=False)}  [{s}]" for t, s in fehlend.items()))
    alt = [k for k in _texte if k not in benutzt]
    if alt:
        print("Hinweis: nicht mehr benutzt in en.json:\n" + "\n".join("  " + a for a in alt))
