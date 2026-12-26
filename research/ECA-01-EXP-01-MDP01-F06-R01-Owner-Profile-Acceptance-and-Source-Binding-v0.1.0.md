# EXP-01-MDP01-F06-R01 – Owner Profile Acceptance and Source Binding

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · 26.12.2026 · **PROFILE ACCEPTED – PROSPECTIVE DEVELOPMENT CANDIDATE.**

Der Quellenabgleich erfüllt die Bedingung für Variante C. Die Annahme gilt ausschließlich für die prospektive Entwicklung. Jede operative Freigabe bleibt gesperrt.

## 1. Profilbeschluss vom 26.12.2026 · redaktionelle Zusammenfassung

Die Owner-Entscheidung band Variante C an den vollständigen damaligen Quellenabgleich und den in §2 genannten Originaldigest von F06. Sie gestattete die prospektive Entwicklung mit elf gleichzeitigen Tasks. Sechs Plätze entfallen auf A, fünf auf W. Der einzelne Rückfallplatz bleibt in A enthalten. Die Einzelgrenzen in §3 und alle bisherigen Gesamtbudgets, Beleg- und Stoppschutzregeln gelten fort.

Die Eignung auf dem Ziel blieb zu prüfen. Für P2 und SCP01 gelten eigene historische Profile und Befunde. Die Entscheidung erteilte kein Start-, Bereitstellungs-, Explorations- oder Pilotrecht. Eine spätere Änderung verlangt eine eigene Entscheidung.

## 2. Statische Quellenprüfung

Zuerst SHA-256 über die unveränderten Bytes von [F06](ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md) gebildet.

| Bezug | SHA-256 |
|---|---|
| Auftrag und Istwert | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` |
| Bezug der historischen Entscheidung | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` |

F06 §9 enthält die offene Entscheidungsvorlage. Der nachträgliche Abgleich schließt die in §1 ausgewiesene SBC-06-Lücke für die Profilentscheidung. Die historischen Nachweisgrenzen gelten fort.

Privater Lesestand von SBC-06. HEAD `418fe2c064857e6dff796af8427300c5512d5b50`, Tree `1ac8a72911bb819d8667ac1a860c2068f5482f60`. Git-Status einschließlich unversionierter Pfade leer. SBC-05 als direkter Elternstand `9d22b756c3895c5a05970ce473585062a2f15b7a`, Tree `00ec2353b6536509f673d21712f1e23e39a4dbf4`. 344 Bestandspfade und zwölf reine Ergänzungen gemäß Positivliste. Das Inventar selbst ist über den Tree gebunden, SHA-256 `ce39982a3f750eb5cfa54c639cb120609d55b824c70b32ec95923b9e25969b7e`. Alle elf übrigen Pfade stimmen. Folgende Präfixe bezeichnen die vollständig geprüften SHA-256-Werte in Inventarreihenfolge. Die Originalspalte folgt dem lokalen Entwicklungsbestand und der Herkunftstabelle des Checkpoints.

| Quelle | Original | Publikation | Redaktion |
|---|---|---|---|
| R02 | c4007d78 | c4007d78 | bytegleich |
| P1 Debian | b6fb2ae8 | f1b3b3b5 | Auftrag, Slice, Identitäten und Terminalausgabe abstrahiert |
| P1 Vorbereitung | a4ee550e | 01ec1186 | Sitzung redigiert, Bash-Sperre ergänzt |
| P2 | 63f34f8b | 63f34f8b | bytegleich |
| P2-R01 | 83256f56 | 7fd16568 | Boot-Kennung, Prozessnamen und Sitzungsdaten anonymisiert |
| P2-R02 | cb5bdc46 | 194ce809 | Markdown-Leerraum, nach Ignorieren von Leerraum und Leerzeilen gleich |
| SCP01 | d9e3015b | d9e3015b | bytegleich |
| SCP01-R01 | 4312784c | 0300c391 | Ablage- und Importnamen entfernt, Bash-Sperre ergänzt |
| Matrix | – | ff2238ce | Evidenzgrenzen |
| Positivliste | – | 6d4ba09a | zwölf Pfade |
| Checkpoint | – | 17828d99 | Herkunft und Ausschlüsse |

P2-R01/R02 bleiben Chat-Wiederherstellungen mit bestätigten Originaldigests. Die Erstübermittlung ist nicht unabhängig belegt. R08-B01-R01 bleibt mittelbar über R02 **UNDETERMINED**. Sämtliche Bash-Beispiele bleiben BLOCKED. Die historische P1-Erlaubnis war einmalig.

MDP01, F05 und F05-R01 stimmen zwischen den beiden Lesebeständen byteweise überein. Scope, B2, B2-F01-R01, R08-A und B01 stimmen als private Originale mit den SBC-05-Herkunftseinträgen überein. Die Veröffentlichungen verdichten operative Übergaben und entfernen private Angaben. B01 privat `541b8ce5…` und SBC-05-Lesefassung `19b8a693…` bleiben getrennt. P2-R01 bezieht sich auf letztere. Die zwölf lokalen MDP01-Manifeste ergaben 230/230 Treffer, die sieben binären Sammeldigests 7/7. Bei B01 §7 und B2-F01-R01 sind 37 bzw. 29 lokale Pfade direkt bestätigt. Die fünf historischen SBC02-Verweise (davon vier gemeinsam) betreffen F05, F01–04-Manifeste bzw. F03-Speicherquelle. F01 passt auch lokal. SBC-03 dokumentiert die privaten Manifestwerte und die Entfernung der privaten Parent-/Gerätebindung in F03. Die historische Prüfung 42/42 und 34/34 bleibt F06-Berichtsstand. Die ursprüngliche externe Ablage war hier nicht unabhängig nachprüfbar. Gleichnamige Veröffentlichungen ersetzen keine historischen Bytes. Frühere Archiv-, Binär-, Git- und Zielbefunde behalten ihren jeweiligen Nachweisumfang.

## 3. Variante C nach F06 §§3–4

CPU jeweils in µs pro 100.000 µs ohne Burst. VA als Adressraumgrenze weich und hart ab erster Geburt. Die beiden ersten Zeilen bilden zusammen A.

| Bereich | Tasks inkl. TIDs | memory.max MiB | VA je Prozess MiB | VA gesamt MiB | CPU |
|---|---:|---:|---:|---:|---:|
| A Steuerung | 5 | 96 | 128 | 640 | 15.000 |
| A Rückfall | 1 | 32 | 128 | 128 | 10.000 |
| A zusammen | 6 | 128 | 128 | 768 | 25.000 |
| W | 5 | 256 | 256, F02 128 | 1.280 | 75.000 |
| A + W | 11 | 384 | rollenabhängig | 2.048 | 100.000 |

Damit steigen allein die Taskplätze um drei. Die konservative VA-Summe beträgt 6 × 128 + 5 × 256 MiB. Swap, zswap-Ausweichladung, Core-Dump und A-Scratch jeweils null. CPU-Zeit je Hostprozess 120 s, F02 8 s. Fünf A-Grundrollen einschließlich Rückfall und Writer plus vier W-Helfer ergeben zehn gleichzeitig. Der sechste A-Platz trägt höchstens einen gebundenen Helfer, danach seriell Audit und Publisher bei leerem W. Jede zusätzliche Geburt, jeder Thread und jeder noch belastete Exit-Slot zählt. Überbedarf sperrt.

- W schreibt höchstens 48 + 8 + 64 + 1 = 121 MiB für Stage, Filter, SQLite und sonstige Belege. A erhält 1 MiB. 122 von 128 MiB sind zugeteilt, 6 MiB gesperrt. Versuche vorab ohne Erstattung buchen. Außen 24 KiB in vier Dateien einschließlich 4 KiB Schlussreserve.
- Persistenz A 36.864 B/6 einschließlich Audit und Abschluss, W 1.074.176 B/168, zusammen 1.111.040 B/174. Mit 48 MiB Stage/256, 128 KiB Filter und 31 B Canary ergeben sich 51.573.791 B/432. W-tmpfs separat 16 MiB, 64 KiB je Datei. Bei voller Stage- und Scratch-Ladung verbleiben 192 MiB W. Vorab mindestens 64 MiB und 1.024 freie Inodes.
- Eine BOOTTIME-Uhr ab Einrichtung, 120 s Arbeit inklusive Nachaudit, 60 s Abschluss, 180 s absolut. Beim ersten Anlass a sofort sperren und stoppen, D = min(a + 60 s, t0 + 180 s). Resttasks spätestens D − 5 s eskalieren. READY 3 s, Austausch 5 s, lokaler Abbau 3 s innerhalb der Außenfristen.
- Eine vorab verbrauchte Zulassung, höchstens 32 begonnene Schritte einschließlich Fehlern, je 32 Dispatches, Commits und Updates, 64 serielle Starts, eine offene Anfrage. Engere 8/16-Formate und historisches F02-Limit von 20 Starts gelten bis zur gesonderten Bindung weiter.

## 4. Offene Qualifikation und Geltung

P1 PASS betrifft allein die leere administrative Slice. Ziel-HEAD, vollständige Rückbauzeile und unabhängige Lastbeobachtung fehlen. B01 mit 44 synthetischen Fällen und B2-F01-R01 mit 55/55 tragen nur die damaligen Verträge. F05 bleibt nach acht Schritten mit Audit-Exit 2 auf HOLD. P2 (acht Tasks, 256 MiB, halber Kern, 20/30 s) und SCP01 (Kontrolle und ein Stub, 64 + 32 MiB, 13 s absolut) bleiben separat BLOCKED. R08-B bleibt unvollständig, W0 NOT AUTHORIZED.

Offen sind die Begrenzung aller Erstgeburten einschließlich Anfangsmappings und systemd-Ausweichzweig, wirksame Vorfahrengrenzen, getrennte Rechte und vollständige Helferbilanz. Am Ziel fehlen Belege für Speicherladung, VA beim Audit, CPU-Latenz und unabhängigen Stopp bei vollem W und Aufsichtsverlust. Der bereits lebende Rückfall braucht gebundenen Zugriff ohne Fork oder Nachladen. Eine vor t0 zuständige Außeninstanz muss Frist, letzten Exit, Reaping, EOF, Zähler, Leerheit und vollständigen Rückbau bezeugen. Neue Eltern-, FD- und Wait-Bindungen sowie serieller Audit und Publisher bleiben zu qualifizieren.

Offline und isoliert bleiben nur deklarierte Priors, Beobachtungen und Aktionen zugänglich. Simulatorinterna, Übergangstabellen, Evaluationswahrheit und administrative Telemetrie bleiben ausgeschlossen. Erst nach Commit, Sync, Receipt, Readback und Präfixaudit genau ein Update. B2 verlangt kanonisches Genesis-Replay, getrennten Manifest- und UUID-Abgleich, echten äußeren Wait-Status 0 und vollständige identische Evidenz vor und nach Owner-Antwort. C1 gilt allein für unentdeckte Änderung im letzten Annahmeübergang. Bei Persistenz-, Replay-, Frist- oder Evidenzfehler terminales HOLD, Bestand erhalten, Wiederverwendung sperren. Mindestens ein gebundener echter Schritt wäre für interne Machbarkeit nötig. Policyvergleich, Pilot und Baselineänderung bleiben ausgeschlossen.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.** Sämtliche abweichenden Proben erfordern eigene Entscheidungen. Ausschließlich statischer Dokumentenabgleich und Budgetrechnung.
