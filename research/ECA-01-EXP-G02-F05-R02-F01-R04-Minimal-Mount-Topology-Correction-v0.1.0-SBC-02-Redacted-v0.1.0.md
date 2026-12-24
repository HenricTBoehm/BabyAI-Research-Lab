# EXP-G02-F05-R02-F01-R04 — Minimal Mount Topology Correction

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Bericht v0.1.0 · 24.12.2026 · Umfang gemäß Owner-Genehmigung vom 24.12.2026

**Statische und synthetische Verifikation: PASS. Dynamische Qualifikation: offen; EXP-G02 bleibt HOLD.** Der äußere Aufbau legt `/tmp` als leeres Verzeichnis mit Modus `0555` vor dem Read-only-Remount der Wurzel an. Bubblewrap und der Learner wurden nicht gestartet.

## 1. Baseline und historische Nachweise

- `HEAD` blieb auf `f8d73886990f3ce3647ce07046fd5f5897f92c71` (Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`). Vor und nach R04: **137/137** Baseline-Pfade in Blob und Git-Dateimodus identisch; der Git-Index entsprach dem Commit und blieb bytegleich.
- **54/54** Einträge des [SBC-01-Quellinventars](ECA-01-EXP-01-SBC-01-Source-Inventory-v0.1.0.sha256) stimmten gegen Arbeitsdateien und Git-Blobs. Die qualifizierten ECA-01-Commits `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` und `97547a09ee88794bb36c8191cddf3f94238ae2be` zeigten beide auf Tree `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`; alle **66/66** Pfade stimmten in Blob und Git-Dateimodus mit der Startup-Baseline und dem Arbeitsbaum überein.
- Alle acht Kandidatenquellen und der F05-R01-Controller-Pin entsprachen vor der Änderung dem [R01-Implementierungsbericht](ECA-01-EXP-G02-F05-R02-F01-R01-Inner-Learner-Startup-Diagnostics-Qualification-v0.2.0-SBC-02-Redacted-v0.1.0.md). Die acht Quellen samt R01-, R02- und R03-Bericht sind im privaten, SHA-256-inventarisierten Vorher-Snapshot unter `[privater Evidenzpfad]` gesichert. SHA-256 von `before.sha256`: `31b7baf6483ae68301181f606bd3a065c5dfc5fd864b72b1d6e7805d8da5d2a2`.
- Unveränderte historische Nachweise: **20/20** Einträge des früheren Provenienzinventars (darunter neun historische Fehlerartefakte), **6/6** Einträge für die drei früheren synthetischen Testprotokolle und Exitdateien, **12/12** Einträge für R02-Hostbelege und **4/4** R02-Launcherbelege stimmten gegen die bestehenden Inventare. Das historische Journal wurde nur als Datei gehasht. Der innere R02-JSON-Rohbeleg behält SHA-256 `70739a1e83478435370105c21dbd167638b406faba5116252cec62cec9c86daa`. Auch die drei Berichte im Arbeitsbaum blieben bytegleich zum Vorher-Snapshot.
- Der [R02-Einmalstartbericht](ECA-01-EXP-G02-F05-R02-F01-R02-Controlled-Inner-Learner-Startup-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md) dokumentiert Exit 1, kein inneres `READY`, null Request-Bytes und `bwrap: Failed to mount tmpfs: No such file or directory`. [R03](ECA-01-EXP-G02-F05-R02-F01-R03-Nested-Mount-Topology-and-Filesystem-Precondition-Analysis-v0.1.0-SBC-02-Redacted-v0.1.0.md) ordnet die Meldung für die geprüfte Bubblewrap-Fassung statisch dem impliziten Bootstrap-tmpfs auf `/tmp` des äußeren Dateibaums zu. Dieser Schritt liegt vor dem inneren `/scratch`-Mount. Für den älteren integrierten Fehlversuch bleibt eine gemeinsame Ursache unbelegt.

## 2. Minimaler Diff und separate R04-Quellbindungen

1. `controller.py`: In der äußeren Argumentliste, nach der bestehenden `/scratch`-Konfiguration und unmittelbar vor `--remount-ro /`, kommen genau vier Argumente hinzu: `--perms 0555 --dir /tmp`. Die vorhandene frische tmpfs-Wurzel enthält damit ein normales Verzeichnis; sie wird anschließend wie bisher read-only remountet. Laut lokaler Manpage werden Dateisystemoptionen in Argumentreihenfolge angewandt, und `--perms` gilt nur für die unmittelbar folgende Erstellungsoperation. Die geprüfte lokale Referenz ist Debian `bubblewrap 0.12.0-1~deb13u1`, SHA-256 `573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f`.
2. `controller.py`: Die gemeinsame äußere Vorprüfung kontrolliert nach der bestehenden Read-only-Prüfung mit `lstat` das feste `/tmp`: Verzeichnistyp, exakter Modus `0555`, kein eigener Eintrag im Mountinfo und keine Einträge im Verzeichnis. Fehler brechen vor der Bereitschaftsmeldung und dem Host-Handshake ab. Es gibt keinen Symlink, keinen Host-Bind und keinen zusätzlichen äußeren Mount oder Schreibbereich für `/tmp`.
3. `start_diagnostic.py`: Nur der SHA-256-Pin auf den so korrigierten Controller wechselt. Der Diff umfasst insgesamt acht Einfügungen und eine Löschung in zwei Kandidatendateien; die übrigen sechs Kandidatenquellen und ihre Bindungen gelten unverändert.

| Datei relativ zu `research/reference_models/` | Vorher (historische Bindung) | Nachher (R04-Kandidat) |
|---|---|---|
| `exp01_g02_f05_r02/controller.py` | `891a927f763925a48dedcce01eff7a132535cc7237b9009ef12f3f9be941d0b5` | `9488e33a46a29e39a092c0bc5c23925885f508cab3c874f272da6706baf8cab4` |
| `exp01_g02_f05_r02_f01_r01/start_diagnostic.py` | `af13fc5c58559041afb2a361f1ad0c70a976badb29e5a872f2ee9b000e53aa3a` | `bc739159b7a2ff93d99b291b0ed2d6a486650916bbbc94b1afb4dea0fda7d080` |

Die Pin-Prüfung akzeptiert den neuen Controller und weist den alten Controller unter dem neuen Pin ab. Diese Bindungen gelten nur für R04; die historischen Berichte und Inventare behalten ihre bisherigen Hashes.

## 3. Verifikation

Der bytegenaue Vergleich mit dem Vorher-Snapshot bestätigte ausschließlich die drei Controller-Einfügungen (Import, Vorprüfung, Argumentzeile) und den Pin-Wechsel. Der vollständige äußere Argumentvektor für `session`, `fault` und die Startdiagnostik unterscheidet sich jeweils nur durch die vier eingefügten Argumente; die Payload-Argumente blieben identisch. Damit blieben die deklarierte Mount-Reihenfolge, Read-only-Binds, Namespace- und Prozessoptionen, UID/GID, Capability-Abwurf und die Ressourcengrenzen erhalten. Der innere Launcher und sein 16-MiB-`/scratch` sind unverändert. Die äußeren seccomp-Exporte aus beiden Quellen waren bytegleich; die Filter wurden nur in temporäre Dateien exportiert. Die Limits wurden mit abgefangenen `setrlimit`-Aufrufen verglichen. Startdiagnostik, Handshake, Beobachtung, Cleanup und Freigabelogik sind quellenidentisch.

| Prüfung | Python | Ergebnis |
|---|---|---|
| R04-Quell-, Argument-, Pin-, seccomp- und Limitprüfungen; Dateisystemfixtures | 3.13.5 | **13/13**, Exit 0. Leeres echtes `0555`-Verzeichnis akzeptiert; fehlendes `/tmp` trotz ähnlich benanntem Verzeichnis, reguläre Datei, versteckter Inhalt, falscher Modus, gültiger und gebrochener Symlink, separater Read-only-Mount und beschreibbare Wurzel abgelehnt. Mountinfo und Kernelmarker waren Fixture-Daten. |
| Bestehende R02-Vertragstests (`test_r02.py`) | 3.13.5 | **15/15**, Exit 0. Protokoll und Ablehnung von Direkteinstiegen; Session-Tests verwenden ausschließlich simulierte Übergänge und temporäre Belege. |
| Bestehende Startdiagnostik-Tests (`test_diagnostics.py`) | 3.13.5 | **23/23**, Exit 0. Synthetische Prozesse für Exit, Signal, begrenzte Streams, Readiness ohne Request, Identitätsbindung, Timeouts und Cleanup. |
| Synthetische ECA-01-Analyse-Regression (`tests/test_eca01_analysis.py`) | 3.12.16 | **16/16**, Exit 0. |
| Erste R04-, R02- und Diagnostikversuche | 3.12.16 | Je Exit 1: Die lokale 3.12-Installation enthält kein `_ctypes`. R04 brach beim Import ab, R02 lieferte einen Loader-Fehler, und 22/23 Diagnostiktests bestanden (ein Importfehler). Die Wiederholung mit dem vorgesehenen Controller-Interpreter 3.13.5 umfasste alle drei Suiten. |

Alle Testläufe liefen mit einem separaten User-/Netzwerk-Namespace für die Tests, `timeout --kill-after=5s 45s`, deaktivierten Bytecode-Dateien (`-B`) und `-W error::ResourceWarning`. Der R04-Fixture-Test und sämtliche Versuchsausgaben liegen privat unter `[privater Evidenzpfad]`. Die vollständige Repository-Suite wurde nicht ausgeführt: Sie enthält Tests, die Experiment-Runs mit Lernupdates ausführen. Die abschließende Integritätsprüfung bestätigt die oben genannten Baseline-, Snapshot- und historischen Bindungen; der Whitespace-Check für den R04-Diff war sauber.

## 4. Voraussetzungen einer späteren dynamischen Qualifikation

- Separate Owner-Genehmigung für einen begrenzten Nur-Start-Lauf auf dem Zielsystem. Vor dem Lauf neue Quellbindungen, Staging-Inventare, tatsächlichen Bubblewrap-/Interpreterstand, unveränderte Hostanforderungen, pidfd-Funktion und beide Filterexporte prüfen.
- Am Zielsystem die äußere `/tmp`-Vorbedingung unter der gemounteten Read-only-Wurzel und den tatsächlichen verschachtelten Aufbau belegen. Die statische Verifikation trifft keine Aussage darüber, ob der Kernel den Bootstrap und die nachfolgenden procfs-/Bind-Mounts zulässt.
- Lebenden inneren Namespace-Init binden, bestehende Kernelmarker und abschließendes `READY` innerhalb der Fristen belegen; durchgehend null Request-Bytes. Begrenzte Streams und ursprünglichen Exitstatus vor Cleanup sichern; Launcher-Reaping, Exit der beobachteten inneren Prozesse und des äußeren Init, EOFs und fehlerfreien Cleanup nachweisen. Die Nachprüfung muss die Quell- und Staging-Inventare sowie die Beschränkung auf den vorgesehenen privaten Diagnosebeleg bestätigen.
- Bei fehlender Evidenz, Abweichung oder weiterer erforderlicher funktionaler Änderung: **STOP / HOLD**.

Kein realer Bubblewrap-Isolationslauf, Learner-Start, Netzwerkzugriff, keine Exploration, Modellaktualisierung, Pilotfreigabe oder Änderung der qualifizierten Baseline. Kein Commit, Push oder Merge.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
