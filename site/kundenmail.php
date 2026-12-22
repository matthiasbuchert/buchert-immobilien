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
                    $vermietet
                        ? 'Offene Details, zum Beispiel zum Mietvertrag, kläre ich vorab telefonisch mit Ihnen.'
                        : 'Offene Details, die sich online nicht erfassen lassen, kläre ich vorab telefonisch mit Ihnen.',
                    'Sie erhalten Ihre schriftliche Bewertung per E-Mail.',
                ],
                'angaben' => [
                    'Adresse' => $adresse,
                    'Wohnfläche' => $mit($f('flaeche'), 'm²'),
                    'Zimmer' => trim(str_ireplace('zimmer', '', $f('zimmer'))),
                    'Etage' => $f('etage'),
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
                    'Nutzung' => $f('nutzung'),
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

function mailAnrede(string $name): string {
    $name = mailWert($name);
    return $name === '' ? 'Guten Tag,' : "Guten Tag $name,";
}

const MAIL_HINWEIS = 'Sie haben diese E-Mail erhalten, weil Sie auf buchert-immobilien.de eine Anfrage gestellt haben. Ihre Einwilligung können Sie jederzeit per Antwort auf diese E-Mail widerrufen.';

/** Reine Textfassung für Programme ohne HTML-Anzeige */
function kundenText(array $v, string $name): string {
    $t = mailAnrede($name) . "\n\n" . implode("\n\n", $v['absaetze']) . "\n\n";
    if (!empty($v['termin'])) { $t .= $v['termin'][0] . "\n" . $v['termin'][1] . "\n\n"; }
    if (!empty($v['nachsatz'])) { $t .= $v['nachsatz'] . "\n\n"; }
    if ($v['schritte']) {
        $t .= "SO GEHT ES WEITER\n";
        foreach ($v['schritte'] as $i => $s) { $t .= ($i + 1) . ". $s\n"; }
        $t .= "\n";
    }
    $angaben = array_filter($v['angaben'], fn($w) => $w !== '');
    if ($angaben) {
        $t .= "IHRE ANGABEN\n";
        foreach ($angaben as $k => $w) { $t .= "$k: $w\n"; }
        $t .= "\n";
    }
    if (!str_starts_with($v['knopf'][1], 'tel:')) { $t .= $v['knopf'][0] . ":\n" . $v['knopf'][1] . "\n\n"; }
    return $t . "Herzliche Grüße\nMatthias Buchert\nBuchert Immobilien – Der Mitte-Makler\nGranseer Straße 8, 10435 Berlin\nTelefon " . MAIL_TELEFON . "\n" . MAIL_SEITE . "\n\n" . MAIL_HINWEIS;
}

/** Gestaltete Fassung. Tabellen und Inline-Styles, weil Outlook, GMX und WEB.DE nur das zuverlässig anzeigen. */
function kundenHtml(array $v, string $name): string {
    $h = fn(string $s) => htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
    $schrift = "font-family:Geist,'Helvetica Neue',Helvetica,Arial,sans-serif;";
    $tab = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"';
    // Fließtext: „E-Mail“ und „24 Stunden“ nicht am Zeilenende trennen
    $satz = fn(string $s) => str_replace(['E-Mail', '24 Stunden'], ['<span style="white-space:nowrap">E-Mail</span>', '24&nbsp;Stunden'], $h($s));
    // Abstände als eigene Zeile, weil Outlook Außenabstände an Tabellen nicht beachtet
    $abstand = fn(int $px) => "<div style=\"height:{$px}px;line-height:{$px}px;font-size:1px\">&nbsp;</div>";
    $p = fn(string $s) => "<p style=\"margin:0 0 16px;{$schrift}font-size:17px;line-height:1.55;color:#000000\">" . $satz($s) . '</p>';
    $h2 = fn(string $s) => "<h2 style=\"margin:0 0 16px;{$schrift}font-size:20px;line-height:1.3;font-weight:600;color:#000000\">" . $h($s) . '</h2>';

    $inhalt = $p(mailAnrede($name));
    foreach ($v['absaetze'] as $a) { $inhalt .= $p($a); }
    if (!empty($v['termin'])) {
        $inhalt .= $abstand(8) . "$tab><tr><td bgcolor=\"#FF7A2F\" style=\"background:#FF7A2F;border-radius:20px;padding:22px 24px;{$schrift}color:#000000\">"
            . '<div style="font-size:24px;line-height:1.25;font-weight:600">' . $h($v['termin'][0]) . '</div>'
            . '<div style="font-size:17px;line-height:1.5;padding-top:4px">' . $h($v['termin'][1]) . '</div></td></tr></table>' . $abstand(24);
    }
    if (!empty($v['nachsatz'])) { $inhalt .= $p($v['nachsatz']); }

    if ($v['schritte']) {
        $inhalt .= $abstand(16) . $h2('So geht es weiter') . "$tab>";
        foreach ($v['schritte'] as $i => $s) {
            $inhalt .= '<tr><td width="46" valign="top" style="padding:0 0 16px">'
                . '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="32" height="32" align="center" valign="middle" bgcolor="#FF7A2F" style="width:32px;height:32px;background:#FF7A2F;border-radius:16px;' . $schrift . 'font-size:15px;line-height:32px;font-weight:600;color:#000000">' . ($i + 1) . '</td></tr></table>'
                . "</td><td valign=\"top\" style=\"padding:4px 0 16px;{$schrift}font-size:16px;line-height:1.5;color:#000000\">" . $satz($s) . '</td></tr>';
        }
        $inhalt .= '</table>';
    }

    $angaben = array_filter($v['angaben'], fn($w) => $w !== '');
    if (count($angaben) > 1) {
        $zeilen = '';
        $n = 0;
        foreach ($angaben as $k => $w) {
            $linie = $n++ ? 'border-top:1px solid #D5D2CB;' : '';
            $zeilen .= "<tr><td width=\"38%\" valign=\"top\" style=\"{$linie}padding:10px 12px 10px 0;{$schrift}font-size:15px;line-height:1.45;color:#595959\">" . $h($k)
                . "</td><td valign=\"top\" style=\"{$linie}padding:10px 0;{$schrift}font-size:15px;line-height:1.45;font-weight:600;color:#000000;word-break:break-word\">" . $h($w) . '</td></tr>';
        }
        $inhalt .= $abstand(12) . "$tab><tr><td bgcolor=\"#F6F5F2\" style=\"background:#F6F5F2;border-radius:20px;padding:22px 24px 14px\">" . $h2('Ihre Angaben') . "$tab>$zeilen</table></td></tr></table>"
            . "<p style=\"margin:12px 0 0;{$schrift}font-size:14px;line-height:1.5;color:#595959\">Stimmt etwas nicht? Antworten Sie einfach auf diese E-Mail.</p>";
    }

    $telKnopf = str_starts_with($v['knopf'][1], 'tel:');
    $knopf = $abstand(28) . '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="#000000" style="mso-padding-alt:15px 28px;background:#000000;border-radius:999px">'
        . '<a href="' . $h($v['knopf'][1]) . "\" style=\"display:inline-block;padding:15px 28px;{$schrift}font-size:16px;line-height:1.2;font-weight:600;color:#FFFFFF;text-decoration:none;border-radius:999px\">" . $h($v['knopf'][0]) . '</a></td></tr></table>';
    if (!$telKnopf) {
        $knopf .= "<p style=\"margin:14px 0 0;{$schrift}font-size:15px;line-height:1.5;color:#595959\">Oder rufen Sie mich direkt an: <a href=\"tel:" . MAIL_TELEFON_LINK . '" style="color:#000000;font-weight:600;text-decoration:none;white-space:nowrap">' . MAIL_TELEFON . '</a></p>';
    }

    $link = fn(string $ziel, string $text) => '<a href="' . MAIL_SEITE . $ziel . '" style="color:#595959;text-decoration:underline">' . $text . '</a>';
    return '<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"><meta name="format-detection" content="telephone=no"><title>' . $h($v['betreff']) . '</title>'
        . '<!--[if mso]><style>table,td,p,h1,h2,div,a,span{font-family:Arial,sans-serif!important}</style><![endif]--><style>@media (max-width:520px){.bi-rand{padding:20px 12px 32px!important}.bi-karte{padding:28px 22px!important}.bi-titel{font-size:28px!important}}</style></head>'
        . '<body style="margin:0;padding:0;background:#ECEAE5;-webkit-text-size-adjust:100%">'
        . '<div style="display:none;mso-hide:all;max-height:0;overflow:hidden;opacity:0;color:#ECEAE5;font-size:1px;line-height:1px">' . $h($v['vorschau']) . str_repeat('&nbsp;&zwnj;', 60) . '</div>'
        . "$tab bgcolor=\"#ECEAE5\" style=\"background:#ECEAE5\"><tr><td class=\"bi-rand\" align=\"center\" style=\"padding:36px 16px 44px\">"
        . '<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->'
        . "$tab style=\"max-width:600px;margin:0 auto\">"
        // Schriftzug
        . '<tr><td align="left" style="padding:0 8px 22px"><div style="font-size:24px;line-height:1.15"><a href="' . MAIL_SEITE . "\" style=\"{$schrift}font-weight:600;text-decoration:none;color:#000000\">Buchert Immobilien</a></div><div style=\"padding-top:4px;{$schrift}font-size:11px;line-height:1.3;font-weight:500;letter-spacing:2.4px;text-transform:uppercase;color:#000000\">Der Mitte-Makler</div></td></tr>"
        // Karte
        . '<tr><td class="bi-karte" align="left" bgcolor="#FFFFFF" style="background:#FFFFFF;border-radius:28px;padding:40px">'
        . "<p style=\"margin:0 0 12px;{$schrift}font-size:14px;line-height:1.4;font-weight:600;color:#595959\"><span style=\"color:#FF7A2F\">&#9679;</span>&nbsp; " . $h($v['kopf']) . '</p>'
        . "<h1 class=\"bi-titel\" style=\"margin:0 0 24px;{$schrift}font-size:34px;line-height:1.15;font-weight:600;letter-spacing:-0.5px;color:#000000\">" . $h($v['titel']) . '</h1>'
        . $inhalt . $knopf
        // Unterschrift
        . $abstand(32) . "$tab><tr><td colspan=\"2\" style=\"border-top:1px solid #D5D2CB;padding:28px 0 0;font-size:0;line-height:0\">&nbsp;</td></tr><tr>"
        . '<td width="106" valign="middle"><img src="cid:portrait" width="88" height="88" alt="Matthias Buchert" style="display:block;width:88px;height:88px;border-radius:44px;border:0"></td>'
        . "<td valign=\"middle\" style=\"{$schrift}font-size:15px;line-height:1.5;color:#595959\">Herzliche Grüße<br><strong style=\"font-size:18px;font-weight:600;color:#000000\">Matthias Buchert</strong><br>Ihr Makler in Berlin-Mitte</td></tr></table>"
        . '</td></tr>'
        // Fußzeile
        . "<tr><td align=\"left\" style=\"padding:24px 8px 0;{$schrift}font-size:13px;line-height:1.6;color:#595959\">Buchert Immobilien, Matthias Buchert<br>Granseer Straße 8, 10435 Berlin<br>"
        . $link('', 'buchert-immobilien.de') . ' &nbsp;·&nbsp; ' . $link('/impressum/', 'Impressum') . ' &nbsp;·&nbsp; ' . $link('/datenschutz/', 'Datenschutz')
        . '<br><br>' . $h(MAIL_HINWEIS) . '</td></tr></table>'
        . '<!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>';
}

/** Bestätigung an den Kunden senden */
function sendeKunde(string $an, string $name, array $vorlage): bool {
    return sende($an, $vorlage['betreff'], kundenText($vorlage, $name), EMPFAENGER, kundenHtml($vorlage, $name), ['portrait' => MAIL_PORTRAIT]);
}
