(function () {
  "use strict";
  var form = document.getElementById("rechner");
  if (!form) return;
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var NOW = new Date().getFullYear();
  var ABG = 0.26375;
  // Englische Seite: L("deutsch", "englisch"). Funktionen mit "en" am Ende können beide Sprachen, weil die Anfrage
  // bei Matthias Buchert immer auf Deutsch ankommt, der Antwort-Entwurf an den Kunden aber auf Englisch ist.
  var EN = window.BI.EN, L = window.BI.L, LOC = L("de-DE", "en-GB");
  function versteckt(name) {
    var i = document.createElement("input"); i.type = "hidden"; i.name = name; form.appendChild(i); return i;
  }
  var ergEn = EN ? versteckt("ergebnis_en") : null, msEn = EN ? versteckt("ms_ergebnis_en") : null;

  function q(sel) { return document.querySelector(sel); }
  function val(k) {
    var el = form.querySelector('[data-k="' + k + '"]');
    return window.BI.num(el.value || "");
  }
  function eurIn(n, en) {
    var z = Math.round(Math.abs(n)).toLocaleString(en ? "en-GB" : "de-DE");
    return (n < 0 ? "−" : "") + (en ? "€" + z : z + " €");
  }
  function eur(n) { return eurIn(n, EN); }
  function eurR(n) { return eur(Math.round(n / 1000) * 1000); }
  function pctIn(n, en) { return n.toLocaleString(en ? "en-GB" : "de-DE", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + (en ? "%" : " %"); }
  function pct(n) { return pctIn(n, EN); }
  function out(k) { return q('[data-o="' + k + '"]'); }
  function radio(name, dflt) { var el = form.querySelector('input[name="' + name + '"]:checked'); return el ? el.getAttribute("data-v") : dflt; }


  // ---------- Berliner Mietspiegel 2026 (Senatsverwaltung, qualifiziert nach § 558d BGB, Stichtag 01.09.2025) ----------
  // [Zeile, Lage e/m/g, Bezugsfertigkeit, Fläche ab, Fläche unter, Unterwert, Mittelwert, Oberwert] in €/m² nettokalt
  var MS = [[1,"e","bis 1918",0,35.0,6.53,9.58,13.43],[2,"e","bis 1918",35.0,40.0,7.06,10.04,14.21],[3,"e","bis 1918",40.0,45.0,7.01,9.27,12.25],[4,"e","bis 1918",45.0,50.0,6.8,8.01,10.75],[5,"e","bis 1918",50.0,55.0,6.13,8.01,11.33],[6,"e","bis 1918",55.0,60.0,6.45,8.42,11.93],[7,"e","bis 1918",60.0,65.0,5.91,8.27,11.85],[8,"e","bis 1918",65.0,70.0,5.91,8.14,12.21],[9,"e","bis 1918",70.0,75.0,6.24,8.46,11.65],[10,"e","bis 1918",75.0,85.0,5.91,7.56,10.76],[11,"e","bis 1918",85.0,120.0,5.52,7.19,10.99],[12,"e","bis 1918",120.0,9999,5.38,6.48,11.24],[13,"e","1919 bis 1949",0,40.0,7.25,8.58,10.43],[14,"e","1919 bis 1949",40.0,50.0,6.57,7.82,10.01],[15,"e","1919 bis 1949",50.0,60.0,6.29,7.6,9.63],[16,"e","1919 bis 1949",60.0,9999,5.78,6.99,9.12],[17,"e","1950 bis 1964",0,35.0,6.64,8.07,10.23],[18,"e","1950 bis 1964",35.0,40.0,6.61,7.72,9.97],[19,"e","1950 bis 1964",40.0,55.0,6.23,7.32,9.53],[20,"e","1950 bis 1964",55.0,60.0,6.01,6.99,8.89],[21,"e","1950 bis 1964",60.0,9999,5.77,6.63,8.0],[22,"e","1965 bis 1972",0,35.0,6.64,8.07,10.23],[23,"e","1965 bis 1972",35.0,40.0,6.61,7.72,9.97],[24,"e","1965 bis 1972",40.0,55.0,6.23,7.32,9.53],[25,"e","1965 bis 1972",55.0,60.0,6.01,6.99,8.89],[26,"e","1965 bis 1972",60.0,85.0,5.54,6.35,7.55],[27,"e","1965 bis 1972",85.0,9999,5.45,6.05,6.97],[28,"e","1973 bis 1985 West",0,35.0,6.64,8.07,10.23],[29,"e","1973 bis 1985 West",35.0,40.0,6.61,7.72,9.97],[30,"e","1973 bis 1985 West",40.0,55.0,6.23,7.32,9.53],[31,"e","1973 bis 1985 West",55.0,60.0,6.01,6.99,8.89],[32,"e","1973 bis 1985 West",60.0,70.0,6.19,7.03,9.3],[33,"e","1973 bis 1985 West",70.0,90.0,6.18,7.26,8.43],[34,"e","1973 bis 1985 West",90.0,9999,5.72,6.86,8.76],[35,"e","1986 bis 1990 West",0,55.0,7.05,9.07,10.93],[36,"e","1986 bis 1990 West",55.0,60.0,7.37,9.36,11.36],[37,"e","1986 bis 1990 West",60.0,65.0,6.69,9.16,11.94],[38,"e","1986 bis 1990 West",65.0,70.0,5.62,8.9,10.93],[39,"e","1986 bis 1990 West",70.0,75.0,6.59,8.92,10.19],[40,"e","1986 bis 1990 West",75.0,85.0,7.1,8.63,10.04],[41,"e","1986 bis 1990 West",85.0,95.0,5.72,8.47,9.86],[42,"e","1986 bis 1990 West",95.0,9999,6.6,8.75,10.81],[43,"e","1973 bis 1990 Ost",0,40.0,6.82,7.78,9.01],[44,"e","1973 bis 1990 Ost",40.0,60.0,6.07,6.67,7.6],[45,"e","1973 bis 1990 Ost",60.0,100.0,5.2,5.77,6.36],[46,"e","1973 bis 1990 Ost",100.0,9999,5.11,5.6,6.0],[47,"e","1991 bis 2001",0,55.0,7.05,9.07,10.93],[48,"e","1991 bis 2001",55.0,60.0,7.37,9.36,11.36],[49,"e","1991 bis 2001",60.0,65.0,6.69,9.16,11.94],[50,"e","1991 bis 2001",65.0,70.0,5.62,8.9,10.93],[51,"e","1991 bis 2001",70.0,75.0,6.59,8.92,10.19],[52,"e","1991 bis 2001",75.0,85.0,7.1,8.63,10.04],[53,"e","1991 bis 2001",85.0,95.0,5.72,8.47,9.86],[54,"e","1991 bis 2001",95.0,9999,6.6,8.75,10.81],[55,"e","2002 bis 2009",0,55.0,7.05,9.07,10.93],[56,"e","2002 bis 2009",55.0,60.0,7.37,9.36,11.36],[57,"e","2002 bis 2009",60.0,65.0,6.69,9.16,11.94],[58,"e","2002 bis 2009",65.0,70.0,5.62,8.9,10.93],[59,"e","2002 bis 2009",70.0,75.0,6.59,8.92,10.19],[60,"e","2002 bis 2009",75.0,85.0,7.1,8.63,10.04],[61,"e","2002 bis 2009",85.0,95.0,5.72,8.47,9.86],[62,"e","2002 bis 2009",95.0,9999,6.6,8.75,10.81],[63,"e","2010 bis 2015",0,9999,7.5,10.38,15.91],[64,"e","2016 bis 2019",0,9999,9.79,12.77,18.19],[65,"e","2020 bis 2024",0,60.0,9.99,15.25,22.7],[66,"e","2020 bis 2024",60.0,80.0,9.37,15.17,18.39],[67,"e","2020 bis 2024",80.0,9999,9.11,14.11,19.28],[68,"m","bis 1918",0,35.0,8.07,11.05,14.35],[69,"m","bis 1918",35.0,40.0,8.44,11.06,15.13],[70,"m","bis 1918",40.0,65.0,6.46,8.49,12.59],[71,"m","bis 1918",65.0,70.0,6.45,9.0,11.7],[72,"m","bis 1918",70.0,80.0,6.09,7.9,11.7],[73,"m","bis 1918",80.0,90.0,6.66,8.27,11.73],[74,"m","bis 1918",90.0,100.0,5.95,7.65,11.52],[75,"m","bis 1918",100.0,105.0,5.95,7.87,12.63],[76,"m","bis 1918",105.0,120.0,5.48,7.29,11.43],[77,"m","bis 1918",120.0,9999,5.75,7.56,11.21],[78,"m","1919 bis 1949",0,40.0,7.74,8.83,10.51],[79,"m","1919 bis 1949",40.0,45.0,7.03,8.28,10.38],[80,"m","1919 bis 1949",45.0,60.0,6.32,7.73,9.8],[81,"m","1919 bis 1949",60.0,9999,5.9,7.3,9.55],[82,"m","1950 bis 1964",0,35.0,6.55,8.54,10.62],[83,"m","1950 bis 1964",35.0,40.0,6.6,7.78,10.49],[84,"m","1950 bis 1964",40.0,45.0,6.7,7.72,10.01],[85,"m","1950 bis 1964",45.0,9999,5.9,7.08,9.25],[86,"m","1965 bis 1972",0,35.0,6.8,8.1,13.01],[87,"m","1965 bis 1972",35.0,40.0,6.6,7.78,10.49],[88,"m","1965 bis 1972",40.0,45.0,6.7,7.72,10.01],[89,"m","1965 bis 1972",45.0,9999,5.77,6.65,8.74],[90,"m","1973 bis 1985 West",0,35.0,6.8,8.1,13.01],[91,"m","1973 bis 1985 West",35.0,40.0,6.6,7.78,10.49],[92,"m","1973 bis 1985 West",40.0,45.0,6.7,7.72,10.01],[93,"m","1973 bis 1985 West",45.0,70.0,7.18,8.21,9.76],[94,"m","1973 bis 1985 West",70.0,85.0,6.65,8.09,10.3],[95,"m","1973 bis 1985 West",85.0,9999,6.79,8.35,10.7],[96,"m","1986 bis 1990 West",0,50.0,8.04,10.03,12.25],[97,"m","1986 bis 1990 West",50.0,55.0,7.98,9.61,10.76],[98,"m","1986 bis 1990 West",55.0,60.0,8.87,9.97,11.49],[99,"m","1986 bis 1990 West",60.0,65.0,7.93,9.56,12.17],[100,"m","1986 bis 1990 West",65.0,70.0,7.79,9.8,11.36],[101,"m","1986 bis 1990 West",70.0,105.0,7.18,9.22,11.31],[102,"m","1986 bis 1990 West",105.0,9999,7.87,9.8,11.58],[103,"m","1973 bis 1990 Ost",0,40.0,6.63,7.64,9.84],[104,"m","1973 bis 1990 Ost",40.0,60.0,5.92,6.51,7.71],[105,"m","1973 bis 1990 Ost",60.0,9999,5.3,5.89,6.63],[106,"m","1991 bis 2001",0,50.0,8.04,10.03,12.25],[107,"m","1991 bis 2001",50.0,55.0,7.98,9.61,10.76],[108,"m","1991 bis 2001",55.0,60.0,8.87,9.97,11.49],[109,"m","1991 bis 2001",60.0,65.0,7.93,9.56,12.17],[110,"m","1991 bis 2001",65.0,70.0,7.79,9.8,11.36],[111,"m","1991 bis 2001",70.0,75.0,8.05,9.54,10.7],[112,"m","1991 bis 2001",75.0,105.0,7.91,9.38,10.92],[113,"m","1991 bis 2001",105.0,9999,7.87,9.8,11.58],[114,"m","2002 bis 2009",0,50.0,8.04,10.03,12.25],[115,"m","2002 bis 2009",50.0,55.0,7.98,9.61,10.76],[116,"m","2002 bis 2009",55.0,60.0,8.87,9.97,11.49],[117,"m","2002 bis 2009",60.0,65.0,7.93,9.56,12.17],[118,"m","2002 bis 2009",65.0,70.0,7.79,9.8,11.36],[119,"m","2002 bis 2009",70.0,9999,6.89,10.61,15.04],[120,"m","2010 bis 2015",0,70.0,9.19,12.6,17.6],[121,"m","2010 bis 2015",70.0,95.0,8.78,11.39,15.64],[122,"m","2010 bis 2015",95.0,9999,9.88,12.54,18.79],[123,"m","2016 bis 2019",0,70.0,10.08,13.48,18.64],[124,"m","2016 bis 2019",70.0,95.0,10.24,14.42,17.68],[125,"m","2016 bis 2019",95.0,9999,9.24,13.18,20.88],[126,"m","2020 bis 2024",0,50.0,12.52,19.04,26.81],[127,"m","2020 bis 2024",50.0,65.0,10.78,19.92,24.04],[128,"m","2020 bis 2024",65.0,95.0,12.48,17.33,22.4],[129,"m","2020 bis 2024",95.0,9999,11.79,15.15,21.02],[130,"g","bis 1918",0,35.0,7.62,11.75,16.43],[131,"g","bis 1918",35.0,40.0,8.57,11.67,14.92],[132,"g","bis 1918",40.0,45.0,7.2,9.54,14.4],[133,"g","bis 1918",45.0,50.0,6.7,9.64,13.32],[134,"g","bis 1918",50.0,60.0,6.89,9.03,13.16],[135,"g","bis 1918",60.0,70.0,7.09,9.46,13.54],[136,"g","bis 1918",70.0,80.0,6.25,8.97,13.66],[137,"g","bis 1918",80.0,90.0,6.75,8.8,12.17],[138,"g","bis 1918",90.0,110.0,6.6,8.45,12.99],[139,"g","bis 1918",110.0,9999,6.3,8.84,13.24],[140,"g","1919 bis 1949",0,35.0,7.19,9.47,14.79],[141,"g","1919 bis 1949",35.0,40.0,7.4,9.07,11.42],[142,"g","1919 bis 1949",40.0,45.0,6.8,8.54,11.1],[143,"g","1919 bis 1949",45.0,65.0,6.84,8.82,11.74],[144,"g","1919 bis 1949",65.0,9999,6.37,8.11,11.93],[145,"g","1950 bis 1964",0,35.0,7.19,9.47,14.79],[146,"g","1950 bis 1964",35.0,40.0,7.4,9.07,11.42],[147,"g","1950 bis 1964",40.0,45.0,6.8,8.54,11.1],[148,"g","1950 bis 1964",45.0,90.0,6.07,7.56,10.92],[149,"g","1950 bis 1964",90.0,9999,7.49,10.0,12.78],[150,"g","1965 bis 1972",0,35.0,7.19,9.47,14.79],[151,"g","1965 bis 1972",35.0,40.0,7.4,9.07,11.42],[152,"g","1965 bis 1972",40.0,45.0,6.8,8.54,11.1],[153,"g","1965 bis 1972",45.0,90.0,6.07,7.56,10.92],[154,"g","1965 bis 1972",90.0,9999,7.49,10.0,12.78],[155,"g","1973 bis 1985 West",0,50.0,6.96,9.06,11.98],[156,"g","1973 bis 1985 West",50.0,85.0,7.12,9.42,12.41],[157,"g","1973 bis 1985 West",85.0,9999,7.98,10.39,13.8],[158,"g","1986 bis 1990 West",0,50.0,8.33,11.13,14.96],[159,"g","1986 bis 1990 West",50.0,60.0,8.26,10.34,14.45],[160,"g","1986 bis 1990 West",60.0,65.0,8.74,10.57,12.75],[161,"g","1986 bis 1990 West",65.0,75.0,7.52,11.06,13.21],[162,"g","1986 bis 1990 West",75.0,105.0,8.4,10.63,13.96],[163,"g","1986 bis 1990 West",105.0,125.0,8.82,12.15,16.1],[164,"g","1986 bis 1990 West",125.0,9999,8.07,12.9,16.77],[165,"g","1973 bis 1990 Ost",0,40.0,7.03,7.79,9.2],[166,"g","1973 bis 1990 Ost",40.0,60.0,6.3,7.07,9.28],[167,"g","1973 bis 1990 Ost",60.0,85.0,5.51,6.18,7.23],[168,"g","1973 bis 1990 Ost",85.0,9999,5.26,6.31,9.65],[169,"g","1991 bis 2001",0,50.0,8.33,11.13,14.96],[170,"g","1991 bis 2001",50.0,60.0,8.26,10.34,14.45],[171,"g","1991 bis 2001",60.0,65.0,8.74,10.57,12.75],[172,"g","1991 bis 2001",65.0,75.0,7.52,11.06,13.21],[173,"g","1991 bis 2001",75.0,105.0,8.4,10.63,13.96],[174,"g","1991 bis 2001",105.0,125.0,8.82,12.15,16.1],[175,"g","1991 bis 2001",125.0,9999,8.07,12.9,16.77],[176,"g","2002 bis 2009",0,75.0,8.62,10.91,13.92],[177,"g","2002 bis 2009",75.0,105.0,7.88,11.85,16.83],[178,"g","2002 bis 2009",105.0,125.0,8.82,12.15,16.1],[179,"g","2002 bis 2009",125.0,9999,8.07,12.9,16.77],[180,"g","2010 bis 2015",0,60.0,8.99,15.34,19.32],[181,"g","2010 bis 2015",60.0,85.0,9.99,15.37,17.65],[182,"g","2010 bis 2015",85.0,110.0,8.89,13.69,19.16],[183,"g","2010 bis 2015",110.0,9999,11.26,15.15,17.82],[184,"g","2016 bis 2019",0,60.0,12.06,17.23,26.05],[185,"g","2016 bis 2019",60.0,85.0,12.45,18.94,23.43],[186,"g","2016 bis 2019",85.0,9999,10.91,17.47,21.0],[187,"g","2020 bis 2024",0,60.0,11.31,22.59,27.84],[188,"g","2020 bis 2024",60.0,85.0,11.25,19.54,26.69],[189,"g","2020 bis 2024",85.0,9999,10.28,18.42,23.49]];
  var MS_LAGE = { e: "einfache", m: "mittlere", g: "gute" }, MS_LAGE_EN = { e: "Basic", m: "Medium", g: "Good" };
  function zwei(n, en) { return n.toLocaleString(en ? "en-GB" : "de-DE", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function qm(n, en) { return en ? "€" + zwei(n, en) + "/m²" : zwei(n, en) + " €/m²"; }
  // Ost/West nach Gebietsstand vor 1990 (Mietspiegel: Bezirke Stand 31.12.2000, West-Staaken zählt zu Ost), über die Postleitzahl
  var OST = [[10115,10119],[10178,10179],[10243,10249],[10315,10319],[10365,10369],[10405,10439],[12435,12439],[12459,12459],[12487,12489],[12524,12527],[12555,12559],[12587,12589],[12619,12629],[12679,12689],[13051,13059],[13086,13089],[13125,13129],[13156,13159],[13187,13189]];
  var UNKLAR = [13591];
  function plzOstWest(txt) {
    var m = (txt || "").match(/\b(1[0-4]\d{3})\b/);
    if (!m) return { plz: null, ow: null };
    var p = +m[1];
    if (UNKLAR.indexOf(p) >= 0) return { plz: p, ow: "?" };
    for (var i = 0; i < OST.length; i++) if (p >= OST[i][0] && p <= OST[i][1]) return { plz: p, ow: "ost" };
    return { plz: p, ow: "west" };
  }
  function msClass(bj, ow) {
    if (bj === "1985") return ow === "west" ? "1973 bis 1985 West" : "1973 bis 1990 Ost";
    if (bj === "1990") return ow === "west" ? "1986 bis 1990 West" : "1973 bis 1990 Ost";
    return { "1918": "bis 1918", "1949": "1919 bis 1949", "1964": "1950 bis 1964", "1972": "1965 bis 1972", "2001": "1991 bis 2001",
             "2009": "2002 bis 2009", "2015": "2010 bis 2015", "2019": "2016 bis 2019", "2024": "2020 bis 2024" }[bj] || null;
  }
  function flText(lo, hi, en) {
    if (lo === 0 && hi >= 9999) return en ? "all sizes" : "alle Wohnflächen";
    if (lo === 0) return (en ? "under " : "bis unter ") + hi + " m²";
    if (hi >= 9999) return en ? lo + " m² or more" : "ab " + lo + " m²";
    return lo + (en ? " to under " : " bis unter ") + hi + " m²";
  }
  function feldText(lage, k, row, en) {
    if (!en) return MS_LAGE[lage] + " Wohnlage · " + (k === "bis 1918" ? "bezugsfertig bis 1918" : k) + " · " + flText(row[3], row[4], en);
    var jahre = k === "bis 1918" ? "up to 1918" : k.replace(" bis ", " to ").replace(" Ost", " East");
    return MS_LAGE_EN[lage] + " location · ready for occupancy " + jahre + " · " + flText(row[3], row[4], en);
  }
  var msBox = q("[data-ms-res]"), msLast = null;
  function mietspiegel() {
    var fl = val("flaeche"), bj = form.querySelector('[data-ms="bj"]').value;
    var lage = radio("r_lage", "m"), adr = form.querySelector('[data-ms="adr"]').value;
    var pz = plzOstWest(adr), needOW = bj === "1985" || bj === "1990";
    var owBox = q("[data-ms-ow]"); owBox.hidden = !(needOW && (pz.ow === "?" || (!pz.plz && adr.trim().length > 3)));
    var ow = pz.ow === "ost" || pz.ow === "west" ? pz.ow : radio("r_ostwest", "ost");
    var info = q("[data-ms-adrinfo]");
    info.textContent = pz.plz ? (L("PLZ ", "Postcode ") + pz.plz + (pz.ow === "?" ? L(": Zuordnung Ost/West bitte unten wählen.", ": please choose East or West below.") : ": " + (pz.ow === "ost" ? L("ehemals Ost-Berlin", "former East Berlin") : L("ehemals West-Berlin", "former West Berlin")) + (needOW ? L(", wird für Ihr Baujahr berücksichtigt.", ", taken into account for your year of construction.") : "."))) : L("Für die Zuordnung im Mietspiegel. Die Postleitzahl genügt.", "To find the right entry in the rent index. The postcode is enough.");
    if (needOW && !pz.plz) { msBox.innerHTML = L('<p class="rc-ms-warn">Für Häuser von 1973 bis 1990 unterscheidet der Mietspiegel zwischen Ost und West. Bitte geben Sie die Adresse mit Postleitzahl an.</p>', '<p class="rc-ms-warn">For buildings from 1973 to 1990, the rent index distinguishes between East and West. Please enter the address with postcode.</p>'); if (adr.trim().length <= 3) { msLast = null; return null; } }
    var minderBox = q("[data-ms-minder]"), alt = bj === "1918" || bj === "1949"; minderBox.hidden = !alt;
    var neuEl = form.querySelector('[data-ms="neubau"]');
    var autoNeu = +bj >= 2019;
    if (autoNeu) { neuEl.checked = true; neuEl.disabled = true; } else if (neuEl.disabled) { neuEl.disabled = false; neuEl.checked = false; }
    var neubau = neuEl.checked, modern = form.querySelector('[data-ms="modern"]').checked;
    var vormiete = val("vormiete");
    var R = { ok: false, fl: fl };
    if (fl < 10) { msBox.innerHTML = L('<p class="rc-ms-warn">Bitte geben Sie die Wohnfläche an.</p>', '<p class="rc-ms-warn">Please enter the living area.</p>'); msLast = null; return null; }
    var k = msClass(bj, ow), row = null;
    if (k) for (var i = 0; i < MS.length; i++) { var r = MS[i]; if (r[1] === lage && r[2] === k && fl >= r[3] && fl < r[4]) { row = r; break; } }
    var groups = ["bad", "kueche", "wohnung", "gebaeude", "umfeld"], net = 0;
    groups.forEach(function (g) { var el = form.querySelector('input[name="g_' + g + '"]:checked'); net += el ? +el.value : 0; });
    var html = "";
    if (!row) {
      // Bezugsfertig ab 2025: nicht im Mietspiegel, Mietpreisbremse gilt nicht (Erstnutzung nach 01.10.2014)
      R.frei = true; R.ovm = null;
      msBox.innerHTML = L('<div class="rc-ms-head"><span>Mietpreisbremse gilt nicht</span></div><p>Wohnungen, die ab 2025 bezugsfertig wurden, sind nicht im Mietspiegel erfasst. Als Neubau unterliegen sie nicht der Mietpreisbremse. Bitte tragen Sie Ihre erzielbare Miete selbst ein.</p>', '<div class="rc-ms-head"><span>Rent cap does not apply</span></div><p>Apartments ready for occupancy from 2025 onwards are not covered by the rent index. As new builds, they are not subject to the rent cap. Please enter the rent you can achieve yourself.</p>');
      msLast = { monat: null, text: "Bezugsfertig ab 2025, nicht im Mietspiegel, Mietpreisbremse gilt nicht", en: "Ready for occupancy from 2025, not in the rent index, rent cap does not apply" };
      var ownR = form.querySelector('input[name="mietmodus"][data-v="own"]');
      if (ownR && !ownR.checked) { ownR.checked = true; setTimeout(function () { syncMiete(); form.querySelector('[data-k="miete"]').focus({ preventScroll: true }); }, 0); }
      return msLast;
    }
    var u = row[5], m = row[6], o = row[7];
    var ovm = m + (net > 0 ? net * 0.2 * (o - m) : net * 0.2 * (m - u));
    var minder = alt && form.querySelector('input[name="r_minder"]').checked;
    if (minder) ovm -= 0.33;
    ovm = Math.round(ovm * 100) / 100;
    var frei = neubau || modern;
    var grenze = Math.round(ovm * 1.1 * 100) / 100;
    var monat, basis;
    if (frei) { monat = o * fl; basis = "frei"; }
    else { monat = grenze * fl; basis = "bremse"; if (vormiete > monat) { monat = vormiete; basis = "vormiete"; } }
    monat = Math.round(monat);
    var feld = feldText(lage, k, row, EN), plus = net > 0 ? "+" : "−", nAbs = Math.abs(net);
    var einord = net === 0 ? L("Ausstattung normal: Mittelwert", "Standard features: average")
      : L("Ausstattung " + plus + nAbs + " Gruppe" + (nAbs > 1 ? "n" : "") + ": " + plus + nAbs * 20 + " % Richtung " + (net > 0 ? "Oberwert" : "Unterwert"),
          "Features " + plus + nAbs + " group" + (nAbs > 1 ? "s" : "") + ": " + nAbs * 20 + "% towards the " + (net > 0 ? "upper" : "lower") + " value");
    var strich = function (n) { return L(zwei(n) + " €", "€" + zwei(n, true)); };
    html += '<div class="rc-ms-head"><span>' + L("Mietspiegel 2026, Zeile ", "Rent index 2026, row ") + row[0] + '</span><small>' + feld + '</small></div>';
    html += '<div class="rc-ms-bar" aria-hidden="true"><i style="left:0">' + strich(u) + '</i><i style="left:' + ((m - u) / (o - u) * 100).toFixed(1) + '%">' + strich(m) + '</i><i style="left:100%">' + strich(o) + '</i><b style="left:' + Math.max(0, Math.min(100, (ovm - u) / (o - u) * 100)).toFixed(1) + '%"></b></div>';
    html += '<dl class="rc-ms-dl"><div><dt>' + L("Ortsübliche Vergleichsmiete", "Local reference rent") + '</dt><dd>' + qm(ovm, EN) + '</dd></div><div><dt>' + einord + (minder ? L(", Abschlag Minderausstattung −0,33 €", ", deduction for basic facilities −€0.33") : "") + '</dt><dd></dd></div>';
    if (basis === "frei") {
      html += '<div><dt>' + L("Mietpreisbremse gilt nicht", "Rent cap does not apply") + ' (' + (neubau ? L("Erstvermietung nach 01.10.2014", "first let after 1 October 2014") : L("erste Vermietung nach umfassender Modernisierung", "first letting after comprehensive modernisation")) + ')</dt><dd></dd></div></dl>';
      html += '<p class="rc-ms-big"><span>' + L("Vorsichtig angesetzt mit dem Oberwert der Spanne", "Cautiously set at the upper value of the range") + '</span><strong>' + eur(monat) + '</strong><em>' + L("Kaltmiete pro Monat (" + qm(o) + "). Die Miete ist frei verhandelbar und kann auch darüber liegen.", "Rent excl. utilities per month (" + qm(o, true) + "). The rent is freely negotiable and may also be higher.") + '</em></p>';
    } else {
      html += '<div><dt>' + L("Höchstgrenze Mietpreisbremse (+10 %)", "Maximum under the rent cap (+10%)") + '</dt><dd>' + qm(grenze, EN) + '</dd></div></dl>';
      html += '<p class="rc-ms-big"><span>' + (basis === "vormiete" ? L("Zulässig wegen höherer Vormiete", "Permitted because of the higher previous rent") : L("Höchstens zulässige Kaltmiete bei Neuvermietung", "Maximum permitted rent excl. utilities for a new tenancy")) + '</span><strong>' + eur(monat) + '</strong><em>' + L("pro Monat für ", "per month for ") + fl.toLocaleString(LOC) + L(" m². Dieser Wert fließt in den Vergleich ein.", " m². This figure is used in the comparison.") + '</em></p>';
    }
    html += '<p class="rc-ms-note">' + L("Alle Angaben dienen nur der Orientierung und sind ohne Gewähr. Die Spanneneinordnung folgt der Orientierungshilfe des Mietspiegels, die nicht zum qualifizierten Teil gehört. Modernisierungen der letzten drei Jahre können einen Zuschlag erlauben. Ich prüfe Ihre zulässige Miete gern verbindlich.",
      "All information is for guidance only and provided without guarantee. The position within the range follows the rent index’s guidance, which is not part of its “qualified” (legally privileged) section. Modernisation in the last three years may allow a surcharge. I am happy to check your permitted rent bindingly.") + '</p>';
    msBox.innerHTML = html;
    // Zusammenfassung für die Anfrage: deutsch für Matthias Buchert, englisch für den Antwort-Entwurf
    var kurz = function (en) {
      var ort = pz.plz ? (en ? "Postcode " : "PLZ ") + pz.plz + (pz.ow === "ost" ? (en ? " (East)" : " (Ost)") : pz.ow === "west" ? " (West)" : "") + ", " : "";
      var spanne = en ? "€" + zwei(u, en) + "/" + zwei(m, en) + "/" + zwei(o, en) + " per m²" : zwei(u) + "/" + zwei(m) + "/" + zwei(o) + " €/m²";
      return ort + (en ? "row " : "Zeile ") + row[0] + " (" + feldText(lage, k, row, en) + "), " + (en ? "range " : "Spanne ") + spanne + ", " + (en ? "rating " : "Einordnung ") + (net >= 0 ? "+" : "") + net +
        (en ? ", local reference rent " : ", ortsübliche Vergleichsmiete ") + qm(ovm, en) + (minder ? (en ? " incl. deduction for basic facilities" : " inkl. Abschlag Minderausstattung") : "") + ", " +
        (basis === "frei" ? (en ? "rent cap does not apply, upper value used" : "Mietpreisbremse gilt nicht, angesetzt Oberwert")
          : basis === "vormiete" ? (en ? "previous rent used" : "angesetzt Vormiete")
          : (en ? "maximum +10% = " : "Höchstgrenze +10 % = ") + qm(grenze, en)) +
        (en ? ", living area " : ", Wohnfläche ") + (en ? fl : String(fl).replace(".", ",")) + (en ? " m², rent " : " m², Miete ") + eurIn(monat, en) + (en ? "/month" : "/Monat");
    };
    msLast = { monat: monat, text: kurz(false), en: kurz(true) };
    return msLast;
  }
  function mietModus() { return radio("mietmodus", "calc"); }
  var mseg = q("[data-mseg]");
  function syncMiete() {
    var own = mietModus() === "own";
    mseg.classList.toggle("is-right", !own);
    q("[data-mown]").classList.toggle("open", own);
    q("[data-mcalc]").classList.toggle("open", !own);
  }
  mseg.addEventListener("change", syncMiete); syncMiete();

  function mieteAktuell() {
    if (mietModus() === "own") return val("miete");
    var ms = mietspiegel();
    if (ms && ms.monat != null) return ms.monat;
    return val("miete");
  }

  function inputs() {
    return {
      W: val("wert"), miete: mieteAktuell(), kosten: val("kosten"),
      kaufjahr: val("kaufjahr") || NOW, kaufpreis: val("kaufpreis"),
      schuld: val("schuld"), zins: val("zins") / 100, rate: val("rate"),
      N: Math.max(1, Math.min(30, Math.round(val("jahre")) || 10)),
      st: Math.min(0.45, Math.max(0, val("steuer") / 100)),
      g: val("wachstum") / 100, mp: val("mietplus") / 100, r: val("anlage") / 100, vk: val("vk") / 100,
      nutzung: radio("nutzung", "selbst")
    };
  }

  // Modell: Vermögen nach N Jahren bei "jetzt verkaufen" und "vermieten, dann verkaufen"
  function model(p, W) {
    var rn = p.r * (1 - ABG), held = Math.max(0, NOW - p.kaufjahr), basis = p.kaufpreis * 1.1;
    var afaJahr = p.kaufpreis > 0 ? basis * 0.75 * 0.02 : 0;
    var rate = p.rate; if (p.schuld > 0 && rate <= 0) rate = p.schuld * (p.zins + 0.02) / 12;
    var afaBisher = p.nutzung === "vermietet" ? afaJahr * held : 0;
    var erl0 = W * (1 - p.vk), spek0 = 0;
    if (held < 10 && p.nutzung !== "selbst" && p.kaufpreis > 0) spek0 = Math.max(0, erl0 - (basis - afaBisher)) * p.st;
    var netto0 = erl0 - p.schuld - spek0;
    function rentWealth(t, debtT, cashT, afaT) {
      var erl = W * Math.pow(1 + p.g, t) * (1 - p.vk), tax = 0;
      if (held + t < 10 && p.kaufpreis > 0) tax = Math.max(0, erl - (basis - afaT)) * p.st;
      return erl - tax - debtT + cashT;
    }
    var debt = p.schuld, cash = 0, afaKum = afaBisher, sellLine = [netto0], rentLine = [rentWealth(0, debt, 0, afaKum)], cf1 = 0;
    for (var y = 1; y <= p.N; y++) {
      var m = p.miete * Math.pow(1 + p.mp, y - 1) * 12, c = p.kosten * Math.pow(1.02, y - 1) * 12, zinsen = 0, paid = 0;
      for (var mo = 0; mo < 12 && debt > 0.5; mo++) {
        var zi = debt * p.zins / 12, pay = Math.min(rate, debt + zi);
        zinsen += zi; paid += pay; debt = debt + zi - pay;
      }
      var afa = (held + y) <= 50 ? afaJahr : 0; afaKum += afa;
      var cf = m - c - paid - (m - c - zinsen - afa) * p.st;
      if (y === 1) cf1 = cf / 12;
      cash = cash * (1 + rn) + cf;
      sellLine.push(netto0 * Math.pow(1 + rn, y));
      rentLine.push(rentWealth(y, debt, cash, afaKum));
    }
    return { sell: sellLine[p.N], rent: rentLine[p.N], sellLine: sellLine, rentLine: rentLine, netto0: netto0, spek0: spek0, cf1: cf1, held: held,
             rendite: W > 0 ? (p.miete - p.kosten) * 12 / W * 100 : 0 };
  }

  var last = null;
  function compute() {
    var p = inputs(), R = model(p, p.W), lo = model(p, p.W * 0.9), hi = model(p, p.W * 1.1);
    var quelle = radio("wertquelle", "schaetzung");
    var spread = Math.max(Math.abs(hi.sell - R.sell), Math.abs(hi.rent - R.rent), Math.abs(R.sell - lo.sell), Math.abs(R.rent - lo.rent));
    var win = R.sell >= R.rent ? "sell" : "rent";
    var flips = ((lo.sell >= lo.rent ? "sell" : "rent") !== win) || ((hi.sell >= hi.rent ? "sell" : "rent") !== win);
    var diff = Math.abs(R.sell - R.rent), N = p.N, freiAb = p.kaufjahr + 10;

    out("jahre").textContent = N;
    tween(out("sell"), R.sell); tween(out("rent"), R.rent);
    ["tj1", "tj2"].forEach(function (k) { var e = out(k); if (e) e.textContent = L("nach " + N + " Jahren", "after " + N + " years"); });
    var unsicher = quelle === "schaetzung";
    out("sellr").textContent = unsicher ? "± " + eurR(Math.abs(hi.sell - R.sell)) + L(" je nach Marktwert", " depending on market value") : L("Erlös angelegt", "proceeds invested");
    out("rentr").textContent = unsicher ? "± " + eurR(Math.abs(hi.rent - R.rent)) + L(" je nach Marktwert", " depending on market value") : L("danach verkauft", "then sold");
    document.querySelectorAll(".rc-opt").forEach(function (o) { o.classList.toggle("is-win", o.getAttribute("data-win") === win); });
    var v = diff < p.W * 0.02 ? L("Beide Wege liegen <b>fast gleichauf</b>.", "Both options are <b>almost level</b>.")
      : L("<b>" + (win === "sell" ? "Verkaufen" : "Vermieten") + "</b> liegt nach " + N + " Jahren um <b>" + eur(diff) + "</b> vorn.",
          "<b>" + (win === "sell" ? "Selling" : "Renting out") + "</b> is ahead by <b>" + eur(diff) + "</b> after " + N + " years.");
    if (unsicher && flips) v += L(" <span class=\"rc-warn\">Aber: Schon 10 % Abweichung beim Marktwert drehen dieses Ergebnis um.</span>", " <span class=\"rc-warn\">But: a difference of just 10% in the market value reverses this result.</span>");
    out("verdict").innerHTML = v;
    out("netto").textContent = eur(R.netto0);
    out("spek").textContent = R.spek0 > 0 ? eur(R.spek0) : L("steuerfrei", "tax-free");
    out("rendite").textContent = pct(R.rendite);
    out("cf").textContent = (R.cf1 >= 0 ? "+" : "") + eur(R.cf1);
    out("cf").classList.toggle("neg", R.cf1 < 0);

    var hints = [];
    if (p.nutzung === "selbst" && R.held < 10) hints.push(L("Sie wohnen selbst darin: Ein Verkauf ist heute steuerfrei. Ziehen Sie aus und vermieten, wird ein Verkauf vor " + freiAb + " steuerpflichtig.",
      "You live there yourself: a sale is tax-free today. If you move out and rent it out, a sale before " + freiAb + " becomes taxable."));
    else if (R.held < 10 && R.spek0 > 0) hints.push(L("Ab " + freiAb + " können Sie steuerfrei verkaufen. Ein Verkauf heute kostet rund " + eur(R.spek0) + " Steuer.",
      "From " + freiAb + " you can sell tax-free. A sale today costs around " + eur(R.spek0) + " in tax."));
    if (R.rendite < p.r * 100) hints.push(L("Die Mietrendite (" + pct(R.rendite) + ") liegt unter Ihrer angenommenen Anlagerendite (" + pct(p.r * 100) + "). Vermieten rechnet sich dann vor allem über die Wertsteigerung.",
      "The rental yield (" + pct(R.rendite) + ") is below your assumed investment return (" + pct(p.r * 100) + "). Renting out then pays off mainly through price growth."));
    if (mietModus() === "calc" && msLast && msLast.monat != null) hints.unshift(L("Gerechnet mit " + eur(msLast.monat) + " Kaltmiete, dem Höchstwert nach Mietspiegel und Mietpreisbremse.",
      "Calculated with rent of " + eur(msLast.monat) + " excl. utilities, the maximum under the rent index and rent cap."));
    if (R.cf1 < 0) hints.push(L("Bei Vermietung zahlen Sie anfangs monatlich rund " + eur(-R.cf1) + " zu.",
      "If you rent out, you initially pay in around " + eur(-R.cf1) + " per month."));
    out("hints").innerHTML = hints.map(function (h) { return "<li>" + h + "</li>"; }).join("");

    // Anfrage-Karte passend zur Ausgangslage
    var anl = q('[name="anliegen"]');
    if (unsicher) {
      anl.value = "Ergebnis und Marktwertberechnung";
      out("leadt").innerHTML = L("Ihr Ergebnis hängt stark am Marktwert: Schon 10 % Abweichung verschieben es um bis zu <b>" + eurR(spread) + "</b>. Deshalb berechne ich Ihnen zusätzlich den aktuellen Marktwert Ihrer Wohnung, kostenlos und innerhalb von 24 Stunden.",
        "Your result depends heavily on the market value: a difference of just 10% shifts it by up to <b>" + eurR(spread) + "</b>. That is why I also calculate the current market value of your apartment for you, free of charge and within 24 hours.");
    } else {
      anl.value = "Ergebnis und Beratung";
      out("leadt").innerHTML = L("Ich prüfe Ihr Ergebnis persönlich und sende es Ihnen innerhalb von 24 Stunden per E-Mail. Wenn Sie möchten, gehe ich es danach mit Ihnen durch, kostenlos und unverbindlich.",
        "I check your result personally and send it to you by email within 24 hours. If you like, I will then go through it with you, free and without obligation.");
    }
    var mse = form.querySelector('input[name="ms_ergebnis"]');
    if (mse) mse.value = mietModus() === "calc" && msLast ? msLast.text : "";
    if (msEn) msEn.value = mietModus() === "calc" && msLast ? msLast.en : "";
    if (mietModus() === "calc" && msLast && msLast.monat != null) form.querySelector('[data-k="miete"]').setAttribute("data-calc", msLast.monat);
    var erg = form.querySelector('input[name="ergebnis"]');
    if (erg) erg.value = "Nach " + N + " Jahren: Verkaufen " + eurIn(R.sell) + ", Vermieten " + eurIn(R.rent) + " (Vorteil " + (win === "sell" ? "Verkaufen" : "Vermieten") + " " + eurIn(diff) + "). Nettoerlös heute " + eurIn(R.netto0) +
      ", Steuer bei Verkauf heute " + (R.spek0 > 0 ? eurIn(R.spek0) : "keine") + ", Mietrendite " + pctIn(R.rendite) + ", monatlich bei Vermietung " + eurIn(R.cf1) + ".";
    if (ergEn) ergEn.value = "After " + N + " years: selling " + eurIn(R.sell, true) + ", renting out " + eurIn(R.rent, true) + " (advantage of " + (win === "sell" ? "selling" : "renting out") + " " + eurIn(diff, true) + "). Net proceeds today " + eurIn(R.netto0, true) +
      ", tax if sold today " + (R.spek0 > 0 ? eurIn(R.spek0, true) : "none") + ", rental yield " + pctIn(R.rendite, true) + ", monthly if rented out " + eurIn(R.cf1, true) + ".";
    chart(R.sellLine, R.rentLine);
    progress();
    last = R;
  }

  function chart(a, b) {
    var svg = out("chart"), W = 320, H = 140, pad = 6;
    var all = a.concat(b), mn = Math.min.apply(null, all), mx = Math.max.apply(null, all);
    if (mx - mn < 1) { mx += 1; mn -= 1; }
    mn = mn < 0 ? mn : mn * 0.9;
    function pts(arr) {
      return arr.map(function (v, i) {
        var x = pad + i * (W - 2 * pad) / (arr.length - 1), y = H - pad - (v - mn) / (mx - mn) * (H - 2 * pad);
        return x.toFixed(1) + "," + y.toFixed(1);
      }).join(" ");
    }
    svg.innerHTML = '<polyline class="c-sell" points="' + pts(a) + '"/><polyline class="c-rent" points="' + pts(b) + '"/>';
    if (!calm) svg.querySelectorAll("polyline").forEach(function (p) {
      var L = p.getTotalLength ? p.getTotalLength() * 4 : 1200;
      p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
      p.getBoundingClientRect();
      p.style.transition = "stroke-dashoffset .9s cubic-bezier(.22,1,.36,1)";
      p.style.strokeDashoffset = 0;
      setTimeout(function () { p.style.strokeDasharray = ""; p.style.strokeDashoffset = ""; p.style.transition = ""; }, 950);
    });
    var ax = out("axis"); if (ax) ax.innerHTML = "<span>" + L("heute", "today") + "</span><span>in " + (a.length - 1) + L(" Jahren", " years") + "</span>";
  }

  function tween(el, to) {
    var from = parseFloat(el.getAttribute("data-v") || "0");
    el.setAttribute("data-v", to);
    if (calm || !isFinite(from)) { el.textContent = eur(to); return; }
    var t0 = performance.now(), d = 600;
    (function step(t) {
      var k = Math.min(1, (t - t0) / d); k = 1 - Math.pow(1 - k, 3);
      el.textContent = eur(from + (to - from) * k);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }

  form.addEventListener("focusout", function (e) {
    var el = e.target;
    if (!el.matches || !el.matches("input[data-k]")) return;
    var k = el.getAttribute("data-k");
    if (["wert", "miete", "kosten", "kaufpreis", "schuld", "rate"].indexOf(k) >= 0) { var n = val(k); el.value = n ? Math.round(n).toLocaleString(LOC) : "0"; }
  });
  var timer;
  form.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(compute, 250); });
  form.addEventListener("change", compute);
  // ---------- Schritt für Schritt: erst alle Angaben, dann Ergebnis anfordern ----------
  var ready = false, formOpen = false;
  function raw(k) { var el = form.querySelector('[data-k="' + k + '"]'); return el ? el.value.trim() : ""; }
  function stepsStatus() {
    var own = mietModus() === "own";
    var jahr = val("kaufjahr");
    return {
      wert: val("wert") >= 10000 && !!form.querySelector('input[name="wertquelle"]:checked'),
      miete: own ? val("miete") >= 50 : !!(msLast && msLast.monat > 0),
      kosten: raw("kosten") !== "",
      nutzung: !!form.querySelector('input[name="nutzung"]:checked'),
      kauf: jahr >= 1950 && jahr <= NOW && val("kaufpreis") >= 10000
    };
  }
  function progress() {
    var st = stepsStatus(), keys = Object.keys(st), done = keys.filter(function (k) { return st[k]; }).length, left = keys.length - done;
    keys.forEach(function (k) { var li = q('[data-step="' + k + '"]'); if (li) li.classList.toggle("done", st[k]); });
    var bar = out("prog"); if (bar) bar.style.width = (done / keys.length * 100) + "%";
    var nowReady = left === 0;
    out("gateh").textContent = nowReady ? L("Verkaufen oder vermieten? Ihr Ergebnis ist berechnet.", "Sell or rent out? Your result is ready.")
      : (left === 1 ? L("Noch 1 Angabe bis zu Ihrem Ergebnis", "1 more detail until your result") : L("Noch " + left + " Angaben bis zu Ihrem Ergebnis", left + " more details until your result"));
    var names = EN ? { wert: "market value and source", miete: "rent", kosten: "costs not chargeable to the tenant", nutzung: "current use", kauf: "year of purchase and purchase price" }
      : { wert: "Marktwert und Herkunft", miete: "Kaltmiete", kosten: "nicht umlagefähige Kosten", nutzung: "aktuelle Nutzung", kauf: "Kaufjahr und Kaufpreis" };
    out("nexttxt").innerHTML = nowReady ? L("<b>Alle Angaben vollständig.</b> Ihr Ergebnis ist berechnet.", "<b>All details complete.</b> Your result is ready.")
      : L("Noch offen: ", "Still missing: ") + keys.filter(function (k) { return !st[k]; }).map(function (k) { return names[k]; }).join(", ") + ".";
    q("[data-nextbox]").classList.toggle("is-ready", nowReady);
    q("[data-go-wrap]").classList.toggle("open", nowReady && !formOpen);
    q("[data-pending]").classList.toggle("open", !nowReady);
    q("[data-ready]").classList.toggle("open", nowReady);
    q("[data-open]").hidden = formOpen;
    if (!nowReady && formOpen) { formOpen = false; q("[data-formbox]").classList.remove("open"); }
    if (nowReady && !ready && !calm) { var c = q("[data-lead]"); c.classList.remove("pop"); c.offsetWidth; c.classList.add("pop"); }
    ready = nowReady;
    if (typeof syncMini === "function") syncMini();
  }
  function openForm(scroll) {
    if (!ready) return;
    formOpen = true;
    q("[data-formbox]").classList.add("open");
    q("[data-open]").hidden = true;
    q("[data-go-wrap]").classList.remove("open");
    var card = q("[data-lead]");
    if (scroll) card.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });
    setTimeout(function () { var a = q("#rc-adresse"); if (a && !a.value) a.focus({ preventScroll: true }); }, 450);
    if (typeof syncMini === "function") syncMini();
  }
  q("[data-open]").addEventListener("click", function () { openForm(false); });
  q("[data-go]").addEventListener("click", function () { openForm(true); });
  var syncMini = null;

  compute();

  // ---------- Anfrage ----------
  var errBox = q("[data-rc-errors]"), card = q("[data-lead]");
  var adrCalc = form.querySelector('[data-ms="adr"]'), adrLead = f("adresse"), leadTouched = false;
  adrLead.addEventListener("input", function () { leadTouched = true; });
  adrCalc.addEventListener("input", function () { if (!leadTouched) adrLead.value = adrCalc.value; });
  function f(n) { return q('[name="' + n + '"][form="rechner"]') || form.querySelector('[name="' + n + '"]'); }
  function errorsFor() {
    var e = [];
    document.querySelectorAll(".rc-lead-body .is-bad").forEach(function (el) { el.classList.remove("is-bad"); });
    function bad(n, msg) { f(n).classList.add("is-bad"); e.push(msg); }
    if (f("adresse").value.trim().length < 6) bad("adresse", L("Bitte geben Sie die Adresse der Wohnung an.", "Please enter the address of the apartment."));
    if (f("name").value.trim().length < 3) bad("name", L("Bitte geben Sie Ihren Vor- und Nachnamen an.", "Please enter your first and last name."));
    if (f("telefon").value.replace(/[^0-9]/g, "").length < 6) bad("telefon", L("Bitte geben Sie eine gültige Telefonnummer an.", "Please enter a valid phone number."));
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f("email").value.trim())) bad("email", L("Bitte prüfen Sie Ihre E-Mail-Adresse.", "Please check your email address."));
    if (!f("einwilligung").checked) e.push(L("Bitte bestätigen Sie die Einwilligung.", "Please confirm your consent."));
    return e;
  }
  form.addEventListener("submit", function (ev) {
    var btn = ev.submitter;
    if (!btn || !btn.hasAttribute("data-send")) { ev.preventDefault(); return; }
    compute();
    if (!ready) { ev.preventDefault(); return; }
    var mf = form.querySelector('[data-k="miete"]');
    if (mietModus() === "calc" && msLast && msLast.monat != null) mf.value = Math.round(msLast.monat).toLocaleString(LOC);
    var e = errorsFor();
    if (e.length) {
      ev.preventDefault();
      errBox.innerHTML = "<ul>" + e.map(function (t) { return "<li>" + t + "</li>"; }).join("") + "</ul>";
      errBox.hidden = false;
      if (!calm) { card.classList.remove("shake"); card.offsetWidth; card.classList.add("shake"); }
      return;
    }
    btn.classList.add("is-sending");
  });
  document.addEventListener("input", function (e) { if (e.target.classList && e.target.classList.contains("is-bad")) e.target.classList.remove("is-bad"); });
  // Enter in Rechnerfeldern schickt nichts ab
  form.addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.matches("input[data-k]")) { e.preventDefault(); e.target.blur(); } });

  // ---------- Leiste am Handy: erst wenn alle Angaben da sind ----------
  var mini = q("[data-mini]");
  if (mini && "IntersectionObserver" in window) {
    var cardVis = false;
    syncMini = function () { mini.classList.toggle("on", ready && !formOpen && !cardVis && window.innerWidth <= 900); };
    new IntersectionObserver(function (e) { cardVis = e[0].isIntersecting; syncMini(); }, { threshold: 0.2 }).observe(card);
    mini.hidden = false;
    mini.addEventListener("click", function () { openForm(true); });
    syncMini();
  }
})();
