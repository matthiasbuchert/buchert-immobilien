# Hinweise für Claude Code

- Website von Matthias Buchert, Immobilienmakler in Berlin-Mitte („Der Mitte-Makler“). Ziel: Eigentümer-Anfragen (Verkäufer von Eigentumswohnungen).
- HTML wird ausschließlich über `build/build.py` erzeugt. Nie HTML in `site/` direkt ändern, sondern im Generator, dann `python3 build/build.py`.
- CSS (`site/assets/css/site.css`) und JS (`site/assets/js/*.js`) werden direkt bearbeitet. Danach `ASSET_VERSION` in `build.py` hochzählen.
- Englische Fassung: `build.py` erzeugt aus jeder deutschen Seite automatisch die englische unter `/en/`. Übersetzungen stehen in `build/en.json` (Regeln in `build/uebersetzung.py`). Neue oder geänderte deutsche Texte dort mitübersetzen, sonst bricht der Build ab und nennt den fehlenden Text. Texte in JS über `L("deutsch", "englisch")`, Kunden-Mails in `kundenVorlage()` und `kundenVorlageEn()` immer beide ändern. Anfragen kommen bei Matthias immer auf Deutsch an.
- Design: Schrift Geist, Schwarz/Weiß, warmes Grau `#ECEAE5`, Akzent Orange `#FF7A2F`, große Rundungen, ruhige Apple-artige Animationen, `prefers-reduced-motion` beachten.
- Sprache auf der Website: Deutsch, Sie-Form (englische Fassung: britisches Englisch, „apartment“, „The Mitte Agent“). Bewertungen nur mit Initialen. Die Note 5,0 immer zusammen mit Anzahl, Zeitraum und Stand laut Google (`GOOGLE_*` in `build.py`), Überschrift „Ausgewählte Google-Bewertungen“, Hinweis zur fehlenden Prüfung beibehalten.
- Evernest-Vorgaben: Akquise-Werbung nur für den Bezirk Mitte.
- Rechtliches: Einwilligungstext mit Hinweis auf Evernest-CRM nicht ohne Rücksprache ändern; Rechner-Ergebnisse „ohne Gewähr“.
- Freigabe-Regel (gilt für alle Landingpages, Rechner und Formulare): Kunden erhalten nie automatisch eine E-Mail mit berechneten Werten, nur eine Eingangsbestätigung. Ergebnisse gehen als Entwurf an Matthias, er gibt sie frei und sendet sie selbst (`freigabeText` in `site/anfrage.php`). Seitentexte versprechen kein Ergebnis „sofort per E-Mail“.
- Nach dem Hochladen immer den Cloudflare-Zwischenspeicher leeren.
- Zugangsdaten (SFTP, Cloudflare, Google) nie in Dateien oder Chats schreiben; nur als Secrets im Repository.
