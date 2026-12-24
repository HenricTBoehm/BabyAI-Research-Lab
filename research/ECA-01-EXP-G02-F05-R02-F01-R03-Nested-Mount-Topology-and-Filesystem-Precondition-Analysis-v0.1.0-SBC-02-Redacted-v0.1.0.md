# EXP-G02-F05-R02-F01-R03 — Nested Mount Topology and Filesystem Precondition Analysis

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Bericht v0.1.0 · 24.12.2026 · ausschließlich lesende Analyse

**HOLD.** Die Fehlermeldung aus R02 lässt sich in der lokal installierten Bubblewrap-Binärdatei eindeutig dem **internen Bootstrap-tmpfs auf `/tmp` des Aufrufer-Dateibaums** zuordnen. Beim inneren Start ist dieser Dateibaum die fertige äußere Sandbox. Deren Aufbau stellt `/tmp` nicht bereit. Der explizite innere 16-MiB-tmpfs-Mount auf `/scratch` liegt hinter dem fehlgeschlagenen Bootstrap und wurde auf diesem Fehlerpfad nicht erreicht. Die Zuordnung ist eine statische Rekonstruktion aus Rohbeleg, Binärdatei und Aufrufpfad; ein Syscall-Trace des Laufs liegt nicht vor.

## 1. Belege und Methode

- Ausgangspunkt: [Einmaliger R02-Startdiagnosetest](ECA-01-EXP-G02-F05-R02-F01-R02-Controlled-Inner-Learner-Startup-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md). Die privaten Prüfsummenlisten unter `[privater Evidenzpfad]` wurden gegen das Host-Protokoll und die Rohdateien unter `[privater Evidenzpfad]` geprüft. Der innere JSON-Beleg hat SHA-256 `70739a1e83478435370105c21dbd167638b406faba5116252cec62cec9c86daa`.
- Äußeres stdout: `PASS outer-boundaries-ready`. Das innere JSON und der Aufrufpfad belegen den anschließenden Host-Handshake. Genau ein innerer Start (Launcher-PID 2 aus Sicht der äußeren Sandbox; PPid 1, `NSpid=[2]`). Vor und nach Cleanup: Exit 1, kein Terminierungssignal. Inneres stdout leer; stderr exakt `bwrap: Failed to mount tmpfs: No such file or directory` mit abschließendem LF, 56 Bytes. Beide Pipes waren vor Cleanup vollständig (EOF, ungekürzt). Kein inneres `READY`, kein gebundener Learner-Init, null Request-Bytes, kein Timeout. Der pidfd bestätigte den Exit des einzigen verfolgten Kandidaten bereits vor Cleanup. `candidate-pidfd-exited` und `procfs-status-vanished` begrenzen die Prozesssicht; sie erklären den Mountfehler nicht.
- Quellen: [`start_diagnostic.py`](reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py) (`child`, `command`, `supervise`), [R02-Controller](reference_models/exp01_g02_f05_r02/controller.py) (`outer_checks`, `outer_command`), [R01-Launcher](reference_models/exp01_g01_f01_r01/isolate.py) (`command`) und [Staging](reference_models/exp01_g02_f01/isolate_learner.py) (`stage`). Die geprüften Quellen stimmen mit den R02-Prüfsummen bzw. dem R01-Pin überein. Der Baseline-Commit ist `f8d73886990f3ce3647ce07046fd5f5897f92c71`.
- Lokale Referenz: Debian-Paket `bubblewrap 0.12.0-1~deb13u1` (`dpkg -V bubblewrap` ohne Abweichung), `/usr/bin/bwrap`, SHA-256 `573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f`. Lokale Manpage, ELF-Strings und Disassemblierung wurden gelesen; Bubblewrap wurde nicht ausgeführt. Der R02-Beleg enthält keinen zeitgleich erfassten Hash des Programms. Die Zuordnung der historischen Meldung zum konkreten Aufruf ist daher an diese lokale Programmfassung gebunden.

## 2. Vollständige Rekonstruktion der Argumentlisten

Die folgenden Blöcke zeigen alle Argumente in ihrer Reihenfolge. Variablen in Anführungszeichen bedeuten jeweils genau **ein** Argument; sie sind Platzhalter für Laufzeitwerte und keine zusätzlichen Optionen. `H_*` bezeichnet die sieben Namespace-Links des Host-Controllers, `O_*` die sieben Links des äußeren PID 1; Reihenfolge: `user`, `mnt`, `pid`, `net`, `ipc`, `uts`, `cgroup`.

**Außen — aus `outer_command` nach der diagnostischen Ersetzung in `start_diagnostic.command`:**

```text
/usr/bin/unshare --user --map-root-user --net -- /usr/bin/bwrap
  --unshare-user --unshare-pid --unshare-ipc --unshare-uts --unshare-cgroup
  --uid 65534 --gid 65534 --cap-drop ALL --as-pid-1 --new-session --die-with-parent
  --clearenv --setenv PATH /usr/bin:/bin --setenv LC_ALL C
  --tmpfs / --ro-bind /usr /usr
  --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64
  --proc /proc --dev /dev
  --ro-bind "$STAGE" /input --bind "$EVIDENCE" /evidence
  --size 16777216 --tmpfs /scratch --chmod 1777 /scratch
  --remount-ro / --chdir /scratch --seccomp "$OUTER_FILTER_FD" --
  /usr/bin/python3.13 -I -S -B -W error::ResourceWarning
  /input/sources/exp01_g02_f05_r02_f01_r01/start_diagnostic.py
  --isolated-start-diagnostic "$DEADLINE" "$HOST_CANARY"
  "$H_USER" "$H_MNT" "$H_PID" "$H_NET" "$H_IPC" "$H_UTS" "$H_CGROUP"
```

`$EVIDENCE` und `$HOST_CANARY` waren gebundene private Laufpfade. `$STAGE` war ein bereinigtes Temporärverzeichnis unter `/tmp/opencode/` mit Präfix `exp-f05-r02-diagnostic-input-`. `$DEADLINE` war die Stringdarstellung von `time.monotonic() + 120` im Supervisor. Der zufällige Staging-Suffix, Deadline, FD-Nummer und die sieben Host-Links wurden nicht roh persistiert. `--isolated-child session` wurde zusammen mit dem ursprünglichen Python-Einstieg ersetzt; `session` ist kein Argument des ausgeführten Kindprozesses.

**Innen — aus `isolate.command`, aufgerufen durch `start_diagnostic.child`:**

```text
/usr/bin/unshare --user --map-root-user --net -- /usr/bin/bwrap
  --unshare-user --unshare-pid --unshare-ipc --unshare-uts --unshare-cgroup
  --disable-userns --assert-userns-disabled
  --uid 65534 --gid 65534 --cap-drop ALL --as-pid-1 --new-session --die-with-parent
  --clearenv --setenv LD_LIBRARY_PATH /runtime/lib --setenv LC_ALL C.UTF-8
  --ro-bind /input/learner / --proc /proc --remount-ro /proc
  --size 16777216 --tmpfs /scratch --chmod 1777 /scratch
  --remount-ro / --chdir /scratch --seccomp "$INNER_FILTER_FD" --
  /runtime/bin/python3.12 -I -S -B /probe.py
  "$O_USER" "$O_MNT" "$O_PID" "$O_NET" "$O_IPC" "$O_UTS" "$O_CGROUP"
  /input/canary
```

`$INNER_FILTER_FD` und die exakten `O_*`-Argumente wurden nicht roh erfasst. Die Kennungen im Launcher-Snapshot bleiben privat. Zusammen mit `NSpid=[2]` ist das mit der sichtbaren Aufruferphase vereinbar; der Snapshot ist kein Mitschnitt der vor `Popen` von PID 1 gelesenen Argumente.

In beiden Aufrufen legt `unshare` den User-/Netzwerk-Namespace an; `bwrap` richtet einen eigenen Mount-Namespace und die weiteren angeforderten Namespaces ein und behält den Netz-Namespace seines jeweiligen `unshare`. Der innere Namespace für Mount-Operationen folgt aus der Implementierung; seine Inode-ID wurde nicht erfasst. Im Folgenden sind **H** der Host-Dateibaum, **O** die äußere Sandbox und **I** die beabsichtigte innere Sandbox. Ziele werden im jeweils genannten Aufbau-Namespace aufgelöst, auch wenn sie zunächst noch Namen aus dessen Aufrufer-Dateibaum tragen.

## 3. Geordnete Mount-Matrix

Die Reihenfolge gilt **je Launcher**: B1–B5, dann die jeweiligen O- oder I-Zeilen, dann B6–B7. Die Matrix beschreibt den Aufbaupfad, keinen Nachweis aller einzelnen Kerneloperationen. Ein früher Fehler beendet die restliche Sequenz. Bind-Operationen umfassen die von Bubblewrap vorgenommenen zugehörigen Bind-Remounts für die angeforderten Flags. `chmod`, Symlinks und `chdir` sind zur Einordnung aufgeführt, aber keine Mounts.

### Gemeinsamer interner Bubblewrap-Aufbau

| Nr. | Operation | Ziel und Namenssicht | Verzeichnisvoraussetzung und Wirkung |
|---|---|---|---|
| B1 | Mount-Propagation rekursiv auf Slave setzen | `/`, neuer Mount-Namespace, noch mit H- bzw. O-Dateibaum | Geerbte Wurzel; Änderungen propagieren nicht zum Aufrufer zurück. |
| B2 | **Impliziter tmpfs-Mount** | **`/tmp` im geerbten H- bzw. O-Dateibaum**, im neuen Mount-Namespace | `/tmp` muss vorab als erreichbares Verzeichnis vorliegen; kein vorheriges `mkdir` dieses Ziels. Überdeckt dortige Aufrufer-Inhalte nur im neuen Mount-Namespace. |
| B3 | `mkdir` und rekursiver Self-Bind von `newroot`; `mkdir oldroot` | `/tmp/newroot`, `/tmp/oldroot`, auf B2 | Erfolgreiches B2 liefert das leere, beschreibbare tmpfs für beide internen Verzeichnisse. Der Self-Bind schafft den späteren Wurzel-Mountpoint. |
| B4 | Erster `pivot_root` | Bootstrap-`/tmp` wird `/`; der Aufrufer-Dateibaum wandert nach `/oldroot` | B2/B3 müssen erfolgreich sein. `/newroot` ist jetzt der Zielbaum, `/oldroot` liefert Bind-Quellen. |
| B5 | Temporärer rekursiver Bind des Aufrufer-procfs | `/oldroot/proc` → Bootstrap-`/proc` | Bootstrap-`/proc` wird angelegt, Quelle muss erreichbar sein. Dieses procfs ist vom späteren `--proc /proc` in `/newroot` getrennt. |
| B6 | Aufruferbaum rekursiv privat setzen und lazy aushängen | Bootstrap-`/oldroot` | Nach Aufbau der Options-Mounts. Trennt den Aufrufer-Dateibaum vom Bootstrap; die ausdrücklich gebundenen Quellen bleiben in `/newroot` verfügbar. |
| B7 | Zweiter `pivot_root` und lazy Unmount der alten Bootstrap-Wurzel | Bootstrap-`/newroot` wird endgültiges `/` | B3 und fertiger Zielbaum; Bootstrap-`/proc` und interne `/oldroot`-Sicht gehören nicht zur Nutzlast. |

### Äußere deklarierte Optionen — Zielbaum O

| Nr. | Operation und Ziel | Quelle / Voraussetzung / Wirkung |
|---|---|---|
| O1 | `--tmpfs /` | Überdeckt den leeren `/newroot` mit einem expliziten root-tmpfs; keine Übernahme beliebiger Pfade aus H. |
| O2 | `--ro-bind /usr /usr` | H-`/usr` muss erreichbar sein. Ziel unter O1; `/usr` enthält auch das für den inneren Aufruf benötigte `unshare` und `bwrap`. |
| O3 | `--symlink` für `/bin`, `/lib`, `/lib64` | Freie Namen unter O1; relative Ziele `usr/bin`, `usr/lib`, `usr/lib64` innerhalb O. Keine Mounts. |
| O4 | `--proc /proc` | Ziel unter O1; frisches procfs für den äußeren PID-Namespace. Implementierungsseitig folgen bedingte read-only Self-Binds auf `/proc/sys`, `/proc/sysrq-trigger`, `/proc/irq`, `/proc/bus`, wenn der jeweilige Eintrag beschreibbar ist. Kein Nachweis der Einzelzweige im Rohbeleg. |
| O5 | `--dev /dev` | Die lokale Binärdatei verwendet ein **tmpfs** auf `/dev`, danach Bind-Mounts der ausgewählten H-Geräte `/dev/{null,zero,full,random,urandom,tty}` und einen devpts-Mount auf dem angelegten `/dev/pts`; ein Konsolen-Bind ist bedingt. `shm` ist hier ein Verzeichnis, kein separat deklarierter tmpfs-Mount; FD- und `ptmx`-Symlinks sind keine Mounts. Gerätequellen müssen für die jeweiligen Bind-Operationen erreichbar sein. |
| O6 | `--ro-bind "$STAGE" /input` | Privates Host-Staging muss stehen; darunter liegen u. a. `learner/proc`, `learner/scratch` und `canary`. Erzeugt keinen Eintrag `/tmp` auf oberster Ebene von O. |
| O7 | `--bind "$EVIDENCE" /evidence` | Privates, frisches Host-Verzeichnis; einziger hier vorgesehener persistenter Schreibbereich. Der Host-Pfad unter `/tmp/opencode` wird dadurch in O nicht unter seinem ursprünglichen Namen sichtbar. |
| O8 | `--size 16777216 --tmpfs /scratch`, danach `--chmod 1777 /scratch` | Ziel unter O1; eigenes begrenztes tmpfs und Arbeitsverzeichnis. Die innere temporäre seccomp-Datei wird hier angelegt; ihr FD stellt keinen Pfad `/tmp` bereit. |
| O9 | `--remount-ro /`, danach `--chdir /scratch` | Nichtrekursiver Remount des Wurzel-Mounts aus O1. O4, O7 und O8 bleiben separate Mounts; `/tmp` fehlt weiterhin. |

Die äußere Bereitschaft bestätigt die im Code geprüfte Topologie (unter anderem `/`, `/usr`, `/input` read-only, `/proc` procfs und `/evidence` beschreibbar, `/scratch` begrenztes tmpfs). Ein vollständiger Mountinfo-Abzug wurde nicht aufbewahrt. Dass kein O-`/tmp` bereitgestellt wird, folgt aus der vollständigen Aufbauliste, nicht aus einem aufbewahrten `stat("/tmp")`.

### Innere deklarierte Optionen — geplanter Zielbaum I

| Nr. | Operation und Ziel | Quelle / Voraussetzung / Wirkung |
|---|---|---|
| I1 | `--ro-bind /input/learner /` | Lesbarer O-Pfad, aus O6. Überdeckt I-`/newroot` mit dem gestagten Learner-Dateibaum (Runtime, Probe, vorbereitete `proc`- und `scratch`-Verzeichnisse). Schafft keinen Eintrag im **Aufrufer-**Dateibaum O. |
| I2 | `--proc /proc` | I1 stellt den Mountpoint bereit; frisches procfs für den inneren PID-Namespace, mit den bedingten Submounts aus O4. Verdeckt das vorbereitete Verzeichnis aus I1. |
| I3 | `--remount-ro /proc` | Erwartet bereits montiertes procfs aus I2; nichtrekursiver Read-only-Remount. |
| I4 | `--size 16777216 --tmpfs /scratch`, danach `--chmod 1777 /scratch` | I1 liefert den Mountpoint. Der separate beschreibbare tmpfs-Mount verdeckt das Staging-Verzeichnis dort; O-`/scratch` ist kein Bind-Quellpfad dieses Schritts. |
| I5 | `--remount-ro /`, danach `--chdir /scratch` | Nichtrekursiver Read-only-Remount von I1; I4 bleibt beschreibbar. Erst nach vollständigem Aufbau kann die Nutzlast mit dem geerbten Filter-FD unter seccomp gestartet werden. |

Für den **inneren** Aufruf gibt es genau zwei tmpfs-Mountversuche im vorgesehenen Pfad: B2 auf O-`/tmp` im neuen Mount-Namespace (implizit, ohne CLI-Größenangabe) und I4 auf I-`/scratch` (explizit, 16 MiB). I1 ist ein Bind, I2 procfs, der B3-Self-Bind kein zusätzlich erzeugtes tmpfs. Innen sind weder `--tmpfs /` noch `--dev` noch tmpfs-Overlays konfiguriert. Im beobachteten Fehlerpfad wurde nur B2 erreicht; „zwei tmpfs“ bezeichnet den vollständigen Soll-Aufbau.

## 4. Ursachenabgrenzung

**Gesichert durch Laufbelege:** Der innere Launcher endete vor einer bestätigten Learner-Identität mit Exit 1 und der vollständigen Bubblewrap-Fehlermeldung; kein Timeout, kein Startsignal, keine Learner-Eingabe. Die Meldung entstand vor Cleanup.

**Statisch eindeutig zugeordnet für die geprüfte Fassung:** Bei `0x46a6` ruft Bubblewrap `mount("tmpfs", "/tmp", "tmpfs", MS_NOSUID|MS_NODEV, NULL)` auf. Der Fehlerzweig bei `0x46ad` führt zu `0x5250` und zum Literal `Failed to mount tmpfs`. Derselbe Binärpfad richtet erst danach `newroot`, `oldroot` und die Options-Mounts ein. Ein Fehler im späteren tmpfs-Optionspfad (`0x5a22`, Zweig zu `0x5a8b`) meldet hingegen `Can't mount tmpfs on %s`. Damit ist B2 der zugehörige Mount; `No such file or directory` entspricht `ENOENT`. Die äußere Root-Überdeckung O1 entfernt H-`/tmp` aus der Sicht des äußeren Kindes; keine folgende Option stellt O-`/tmp` her. Das erklärt den Fehler ohne eine Annahme über I-`/scratch`. O8 existiert zu diesem Zeitpunkt, hat aber einen anderen Pfad; I1 und I4 können B2 zeitlich nicht vorbereiten. Auch ein `/tmp` innerhalb von `/input/learner` würde erst nach B2 als Teil der inneren Wurzel sichtbar.

**Plausibel, aber nicht belegt:** Der ältere integrierte R02-Fehlversuch könnte dieselbe Vorbedingung verletzt haben. Die drei einschlägigen historischen Teilbelege wurden gegen das private Provenienzinventar geprüft. Das historische stdout bestätigt dieselbe äußere Bereitschaft; stderr dokumentiert lediglich `launcher exited before leaf observation`, ohne die innere Bubblewrap-Meldung. Daraus folgt keine Gleichheit der Ursachen.

**Offen:** Es gibt keinen zeitgleichen Binärhash, keinen Laufzeit-Trace des fehlgeschlagenen Syscalls und keinen vollständigen Mountinfo-Abzug. Nach B2 liegende Mount- und Sicherheitsprüfungen, insbesondere die tatsächliche Zulässigkeit der folgenden inneren procfs-/Bind-Mounts, die inneren Kernelmarker und `READY`, sind durch R02 nicht qualifiziert.

## 5. Minimaler Korrekturvorschlag — nicht umgesetzt

Im **äußeren** Aufbau vor `--remount-ro /` genau ein leeres echtes Verzeichnis `/tmp` vorsehen, beispielsweise mittels `--perms 0555 --dir /tmp`. Das stellt den von B2 verwendeten Mountpoint im äußeren Dateibaum bereit, ohne Host-`/tmp` einzubinden, ein zusätzliches äußeres tmpfs einzuführen oder ein beschreibbares äußeres Verzeichnis zu öffnen. Bubblewrap würde sein internes tmpfs wie bisher nur im neuen Mount-Namespace darüberlegen. Die äußere Vorprüfung kann vor dem Handshake fehlschließend prüfen, dass `/tmp` leer, kein Symlink und kein eigener Mount ist und unter der unverändert read-only gemounteten Wurzel liegt.

Der Vorschlag belässt die Namespace-Trennung, Mount-Propagation, Netzsperren, seccomp-Profile, UID/GID, Capability-Abwurf, innere User-Namespace-Sperre, read-only Bind-Quellen, procfs-Profile, Scratch-Größen, die privaten Schreibbereiche, keine Request-Bytes, Watchdog und Cleanup unverändert. Kein Schreibzugriff auf H-`/tmp`, keine Nutzung von `/evidence` als Bootstrap-Ziel und kein zusätzlicher Learner-Mount sind erforderlich. Die Behebung dieser Vorbedingung ist keine Aussage über spätere Startschritte; Änderungen und ein weiterer tatsächlicher Start bedürfen einer eigenen Genehmigung.

Einzige neue Repository-Datei ist dieser Bericht. Keine Quelländerungen, Mount-Operationen, Launcher-Starts, Netzwerkzugriffe, Exploration, Pilotfreigabe, Commits, Pushes oder Merges im Rahmen von R03.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
