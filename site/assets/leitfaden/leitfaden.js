/* Buchert Immobilien – Leitfaden-Pop-up (Direktdownload, ohne Anmeldung, ohne Datenerfassung).
   Merkt sich nur per sessionStorage, dass es geschlossen wurde.
   Öffnen per Link: <a href="…pdf" data-bi-leitfaden> oder window.biLeitfaden.open() */
(function () {
  var CFG = {
    delayMs: 1800,          // Wartezeit nach dem Seitenaufruf
    afterConsentMs: 1200,   // Wartezeit, nachdem das Cookie-Banner geschlossen wurde
    rememberClosed: true    // nach dem Schließen in dieser Sitzung nicht erneut zeigen
  };
  var el = document.getElementById("bi-lg"), modal = document.getElementById("bi-lg-modal"), lastFocus = null;
  if (!el || !modal) return;
  var root = document.documentElement;

  function seen() { try { return sessionStorage.getItem("bi_lg_closed") === "1"; } catch (e) { return false; } }
  function mark() { try { sessionStorage.setItem("bi_lg_closed", "1"); } catch (e) {} }

  function bilder() {
    [].forEach.call(el.querySelectorAll("img[data-src]"), function (img) { img.src = img.getAttribute("data-src"); img.removeAttribute("data-src"); });
  }
  function open() {
    if (!el.hidden) return;
    bilder();
    lastFocus = document.activeElement; el.hidden = false; el.classList.add("is-open");
    if (window.biTrack) window.biTrack("leitfaden_popup", { ort: location.pathname });
    root.style.scrollbarGutter = "stable"; root.style.overflow = "hidden";
    setTimeout(function () { var f = modal.querySelector(".bi-lg-btn"); if (f) f.focus(); }, 60);
  }
  function close() {
    if (el.hidden) return;
    el.classList.remove("is-open"); el.hidden = true;
    root.style.overflow = ""; root.style.scrollbarGutter = "";
    if (CFG.rememberClosed) mark();
    if (lastFocus && lastFocus.focus && lastFocus !== document.body) lastFocus.focus();
  }

  el.addEventListener("click", function (e) { if (e.target === el || e.target.closest("[data-bi-lg-close]")) close(); });
  document.addEventListener("keydown", function (e) {
    if (el.hidden) return;
    if (e.key === "Escape") { close(); return; }
    if (e.key === "Tab") {
      var f = [].filter.call(modal.querySelectorAll("a[href],button"), function (n) { return n.offsetParent !== null; });
      if (!f.length) return; var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    }
  });
  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-bi-leitfaden]");
    if (t) { e.preventDefault(); open(); }
  });
  window.biLeitfaden = { open: open, close: close };

  // Nie gleichzeitig mit dem Cookie-Banner („Ihre Privatsphäre“) oder einem anderen Fenster der Seite.
  function frei() {
    var cc = document.querySelector("[data-cc]");
    if (cc && !cc.hidden) return false;
    return !document.body.classList.contains("map-open");
  }
  var gewartet = false;
  function versuche(ms) {
    setTimeout(function () {
      if (!el.hidden || seen()) return;
      if (!frei()) { gewartet = true; versuche(400); return; }
      if (gewartet) { gewartet = false; versuche(CFG.afterConsentMs); return; }
      open();
    }, ms);
  }
  if (!seen()) versuche(CFG.delayMs);

  // Vorschaubilder nach dem Laden der Seite im Hintergrund holen, damit das Pop-up vollständig erscheint.
  window.addEventListener("load", bilder);
})();
