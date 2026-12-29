<?php
/**
 * Buchert Immobilien – Formularversand
 * Nimmt Bewertungs-, Suchprofil- und Rückrufanfragen entgegen, prüft sie und sendet sie per E-Mail.
 * Regel: Berechnete Ergebnisse gehen nie automatisch an Kunden, sondern nur als Entwurf zur Freigabe an EMPFAENGER.
 * Es werden keine Daten auf dem Server gespeichert.
 */
declare(strict_types=1);
date_default_timezone_set('Europe/Berlin');
require __DIR__ . '/kundenmail.php'; // Vorlagen der E-Mails an Kunden

// ---------- Einstellungen ----------
const EMPFAENGER = 'matthias.buchert@evernest.com';          // Hier landen alle Anfragen
const ABSENDER   = 'anfrage@buchert-immobilien.de';          // Muss als Postfach bei IONOS angelegt sein
const ABSENDER_NAME = 'Buchert Immobilien';
const MIN_SEKUNDEN = 3;                                       // Schneller abgeschickt = vermutlich Bot

function back(string $path): never {
    header('Location: ' . $path, true, 303);
    exit;
}
function field(string $k, int $max = 300): string {
    $v = $_POST[$k] ?? '';
    if (is_array($v)) { $v = implode(', ', array_map('strval', $v)); }
    $v = trim(str_replace(["\r", "\n", "\0"], ' ', (string)$v));
    return mb_substr($v, 0, $max);
}
function telefonOk(string $tel): bool {
    return strlen(preg_replace('/\D/', '', $tel)) >= 6 && !preg_match('/[^0-9+ ()\/\-]/', $tel);
}
function enc(string $s): string { return '=?UTF-8?B?' . base64_encode($s) . '?='; }
function sende(string $an, string $betreff, string $text, string $replyTo = '', string $html = '', array $bilder = []): bool {
    $headers = [
        'From: ' . enc(ABSENDER_NAME) . ' <' . ABSENDER . '>',
        'MIME-Version: 1.0',
    ];
    if ($html === '') {
        $headers[] = 'Content-Type: text/plain; charset=UTF-8';
        $headers[] = 'Content-Transfer-Encoding: 8bit';
    } else {
        $grenze = 'bi-' . bin2hex(random_bytes(12));
        $alternativ = 'multipart/alternative; boundary="' . $grenze . '"';
        $teil = fn(string $art, string $inhalt) => "--$grenze\r\nContent-Type: $art; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($inhalt));
        $text = $teil('text/plain', $text) . $teil('text/html', $html) . "--$grenze--\r\n";
        // Bilder direkt mitsenden (cid:name), damit sie auch ohne Nachladen erscheinen
        $bilder = array_filter($bilder, 'is_readable');
        if ($bilder) {
            $aussen = 'bi-' . bin2hex(random_bytes(12));
            $text = "--$aussen\r\nContent-Type: $alternativ\r\n\r\n$text";
            foreach ($bilder as $cid => $datei) {
                $text .= "--$aussen\r\nContent-Type: image/jpeg; name=\"$cid.jpg\"\r\nContent-Transfer-Encoding: base64\r\nContent-ID: <$cid>\r\nContent-Disposition: inline; filename=\"$cid.jpg\"\r\n\r\n" . chunk_split(base64_encode((string)file_get_contents($datei)));
            }
            $text .= "--$aussen--\r\n";
            $alternativ = 'multipart/related; type="multipart/alternative"; boundary="' . $aussen . '"';
        }
        $headers[] = 'Content-Type: ' . $alternativ;
    }
    if ($replyTo !== '') { $headers[] = 'Reply-To: ' . $replyTo; }
    return mail($an, enc($betreff), $text, implode("\r\n", $headers), '-f' . ABSENDER);
}
/** Anfrage an Matthias Buchert senden, gestaltet wie die Kunden-E-Mails und mit Textfassung */
function sendeIntern(string $betreff, string $titel, string $text, string $email, string $tel, string $vorweg = '', string $textVorweg = ''): bool {
    return sende(EMPFAENGER, $betreff, $textVorweg . $text, $email, internHtml($titel, $text, $email, $tel, $vorweg));
}
/** Freigabe-Block mit Knopf, der die fertige Antwort an den Kunden zum Prüfen und Senden öffnet */
function freigabeBlock(string $an, string $betreff, string $entwurf): string {
    $p = fn(string $s, string $stil) => '<p style="margin:0 0 16px;' . MAIL_SCHRIFT . "$stil\">" . mailH($s) . '</p>';
    $link = 'mailto:' . str_replace('%40', '@', rawurlencode($an)) . '?subject=' . rawurlencode($betreff)
        . '&body=' . rawurlencode(str_replace("\n", "\r\n", $entwurf));
    return $p('Der Kunde hat bisher nur eine Eingangsbestätigung ohne Zahlen erhalten. Mit dem Knopf öffnet sich die fertige E-Mail an den Kunden. Sie können sie prüfen, ändern und dann senden.', 'font-size:16px;line-height:1.55;color:#000000')
        . mailKnopf('Prüfen und an Kunden senden', $link, true) . mailAbstand(16)
        . $p("Falls sich nichts öffnet: Text kopieren und an $an senden.", 'font-size:14px;line-height:1.5;color:#595959')
        . MAIL_TABELLE . '><tr><td bgcolor="#ECEAE5" style="background:#ECEAE5;border-radius:20px;padding:22px 24px;' . MAIL_SCHRIFT . 'font-size:15px;line-height:1.55;color:#000000"><strong>Betreff: ' . mailH($betreff) . '</strong><br><br>' . nl2br(mailH($entwurf)) . '</td></tr></table>'
        . mailAbstand(32) . mailZwischentitel('Anfrage des Kunden');
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { back('/'); }

// Englische Formulare (/en/) senden sprache=en. Matthias Buchert bekommt die Anfrage trotzdem auf Deutsch,
// der Kunde seine Bestätigung und der Freigabe-Entwurf sind auf Englisch.
$en = field('sprache', 2) === 'en';
define('SEITE_DANKE', $en ? '/en/thank-you/' : '/danke/');
define('SEITE_RUECKRUF', $en ? '/en/thank-you/callback/' : '/danke/rueckruf/');
define('SEITE_FEHLER', $en ? '/en/error/' : '/fehler/');
$spracheText = $en ? "Sprache: Englisch (Anfrage über die englische Website)\n" : '';

// Spam-Schutz: verstecktes Feld und Mindestdauer
if (field('website') !== '') { back(SEITE_DANKE); }
$ts = (int)field('ts', 20);
if ($ts > 0 && (time() * 1000 - $ts) < MIN_SEKUNDEN * 1000) { back(SEITE_DANKE); }

$typ = field('typ', 20);
if (!in_array($typ, ['verkauf', 'kauf', 'kontakt', 'rueckruf', 'termin', 'rechner'], true)) { back(SEITE_FEHLER); }

// ---------- Rückruftermin ----------
// rueckruf: Terminwunsch nach einer Anfrage (Danke-Seite). termin: Telefontermin statt Online-Formular, eigene Anfrage.
if ($typ === 'rueckruf' || $typ === 'termin') {
    $neu = $typ === 'termin';
    $ref = $neu ? strtoupper(substr(bin2hex(random_bytes(4)), 0, 6)) : preg_replace('/[^A-Za-z0-9]/', '', field('ref', 16));
    $datum = field('datum', 10);
    $zeit = field('uhrzeit', 5);
    $tageszeit = field('tageszeit', 20);
    $d = DateTime::createFromFormat('Y-m-d', $datum);
    $morgen = (new DateTime('tomorrow'))->setTime(0, 0);
    if (!$d || $d < $morgen || $d->format('N') === '7') { back(SEITE_FEHLER); }
    if ($neu && ($d->format('N') === '6' || $d > new DateTime('+21 days'))) { back(SEITE_FEHLER); }
    if ($zeit !== '') {
        if (!preg_match('/^([01]\d|20):[0-5]\d$/', $zeit) || $zeit < '08:00' || $zeit > '20:00') { back(SEITE_FEHLER); }
        $wann = 'um ' . $zeit . ' Uhr';
    } elseif (in_array($tageszeit, ['Vormittag', 'Nachmittag'], true)) {
        $wann = $tageszeit === 'Vormittag' ? 'vormittags zwischen 8 und 12 Uhr' : 'nachmittags zwischen 12 und 20 Uhr';
    } else { back(SEITE_FEHLER); }
    $tage = ['', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];
    $datumText = $tage[(int)$d->format('N')] . ', ' . $d->format('d.m.Y');
    $name = field('name', 120);
    $email = field('email', 200);
    if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) { back(SEITE_FEHLER); }
    $tel = field('telefon', 40);
    if (($neu || $tel !== '') && !telefonOk($tel)) { back(SEITE_FEHLER); }
    if ($neu && (mb_strlen($name) < 2 || field('einwilligung', 5) !== 'ja')) { back(SEITE_FEHLER); }
    $quelle = $neu ? field('quelle', 300) : '';
    $betreff = ($neu ? 'Neuer Telefontermin' : 'Rückrufwunsch') . " $ref: $datumText, $wann";
    if (stripos($quelle, 'Google Ads') !== false) { $betreff = '[Google Ads] ' . $betreff; }
    $text = ($neu ? "Neuer Telefontermin über buchert-immobilien.de\nReferenz: $ref\nEingang: " . date('d.m.Y H:i') : "Rückrufwunsch zur Anfrage $ref") . "\n\nTermin: $datumText, $wann\n"
        . ($name !== '' ? "Name: $name\n" : '') . ($email !== '' ? "E-Mail: $email\n" : '') . ($tel !== '' ? "Telefon: $tel\n" : '') . ($neu ? "Einwilligung zur Kontaktaufnahme: ja\n" : '') . $spracheText
        . ($quelle !== '' ? "\nQUELLE\n$quelle\n" : '');
    if (!sendeIntern($betreff, ($neu ? 'Neuer Telefontermin' : 'Rückruf') . " am $datumText, $wann", $text, $email, $tel)) { back(SEITE_FEHLER); }
    if ($email !== '') { sendeKunde($email, $name, $en
        ? kundenVorlageEn('rueckruf', ['ref' => $ref, 'datum' => $d->format('l, j F Y'), 'wann' => $zeit !== '' ? "at $zeit" : ($tageszeit === 'Vormittag' ? 'in the morning, between 8 am and 12 noon' : 'in the afternoon, between 12 noon and 8 pm')])
        : kundenVorlage('rueckruf', ['ref' => $ref, 'datum' => $datumText, 'wann' => $wann])); }
    $ziel = ($neu ? ['t' => 'termin', 'ref' => $ref] : []) + ($email === '' ? ['k' => 'tel'] : []);
    back(SEITE_RUECKRUF . ($ziel ? '?' . http_build_query($ziel) : ''));
}

// ---------- Kontaktdaten prüfen ----------
$name = field('name', 120);
$email = field('email', 200);
$tel = field('telefon', 40);
$einw = field('einwilligung', 5);
// Bewertungsformulare: ein Kontaktweg genügt. Alle anderen Formulare verlangen E-Mail und Telefon.
$einWeg = $typ === 'verkauf';
if (mb_strlen($name) < ($einWeg ? 2 : 3)) { back(SEITE_FEHLER); }
if ($email === '' && $tel === '') { back(SEITE_FEHLER); }
if (!($einWeg && $email === '') && !filter_var($email, FILTER_VALIDATE_EMAIL)) { back(SEITE_FEHLER); }
if (!($einWeg && $tel === '') && !telefonOk($tel)) { back(SEITE_FEHLER); }
if ($einw !== 'ja') { back(SEITE_FEHLER); }

$ref = strtoupper(substr(bin2hex(random_bytes(4)), 0, 6));
$zeitpunkt = date('d.m.Y H:i');
$freigabeBetreff = $freigabeText = ''; // nur gefüllt, wenn ein berechnetes Ergebnis freizugeben ist

if ($typ === 'verkauf') {
    $adresse = field('adresse', 200);
    if ($adresse === '' || field('flaeche', 20) === '') { back(SEITE_FEHLER); }
    $w = fn(string $k) => field($k) !== '' ? field($k) : '–';
    // Zusatzangaben nur bei vermieteten Wohnungen
    $miete = '';
    if (field('nutzung') === 'Vermietet') {
        $m = fn(string $k) => field($k, 20) !== '' ? field($k, 20) : '–';
        $miete = "\n\nVERMIETUNG\nNettokaltmiete: " . $m('kaltmiete') . " € / Monat\nHausgeld: " . $m('hausgeld') . " € / Monat"
            . "\nDavon nicht umlagefähig: " . $m('nicht_umlagefaehig') . " € / Monat\nVermietet seit: " . $m('vermietet_seit');
    }
    $betreff = "Neue Bewertungsanfrage $ref: $adresse";
    $text = "Neue Bewertungsanfrage über buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "WOHNUNG\nAdresse: $adresse\nWohnfläche: " . field('flaeche', 20) . " m²\nZimmer: " . field('zimmer', 20)
        . "\nBaujahr: " . $w('baujahr') . "\nZustand: " . $w('zustand') . (field('nutzung') !== '' ? "\nNutzung: " . field('nutzung') : '')
        . "\nVerkaufszeitpunkt: " . $w('zeitpunkt') . $miete . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: " . ($email !== '' ? $email : 'nicht angegeben, bitte anrufen') . "\nTelefon: " . ($tel !== '' ? $tel : 'nicht angegeben, bitte per E-Mail antworten') . "\n" . "Einwilligung zur Kontaktaufnahme: ja\n";
} elseif ($typ === 'rechner') {
    $adresse = field('adresse', 200);
    if (mb_strlen($adresse) < 6) { back(SEITE_FEHLER); }
    $anliegen = field('anliegen', 60) === 'Ergebnis und Beratung' ? 'Ergebnis und Beratung' : 'Ergebnis und Marktwertberechnung';
    $w = fn(string $k) => field($k) !== '' ? field($k) : '–';
    $msErgebnis = field('ms_ergebnis', 600);
    $betreff = "Neue Rechner-Anfrage $ref: $adresse ($anliegen)";
    $text = "Neue Bewertungsanfrage über den Rechner „Verkaufen oder vermieten“ auf buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "ANLIEGEN\n$anliegen\n\n"
        . "WOHNUNG\nAdresse: $adresse\nMarktwert laut Kunde: " . $w('r_wert') . " € (" . $w('wertquelle') . ")\nErzielbare Kaltmiete: " . $w('r_miete') . " € / Monat\nNicht umlagefähige Kosten: " . $w('r_kosten') . " € / Monat"
        . "\nMiete: " . $w('mietmodus') . ($msErgebnis !== '' ? "\nMietspiegel: $msErgebnis" : '')
        . "\nNutzung: " . $w('nutzung') . "\nGekauft: " . $w('r_kaufjahr') . " für " . $w('r_kaufpreis') . " €"
        . "\nRestschuld: " . $w('r_schuld') . " €, Zins " . $w('r_zins') . " %, Rate " . $w('r_rate') . " €\n\n"
        . "ERGEBNIS IM RECHNER\n" . $w('ergebnis') . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\nEinwilligung zur Kontaktaufnahme: ja\n";
    // Entwurf mit den berechneten Werten: geht nur an Matthias Buchert, er gibt ihn frei und sendet ihn selbst
    $freigabeBetreff = 'Ihr Ergebnis: Verkaufen oder vermieten';
    $freigabeText = "Guten Tag $name,\n\nvielen Dank für Ihre Anfrage zur Wohnung $adresse. Ich habe Ihr Ergebnis aus dem Rechner geprüft.\n\n"
        . "IHR ERGEBNIS: VERKAUFEN ODER VERMIETEN\n" . $w('ergebnis') . "\n"
        . ($msErgebnis !== '' ? "\nZULÄSSIGE MIETE NACH MIETSPIEGEL 2026\n$msErgebnis\n" : '')
        . "\nIhre Angaben: Marktwert " . $w('r_wert') . " € (" . $w('wertquelle') . "), Kaltmiete " . $w('r_miete') . " € / Monat, nicht umlagefähige Kosten " . $w('r_kosten') . " € / Monat, gekauft " . $w('r_kaufjahr') . " für " . $w('r_kaufpreis') . " €.\n"
        . "\nAlle Angaben dienen nur der Orientierung und sind ohne Gewähr. Vereinfachte Modellrechnung, keine Steuer-, Rechts- oder Anlageberatung.\n\n"
        . ($anliegen === 'Ergebnis und Beratung'
            ? "Ich melde mich persönlich bei Ihnen, um das Ergebnis mit Ihnen durchzugehen.\n\n"
            : "Ihr Ergebnis beruht auf Ihrem geschätzten Marktwert. Den aktuellen Marktwert Ihrer Wohnung berechne ich Ihnen gesondert und melde mich dazu persönlich bei Ihnen.\n\n");
    if ($en) {
        // Entwurf auf Englisch. Die Rechnertexte liefert rechner.js zusätzlich auf Englisch mit.
        $quelleWert = ['Grob geschätzt' => 'rough estimate', 'Aus einer Bewertung' => 'from a valuation'][field('wertquelle')] ?? '–';
        $z = fn(string $k) => field($k) !== '' ? '€' . zahlEn(field($k)) : '–';
        $msEn = field('ms_ergebnis_en', 600);
        $freigabeBetreff = 'Your result: sell or rent out';
        $freigabeText = "Dear $name,\n\nThank you for your enquiry about the apartment at $adresse. I have checked your result from the calculator.\n\n"
            . "YOUR RESULT: SELL OR RENT OUT\n" . $w('ergebnis_en') . "\n"
            . ($msEn !== '' ? "\nPERMITTED RENT ACCORDING TO THE 2026 RENT INDEX (MIETSPIEGEL)\n$msEn\n" : '')
            . "\nYour details: market value " . $z('r_wert') . " ($quelleWert), rent excl. utilities " . $z('r_miete') . " per month, costs not chargeable to the tenant " . $z('r_kosten') . " per month, purchased in " . $w('r_kaufjahr') . " for " . $z('r_kaufpreis') . ".\n"
            . "\nAll information is for guidance only and provided without guarantee. Simplified model calculation, not tax, legal or investment advice.\n\n"
            . ($anliegen === 'Ergebnis und Beratung'
                ? "I will contact you personally to go through the result with you.\n\n"
                : "Your result is based on your estimated market value. I will calculate the current market value of your apartment separately and contact you about it personally.\n\n");
    }
    $typ = 'verkauf'; // Danke-Seite und Conversion wie bei der Bewertungsanfrage
} elseif ($typ === 'kontakt') {
    $thema = field('thema', 80) ?: 'Allgemeine Anfrage';
    $nachricht = field('nachricht', 2000);
    $betreff = "Neue Kontaktanfrage $ref: $thema";
    $text = "Neue Kontaktanfrage über buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "THEMA\n$thema\n\nNACHRICHT\n" . ($nachricht !== '' ? $nachricht : '(keine Nachricht)') . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\nEinwilligung zur Kontaktaufnahme: ja\n";
} else {
    $bezirke = field('bezirke', 200);
    if (field('budget', 30) === '' || $bezirke === '') { back(SEITE_FEHLER); }
    $betreff = "Neues Suchprofil $ref: $bezirke";
    $text = "Neues Suchprofil über buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "SUCHE\nBezirke: $bezirke\nZimmer ab: " . field('zimmer', 20) . "\nWohnfläche ab: " . field('flaeche', 20) . " m²\nWünsche: " . field('wuensche')
        . "\nKaufpreis bis: " . field('budget', 30) . " €\nFinanzierung: " . (field('finanzierung') !== '' ? field('finanzierung') : '–') . "\nUmzug: " . field('umzug') . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\nEinwilligung zur Kontaktaufnahme: ja\n";
}

$text .= $spracheText;

// Herkunft der Anfrage (Kampagnen-Kennzeichnung aus der Werbe-URL, Einstiegsseite)
$quelle = field('quelle', 300);
if ($quelle !== '') {
    $text .= "\nQUELLE\n$quelle\n";
    if (stripos($quelle, 'Google Ads') !== false) { $betreff = '[Google Ads] ' . $betreff; }
}
$gruss = "Herzliche Grüße\nMatthias Buchert\nBuchert Immobilien – Der Mitte-Makler\nGranseer Straße 8, 10435 Berlin\nTelefon 0151 44241999\nhttps://buchert-immobilien.de\n\n"
    . "Sie haben diese E-Mail erhalten, weil Sie auf buchert-immobilien.de eine Anfrage gestellt haben. Ihre Einwilligung können Sie jederzeit per Antwort auf diese E-Mail widerrufen.";
if ($en) { $gruss = MAIL_GRUSS_EN . MAIL_HINWEIS_EN; }

// Berechnete Ergebnisse: Entwurf zur Freigabe oben in die E-Mail an Matthias Buchert setzen
$vorweg = $textVorweg = '';
$titel = preg_replace('/^(Neue[s]? \S+) [0-9A-F]{6}:/u', '$1:', preg_replace('/^\[Google Ads\] /', '', $betreff));
if ($freigabeText !== '') {
    $betreff = '[Freigabe nötig] ' . $betreff;
    $titel = 'Bitte Ergebnis freigeben';
    $freigabeText .= $gruss;
    $vorweg = freigabeBlock($email, $freigabeBetreff, $freigabeText);
    $textVorweg = "BITTE FREIGEBEN\nDer Kunde hat bisher nur eine Eingangsbestätigung ohne Zahlen erhalten. Zum Freigeben den folgenden Text prüfen und an $email senden.\n\n"
        . "Betreff: $freigabeBetreff\n\n$freigabeText\n\n----------------------------------------\n\n";
}
if (!sendeIntern($betreff, $titel, $text, $email, $tel, $vorweg, $textVorweg)) { back(SEITE_FEHLER); }

// Automatische E-Mail an den Kunden: nur Eingangsbestätigung, niemals berechnete Werte
$angaben = ['ref' => $ref, 'bezirke' => field('bezirke', 200), 'anliegen' => $anliegen ?? ''];
foreach (['adresse', 'flaeche', 'zimmer', 'baujahr', 'zustand', 'nutzung', 'zeitpunkt', 'budget', 'finanzierung', 'umzug', 'thema'] as $k) { $angaben[$k] = field($k, 200); }
$angaben['nur_email'] = $tel === '';
if ($email !== '') { sendeKunde($email, $name, $en ? kundenVorlageEn(field('typ', 20), $angaben) : kundenVorlage(field('typ', 20), $angaben)); }

$ziel = ['t' => $typ, 'ref' => $ref];
if (field('typ', 20) === 'rechner') { $ziel['q'] = 'rechner'; }
if ($email === '') { $ziel['k'] = 'tel'; } // keine Bestätigung per E-Mail versprechen
if ($typ === 'kauf') {
    // Suchkriterien für die passenden Angebote auf der Danke-Seite
    $ziel['bz'] = $bezirke;
    $ziel['max'] = preg_replace('/\D/', '', field('budget', 30));
    $ziel['zi'] = preg_replace('/\D/', '', field('zimmer', 20));
}
back(SEITE_DANKE . '?' . http_build_query($ziel));
