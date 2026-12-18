# Referenzanalyse: 3D-Story-TikToks

Stand: 18.12.2026. Grundlage: drei Referenzvideos aus der Nische (Englisch, 576x1024, 29,97 fps).
Alle Zahlen sind gemessen, nicht geschätzt. Die Videos selbst und ihre Inhalte werden nicht übernommen, nur der Stil.

## Methode
- Technik: `ffprobe` (Länge, fps, Auflösung).
- Bildwechsel: Bild-Layout und Farbe im 6x4-Raster, Vergleich jeweils 1/3 s vor und nach jedem Frame. Klassische Schnitterkennung (`scene`-Wert) versagt hier, weil die Übergänge Wischschwenks und Kamerafahrten sind, keine harten Schnitte. Gegenprobe per Hand (Video 1, s 2 bis 12, Viertelsekunden-Raster): 12 Wechsel von Hand, 9 automatisch. Die automatische Zählung liegt also eher zu niedrig.
- Sprache: Transkript mit Wort-Zeitstempeln (Whisper small, lokal).
- Ton: RMS in Wörtern gegen RMS in Sprechpausen, `ebur128` für Gesamtlautheit, Tonhöhenverteilung in Pausen (Musik-Nachweis), Transienten über 3 kHz außerhalb der Wörter (Soundeffekte).
- Bild: Helligkeit, Sättigung, Wärme (Rot minus Blau), Vignette (Mitte gegen Ecken), 10 Bilder pro Sekunde ausgewertet.
- Untertitel: Weißpixel-Maske im unteren Bilddrittel, Position, Größe, Wechselrate.

## Kernwerte

| Wert | Video 1 | Video 2 | Video 3 | Ableitung für uns |
|---|---|---|---|---|
| Inhaltslänge | 40,8 s | 55,3 s | 36,5 s | 35 bis 55 s passt |
| erstes Wort | 0,00 s | 0,00 s | 0,00 s | Stimme ab Frame 1, kein Intro |
| Ende nach letztem Wort | 0,65 s | 0,56 s | 0,70 s | Video endet 0,5 bis 0,7 s nach dem letzten Wort |
| Sprechtempo | 2,82 W/s | 2,94 W/s | 3,21 W/s | Englisch 170 bis 190 W/min |
| Pausen > 0,15 s | 12, Ø 0,32 s | 23, Ø 0,34 s | 15, Ø 0,33 s | Pausen kurz, max. 0,58 s |
| Satzteile (bis , . ? !) | Median 1,52 s | 1,82 s | 1,48 s | Halbsatz ca. 1,5 s |
| Bildwechsel | alle 1,05 s | alle 1,15 s | alle 1,18 s | Median 0,9 bis 1,0 s |
| längstes Bild | 4,0 s* | 3,3 s | 2,3 s | *Gedankenblasen-Sequenz mit wechselndem Inhalt |
| Lautheit gesamt | -10,9 LUFS | -11,4 LUFS | -11,4 LUFS | LRA nur 2,2 bis 2,5 LU (stark komprimiert) |
| Stimme vs. Pausen | 6,0 dB | 4,2 dB | 7,0 dB | durchgehendes Bett unter der Stimme |
| Soundeffekte außerhalb Wörter | 2 | 2 | 3 | sehr sparsam |
| Helligkeit Ø (0-255) | 79 | 115 | 86 | eher dunkel bis mittel |
| Sättigung Ø | 0,45 | 0,38 | 0,37 | kräftig, aber nicht grell |
| Wärme (R-B) | +18 warm | -15 kühl | -5 neutral | Farbwelt passt zum Thema |
| Vignette Mitte/Ecken | 1,48 | 0,97 | 1,03 | nur bei warmen Innenszenen |
| Untertitel-Position | 77-79 % | 77-79 % | 77-79 % | immer gleiche Höhe |
| Untertitel-Wechsel | 0,67 s | 0,58 s | 0,76 s | 1 bis 3 Wörter pro Einblendung |

## Dramaturgie (Spannungsbogen)
- **Einstieg:** Alle drei starten mitten in der Handlung, Stimme und Bewegung ab Frame 1. Kein Titel, kein Logo, keine Begrüßung.
  - Video 1: kuriose Behauptung ("Er nahm seine Töchter aus der Schule und zwang sie, von morgens bis abends Musik zu machen.")
  - Video 2: Gedankenexperiment, die eigentliche Frage kommt erst bei 5,5 s.
  - Video 3: rätselhafte Routine ("Er kam jeden Tag um 11 Uhr ...").
  - **Keines beginnt mit einer Frage.** Siehe Hinweis unten.
- **Die Warum-Lücke:** In Video 1 kommt die Erklärung für das seltsame Verhalten (die Prophezeiung) bei 5,5 s. Ab da wartet man darauf, ob sie eintrifft.
- **Wendepunkte mit "But":** Video 1 bei 47 % und 66 %, Video 3 bei 38 % und 66 %, Video 2 bei 28 %, 53 % und 87 %.
- **Twist / Auflösung:** im letzten Fünftel (Video 3: "Es war der alte Mann" bei 78 %).
- **Ende:** Kein Call-to-Action, kein Outro. Letzter Satz schließt den Kreis (Video 1: Rückkehr zum Handflächen-Bild und zur Prophezeiung) oder ist eine trockene Pointe (Video 2: "Was stimmt nicht mit dir?"). Das Video endet hart 0,6 s danach, was zum erneuten Abspielen einlädt.

## Bildsprache
- **Figuren:** stilisiert-realistisch, leicht überzeichnete Gesichter (große Augen, markante Nasen), realistische Haut, Haare und Stoffe. Mimik deutlich lesbar. Wiederkehrende Hauptfigur in gleicher Kleidung.
- **Sets:** detailreiche, glaubwürdige Alltagsorte (Wohnzimmer, Diner, Krankenhaus), viele Requisiten, Fenster mit Außenlicht.
- **Licht:** weich und filmisch, motiviertes Licht (Fenster, Lampen), geringe Schärfentiefe mit unscharfem Hintergrund. Warme Szenen mit Vignette, kühle Szenen hell und ohne Vignette.
- **Kamera:** fast nie statisch. Langsame Push-ins auf Gesichter, Draufsichten, Untersichten, Makros von Händen und Objekten.
- **Übergänge:** Wischschwenk mit Bewegungsunschärfe oder schnelle Kamerafahrt in das nächste Motiv. Harte Schnitte sind selten. Gelegentlich Zeitraffer-Überblendungen (drehende Uhr, fliegende Kalenderblätter, wechselnde Jahreszeiten im Fenster).
- **Visuelle Erzählmittel:**
  - Röntgen- oder Schnittblick in einem Kreis (in Körper, Rippen, Blase)
  - Gedankenblase mit Papier-Rissrand für Rückblenden, Vorstellungen und Prophezeiungen
  - Gesprochenes sichtbar machen (Hilferuf als Schrift an der Tür)
  - Zeit sichtbar machen (Uhr auf der Niere, Kalender, Jahreszeiten)
  - Bilder, die genau das gesprochene Wort zeigen ("Dosen werfen" zeigt fliegende Dosen)

## Untertitel
- Einzeilig, zentriert, bei 77 bis 79 % der Bildhöhe.
- Weiß, fette, runde Grotesk, feine dunkle Kontur und Schatten, Groß-/Kleinschreibung wie gesprochen.
- Keine Farbhervorhebung, keine Pop-Animation.
- 1 bis 3 Wörter pro Einblendung, Wechsel alle 0,6 bis 0,8 s, exakt synchron zur Stimme.
- Schriftgröße: Glyphenhöhe ca. 2,6 % der Bildhöhe (ca. 50 px bei 1920 px Höhe).

## Stimme, Musik, Soundeffekte
- **Stimme:** männlich, ruhig im Ton, aber zügig (170 bis 190 Wörter/min auf Englisch). Sachlich-trocken, kaum Pausen.
- **Musik:** durchgehendes, leises tonales Bett (Tonhöhen in Pausen auf wenige Töne konzentriert, z. B. C und G in Video 1). Es liegt in Pausen 4 bis 7 dB unter der Stimme. Nach dem letzten Wort fällt der Pegel auf ca. -30 dBFS (Video 1 und 2).
- **Soundeffekte:** nur 2 bis 3 deutlich hörbare Effekte außerhalb der Sprache pro Video. Sie sitzen auf Schlüsselbildern, z. B. Video 3 bei 31,7 s auf dem Röntgenbild der Rippen.
- **Mastering:** laut und gleichmäßig (-11 LUFS integriert, LRA 2,2 bis 2,5 LU).

## Wo die Messung von deinen Regeln abweicht
1. **Einstieg als Frage:** Keine der drei Referenzen beginnt mit einer Frage. Sie starten mit einer kuriosen Behauptung oder Szene. Deine Regel bleibt gültig, die Frage muss aber genauso konkret und bildhaft sein wie diese Behauptungen. Eine allgemeine Frage wie "Wusstest du ...?" funktioniert nicht.
2. **Bildtakt:** Die Referenzen wechseln im Median alle 0,9 bis 1,0 s, also schneller als "alle 1 bis 2 s". Ziel deshalb: ca. 1 s, Obergrenze 2 s.
3. **"Ruhige Stimme":** Der Ton ist ruhig, das Tempo aber hoch. Deutsch braucht mehr Silben pro Inhalt. Ziel: ca. 2,5 bis 2,8 Wörter/s, sonst wird ein 50-s-Video zu lang.

## Was wir nicht übernehmen
- Keine Logos oder Schriftzüge der Referenz (z. B. Markennamen auf T-Shirts), keine Figuren, Texte, Stimmen, Musik oder Ausschnitte.
- Reale Personen (Video 1 zeigt einen bekannten Musiker) nicht als täuschend echte Nachbildung zeigen, sondern stilisiert und nur, wenn die Rolle im Fall belegt ist.

## Sekunde für Sekunde
### Video 1: Vater zwingt Töchter in eine Band (Prophezeiung)
Inhalt 40,8 s (Datei 44,8 s inkl. TikTok-Abspann) | 113 Wörter | 39 Bilder gemessen

| s | gesprochen (Original, Englisch) | gemessener Bildwechsel bei | Bildinhalt |
|---|---|---|---|
| 0 | He pulled his daughters out | 0.33 | Vater zerrt drei Töchter durchs Wohnzimmer, Kamera läuft mit |
| 1 | of school and | 1.23, 1.84 | Wischschwenk mit starker Bewegungsunschärfe |
| 2 | forced them to play | 2.87 | Gitarren auf Holztisch, Vater drückt sie den Töchtern in die Hand |
| 3 | music from | 3.54 | Tochter am Schlagzeug, nah |
| 4 | morning till night. | 4.17 | Totale: Band probt im Wohnzimmer vor dem Fenster |
| 5 | You see, as a | 5.31 | Vater lächelt in die Kamera, Push-in |
| 6 | boy, his mother had | 6.21, 6.77 | Rückblende: Junge, nah, weicher Hintergrund |
| 7 | read his palm, | - | Makro: Finger fährt über leuchtende Handlinien |
| 8 | telling him he would | 8.04, 8.58 | Mutter spricht zum Jungen |
| 9 | marry a blonde and | 9.28 | Gedankenblase mit Papier-Rissrand: blonde Frau |
| 10 | have daughters | - | Gedankenblase: Töchter mit Instrumenten |
| 11 | who would become a | - | Gedankenblase: Band spielt |
| 12 | world -famous band. | - | Gedankenblase: Band auf Bühne |
| 13 | After the | 13.31, 13.81 | Gedankenblase: Albumcover mit "Nr. 1" |
| 14 | first part came true, | 14.58 | Familie mit Kindern auf dem Sofa (Zeitsprung) |
| 15 | he forced | 15.48 | Wischschwenk durch Küche |
| 16 | his daughters to write | 16.12, 16.78 | Draufsicht: Vater legt Notenblatt hin |
| 17 | music and | 17.85 | Tochter schreibt Noten am Tisch |
| 18 | record an album. | - | Aufnahmestudio, Band spielt |
| 19 | But their songs | 19.32 | Wischschwenk mit Unschärfe |
| 20 | were so terrible | - | Tochter mit Gitarre, grünes Bühnenlicht |
| 21 | that crowds threw | 21.62 | Bühne mit Banner, Publikum von hinten |
| 22 | soda cans and | 22.52 | Publikum wirft Dosen |
| 23 | booed. | - | Publikum buht, grünes Licht |
| 24 | When their father finally died, | 24.22 | Vater im Bett, Draufsicht |
| 25 | the girls | 25.99 | Vater stirbt, Kamera zieht nach oben |
| 26 | quit music. | - | Hände packen Schallplatte weg |
| 27 | But years later, | 27.16, 27.69 | Jahre später: Plattenregal, Hand zieht Platte |
| 28 | people discovered | 28.26 | Mann hält die Platte hoch |
| 29 | their record, | 29.30 | Plattenspieler, Nadel senkt sich |
| 30 | and they became obsessed. | 30.36 | Mann lacht begeistert |
| 31 |  | 31.23 | Drei Freunde feiern |
| 32 | Celebrities like Kurt | 32.17 | Rockstar-Figur (reale Person) im Sessel |
| 33 | Cobain raved | 33.23, 33.93 | Rockstar zeigt die Platte |
| 34 | about them, | - | Totale: Interview-Studio |
| 35 | making their weird music | 35.04, 35.87 | Draufsicht Stadt, Platte fliegt über Dächer |
| 36 | world -famous | 36.34 | Erdkugel mit Platten |
| 37 | and fulfilling | 37.97 | Erdkugel voller Platten im All |
| 38 | their grandmother's | 38.67 | Makro: Handfläche (Rückkehr zum Anfangsmotiv) |
| 39 | prophecy. | - | Gedankenblase Band, Großmutter erzählt |
| 40 |  | - | Gedankenblase Albumcover (Kreis geschlossen) |

### Video 2: Kann man endlos pinkeln?
Inhalt 55,3 s (Datei 59,3 s) | 161 Wörter | 48 Bilder gemessen

| s | gesprochen (Original, Englisch) | gemessener Bildwechsel bei | Bildinhalt |
|---|---|---|---|
| 0 | Imagine you're peeing, | 0.50 | Mann am Klo, von hinten |
| 1 | but you're also chugging | 1.43 | Hand hält Metallkrug |
| 2 | a giant | 2.27 | Mann trinkt aus Riesenkrug, Untersicht |
| 3 | jug of water at | - | dasselbe, Wasser läuft über |
| 4 | the same time. | - | dasselbe, nasses Shirt |
| 5 | If pee is | 5.24, 5.84 | Extreme Untersicht beim Trinken |
| 6 | leaving and | 6.84 | Röntgen-Ausschnitt im Kreis: Blase |
| 7 | water is entering, | 7.51 | Röntgen in den Hals: Wasser fließt |
| 8 | could your bladder | 8.17, 8.78 | Loch im Shirt, Blick in den Bauch |
| 9 | refill as | 9.64 | Kreis-Ausschnitt: Blase füllt sich |
| 10 | fast as it | 10.21 | Gesicht nah mit Krug |
| 11 | empties, giving | 11.71 | Gesicht schaut in die Kamera (Frage) |
| 12 | you a pee stream that | - | Seitlich: trinkt und pinkelt, Kalender |
| 13 | lasts forever? | - | Kalenderblätter fliegen |
| 14 | But | - | Kalender (Zeitraffer) |
| 15 | first, the water has | 15.02, 15.55 | Anatomie im Kreis: Magen und Darm |
| 16 | to leave your stomach, | 16.28 | Magen, Wasser fließt weiter |
| 17 | get absorbed into | 17.08, 17.55 | Makro Darmwand, leuchtend |
| 18 | your bloodstream, | - | Blutgefäß, Wasser tritt über |
| 19 | travel through your | 19.39 | Fahrt durch die Blutbahn |
| 20 | kidneys, | 20.42, 20.95 | Gefäß Richtung Niere |
| 21 | get filtered into | - | Niere aufgeschnitten, gelb leuchtend |
| 22 | urine, | 22.59 | Niere Detail |
| 23 | and then slowly drip | 23.06, 23.72 | Harnleiter tropft in die Blase |
| 24 | into your bladder. | - | Blase füllt sich tropfenweise |
| 25 | That takes | 25.23 | Totale: Nieren und Harnwege |
| 26 | time. Your | 26.59 | Uhr erscheint über der Blase |
| 27 | bladder can empty in | - | Röntgenblick am Arm, Armbanduhr |
| 28 | under a minute, | 28.16, 28.80 | Armbanduhr Makro |
| 29 | but your kidneys need | - | Niere |
| 30 | way longer to replace | - | Uhr auf der Niere |
| 31 | it. So no | 31.40, 31.97 | Uhr auf der Niere, Zeiger laufen |
| 32 | matter how aggressively you | - | Mann mit Krug, seitlich |
| 33 | drink, | 33.10 | Mann trinkt |
| 34 | you're just creating a | 34.50 | Gesicht nah, besorgt |
| 35 | future bathroom | - | Mann im Auto |
| 36 | emergency. | 36.07 | Auto, Toilettenschild am Straßenrand |
| 37 | If you really wanted | 37.04 | Krankenhaus: Mann im Bett, Monitor |
| 38 | to pull this off, | 38.37, 38.87 | Mann hält Zettel |
| 39 | it would have to involve | - | Gesicht nah |
| 40 | a catheter, | 40.34 | Makro: Hände mit Katheter |
| 41 | which could drain | 41.14 | Katheter-Schlauch |
| 42 | your urine at | 42.34 | Röntgen: Blase leuchtet, Schlauch |
| 43 | the same speed your | 43.38 | Bettrahmen, leuchtender Schlauch, Beutel |
| 44 | kidneys make it. | - | Urinbeutel füllt sich |
| 45 | So technically, | 45.68 | Bett, Monitor, Beutel |
| 46 | you could have an | 46.85 | Mann trinkt, Röntgen-Kreislauf leuchtet |
| 47 | infinite pee stream, | - | Totale Krankenzimmer |
| 48 | but now you're | 48.82 | Bett, Schlauch, Beutel |
| 49 | in a hospital, | 49.78 | Totale Zimmer |
| 50 | and your legacy | 50.85 | Draufsicht Krankenzimmer |
| 51 | is a tube taped | 51.55 | Röntgen Bein mit Schlauch |
| 52 | to your leg. | 52.02 | Makro: Schlauch mit Klebeband am Bein |
| 53 | What's | 53.25 | Gesicht, Blick nach unten |
| 54 | wrong with you? | - | Gesicht, verzweifelt in die Kamera |
| 55 |  | - | Ende |

### Video 3: Stammgast im Diner bleibt weg
Inhalt 36,5 s (Datei 40,5 s) | 115 Wörter | 31 Bilder gemessen

| s | gesprochen (Original, Englisch) | gemessener Bildwechsel bei | Bildinhalt |
|---|---|---|---|
| 0 | He would come in at 11 | 0.70 | Mann betritt das Diner, Kamerafahrt |
| 1 | o 'clock for | 1.70 | Wanduhr 11 Uhr, Mann am Tisch |
| 2 | a bowl of gumbo. | - | Gumbo-Schüssel, Mann setzt sich |
| 3 | Then a few hours | 3.47 | Uhr dreht sich (Zeitraffer, Überblendung) |
| 4 | later, he would | 4.17 | Diner Totale, später |
| 5 | come back and order | 5.21 | Mann hebt den Finger, bestellt |
| 6 | another, | 6.17 | Kellnerin stellt neue Schüssel hin |
| 7 | and he did this every | 7.74 | Mann lächelt, Schüssel |
| 8 | day for years, | - | Fenster: Jahreszeiten wechseln |
| 9 | until | 9.48 | Mann winkt (Zeitraffer) |
| 10 | the staff knew him | 10.04 | Koch winkt durch die Durchreiche |
| 11 | by name and exactly | 11.71 | Koch winkt, Push-in |
| 12 | when to expect | 12.55 | Kellnerin stellt Schüssel bereit |
| 13 | him. But | 13.21 | Mann kommt, Begrüßung |
| 14 | one day, he didn't | 14.18 | Kellnerin wartet, leerer Platz |
| 15 | show up. | 15.95 | Leerer Tisch mit Schüssel |
| 16 | The staff noticed, | 16.95 | Kellnerin schaut zur Uhr |
| 17 | and after several | 17.65 | Kellnerin am leeren Tisch |
| 18 | days, | - | Kalender "Tag 3", leerer Stuhl |
| 19 | well, the chef got worried. | 19.05 | Koch nachdenklich |
| 20 | He drove | 20.95 | Koch telefoniert, besorgt |
| 21 | to the man's house, | 21.42 | Koch fährt zum Haus |
| 22 | but no one answered | 22.29, 22.96 | Koch geht zum Haus |
| 23 | the door. But | - | Koch klopft an die Tür |
| 24 | while he was turning to | 24.89 | Koch wartet |
| 25 | leave, a | - | Koch dreht sich weg |
| 26 | weak voice called | 26.86 | Schriftzug "HELP!" an der Tür (Stimme sichtbar gemacht) |
| 27 | out behind him. | 27.63 | HELP-Schrift, Koch horcht |
| 28 | It was the old | - | Koch schaut nach unten |
| 29 | man. He had fallen | 29.00 | Alter Mann liegt am Boden, Draufsicht |
| 30 | and broken his | - | Alter Mann verletzt |
| 31 | ribs, | 31.33 | Röntgen-Kreis: gebrochene Rippen |
| 32 | and could have died of dehydration | 32.30, 32.87 | Rippen rot leuchtend |
| 33 | if | 33.47 | Mann am Boden, schwach |
| 34 | the chef hadn't | 34.50 | Koch telefoniert, kniet |
| 35 | found him. | - | Koch hilft dem Mann |
| 36 |  | - | Koch beim Mann (Ende) |
