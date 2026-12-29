/* Buchert Immobilien – Formulare und Rechner. Ohne JavaScript bleiben alle Felder sichtbar und die Formulare funktionieren trotzdem. */
(function () {
  "use strict";

  // Englische Seiten (/en/): Texte über L("deutsch", "englisch"), Zahlen in englischer Schreibweise
  var EN = document.documentElement.lang === "en";
  var L = function (de, en) { return EN ? en : de; };
  // Eingabe → Zahl. Auf Englisch ist das Komma das Tausenderzeichen; "450.000" wird trotzdem als 450000 verstanden.
  var num = function (v) {
    v = String(v).replace(/[\s€]/g, "");
    if (EN) v = /^\d{1,3}(\.\d{3})+$/.test(v) ? v.replace(/\./g, "") : v.replace(/,/g, "");
    else v = v.replace(/\./g, "").replace(",", ".");
    var n = parseFloat(v);
    return isFinite(n) ? n : 0;
  };
  var eur = function (n) { return EN ? "€" + Math.round(n).toLocaleString("en-GB") : Math.round(n).toLocaleString("de-DE") + " €"; };
  var tausender = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, L(".", ",")); };
  window.BI = { EN: EN, L: L, num: num };

  // Sprachwechsel: Angaben in der Adresse (z. B. Herkunft, Referenz) mitnehmen
  document.querySelectorAll("a[data-sprache]").forEach(function (a) {
    a.addEventListener("click", function () { a.href = a.pathname + location.search + location.hash; });
  });

  // Englische Formulare: Zahlen in deutscher Schreibweise senden, damit sie in der Anfrage eindeutig sind
  if (EN) document.addEventListener("formdata", function (e) {
    e.target.querySelectorAll('input[inputmode="numeric"][name],input[inputmode="decimal"][name]').forEach(function (i) {
      if (!i.disabled && /^[\d.,\s€]*\d[\d.,\s€]*$/.test(i.value) && !/jahr|seit/.test(i.name)) {
        e.formData.set(i.name, num(i.value).toLocaleString("de-DE", { maximumFractionDigits: 2 }));
      }
    });
  });

  // Zeitstempel gegen Spam-Bots
  document.querySelectorAll('input[name="ts"]').forEach(function (i) { i.value = String(Date.now()); });

  // ---------- Bezirkskarte (Weitere Bezirke) ----------
  document.querySelectorAll("[data-more]").forEach(function (det) {
    var form = det.closest("form");
    var panel = det.querySelector("[data-more-panel]");
    var lab = det.querySelector("[data-more-label]");
    var summary = det.querySelector("summary");
    var box = function (name) { return form.querySelector('input[name="bezirke[]"][value="' + name + '"]'); };
    var paths = det.querySelectorAll(".bmap path");
    var others = det.querySelectorAll('.more-list input[type="checkbox"]');
    function sync() {
      paths.forEach(function (p) {
        var b = box(p.getAttribute("data-b")), on = !!(b && b.checked);
        p.classList.toggle("on", on);
        var t = det.querySelector('.bmap text[data-l="' + p.getAttribute("data-b") + '"]');
        if (t) t.classList.toggle("on", on);
      });
      var sel = Array.prototype.filter.call(others, function (i) { return i.checked; }).map(function (i) { return i.value; });
      det.classList.toggle("has-sel", sel.length > 0);
      lab.textContent = sel.length ? sel.join(", ") : L("Auf der Karte wählen", "Choose on the map");
    }
    function open() { det.open = true; document.body.classList.add("map-open"); var x = det.querySelector(".more-x"); if (x) x.focus(); sync(); }
    function close() { det.open = false; document.body.classList.remove("map-open"); summary.focus(); }
    summary.addEventListener("click", function (e) { e.preventDefault(); det.open ? close() : open(); });
    det.querySelectorAll("[data-more-close]").forEach(function (b) { b.addEventListener("click", close); });
    panel.addEventListener("click", function (e) { if (e.target === panel) close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && det.open) close(); });
    paths.forEach(function (p) {
      p.addEventListener("click", function () {
        var b = box(p.getAttribute("data-b"));
        if (b) { b.checked = !b.checked; b.dispatchEvent(new Event("change", { bubbles: true })); }
      });
    });
    form.addEventListener("change", function (e) { if (e.target.name === "bezirke[]") sync(); });
    sync();
  });

  // ---------- Kontaktfenster ----------
  var modal = document.querySelector("[data-modal]");
  if (modal) {
    var lastLink = null;
    var openModal = function (thema) {
      var th = modal.querySelector("[data-contact-thema]");
      if (th) th.value = thema || "Allgemeine Anfrage";
      modal.classList.add("open"); document.body.classList.add("map-open");
      var first = modal.querySelector("input:not([type=hidden]):not([tabindex='-1'])");
      if (first) first.focus();
    };
    var closeModal = function () {
      modal.classList.remove("open"); document.body.classList.remove("map-open");
      if (location.hash === "#kontakt") history.replaceState(null, "", location.pathname + location.search);
      if (lastLink) lastLink.focus();
    };
    document.addEventListener("click", function (e) {
      var a = e.target.closest('a[href="#kontakt"]');
      if (a) { e.preventDefault(); lastLink = a; openModal(a.getAttribute("data-contact")); }
    });
    modal.querySelectorAll("[data-modal-close]").forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); closeModal(); }); });
    modal.addEventListener("click", function (e) { if (e.target === modal) closeModal(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && modal.classList.contains("open")) closeModal(); });
    if (location.hash === "#kontakt") openModal();
    var cf = modal.querySelector("[data-contact-form]");
    cf.addEventListener("submit", function (e) {
      var box = cf.querySelector("[data-errors]");
      if (!cf.checkValidity()) {
        e.preventDefault();
        box.textContent = L("Bitte geben Sie Name, E-Mail-Adresse und Telefonnummer an und bestätigen Sie die Einwilligung.", "Please enter your name, email address and phone number and confirm your consent.");
        box.hidden = false;
      }
    });
  }

  // ---------- Google-Bewertungen: Wechsel, Fortschritt, Wischen ----------
  document.querySelectorAll("[data-rv]").forEach(function (rv) {
    var slides = rv.querySelectorAll("[data-rv-slide]");
    var dots = rv.querySelectorAll("[data-rv-dot]");
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var DUR = 7000, i = 0, timer = null, paused = false;
    rv.style.setProperty("--rv-dur", DUR / 1000 + "s");
    function show(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) {
        var on = k === i;
        s.classList.toggle("is-active", on);
        if (on) s.removeAttribute("aria-hidden"); else s.setAttribute("aria-hidden", "true");
      });
      dots.forEach(function (d, k) {
        d.classList.remove("is-active");
        if (k === i) { void d.offsetWidth; d.classList.add("is-active"); }
      });
      schedule();
    }
    function schedule() {
      clearTimeout(timer);
      if (still || paused || slides.length < 2) return;
      timer = setTimeout(function () { show(i + 1); }, DUR);
    }
    dots.forEach(function (d) { d.addEventListener("click", function () { show(parseInt(d.getAttribute("data-rv-dot"), 10)); }); });
    var stage = rv.querySelector(".rv-stage");
    stage.addEventListener("mouseenter", function () { paused = true; rv.classList.add("is-paused"); clearTimeout(timer); });
    stage.addEventListener("mouseleave", function () { paused = false; rv.classList.remove("is-paused"); show(i); });
    var x0 = null;
    stage.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    stage.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1));
    });
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { rv.classList.add("rv-in"); if (!timer) show(i); }
          else { clearTimeout(timer); timer = null; }
        });
      }, { threshold: 0.3 });
      io.observe(rv);
    } else { rv.classList.add("rv-in"); show(0); }
  });

  // ---------- Marktdaten: Zahlen hochzählen ----------
  document.querySelectorAll("[data-mk]").forEach(function (mk) {
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function run() {
      mk.classList.add("mk-in");
      if (still) return;
      mk.querySelectorAll("[data-count]").forEach(function (el) {
        var end = parseInt(el.getAttribute("data-count"), 10), t0 = null, dur = 1600;
        function step(t) {
          if (!t0) t0 = t;
          var p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
          el.textContent = tausender(Math.round(end * e));
          if (p < 1) requestAnimationFrame(step);
        }
        el.textContent = "0"; requestAnimationFrame(step);
      });
    }
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { run(); io.disconnect(); } }, { threshold: 0.35 });
      io.observe(mk);
    } else run();
  });

  // ---------- Kiez-Bild einblenden ----------
  document.querySelectorAll("[data-kiez]").forEach(function (k) {
    if (!("IntersectionObserver" in window)) { k.classList.add("kiez-in"); return; }
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { k.classList.add("kiez-in"); io.disconnect(); } }, { threshold: 0.25 });
    io.observe(k);
  });

  // ---------- Diagramme beim Scrollen aufbauen ----------
  document.querySelectorAll("[data-reveal]").forEach(function (el) {
    if (!("IntersectionObserver" in window)) { el.classList.add("rv-in2"); return; }
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { el.classList.add("rv-in2"); io.disconnect(); } }, { threshold: 0.3 });
    io.observe(el);
  });

  // ---------- Herkunft der Anfrage (aus der Webadresse, ohne Cookies) ----------
  (function () {
    var q = new URLSearchParams(location.search), teile = [];
    var src = (q.get("utm_source") || "").toLowerCase(), med = (q.get("utm_medium") || "").toLowerCase();
    if (q.get("gclid") || q.get("gbraid") || q.get("wbraid") || (src === "google" && (med === "cpc" || med === "ppc"))) teile.push("Google Ads");
    else if (src) teile.push(src + (med ? " / " + med : ""));
    if (q.get("utm_campaign")) teile.push("Kampagne: " + q.get("utm_campaign"));
    if (q.get("utm_term")) teile.push("Suchbegriff: " + q.get("utm_term"));
    if (!teile.length && document.referrer) {
      try { var h = new URL(document.referrer).hostname; if (h && h !== location.hostname) teile.push("Verweis: " + h); } catch (e) {}
    }
    teile.push("Seite: " + location.pathname);
    var wert = teile.join(" · ").slice(0, 290);
    document.querySelectorAll('input[name="quelle"]').forEach(function (i) { i.value = wert; });
  })();

  // ---------- Einwilligung, Statistik (Google Analytics, Microsoft Clarity) und Google Ads ----------
  // Ohne Einwilligung wird nichts davon geladen. window.biTrack(name, daten) meldet Ereignisse nur mit Statistik-Einwilligung.
  window.biTrack = function () {};
  var DANKE = /^\/(danke|en\/thank-you)\/$/;
  (function () {
    var cfg = window.BI_ADS; if (!cfg || !(cfg.id || cfg.ga || cfg.clarity)) return;
    var hatStat = !!(cfg.ga || cfg.clarity), hatAds = !!cfg.id;
    var TERMIN = /^\/(danke\/rueckruf|en\/thank-you\/callback)\/$/;
    var KEY = "bi-consent", box = document.querySelector("[data-cc]");
    var opts = box && box.querySelector("[data-cc-opts]");
    var cbStat = box && box.querySelector("[data-cc-stat]"), cbAds = box && box.querySelector("[data-cc-ads]");
    var okBtn = box && box.querySelector("[data-cc-ok]");
    function lies() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
    function merke(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
    // Gespeichert als "v2|<statistik>|<werbung>", z. B. "v2|1|0". Alte Werte ("granted"/"denied") galten nur für Google Ads.
    function stand() {
      var v = lies() || "";
      if (v.indexOf("v2|") === 0) { var p = v.split("|"); return { s: p[1] === "1", m: p[2] === "1", gefragt: true }; }
      if (v === "granted" || v === "denied") return { s: false, m: v === "granted", gefragt: !hatStat };
      return { s: false, m: false, gefragt: false };
    }
    function loescheCookies(praefixe) {
      var teile = location.hostname.split("."), domains = ["", location.hostname, "." + location.hostname];
      if (teile.length > 1) domains.push("." + teile.slice(-2).join("."));
      document.cookie.split(";").forEach(function (c) {
        var n = c.split("=")[0].trim();
        if (!praefixe.some(function (p) { return n.indexOf(p) === 0; })) return;
        domains.forEach(function (d) { document.cookie = n + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + (d ? "; domain=" + d : ""); });
      });
    }
    var herkunft = (function () {
      var q = new URLSearchParams(location.search), src = (q.get("utm_source") || "").toLowerCase(), med = (q.get("utm_medium") || "").toLowerCase();
      if (q.get("gclid") || q.get("gbraid") || q.get("wbraid") || (src === "google" && (med === "cpc" || med === "ppc"))) return "Google Ads";
      return src || "";
    })();

    var statLaeuft = false, gLoaded = false, gaOn = false, adsOn = false, clLoaded = false;
    function ladeGtag(s, m) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = window.gtag || function () { dataLayer.push(arguments); };
      var c = { ad_storage: m ? "granted" : "denied", ad_user_data: m ? "granted" : "denied", ad_personalization: "denied", analytics_storage: s ? "granted" : "denied" };
      if (!gLoaded) {
        gLoaded = true;
        gtag("consent", "default", c); gtag("js", new Date());
        var sc = document.createElement("script"); sc.async = true; sc.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent((s && cfg.ga) || cfg.id);
        document.head.appendChild(sc);
      } else gtag("consent", "update", c);
      if (s && cfg.ga && !gaOn) { gaOn = true; gtag("config", cfg.ga, { allow_google_signals: false, allow_ad_personalization_signals: false }); }
      if (m && cfg.id && !adsOn) {
        adsOn = true; gtag("config", cfg.id);
        // Conversion für Google Ads: Danke-Seite nach einer Bewertungsanfrage
        var q = new URLSearchParams(location.search);
        if ((DANKE.test(location.pathname) && q.get("t") === "verkauf" || TERMIN.test(location.pathname) && q.get("t") === "termin") && cfg.verkauf) gtag("event", "conversion", { send_to: cfg.id + "/" + cfg.verkauf, transaction_id: q.get("ref") || "" });
      }
    }
    function ladeClarity() {
      if (clLoaded || !cfg.clarity) return; clLoaded = true;
      window.clarity = window.clarity || function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
      var sc = document.createElement("script"); sc.async = true; sc.src = "https://www.clarity.ms/tag/" + encodeURIComponent(cfg.clarity);
      document.head.appendChild(sc);
      clarity("consentv2", { ad_Storage: "denied", analytics_Storage: "granted" });
      if (herkunft) clarity("set", "herkunft", herkunft);
    }
    function starte(st) {
      if (!st.s) loescheCookies(["_ga", "_clck", "_clsk"]);
      if (!st.m) loescheCookies(["_gcl"]);
      if ((st.s && cfg.ga) || (st.m && cfg.id)) ladeGtag(st.s, st.m);
      if (st.s) ladeClarity();
      if (st.s) {
        window.biTrack = function (name, daten) {
          try {
            if (cfg.ga && window.gtag) gtag("event", name, daten || {});
            if (cfg.clarity && window.clarity) clarity("event", name);
          } catch (e) {}
        };
        if (statLaeuft) return; statLaeuft = true;
        // Abschluss auf den Danke-Seiten
        var q = new URLSearchParams(location.search);
        // Nicht doppelt zählen, wenn jemand auf der Danke-Seite nur die Sprache wechselt
        var vonDanke = false; try { vonDanke = DANKE.test(new URL(document.referrer).pathname); } catch (e) {}
        if ((DANKE.test(location.pathname) || TERMIN.test(location.pathname) && q.get("t") === "termin") && q.get("t") && !vonDanke) biTrack("generate_lead", { formular: q.get("q") === "rechner" ? "rechner" : q.get("t") });
        if (TERMIN.test(location.pathname)) biTrack("rueckruf_termin");
      }
    }

    function zeige() {
      if (!box) return;
      var st = stand();
      if (cbStat) cbStat.checked = st.s;
      if (cbAds) cbAds.checked = st.m;
      if (opts) opts.hidden = !st.gefragt;
      setzeOkText();
      box.hidden = false; if (okBtn) okBtn.focus();
    }
    function setzeOkText() { if (okBtn) okBtn.textContent = opts && !opts.hidden ? L("Auswahl speichern", "Save selection") : L("Alle akzeptieren", "Accept all"); }
    function schliesse() { if (box) box.hidden = true; }
    function entscheide(s, m) {
      var vorher = stand();
      merke("v2|" + (s ? 1 : 0) + "|" + (m ? 1 : 0)); schliesse();
      // Widerruf: Seite neu laden, damit bereits geladene Dienste wirklich weg sind
      if ((vorher.s && !s) || (vorher.m && !m)) { location.reload(); return; }
      starte({ s: s, m: m });
    }

    var st0 = stand();
    if (st0.gefragt) starte(st0); else { if (st0.m) starte(st0); zeige(); }
    if (box) {
      okBtn.addEventListener("click", function () {
        if (opts && !opts.hidden) entscheide(cbStat ? cbStat.checked : false, cbAds ? cbAds.checked : false);
        else entscheide(hatStat, hatAds);
      });
      box.querySelector("[data-cc-deny]").addEventListener("click", function () { entscheide(false, false); });
      var mehr = box.querySelector("[data-cc-more]");
      if (mehr) mehr.addEventListener("click", function () { if (opts) { opts.hidden = false; setzeOkText(); } });
    }
    document.querySelectorAll("[data-cc-open]").forEach(function (b) { b.addEventListener("click", zeige); });
  })();

  // ---------- Ereignisse für die Statistik (nur mit Einwilligung, ohne Formularinhalte) ----------
  (function () {
    var gestartet = {};
    function formName(f) { return f.id || (f.hasAttribute("data-contact-form") ? "kontakt" : "formular"); }
    function start(e) {
      var f = e.target.closest && e.target.closest("form"); if (!f) return;
      var n = formName(f); if (gestartet[n]) return; gestartet[n] = true;
      biTrack("formular_start", { formular: n });
    }
    document.addEventListener("focusin", start);
    document.addEventListener("change", start);
    document.addEventListener("submit", function (e) { biTrack("formular_absenden", { formular: formName(e.target) }); }, true);
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a,button"); if (!a || a.closest("[data-cc]")) return;
      var href = a.getAttribute("href") || "", text = (a.textContent || "").replace(/\s+/g, " ").trim().slice(0, 60);
      if (href.indexOf("tel:") === 0) biTrack("anruf_klick", { ort: location.pathname });
      else if (href.indexOf("mailto:") === 0) biTrack("email_klick", { ort: location.pathname });
      else if (/wa\.me|whatsapp/i.test(href)) biTrack("whatsapp_klick", { ort: location.pathname });
      else if (/leitfaden.*\.pdf/i.test(href)) biTrack("leitfaden_download", { ort: location.pathname });
      else if (a.classList.contains("btn") || a.classList.contains("lp-bar-btn")) biTrack("button_klick", { text: text, ziel: href || "-" });
    });
  })();

  // ---------- Auswahl vor dem Formular: digital oder Telefontermin ----------
  function zurWahl(form) {
    var box = form.closest("[data-wahl-box]"); if (!box) return;
    form.classList.remove("is-offen");
    var w = box.querySelector("[data-wahl]"); w.classList.remove("is-zu");
    w.querySelector("h3").focus({ preventScroll: true });
  }
  document.querySelectorAll("[data-wahl-box]").forEach(function (box) {
    var w = box.querySelector("[data-wahl]");
    box.querySelectorAll("[data-wahl-zu]").forEach(function (b) {
      b.addEventListener("click", function () {
        var weg = b.getAttribute("data-wahl-zu"), form = box.querySelector('[data-auswahl="' + weg + '"]');
        w.classList.add("is-zu"); form.classList.add("is-offen");
        var h = form.querySelector(".panel-head h3"); h.tabIndex = -1; h.focus({ preventScroll: true });
        if (form.getBoundingClientRect().top < 0) window.scrollTo({ top: window.scrollY + form.getBoundingClientRect().top - 90 });
        biTrack("formular_wahl", { weg: weg });
      });
    });
  });

  // ---------- Telefontermin: die nächsten 3 Werktage (Mo bis Fr, ohne Berliner Feiertage) ----------
  function istFeiertag(d) {
    var j = d.getUTCFullYear(), md = (d.getUTCMonth() + 1) + "-" + d.getUTCDate();
    if (["1-1", "3-8", "5-1", "10-3", "12-25", "12-26"].indexOf(md) > -1) return true;
    // Ostersonntag (Gregorianischer Kalender)
    var a = j % 19, b = Math.floor(j / 100), c = j % 100, e = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30;
    var f = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - e - c % 4) % 7, g = Math.floor((a + 11 * e + 22 * f) / 451), n = e + f - 7 * g + 114;
    var ostern = Date.UTC(j, Math.floor(n / 31) - 1, n % 31 + 1);
    return [-2, 1, 39, 50].indexOf(Math.round((d.getTime() - ostern) / 864e5)) > -1;
  }
  document.querySelectorAll("[data-tage]").forEach(function (box) {
    var form = box.closest("form"), zeitBox = form.querySelector("[data-termin-zeit]"), zeit = zeitBox.querySelector("select");
    var heute = new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Berlin" }).split("-");
    var d = new Date(Date.UTC(+heute[0], heute[1] - 1, +heute[2])), n = 0, sprache = EN ? "en-GB" : "de-DE";
    function tag(x, o) { o.timeZone = "UTC"; return x.toLocaleDateString(sprache, o); }
    while (n < 3) {
      d.setUTCDate(d.getUTCDate() + 1);
      if (d.getUTCDay() % 6 === 0 || istFeiertag(d)) continue;
      n++;
      var l = document.createElement("label"), i = document.createElement("input"), s = document.createElement("span"), k = document.createElement("small");
      l.className = "opt"; i.type = "radio"; i.name = "datum"; i.required = true; i.value = d.toISOString().slice(0, 10);
      i.setAttribute("data-lang", tag(d, { weekday: "long", day: "numeric", month: "long" }));
      s.textContent = tag(d, { weekday: "long" }); k.textContent = tag(d, { day: "numeric", month: "short" });
      s.appendChild(k); l.appendChild(i); l.appendChild(s); box.appendChild(l);
    }
    function stand() {
      var t = form.querySelector('input[name="datum"]:checked'), z = form.querySelector('input[name="tageszeit"]:checked'), genau = !!z && z.value === "Uhrzeit";
      zeitBox.hidden = !genau; zeit.disabled = !genau;
      var wann = !z ? "" : genau ? (zeit.value ? L("um " + zeit.value + " Uhr", "at " + zeit.value + " (Berlin time)") : "")
        : z.value === "Vormittag" ? L("vormittags zwischen 8 und 12 Uhr", "between 8 am and 12 noon (Berlin time)") : L("nachmittags zwischen 12 und 20 Uhr", "between 12 noon and 8 pm (Berlin time)");
      form.querySelector("[data-termin-text]").textContent = t && wann ? t.getAttribute("data-lang") + ", " + wann : "";
    }
    form.addEventListener("change", stand);
    window.addEventListener("pageshow", stand);
    form.addEventListener("submit", function () { try { sessionStorage.setItem("bi-termin", form.querySelector("[data-termin-text]").textContent); } catch (x) {} });
  });

  // ---------- Mehrstufige Formulare ----------
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("form[data-steps]").forEach(function (form) {
    var steps = Array.prototype.slice.call(form.querySelectorAll("fieldset.step"));
    var title = form.querySelector("[data-step-title]");
    var label = form.querySelector("[data-step-label]");
    var bar = form.querySelector("[data-progress]");
    var errBox = form.querySelector("[data-errors]");
    var cur = 0, busy = false;
    var fancy = !calm && form.classList.contains("lp-panel");

    function paint(i) {
      steps.forEach(function (s, k) { s.classList.toggle("active", k === i); });
      cur = i;
      if (title) title.textContent = steps[i].getAttribute("data-title");
      if (label) label.textContent = L("Schritt ", "Step ") + (i + 1) + L(" von ", " of ") + steps.length;
      if (bar) bar.style.width = ((i + 1) / steps.length * 100) + "%";
      steps[i].querySelectorAll("[data-back]").forEach(function (b) { b.hidden = i === 0 && !form.hasAttribute("data-auswahl"); });
      hideErrors();
      if (i > 0) biTrack("formular_schritt", { formular: form.id || "formular", schritt: i + 1, titel: steps[i].getAttribute("data-title") || "" });
    }
    function show(i, first) {
      if (!fancy || first) { paint(i); return; }
      if (busy || i === cur) return;
      busy = true;
      var dir = i > cur ? "fwd" : "back";
      var old = steps[cur];
      var h0 = form.offsetHeight;
      old.classList.add("out-" + dir);
      if (title) title.classList.add("is-swapping");
      setTimeout(function () {
        old.classList.remove("out-" + dir);
        paint(i);
        var nu = steps[i];
        nu.classList.add("in-" + dir);
        if (title) title.classList.remove("is-swapping");
        var h1 = form.offsetHeight;
        form.style.height = h0 + "px";
        form.offsetHeight;
        form.style.transition = "height .55s cubic-bezier(.22,1,.36,1)";
        form.style.height = h1 + "px";
        setTimeout(function () {
          form.style.height = ""; form.style.transition = "";
          nu.classList.remove("in-" + dir);
          busy = false;
        }, 600);
        var top = form.getBoundingClientRect().top;
        if (top < 0) window.scrollTo({ top: window.scrollY + top - 90, behavior: "smooth" });
      }, 200);
    }
    function hideErrors() { if (errBox) { errBox.hidden = true; errBox.innerHTML = ""; } }
    function showErrors(list) {
      if (!errBox) return;
      errBox.innerHTML = "<ul>" + list.map(function (t) { return "<li>" + t + "</li>"; }).join("") + "</ul>";
      errBox.hidden = false;
      if (fancy) { form.classList.remove("shake"); form.offsetWidth; form.classList.add("shake"); }
    }
    function messageFor(el) {
      var n = el.name;
      if (n === "name" && form.querySelector("[data-kontaktwahl],[data-kurzname]")) return L("Bitte geben Sie Ihren Namen an.", "Please enter your name.");
      if (n === "name") return L("Bitte geben Sie Ihren Vor- und Nachnamen an.", "Please enter your first and last name.");
      if (n === "email") return L("Bitte prüfen Sie Ihre E-Mail-Adresse.", "Please check your email address.");
      if (n === "telefon") return L("Bitte geben Sie eine gültige Telefonnummer an.", "Please enter a valid phone number.");
      if (n === "einwilligung") return L("Bitte bestätigen Sie die Einwilligung.", "Please confirm your consent.");
      if (n === "adresse") return L("Bitte geben Sie die Adresse der Wohnung an.", "Please enter the address of the apartment.");
      if (n === "datum") return L("Bitte wählen Sie einen Tag.", "Please choose a day.");
      if (n === "tageszeit" || n === "uhrzeit") return L("Bitte wählen Sie eine Uhrzeit.", "Please choose a time.");
      if (n === "zeitpunkt" || n === "umzug" || n === "zimmer") return L("Bitte wählen Sie eine Antwort.", "Please choose an answer.");
      var l = form.querySelector('label[for="' + el.id + '"]');
      var feld = l ? l.textContent.replace(/\*.*$/, "").trim() : L("Pflichtfeld", "Required field");
      return L("Bitte füllen Sie das Feld „" + feld + "“ aus.", "Please fill in the field “" + feld + "”.");
    }
    function validate(step) {
      var errs = [], seen = {};
      step.querySelectorAll("input,select").forEach(function (el) {
        if (el.closest(".hp") || el.disabled || seen[el.name]) return;
        var bad = !el.checkValidity();
        if (el.required && el.type === "text" && el.value.trim().length < (el.minLength > 0 ? el.minLength : 1)) bad = true;
        if (el.name === "telefon" && el.value.replace(/[^0-9]/g, "").length < 6) bad = true;
        if (el.name === "email" && (el.required || el.value.trim()) && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(el.value.trim())) bad = true;
        el.classList.toggle("is-bad", bad);
        if (bad) { errs.push(messageFor(el)); seen[el.name] = true; }
      });
      var min = step.getAttribute("data-min-checked");
      if (min && !step.querySelector('input[name="' + min + '"]:checked')) errs.push(L("Bitte wählen Sie mindestens einen Bezirk.", "Please select at least one district."));
      return errs;
    }

    // Mietfelder: nur für Besucher von der Seite „Vermietete Wohnung“ (/verkaufen/?nutzung=vermietet)
    var miete = form.querySelector("[data-miete]");
    if (miete) {
      var vermietet = new URLSearchParams(location.search).get("nutzung") === "vermietet";
      miete.classList.toggle("open", vermietet);
      miete.querySelectorAll("input").forEach(function (i) {
        i.disabled = !vermietet; i.required = vermietet && i.hasAttribute("data-miete-pflicht");
      });
    }

    // Kontaktweg: nur das gewählte Feld (E-Mail oder Telefon) zeigen, prüfen und senden
    var wahl = form.querySelector("[data-kontaktwahl]");
    function kontaktweg() {
      var w = wahl.querySelector("input:checked").value;
      form.querySelectorAll("[data-weg]").forEach(function (f) {
        var an = f.getAttribute("data-weg") === w, i = f.querySelector("input");
        f.hidden = !an; i.disabled = !an; i.classList.remove("is-bad");
      });
    }
    if (wahl) {
      wahl.addEventListener("change", function (e) { kontaktweg(); hideErrors(); biTrack("kontaktweg_wahl", { formular: form.id || "formular", weg: e.target.value }); });
      window.addEventListener("pageshow", kontaktweg);
      kontaktweg();
    }
    form.addEventListener("input", function (e) { if (e.target.classList.contains("is-bad")) e.target.classList.remove("is-bad"); });

    form.addEventListener("click", function (e) {
      var next = e.target.closest("[data-next]");
      var back = e.target.closest("[data-back]");
      if (back) { e.preventDefault(); if (cur > 0) show(cur - 1); else zurWahl(form); return; }
      if (next) {
        var errs = validate(steps[cur]);
        if (errs.length) { e.preventDefault(); showErrors(errs); biTrack("formular_fehler", { formular: form.id || "formular", schritt: cur + 1 }); return; }
        if (next.type !== "submit") { e.preventDefault(); show(cur + 1); }
      }
    });
    form.addEventListener("change", function (e) {
      var step = steps[cur];
      if (step.hasAttribute("data-autonext") && e.target.type === "radio" && step.contains(e.target)) {
        setTimeout(function () { show(Math.min(cur + 1, steps.length - 1)); }, fancy ? 380 : 180);
      }
    });
    form.addEventListener("submit", function (e) {
      var errs = [];
      steps.forEach(function (s) { errs = errs.concat(validate(s)); });
      if (errs.length) { e.preventDefault(); showErrors(errs); return; }
      var btn = form.querySelector('button[type="submit"]');
      if (btn) { btn.classList.add("is-sending"); btn.setAttribute("aria-busy", "true"); }
    });
    show(0, true);
  });

  // ---------- Schnellkontakt-Leiste ausblenden, solange das Formular sichtbar ist ----------
  var lpBar = document.querySelector(".lp-bar"), lpForm = document.querySelector(".lp-form .wahl-box");
  if (lpBar && lpForm && "IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { lpBar.classList.toggle("is-hidden", es[0].isIntersecting); }, { threshold: 0.15 }).observe(lpForm);
  }

  // ---------- Sanftes Einblenden beim Scrollen ----------
  var rev = document.querySelectorAll("[data-reveal]");
  if (rev.length && "IntersectionObserver" in window && !calm) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -12% 0px" });
    rev.forEach(function (el) { el.classList.add("will-reveal"); io.observe(el); });
  }

  // ---------- Rechner ----------
  document.querySelectorAll("[data-calc]").forEach(function (box) {
    var type = box.getAttribute("data-calc");
    var get = function (k) { var el = box.querySelector('[data-in="' + k + '"]'); return el ? num(el.value) : 0; };
    var put = function (k, v) { var el = box.querySelector('[data-out="' + k + '"]'); if (el) el.textContent = v; };
    function calc() {
      var p = get("preis"), pr = get("prov");
      if (type === "netto") {
        var provE = p * pr / 100, debt = get("schuld") + get("vfe");
        put("prov", "− " + eur(provE)); put("debt", "− " + eur(debt)); put("net", eur(p - provE - debt));
      } else {
        var g = p * 0.06, n = p * 0.02, m = p * pr / 100;
        put("grest", eur(g)); put("notar", eur(n)); put("prov", eur(m)); put("total", eur(g + n + m));
      }
    }
    box.addEventListener("input", calc);
    calc();
  });

  // ---------- Name, E-Mail und ob eine Telefonnummer vorliegt für den Rückruf merken (nur in diesem Tab, bis zum Schließen) ----------
  document.addEventListener("submit", function (e) {
    var fm = e.target;
    if (e.defaultPrevented || !fm.matches('form[action="/anfrage.php"]:not([data-callback])')) return;
    try { sessionStorage.setItem("bi-kontakt", JSON.stringify({ name: fm.elements.name.value, email: fm.elements.email.disabled ? "" : fm.elements.email.value, tel: !fm.elements.telefon.disabled })); } catch (x) {}
  });

  // ---------- Danke-Seite und Rückruf ----------
  var params = new URLSearchParams(location.search);
  var t = params.get("t");
  var text = document.querySelector("[data-thanks-text]");
  if (text && t === "verkauf") text.textContent = L("Eine Bestätigung erhalten Sie per E-Mail.", "You will receive a confirmation by email.");
  if (text && t === "verkauf" && params.get("k") === "tel") text.textContent = L("Ich melde mich persönlich bei Ihnen per Telefon.", "I will get back to you personally by phone.");
  if (text && t === "kontakt") text.textContent = L("Eine Bestätigung erhalten Sie per E-Mail.", "You will receive a confirmation by email.");
  if (text && params.get("q") === "rechner") text.textContent = L("Ich prüfe Ihr Ergebnis persönlich und sende es Ihnen innerhalb von 24 Stunden per E-Mail. Schauen Sie bitte auch im Spam-Ordner nach.", "I check your result personally and send it to you by email within 24 hours. Please also check your spam folder.");
  if (text && t === "kauf") text.textContent = L("Ihr Suchprofil ist angelegt. Passende Angebote erhalten Sie per E-Mail.", "Your search profile has been created. You will receive matching offers by email.");

  // ---------- Passende Angebote nach dem Suchprofil ----------
  var offers = document.querySelector("[data-offers]");
  if (offers && t === "kauf" && window.fetch) {
    var bz = (params.get("bz") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    var max = parseInt(params.get("max") || "0", 10);
    var zi = parseInt(params.get("zi") || "0", 10);
    fetch(L("/assets/data/angebote.json", "/assets/data/angebote-en.json"), { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (all) {
      if (!all.length) return;
      var fit = all.filter(function (a) {
        var lage = !bz.length || bz.indexOf(a.bezirk) > -1 || bz.indexOf(a.ortsteil) > -1;
        var preis = !max || a.preis <= max * 1.05;
        var zimmer = !zi || a.zimmer >= zi;
        return lage && preis && zimmer;
      });
      var list = offers.querySelector("[data-offers-list]");
      var txt = offers.querySelector("[data-offers-text]");
      var ttl = offers.querySelector("[data-offers-title]");
      if (fit.length) {
        txt.textContent = fit.length === 1 ? L("Diese Wohnung passt zu Ihrem Suchprofil.", "This apartment matches your search profile.") : L("Diese Wohnungen passen zu Ihrem Suchprofil.", "These apartments match your search profile.");
      } else {
        ttl.textContent = L("Aktuell in der Vermarktung", "Currently on the market");
        txt.textContent = L("Gerade passt keine Wohnung genau zu Ihrem Suchprofil. Sobald etwas Passendes hereinkommt, melden wir uns. Das bieten wir aktuell an:", "No apartment matches your search profile exactly right now. We will be in touch as soon as something suitable comes in. This is what we currently offer:");
        fit = all;
      }
      list.innerHTML = fit.map(function (a) { return a.html; }).join("");
      offers.hidden = false;
    }).catch(function () {});
  }

  var cb = document.querySelector("form[data-callback]");
  if (cb) {
    var ref = cb.querySelector('input[name="ref"]');
    if (ref) ref.value = (params.get("ref") || "").replace(/[^A-Za-z0-9]/g, "").slice(0, 16);
    var mailBox = cb.querySelector("[data-callback-mail]"), mail = cb.querySelector('input[name="email"]');
    var telBox = cb.querySelector("[data-callback-tel]"), tel = cb.querySelector('input[name="telefon"]'), ohneMail = false;
    try {
      var kontakt = JSON.parse(sessionStorage.getItem("bi-kontakt") || "null");
      if (kontakt && kontakt.email) { mail.value = kontakt.email; cb.querySelector('input[name="name"]').value = kontakt.name || ""; mailBox.hidden = true; }
      if (kontakt && kontakt.tel) { telBox.hidden = true; tel.disabled = true; }
      if (kontakt && kontakt.tel && !kontakt.email) {
        // Nur Telefon angegeben: keine E-Mail verlangen und keine Bestätigung per E-Mail versprechen
        ohneMail = true; mail.disabled = true; mailBox.hidden = true;
        cb.querySelector('input[name="name"]').value = kontakt.name || "";
        cb.querySelector("[data-callback-note]").textContent = L("Montag bis Samstag, 8 bis 20 Uhr.", "Monday to Saturday, 8 am to 8 pm, Berlin time.");
      }
    } catch (x) {}
    var date = cb.querySelector('input[name="datum"]');
    var d = new Date(); d.setDate(d.getDate() + 1);
    var min = d.toISOString().slice(0, 10);
    date.min = min;
    var period = cb.querySelector("[data-period]");
    var exact = cb.querySelector("[data-exact]");
    var exactMode = false;
    function setMode(m) {
      exactMode = m; period.hidden = m; exact.hidden = !m;
      period.querySelectorAll("input").forEach(function (i) { i.required = !m; if (m) i.checked = false; });
      exact.querySelector("input").required = m;
      if (!m) exact.querySelector("input").value = "";
    }
    cb.querySelectorAll("[data-toggle-exact]").forEach(function (b) { b.addEventListener("click", function () { setMode(!exactMode); }); });
    setMode(false);
    cb.addEventListener("submit", function (e) {
      var errs = [], v = date.value;
      if (!v) errs.push(L("Bitte wählen Sie einen Tag.", "Please choose a day."));
      else if (v < min) errs.push(L("Bitte wählen Sie einen Tag ab morgen.", "Please choose a day from tomorrow onwards."));
      else if (new Date(v + "T12:00").getDay() === 0) errs.push(L("Sonntags rufen wir nicht an. Bitte wählen Sie einen anderen Tag.", "We do not call on Sundays. Please choose another day."));
      if (exactMode) {
        var tm = exact.querySelector("input").value;
        if (!tm) errs.push(L("Bitte wählen Sie eine Uhrzeit.", "Please choose a time."));
        else if (tm < "08:00" || tm > "20:00") errs.push(L("Bitte wählen Sie eine Uhrzeit zwischen 8 und 20 Uhr.", "Please choose a time between 8 am and 8 pm."));
      } else if (!period.querySelector("input:checked")) errs.push(L("Bitte wählen Sie Vormittag oder Nachmittag.", "Please choose morning or afternoon."));
      if (!tel.disabled && tel.value.replace(/[^0-9]/g, "").length < 6) errs.push(L("Bitte geben Sie eine gültige Telefonnummer an.", "Please enter a valid phone number."));
      if (!ohneMail && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail.value.trim())) { errs.push(L("Bitte prüfen Sie Ihre E-Mail-Adresse.", "Please check your email address.")); mailBox.hidden = false; }
      var box = cb.querySelector("[data-errors]");
      if (errs.length) {
        e.preventDefault();
        box.innerHTML = "<ul>" + errs.map(function (x) { return "<li>" + x + "</li>"; }).join("") + "</ul>";
        box.hidden = false;
      }
    });
  }
  // Bestätigung mit dem gewählten Termin (nur aus diesem Tab, nur nach dem Telefontermin-Formular)
  var terminOk = document.querySelector("[data-termin-ok]");
  if (terminOk && t === "termin") {
    try { terminOk.textContent = sessionStorage.getItem("bi-termin") || ""; } catch (x) {}
    terminOk.hidden = !terminOk.textContent;
  }
  var cbDone = document.querySelector("[data-callback-done]");
  if (cbDone && params.get("k") === "tel") cbDone.textContent = L("Wir rufen Sie zur gewählten Zeit an.", "We will call you at the time you chose.");
  // Startseite: Bewertungs-Laufband – Sterne beim Hineinscrollen
  var lb = document.querySelector(".lb");
  if (lb) {
    if (!("IntersectionObserver" in window)) { lb.classList.add("is-in"); }
    else {
      var lbo = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { lb.classList.add("is-in"); lbo.disconnect(); } }, { threshold: 0.35 });
      lbo.observe(lb.querySelector(".lb-score"));
    }
  }
  // Landingpage: Ablauf – Linie, Schritte, 24-h-Zähler, Bild-Parallax
  var flow = document.querySelector("[data-flow]");
  if (flow) {
    var tl = flow.querySelector(".lp-tl"), lis = tl.querySelectorAll("li"), img = flow.querySelector(".lp-flow-media img"), hEl = flow.querySelector("[data-h]");
    var calmF = window.matchMedia("(prefers-reduced-motion: reduce)").matches, counted = false;
    function count() {
      if (counted) return; counted = true;
      if (calmF) { hEl.textContent = "24"; return; }
      var t0 = null;
      (function step(t) { if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 1800); hEl.textContent = Math.round(24 * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); })(performance.now());
    }
    function onScroll() {
      var r = tl.getBoundingClientRect(), vh = window.innerHeight;
      var p = calmF ? 1 : Math.max(0, Math.min(1, (vh * 0.7 - r.top) / r.height));
      tl.style.setProperty("--p", p.toFixed(3));
      lis.forEach(function (li) { var lr = li.getBoundingClientRect(); li.classList.toggle("on", calmF || lr.top + 22 < vh * 0.7 + 1); });
      var fr = flow.getBoundingClientRect();
      if (img && !calmF) img.style.setProperty("--py", (-(fr.top + fr.height / 2 - vh / 2) * 0.06).toFixed(1) + "px");
      if (fr.top < vh * 0.65 && fr.bottom > 0) { flow.classList.add("is-in"); count(); }
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    onScroll();
  }

  // ---------- Vermietete Wohnung: Preisvergleich und Zeitleiste laufen mit dem Scrollen ----------
  var vm = document.querySelector("[data-vm]"), vmTl = document.querySelector("[data-vm-tl]");
  if (vm || vmTl) {
    var ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var clamp = function (x) { return Math.max(0, Math.min(1, x)); };
    var sanft = function (x) { return 1 - Math.pow(1 - x, 3); };
    var teile = vm ? ["a", "b", "c"].map(function (k) { var el = vm.querySelector('[data-vm-n="' + k + '"]'); return { k: k, el: el, end: parseInt(el.getAttribute("data-end"), 10) }; }) : [];
    var warte = false;
    var male = function () {
      warte = false;
      var vh = window.innerHeight;
      if (vm) {
        var r = vm.getBoundingClientRect(), p = clamp((vh * 0.2 - r.top) / (r.height - vh * 0.9));
        var w = { a: sanft(clamp(p / 0.36)), b: sanft(clamp((p - 0.32) / 0.34)), c: sanft(clamp((p - 0.66) / 0.26)) };
        teile.forEach(function (t) { vm.style.setProperty("--" + t.k, w[t.k].toFixed(4)); t.el.textContent = tausender(Math.round(t.end * w[t.k])); });
      }
      if (vmTl) {
        var tr = vmTl.getBoundingClientRect();
        vmTl.style.setProperty("--p", clamp((vh * 0.7 - tr.top) / tr.height).toFixed(3));
        vmTl.querySelectorAll("li").forEach(function (li) { li.classList.toggle("on", li.getBoundingClientRect().top + 22 < vh * 0.72); });
      }
    };
    if (ruhig) { if (vmTl) vmTl.querySelectorAll("li").forEach(function (li) { li.classList.add("on"); }); }
    else {
      var plane = function () { if (!warte) { warte = true; requestAnimationFrame(male); } };
      window.addEventListener("scroll", plane, { passive: true });
      window.addEventListener("resize", plane);
      male();
    }
  }
})();
