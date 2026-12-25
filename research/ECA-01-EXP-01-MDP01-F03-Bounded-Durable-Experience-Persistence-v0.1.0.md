# EXP-01-MDP01-F03 — Bounded Durable Experience Persistence v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

**Stand: 25.12.2026 · Owner-Genehmigung: isolierte Entwicklung und feste synthetische Persistenzqualifikation**

| Entscheidung | Ergebnis |
|---|---|
| F03 IMPLEMENTATION | **COMPLETE** für den genehmigten synthetischen Umfang |
| SYNTHETIC QUALIFICATION | **PASS** — T01–T18 und integrierter Acht-Schritt-Test |
| LOCAL EXT4 PERSISTENCE QUALIFICATION | **PASS** — konsistente lokale Artefakte, beobachtete Sync-Operationen und Wiederlesbarkeit nach Prozessende auf dem geprüften ext4-Mount |
| COMMIT-BOUND MODEL CONTINUITY | **PASS** — acht exakt rekonstruierte Zustände; jedes Update an einen verifizierten Commit gebunden |
| WHOLE-SESSION RESOURCE ENFORCEMENT | **OFFEN — MDP01-F04**; logische Ausgabegrenzen und Einzelprozess-/Dateigrenzen sind hier geprüft |
| EXPLORATION AUTHORIZATION | **NOT AUTHORIZED** |

## Quellen und Ausgangsstand

| Baseline | Commit | Verifizierter Tree | Inventar |
|---|---|---|---:|
| SBC-01 | `f8d73886990f3ce3647ce07046fd5f5897f92c71` | `906b7d1364c4eed9a5bce6b21845c286f358d134` | 54/54 |
| SBC-02 | `a392ae13df3472d629600e30764a3b7a30107193` | `e714e613d84c3e300d627ab89ac7853d454641ee` | 40/40 |

Das MDP01-Mindestprofil v0.1.0 und die vorhandenen F01-/F02-Berichte mit
Quellmanifesten wurden geprüft. Sie dokumentieren F01 **24/24**, F02 **16/16**,
historische Offline-Regression **129/129** und Debian-Isolationsintegration
**PASS**. Beide ursprünglichen Quellmanifeste verifizieren unverändert;
auch das lokale historische F05-Inventar (31/31) und die vier im
R02-F03-B-Bericht gebundenen Kandidaten-/Testquellen stimmen. Die
Vorfahrkette SBC-01 → SBC-02 → HEAD wurde gegen Git-Blobs und die
vorhandenen Inventare geprüft. Das [F03-Quellmanifest](reference_models/exp01_mdp01_f03/SHA256SUMS)
bindet 64 Dateien; SHA-256
`ac3efd44090b428673dfef04765c08d40e28b39b89be5113a42fe8aa5bc69ff5`.

F03 verwendet das G01-F02-Schema, Transaktionen, Receipt-Format und
read-only Audit. Das Controller-Gate bewahrt G02-F03-Commit-Bound-Learning.
Die F01-Implementierung übernimmt die G02-F04-A/B-Veröffentlichung und den
exakten Replay. R02-F03-B liefert die Descriptor-, Mount- und Privatheitschecks.
F02s unveränderter Prozessadapter und die Debian-Isolationskette dienen
ausschließlich dem integrierten F02-Vektor. Die Komponentenfälle nutzen ein
reines Vertragsdouble für den Byteendpunkt.

## Speicher und Synchronisation

Debian 13.7 x86-64, Linux `6.12.122+deb13-amd64`, System-CPython 3.13.5,
SQLite **3.46.1**, Bubblewrap 0.12.0, util-linux `unshare` 2.41.5. Vor Verzeichnisanlage: kanonischer privater passwd-Home-Parent, Modus `0700`,
Schreib-/Suchrecht und ausreichender Platz und Inodes beim erfolgreichen Suite-Preflight.
Geprüft wurde ein lokaler ext4-Mount auf nicht entfernbarer NVMe. Pfadkomponenten wurden ohne Symlinks
geöffnet, Eigentümer und Schreibpfade geprüft sowie Geräte-, Mount- und
Descriptorbindung abgeglichen. Der getrennte historische R02-Bereich wurde
als Ziel abgewiesen. Jeder Fall hat ein exklusives neues Verzeichnis.

| SQLite-Einstellung | Beobachteter Wert |
|---|---|
| Python-Verbindungsmodus | `isolation_level=None`, `LEGACY_TRANSACTION_CONTROL`, explizite SQL-Grenzen |
| Journal und Synchronisation | `journal_mode=DELETE`, `synchronous=EXTRA` (=3) |
| DB-Seiten | `page_size=4096`, `max_page_count=32` nach festem Schema-Bootstrap |
| Sonstige Writer-Einstellungen | `temp_store=MEMORY`, `locking_mode=NORMAL`, `busy_timeout=0`, `trusted_schema=OFF` |
| Leser | frische immutable `mode=ro`-Verbindungen, `query_only=ON`, keine Recovery; Audit verweigert Sidecars und Pending |

Der Controller bindet Vorhersage und Modell an ein readback-geprüftes
Intent-Dokument, übernimmt dann das feste Outcome und sichert Pending.
Der Trace in T01 zeigt dreimal `BEGIN IMMEDIATE` → `COMMIT`: Pending,
Erfahrungszeile und Pending-Löschung. Dazwischen liegt die separate,
exklusive Receipt-Veröffentlichung mit Datei- und Verzeichnis-`fsync`.
`EXTRA` bindet bei DELETE auch die Synchronisation des Journalverzeichnisses
nach dem Unlink des Rollback-Journals ein. Der Controller synchronisiert
zusätzlich DB, Receipt, Receipt-Verzeichnis, Journalverzeichnis und
Sitzungswurzel über geprüfte Deskriptoren. Erst danach bestätigen der
CommitGate-Audit und die zusätzliche F02-Prüfung am Prozessübergang
Intent, Head und Receipt. Der F02-Worker sieht nur Frame und Modellzellen,
ohne Zugriff auf Laufartefakte.

Der Checkpoint wird über eine exklusive Pending-Datei geschrieben,
synchronisiert, mit einem Hardlink ohne Überschreibung veröffentlicht,
vom Pending-Namen gelöst und im Verzeichnis synchronisiert. Readback und
Replay prüfen den vollständigen Checkpoint mit Head-Bindung, bevor der
Controller den nächsten Schritt freigibt. F03-Manifest und Terminalbeleg
binden Version, Quellen, Sitzung, SQLite-Einstellungen, Head und
Checkpoint. SQLite-Transaktion, Receipt und Checkpoint sind getrennte
Publikationsgrenzen. Ein Fehler versetzt die Sitzung dauerhaft in HOLD; vorhandene Teilbelege bleiben
erhalten. Ohne belastbaren Terminalanker gibt es keinen erfolgreichen
gebundenen Replay; auch mit Anker gibt es keinen Writer-Reopen.

## Synthetische Prüfmatrix

| ID | Ergebnis | Beobachtung |
|---|---|---|
| T01 | PASS | Reale SQLite-Transaktionen auf ext4; SQL-Trace und effektive PRAGMAs. |
| T02 | PASS | Eine Erfahrungszeile, leeres Pending, passendes Receipt und Head; kein Sidecar. |
| T03 | PASS | Kind schließt und beendet sich mit Exit 0; Parent öffnet lesend mit vorher über Pipe erhaltenem Terminalanker und rekonstruiert denselben Fingerprint. |
| T04 | PASS | Ausbleibender DB-Commit simuliert; null Zeilen, fehlendes Receipt, kein Update-Aufruf. |
| T05 | PASS | Eigenes Kind beendet sich vor dem Erfahrungscommit mit Exit 73; null Erfahrungszeilen, Pending und Rollback-Sidecar bleiben, Audit verweigert. |
| T06 | PASS | Eigenes Kind beendet sich nach dem DB-Commit und vor Receipt-Publikation mit Exit 73; eine Zeile, Pending, kein Receipt, kein Checkpoint, Audit verweigert. |
| T07 | PASS | Ein manipuliertes Receipt wird beim unabhängigen Audit vor dem Update abgewiesen. |
| T08 | PASS | Injizierter Abbruch am F02-Update-Gate; gültiges Receipt, kein Update am Endpunkt und kein Checkpoint. |
| T09 | PASS | Injizierter Abbruch vor dem Checkpoint-Hardlink; ein Update errechnet, synchronisierter Checkpoint-Pending-Beleg, kein veröffentlichter Checkpoint, null akzeptierte Schritte. |
| T10 | PASS | Abweichender erwarteter Head sperrt das Update. |
| T11 | PASS | Exakter Ein-Schritt-Replay; erste Zelle `(2,1,1)` mit Verlust `2/3`, acht andere Zellen unverändert. |
| T12 | PASS | Abgebrochene Sitzung hat ein konsistentes Journalpräfix; gebundener Abschluss-Replay verweigert. |
| T13 | PASS | Resume, operativer Start und erneuter Writer am belegten Pfad verweigert. |
| T14 | PASS | Doppelter Update-Request vor Checkpoint durch F02-Sequenzbindung abgelehnt; exakt ein Update am Endpunkt. |
| T15 | PASS | Echte Symlink-Umleitung und der unzulässige R02-Geschwisterpfad verweigert. |
| T16 | PASS | Ein Byte über dem Intent-Limit und ein nicht registrierter Dateiname vor dem Schreiben zurückgewiesen. |
| T17 | PASS | `EIO` am zusätzlichen Commit-Sync injiziert; Commit und Receipt lesbar, trotzdem HOLD und kein Update. |
| T18 | PASS | `ENOSPC` auf den Erfahrungs-Receipt-Pfad beschränkt injiziert; sieben Teilbytes, DB-Zeile, Pending, Intent und gebundener geschlossener HOLD-Beleg mit Fehlernummer erhalten. Kein Update und kein Replay. |

T05/T06 wurden mit `immutable=1` forensisch gelesen, ohne den ggf. vorhandenen
Rollback-Sidecar zu verarbeiten. Das ist keine Recovery oder Annahme eines
vollständig geschlossenen Journals.

## Integrierter Acht-Schritt-Test

16 serielle isolierte F02-Starts, je acht Vorhersagen und Updates mit
CPython 3.12.16 als getrenntem Namespace-Init. Beobachtet: je ein `bwrap`
und ein Learner mit je einem Thread, 32 pidfd-Reaping-Nachweise, 16 leere
Launchergruppen, EOF auf beiden Ausgabepipes und Exit 0 je Start. Die
gespeicherten Prozessberichte wurden gegen die gespeicherten Requests und
Antworten geprüft. Durchsatz des festen Tests: 15.764 Eingabe- und
27.189 Ausgabebytes (ohne Stderr-Daten); maximal 297 ms je Austausch
einschließlich Prozess-Cleanup.

Nach Writer-Close rekonstruiert der reine Leser alle acht Erfahrungen und
Checkpoints. Die unveränderte F01-Referenz mit gleicher Bindung erzeugt
dieselben Intents, Receipts und acht bytegleiche Checkpoints.
Nach Ende des F03-Controllerprozesses bestätigte ein separater
read-only-Aufruf denselben terminalgebundenen Acht-Schritt-Endzustand.

| Endanker | Wert |
|---|---|
| Journal-Head | `aea6e7c15d573a0ed98d106835c0d5d8d33e04c45a2e83352976d7b1f3054316` |
| Modell-Fingerprint | `fa05dddeb442cc3e49903925fc8c408f80ec90b34b16322b038862a606652240` |
| Checkpoint 8 SHA-256 | `4005c4d27441de6c8e7c0f6744ac0935c3f86c8cf541da3411726103245638c8` |
| Terminalbeleg SHA-256 | `653a398d8110d49f4c40b212fe1c467de05e3dac765e3fa474906fcd6e2eb5e2` |

Der Endzustand enthält in der unveränderten Modellreihenfolge:

| Zelle | Zählwerte | Exakte Verlusthistorie |
|---:|---|---|
| 1 | `(3,1,1)` | `2/3, 3/8` |
| 2 | `(1,3,1)` | `2/3, 3/8` |
| 3 | `(2,1,1)` | `2/3` |
| 4 | `(1,2,1)` | `2/3` |
| 5 | `(2,1,1)` | `2/3` |
| 6 | `(1,2,1)` | `2/3` |
| 7–9 | je `(1,1,1)` | leer |

## Ressourcen, Evidenz und Geltung

Das [vorab festgelegte Profil und die Debian-Kommandos](reference_models/exp01_mdp01_f03/README.md)
begrenzten die Suite auf 18 Fälle plus einen integrierten Fall und
höchstens 33 Erfahrungszeilen einschließlich Referenz; tatsächlich blieben
29 Zeilen erhalten. Maximal 128 KiB pro SQLite-Datei einschließlich
separatem Rollback-Dateicap, bis 414.720 Byte pro Sitzung auf den
beschriebenen Schreibpfaden. Stage: 189 Dateien, 48.667.786 Byte, SHA-256
`cf19dc70a5ed702a47b8fc0cbc750a4b60a47f2feebff01ba7d02fbf372eb7ec`.
Stage und Filter vollständig entfernt. Erhaltener logischer Umfang des
maßgeblichen Laufs: 601.015 Byte in 210 regulären Dateien. Laufzeit 8,958 s,
Exit 0. Limits sind controllerseitige logische Grenzen und Kernel-Limits
pro Datei bzw. Prozess; weder eine Dateisystemquote noch ein sitzungsweiter
Nachweis für transiente Bootstrap-Tasks und Ressourcen.

Die Rohbelege liegen privat außerhalb von Git. Maßgeblicher Suite-Ordner:
privater F03-Suite-Beleg im genehmigten Parent,
`accepted.json` SHA-256 `4ff03aaed6960b75269d8219a123ba0ee6efc1ad1b45cf036563eab1ad35e8e8`.
Alle darin aufgeführten 20 Berichtsdateien wurden nachgehasht. Zwei frühe
Serien stoppten mit Exit 2 in T18; zuerst traf sein Fault-Hook den Intent,
danach zusätzlich den Fehlerbeleg. Der Hook wird jetzt ausschließlich
während der angezielten Receipt-Publikation installiert. Beide frühen
Serien und ihre Fehlerbelege bleiben in ihren eigenen Verzeichnissen.
Die korrigierte Fassung lief separat und ohne automatische Wiederholung.

| Eigenschaft | Nachweis |
|---|---|
| Konsistente persistente Dateiartefakte | **PASS** für vollständige Sitzungen; Teilübergänge separat dokumentiert. |
| Wiederlesbarkeit nach Prozessende | **PASS** in T03 und separat für die Acht-Schritt-Sitzung. |
| Prozessunterbrechung | **PASS** an den beiden real ausgeführten `_exit(73)`-Grenzen. T07–T10 und T17–T18 sind gezielte Injektionen. |
| Wiederlesbarkeit nach Systemneustart | **NICHT GEPRÜFT** |
| Tatsächliche Stromausfallsicherheit | **NICHT GEPRÜFT** |

Die Aussage gilt für die feste lokale Debian-/ext4-Konfiguration, den
privaten, exklusiv genutzten Host-Pfad und die beobachteten SQLite- und
Dateisystem-Synchronisationsoperationen. Sie wird nicht auf F03-D, R02
oder unabhängige wissenschaftliche Custody übertragen.

## Abschlussprüfung

Die unveränderten Offline-Suites unter CPython 3.12.16 bestanden: F01
**24/24** (2,325 s), F02 **16/16** (2,153 s) und Repo-Regression **129/129**
(129,496 s), jeweils Exit 0. Der erste separate Repo-Regressionsaufruf
erreichte den zu kurzen 45-s-Watchdog (Exit 124); der vollständige
Abschlusslauf wurde manuell mit 300 s begrenzt. Ohne das explizite
synthetische Argument verweigerte der F03-Einstieg den Start mit Exit 2.

Die vorhandenen Git-Quellbindungen, historischer Kandidat, Index und
getrackte Dateien blieben unverändert. Neu sind nur die Dateien unter
`research/reference_models/exp01_mdp01_f03/` und dieser Bericht.
Keine Systemkonfigurationsänderung, kein Netzwerkzugriff, kein Neustart,
kein Stromausfalltest, kein Commit, Push, Merge, W0-Lauf oder Pilot-Seed.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
