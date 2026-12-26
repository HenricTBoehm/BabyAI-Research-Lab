# EXP-01-MDP01-F06-R03-C-R01 – Controlled Synthetic Requalification

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

Owner · gesonderte Freigabe zur einmaligen Prüfung des bestehenden Kandidaten

**Gezielte synthetische Requalifikation PASS.** Ein vollständiger Lauf, 10/10 OK in 25,172 s, Exit 0, keine Fehler, Fehlschläge, Auslassungen oder Wiederholungen. Das Ergebnis gilt für den festgelegten Paket-C-Datenpfad mit privatem tmpfs und isoliertem B-Adapter. Der Implementierungsstand des C-Erstberichts bleibt historisch PARTIAL. Die zuvor fehlende synthetische B2-Übergabe und die drei offenen Methoden sind jetzt für diese Fixture bestätigt.

## Unveränderter Prüfgegenstand

[Erstbericht](ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md) · [Manifest · Original](reference_models/exp01_mdp01_f06_r03_c/SHA256SUMS.original.txt) · [Verfahren](reference_models/exp01_mdp01_f06_r03_c/README.md)

Historisch **FAIL/HOLD**, 1,826 s, sechs OK, ein ERROR bei test_handoff, drei offen. Damals fehlte die aus B vorgeschriebene umask 077. Geerbt wurde 0002. R06 meldete unsafe evidence file. 0664 war eine Ableitung aus dem Erzeugungspfad. Der damalige Dateimodus bleibt unbeobachtet. Der heutige Lauf kann ihn rückwirkend nicht feststellen. Alle Herkunfts-, Archivierungs-, Evidenz- und Qualifikationsvorbehalte des Ausgangsberichts einschließlich früherer Fehlläufe gelten fort.

C-Manifest SHA-256 4638527945d8853a3bbdb4323e8a46b11e12a22bb9293a6a90494711b73840cf. Erstbericht 50dd52cc1ea29c7eabea999c46229effbf4a829bfda72826d7d97bf6b4cf4ee9. Implementierung 372be4bd340732e2c55f21bfd668eca4a7921634d352d7b329d2bea8cb8d3d48. Tests 9a5cc9ff9b0c84a6646554cc5ae720496bd9c0c7cb51053ca8e0e58a2801b5a7.

Vorab erneut bestätigt wurden Projekt-HEAD und Tree, sauberer privater SBC-06-Stand einschließlich Commit, Tree und 11 Inventarpfaden, F06-R02-Digest, alle 16 lokalen MDP01-Manifeste einschließlich A-Delta mit 256 Zeilen, die drei Ausgangsinventare mit 82, 89 und 98 Einträgen und die Positivlisten mit 14, 9 und 7 Pfaden. Die 105 nicht ignorierten unversionierten Eingangspfade entsprechen exakt dem C-Inventar plus C-Liste. B01 42 Pfade, B2-R01 34 Pfade und sieben Sammelwerte, A 25 und B 19 Einzelbindungen stimmen. Historische Tests wurden ausschließlich anhand ihrer Berichte geprüft.

## Vorbedingungen und Beobachtung

Isolierte Prüfung mit umask 077, Kontrolle von Shell und Prozessstatus im isolierten Interpreter vor Probe und im Testprozess. Jeweils 0077. CPython 3.12.16 -ISB, Assertions aktiv, SQLite 3.46.1, Standardbibliothek, F01-Quellprüfung und acht feste Eingaben, B-Offlineadapter mit R06 snapshot_file und audit_inventory, gemeinsamer R08-A/B2-Namensraum und acht Profilphasen geprüft. Zehn C-Methoden vorab gezählt. privater temporärer Bereich mit geprüfter Mindestkapazität von 64 MiB und 1.024 freien Inodes. Keine operative Treiberinitialisierung.

Vorprobe in leerer privater Fixture mit originalem B2 append und anschließendem R06-Snapshot über den vorhandenen B-Adapter. Root und logs jeweils 0700, synthetic.json 0600, regulär, eigener UID, Linkzahl eins, erfolgreiche Rücklesung unter 4096 Byte. Der historische Offlineadapter verwendet st_dev als synthetischen Mountbezug. Reale Mountidentität bleibt offen.

Ein gezielter Einzelaufruf mit Abbruch beim ersten Fehler. Ausschließlich lesende Python-Profilbeobachtung der Rückgaben und der Modi vor TemporaryDirectory.cleanup. Privates Protokoll außerhalb von Git in tmpfs mit 0700/0600. Keine Fixture-Inhalte im Bericht. Die Laufzeit enthält Beobachtungsaufwand.

Beim Handoff erfasste R06 für synthetic.json 1942 Bytes, 0600, eigene UID und einen Link. Die Prüfung lieferte einen Snapshot. Vor Cleanup im positiven Fall 11 Verzeichnisse mit 0700 und 57 reguläre Dateien mit 0600. In den fünf Unterbrechungsfällen jeweils Verzeichnisse/Dateien 1/1, 2/3, 5/6, 5/8 und 5/8 mit denselben Modi. Die erwarteten HOLD-Antworten auf injizierte Stopps und Wiederverwendung gehören zu den bestandenen Negativprüfungen.

## Methodenbefund

| C-Methode | Prüfumfang | R01 |
|---|---|---|
| test_birth | Geburtsspur und volle Doppelbelegung | OK |
| test_blocked | Aktivierungssperre | OK |
| test_capacity | Ressourcen, Generation und Zeitanker | OK |
| test_earliest | frühester Stopp und absolute Frist | OK |
| test_fallback | Rückfall, Zustellung, Eskalation und Leerzeit | OK |
| test_gate | Zweig, Bild, Reservierung, Rechte und Halter | OK |
| test_handoff | vollständige synthetische Übergabe, acht Updates, B2-Review und Verbrauchssperre | OK |
| test_interrupted | Sperre an fünf Übergängen, keine Folgeupdates oder Entscheidung | OK |
| test_member | Anfangsabbild, Elternbindung, Domäne und Vererbung | OK |
| test_wait | Exit, Reaping, EOF, Leerheit und äußerer Beleg | OK |

## Reichweite

Der Befund umfasst die vorhandenen synthetischen Vektoren. Die Störungsprüfung läuft separat vom positiven B2-Pfad. C1 bleibt auf den historisch akzeptierten letzten Evidenzübergang beschränkt. Sämtliche Plattformblocker G0–G10 des Erstberichts gelten fort. Tatsächliche begrenzte Prozessgeburt, unabhängiger Rückfallstopp und äußerer Zielsystemabschluss jeweils NOT QUALIFIED. Synthetische Integrationsqualifikation OPEN – PACKAGE D. Debian-Zielqualifikation BLOCKED – PACKAGE E. Operativer Start BLOCKED.

EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. Ende mit C-R01.
