/* Buchert Immobilien – Formulare und Rechner. Ohne JavaScript bleiben alle Felder sichtbar und die Formulare funktionieren trotzdem. */
(function () {
  "use strict";

  var num = function (v) {
    var n = parseFloat(String(v).replace(/\./g, "").replace(",", "."));
    return isFinite(n) ? n : 0;
  };
  var eur = function (n) { return Math.round(n).toLocaleString("de-DE") + " €"; };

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
      lab.textContent = sel.length ? sel.join(", ") : "Auf der Karte wählen";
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
        box.textContent = "Bitte geben Sie Name, E-Mail-Adresse und Telefonnummer an und bestätigen Sie die Einwilligung.";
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
    var fmt = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "."); };
    function run() {
      mk.classList.add("mk-in");
      if (still) return;
      mk.querySelectorAll("[data-count]").forEach(function (el) {
        var end = parseInt(el.getAttribute("data-count"), 10), t0 = null, dur = 1600;
        function step(t) {
          if (!t0) t0 = t;
          var p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
          el.textContent = fmt(Math.round(end * e));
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

  // ---------- Einwilligung und Google Ads (nur wenn konfiguriert) ----------
  (function () {
    var cfg = window.BI_ADS; if (!cfg || !cfg.id) return;
    var KEY = "bi-consent", box = document.querySelector("[data-cc]");
    function lies() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
    function merke(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
    var geladen = false;
    function ladeGoogle() {
      if (geladen) return; geladen = true;
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { dataLayer.push(arguments); };
      gtag("consent", "default", { ad_storage: "granted", ad_user_data: "granted", ad_personalization: "denied", analytics_storage: "denied" });
      gtag("js", new Date()); gtag("config", cfg.id);
      var sc = document.createElement("script"); sc.async = true; sc.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(cfg.id);
      document.head.appendChild(sc);
      // Conversion: Danke-Seite nach einer Bewertungsanfrage
      var t = new URLSearchParams(location.search).get("t");
      if (location.pathname.indexOf("/danke") === 0 && t === "verkauf" && cfg.verkauf) {
        gtag("event", "conversion", { send_to: cfg.id + "/" + cfg.verkauf, transaction_id: new URLSearchParams(location.search).get("ref") || "" });
      }
    }
    function zeige() { if (box) { box.hidden = false; var b = box.querySelector("[data-cc-ok]"); if (b) b.focus(); } }
    function schliesse() { if (box) box.hidden = true; }
    var stand = lies();
    if (stand === "granted") ladeGoogle(); else if (stand !== "denied") zeige();
    if (box) {
      box.querySelector("[data-cc-ok]").addEventListener("click", function () { merke("granted"); schliesse(); ladeGoogle(); });
      box.querySelector("[data-cc-deny]").addEventListener("click", function () {
        var vorher = lies(); merke("denied"); schliesse();
        if (vorher === "granted") location.reload();
      });
    }
    document.querySelectorAll("[data-cc-open]").forEach(function (b) { b.addEventListener("click", zeige); });
  })();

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
      if (label) label.textContent = "Schritt " + (i + 1) + " von " + steps.length;
      if (bar) bar.style.width = ((i + 1) / steps.length * 100) + "%";
      steps[i].querySelectorAll("[data-back]").forEach(function (b) { b.hidden = i === 0; });
      hideErrors();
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
      if (n === "name") return "Bitte geben Sie Ihren Vor- und Nachnamen an.";
      if (n === "email") return "Bitte prüfen Sie Ihre E-Mail-Adresse.";
      if (n === "telefon") return "Bitte geben Sie eine gültige Telefonnummer an.";
      if (n === "einwilligung") return "Bitte bestätigen Sie die Einwilligung.";
      if (n === "adresse") return "Bitte geben Sie die Adresse der Wohnung an.";
      if (n === "kontaktadresse") return "Bitte geben Sie Ihre Kontaktadresse an.";
      if (n === "zeitpunkt" || n === "umzug" || n === "zimmer") return "Bitte wählen Sie eine Antwort.";
      var l = form.querySelector('label[for="' + el.id + '"]');
      return "Bitte füllen Sie das Feld „" + (l ? l.textContent.replace(/\*.*$/, "").trim() : "Pflichtfeld") + "“ aus.";
    }
    function validate(step) {
      var errs = [], seen = {};
      step.querySelectorAll("input,select").forEach(function (el) {
        if (el.closest(".hp") || el.disabled || seen[el.name]) return;
        var bad = !el.checkValidity();
        if (el.required && el.type === "text" && el.value.trim().length < (el.minLength > 0 ? el.minLength : 1)) bad = true;
        if (el.name === "telefon" && el.value.replace(/[^0-9]/g, "").length < 6) bad = true;
        if (el.name === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(el.value.trim())) bad = true;
        el.classList.toggle("is-bad", bad);
        if (bad) { errs.push(messageFor(el)); seen[el.name] = true; }
      });
      var min = step.getAttribute("data-min-checked");
      if (min && !step.querySelector('input[name="' + min + '"]:checked')) errs.push("Bitte wählen Sie mindestens einen Bezirk.");
      return errs;
    }

    // Kontaktadresse: gleich oder abweichend
    var seg = form.querySelector("[data-seg]");
    var kBox = form.querySelector("[data-kontakt-adr]");
    function syncSeg() {
      if (!seg) return;
      var nein = seg.querySelector('input[value="nein"]').checked;
      seg.classList.toggle("is-right", nein);
      if (kBox) {
        var inp = kBox.querySelector("input");
        kBox.classList.toggle("open", nein);
        inp.disabled = !nein; inp.required = nein;
        if (nein) setTimeout(function () { inp.focus({ preventScroll: true }); }, 350);
        else inp.classList.remove("is-bad");
      }
    }
    if (seg) seg.addEventListener("change", syncSeg);
    form.addEventListener("input", function (e) { if (e.target.classList.contains("is-bad")) e.target.classList.remove("is-bad"); });

    form.addEventListener("click", function (e) {
      var next = e.target.closest("[data-next]");
      var back = e.target.closest("[data-back]");
      if (back) { e.preventDefault(); if (cur > 0) show(cur - 1); return; }
      if (next) {
        var errs = validate(steps[cur]);
        if (errs.length) { e.preventDefault(); showErrors(errs); return; }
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
    syncSeg();
    show(0, true);
  });

  // ---------- Schnellkontakt-Leiste ausblenden, solange das Formular sichtbar ist ----------
  var lpBar = document.querySelector(".lp-bar"), lpForm = document.querySelector(".lp-form");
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

  // ---------- Danke-Seite und Rückruf ----------
  var params = new URLSearchParams(location.search);
  var t = params.get("t");
  var text = document.querySelector("[data-thanks-text]");
  if (text && t === "verkauf") text.textContent = "Ihre Bewertungsanfrage ist eingegangen. Eine Bestätigung erhalten Sie per E-Mail.";
  if (text && t === "kontakt") text.textContent = "Ihre Nachricht ist eingegangen. Eine Bestätigung erhalten Sie per E-Mail.";
  if (text && params.get("q") === "rechner") text.textContent = "Ihr Ergebnis ist unterwegs: Sie erhalten es gleich per E-Mail. Schauen Sie bitte auch im Spam-Ordner nach.";
  if (text && t === "kauf") text.textContent = "Ihr Suchprofil ist angelegt. Passende Angebote erhalten Sie per E-Mail.";

  // ---------- Passende Angebote nach dem Suchprofil ----------
  var offers = document.querySelector("[data-offers]");
  if (offers && t === "kauf" && window.fetch) {
    var bz = (params.get("bz") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    var max = parseInt(params.get("max") || "0", 10);
    var zi = parseInt(params.get("zi") || "0", 10);
    fetch("/assets/data/angebote.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (all) {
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
        txt.textContent = fit.length === 1 ? "Diese Wohnung passt zu Ihrem Suchprofil." : "Diese Wohnungen passen zu Ihrem Suchprofil.";
      } else {
        ttl.textContent = "Aktuell in der Vermarktung";
        txt.textContent = "Gerade passt keine Wohnung genau zu Ihrem Suchprofil. Sobald etwas Passendes hereinkommt, melden wir uns. Das bieten wir aktuell an:";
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
      if (!v) errs.push("Bitte wählen Sie einen Tag.");
      else if (v < min) errs.push("Bitte wählen Sie einen Tag ab morgen.");
      else if (new Date(v + "T12:00").getDay() === 0) errs.push("Sonntags rufen wir nicht an. Bitte wählen Sie einen anderen Tag.");
      if (exactMode) {
        var tm = exact.querySelector("input").value;
        if (!tm) errs.push("Bitte wählen Sie eine Uhrzeit.");
        else if (tm < "08:00" || tm > "20:00") errs.push("Bitte wählen Sie eine Uhrzeit zwischen 8 und 20 Uhr.");
      } else if (!period.querySelector("input:checked")) errs.push("Bitte wählen Sie Vormittag oder Nachmittag.");
      var box = cb.querySelector("[data-errors]");
      if (errs.length) {
        e.preventDefault();
        box.innerHTML = "<ul>" + errs.map(function (x) { return "<li>" + x + "</li>"; }).join("") + "</ul>";
        box.hidden = false;
      }
    });
  }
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
})();
