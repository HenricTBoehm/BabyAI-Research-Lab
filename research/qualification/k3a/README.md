# K3-A — ausführbarer Kandidat zu Prüfplan v0.1.1

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

**Status: Kandidat vorgelegt, ausschließlich statisch und synthetisch geprüft; Ausführung BLOCKED.** Das Debian-Notebook ist als Zielkandidat für diese Komponentenprüfung genehmigt. Die Genehmigung der Implementierung und des prospektiven Profils ist keine Freigabe zur Aktivierung, zur Provisionierung oder für einen Lauf.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## Herkunft und Versionsvergleich

- Maßgeblich ist der unveränderte lokale [Prüfplan v0.1.1](../../ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.1.md), SHA-256 `8bffe6fe0d0ac69c67898c3aba51435fa4a0b070b54a30abf32dbd573ff65da0`. Er lag bei Übernahme als unversionierte Datei im Arbeitsbaum vor. Er bezeichnet sich als Konsolidierung aus F07-Bestandsaufnahme, F07-F01-Architektur (Chat-Rekonstruktion) und symbolischem F07-F02-Referenzmodell. Das Modell ist kein Laufzeitschutz.
- Der eigenständige Entwurf **„EXP-G02-F07-F03-R02-K3-A — Prüfplan für eine geschützte Prozessdomäne“ v0.1.0** war im Arbeitsbaum und im erreichbaren Git-Verlauf nicht vorhanden. Er wurde lesend in in einem privaten Quellenarchiv gefunden, SHA-256 `dba3927743c076fbdd78519a56c6b553db7296b1747b3388a8ceea2b1c370782`. Das Dokument selbst ist als nicht genehmigt und nicht ausgeführt gekennzeichnet und nennt SBC-02 `a392ae13df3472d629600e30764a3b7a30107193`. Ein historischer Ableitungspfad zwischen den beiden Dateien ist nicht belegt. Der Vergleich beruht auf ihren tatsächlichen Inhalten. Die externe Datei wurde nicht in das Repo übernommen.

| Gegenstand | Verfügbarer Entwurf v0.1.0 | Genehmigtes Prospektivprofil v0.1.1 |
|---|---|---|
| Prüfziel | Ein Fall `K3-A-01`: Taskgrenze mit Elternprozess, Kind und Zusatzthread, dazu zwei Worker-Öffnungsproben mit Schreibabsicht | A1 reguläres Ende, A2 Limitversuch, A3 Frist mit lebendem Restnachfahren. Schutz der Steuerpfade ist Vorbedingung; keine Schreibproben aus dem Worker |
| Layout | Vier Tasks gesamt, drei im Worker-Blatt und einer für Beobachtung | Vier Tasks gesamt, je Fall zwei im Blatt, ein Koordinator und ein Reserveplatz; Fälle seriell, jeweils mit eigenem Blatt |
| Ressourcen | 24 MiB AS/Task, 96 MiB AS gesamt; 48 MiB cgroup-Speicher, kein Swap; CPU-Bandbreite und CPU-Zeit begrenzt | 128 MiB AS/Task, höchstens 512 MiB AS gesamt; keine physische Speicher-, Swap- oder CPU-Qualifikation. Core-Dumps aus |
| Zeit | 10 s Arbeit, 15 s insgesamt, höchstens 5 s Cleanup | 60 s Arbeit, 90 s insgesamt, höchstens 10 s je Fall und 30 s ab Stopp; absolute `CLOCK_BOOTTIME`-Grenzen ab `t0`, null Wiederholungen |
| Evidenz | 16 KiB, davon 4 KiB Reserve; zurechenbare Manager-Evidenz im Budget | 2 MiB logische Dateibytes in höchstens acht festen Dateien zu je 256 KiB; Host-Telemetrie und Dateisystemmetadaten ausdrücklich außerhalb dieser Bilanz |
| Schließung | Reguläre Schließung eines Worker-Blatts und des übergeordneten Sitzungsbereichs | Zusätzlich A3: Hauptprozess-Exit ist kein Abschluss. Vorfristige Restbelegung, Blatt-Kill zur Frist, identitätsgebundenes Reaping und EOF; unabhängige Bestätigung der gesamten Laufdomäne nach Koordinatorende |
| Folgeprüfungen | Einzelbeitrag zur geschützten Prozessdomäne | K3-C/K3-D weder Eintrittsvoraussetzung noch durch K3-A qualifiziert; F03-D, R02 und alle Freigabesperren bleiben eigenständig |

## Lieferumfang, Bindung und technische Verifikation

| Artefakt | Rolle |
|---|---|
| `k3a-worker` (`worker.c`) | Statisch gelinkte, feste C-Fixture. Nur `1`, `2`, `3` und feste anonyme Pipes. Kein Shell-, Datei-, Netzwerk-, Plugin- oder Projektzugriff. |
| `k3a-coordinator` (`coordinator.c`, `contract.c`, `linux_io.c`) | Feste A1→A2→A3-Reihenfolge. `clone3(CLONE_INTO_CGROUP\|CLONE_PIDFD)` vor Worker-`exec`; Rechteabgabe, Kernel-Readbacks, Startschranken, absolute Falltimer, Streams und Evidenz. |
| `libk3a-observer.a` (`observer.c`, `observer.h`, gemeinsame Funktionen) | Modul für eine **bereits vorbestehende** vertrauenswürdige administrative Instanz außerhalb der Laufdomäne: Frist, Zulassungsprotokoll, Gesamt-Kill, Koordinator-Reaping und äußerer Schließungsbeleg. Das Archiv ist kein neu zu startender Daemon. Der Einbettungs- bzw. Systemmanagerpfad ist noch nicht auf diesem Ziel gebunden. |

Die gebauten Bytes und Linker-Maps bleiben im privaten Archiv. [SHA256SUMS](SHA256SUMS) bindet die veröffentlichten Repository-Dateien; das historische Privatmanifest bindet zusätzlich die Toolchain und die drei Binärartefakte. Die Basis ist `a392ae13df3472d629600e30764a3b7a30107193` plus die gelisteten Zusatzdateien. Linux/x86-64-Build: GCC `14.2.0-19`, GNU ld/binutils `2.44-3`, glibc `2.41-12+deb13u6`, Linux-UAPI-Header `6.12.122-1`, GNU make `4.4.1-2`. Worker und Koordinator haben keinen ELF-Interpreter und keine dynamischen `NEEDED`-Einträge. Für die administrative Einbettung sind das endgültige Manager-Artefakt, dessen Laufzeit und transitive Abhängigkeiten gesondert zu binden.

Reine Build- und Prüfkommandos, aus dem Repo-Root:

```sh
sha256sum -c research/qualification/k3a/SHA256SUMS
make -C research/qualification/k3a all static check
```

`static` kompiliert mit GCC-Analyzer. `check` verwendet synthetische Nachrichten und injizierte Kernel-/I/O-Rückgaben; die Worker-Vertragstests ersetzen insbesondere `fork`, `read`, `write`, `waitpid` und `_exit`. Die Aufsichtstests ersetzen Uhr, Manager-Pipes, Prozess-Wait und cgroup-Zugriffe. Die Tests starten weder die gebauten Kandidaten noch eine Domäne. Kein Repository-Python-Suite-Lauf: Diese Prüfung benutzt kein Python und die verlangte Version 3.12 war nicht verfügbar. Die technischen Befunde sind keine Linux-Zielqualifikation.

## Prospektiver Zielaufbau und Befugnisse

Gewählter Pfad: ein **administrativ gehaltener cgroup-v2-Teilbaum**. Falls dessen Vorfahr systemd gehört, muss eine bereits befugte und vorbestehende administrative Instanz die delegierte Hierarchie tatsächlich verwalten können. In systemd entspricht die erforderliche Hülle einem dedizierten administrativen Dienst mit `Delegate=pids`, einem eigenen Subgroup-Blatt für dessen vorhandene Infrastruktur (z. B. `DelegateSubgroup=manager`), freier `pids`-Kapazität an den Vorfahren (`TasksMax=infinity`, `pids.max=max`, soweit dort vorhanden) und ohne automatischen Restart. Die `pids`-Weitergabe (`+pids` in `cgroup.subtree_control`) und die Domain-Topologie sind real zu prüfen. Die bestehende Infrastruktur liegt außerhalb von `k3a-<Lauf-ID>`. Die konkreten Prüf-cgroups wären flüchtige Kinder unter dem befugt verwalteten Teilbaum:

```text
<gebundener administrativer Vorfahr>/
└─ k3a-<Lauf-ID>/       pids.max=4; keine eigenen Tasks
   ├─ control/         pids.max=1; nur der Koordinator
   ├─ A1/              pids.max=2; nur der erste Fall
   ├─ A2/              pids.max=2; nur der zweite Fall
   └─ A3/              pids.max=2; nur der dritte Fall
```

Vor Einordnung des Koordinators sind alle vier Blätter und der Parent leer. Der Administrator setzt und liest die Limits, hält die exklusiven Verzeichnisse bis **nach** dem gebundenen Schließungsbeleg und prüft `cgroup.kill` am Parent und an den Blättern sowie die `pids.events`-Semantik. Keine Migration, Delegation oder fremden Starts in dieser Hierarchie. Der systemd-User-Manager und der bestehende Terminal-Scope sind keine zulässigen Ersatzpfade. Eine direkte Umsetzung durch mehrere transiente Dienste wäre ein anderer Startpfad: `TasksMax=4` an einer exklusiven Slice und `TasksMax=2` je Worker-Dienst wären allein unzureichend. Zusätzlich wären unter anderem `ExitType=cgroup` für A3, `KillMode=control-group`, `SendSIGKILL=yes`, `Restart=no`, endliche Start-/Lauf-/Stoppgrenzen, verlässliche Retention und die unabhängige Aufsicht für den **gesamten** Testbaum zu belegen. Die vorgelegten Bytes benutzen keine separaten Worker-Dienste.

| Rolle | Für diesen Pfad konkret erforderlich |
|---|---|
| Owner und Prüfer | Lauf-ID, Notebook/Boot, Kernel, Manager und Instanz, Adminidentität, Bytes/Digests, Aufnahme- und Stoppbefugnisse sowie privaten Evidenzort und Umgang mit Host-Telemetrie vorab binden. |
| Vorbestehender Administrator/Manager | Eng begrenzte administrative Hoheit über Parent und Kinder: cgroups anlegen, Controller/Limits schreiben und lesen, Verzeichnisse exklusiv halten, gepinnte Startbytes in `control` **ab Geburt** starten, PID-FDs binden und den Koordinator reapen, ausschließlich die eigene gebundene Laufdomäne stoppen. Mount-/Netz-Namespaces und FD-Übergabe bereitstellen sowie Abschlussdatei exklusiv schreiben. Bloßer Lesezugriff oder ein Socket zum User-Manager reicht dafür nicht. |
| Koordinator | Vertrauenswürdige administrative Identität in `control`, Leserechte an der gebundenen `/proc`-Sicht und an der cgroup, Schreibrecht für `cgroup.kill` an den drei Blättern und exklusiver Zugriff auf seine Dateien. Im vorgeschlagenen Linux-Pfad: `CAP_SETUID`/`CAP_SETGID` für die irreversible Abgabe im Startstub, `CAP_SYS_RESOURCE` für `prlimit`-Readbacks über die UID-Grenze; etwaige `/proc`/LSM-Anforderungen separat vorab belegen. Keine Verwaltungs-FDs an den Worker. |
| Worker | Schon vorhandene eigene nichtprivilegierte UID/GID, ohne Nebenprozesse oder Logins; leere Gruppenzusätze, keine effektiven, erlaubten oder Ambient-Capabilities und `NoNewPrivileges=1`. Read-only Programm- und Laufzeitsicht; kein beschreibbares cgroup-/Mount-Objekt, keine Manager-Sockets oder anderen Starthelfer. Privater Netzwerk-Namespace ohne externe Schnittstellen, saubere Mount-/IPC-Sicht, ohne erreichbare zusätzliche Schreibziele. |

Vor dem ersten kandidatenbezogenen `exec` setzt der Manager für den Koordinator Hard/Soft `RLIMIT_AS=134217728`, `RLIMIT_CORE=0`, `RLIMIT_FSIZE=262144`; der Worker erbt diese Grenzen vor seinem `exec`. Ein wirksamer Ausschluss von Dumps ist vorab auch für die gebundene `core_pattern`-/Handler-Konfiguration zu belegen. Der Manager prüft Verfügbarkeit von `clone3` mit `CLONE_INTO_CGROUP`, pidfds, `P_PIDFD`, `close_range`, `execveat`, `cgroup.kill` und `CLOCK_BOOTTIME` einschließlich Seccomp/LSM; aus Headern oder einer Versionsnummer folgt kein Befund. Worker- und Koordinator-Umgebung sind leer; kein Journal als stdout/stderr. Nur ein privater, lokaler Evidenzort außerhalb von Git, ohne Umleitung oder weitere Schreibziele. Keine Vorab-Anlage der Evidenzdateien; sie werden einzeln mit `O_EXCL` und Modus `0600` erstellt. Inventar: `manifest.txt`, `A1.txt`, `A2.txt`, `A3.txt`, `error.txt` (Koordinator), `closure.txt` (nur äußere Aufsicht). Damit sind höchstens sechs Dateien bzw. 1.5 MiB logische Dateibytes möglich; die Stream-Rohdaten werden je Fall als Hex-Präfix von höchstens 4096 Eingabebytes erfasst. Kernel-/Manager-Metadaten gehören zur separat zu bestätigenden Host-Telemetrie; es gibt keine Quoten-, physische Speicher- oder Stromausfallaussage.

## Start- und Aufsichtsschnittstelle für eine spätere Freigabe

Die folgende Schnittstelle ist eine Bindungsspezifikation, keine Anweisung zur jetzigen Aktivierung:

- Feste Koordinator-Argumente: `armed-k3a-v011 <Lauf-ID> <t0-BOOTTIME-ns> <Worker-UID> <Worker-GID> <cgroup-Pfad> <Koordinator-SHA256> <Worker-SHA256>`. Der Pfad ist relativ zur cgroup-v2-Wurzel, mit führendem `/` und Endkomponente `k3a-<Lauf-ID>`. Die aufrufende Instanz muss vor Setup die einmalige Freigabe prüfen und **die tatsächlich zu ausführenden FDs** gegen die Pins prüfen. Eine Argumentzeichenkette oder das Pipe-Token ist kein Ersatz für die Owner-Freigabe oder die Byteprüfung.
- Koordinator-FDs: `0–2` an `/dev/null`; `3` gehaltenes cgroup-Root-Verzeichnis; `4` privates Evidenzverzeichnis (Directory-FD, `fsync`-fähig); `5` gepinntes, root-eigenes, schreibgeschütztes Worker-ELF; `6` Leseseite der Aufsichtspipe; `7` Schreibseite seiner Quittungspipe. Der Manager hält jeweils exklusiv das Gegenende. Der Worker erhält nach `execveat` nur `0` (Hauptfreigabe), `1` (Binärstatus) und `2` (Kindfreigabe). Er erhält keine Dateipfade oder freien Befehle.
- Der Manager ruft `watch_begin` vor laufbezogenem Staging auf. Er bindet Parent/Root-FDs, Ausgabeverzeichnis, Pipes und den Koordinator-`pidfd`; als zuständiger Elternprozess kann er direkt `waitid(P_PIDFD)` ausführen. Er bestätigt Platzierung und Eintrittsvoraussetzungen und ruft erst dann `watch_arm` auf. Die Eingliederung vor `exec`, die Einbettung des Moduls und der Schutz der Verwaltungswege sind Host-Verantwortung. `watch_arm` allein ersetzt diese Vorbereitung nicht.
- Der vorbestehende Manager überwacht unabhängig Quittungspipe, absoluten `timerfd` und Koordinator-`pidfd`. Er verarbeitet vor einem Reaping ausstehende Nachrichten in Pipe-Reihenfolge, bestätigt jede der drei absoluten Fallfristen vor dem jeweiligen `clone3` und lehnt Wiederholungen ab. Bei ungültiger Nachricht, Ausfall oder Fristablauf sperrt er den Startpfad und ruft `watch_stop` bzw. `watch_timeout` auf. Dazu ignoriert der Manager für diesen Pfad `SIGPIPE`. Staging, Starts und Evidenz-I/O dürfen den Fristdispatcher nicht blockieren. Erst nach gültiger A3-Stoppquittung bleibt nur die ab diesem Stopp begrenzte Cleanup-Phase; es wird kein neuer Fall zugelassen. Ab der A3-Fallfrist darf der Koordinator nur das gebundene A3-Blatt töten. Für die rechtzeitige Zustellung dieses Belegs setzt der unabhängige Fallback eine konservative Grenze von 250 ms nach der A3-Fallfrist; danach Gesamtstopp und FAIL/HOLD, keine zeitliche Verlängerung des Falls. A3 wird nur zugelassen, wenn auch dieses Fenster vor der Arbeitsgrenze endet.
- A1/A2 verlangen vor Freigabe dieselben Identitäts- und Limitprüfungen. A2 hält beide Tasks bis zum beobachteten `EAGAIN` und `pids.events:max`-Delta von genau eins; danach werden Kind-Wait-Status, beide Exit- und Reaping-Belege, EOF und Blatt-Leerheit korreliert. In A3 wird der Kindprozess vom Koordinator als Subreaper übernommen und nach Blatt-Kill über seinen gebundenen `pidfd` gewartet. Die äußere Aufsicht bestätigt zuletzt Koordinator-Reaping und `populated=0` des namens- und inodegebundenen Parents, bevor sie ihn freigibt. Ein verschwundener Pfad zählt nicht.
- `manifest.txt`, die drei Fallbelege und `closure.txt` sind über Lauf-ID, Plan-Digest, Zeitbasis und cgroup-Identität am exklusiven Evidenzort zu korrelieren. `watch_close` lässt einen Erfolg nur mit drei abgeschlossenen Fällen, gebundenem Koordinator-Reaping, `populated=0` und fristgerechter Sicherung zu. Das Feld `closure_candidate` in der Datei ist vor dem abschließenden Sync entstanden; für einen Befund muss zusätzlich die äußere Instanz den fristgerechten Rückgabestatus von `watch_close` feststellen. Fehlendes oder verspätetes Ergebnis, Überlauf, offenes Reaping, fehlende Leerheit oder Persistierungsfehler nach Beginn bedeuten FAIL/HOLD; vorhandene Teilbelege bleiben erhalten. Nicht bestätigte Schließung ist ein offener Vorfall. Keine Wiederaufnahme oder automatische Wiederholung.

## Ausstehende Ausführungsentscheidung

Für das Notebook sind **noch nicht** nachgewiesen: (1) die exklusive, bis zum Abschluss gehaltene Hierarchie und berechtigte Controller-Sicht, (2) eine tatsächlich vorbestehende administrative Instanz mit eingebundenem Aufsichtspfad und belegtem unabhängigen Stopp auch bei blockierter Einordnung/Datensicherung oder Koordinatorverlust, (3) die User-/FD-/Namespace-Grenzen, passende Kernel-Semantik und der private Evidenzpfad, (4) die gebundene Ziel-/Boot-/Manager-Identität, zuständige Administration, Suspend-Regel und Annahme der Host-Telemetrie, (5) die separate Owner-Freigabe für genau einen Lauf mit diesen Bindungen. Das vorgelegte Modul ist kein Nachweis, dass systemd auf dem Notebook diese Funktion bereits bereitstellt. Bis zur Bindung gilt **BLOCKED**. Ein nötiger neuer Infrastrukturprozess, eine dauerhafte Änderung oder auch nur die Aktivierung einer flüchtigen Prozessdomäne bedarf einer separaten Entscheidung.

Es wurden keine Systemdienste oder cgroups aktiviert, keine Netzverbindung genutzt, kein Kandidatenlauf, kein Learner und keine Exploration gestartet. F03-D bleibt STOP/HOLD, 0/11 ausgeführt; R02-, Gate- und Pilotbefunde bleiben unverändert.
