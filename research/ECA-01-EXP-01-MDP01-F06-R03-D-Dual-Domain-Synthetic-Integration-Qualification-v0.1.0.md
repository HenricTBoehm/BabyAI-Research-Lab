# EXP-01-MDP01-F06-R03-D – Dual-Domain Synthetic Integration Qualification

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · 26.12.2026 · Owner · Additiver synthetischer Prüfstand gemäß F06-R02 §5 D

**FAIL / HOLD.** Ich habe die erste Belegbindung im D-Adapter zu spät angesetzt. Dadurch scheitert der reguläre Pfad bereits beim ersten Ressourcengatter nach dem Verbrauch. Ein B2-Annahmebeleg für D fehlt.

| Entscheidung | Befund |
|---|---|
| Integration A, B und C | PARTIAL |
| Synthetische Integrationsqualifikation | FAIL |
| Begrenzte tatsächliche Prozessgeburt | NOT QUALIFIED |
| Tatsächliche Kernel-Ressourcendurchsetzung | NOT QUALIFIED |
| Tatsächlicher unabhängiger Rückfallstopp | NOT QUALIFIED |
| Äußerer Zielsystemabschluss | NOT QUALIFIED |
| Debian-Zielqualifikation | BLOCKED – PACKAGE E |
| Operativer Start | BLOCKED |

EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. D endet mit der Sicherung dieses Fehlbefunds. E und SBC-07 bleiben unangetastet.

## 1. Herkunft und Eingangsprüfung

[Ausgangsinventar · Original](reference_models/exp01_mdp01_f06_r03_d/AUSGANG.sha256.original.txt) · [Prüfverfahren](reference_models/exp01_mdp01_f06_r03_d/README.md) · [Adapter · Text](reference_models/exp01_mdp01_f06_r03_d/integration.py.txt) · [Delta-Suite · Text](reference_models/exp01_mdp01_f06_r03_d/test_delta.py.txt)

Projekt-HEAD und Tree entsprechen dem dokumentierten R03-B-Stand. Versionierte Arbeitskopie und Index sauber. Das Inventar enthält alle 106 nicht ignorierten, unversionierten Eingänge mit SHA-256, davon 98 aus C-Vorbestand, sieben aus C und der eigene C-R01-Bericht. Ignorierte Bereiche privater Prüfbereich und zwei Python-Cacheverzeichnisse gehören nicht zum Git-Delta. Der private Prüfstand unter SBC-06-Lesestand war sauber, das über den Tree gebundene Inventar stimmt in elf von elf Zeilen. F06-R01 bestätigt die prospektive Entscheidung C. Eingangs- und Abschlussprüfung ausschließlich lesend für sämtliche historischen Pfade.

Projekt 8da85aec24f23af465e12bf9c15a178a7f558289 1f54fda57abf62f0b801fa7d4100093f043ddffd

SBC-06 418fe2c064857e6dff796af8427300c5512d5b50 1ac8a72911bb819d8667ac1a860c2068f5482f60

| Datei | SHA-256 |
|---|---|
| [ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md) | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` |
| [ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md) | `990df07542b63fa49b8513cf357da8825873eb16a5bcfce162e8cd4c24593793` |
| [ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md) | `4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7` |
| [ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md) | `3544dabedbc76bd4aacaca27a7d4e9c0ec22ce71b5d490e6208ad875aec10f29` |
| [ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md) | `925e487a2124196049e6c8e24942d7a876684778acdf97f0ace88f0b3f1cd1cc` |
| [ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md) | `3a15d78fcbe283fbe66b4babff998fdd770d3a8824574873d64d8357c9f3316b` |
| [ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md) | `50dd52cc1ea29c7eabea999c46229effbf4a829bfda72826d7d97bf6b4cf4ee9` |
| [ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md) | `cc5b2d80224a3e17092b1c5f10cb4df14071648a3632e2473a2b7018173ce795` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.original.txt) | `56557767e489510f9c2fe454c37dd893b3f4af496e7c9b6a84481ab54444a8a5` |
| [SHA256SUMS.delta · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.delta.original.txt) | `5658b24f3d665eec3ff354e1683ac8dac2fd4813a7563f9790de645f769e0a66` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_b/SHA256SUMS.original.txt) | `3739dc3c4eeeeb577423ef79e5d5942c47a45871486038260f0a18daa3c21997` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_c/SHA256SUMS.original.txt) | `4638527945d8853a3bbdb4323e8a46b11e12a22bb9293a6a90494711b73840cf` |
| [AUSGANG.sha256 · Original](reference_models/exp01_mdp01_f06_r03_d/AUSGANG.sha256.original.txt) | `51cd4c22eb80d2b76106aa0053f34b579a5dfbcd7ca7f78b584a227310129dc3` |
| [integration.py · Text](reference_models/exp01_mdp01_f06_r03_d/integration.py.txt) | `85ed60574e5d7a84c4d41145a2d228ba28d07ac6c627741b214671a06034b799` |
| [test_delta.py · Text](reference_models/exp01_mdp01_f06_r03_d/test_delta.py.txt) | `9724022f4ce58eeb8a1938ac73ece1f39f753f2502965d399ea4ec567a200c7f` |

Die obigen Bindungen und die in AUSGANG.sha256 enthaltenen Einzelhashes bilden zusammen mit den dort gebundenen Originalmanifesten das Quellenverzeichnis. Geprüft wurden alle 16 lokalen MDP01-Manifeste mit 256 Zeilen einschließlich A-Delta, A/B/C-Ausgangslisten mit 82/89/98 Pfaden sowie die zugehörigen Positivlisten mit 14/9/7 Pfaden. Die Tabellen von A und B mit 25 und 19 Bindungen, B01 §7 mit 42 Pfaden, B2-F01-R01 mit 34 Pfaden und sieben geordneten Sammelwerten stimmen. Dies umfasst die historischen P1-, P2-R01/R02- und SCP01-R01-Bezüge, F01-Controller und Persistenz, F02-Drahtvertrag, F03-Journal, F04-Budget und Aufsicht, R02-Bindungen, R06-Snapshot, R08-A und beide B2-Stände. Quellensiegel von B im D-Lauf vor Abschlussmanifest siehe unten. Es bindet die damals vorliegenden Modellquellen. A.PROFILE_SHA bindet die Profilbytes. Der Versuch enthält zusätzlich einmalige Identitäts-, Challenge- und Anwendungswerte. Die Prüfung verwendet keine privaten Belegbytes aus früheren Sitzungen als neue Versuchsbelege.

**Historische Evidenz.** Rechnerisch 20 + 28 + 10 = 58 dokumentierte erfolgreiche Komponentenmethoden, rein lesend. Sämtliche im C-Erstbericht und C-R01 referenzierten Provenienz-, Archivierungs-, Qualifikations- und Evidenzvorbehalte gelten einschließlich ursprünglicher Teilbefunde, Vorprüfungen und Fehlläufe weiter.

- Fünf mittelbare SBC-02-Bezüge einschließlich der früheren Fehlzuordnung lokaler Ersatzpfade. Der heutige Hashabgleich belegt die Lesefassung. Die private Übertragung und externe Archivierung bleiben offen.
- A mit rückgängig gemachter Manifestüberschreibung, Original und Nachtrag, Vorstufen 13/13 und 15/15, schließlich 20/20.
- B zuerst FAIL nach 18,797 s mit 18 OK, neun ERROR und einem FAIL durch die getrennte Snapshot-Bindung. Korrigierte Fassung nach Sonderfreigabe 28/28.
- C ursprünglich FAIL/HOLD, 1,826 s, sechs OK, ein ERROR, drei offen. Die vorgeschriebene Maske 077 fehlte, 0002 wurde geerbt. Der damalige Modus 0664 bleibt eine Ableitung. C-R01 bestätigt separat 10/10 in 25,172 s mit gemessenen Modi und 0077.
- C1 beschränkt sich auf das Zeitfenster der letzten Evidenzkontinuität. Keine Erweiterung auf Ressourcen, Stop, Journal, Publikation, Replay oder Cleanup. Alle weiteren B2-Anforderungen einschließlich der Verwahrungsprüfung gelten fort.

## 2. Prüfgrenze und Schnittstellen

D.Session spezialisiert C.Candidate mit dem seriellen Übergabehaken von B.Attempt. C prüft zuerst die A-Spur und seine Geburtsevidenz. D bindet die ursprünglichen Objekte und Digests und beobachtet die bestehenden Phasen. Der Adapter führt ein Vergleichskonto für die unveränderten B-Schreibplätze und den Abgleich von Update, Modellstand und Checkpoint. Der ursprüngliche B-Pfad behält die Zulassung, F04-Reservierung, F01-Fixture, F02-Nachrichten, Commit-Freigabe, F03-Persistenz sowie die R08-A/B2-Prüfungen. D verwendet C.Interlock und den gehaltenen W-Bezug. Der Terminalnachweis führt über B.decision, den externen Wait und das B2-Inventar. Die Störungen existieren nur im lokalen Testtreiber.

Die genehmigte B-Fixture setzt acht feste Beobachtungspaare, 16 Starts und einen Updatevorgang pro verifiziertem Commit voraus. Die Einmaligkeit bezieht sich auf den jeweiligen Commit. Der erste Präfix sollte genau einen Modellschritt mit Replay demonstrieren. B erzwingt alle acht vor der synthetischen B2-Annahme. Eine B2-Annahme mit insgesamt nur einer Modellaktualisierung ist über diese Schnittstelle nicht darstellbar. Der Fehler trat vor dem ersten Schritt auf. Die gesamte positive Kette bleibt offen.

Profil C aus A. A sechs Tasks einschließlich Threads, 128 MiB und 25 %, davon Steuerung 5/96/15 und Rückfall 1/32/10. W 5/256/75. Gesamt 11/384/100, Swap, Zswap und Burst null. VA in A 128, je W-Host 256 und F02 128 MiB, insgesamt maximal 2048 MiB. Höchstens 128 MiB Schreibvolumen inklusive sechs MiB Sperrreserve, SQLite 64 MiB. Ein offener Austausch, Rahmen 2048 Byte, Transport 7170 Byte je Start. Äußere Grenzen 32 Schritte und 64 Starts, festes engeres B-Profil und sämtliche historischen Teilgrenzen weiter bindend. Gemeinsames BOOTTIME-t0, Arbeit 120 s inklusive Nachaudit, Schluss 60 s, absolut 180 s. Frühester Anlass a, D=min(a+60 s,t0+180 s), bei Resten Eskalation spätestens D−5 s. Alle Werte sind Vertragsvorgaben. Aus dem abgebrochenen Lauf lässt sich keine reale Einhaltung ableiten.

## 3. Vorbereitung und einmaliger Lauf

Vorprüfung von Quellstand, Imports, CPython 3.12.16 -ISB, SQLite 3.46.1, acht festen Fixture-Paaren, R06-Inventar und Snapshot, gemeinsamem R08-A/B2-Namensraum, Eigentümer, tmpfs, freiem Platz und Inodes. Der erste Vorbereitungsblock stoppte bei meiner falschen Zählkonstante 14. Es war noch keine Testmethode gestartet. Der Namensabgleich wurde vor dem Lauf auf die 13 im Kandidaten enthaltenen Methoden festgelegt. Bei der statischen Prüfung wurde auch berücksichtigt, dass beim Prepare bereits eine Vorschlagsnachricht übergeben ist. Die Vorprüfung bestätigte die exakte Auswahl vor der Ausführung.

Effektive umask 0077 in der Subshell und im Interpreter. Private leere Fixture und logs jeweils 0700, reguläre Probe aus B2 append 0600, eigener UID und ein Link. R06-Snapshot erfolgreich. Mindestens 64 MiB und 1024 Inodes. Linux-tmpfs, serielle Ausführung, 115 s Außenlimit mit 3 s Tötungsnachfrist, 108 s CPU-Softlimit, 384 MiB VA für den einzelnen Prüftreiber, 128 Deskriptoren, 8192 KiB Dateigrenze, keine Core-Dumps. Diese Shellgrenzen belegen keine A/W-Wirkung.

Genau ein selektiver D-Lauf mit failfast=True. Keine historische Regression oder Wiederholung. **13 ausgewählt, 3 begonnen, 2 OK, 1 ERROR, 0 Assertion-Fehlschläge, 10 nicht ausgeführt. Exit 1, unittest 2,056 s.** Kein Timeout, keine unerwartete Annahme. Der Abbruch verhindert Aussagen zu Persistenz und Replay.

| Methode | Kriterium und Vektoren | Befund |
|---|---|---|
| test_binding | A/B/C-Versuch, Identität, Generation, Profil, Quelle, Stop-Ursprung und B-Uhr. Sieben Abweichungen vor Versuchseintrag und Session, dauerhafte Sperre | OK |
| test_birth_boundary | Ausweichzweig, Zielplatzierung fehlt, Anfangsabbild ungeprüft. Drei Sperren vor Arbeitsfreigabe | OK |
| test_chain | Gemeinsames Profil und Domänen, Verbrauch, Geburt, Reservierung, serielle W-Leerheit und Audit vor Publikation, Commit, ein Update je Commit, Modellabdruck, Checkpointbytes, Replay, alle Waits, Freigaben, EOF, äußerer Zeuge und B2-Nachprüfung | ERROR in admit vor storage |
| test_closed_target | operative Aktivierung gesperrt | offen |
| test_closure | letzter Wait, EOF-Leck, fehlendes Reaping, Resttask, ungesicherter Außenbeleg und Beobachter-Wait trotz vermeintlicher Leerheit | offen |
| test_commit_boundary | Stop nach Commit vor Update, falsches Receipt, nichtkanonische Journalbytes im Leseweg, fehlender Sync und UUID als Manifestdigest | offen |
| test_confirmation | geändertes Inventar nach Antwort, erneute Prüfung, Entscheidung gesperrt | offen |
| test_deadline | Arbeitsfrist beim Sendegatter und verriegelter Stopp | offen |
| test_duplicate | erneuter Update-Antrag für Commit eins, keine zweite Übertragung | offen |
| test_independent_stop | Koordinatorverlust bei fünf W-Tasks und gehaltenem Rückfallblatt, keine Helfergeburt, defekter Kanal, frühester Trigger, D−5 exakt und +1 ns, Leere D und D+1 ns | offen |
| test_once | Doppelverbrauch, Sperre für dieselbe Instanz und denselben Wurzelpfad | offen |
| test_prefix | fehlender Checkpoint im Lesepfad nach erster Aktualisierung blockiert Dispatch zwei | offen |
| test_reservation | zusätzliche Schreiblast, fehlende Vorabdeckung, SQLite-Erschöpfung, veränderte Teilreserve und Startsaldo | offen |

## 4. Fehlerursache und Beweissicherung

In integration.py:42–45 initialisiere ich self.slots erst beim Ereignis reserve-storage. Die folgende Prüfung greift bereits bei der ersten früheren Phase darauf zu. B continuity.py:234–248 legt cap, sql_left und reserved vorab fest, verzeichnet den Einmalverbrauch, ruft advance("writer") und danach gate("reserve-storage") auf. Das erste Phasengatter führte so zu AttributeError für das fehlende Attribut slots. Die Reservierung selbst war in B bereits gesetzt. Meine D-Beobachtung setzte zu spät ein. Ein künftiger Korrekturstand müsste den Vergleich schon vor dem ersten Phasengatter an die genehmigte Reservierung binden. Bis dahin bleibt der getestete D-Stand eingefroren. Eine Änderung von A, B oder C ist aus dem Befund nicht ableitbar.

Weder F01-Sitzung noch Commit, Modellupdate, Replay oder Annahme wurden im positiven Fall erreicht. Die zwei erfolgreichen Negativmethoden betreffen ausschließlich die frühe Sperre. Sämtliche weiteren Vektoren bleiben unqualifiziert.

Vor Cleanup der Fehlerfixture wurden Traceback, Ergebnis, Modi, Eigentümer, Linkzahlen, Größen und Hashes privat auf tmpfs außerhalb von Git dokumentiert. Root und logs jeweils 0700, attempt und hold jeweils 103 Byte sowie die Owner-Datei 2671 Byte, alle drei regulär 0600, gleicher Eigentümer und ein Link. Kein Entscheidungsbeleg. Das private Protokoll und die Beobachtungsdatei haben 0600 im Verzeichnis 0700. Die Rohdaten der Fehlerfixture bleiben privat und flüchtig. Es gibt keine Langzeitarchivierungszusage.

Prüfprotokoll SHA-256 `3b638ef0c8aa0ec77fe0733956ce60c1d2e18646a43deb153f3e4e07c7c2a456`. Privates Metadateninventar `76c8873964300ac8198f844309f13ff8df62fe6c6ca86216b42192215d287702`. Quellensiegel B `6d7060119bc8c4f3f50fdf68704287ef85b70c61317e0dd655efa4f6489d9dd6`.

## 5. Gemeinsame Plattformblocker und Voraussetzungen für E

| Übergang | Offene Belegquelle und Sperrgrund |
|---|---|
| G0–G1 | Vor t0 zuständiger Hostzeuge, Boot-, Objekt- und Vorfahrenbindung, wirksame Controller beider Domänen, Generation und belegte Eigenrechte. Effektive Quoten, 11 Plätze, Speicherreserve, CPU, Belastung und getrennte OOM-Wirkung offen. Historische P2-R01/R02 und SCP01-R01 lassen die Ausweichplatzierung ungeklärt. |
| G2–G4 | Tatsächliche direkte Erstgeburt aller Entry-, Capture- und Aufsichtszweige, Bildherkunft, Soft-/Hard-VA ab Erstabbild, Elternidentität, PTY, FD-Isolation, Verbrauch und gemeinsamer Uhrursprung. Fehlende atomare Sperre bei gleichzeitigem Widerruf, Dispatch und Update. |
| G5–G6 | Direkte W-Zuordnung vor Ausführung, F04-Writer-Erbe, Loader-, Setup- und F02-Helferbilanz, Filter, Rechte und VA bei Bildwechsel, echte Transport- und Dateikonten. Physische Journal-, Sync-, Checkpoint- und Replay-Evidenz sowie echte Mount-Herkunft offen. Der B-Adapter verwendet den Gerätewert als synthetischen Mountbezug. |
| G7–G8 | Separater Rückfall unter Last, Koordinatorverlust und blockierter I/O mit vorgehaltenem Gruppenrecht, Zustellung und D−5-Eskalation. Tatsächliche rekursive W-Leerheit, Exitstatus, Reaping, EOF, Zähler und exklusive Audit-/Publikationsplätze fehlen. |
| G9–G10 | Unabhängiger letzter Reaper und Außenübernahme vor Rückzug des Rückfalls, letzter A-Wait, FD-Schluss, Schlusszähler, vollständiger objektgebundener Abbau samt Rücklesung, Journalerhalt, dauerhafte B2-Evidenz und fristgerechte Beendigung offen. |

Für E fehlen die erfolgreiche, separat freizugebende D-Korrekturqualifikation, alle unabhängigen Belege aus F06-R02 §4, der begrenzte Zielvertrag für alle Startzweige und Nachweisquellen sowie die gesonderte Owner-Entscheidung. Alle E-Zugänge bleiben gesperrt. Kein Lernprozess, kein F04-Zielabschluss, keine Exploration, kein Pilot und keine Baselineänderung. Die Fehlerbeobachtung gilt ausschließlich für diesen synthetischen Adapter.
