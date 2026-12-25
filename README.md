# buchert-immobilien.de

Statische Website von Buchert Immobilien – Der Mitte-Makler. Stand: 18.12.2026.

## Aufbau

| Ordner / Datei | Inhalt |
| --- | --- |
| `build/build.py` | Generator: erzeugt alle HTML-Seiten, die Sitemap und `llms.txt` in `site/` |
| `build/uebersetzung.py` | Erzeugt aus jeder deutschen Seite die englische Fassung unter `site/en/` |
| `build/en.json` | Alle englischen Übersetzungen (deutscher Text → englischer Text) |
| `build/bezirke-svg.json` | Kartendaten der Berliner Bezirke |
| `site/` | Fertige Website, genau so, wie sie auf IONOS im Ordner `/Immo` liegt |
| `site/assets/css/site.css` | Alle Styles (wird direkt bearbeitet, nicht generiert) |
| `site/assets/js/site.js` | Allgemeines JavaScript (Formulare, Animationen, Laufband, Ablauf) |
| `site/assets/js/rechner.js` | Rechner „Verkaufen oder vermieten?“ inkl. Mietspiegel 2026 |
| `site/anfrage.php` | Formular-Versand per Mail (Empfänger: matthias.buchert@evernest.com) |
| `site/kundenmail.php` | Texte und Gestaltung der automatischen Bestätigungs-E-Mails an Kunden |
| `site/favicon.ico`, `site/favicon-32x32.png`, `site/assets/img/icon-*.png` | Website-Symbol und App-Icons (fertige Bilddateien; `manifest.json` und `favicon.svg` erzeugt der Generator) |
| `data/mietspiegel2026.json` | Berliner Mietspiegel 2026, aus der offiziellen Tabelle übernommen |
| `tools/smartphone-varianten.py` | Die drei Smartphone-Entwürfe A/B/C (B ist live) |

## Seite neu bauen

```
cd build
python3 build.py
```

Bei jeder Änderung an CSS oder JS in `build.py` die Konstante `ASSET_VERSION` hochzählen, damit Browser die neuen Dateien laden.

## Veröffentlichen

Läuft über GitHub Actions (`.github/workflows/veroeffentlichen.yml`):

- Bei jedem Push auf `main` und bei Pull Requests wird die Seite gebaut und geprüft, ob `site/` zum Generator passt. Live geht dabei nichts.
- Live schalten: auf GitHub unter **Actions → „Website bauen und veröffentlichen“ → „Run workflow“** (Zweig `main`). Der Workflow baut die Seite, lädt `site/` per SFTP nach `/Immo` hoch (inkl. `.htaccess`, auf dem Server wird nichts gelöscht), leert danach den Cloudflare-Zwischenspeicher („Purge Everything“) und prüft, ob die Startseite antwortet.

Benötigte Secrets (Settings → Secrets and variables → Actions → Secrets):

| Secret | Woher |
| --- | --- |
| `SFTP_HOST` | IONOS → Hosting → SFTP & SSH, z. B. `access-….webspace-data.io` |
| `SFTP_USER` | eigener SFTP-Benutzer für den Upload |
| `SFTP_PASSWORD` | Passwort dieses Benutzers |
| `CF_ZONE_ID` | Cloudflare → buchert-immobilien.de → Übersicht, rechts „Zone ID“ |
| `CF_API_TOKEN` | Cloudflare → My Profile → API Tokens, nur Recht „Zone → Cache Purge“ für diese Domain |

Optional als Variable `SFTP_DIR`, falls der Zielordner nicht `/Immo` ist.

Notfalls weiter von Hand: Inhalt von `site/` per SFTP nach `/Immo` hochladen, danach in Cloudflare unter Caching → Configuration „Purge Everything“.

## Infrastruktur

- Domain und Webhosting: IONOS (Webhosting Plus), Website-Ordner `/Immo`
- DNS und Zwischenspeicher: Cloudflare (kostenloser Tarif), Nameserver adam.ns.cloudflare.com und sreeni.ns.cloudflare.com
- Cache-Regel in Cloudflare: alles außer `.php` wird einen Tag zwischengespeichert
- Mail läuft weiter über IONOS (MX, SPF, DKIM in Cloudflare eingetragen)
- Google Ads: Konto 867-564-6854, Kampagne „Suche – Verkäufer Mitte“, Landingpage `/wohnung-bewerten-mitte/` (noindex)
