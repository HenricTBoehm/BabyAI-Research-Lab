# EXP-G02-F05-R02-F01-R05 — Corrected Inner Learner Startup Qualification

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Bericht v0.1.0 · 24.12.2026 · Umfang gemäß Owner-Genehmigung vom 24.12.2026

**PASS — einmalige Nur-Start-Qualifikation.** Die äußere Vorprüfung für `/tmp` bestand. Der innere Learner wurde als lebender PID-Namespace-Init per pidfd gebunden und lieferte alle 29 R01-Prüfmarker, den R01-Abschlussmarker und `G02-F02 READY`. Es wurden null Request-Bytes gesendet. Der kontrollierte Cleanup ist bestätigt. Die Einmal-Autorisierung ist verbraucht; es gab keine Wiederholung.

## 1. Vorprüfung

- `HEAD` entsprach `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. Alle **137/137** Baseline-Pfade waren in Blob und Git-Dateimodus identisch. **54/54 SBC-01-Prüfsummen** stimmten gegen Git-Blobs und Arbeitsdateien. Die beiden qualifizierten ECA-01-Referenzcommits (`32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485`, `97547a09ee88794bb36c8191cddf3f94238ae2be`) banden denselben Tree `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`; **66/66** Pfade stimmten in Blob und Modus überein.
- **42/42** historische Prüfsummeneinträge stimmten gegen ihre bestehenden Inventare: 20 Provenienz-, sechs synthetische R01-, zwölf R02-Host- und vier R02-Launcher-Einträge. Das historische Journal wurde nur als Datei gehasht.
- Die acht Kandidatenquellen, vier vorherigen Berichte und der F05-R01-Controller-Pin stimmten mit den dokumentierten Bindungen überein. Neu gebundene Quellen gemäß [R04](ECA-01-EXP-G02-F05-R02-F01-R04-Minimal-Mount-Topology-Correction-v0.1.0-SBC-02-Redacted-v0.1.0.md):

  | Quelle relativ zu `research/reference_models/` | Verifizierte SHA-256-Bindung |
  |---|---|
  | `exp01_g02_f05_r02/controller.py` | `9488e33a46a29e39a092c0bc5c23925885f508cab3c874f272da6706baf8cab4` |
  | `exp01_g02_f05_r02_f01_r01/start_diagnostic.py` | `bc739159b7a2ff93d99b291b0ed2d6a486650916bbbc94b1afb4dea0fda7d080` |

- Hostanforderungen, pidfd-Selbstprüfung und Quellstaging bestanden. Verwendet wurden der qualifizierte Debian-Controller **CPython 3.13.5** (`889c603f0d17cb54060951bcf4c4f9b8c9ebd9e52b392c70209bbb9755d797d9`), die vorgesehene Learner-Laufzeit **CPython 3.12.16** (`30c3a7f4775a2d075f9db7e3fce9450655558d998f7b76b02ea1550b227c7528`) und Debian **Bubblewrap 0.12.0-1~deb13u1** (`573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f`, `dpkg -V bubblewrap` ohne Abweichung). Das qualifizierte Runtime-Quellinventar stimmte: 178 Dateien, SHA-256 `2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7`.
- **13/13** statische und synthetische R04-Vorprüfungen bestanden auf CPython 3.13.5. Sie bestätigten den Minimaldiff, die unveränderten Namespace-, Mount- und Prozessoptionen, die Grenzwerte und den Pin. Die seccomp-Exporte bestanden (außen 120 Bytes, SHA-256 `ea070be09f735de27c49777f754c0281811612010b11ba966643ba5dbac406e4`; innen 568 Bytes, SHA-256 `903e9fac3b720f614eb4846af463fcd7802b81148a5b68534f5eccd0e9e841a3`). Die Vorprüfung rief keinen Launcher auf.

## 2. Einmaliger Lauf und Evidenz

Einmaliger Aufruf aus der Repository-Wurzel:

```sh
/usr/bin/python3.13 -I -S -B -W error::ResourceWarning \
  research/reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py \
  --verify-start-diagnostic-only
```

Der externe Host-Watchdog war auf 140 s mit 5 s TERM-Karenz gesetzt; er löste nicht aus. Der Host-Prozess wurde nach rund 1,82 s mit **Exit 0, ohne Signal** gereapt. Das äußere Startbudget betrug 120 s; die innere Beobachtung war auf 3 s, Readiness nach Identitätsbindung auf 20 s und der innere Cleanup auf 3 s begrenzt. Kein Zeitlimit wurde erreicht.

| Merkmal | Befund |
|---|---|
| Äußere Mount-Initialisierung | stdout: `PASS outer-boundaries-ready`. Die Vorprüfung hatte damit die Read-only-Wurzel, `/usr` und `/input` sowie das leere, echte `0555`-Verzeichnis `/tmp` ohne eigenen Mount bestätigt. Die übrigen äußeren Grenzprüfungen waren erfolgreich. |
| Innere Mount-Initialisierung | Der mit der erwarteten Kommandozeile gebundene Learner lief und bestätigte per R01-Probe schreibgeschützte Runtime, Wurzel und `/proc` sowie das beschreibbare, auf 16 MiB begrenzte `/scratch`-tmpfs. Damit wurde der Aufbau bis zur Payload nachgewiesen. Einzelne Bootstrap- und Mount-Syscalls wurden nicht mitgeschnitten. |
| Innerer Launcher | Genau ein `launch-attempt` und ein `launcher-started`. PID `2`, PPid `1`, `NSpid=[2]` aus Sicht der äußeren Sandbox; kein Learner-Kommandozeilentreffer. Vor Cleanup kein natürlicher Exit und kein Signal beobachtet. Nach dem kontrollierten Cleanup gereapt, **Signal 9 (`SIGKILL`), kein numerischer Exitcode**. |
| Learner-Identität | PID `3`, PPid `2`, `NSpid=[3,1]`. Diagnostischer Treffer für `/runtime/bin/python3.12` mit `/probe.py`, abweichende PID-Namespace und lebender pidfd vor Cleanup. Keine mehrdeutige Zuordnung oder Race-Meldung. |
| Readiness und Streams | `readiness / observed-no-request`. Inneres stdout: 695 Bytes mit 29 R01-Prüfmarkern, `F01 SYNTHETIC PROBE COMPLETE` und genau einem abschließenden `G02-F02 READY`. Inneres stderr: 0 Bytes. Beide Präfixe waren unverändert vor/nach Cleanup, ungekürzt (Limit je 4.096 Bytes) und nach Cleanup mit EOF. Äußeres stdout: 71 Bytes, zweite Zeile `DIAGNOSTIC READY OBSERVED; NO REQUEST SENT`; äußeres und Host-stderr leer. Das Host-`GO` ging ausschließlich an den äußeren Diagnoseprozess. `request_bytes_sent=0`. |
| Sicherheits- und Ressourcenmarker | Sieben innere Namespace-Abweichungen gegenüber dem äußeren Diagnoseprozess; UID/GID 65534, null Capabilities, `NoNewPrivs`, aktives seccomp, minimales Prozess-/FD-Bild und unsichtbarer Canary. INET- und UNIX-Socket-Erzeugung sowie `fork` wurden abgewiesen. Innere RLIMITs: 128 MiB Adressraum, 8 s CPU, 64 KiB Dateigröße, kein Core-Dump. Äußere Vorprüfung: 512 MiB, 60 s CPU, 64 KiB, kein Core-Dump. |
| Cleanup | Gruppensignal `SIGKILL` und protokollierte pidfd-Signalaufrufe für PID 2 und 3. Beide gebundenen pidfds bestätigten den Exit; der Launcher war gereapt, beide Pipes geschlossen, keine Fehler oder Fristüberschreitung. Der erfolgreiche Host-Return setzt das Reaping des äußeren Launchers und die pidfd-Exitprüfung des separat gebundenen äußeren Init voraus. Deren numerische Exit-/Signalwerte und die Learner-spezifische Beendigungsart stehen nicht separat im Rohbeleg. |

Die in den Snapshots gleiche Netz-Namespace-Zuordnung betrifft Launcher und Learner. `namespace-net` prüft gegen den äußeren Diagnoseprozess. Die vollständigen Namespace-Snapshots mit Kennungen und die Ereignistabelle liegen in der privaten Evidenz.

## 3. Integritätsnachprüfung, Ergebnissicherung und Grenzen

- Die Prüfprotokolle der Ausgangsprüfung, unmittelbar vor dem Lauf und nach dem Cleanup waren bytegleich. Baseline, Index, die 54 SBC-01-Prüfsummen, 66 ECA-01-Pfade, 42 historischen Einträge sowie Kandidatenquellen und frühere Berichte blieben unverändert. Der erfolgreiche Nur-Start-Pfad bestätigte zusätzlich die Quell- und Staging-Inventare und den unveränderten Canary. Kein temporäres Diagnose-Staging blieb zurück.
- Die Rohprotokolle, dekodierten inneren Streams, die Aufruf-, Vor-/Nachprüfungs- und Akzeptanzprotokolle liegen dauerhaft außerhalb von Git unter `[privater Evidenzpfad]` (Verzeichnisse `0700`, Dateien `0600`). Das innere Roh-JSON hat SHA-256 `d061106d22af7ebbf4487f91087bfe1c5a21a167c809e2b136c1fc5eae529f45`. Alle 19 Privateinträge wurden nach dem Kopieren gegen `SHA256SUMS` verifiziert; SHA-256 dieses Inventars: `8c6dc8b12f65ac5570bc292b57c153b8ad85dd74c661d00dde9372afa6433331`.
- Der PASS gilt für diesen einzelnen Nur-Start-Lauf und den Cleanup der gebundenen Identitäten. Er liefert weder einen vollständigen Mount-Trace noch eine lückenlose Prozesshistorie. Die frühere tmpfs-Fehlermeldung trat nicht auf; die Akzeptanz stützt sich auf die positive Mount-, Identitäts-, Readiness-, Sicherheits- und Cleanup-Evidenz.
- Keine Learner-Requests, Umgebungsschritte, Erfahrungserzeugung oder Modellaktualisierung. Das private Laufartefaktinventar enthält ausschließlich Diagnosebelege und den unveränderten Canary; kein Journal, keine Receipts, Modell-Checkpoints oder Sitzungsmanifest. Kein Netzwerkzugriff, kein integrierter R02-Lauf, keine Quelländerung, keine Pilotfreigabe, kein Commit, Push oder Merge.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
