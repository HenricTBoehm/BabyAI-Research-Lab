# EXP-G02-F05-R02-F01-R02 — Controlled Inner Learner Startup Qualification

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Bericht v0.1.0 · 24.12.2026 · Owner-Genehmigung dokumentiert

**HOLD — der innere Launcher endete vor der Beobachtung eines Learner-Init mit Exitcode 1. Kein inneres `READY`.** Der genehmigte Einmalstart wurde verbraucht. Es gab keinen Wiederholungsversuch.

## Vorprüfung und Durchführung

- `HEAD` entsprach `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. Alle 137 Baseline-Pfade stimmten in Inhalt und Git-Dateimodus mit dem Commit überein; der Index entsprach dem Commit. Alle **54/54 SBC-01-Prüfsummen** stimmten für Git-Blobs und Arbeitsdateien.
- Die beiden qualifizierten ECA-01-Referenzcommits `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` und `97547a09ee88794bb36c8191cddf3f94238ae2be` zeigten auf Tree `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`. Alle **66/66 ECA-01-Pfade** stimmten in Blob und Modus mit der Startup-Baseline und den Arbeitsdateien überein.
- Alle acht Kandidatendateien und der F05-R01-Controller-Pin entsprachen dem [R01-Implementierungsbericht v0.2.0](ECA-01-EXP-G02-F05-R02-F01-R01-Inner-Learner-Startup-Diagnostics-Qualification-v0.2.0-SBC-02-Redacted-v0.1.0.md). Die privaten Prüfsummen aller drei historischen R01-Testprotokolle und Exitdateien stimmten; das abschließende Protokoll dokumentiert 23/23 bestandene synthetische Tests. Diese Tests wurden hier nicht erneut ausgeführt.
- Originale Hostanforderungen, Interpreter-Prüfsummen (Host: Debian CPython 3.13.5; vorgesehener Learner: CPython 3.12.16), pidfd-Selbstprüfung, Quellstaging und beide seccomp-Filterexporte bestanden die Vorprüfung. Die Vorprüfung rief keinen Launcher auf.
- Die Pfadprüfung bestätigte: Der Host sendet `GO\n` ausschließlich an den äußeren Diagnoseprozess. Der Learner erhält über seine separate Pipe keine Request-Bytes. Der Worker validiert einen Request vor Initialisierung und Präfixverarbeitung; ein leeres EOF ist kein gültiger Request. Im Diagnosepfad sind weder ein Umgebungsschritt noch eine Sitzung, ein Journalcommit oder eine Modellaktualisierung erreichbar.

Einmaliger Aufruf vom Repository-Wurzelverzeichnis mit unveränderten Namespace-, seccomp-, Mount- und Ressourcenprofilen:

```sh
/usr/bin/python3.13 -I -S -B -W error::ResourceWarning \
  research/reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py \
  --verify-start-diagnostic-only
```

Der externe Watchdog war auf 140 s mit 5 s TERM-Karenz gesetzt. Er löste nicht aus. Der Host-Diagnoseprozess wurde nach rund 1,27 s mit Exitcode 2 und ohne Signal gereapt.

## Gesicherte Beobachtungen

| Merkmal | Befund |
|---|---|
| Äußerer Start | stdout: `PASS outer-boundaries-ready`. Das innere Diagnoseprotokoll belegt, dass die äußere Prüfung und der Host-Handshake bis zum inneren Aufruf durchliefen. |
| Innerer Launcher | Genau ein `launch-attempt` und ein `launcher-started`. Diagnosephase `termination`, Grund `launcher-ended-before-observation`. `waitid` meldete vor Cleanup den natürlichen Exitcode **1**, kein Terminierungssignal; der gereapte Launcher hatte ebenfalls Exitcode **1**. |
| Innere stdout-/stderr-Präfixe | Jeweils auf 4.096 Bytes beschränkt. stdout: 0 Bytes. stderr: 56 Bytes einschließlich LF, `bwrap: Failed to mount tmpfs: No such file or directory`. Beide Streams hatten bereits vor Cleanup EOF, waren ungekürzt und blieben unverändert. |
| Prozessidentität und pidfd | Ein gebundener Kandidat: Launcher-PID `2` aus Sicht der äußeren Sandbox, PPid `1`, `NSpid=[2]`; die Kommandozeile entsprach nicht dem erwarteten Learner. Sein pidfd meldete bereits vor Cleanup Exit und bestätigte diesen danach. Es wurde kein innerer Namespace-Init gebunden. |
| Namespaces des Launchers | Der Snapshot im privaten Beleg gehört zum Launcher. |
| Readiness und Request | Kein inneres `G02-F02 READY` und keine bestätigte Learner-Identität. `request_bytes_sent=0`. |
| Innerer Cleanup | Prozessgruppen-`SIGKILL` wurde beim Cleanup gesendet, nachdem der natürliche Launcher-Exit bereits erfasst war. Kein zusätzliches pidfd-Signal. Exit des einzigen verfolgten pidfd verifiziert, Launcher gereapt, beide Pipe-EOFs bestätigt; keine Cleanup-Fehler, keine abgelaufene Frist. Die Gruppenoperation belegt keinen weiteren Empfänger. |
| Äußerer Cleanup | Der Host-Pfad hatte den äußeren Launcher vor der HOLD-Prüfung gereapt. Der obligatorische `finally`-Pfad prüft den zuvor per pidfd gebundenen äußeren Init auf Exit und meldete keinen Cleanup-Fehler. Numerischer Exit-/Signalstatus des äußeren Launchers und dessen pidfd-Daten wurden nicht separat ausgegeben. Kein temporäres Staging-Verzeichnis blieb zurück. |

Die vollständige Ereignistabelle liegt in der privaten Evidenz.

## Diagnostische Indizien und offene Ursachen

Die `bwrap`-Meldung lokalisiert den unmittelbaren Fehler auf einen tmpfs-Mount während des inneren Sandbox-Starts. Offen bleiben der konkrete Mount-Zielpfad, der Auslöser von `No such file or directory` und ein möglicher Zusammenhang mit dem historischen Startfehler. `candidate-pidfd-exited=1` und `procfs-status-vanished=1` zeigen zeitliche Grenzen der Prozessbeobachtung; sie identifizieren keinen weiteren Prozess und erklären den Fehler nicht. Die procfs-Momentaufnahmen belegen keine lückenlose Prozesssicht. Die im R01-Bericht definierten Readiness- und Identitätskriterien für einen erfolgreichen echten Start sind nicht erfüllt.

## Ergebnissicherung und Grenzen

- Private Rohbelege: `[privater Evidenzpfad]` mit `data/inner-start-diagnostic.json`, äußerem `stdout.log`, `stderr.log` und unverändertem Canary. SHA-256 des inneren Diagnoseprotokolls: `70739a1e83478435370105c21dbd167638b406faba5116252cec62cec9c86daa`.
- Host-Aufrufprotokoll, Host-Streams, Vor-/Nachprüfungen und Prüfsummenlisten liegen unter `[privater Evidenzpfad]`. Die Integritätsprüfung nach Cleanup entsprach der Vorprüfung einschließlich Index-Prüfsumme, aller 137 Baseline-Pfade, aller 54 SBC-01-Prüfsummen und der Kandidaten-Pins. Die innere Staging-Inventarprüfung wurde vor der inneren HOLD-Meldung passiert; die Erfolgspfad-Prüfung des äußeren Staging-Inventars wurde wegen HOLD nicht mehr erreicht.
- Der Diagnosepfad, null Request-Bytes und das private Artefaktinventar belegen für diesen Lauf: keine Umgebungsschritte, Erfahrungscommits oder Modellaktualisierungen. Es entstanden weder Journal noch Receipts, Modell-Checkpoints oder Sitzungsmanifest. Kein Netzwerkzugriff, keine Exploration, kein integrierter R02-Sitzungslauf, keine Änderung der qualifizierten Baseline, kein Commit, Push oder Merge und keine Pilotfreigabe.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
