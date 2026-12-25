# EXP-01-MDP01-F02 v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

Fester synthetischer Prüfpfad für Debian 13/x86-64. Der Debian-Controller
(System-CPython 3.13.5) besitzt Journal, Receipts und Checkpoints. Pro Austausch
startet er einen R01-Bubblewrap-Prozess mit CPython 3.12.16; kein Fallback.
Eine Anfrage trägt einen unveränderten F01-Frame und die neun Zellen des
bereits überprüften Modellstands. Der Worker validiert dessen Struktur und
Bindung und ruft F03 einmal auf. Das übernimmt die kurzlebigen Prozesse aus
F05-R01; der geprüfte Checkpoint fasst das Präfix zusammen, sodass kein
historischer Commit im Worker erneut angewendet werden muss.

## Prüfprofil vor Ausführung

Nur ein Launcherbaum gleichzeitig: geschätzt zwei bis vier Prozesse beim
festen R01-Start (exec von `unshare` zu Bubblewrap, Bubblewrap und Learner,
gegebenenfalls Bootstrap-Helfer), je ein Thread. Beobachtungsgrenze vier
Prozesse, plus ein Controller und der externe `timeout` (bis zu sechs).
Die Legacy-Staging-Aufrufe `ldd` laufen ausschließlich sequenziell vor den
Proben; Shell/Loader-Helfer aus der lokalen Debian-Toolchain, kein paralleles
Staging. Planungsreserve für Staging: bis zu sechs Tasks einschließlich
Controller und `timeout`. Auflösung und Verschachtelung der Staging-Helfer
sind keine gemessene Prozessspitze oder harte Taskquote. Ein Thread je
Sandboxprozess wird im beobachteten Baum und im Learner geprüft. Seccomp
sperrt Prozess- und Thread-Erzeugung im Learner.

Controller und Staging pro Prozess: 256 MiB VA, 45 s CPU, keine Core-Dumps.
Ab `unshare`: historische RLIMITs 128 MiB VA, 8 s CPU, 64 KiB pro Datei,
keine Core-Dumps; in der Sandbox 16 MiB `/scratch`-tmpfs. Controller seriell
mit 75 s monotoner Gesamtfrist, Start/READY je 3 s, kompletter Austausch
inklusive Exit bis 5 s; Cleanup bis 3 s. Der äußere `timeout` begrenzt auch
blockierendes Host-I/O (80 s bis SIGINT, weitere 5 s bis SIGKILL).
Terminaler Watchdog-Abbruch ist kein Nachweis erfolgreichen Cleanups.

20 Starts: A einzeln ohne Modellframe, B zwei, C sechzehn, ein separater
fest vorgegebener Fehler vor READY. Je Start höchstens 2.048 Byte Bootstrap,
2.048 Byte READY-Ausgabe, 2.048 Byte Antwort; Stderr ist ein Fehler (1.024
Byte Diagnosebudget beim Drain). Der Reader liest zur Überlauferkennung
hinter der Grenze höchstens ein zusätzliches Byte je Pipe. Kein erneuter
Start eines fehlgeschlagenen Austauschs. Controller-Evidenz: drei
Pipeschließungen (stdin geschlossen, stdout/stderr EOF), Waitstatus,
pidfd-HUP (Reaping der beobachteten Identitäten) und leere Launchergruppe.
PID-1 und
`--die-with-parent` bleiben Teil des R01-Pfads. Während Fehler-Cleanup:
SIGKILL über gebundene pidfds/Startergruppe, `wait`, begrenztes Drain und
Reapingbeobachtung. Nicht bestätigte Befunde verhindern Akzeptanz.

Budget: bis 48 MiB für den fest ausgewählten Runtime-Stage (vor und nach
Staging geprüft); mindestens 80 MiB freier Host-Scratch, inkl. 16 MiB
Sandbox-tmpfs, Runtime und etwa 2 MiB Reserve für beide Journalkopien je
B/C, Sidecars und Abschluss-/Prozessartefakte. Journal-DB je 128 KiB mit
übernommenen F01-Schreibgrenzen, je maximal 8 Intents, Receipts und
Checkpoints. Bis 20 Prozessdatensätze je 8 KiB. Stage wird entfernt; Test-
und Fehlerbelege bleiben im privaten Evidenzarchiv. Dies sind enge
Entwicklungsgrenzen für einen festen, quellengebundenen Test; Host-I/O,
physische Dateisystembelegung und transiente Launcher-Tasks unterliegen
keiner sitzungsweiten Kernelquote.

## Exakte Offline-Kommandos

Vom Repository-Root aus als unprivilegierter Benutzer. Voraussetzungen:
lokales privates Staging unter `/tmp/opencode`, `/proc` und pidfds,
funktionierende unprivilegierte User-/Netz-Namespaces, unveränderte
root-eigene R01-Tools ohne Setuid und die im passwd-Home vorhandene
historische CPython-Installation mit dem fest gebundenen Runtime-Inventar.
Fehlende Voraussetzungen führen zu HOLD; keine Systemkonfiguration ändern.

```sh
p="$HOME/.local/opt/cpython-3.12.16/bin/python3.12"
export MDP01_TMP=/tmp/opencode
sha256sum --strict -c research/reference_models/exp01_mdp01_f01/SHA256SUMS
"$p" -B -m research.reference_models.exp01_mdp01_f01.sources
"$p" -B -m unittest -v research.reference_models.exp01_mdp01_f01.test_qualification
PYTHONPATH=src "$p" -B -m unittest discover -s tests -v
sha256sum --strict -c research/reference_models/exp01_mdp01_f02/SHA256SUMS
"$p" -B -m unittest -v research.reference_models.exp01_mdp01_f02.test_integration
/usr/bin/timeout --signal=INT --kill-after=5s 80s /usr/bin/python3.13 -I -S -B \
  research/reference_models/exp01_mdp01_f02/run_debian.py --verify-development-only
```

Debian-Exit 0 gilt nur mit `accepted.json`, 2 bedeutet HOLD, 124/137 sind
Watchdog-Abbrüche. Ohne explizites Testargument Exit 2. Der Timeout-Fall
gehört als erwarteter, separat beobachteter Fehler zur festen Suite.
`closure.json` innerhalb des F01-Sitzungsverzeichnisses ist weiterhin
simuliert. Reale Evidenz steht in `process-NN.json`; der Abschluss bindet
B/C und verlangt vollständige Prozessbelege. Der separat angelegte
F01-Referenzlauf beginnt jeweils nach erfolgreichem isoliertem Abschluss.
Beide Läufe verwenden dieselbe synthetische Identität und Bindungszeit in
verschiedenen Verzeichnissen, um Checkpoints bytegenau zu vergleichen.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
