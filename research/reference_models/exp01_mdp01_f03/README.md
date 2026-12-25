# EXP-01-MDP01-F03 v0.1.0 – synthetische ext4-Persistenz

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

Fester Entwicklungsprüfpfad für das gebundene lokale Debian-System.
Persistenz ausschließlich unter
im privat gebundenen Evidenzbereich des tatsächlichen
Host-Kontos. Der private Parent muss bereits existieren. Die Profilbindung
erwartet die privat gebundene lokale ext4-Wurzel (Mountwurzel `/`).
Der Controller prüft Mount-IDs, Blockgerät, sysfs, Eigentum, Pfadkomponenten,
Schreibzugang und Kapazität vor Anlage der Testverzeichnisse. Es gibt keinen
Pfad-Override. Die historische R02-Ablage ist ein getrenntes Geschwister.

## Vorab festgelegtes Testprofil

- **Umfang:** 18 nummerierte Fälle und ein integrierter Acht-Schritt-Fall;
  höchstens 17 Ein-Schritt-Sitzungen plus 8 isolierte und 8 unveränderte
  F01-Referenzschritte, insgesamt höchstens **33 Erfahrungszeilen** über
  alle Fälle, einschließlich Referenz. Alle Daten stammen aus dem festen
  F02-Vektor. Pro Fall ein neuer privater UUID-Pfad; keine parallelen Worker
  oder automatischen Wiederholungen. Der erste unerwartete Fehler stoppt die
  Serie. T03, T05 und T06 starten je ein eigenes Kind, das der Parent wartet.
- **Zeit:** 50 s monotone Serienfrist; im integrierten F02-Pfad pro Austausch
  3 s bis READY und bis 5 s bis zum vollständigen Austausch, bei Fehler bis
  3 s Prozess-Cleanup. Controller und vererbte Host-Helfer: 40 CPU-s und
  256 MiB virtueller Adressraum pro Prozess, keine Core-Dumps. Äußerer
  Watchdog: 55 s bis SIGINT, weitere 5 s bis SIGKILL. Die weiche Frist wirkt
  an Übergängen, der Watchdog umfasst auch blockierende Host-I/O.
- **Prozesse/RAM:** Controller und Watchdog, zusätzlich höchstens ein eigenes
  Kind bzw. ein F02-Launcherbaum gleichzeitig. 16 F02-Starts, keine Probe-
  oder Timeout-Extras. Übernommene F02-Beobachtungsgrenze vier Launcher-/
  Learner-Identitäten, je ein Thread; erwartete zwei je Start. Host-`ldd`
  und dessen Shell-/Loader-Helfer arbeiten vorher seriell. Planungsreserve
  bis sechs gleichzeitig aktive Prozesse einschließlich Controller und
  Watchdog, keine harte Gesamt-Taskgrenze. Ab F02-Launcher gelten pro
  Prozess 128 MiB VA, 8 CPU-s, 64 KiB pro Datei, keine Core-Dumps. Ein
  Ressourcenlimit für die Gesamtheit aller Prozesse ist nicht abgeleitet.
- **Sitzungsevidenz:** SQLite-DB **128 KiB**, separate DELETE-Rollback-Datei
  **128 KiB** durch `RLIMIT_FSIZE` beim Bootstrap, Commit und Close; der
  DB-Page-Cap wird nach dem festen Schema-Bootstrap gesetzt und geprüft.
  Aktive Schreibverbindung: `DELETE`, `EXTRA` (=3), `temp_store=MEMORY`,
  normaler Locking-Modus, kein Busy-Retry. Ein DB-Schema, kein ATTACH, WAL
  oder SHM; Read-only-Audits sind immutable und verweigern Sidecars.
  Je Schritt Intent 4 KiB, Receipt 4 KiB, Checkpoint 8 KiB. Ein
  `checkpoint.pending` mit 8 KiB ist mitgerechnet, selbst während des
  Hardlinks. F01-Bindung 1 KiB; F03-Manifest, SQLite- und Terminalbeleg
  jeweils 4 KiB. Damit höchstens **414.720 Byte pro Sitzung**, einschließlich
  Fehlerevidenz, bei höchstens acht Schritten. Für die feste Referenz
  greift ebenfalls das Host-Dateilimit; ihre vorhandenen F01-
  Beleggrenzen bleiben erhalten.
- **Weitere Host-Schreibpfade:** Suite-Root mit Preflight, je einem
  Fallbericht und einem Abschluss- oder Fehlerbeleg zu je 4 KiB; unter dem
  integrierten Testpfad `data/`, `reference/`, `process/` (16 exklusive
  Prozessberichte bis je 4 KiB). Das einzige Runtime-Staging `stage-*`
  liegt darunter auf ext4: bis 256 Dateien und 48 MiB, vor jeder neuen
  Datei inklusive ELF-Abhängigkeiten reserviert; zusätzlich ein fester
  Canary und eine temporäre BPF-Datei je Start (höchstens eine gleichzeitig,
  Host-Dateilimit 128 KiB). Unter F02 ist nur `/scratch` (16 MiB tmpfs)
  beschreibbar; dort entstehen keine Persistenzartefakte. Transport über
  begrenzte Pipes; Bytecode-Erzeugung aus. T15 legt ausschließlich
  einen Symlink in seinem eigenen Testverzeichnis an. Alle übrigen
  temporären Schreibpfade sind die genannten SQLite- und Checkpoint-Dateien
  innerhalb der jeweiligen Sitzung. Gesamtplanung: unter 64 MiB logische
  Host-Dateidaten (inklusive Stage und konservativem Sitzungshöchstwert
  für alle 19 Writer), mindestens 64 MiB und 1024 freie Inodes vor
  Verzeichnisanlage. Pfad- und Slot-Beschränkungen, Vorab-Bytegrenzen sowie
  der DB- und OS-Dateicap wirken vor bzw. während des Schreibens. Das ist
  keine harte Dateisystemquote; Metadaten und physische Belegung sind
  darin nicht begrenzt.
- **Abbruch:** HOLD, keine weiteren Updates, kein Retry und keine Reparatur.
  Geordnetes Schließen und einmalige exklusive Fehlerevidenz, soweit I/O
  möglich ist. T05/T06 beenden nur das eigene Kind direkt per `_exit(73)`;
  Pending, eventuelle Sidecars und fehlende Terminaldatei bleiben als
  Befund erhalten. F02-Cleanup verwendet unverändert EOF, `wait`, pidfds und
  Prüfung der Launchergruppe. Normales Cleanup entfernt nur Runtime-Stage
  und Filter; der äußere Watchdog garantiert kein erfolgreiches Cleanup.
  Erfolgs-, Teil- und Fehlerdateien bleiben privat erhalten.

## Exakte Offline-Kommandos

Vom Repository-Root aus als unprivilegierter Benutzer. F02 verlangt die
unveränderten Debian-Tools, das gepinnte CPython-3.12.16-Runtime-Inventar,
pidfds und funktionierende unprivilegierte User-/Netz-Namespaces. Der F03-
Runner nutzt wegen dieses Einstiegspunkts System-CPython 3.13.5 mit `-I -S -B`.
Die vorhandenen Offline-Regressionen laufen mit Python 3.12; deren Test-
Scratch ist separat und enthält keine F03-Primärartefakte.

```sh
p="$HOME/.local/opt/cpython-3.12.16/bin/python3.12"
sha256sum --strict -c research/reference_models/exp01_mdp01_f01/SHA256SUMS
sha256sum --strict -c research/reference_models/exp01_mdp01_f02/SHA256SUMS
sha256sum --strict -c research/reference_models/exp01_mdp01_f03/SHA256SUMS
"$p" -B -m research.reference_models.exp01_mdp01_f01.sources
/usr/bin/timeout --signal=INT --kill-after=5s 55s /usr/bin/python3.13 -I -S -B \
  research/reference_models/exp01_mdp01_f03/run_debian.py --verify-development-only

export MDP01_TMP=/tmp/opencode
PYTHONPATH=src "$p" -B -m unittest discover -s tests -v
"$p" -B -m unittest -v research.reference_models.exp01_mdp01_f01.test_qualification
"$p" -B -m unittest -v research.reference_models.exp01_mdp01_f02.test_integration
/usr/bin/python3.13 -I -S -B research/reference_models/exp01_mdp01_f03/run_debian.py
# Erwartet: Exit 2, EXP-G03 NOT AUTHORIZED, keine Evidenzanlage.
```

Exit 0 für die Qualifikation setzt `accepted.json` im ausgegebenen privaten
Suite-Verzeichnis voraus. 2 steht für HOLD, 124/137 für Watchdog-Abbruch.
Ein unabhängig gehaltener SHA-256-Anker der Terminaldatei bindet die
read-only-Wiederöffnung der Sitzung. Die Prüfung rekonstruiert alle acht
Checkpoints und den Modellendzustand aus dem Journal. F02-Prozessbelege
werden separat gegen die gespeicherten Frames geprüft. Der unveränderte
F01-Referenzpfad vergleicht dieselbe Sitzungsbindung, Receipts, Intents,
Checkpoint-Bytes und den vollständigen Modellzustand.

Die DB-Transaktionen, Receipt-Veröffentlichung und Checkpoint-Publikation
sind getrennte Operationen. Die Nachweise setzen einen vertrauenswürdigen
Host, unveränderte lokale Toolchain und exklusiven Controllerzugriff auf
die privaten Verzeichnisse voraus. Historische widersprüchliche Zustände
werden ausschließlich lesend geprüft. Ein lokaler SHA-256-Anker ist keine
unabhängige Latest-Head-Autorität.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
