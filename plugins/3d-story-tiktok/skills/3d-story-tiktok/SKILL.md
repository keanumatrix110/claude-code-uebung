---
name: "3d-story-tiktok"
description: "Regeln und Ablauf für Keanus deutsche 3D-Story-TikToks (kuriose wahre Fälle, 35-55 s, Blender + HyperFrames). Bei jedem neuen Video und jedem Feedback dazu nutzen."
---

# 3D-Story-TikToks (Faceless, Deutsch)

## 0. Pflicht vor jedem Video
- Diese Datei KOMPLETT lesen, auch das Feedback-Log am Ende. Feedback-Regeln haben Vorrang vor älteren Regeln.
- Nach jedem Feedback von Keanu: die neue Regel sofort als Ergänzung dieses Skills vorschlagen (Feedback-Log + passende Sektion).

## 1. Format
- Zwei Videotypen:
  - **A: Wahrer Fall.** Eine kuriose Geschichte, die wirklich passiert ist.
  - **B: "Was passiert, wenn du ..."** (z. B. 10.000 km in die Erde bohren, 10.000 Jahre mit Lichtgeschwindigkeit fliegen). Zusatzregeln in Abschnitt 4b.
- Sprache: Deutsch. Länge: 35 bis 55 Sekunden.
- Hochformat 9:16, 1080x1920, 30 fps (bis die Referenzanalyse andere Werte liefert).
- Stil: kuriose, wahre Geschichten, realistische 3D-Animation, ruhige Erzählstimme.

## 2. Ablauf mit festen Freigaben
1. Fall finden und prüfen (Abschnitt 3).
2. Skript + Shotlist zeigen. STOPP, auf Okay warten.
3. Keine Standbilder zur Freigabe zeigen (Feedback vom 28.12.2026). Intern trotzdem jede Einstellung als Einzelbild prüfen, bevor gerendert wird.
4. Nach dem Okay zum Skript direkt das ganze Video bauen und fertig liefern.

## 3. Nur echte Fälle, nur belegte Fakten
- Typ B ist ein Gedankenexperiment, kein Fall. Dort gilt die Regel für die Fakten: Jede Zahl und jede Folge muss belegt oder nachvollziehbar aus belegten Werten berechnet sein. Rechenweg in `quellen.md` notieren.
- Nennen Quellen verschiedene Werte (z. B. Jahr, Temperatur), das in `quellen.md` vermerken und im Skript den gesicherten Teil oder "etwa" verwenden.
- Jeder Fall wird per Websuche geprüft, nur seriöse Quellen (Nachrichtenagenturen, große Zeitungen, Behörden, Fachpublikationen, Gerichtsakten). Ziel: mindestens 2 unabhängige Quellen.
- Jede Faktenaussage im Skript muss in einer Quelle stehen. Nicht Belegtes fliegt raus oder wird klar als unsicher formuliert.
- Quellen mit Titel, Medium, Datum und URL in `quellen.md` im Projektordner speichern und beim Skript mitliefern.
- Lässt sich ein Fall nicht belegen: verwerfen, nicht ausschmücken.

## 4. Skript-Regeln
- Satz 1 ist eine konkrete, kuriose Frage zum Fall. Sie verrät NIE den Twist.
- Jeder Halbsatz bekommt ein eigenes Bild, das genau zeigt, was die Stimme gerade sagt.
- Alle 1 bis 2 Sekunden ein neues Bild. Kein Bild steht länger als 2 Sekunden.
- Skript immer mit Shotlist liefern: Tabelle mit Halbsatz | Start-Ende (s) | Bildinhalt | Kamera | SFX.
- Spannung bis zum Ende halten, Twist/Auflösung erst kurz vor Schluss.

- Länge vor dem Zeigen prüfen: etwa 16 Zeichen pro Sekunde, Zahlen ausgeschrieben zählen, plus kurze Pausen. Zwei kurze ElevenLabs-Hörproben (Dennis Hoffmann, Hannes) lagen bei 22 und 17 Zeichen pro Sekunde, 16 ist also vorsichtig gerechnet. Das ist ein Startwert, nach der ersten echten Sprachaufnahme durch den gemessenen Wert ersetzen.
- Halbsätze, die länger als 2 Sekunden dauern, bekommen zwei Bilder.

## 4b. Zusatzregeln für "Was passiert, wenn du ..."
- Satz 1 ist die Was-passiert-wenn-Frage selbst, mit konkreter Zahl.
- Du-Form: Der Zuschauer erlebt die Reise selbst.
- Mittelteil als Reise mit Stationen: Alle paar Sekunden ändert sich die Lage spürbar (neue Umgebung, neue Gefahr, neue Zahl). Nie zwei Stationen mit der gleichen Art von Überraschung hintereinander.
- Mindestens ein verbreiteter Irrtum wird widerlegt.
- Der Twist ergibt sich aus der Zahl in der Frage. Er kommt im letzten Drittel, danach folgt noch eine kurze Schlusspointe.
- Unmögliche Annahmen (unzerstörbarer Bohrer, Lichtgeschwindigkeit) im Skript offen als Annahme benennen, nie als machbar darstellen.

## 5. Bildsprache, Stimme, Untertitel, Musik
(Wird nach der Analyse des Referenzvideos mit gemessenen Werten ergänzt: Einstieg, Schnittfrequenz, Figuren, Farben, Licht, Kamera, Untertitel-Stil, Stimme, Musik, Lautstärken.)

Vorläufige eigene Werte aus Video 001 (NICHT aus einem Referenzvideo gemessen, nach der Analyse ersetzen):
- 35 Einstellungen in 44,5 s, jede 0,75 bis 1,95 s lang, Schnitt immer auf ein gesprochenes Wort.
- Untertitel: Montserrat 900, 80 px bei 1080 Breite, weiß mit schwarzer Kontur, Schlüsselwort gelb (#ffc21a), 2 bis 3 Wörter, Mitte bei etwa 70 % der Höhe.
- Wiederkehrende eigene Figur: gelber Helm, blaue Jacke, oranges Bohrfahrzeug.
- Farbwandel pro Station (grün, grau, braun, orange, Gold, Blau), damit jede Etappe neu wirkt.

## 6. Sound
- Lautheit: Gesamt -14 LUFS, Spitze höchstens -1 dB. Vor dem Mischen: Stimme -16, Musik -33, Effekte -32 LUFS.
- Wenige, leise Soundeffekte, die genau zum Bild passen und synchron zum Ereignis im Bild liegen.
- Stimme bleibt immer klar im Vordergrund.

## 7. Werkzeuge
- 3D-Szenen: Blender, per Python (`bpy`, pip-Paket). Previews mit niedrigen Samples/Auflösung, Endrender erst nach Freigabe.
- Schnitt, Untertitel, Ton: HyperFrames (npm-Paket `hyperframes`, HTML-Kompositionen, Render zu MP4).
- Einrichtung in einer neuen Cloud-Session (getestet am 28.12.2026): `python3 -m venv v && v/bin/pip install bpy` (Blender 5.3.1, Python 3.13) und `npm i hyperframes` (0.10.80, Node ab 22.19).
- Grenzen der Cloud-Umgebung beachten: 4 CPU-Kerne, keine GPU, begrenzte Netzwerkziele. Gemessen mit einer sehr einfachen Testszene (eine Kugel, Cycles, Entrauschen, 16 Samples): 1080x1920 etwa 15 s pro Bild, 720x1280 etwa 6 s pro Bild. Echte Szenen dauern länger. Vor dem Vollrender Renderzeit an echten Szenen messen und Keanu nennen. Fehlt ein Programm oder Zugang, Keanu Schritt für Schritt erklären, was er einrichten muss.

- Stimme: ElevenLabs nur mit Guthaben (am 28.12.2026 leer). Kostenloser Ersatz: Qwen3-TTS-12Hz-1.7B-VoiceDesign (Apache 2.0, `pip install qwen-tts`, etwa 7 s Rechenzeit pro Sekunde Ton ohne Grafikkarte). Skript: `videos/001-erde-bohren/projekt/stimme.py`. Welche Stimme Keanu wählt, hier eintragen (Hörproben vom 29.12.2026: A tief, B jung, C Frau).
- Rendern ohne Grafikkarte: Cycles mit 8 Samples, OpenImageDenoise auf FAST, `use_light_tree=False` (halbiert die Zeit bei leuchtenden Flächen), 540x960, 24 fps, danach hochskalieren. Video 001: 1.066 Bilder in gut 1 Stunde 40 Minuten. EEVEE ist hier ohne Grafikkarte etwa sechsmal langsamer.
- Keanus PC: AMD Radeon RX 7700 XT, 12 GB (Rechnung vom 19.11.2024). In Blender Cycles mit HIP nutzen. Noch nicht verbunden und nicht gemessen (Stand 29.12.2026).
- Farbe: View Transform "Khronos PBR Neutral", sonst wird Orange zu Rosa.
- Bausteine wiederverwenden: `videos/001-erde-bohren/projekt/` (lib.py mit Figur, Fahrzeug, Tunnel, Erde, Meer; shots.py; comp.py).

## 8. Originalität
- Den Stil übernehmen, aber NIE fremde Logos, Figuren, Texte, Stimmen oder Ausschnitte aus Referenzvideos verwenden. Alle Figuren und Szenen werden selbst gebaut.

## 9. Referenzvideos analysieren (Methode)
- Zuerst `scripts/analyse.sh VIDEO AUSGABEORDNER` ausführen. Es misst Technikdaten, Schnitte und Einstellungslängen, Helligkeit/Kontrast/Sättigung, Lautheit und Pausen und legt ein Standbild pro Sekunde ab. Danach alle Standbilder ansehen.
- Transkript und Sprechtempo: `scripts/transkript.py TON AUSGABE.json [sprache]` (vorher `pip install faster-whisper`; die Umgebung muss huggingface.co und us.aws.cdn.hf.co erlauben, in "Neu" am 28.12.2026 freigegeben). Einzelne Wörter können falsch erkannt werden, Transkript gegenlesen.
- Liegt kein Video vor, das klar sagen. Nie Werte über ein Video erfinden, das nicht gemessen wurde.
- Werte messen, nicht schätzen: `ffprobe` (Länge, fps, Auflösung), Schnitterkennung mit `ffmpeg -vf "select='gt(scene,0.3)',showinfo"`, Lautheit mit `ebur128`, Standbild pro Sekunde, Transkript mit Wort-Zeitstempeln.
- Ergebnis Sekunde für Sekunde als Tabelle festhalten und die Regeln in Abschnitt 5 damit füllen.

## 10. Feedback-Log
(Neueste Einträge oben. Format: Datum | Feedback | daraus abgeleitete Regel)
- 29.12.2026 | Video 001: Stimme schlecht. | Piper "Thorsten" nie wieder verwenden. Vor dem Rendern immer eine kurze Hörprobe der Stimme schicken und Keanu wählen lassen.
- 29.12.2026 | Video 001: Tempo vielleicht noch etwas zu schnell. | Ruhiger erzählen, längere Pausen zwischen den Sätzen, Zielwert etwa 14 statt 16 Zeichen pro Sekunde. Einstellungen im Schnitt etwa 1,5 s, höchstens 2 s.
- 29.12.2026 | Video 001: Figur ist in Ordnung. | Figur (gelber Helm, blaue Jacke) beibehalten.
- 28.12.2026 | Keanu möchte das fertige Video direkt, ohne Standbilder. | Standbild-Freigabe gestrichen, Abschnitt 2 geändert.
- 28.12.2026 | Keanu möchte Videos wie "Was passiert, wenn du 10.000 km in die Erde bohrst" mit starker Hook und einem Mittelteil, der nicht langweilig wird. | Typ B eingeführt (Abschnitte 1, 3, 4b).
