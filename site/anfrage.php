<?php
/**
 * Buchert Immobilien – Formularversand
 * Nimmt Bewertungs-, Suchprofil- und Rückrufanfragen entgegen, prüft sie und sendet sie per E-Mail.
 * Es werden keine Daten auf dem Server gespeichert.
 */
declare(strict_types=1);
date_default_timezone_set('Europe/Berlin');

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
function enc(string $s): string { return '=?UTF-8?B?' . base64_encode($s) . '?='; }
function sende(string $an, string $betreff, string $text, string $replyTo = ''): bool {
    $headers = [
        'From: ' . enc(ABSENDER_NAME) . ' <' . ABSENDER . '>',
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: 8bit',
    ];
    if ($replyTo !== '') { $headers[] = 'Reply-To: ' . $replyTo; }
    return mail($an, enc($betreff), $text, implode("\r\n", $headers), '-f' . ABSENDER);
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { back('/'); }

// Spam-Schutz: verstecktes Feld und Mindestdauer
if (field('website') !== '') { back('/danke/'); }
$ts = (int)field('ts', 20);
if ($ts > 0 && (time() * 1000 - $ts) < MIN_SEKUNDEN * 1000) { back('/danke/'); }

$typ = field('typ', 20);
if (!in_array($typ, ['verkauf', 'kauf', 'kontakt', 'rueckruf', 'rechner'], true)) { back('/fehler/'); }

// ---------- Rückruftermin ----------
if ($typ === 'rueckruf') {
    $ref = preg_replace('/[^A-Za-z0-9]/', '', field('ref', 16));
    $datum = field('datum', 10);
    $zeit = field('uhrzeit', 5);
    $tageszeit = field('tageszeit', 20);
    $d = DateTime::createFromFormat('Y-m-d', $datum);
    $morgen = (new DateTime('tomorrow'))->setTime(0, 0);
    if (!$d || $d < $morgen || $d->format('N') === '7') { back('/fehler/'); }
    if ($zeit !== '') {
        if (!preg_match('/^([01]\d|20):[0-5]\d$/', $zeit) || $zeit < '08:00' || $zeit > '20:00') { back('/fehler/'); }
        $wann = 'um ' . $zeit . ' Uhr';
    } elseif (in_array($tageszeit, ['Vormittag', 'Nachmittag'], true)) {
        $wann = $tageszeit === 'Vormittag' ? 'vormittags zwischen 8 und 12 Uhr' : 'nachmittags zwischen 12 und 20 Uhr';
    } else { back('/fehler/'); }
    $tage = ['', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];
    $datumText = $tage[(int)$d->format('N')] . ', ' . $d->format('d.m.Y');
    $text = "Rückrufwunsch zur Anfrage $ref\n\nTermin: $datumText, $wann\n";
    sende(EMPFAENGER, "Rückrufwunsch $ref: $datumText, $wann", $text);
    back('/danke/rueckruf/');
}

// ---------- Kontaktdaten prüfen ----------
$name = field('name', 120);
$email = field('email', 200);
$tel = field('telefon', 40);
$einw = field('einwilligung', 5);
if (mb_strlen($name) < 3) { back('/fehler/'); }
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) { back('/fehler/'); }
if (strlen(preg_replace('/\D/', '', $tel)) < 6 || preg_match('/[^0-9+ ()\/\-]/', $tel)) { back('/fehler/'); }
if ($einw !== 'ja') { back('/fehler/'); }

$ref = strtoupper(substr(bin2hex(random_bytes(4)), 0, 6));
$zeitpunkt = date('d.m.Y H:i');

if ($typ === 'verkauf') {
    $adresse = field('adresse', 200);
    if ($adresse === '' || field('flaeche', 20) === '') { back('/fehler/'); }
    $kg = field('kontakt_gleich', 5);
    $kontaktAdr = '';
    if ($kg === 'nein') {
        $kontaktAdr = field('kontaktadresse', 200);
        if (mb_strlen($kontaktAdr) < 6) { back('/fehler/'); }
    } elseif ($kg === 'ja') {
        $kontaktAdr = $adresse . ' (gleich Wohnungsadresse)';
    }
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
        . "WOHNUNG\nAdresse: $adresse\nEtage: " . $w('etage') . "\nWohnfläche: " . field('flaeche', 20) . " m²\nZimmer: " . field('zimmer', 20)
        . "\nBaujahr: " . $w('baujahr') . "\nZustand: " . $w('zustand') . "\nNutzung: " . $w('nutzung')
        . "\nEnergieeffizienzklasse: " . $w('energie')
        . "\nBesonderheiten: " . $w('besonderheiten') . "\nVerkaufszeitpunkt: " . $w('zeitpunkt') . $miete . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\n" . ($kontaktAdr !== '' ? "Kontaktadresse: $kontaktAdr\n" : '') . "Einwilligung zur Kontaktaufnahme: ja\n";
    $kundeBetreff = 'Ihre Bewertungsanfrage bei Buchert Immobilien';
    $kundeText = "Guten Tag $name,\n\nvielen Dank für Ihre Bewertungsanfrage für die Wohnung $adresse. Ich melde mich persönlich bei Ihnen, um offene Details zu klären. Ihre Bewertung erhalten Sie innerhalb von 24 Stunden.\n\n";
} elseif ($typ === 'rechner') {
    $adresse = field('adresse', 200);
    if (mb_strlen($adresse) < 6) { back('/fehler/'); }
    $anliegen = field('anliegen', 60) === 'Ergebnis und Beratung' ? 'Ergebnis und Beratung' : 'Ergebnis und Marktwertberechnung';
    $kontaktAdr = $adresse . ' (gleich Wohnungsadresse)';
    if (field('kontakt_gleich', 5) === 'nein') {
        $kontaktAdr = field('kontaktadresse', 200);
        if (mb_strlen($kontaktAdr) < 6) { back('/fehler/'); }
    }
    $w = fn(string $k) => field($k) !== '' ? field($k) : '–';
    $betreff = "Neue Rechner-Anfrage $ref: $adresse ($anliegen)";
    $text = "Neue Bewertungsanfrage über den Rechner „Verkaufen oder vermieten“ auf buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "ANLIEGEN\n$anliegen\n\n"
        . "WOHNUNG\nAdresse: $adresse\nMarktwert laut Kunde: " . $w('r_wert') . " € (" . $w('wertquelle') . ")\nErzielbare Kaltmiete: " . $w('r_miete') . " € / Monat\nNicht umlagefähige Kosten: " . $w('r_kosten') . " € / Monat"
        . "\nMiete: " . $w('mietmodus') . ($w('ms_ergebnis') !== '–' ? "\nMietspiegel: " . $w('ms_ergebnis') : '')
        . "\nNutzung: " . $w('nutzung') . "\nGekauft: " . $w('r_kaufjahr') . " für " . $w('r_kaufpreis') . " €"
        . "\nRestschuld: " . $w('r_schuld') . " €, Zins " . $w('r_zins') . " %, Rate " . $w('r_rate') . " €\n\n"
        . "ERGEBNIS IM RECHNER\n" . $w('ergebnis') . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\nKontaktadresse: $kontaktAdr\nEinwilligung zur Kontaktaufnahme: ja\n";
    $kundeBetreff = 'Ihre Bewertungsanfrage bei Buchert Immobilien';
    $ergebnisKunde = "IHR ERGEBNIS: VERKAUFEN ODER VERMIETEN\n" . $w('ergebnis') . "\n"
        . ($w('ms_ergebnis') !== '–' ? "\nZULÄSSIGE MIETE NACH MIETSPIEGEL 2026\n" . $w('ms_ergebnis') . "\n" : '')
        . "\nIhre Angaben: Marktwert " . $w('r_wert') . " € (" . $w('wertquelle') . "), Kaltmiete " . $w('r_miete') . " € / Monat, nicht umlagefähige Kosten " . $w('r_kosten') . " € / Monat, gekauft " . $w('r_kaufjahr') . " für " . $w('r_kaufpreis') . " €.\n"
        . "\nAlle Angaben dienen nur der Orientierung und sind ohne Gewähr. Vereinfachte Modellrechnung, keine Steuer-, Rechts- oder Anlageberatung.\n\n";
    $kundeBetreff = 'Ihr Ergebnis: Verkaufen oder vermieten';
    if ($anliegen === 'Ergebnis und Beratung') {
        $kundeText = "Guten Tag $name,\n\nvielen Dank für Ihre Anfrage zur Wohnung $adresse. Hier ist Ihr Ergebnis aus dem Rechner.\n\n" . $ergebnisKunde . "Ich melde mich persönlich bei Ihnen, um das Ergebnis mit Ihnen durchzugehen.\n\n";
    } else {
        $kundeText = "Guten Tag $name,\n\nvielen Dank für Ihre Anfrage zur Wohnung $adresse. Hier ist Ihr Ergebnis aus dem Rechner.\n\n" . $ergebnisKunde . "Ihr Ergebnis beruht auf Ihrem geschätzten Marktwert. Den aktuellen Marktwert Ihrer Wohnung berechne ich Ihnen innerhalb von 24 Stunden und melde mich dazu persönlich bei Ihnen.\n\n";
    }
    $typ = 'verkauf'; // Danke-Seite und Conversion wie bei der Bewertungsanfrage
} elseif ($typ === 'kontakt') {
    $thema = field('thema', 80) ?: 'Allgemeine Anfrage';
    $nachricht = field('nachricht', 2000);
    $betreff = "Neue Kontaktanfrage $ref: $thema";
    $text = "Neue Kontaktanfrage über buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "THEMA\n$thema\n\nNACHRICHT\n" . ($nachricht !== '' ? $nachricht : '(keine Nachricht)') . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\nEinwilligung zur Kontaktaufnahme: ja\n";
    $kundeBetreff = 'Ihre Nachricht an Buchert Immobilien';
    $kundeText = "Guten Tag $name,\n\nvielen Dank für Ihre Nachricht zum Thema „{$thema}“. Wir melden uns persönlich bei Ihnen.\n\n";
} else {
    $bezirke = field('bezirke', 200);
    if (field('budget', 30) === '' || $bezirke === '') { back('/fehler/'); }
    $betreff = "Neues Suchprofil $ref: $bezirke";
    $text = "Neues Suchprofil über buchert-immobilien.de\nReferenz: $ref\nEingang: $zeitpunkt\n\n"
        . "SUCHE\nBezirke: $bezirke\nZimmer ab: " . field('zimmer', 20) . "\nWohnfläche ab: " . field('flaeche', 20) . " m²\nWünsche: " . field('wuensche')
        . "\nKaufpreis bis: " . field('budget', 30) . " €\nFinanzierung: " . field('finanzierung') . "\nNutzung: " . field('nutzung') . "\nUmzug: " . field('umzug') . "\n\n"
        . "KONTAKT\nName: $name\nE-Mail: $email\nTelefon: $tel\nEinwilligung zur Kontaktaufnahme: ja\n";
    $kundeBetreff = 'Ihr Suchprofil bei Buchert Immobilien';
    $kundeText = "Guten Tag $name,\n\nvielen Dank, Ihr Suchprofil ist angelegt. Passende Wohnungen senden wir Ihnen per E-Mail. Für Rückfragen melden wir uns telefonisch.\n\n";
}

// Herkunft der Anfrage (Kampagnen-Kennzeichnung aus der Werbe-URL, Einstiegsseite)
$quelle = field('quelle', 300);
if ($quelle !== '') {
    $text .= "\nQUELLE\n$quelle\n";
    if (stripos($quelle, 'Google Ads') !== false) { $betreff = '[Google Ads] ' . $betreff; }
}
if (!sende(EMPFAENGER, $betreff, $text, $email)) { back('/fehler/'); }

$kundeText .= "Herzliche Grüße\nMatthias Buchert\nBuchert Immobilien – Der Mitte-Makler\nGranseer Straße 8, 10435 Berlin\nTelefon 0151 44241999\nhttps://buchert-immobilien.de\n\n"
    . "Sie haben diese E-Mail erhalten, weil Sie auf buchert-immobilien.de eine Anfrage gestellt haben. Ihre Einwilligung können Sie jederzeit per Antwort auf diese E-Mail widerrufen.";
sende($email, $kundeBetreff, $kundeText, EMPFAENGER);

$ziel = ['t' => $typ, 'ref' => $ref];
if (field('typ', 20) === 'rechner') { $ziel['q'] = 'rechner'; }
if ($typ === 'kauf') {
    // Suchkriterien für die passenden Angebote auf der Danke-Seite
    $ziel['bz'] = $bezirke;
    $ziel['max'] = preg_replace('/\D/', '', field('budget', 30));
    $ziel['zi'] = preg_replace('/\D/', '', field('zimmer', 20));
}
back('/danke/?' . http_build_query($ziel));
