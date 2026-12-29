<?php
/**
 * Buchert Immobilien – Vorlagen für die automatischen E-Mails an Kunden
 * Wird nur von anfrage.php eingebunden, ein direkter Aufruf gibt nichts aus.
 *
 * Regeln:
 * - Nur Eingangsbestätigung. Nie berechnete Werte, auch keine Zahlen aus dem Rechner.
 * - Keine Werbung in der Bestätigung (Bewertungen, Angebote, Newsletter).
 * - Freitexte des Kunden werden nicht zurückgeschickt, damit das Formular nicht für Spam an Dritte taugt.
 *
 * Aufbau einer Vorlage:
 * betreff, vorschau (Textzeile im Posteingang), kopf (kleine Zeile), titel, absaetze[], termin (nur Rückruf),
 * schritte[], angaben[Bezeichnung => Wert], knopf [Text, Adresse]
 */
declare(strict_types=1);

const MAIL_SEITE = 'https://buchert-immobilien.de';
const MAIL_TELEFON = '0151 44241999';
const MAIL_TELEFON_LINK = '+4915144241999';
const MAIL_PORTRAIT = __DIR__ . '/assets/img/mail/portrait.jpg';
const MAIL_KOPF = __DIR__ . '/assets/img/mail/kopf.jpg'; // Dächer in Mitte, wie im Kopf der Website
const MAIL_SCHRIFT = "font-family:Geist,'Helvetica Neue',Helvetica,Arial,sans-serif;";
const MAIL_TABELLE = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"';

/** Kundeneingabe für die Bestätigung: leer, wenn sie wie ein Link aussieht */
function mailWert(string $s): string {
    return preg_match('~://|www\.|@|\.[a-z]{2,}/~i', $s) ? '' : $s;
}

/** Inhalte der Bestätigung je Formular. $art: verkauf, rechner, kauf, kontakt, rueckruf */
function kundenVorlage(string $art, array $d): array {
    $f = fn(string $k) => mailWert((string)($d[$k] ?? ''));
    $mit = fn(string $wert, string $einheit) => $wert === '' ? '' : (str_contains($wert, $einheit) ? $wert : "$wert $einheit");
    $ref = (string)($d['ref'] ?? '');
    $rueckruf = ['Rückruftermin wählen', MAIL_SEITE . '/danke/?ref=' . rawurlencode($ref)];
    $adresse = $f('adresse');

    switch ($art) {
        case 'verkauf':
            $vermietet = $f('nutzung') === 'Vermietet';
            return [
                'betreff' => 'Ihre Bewertungsanfrage bei Buchert Immobilien',
                'vorschau' => 'Ihre Bewertung erhalten Sie innerhalb von 24 Stunden.',
                'kopf' => 'Bewertungsanfrage eingegangen',
                'titel' => 'Danke. Ich bewerte Ihre Wohnung persönlich.',
                'absaetze' => ['vielen Dank für Ihr Vertrauen. Ihre Bewertungsanfrage ist bei mir eingegangen. Ihre Bewertung erhalten Sie innerhalb von 24 Stunden.'],
                'schritte' => [
                    'Ich prüfe Ihre Angaben und vergleiche sie mit den tatsächlichen Verkaufspreisen in Ihrer Lage.',
                    ($vermietet
                        ? 'Offene Details, zum Beispiel zum Mietvertrag, kläre ich vorab '
                        : 'Offene Details, die sich online nicht erfassen lassen, kläre ich vorab ')
                        . (!empty($d['nur_email']) ? 'per E-Mail mit Ihnen.' : 'telefonisch mit Ihnen.'),
                    'Sie erhalten Ihre schriftliche Bewertung per E-Mail.',
                ],
                'angaben' => [
                    'Adresse' => $adresse,
                    'Wohnfläche' => $mit($f('flaeche'), 'm²'),
                    'Zimmer' => trim(str_ireplace('zimmer', '', $f('zimmer'))),
                    'Baujahr' => $f('baujahr'),
                    'Zustand' => $f('zustand'),
                    'Nutzung' => $f('nutzung'),
                    'Verkauf geplant' => $f('zeitpunkt'),
                    'Referenz' => $ref,
                ],
                'knopf' => $rueckruf,
            ];
        case 'rechner':
            // Bewusst ohne Marktwert, Miete und Ergebnis: Zahlen gibt Matthias Buchert erst frei
            return [
                'betreff' => 'Ihre Anfrage: Verkaufen oder vermieten',
                'vorschau' => 'Ich prüfe Ihr Ergebnis persönlich und sende es Ihnen innerhalb von 24 Stunden.',
                'kopf' => 'Anfrage eingegangen',
                'titel' => 'Danke. Ich prüfe Ihr Ergebnis persönlich.',
                'absaetze' => ['verkaufen oder vermieten ist eine wichtige Entscheidung. Deshalb sehe ich mir Ihre Angaben selbst an, bevor Sie Ihr Ergebnis bekommen. Sie erhalten es innerhalb von 24 Stunden per E-Mail.'],
                'schritte' => [
                    'Ich prüfe Ihre Angaben und die Berechnung.',
                    'Ich sende Ihnen Ihr geprüftes Ergebnis per E-Mail.',
                    ($d['anliegen'] ?? '') === 'Ergebnis und Beratung'
                        ? 'Ich melde mich bei Ihnen, um das Ergebnis mit Ihnen durchzugehen.'
                        : 'Ich berechne den aktuellen Marktwert Ihrer Wohnung und melde mich dazu bei Ihnen.',
                ],
                'angaben' => ['Adresse' => $adresse, 'Nutzung' => $f('nutzung'), 'Referenz' => $ref],
                'knopf' => $rueckruf,
            ];
        case 'kauf':
            return [
                'betreff' => 'Ihr Suchprofil bei Buchert Immobilien',
                'vorschau' => 'Passende Wohnungen sende ich Ihnen per E-Mail.',
                'kopf' => 'Suchprofil angelegt',
                'titel' => 'Danke. Ich halte für Sie die Augen offen.',
                'absaetze' => ['Ihr Suchprofil ist angelegt. Sobald eine Wohnung dazu passt, erhalten Sie sie von mir per E-Mail.'],
                'schritte' => [
                    'Ich gleiche Ihr Suchprofil mit meinen Angeboten ab.',
                    'Rückfragen zu Ihren Wünschen kläre ich telefonisch mit Ihnen.',
                    'Passende Wohnungen sende ich Ihnen per E-Mail.',
                ],
                'angaben' => [
                    'Bezirke' => $f('bezirke'),
                    'Zimmer ab' => $f('zimmer'),
                    'Wohnfläche ab' => $mit($f('flaeche'), 'm²'),
                    'Kaufpreis bis' => $mit($f('budget'), '€'),
                    'Finanzierung' => $f('finanzierung'),
                    'Einzug' => $f('umzug'),
                    'Referenz' => $ref,
                ],
                'knopf' => $rueckruf,
            ];
        case 'rueckruf':
            return [
                'betreff' => 'Ihr Rückruftermin am ' . $d['datum'],
                'vorschau' => 'Ich rufe Sie an: ' . $d['datum'] . ', ' . $d['wann'] . '.',
                'kopf' => 'Rückruftermin eingetragen',
                'titel' => 'Ich rufe Sie an.',
                'absaetze' => ['vielen Dank, Ihr Wunschtermin für den Rückruf ist eingetragen:'],
                'termin' => [$d['datum'], $d['wann']],
                'nachsatz' => 'Passt der Termin doch nicht? Antworten Sie einfach auf diese E-Mail oder rufen Sie mich an.',
                'schritte' => [],
                'angaben' => ['Referenz' => $ref],
                'knopf' => ['Jetzt anrufen', 'tel:' . MAIL_TELEFON_LINK],
            ];
        default:
            $thema = $f('thema');
            if ($thema === 'Allgemeine Anfrage') { $thema = ''; }
            return [
                'betreff' => 'Ihre Nachricht an Buchert Immobilien',
                'vorschau' => 'Ich melde mich persönlich bei Ihnen.',
                'kopf' => 'Nachricht eingegangen',
                'titel' => 'Danke für Ihre Nachricht.',
                'absaetze' => ['Ihre Nachricht' . ($thema !== '' ? " zum Thema „{$thema}“" : '') . ' ist bei mir angekommen. Ich lese sie persönlich und melde mich per E-Mail oder Telefon bei Ihnen.'],
                'schritte' => [],
                'angaben' => ['Thema' => $thema, 'Referenz' => $ref],
                'knopf' => $rueckruf,
            ];
    }
}

const MAIL_HINWEIS = 'Sie haben diese E-Mail erhalten, weil Sie auf buchert-immobilien.de eine Anfrage gestellt haben. Ihre Einwilligung können Sie jederzeit per Antwort auf diese E-Mail widerrufen.';
const MAIL_TELEFON_EN = '+49 151 44241999';
const MAIL_HINWEIS_EN = 'You have received this email because you submitted an enquiry on buchert-immobilien.de. You can withdraw your consent at any time by replying to this email.';
const MAIL_GRUSS_EN = "Kind regards,\nMatthias Buchert\nBuchert Immobilien – The Mitte Agent\nGranseer Straße 8, 10435 Berlin\nPhone " . MAIL_TELEFON_EN . "\n" . MAIL_SEITE . "/en/\n\n";

/** Feste Texte der E-Mail: [deutsch, englisch] */
const MAIL_TEXTE = [
    'weiter' => ['So geht es weiter', 'What happens next'],
    'angaben' => ['Ihre Angaben', 'Your details'],
    'korrektur' => ['Stimmt etwas nicht? Antworten Sie einfach auf diese E-Mail.', 'Something not right? Simply reply to this email.'],
    'anruf' => ['Oder rufen Sie mich direkt an:', 'Or call me directly:'],
    'telefon' => [MAIL_TELEFON, MAIL_TELEFON_EN],
    'gruss' => ['Herzliche Grüße', 'Kind regards'],
    'rolle' => ['Ihr Makler in Berlin-Mitte', 'Your agent in Berlin-Mitte'],
    'marke' => ['Der Mitte-Makler', 'The Mitte Agent'],
    'impressum' => ['Impressum', 'Legal notice'],
    'datenschutz' => ['Datenschutz', 'Privacy'],
    'bild' => ['Dächer in Berlin-Mitte', 'Rooftops in Berlin-Mitte'],
    'hinweis' => [MAIL_HINWEIS, MAIL_HINWEIS_EN],
    'start_ziel' => ['', '/en/'],
    'impressum_ziel' => ['/impressum/', '/en/legal-notice/'],
    'datenschutz_ziel' => ['/datenschutz/', '/en/privacy/'],
];

/** Auswahlwerte der Formulare auf Englisch (gesendet werden immer die deutschen Werte) */
const WERTE_EN = [
    'Altbau bis 1918' => 'period building, up to 1918', '1919 bis 1949' => '1919 to 1949', '1950 bis 1989' => '1950 to 1989', '1990 bis 2009' => '1990 to 2009',
    'Ab 2010' => '2010 or later', 'Weiß ich nicht' => 'not known',
    'Neuwertig oder frisch saniert' => 'as new or recently renovated', 'Gepflegt' => 'well maintained', 'Renovierungsbedürftig' => 'in need of renovation',
    'Vermietet' => 'rented', 'Selbst bewohnt' => 'owner-occupied', 'Leerstehend' => 'vacant',
    'In den nächsten 3 Monaten' => 'within the next 3 months', 'Innerhalb eines Jahres' => 'within a year', 'Zunächst nur den Wert erfahren' => 'just want to know the value for now',
    '1 Zimmer' => '1', '2 Zimmer' => '2', '3 Zimmer' => '3', '4 Zimmer oder mehr' => '4 or more', '4 und mehr' => '4 or more',
    'Finanzierungsbestätigung liegt vor' => 'financing confirmation available', 'Finanzierung in Klärung' => 'financing being arranged',
    'Kauf ohne Finanzierung' => 'purchase without financing', 'Bitte um Beratung' => 'advice requested',
    'So schnell wie möglich' => 'as soon as possible', 'In 3 bis 6 Monaten' => 'in 3 to 6 months', 'In 6 bis 12 Monaten' => 'in 6 to 12 months',
    'In mehr als 12 Monaten' => 'in more than 12 months', 'Kein Einzug geplant (Kapitalanlage)' => 'not planning to move in (investment)',
    'Finanzierung' => 'Financing',
];

/** Deutsche Zahl in englischer Schreibweise: 450.000 → 450,000 und 72,5 → 72.5. Anderes bleibt unverändert. */
function zahlEn(string $s): string {
    return preg_match('/^(\d{1,3}(\.\d{3})+(,\d+)?|\d+,\d+)$/', $s) ? strtr($s, '.,', ',.') : $s;
}

/** Englische Fassung von kundenVorlage(). Gleiche Regeln: nur Eingangsbestätigung, nie berechnete Werte. */
function kundenVorlageEn(string $art, array $d): array {
    $f = function (string $k) use ($d): string {
        $w = mailWert((string)($d[$k] ?? ''));
        return WERTE_EN[$w] ?? zahlEn($w);
    };
    $ref = (string)($d['ref'] ?? '');
    $rueckruf = ['Choose a time for a call back', MAIL_SEITE . '/en/thank-you/?ref=' . rawurlencode($ref)];
    $flaeche = $f('flaeche');
    if ($flaeche !== '' && !str_contains($flaeche, 'm²')) { $flaeche .= ' m²'; }
    $budget = trim(str_replace('€', '', $f('budget')));

    switch ($art) {
        case 'verkauf':
            return ['sprache' => 'en',
                'betreff' => 'Your valuation request to Buchert Immobilien',
                'vorschau' => 'You will receive your valuation within 24 hours.',
                'kopf' => 'Valuation request received',
                'titel' => 'Thank you. I will value your apartment personally.',
                'absaetze' => ['Thank you for your trust. I have received your valuation request. You will receive your valuation within 24 hours.'],
                'schritte' => [
                    'I check your details and compare them with actual sale prices in your area.',
                    !empty($d['nur_email'])
                        ? 'I email you beforehand to clarify any open details that cannot be captured online.'
                        : ($f('nutzung') === 'rented'
                        ? 'I call you beforehand to clarify any open details, for example about the tenancy agreement.'
                        : 'I call you beforehand to clarify any open details that cannot be captured online.'),
                    'You receive your written valuation by email.',
                ],
                'angaben' => [
                    'Address' => $f('adresse'), 'Living area' => $flaeche, 'Rooms' => $f('zimmer'), 'Year built' => $f('baujahr'), 'Condition' => $f('zustand'),
                    'Use' => $f('nutzung'), 'Planned sale' => $f('zeitpunkt'), 'Reference' => $ref,
                ],
                'knopf' => $rueckruf,
            ];
        case 'rechner':
            return ['sprache' => 'en',
                'betreff' => 'Your enquiry: sell or rent out',
                'vorschau' => 'I check your result personally and send it to you within 24 hours.',
                'kopf' => 'Enquiry received',
                'titel' => 'Thank you. I will check your result personally.',
                'absaetze' => ['Whether to sell or rent out is an important decision. That is why I look at your details myself before you receive your result. You will receive it by email within 24 hours.'],
                'schritte' => [
                    'I check your details and the calculation.',
                    'I send you your checked result by email.',
                    ($d['anliegen'] ?? '') === 'Ergebnis und Beratung'
                        ? 'I contact you to go through the result with you.'
                        : 'I calculate the current market value of your apartment and contact you about it.',
                ],
                'angaben' => ['Address' => $f('adresse'), 'Use' => $f('nutzung'), 'Reference' => $ref],
                'knopf' => $rueckruf,
            ];
        case 'kauf':
            return ['sprache' => 'en',
                'betreff' => 'Your search profile with Buchert Immobilien',
                'vorschau' => 'I will send you matching apartments by email.',
                'kopf' => 'Search profile created',
                'titel' => 'Thank you. I will keep my eyes open for you.',
                'absaetze' => ['Your search profile has been created. As soon as an apartment matches it, you will receive it from me by email.'],
                'schritte' => [
                    'I compare your search profile with my offers.',
                    'I call you to clarify any questions about your wishes.',
                    'I send you matching apartments by email.',
                ],
                'angaben' => [
                    'Districts' => $f('bezirke'), 'Rooms from' => $f('zimmer'), 'Living area from' => $flaeche, 'Purchase price up to' => $budget === '' ? '' : "€$budget",
                    'Financing' => $f('finanzierung'), 'Moving in' => $f('umzug'), 'Reference' => $ref,
                ],
                'knopf' => $rueckruf,
            ];
        case 'rueckruf':
            return ['sprache' => 'en',
                'betreff' => 'Your call back on ' . $d['datum'],
                'vorschau' => 'I will call you: ' . $d['datum'] . ', ' . $d['wann'] . '.',
                'kopf' => 'Call back scheduled',
                'titel' => 'I will call you.',
                'absaetze' => ['Thank you, your preferred time for the call back has been scheduled:'],
                'termin' => [$d['datum'], $d['wann'] . ' (Berlin time)'],
                'nachsatz' => 'Does the time not suit you after all? Simply reply to this email or give me a call.',
                'schritte' => [],
                'angaben' => ['Reference' => $ref],
                'knopf' => ['Call now', 'tel:' . MAIL_TELEFON_LINK],
            ];
        default:
            $thema = $f('thema');
            if ($thema === 'Allgemeine Anfrage') { $thema = ''; }
            return ['sprache' => 'en',
                'betreff' => 'Your message to Buchert Immobilien',
                'vorschau' => 'I will get back to you personally.',
                'kopf' => 'Message received',
                'titel' => 'Thank you for your message.',
                'absaetze' => ['I have received your message' . ($thema !== '' ? " about “{$thema}”" : '') . '. I will read it personally and get back to you by email or phone.'],
                'schritte' => [],
                'angaben' => ['Subject' => $thema, 'Reference' => $ref],
                'knopf' => $rueckruf,
            ];
    }
}

function mailAnrede(string $name, bool $en = false): string {
    $name = mailWert($name);
    if ($en) { return $name === '' ? 'Hello,' : "Dear $name,"; }
    return $name === '' ? 'Guten Tag,' : "Guten Tag $name,";
}

/** Reine Textfassung für Programme ohne HTML-Anzeige */
function kundenText(array $v, string $name): string {
    $en = ($v['sprache'] ?? 'de') === 'en';
    $T = fn(string $k) => MAIL_TEXTE[$k][(int)$en];
    $t = mailAnrede($name, $en) . "\n\n" . implode("\n\n", $v['absaetze']) . "\n\n";
    if (!empty($v['termin'])) { $t .= $v['termin'][0] . "\n" . $v['termin'][1] . "\n\n"; }
    if (!empty($v['nachsatz'])) { $t .= $v['nachsatz'] . "\n\n"; }
    if ($v['schritte']) {
        $t .= mb_strtoupper($T('weiter')) . "\n";
        foreach ($v['schritte'] as $i => $s) { $t .= ($i + 1) . ". $s\n"; }
        $t .= "\n";
    }
    $angaben = array_filter($v['angaben'], fn($w) => $w !== '');
    if ($angaben) {
        $t .= mb_strtoupper($T('angaben')) . "\n";
        foreach ($angaben as $k => $w) { $t .= "$k: $w\n"; }
        $t .= "\n";
    }
    if (!str_starts_with($v['knopf'][1], 'tel:')) { $t .= $v['knopf'][0] . ":\n" . $v['knopf'][1] . "\n\n"; }
    if ($en) { return $t . MAIL_GRUSS_EN . MAIL_HINWEIS_EN; }
    return $t . "Herzliche Grüße\nMatthias Buchert\nBuchert Immobilien – Der Mitte-Makler\nGranseer Straße 8, 10435 Berlin\nTelefon " . MAIL_TELEFON . "\n" . MAIL_SEITE . "\n\n" . MAIL_HINWEIS;
}

// ---------- Bausteine der gestalteten E-Mails ----------
function mailH(string $s): string { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }

/** Abstand als eigene Zeile, weil Outlook Außenabstände an Tabellen nicht beachtet */
function mailAbstand(int $px): string { return "<div style=\"height:{$px}px;line-height:{$px}px;font-size:1px\">&nbsp;</div>"; }

function mailZwischentitel(string $s): string {
    return '<h2 style="margin:0 0 14px;' . MAIL_SCHRIFT . 'font-size:22px;line-height:1.3;font-weight:500;letter-spacing:-0.2px;color:#000000">' . mailH($s) . '</h2>';
}

/** Schwarzer (oder oranger) Knopf wie auf der Website */
function mailKnopf(string $text, string $ziel, bool $orange = false): string {
    [$grund, $farbe] = $orange ? ['#FF7A2F', '#000000'] : ['#000000', '#FFFFFF'];
    return '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="' . $grund . "\" style=\"mso-padding-alt:16px 28px;background:$grund;border-radius:999px\">"
        . '<a href="' . mailH($ziel) . '" style="display:inline-block;padding:16px 28px;' . MAIL_SCHRIFT . "font-size:14px;line-height:1.3;font-weight:600;letter-spacing:1.2px;text-transform:uppercase;color:$farbe;text-decoration:none;border-radius:999px\">" . mailH($text) . ' &gt;&gt;</a></td></tr></table>';
}

/** Graue Karte mit Bezeichnung und Wert */
function mailAngaben(string $titel, array $angaben): string {
    $zeilen = '';
    foreach ($angaben as $k => $w) {
        $linie = $zeilen !== '' ? 'border-top:1px solid #D5D2CB;' : '';
        $zeilen .= "<tr><td width=\"38%\" valign=\"top\" style=\"{$linie}padding:10px 12px 10px 0;" . MAIL_SCHRIFT . 'font-size:15px;line-height:1.45;color:#595959">' . mailH((string)$k)
            . "</td><td valign=\"top\" style=\"{$linie}padding:10px 0;" . MAIL_SCHRIFT . 'font-size:15px;line-height:1.45;font-weight:600;color:#000000;word-break:break-word">' . mailH((string)$w) . '</td></tr>';
    }
    return MAIL_TABELLE . '><tr><td bgcolor="#ECEAE5" style="background:#ECEAE5;border-radius:20px;padding:22px 24px 14px">' . mailZwischentitel($titel) . MAIL_TABELLE . ">$zeilen</table></td></tr></table>";
}

/** Gemeinsamer Rahmen im Stil der Website: Schriftzug, Foto der Dächer von Mitte, schwarze Fläche mit Titel, weiße Karte */
function mailRahmen(string $betreff, string $vorschau, string $kopf, string $titel, string $inhalt, bool $en, bool $kunde): string {
    $T = fn(string $k) => MAIL_TEXTE[$k][(int)$en];
    $schrift = MAIL_SCHRIFT;
    $tab = MAIL_TABELLE;
    $link = fn(string $ziel, string $text) => '<a href="' . MAIL_SEITE . $ziel . '" style="color:#595959;text-decoration:underline">' . $text . '</a>';
    return '<!doctype html><html lang="' . ($en ? 'en' : 'de') . '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"><meta name="format-detection" content="telephone=no"><title>' . mailH($betreff) . '</title>'
        . '<!--[if mso]><style>table,td,p,h1,h2,div,a,span{font-family:Arial,sans-serif!important}</style><![endif]--><style>@media (max-width:520px){.bi-rand{padding:0 0 32px!important}.bi-karte{padding:30px 22px 34px!important}.bi-kopf{padding:30px 22px 32px!important}.bi-titel{font-size:30px!important}.bi-marke{padding:20px 22px 18px!important}.bi-fuss{padding:24px 22px 0!important}}</style></head>'
        . '<body style="margin:0;padding:0;background:#ECEAE5;-webkit-text-size-adjust:100%">'
        . '<div style="display:none;mso-hide:all;max-height:0;overflow:hidden;opacity:0;color:#ECEAE5;font-size:1px;line-height:1px">' . mailH($vorschau) . str_repeat('&nbsp;&zwnj;', 60) . '</div>'
        . "$tab bgcolor=\"#ECEAE5\" style=\"background:#ECEAE5\"><tr><td class=\"bi-rand\" align=\"center\" style=\"padding:32px 16px 44px\">"
        . '<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->'
        . "$tab style=\"max-width:600px;margin:0 auto\">"
        // Schriftzug
        . '<tr><td class="bi-marke" align="left" bgcolor="#FFFFFF" style="background:#FFFFFF;border-radius:28px 28px 0 0;padding:24px 40px 22px"><div style="font-size:24px;line-height:1.15"><a href="' . MAIL_SEITE . $T('start_ziel') . "\" style=\"{$schrift}font-weight:600;text-decoration:none;color:#000000\">Buchert Immobilien</a></div><div style=\"padding-top:4px;{$schrift}font-size:11px;line-height:1.3;font-weight:500;letter-spacing:2.4px;text-transform:uppercase;color:#000000\">" . $T('marke') . '</div></td></tr>'
        . ($kunde ? '<tr><td bgcolor="#000000" style="background:#000000;font-size:0;line-height:0"><img src="cid:kopf" width="600" alt="' . $T('bild') . "\" style=\"display:block;width:100%;max-width:600px;height:auto;border:0;{$schrift}font-size:13px;line-height:1.5;color:#BFBFBF\"></td></tr>" : '')
        // Titel auf Schwarz, mit Häkchen wie auf der Danke-Seite
        . '<tr><td class="bi-kopf" align="left" bgcolor="#000000" style="background:#000000;padding:36px 40px 38px">'
        . '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="32" height="32" align="center" valign="middle" bgcolor="#FF7A2F" style="width:32px;height:32px;background:#FF7A2F;border-radius:16px;font-family:Arial,sans-serif;font-size:17px;line-height:32px;font-weight:700;color:#000000">' . ($kunde ? '&#10003;&#65038;' : '!') . "</td><td style=\"padding-left:12px;{$schrift}font-size:15px;line-height:1.4;font-weight:500;color:#FFFFFF\">" . mailH($kopf) . '</td></tr></table>' . mailAbstand(18)
        . "<h1 class=\"bi-titel\" style=\"margin:0;{$schrift}font-size:38px;line-height:1.14;font-weight:300;letter-spacing:-0.8px;color:#FFFFFF\">" . mailH($titel) . '</h1></td></tr>'
        // Inhalt
        . '<tr><td class="bi-karte" align="left" bgcolor="#FFFFFF" style="background:#FFFFFF;border-radius:0 0 28px 28px;padding:38px 40px 40px">' . $inhalt . '</td></tr>'
        // Fußzeile
        . ($kunde ? "<tr><td class=\"bi-fuss\" align=\"left\" style=\"padding:26px 40px 0;{$schrift}font-size:13px;line-height:1.6;color:#595959\">Buchert Immobilien, Matthias Buchert<br>Granseer Straße 8, 10435 Berlin<br>"
            . $link($T('start_ziel'), 'buchert-immobilien.de') . ' &nbsp;·&nbsp; ' . $link($T('impressum_ziel'), $T('impressum')) . ' &nbsp;·&nbsp; ' . $link($T('datenschutz_ziel'), $T('datenschutz'))
            . '<br><br>' . mailH($T('hinweis')) . '</td></tr>' : '')
        . '</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>';
}

/**
 * E-Mail an Matthias Buchert aus dem Klartext der Anfrage: GROSSGESCHRIEBENE Zeilen werden Abschnitte,
 * „Bezeichnung: Wert“ wird eine Tabellenzeile. $vorweg steht vor den Angaben (Freigabe-Entwurf).
 */
function internHtml(string $betreff, string $text, string $email, string $tel, string $vorweg = ''): string {
    $absatz = fn(string $s) => '<p style="margin:0 0 16px;' . MAIL_SCHRIFT . 'font-size:16px;line-height:1.55;color:#000000">' . mailH($s) . '</p>';
    $zeilen = explode("\n", trim($text));
    $inhalt = $vorweg . $absatz((string)array_shift($zeilen));
    $knoepfe = '';
    if ($tel !== '') { $knoepfe .= mailKnopf('Kunden anrufen', 'tel:' . preg_replace('/[^0-9+]/', '', $tel), $vorweg === '') . mailAbstand(10); }
    if ($email !== '') { $knoepfe .= mailKnopf('Per E-Mail antworten', 'mailto:' . str_replace('%40', '@', rawurlencode($email)) . '?subject=' . rawurlencode('Ihre Anfrage bei Buchert Immobilien')) . mailAbstand(10); }
    $inhalt .= $knoepfe;
    $titel = 'Übersicht';
    $felder = [];
    $texte = '';
    $ausgeben = function () use (&$inhalt, &$titel, &$felder, &$texte, $absatz): void {
        if ($felder) { $inhalt .= mailAbstand(12) . mailAngaben($titel, $felder); }
        if ($texte !== '') { $inhalt .= mailAbstand(20) . ($felder ? '' : mailZwischentitel($titel)) . $texte; }
        $felder = [];
        $texte = '';
    };
    foreach ($zeilen as $z) {
        $z = trim($z);
        if ($z === '') { continue; }
        if (preg_match('/^[A-ZÄÖÜ][A-ZÄÖÜ \-]+$/u', $z)) {
            $ausgeben();
            $titel = $z === 'ERGEBNIS IM RECHNER' ? 'Ergebnis im Rechner' : mb_convert_case($z, MB_CASE_TITLE, 'UTF-8');
        } elseif (!in_array($titel, ['Nachricht', 'Ergebnis im Rechner', 'Quelle'], true) && preg_match('/^([^:]{2,40}): (.+)$/u', $z, $t)) {
            $felder[$t[1]] = $t[2];
        } else {
            $texte .= $absatz($z);
        }
    }
    $ausgeben();
    return mailRahmen($betreff, 'Neue Anfrage über Ihre Website', $vorweg === '' ? 'Neu über Ihre Website' : 'Freigabe nötig', $betreff, $inhalt, false, false);
}

/** Gestaltete Fassung. Tabellen und Inline-Styles, weil Outlook, GMX und WEB.DE nur das zuverlässig anzeigen. */
function kundenHtml(array $v, string $name): string {
    $h = fn(string $s) => htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
    $en = ($v['sprache'] ?? 'de') === 'en';
    $T = fn(string $k) => MAIL_TEXTE[$k][(int)$en];
    $schrift = MAIL_SCHRIFT;
    $tab = MAIL_TABELLE;
    // Fließtext: „E-Mail“ und „24 Stunden“ nicht am Zeilenende trennen
    $satz = fn(string $s) => str_replace(['E-Mail', '24 Stunden', '24 hours'], ['<span style="white-space:nowrap">E-Mail</span>', '24&nbsp;Stunden', '24&nbsp;hours'], $h($s));
    $abstand = fn(int $px) => mailAbstand($px);
    $p = fn(string $s) => "<p style=\"margin:0 0 16px;{$schrift}font-size:17px;line-height:1.55;color:#000000\">" . $satz($s) . '</p>';
    $h2 = fn(string $s) => mailZwischentitel($s);

    $inhalt = $p(mailAnrede($name, $en));
    foreach ($v['absaetze'] as $a) { $inhalt .= $p($a); }
    if (!empty($v['termin'])) {
        $inhalt .= $abstand(8) . "$tab><tr><td bgcolor=\"#FF7A2F\" style=\"background:#FF7A2F;border-radius:20px;padding:22px 24px;{$schrift}color:#000000\">"
            . '<div style="font-size:24px;line-height:1.25;font-weight:600">' . $h($v['termin'][0]) . '</div>'
            . '<div style="font-size:17px;line-height:1.5;padding-top:4px">' . $h($v['termin'][1]) . '</div></td></tr></table>' . $abstand(24);
    }
    if (!empty($v['nachsatz'])) { $inhalt .= $p($v['nachsatz']); }

    if ($v['schritte']) {
        $inhalt .= $abstand(16) . $h2($T('weiter')) . "$tab>";
        foreach ($v['schritte'] as $i => $s) {
            $inhalt .= '<tr><td width="46" valign="top" style="padding:0 0 16px">'
                . '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="32" height="32" align="center" valign="middle" bgcolor="#FF7A2F" style="width:32px;height:32px;background:#FF7A2F;border-radius:16px;' . $schrift . 'font-size:15px;line-height:32px;font-weight:600;color:#000000">' . ($i + 1) . '</td></tr></table>'
                . "</td><td valign=\"top\" style=\"padding:4px 0 16px;{$schrift}font-size:16px;line-height:1.5;color:#000000\">" . $satz($s) . '</td></tr>';
        }
        $inhalt .= '</table>';
    }

    $angaben = array_filter($v['angaben'], fn($w) => $w !== '');
    if (count($angaben) > 1) {
        $inhalt .= $abstand(12) . mailAngaben($T('angaben'), $angaben)
            . "<p style=\"margin:12px 0 0;{$schrift}font-size:14px;line-height:1.5;color:#595959\">" . $T('korrektur') . "</p>";
    }

    $telKnopf = str_starts_with($v['knopf'][1], 'tel:');
    $knopf = $abstand(28) . mailKnopf($v['knopf'][0], $v['knopf'][1]);
    if (!$telKnopf) {
        $knopf .= "<p style=\"margin:14px 0 0;{$schrift}font-size:15px;line-height:1.5;color:#595959\">" . $T('anruf') . " <a href=\"tel:" . MAIL_TELEFON_LINK . '" style="color:#000000;font-weight:600;text-decoration:none;white-space:nowrap">' . $T('telefon') . '</a></p>';
    }

    // Unterschrift
    $gruss = mailAbstand(32) . "$tab><tr><td colspan=\"2\" style=\"border-top:1px solid #D5D2CB;padding:28px 0 0;font-size:0;line-height:0\">&nbsp;</td></tr><tr>"
        . '<td width="106" valign="middle"><img src="cid:portrait" width="88" height="88" alt="Matthias Buchert" style="display:block;width:88px;height:88px;border-radius:44px;border:0"></td>'
        . "<td valign=\"middle\" style=\"{$schrift}font-size:15px;line-height:1.5;color:#595959\">" . $T('gruss') . "<br><strong style=\"font-size:18px;font-weight:600;color:#000000\">Matthias Buchert</strong><br>" . $T('rolle') . '</td></tr></table>';
    return mailRahmen($v['betreff'], $v['vorschau'], $v['kopf'], $v['titel'], $inhalt . $knopf . $gruss, $en, true);
}

/** Bestätigung an den Kunden senden */
function sendeKunde(string $an, string $name, array $vorlage): bool {
    return sende($an, $vorlage['betreff'], kundenText($vorlage, $name), EMPFAENGER, kundenHtml($vorlage, $name), ['kopf' => MAIL_KOPF, 'portrait' => MAIL_PORTRAIT]);
}
