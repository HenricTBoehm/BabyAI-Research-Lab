# EXP-G02-F05-R02-F03-D — Local Synthetic Debian Persistence Qualification

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Bericht v0.1.0 · 24.12.2026 · Umfang der Owner-Genehmigung

**STOP / HOLD in der Vorprüfung.** Für F03-D lagen keine verbindlichen Obergrenzen für Gesamttestdauer, gleichzeitige Testprozesse und Speicherverbrauch vor. Die elf Persistenzprüfungen wurden nicht gestartet. Es gibt keinen lokalen synthetischen oder operativen Persistenz-PASS.

## 1. Lesende Vorprüfung

| Prüfpunkt | Befund |
|---|---|
| Entwicklungsbaseline | `HEAD` war `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. **137/137** Baseline-Dateien stimmten in Inhalt und Git-Modus mit dem Commit überein. Der Index entsprach der Baseline (SHA-256 `ac075b0284aa4a4d69c2acad0be3a6873f1a000f094f6ecc11f6148404f308eb`). |
| SBC-01 und ECA-01 | **54/54** SBC-01-Prüfsummen stimmten für Git-Blobs und Arbeitsdateien. Die ECA-01-Referenzcommits `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` und `97547a09ee88794bb36c8191cddf3f94238ae2be` banden denselben Tree `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`; **66/66** Pfade stimmten in Blob und Modus mit der Entwicklungsbaseline überein. |
| Historische Integrität | **42/42** historische Prüfsummeneinträge (20 Provenienz, 6 synthetische R01-Prüfungen, 12 R02-Host-, 4 R02-Launcher-Einträge); **12/12** R04-Inventareinträge und **19/19** R05-Archiveinträge. Das R05-Inventar stimmte mit seinem dokumentierten SHA-256 überein; das gebundene Roh-JSON bestätigte `request_bytes_sent=0`. **10/10** Dateien des lokalen F03-B-Privatarchivs stimmten mit dessen vorhandenem Inventar überein. Historische Journale wurden nur gehasht. |
| Kandidat | Alle **25/25** F03-B-Quelldateien und die gesondert dokumentierte Testdatei `test_f03b.py` stimmten mit den [F03-B-Bindungen](ECA-01-EXP-G02-F05-R02-F03-B-Durable-Commit-Bound-Experience-Persistence-Implementation-v0.1.0-SBC-02-Redacted-v0.1.0.md) überein. Das kanonische F03-B-Aggregat ist `09942ba3bc5148862cd5095d3d0dc3ab9f2d1d914bf17c54656750c500520bae`; auch das R04-Aggregat (24 Dateien), das rekonstruierte frühere R02-Aggregat und der Acht-Schritt-Vektor entsprachen den dokumentierten Bindungen. Kandidatenmodule wurden nicht ausgeführt. |
| Pfad und Mount | Der private Evidenzpfad wurde kanonisch aufgelöst. Die Pfadkomponenten ließen sich ohne Symlink-Folgen öffnen; kein Vorfahr war gruppen- oder weltbeschreibbar. gebundenes lokales Nutzerkonto, Modus `0700`. Debian 13.7; schreibbar eingehängtes **ext4** auf einem lokalen Blockgerät (Mountziel `/`). Die Gerätenummer des offenen Pfads stimmte mit der Blockquelle überein. Mountoptionen `rw,relatime`, Superblockoptionen `rw,errors=remount-ro`. |
| Verfügbare Ressourcen | Momentaufnahme: Freier Platz und Inodes lagen über der dokumentierten F03-B-Kapazitätsvorprüfung (16 MiB und 128 Inodes). |

Die verfügbaren Host-Ressourcen setzen keinen verbindlichen Testrahmen. Die historischen Timeouts und Kandidatenlimits betreffen andere Läufe oder einzelne Phasen und Prozesse. Sie wurden nicht als F03-D-Gesamtgrenzen übernommen. In der geprüften Genehmigung und den referenzierten Unterlagen waren keine verbindlichen F03-D-Höchstwerte für Laufzeit, gleichzeitige Prozessanzahl sowie RAM- und Evidenzspeicherverbrauch festgelegt.

Der gebundene F03-B-Quellstand setzt weiterhin `QUALIFIED_STORAGE = None` und nennt für den integrierten Einstieg den separaten Parent `exp-g02-f05-r02-f03-b-evidence`. Der Hostbefund am für F03-D genehmigten Pfad bewirkt keine Controller-Speicherbindung. Das Freigabe-Gate wurde nur im Quelltext geprüft.

## 2. Ergebnis nach Evidenzklasse

| Evidenzklasse | Ergebnis |
|---|---|
| Lokale nichtflüchtige Speicherortqualifikation | Pfad, Eigentümer, Modus, Blockgerät, ext4-Mount und verfügbare Kapazität lesend bestätigt. Die dynamische Annahme bzw. Ablehnung von Evidenzpfaden und die Synchronisationsoperationen wurden nicht geprüft. |
| Transaktionale Integrität | Nicht geprüft: synthetische Speicherung, SQLite-Commit mit gebundenem Receipt, Commit–Receipt-Unterbrechung, ungewisse oder unvollständige Evidenz, Synchronisations- und Schreibfehler, deterministischer Replay und Freigabeverweigerung bei fehlender Persistenzevidenz. |
| Prozess-Recovery | Nicht geprüft: Wiederöffnung nach regulärer Prozessbeendigung oder nach kontrolliertem Abbruch eines dedizierten Testprozesses. |
| Wiederlesbarkeit nach Systemneustart | Nicht geprüft. |
| Stromausfallsicherheit | Nicht nachgewiesen. |

## 3. Nachprüfung und Ressourcenverbrauch

- Die wiederholte lesende Integritätsprüfung bestätigte dieselben Baseline-, Index-, Kandidaten- und historischen Bindungen. Der genehmigte Evidenzbereich war vor und nach der Prüfung leer. Keine Testverzeichnisse, Datenbanken, Receipts oder Fehlerartefakte wurden angelegt; bestehende Evidenz wurde nicht überschrieben.
- **0 Persistenztestprozesse, 0 Testläufe, 0 B Testevidenz.** Es waren keine Testprozesse zu beenden. Der erfolgreich abgeschlossene lesende Vor-/Nachprüflauf benötigte **1,248 s** gemessene Laufzeit; Peak-RSS **22.380 KiB** für den Prüfprozess, **22.148 KiB** Maximum der beendeten Kindprozesse. Die RSS-Werte sind Einzelmaxima, kein aggregierter Host-Verbrauch. Ein früherer Prüfaufruf endete wegen einer zu niedrig angesetzten Sollzahl für das F03-B-Privatinventar; die korrigierte lesende Prüfung bestätigte alle zehn Einträge.
- Kein Neustart, Stromausfalltest, Learner-Start, Netzwerkzugriff, keine Exploration, integrierte R02-Sitzung, Baselineänderung oder Pilotfreigabe. Kein Commit, Push oder Merge.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
