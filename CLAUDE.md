# Hinweise für Claude Code

- Website von Matthias Buchert, Immobilienmakler in Berlin-Mitte („Der Mitte-Makler“). Ziel: Eigentümer-Anfragen (Verkäufer von Eigentumswohnungen).
- HTML wird ausschließlich über `build/build.py` erzeugt. Nie HTML in `site/` direkt ändern, sondern im Generator, dann `python3 build/build.py`.
- CSS (`site/assets/css/site.css`) und JS (`site/assets/js/*.js`) werden direkt bearbeitet. Danach `ASSET_VERSION` in `build.py` hochzählen.
- Design: Schrift Geist, Schwarz/Weiß, warmes Grau `#ECEAE5`, Akzent Orange `#FF7A2F`, große Rundungen, ruhige Apple-artige Animationen, `prefers-reduced-motion` beachten.
- Sprache auf der Website: Deutsch, Sie-Form. Bewertungen nur mit Initialen, ohne Anzahl, nur der Durchschnitt 5,0.
- Evernest-Vorgaben: Akquise-Werbung nur für den Bezirk Mitte.
- Rechtliches: Einwilligungstext mit Hinweis auf Evernest-CRM nicht ohne Rücksprache ändern; Rechner-Ergebnisse „ohne Gewähr“.
- Nach dem Hochladen immer den Cloudflare-Zwischenspeicher leeren.
- Zugangsdaten (SFTP, Cloudflare, Google) nie in Dateien oder Chats schreiben; nur als Secrets im Repository.
