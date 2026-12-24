# ECA-01 – EXP-G01-F01-R01 – Debian Target Qualification v0.1.0

**Prüfdatum: 24.12.2026 · Ergebnis: PASS für den strikten, fest vorgegebenen Entwicklungsprüfpfad auf dem Debian-Zielsystem.** Dieser Befund betrifft die Trennung von Host-Controller und isolierter Probe. **EXP-G02 bleibt OPEN, EXP-G03 bleibt NOT AUTHORIZED, PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**

## 1. Zielsystem und Ergebnis

Ziel war das Dell-Notebook mit Debian 13.7 (trixie), x86-64. Der
lesende Abgleich für diesen Bericht ergab Linux `6.12.122+deb13-amd64`,
Bubblewrap `0.12.0-1~deb13u1`, util-linux `2.41.5-0+deb13u1` und
libseccomp2 `2.6.0-2`. Der
[R01-Implementierungsbericht](ECA-01-EXP-G01-F01-R01-Controller-and-Learner-Runtime-Separation-v0.1.0.md)
beschreibt die Rollen und den strikten CLI-Pfad. Seine früheren
Container-Harness-Ergebnisse und der dort offene Notebook-Befund
bleiben als historische Nachweise unverändert. Der hier dokumentierte
PASS ist der separat gemeldete strikte Zielsystemlauf, nicht der
Containerlauf mit abweichenden Tool- und Präfixprüfungen.

| Prüfung | Gemeldetes Ergebnis vom 24.12.2026 |
|---|---|
| R01-Entwicklungstests | **22/22 bestanden** |
| Kernel- und Laufzeitprüfungen der festen Probe | **29/29 bestanden** |
| Regulärer Entwicklungsprüfpfad mit `--verify-development-only` | **Exit 0** |
| Ausführungsnegativtest: Aufruf ohne `--verify-development-only` | **Exit 2** |
| Ausführungsnegativtest: CPython 3.12.16 als Controller mit `--verify-development-only` | **Exit 2** |
| Host-Controller | **CPython 3.13.5**, Debian-Systeminterpreter |
| Isolierte Probe | **CPython 3.12.16**, ausgewählte Dateien des bestehenden lokalen Präfixes |
| Probe-Source-Inventar | **125 Dateien** |
| Staged-Root-Inventar | **129 Dateien** |

Die Testzahlen und Exitcodes stammen aus der übermittelten
Zielsystemzusammenfassung. Das vollständige Terminalprotokoll lag für
die Berichtserstellung nicht vor; Testlaufzeiten oder einzelne
Diagnosezeilen werden daher nicht als beobachtet ausgegeben. Es wurde
kein Test wiederholt. Der strikte Pfad akzeptiert nur die 29 eindeutigen
PASS-Marker der Probe mit Abschlussmarker, Probe-Exit 0, ohne unerwartetes
stderr und bei unveränderten Quell-/Staging-Inventaren und unverändertem
Außen-Canary. Die Zuordnung der 29 gemeldeten PASS-Ergebnisse folgt der
verbindlichen Markerliste des geprüften Kandidaten:

| Bereich | PASS-Marker |
|---|---|
| Laufzeitidentität (3) | `probe-cpython-3.12.16`, `probe-minimal-import-path`, `probe-runtime-prefix` |
| Namespaces (7) | `namespace-cgroup`, `namespace-ipc`, `namespace-mnt`, `namespace-net`, `namespace-pid`, `namespace-user`, `namespace-uts` |
| Identität und Prozessgrenzen (9) | `environment-cleared`, `fork-denied`, `no-inherited-extra-fds`, `no-new-privs`, `pid-view-local`, `seccomp-active`, `self-visible`, `unprivileged-identity`, `zero-capabilities` |
| Dateisystem und Ressourcen (8) | `outside-canary-invisible`, `private-tmpfs-writable`, `proc-readonly`, `resource-limits`, `root-readonly`, `runtime-readonly`, `scratch-present`, `scratch-tmpfs-bounded` |
| Socket-Negativtests (2) | `inet-socket-denied`, `unix-socket-denied` |

## 2. SHA-256-Ausgabefelder und Laufzeitidentität

Der strikte CLI-Pfad gibt vier SHA-256-Werte aus. Die folgenden Werte
wurden für **alle vier Ausgabefelder** aus den aktuell vorliegenden
Zielsystemdateien nach der R01-Inventarregel lesend rekonstruiert.
Sie werden nicht als Abschrift des fehlenden Original-stdout
ausgegeben. Beide rekonstruierten Dateizahlen stimmen mit der
gemeldeten Zielsystemausgabe überein. Das Verfahren liest die
selektierten Dateien und die lokalen, per `ldd` ermittelten
Linkabhängigkeiten der vertrauenswürdigen Installation; es erzeugt
keinen Staging-Root und startet weder Sandbox noch Probe.

| Ausgabefeld | SHA-256 aus lesender Rekonstruktion |
|---|---|
| `PROBE-SOURCE INVENTORY SHA256` (125 Dateien) | `6c926073e9684f42d70738e6fdff32a408c5fd1e0dbb598838fe174dc5c52d51` |
| `STAGED-ROOT INVENTORY SHA256` (129 Dateien) | `40b14852aec115f6839f946b73202021b28f26964c8213237546c97260c1d989` |
| `PROBE-SOURCE SHA256` für `runtime/bin/python3.12` | `30c3a7f4775a2d075f9db7e3fce9450655558d998f7b76b02ea1550b227c7528` |
| `PROBE-SOURCE SHA256` für `runtime/lib/python3.12/lib-dynload/_socket.cpython-312-x86_64-linux-gnu.so` | `030e4b7abc1dc2cd9675f88609cb063f9a610323938cbe6dc6f52477074182a2` |

Das Inventar bindet pro Datei deren Inhalt und relativen Zielpfad.
Der Gesamtdigest wird über nach Zielpfad sortierte UTF-8-Zeilen
`<sha256><zwei Leerzeichen><relativer Zielpfad><LF>` gebildet.
Das Staged-Root-Inventar ergänzt die 125 Runtime-Dateien um
`probe.py`, `lib/x86_64-linux-gnu/libc.so.6`,
`lib/x86_64-linux-gnu/libm.so.6` und `lib64/ld-linux-x86-64.so.2`.
Verzeichnisse und Mount-Attribute sind keine Bestandteile des Digests.
Die Container-Inventardigests und dessen 132 Staging-Dateien sind
kein Vergleichswert für die Laufzeitidentität am Notebook.

**Exakter historischer Vergleich.** Der
[RQ01-F02-Bericht v0.1.1](ECA-01-RQ01-F02-Prospective-Technical-Baseline-Requalification-v0.1.1.md)
nennt für `bin/python3.12` im Präfix `$HOME/.local/opt/cpython-3.12.16`
denselben SHA-256-Wert
`30c3a7f4775a2d075f9db7e3fce9450655558d998f7b76b02ea1550b227c7528`.
Damit ist die **Binärdatei, die der vorhandene Zielpräfix für R01
bereitstellt**, auf Inhaltsebene exakt an den historischen Buildbeleg
gebunden. Der Bericht bestätigt historisch die Funktionsprüfung von
`socket`, enthält aber keinen Einzelhash für `_socket` und keine
gleichartigen Probe-Source-/Staged-Root-Inventare. Ein exakter
historischer Vergleich dieser drei Werte oder der gesamten Installation
ist daher nicht möglich. Der dortige Quellarchivhash
`b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c`
identifiziert das CPython-Quellarchiv, nicht die installierte Binärdatei
oder den minimalen Staging-Bestand.

**Ergänzende lokale Messung, kein CLI-Ausgabefeld:** Der gegenwärtige
Debian-Controller `/usr/bin/python3.13` hat SHA-256
`889c603f0d17cb54060951bcf4c4f9b8c9ebd9e52b392c70209bbb9755d797d9`.
Die vier Dateien des lokal vorliegenden R01-Entwicklungspakets
(Entwurfsbericht und drei Python-Dateien) stimmen byteweise mit den
entsprechenden Arbeitsbaumdateien überein. Die drei Quellen stimmen
mit den Kandidaten-Hashes im R01-Implementierungsbericht überein.
Diese Befunde ersetzen kein zeitgenössisches Run-Protokoll.

## 3. Unveränderte qualifizierte Baseline

Der Abgleich erfolgte lokal und lesend gegen die in RQ01-F02
gebundenen Git-Objekte:

| Bezug | Commit | Git-Tree |
|---|---|---|
| Qualifizierter Kandidat | `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` | `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7` |
| Technischer Merge | `97547a09ee88794bb36c8191cddf3f94238ae2be` | `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7` |
| Arbeits-HEAD bei Berichtserstellung | `51f6ad2dcc3c86d94f0d5a94a0ba084987e41ff9` | `f980a68a574968ea5251af1b07ee1f49916c7da7` |

Alle **66** Baseline-Pfade haben in Kandidat, Merge und Arbeits-HEAD
dieselben Git-Blob-IDs und Git-Dateimodi. Alle 66 Dateien im Arbeitsbaum
stimmen byteweise mit den qualifizierten Blobs überein. Der Arbeits-HEAD
enthält zwölf zusätzliche Pfade gegenüber dem qualifizierten Tree;
der abweichende Gesamt-Tree ist daher kein Austausch qualifizierter
Dateien. RQ01-F02 v0.1.1, PRQ-10-Register und Seed Freeze v2 wurden
zusätzlich gegen `HEAD` byteweise abgeglichen. Dieser Nachweis betrifft
Dateiidentität, keine erneute 129er-Regression oder technische
Baseline-Freigabe.

## 4. Sicherheits- und Geltungsgrenzen

- Der PASS betrifft die feste, synthetische Probe unter genau dem
  strikten Debian-Entwicklungsprüfpfad. Er qualifiziert weder beliebigen
  Learner-Code noch andere Hosts, Kernel oder Runtime-Konfigurationen.
- Die Probe prüft beobachtbare Grenzen: isolierte Namespaces, verminderte
  Identität und Capabilities, `no_new_privs`, seccomp, schreibgeschützte
  Mounts, begrenztes Scratch, Ressourcenlimits und fehlende zusätzliche
  FDs. Die Socket-Negativtests prüfen abgewiesene Socket-Erzeugung;
  es wird keine Verbindung zu einem Endpunkt aufgebaut. Beobachtete
  Grenzen sind kein Nachweis gegen einen kompromittierten Kernel,
  manipulierte Vertrauenskomponenten oder böswillige Hostadministration.
- Der Controller benötigt die geprüften Debian-Tools und systemseitiges
  `ctypes` für libseccomp; die minimale CPython-3.12.16-Probe verwendet
  kein `_ctypes`. Das ist keine Qualifikation einer vollständigen
  späteren Learner-Laufzeit. Inhaltsdigests belegen weder Zugriffsschutz
  noch unabhängige Verwahrung.
- Temporäre Probe-Artefakte sind kein persistentes Erfahrungsjournal.
  Learner-Schnittstelle, experiential journal und integrierte
  Sicherheitsqualifikation werden durch diesen Befund nicht
  abgeschlossen. Keine Aussage über Lernerfolg oder Pilotbereitschaft.

Dieser Bericht enthält ausschließlich vorhandene Prüfergebnisse und
lesende Dokumentationsabgleiche. Keine bestehenden Quellen oder
historischen Nachweise geändert; kein Lernlauf, keine Netzwerkverbindung,
kein Commit, Push oder Merge und keine Pilotfreigabe.

**EXP-G02 OPEN · EXP-G03 NOT AUTHORIZED · PRQ-10 `HOLD-NOT-AUTHORIZED`.**
