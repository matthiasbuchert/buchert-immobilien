# Spec: Use efficient cache lifetimes

- Spec ID: e796d241-ec87-4878-97ad-1520b36a7f63
- Typ: optimization · Priorität: normal · Quelle: seo_scan (Lighthouse) · Modul: performance
- Betroffene URL: https://buchert-immobilien.de/
- Dashboard: https://www.rampify.dev/clients/2957918c-8bd1-4675-acd3-29a3b7c9c048/features/e796d241-ec87-4878-97ad-1520b36a7f63

## Beschreibung

A long cache lifetime can speed up repeat visits to your page.
https://developer.chrome.com/docs/performance/insights/cache

Estimated savings: 17 KiB · Performance score: 96/100 (mobile)

| Datei | Größe (Bytes) | Cache-Dauer | Verschwendet (Bytes) |
|---|---|---|---|
| /assets/js/site.js | 10756 | 0 | 10756 |
| static.cloudflareinsights.com/beacon.min.js | 10611 | 1 Tag | 4244 |
| /assets/leitfaden/leitfaden.js | 2247 | 0 | 2247 |
| /cdn-cgi/scripts/…/email-decode.min.js (Cloudflare) | 1251 | 2 Tage | 375 |

## Aktuelle Aufgabe

- [ ] 22098dee-b036-4be8-9b7e-25291e4715bd: Fix: Use efficient cache lifetimes (frontend)
  Address this Lighthouse opportunity to improve page load performance. Run a new scan to verify the fix.

## Abnahmekriterium

- [ ] 7e10a98e-45c7-464d-9c27-71c9671beeba (Pflicht, automated_test): Use efficient cache lifetimes no longer flagged by Lighthouse.
  Re-scan confirms this opportunity is resolved or no longer impacts performance.
