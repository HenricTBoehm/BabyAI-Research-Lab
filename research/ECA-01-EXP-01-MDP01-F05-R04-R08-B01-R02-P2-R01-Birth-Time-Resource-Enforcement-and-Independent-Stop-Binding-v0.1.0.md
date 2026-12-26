# R08-B01-R02-P2-R01 – Birth-Time Resource Enforcement and Independent Stop Binding

Version 0.1.0 · 26.12.2026 · Technische Untersuchung · **P2 BLOCKED**

**Entscheidung:** Die unmittelbare Vorbereitung des P2-Startpfads bleibt gesperrt. Die installierte systemd-/glibc-Kombination enthält einen konkreten Pfad zur direkten Geburt im Dienstblatt. Sie enthält aber auch einen Ausweichpfad ohne diese Platzierungsgarantie. Zusätzlich fehlt die unabhängige Bindung des frühesten Stoppereignisses an die absolute Frist und die abschließende Leerheitsprüfung. Die vorgeschlagenen Service-Einstellungen allein schließen beide Voraussetzungen nicht.

Der kleinste Kandidat bleibt ein einzelner transienter Systemdienst mit dem Sitzungsbeobachter als Hauptprozess und PID 1 als vorbestehender Stoppinstanz. Für diesen Kandidaten fehlen entscheidende Vorabbelege. **P2 darf sie gemäß Prüfplan nicht selbst erzeugen.**

## 1. Quellenstand und Reichweite

Alle sieben vorgegebenen Berichte wurden konsultiert. Maßgeblich sind die Annahmegrenzen des Development Scope Review §§5–7, die Belegbindung nach B2-F01-R01, B01 §§2–4 und 7, der R02-Prüfplan, P1-B/C, der Debian-P1-Befund und der P2-Plan.

Der ausschließlich lesende Abgleich ergab folgende Übereinstimmungen.

| Bindung | Ergebnis |
|---|---|
| SBC-05 | Commit `9d22b756c3895c5a05970ce473585062a2f15b7a`, Tree `00ec2353b6536509f673d21712f1e23e39a4dbf4` bestätigt |
| Historische B01-Lesefassung auf SBC-05 | SHA-256 `19b8a693f2900e9cf43034fd6453d74758cd18b67213adda534c7c6aac0da79e` bestätigt |
| Lokaler HEAD | SBC-03 `8da85aec24f23af465e12bf9c15a178a7f558289` |
| Lokale B01-Fassung | SHA-256 `541b8ce5c77953cd6d48cd91cab069adfe2f6eb946117908def8e3cbafcd9f65` bestätigt |
| B01 §7 und B2-F01-R01 | Vier Commit/Tree-Paare, 42 beziehungsweise 34 Pfadprüfsummen und die Dateieinträge aller zwölf lokalen MDP01-Manifeste stimmen überein |
| P1-Anleitung und R02-Plan | Beide SHA-256-Werte stimmen mit dem P1-Bericht überein |
| Lokaler P2-Plan | SHA-256 `63f34f8b3dad9586dece0d0c04642eef63fbba1429d91eeecde030d936e48cc0` |

Der tatsächliche Zielcheckout bleibt separat zu binden. Der P1-Übermittlung fehlt der eigene HEAD-Auszug des Debian-Ziels. Auch die abgeschnittene Rückbauzeile bleibt offen.

Lokal sichtbar waren Debian 13.7, Kernel `6.12.122+deb13-amd64`, systemd-Paket `257.13-1~deb13u1`, eine einheitliche v2-Hierarchie mit `cpu`, `memory` und `pids` sowie die P1-Boot-ID [redigiert]. Im sichtbaren PID-Namensraum trägt PID 1 den Namen `[Prozessname entfernt]`. Die statisch untersuchten Dateien lassen sich deshalb hier dem laufenden Systemmanager des Notebooks nicht zweifelsfrei zuordnen.

**P1 PASS bleibt auf die administrative Bereitstellung, leere Konfiguration und berichtete Rücknahme beschränkt.** Die entfernte Slice stellt kein verfügbares P2-Blatt bereit. Die 44 synthetischen B01-Fälle liefern keine Messung der Zielspitze.

## 2. Ergebnismatrix

| Prüfpunkt | Beleg und verbleibende Lücke | Kleinster erforderlicher Schritt und Akzeptanzkriterium |
|---|---|---|
| A1 · Direkte Geburt | **Statisch belegt:** systemd kann dem Spawn-Aufruf einen cgroup-FD mitgeben. **Offen:** tatsächlich gewählter Zweig des Systemmanagers. | Für den gebundenen Manager und das konkrete Dienstblatt direkte Geburt der ersten TID mit Ziel-FD und wirksamen Limits belegen. Bei fehlender Direktplatzierung muss der Start vor jeder Geburt scheitern. |
| A2 · Gruppengrenzen | **P1 belegt:** leere Slice mit Sollwerten. **Offen:** eigenes Dienstblatt, Zeitpunkt der Wirksamkeit, Belastung und Vorfahren. | Vor erster Geburt das leere Blatt identifizieren, alle Controller und Grenzen bis zur Root prüfen und deren Wirkung ab Erstbelastung belegen. |
| A3 · Startstub und Prozesslimits | **Statisch belegt:** Spawn des Executors. **Offen:** geerbte Mappings und Limits vor dem ersten `exec` sowie vor F02. | Bereits beim ersten Stub zulässige Adressräume und Prozesslimits belegen. Den F02-Wechsel vor der ersten Zweiggeburt nachweisen. |
| A4 · Acht Tasks | **Planannahme:** sechs Grundrollen plus zwei freie Slots. **Offen:** tatsächliche Helferüberlappung und Slotfreigabe. | Lückenlose TID-Bilanz ab erster Geburt bis null einschließlich Teilstarts, Threads und laufbezogener Hilfstasks. |
| A5 · Exklusivität | **Dokumentierter Mechanismus:** Rechtebegrenzung und fehlende Delegation. **Offen:** administrative Eingriffe über Manager und cgroupfs. | Berechtigungen und Operatorbindung vorab prüfen, Änderungen und Migrationen lückenlos erfassen, bei Identitätsverlust Zugriff sperren. |
| B1 · Gruppenstopp bei acht Tasks | **Mechanismus vorhanden:** PID 1 kann vorhandene Tasks aus seiner eigenen Domäne signalisieren. **Offen:** konkreter Signalweg unter Vollbelegung. | Vorbeleg für gruppenweiten Zugriff ohne neue Taskgeburt bei acht Slots, Teilstart, Aufsichtsausfall und blockierter Writer-I/O. |
| B2 · Unabhängige Auslösung | **Dokumentiert:** Hauptprozessüberwachung und Dienstzeitlimits. **Offen:** früher Kontrollverlust bei weiterlebendem Hauptprozess. | Vor `t0` unabhängige Übernahme aller erforderlichen Auslöser und der absoluten Eskalationsfrist durch eine vorhandene Instanz belegen. |
| B3 · Abschluss | **Offen:** Ersatz-Reaping, Pipe-EOF, Rückhaltung des Blatts und Prüfung nach Beobachterende. | Den Abschluss jedes Kindes und aller Kanäle getrennt erfassen. Identitätsgebundene Leerheit vor Entfernung und vollständigen Rückbau bis `D` bestätigen. |

## 3. A – Ressourcenwirkung ab erster Taskgeburt

### Tatsächlicher lokaler Startpfad

Die lokale Binäranalyse geht über die Verfügbarkeit einer Kernel-Schnittstelle hinaus. Folgende Stellen sind in den installierten x86-64-Dateien per `objdump` nachvollziehbar. Die Adressen beziehen sich auf die untersuchten ELF-Dateien.

| Fundstelle | Statischer Befund |
|---|---|
| `libsystemd-core-257.so`, `exec_spawn` | Ermittelt den cgroup-Pfad bei `0xb6943`, ruft `posix_spawn_wrapper` bei `0xb6bfc` und enthält anschließend `cg_attach` bei `0xb6c44`. |
| `libsystemd-shared-257.so`, `posix_spawn_wrapper` | Öffnet im cgroup-Zweig den Zielpfad bei `0x21e5b8`, setzt `posix_spawnattr_setcgroup_np` bei `0x21e5d0` und die Flags `0x108` bei `0x21e6aa`. `0x100` steht laut lokalem `spawn.h` für `POSIX_SPAWN_SETCGROUP`. |
| `libc.so.6`, Spawn-Code | Bei `0xf910e` wird abhängig vom Attributbit `0x200000000` ausgewählt. Das lokale `linux/sched.h` definiert diesen Wert als `CLONE_INTO_CGROUP`. |
| `libsystemd-shared-257.so`, Fehlerzweig | Nach ausgewählten Spawn-Fehlern und Prüfung auf eine threaded cgroup kann der Wrapper die Flags bei `0x21e6e8` auf `0x8` zurücksetzen und bei `0x21e79d` erneut `pidfd_spawn` aufrufen. Dabei fehlt das cgroup-Flag. |

Damit ist `CLONE_INTO_CGROUP` im installierten Startcode konkret vorgesehen. **Die tatsächliche Verwendung beim fraglichen Start durch Host-PID 1 bleibt unbeobachtet.** Der Fehlerzweig ist für P2 entscheidend. Auch bei `Restart=no` kann innerhalb einer einzigen Startanforderung ein weiterer Spawn-Versuch stattfinden. Der statische Befund belegt weder eine erfolgreiche erste Geburt außerhalb des Blatts noch zwei gleichzeitig lebende Kinder.

Bei erfolgreichem `clone3` mit `CLONE_INTO_CGROUP` erfolgt die Zuordnung bei der Erzeugung. Bereits eingerichtete Controllergrenzen des Zielblatts und seiner Vorfahren greifen ab diesem Eintritt. Beim Spawn ohne Zielattribut kann das Kind zunächst die Platzierung des Erzeugers erben. Eine spätere Zuordnung mittels `cg_attach` kann dieses Zeitfenster und frühere Ressourcenbelastungen nicht rückwirkend schließen. Eine korrekte Rücklesung nach `exec` lässt beide Verläufe zu.

Vor dem ersten `exec` existiert bereits das Spawn-Kind. Der Wechsel über `systemd-executor` zum Beobachter kann im selben Slot erfolgen. Zusätzliche Geburten, etwa für Hooks, Einrichtung, Protokollierung oder Fehlerbehandlung, sind für die konkrete Unit nicht ausgeschlossen. Für den kleinsten Kandidaten entfallen eigene Pre-, Post- und Stop-Kommandos. Die tatsächliche TID-Kontinuität bleibt nachzuweisen.

### Grenzen und Operatorvertrauen

Das frisch erzeugte Dienstblatt muss vor der ersten Geburt exklusiv, leer, vom Typ `domain` und ohne Untergruppen sein. Bei einer umgebenden Slice gelten deren Grenzen hierarchisch. Die P2-Anforderung an die Identität und Rücklesung des tatsächlichen Blatts bleibt bestehen. Zwischen interner Realisierung durch PID 1 und Spawn ist bislang kein belegter Punkt für die verlangte Vorabbindung mit gehaltenem FD vorhanden.

Unverändert gelten `pids.max=8`, `memory.max=268435456`, `memory.swap.max=0` und `cpu.max=50000 100000` µs ohne Burst. Erforderlich sind freie Vorfahrenkapazität, Ausschluss von Swap- und zswap-Ausweichpfaden sowie Belege für Speicherbelastungen einschließlich Cache, Scratch, tmpfs und Pipes. Mögliche kurzzeitige Überschreitungen bei `memory.max` bleiben zu bewerten.

**Die direkte cgroup-Geburt löst das Problem der geerbten Prozesslimits nicht.** `LimitAS=` im Dienst belegt keine Begrenzung des von PID 1 geerbten Adressraums vor der ersten Limitsetzung. Für den ersten Stub sind vorhandene Mappings und weiche wie harte Grenzen von höchstens 256 MiB erforderlich. Vor der ersten F02-Geburt gelten 128 MiB einschließlich `unshare` und Bootstrap. Hinzu kommen insgesamt höchstens 2 GiB VA, 120/8 CPU-Sekunden je Host-/F02-Prozess, Core-Verbot und sämtliche bisherigen Schreib-, Ausgabe- und Isolationsgrenzen. Ein zu großer geerbter Adressraum wäre bereits ein Ausschlussgrund.

Für die Exklusivität sind fehlende Delegation, fehlende Schreibrechte der Laufrollen auf cgroupfs, ausgeschlossene Managerrechte für Migration und Eigenschaftsänderungen sowie eine eindeutige administrative Zuständigkeit erforderlich. Privilegierte Administration kann weiterhin Prozesse verschieben oder Grenzen ändern. `pids.max` allein verhindert administrative Migration nicht zuverlässig. Das verbleibende Vertrauen gilt ausschließlich für die gebundene Administration mit Eingriffsverzicht während des Fensters. Ungeklärte Änderungen, Fremdeintritte oder Beobachtungslücken sperren die Annahme.

## 4. B – Unabhängiger Rückfallstopp

### Reichweite des Systemmanagers

Die lokalen Handbuchseiten `systemd.service(5)`, `systemd.kill(5)` und `systemd.timer(5)` beschreiben die verfügbaren Mechanismen. Die installierte Funktion `cg_kill_recursive` enthält Aufrufe von `cg_kill`, Untergruppenenumeration und rekursiver Verarbeitung. Daraus folgt kein Beleg, dass der konkrete Dienststopp atomar über `cgroup.kill` läuft.

PID 1 kann aus seiner bestehenden Managerfunktion heraus Signale senden, ohne dafür einen neunten Task im Blatt zu erzeugen. Auch ein bereits berechtigter Schreibzugriff auf `cgroup.kill` benötigt keinen zusätzlichen Prozess und kommt für die harte Eskalation infrage. Die Zuordnung zum richtigen Blatt, die tatsächlich verwendete Operation und deren Verfügbarkeit bei voller Belegung bleiben offen. Ein laufbezogener D-Bus-Client, Timer-Hilfsdienst oder Cleanup-Prozess zählt in der Bilanz.

| Einstellung oder Ereignis | Reichweite für P2 |
|---|---|
| `KillMode=control-group` | Erfasst beim Dienststopp die verbleibende Gruppe. Die normale geordnete Wait-Folge muss vor einer pauschalen Signalisierung geschützt sein. |
| `SendSIGKILL=yes` | Ermöglicht die abschließende harte Eskalation. Zeitpunkt, Signalzustellung und tatsächliches Ende sind getrennt zu belegen. |
| `Restart=no` | Unterbindet automatische Dienstneustarts. Interne Spawn-Ausweichpfade und externe erneute Aktivierung sind separat zu prüfen. |
| Hauptprozess endet | Bei `ExitType=main` und `RemainAfterExit=no` ist der Beobachterverlust für den Manager erkennbar. Teilstart und Übergänge vor verlässlicher Hauptprozessbindung bleiben offen. |
| F04 oder Koordinator fällt aus, Beobachter lebt | PID 1 erhält daraus allein kein verlässliches sofortiges Stoppereignis. Dasselbe gilt für blockierte Writer-I/O. |
| `TimeoutStartSec=`, `RuntimeMaxSec=`, `TimeoutStopSec=` | Begrenzen einzelne Dienstphasen. Aktivierungszeit, frühester Auslöser und Abschluss des Rückbaus haben unterschiedliche Bezugspunkte. |

### Absolute Fristbindung

Vor `t0` muss die unabhängige Instanz die konkrete Domäne und Frist übernommen haben. Auf `CLOCK_BOOTTIME` gilt für den frühesten Auslöser `a`:

- Spätestens bei `t0 + 20 s` beginnt der Stopp. READY, Ablehnung, Teilfehler, Kontroll- oder Evidenzverlust und Identitätsabweichung lösen ihn früher unmittelbar aus. Weitere Starts sind dann gesperrt.
- `D = min(a + 10 s, t0 + 30 s)`. Bei Resttasks erfolgt die gruppenweite Eskalation spätestens bei `D − 5 s`.
- Zusätzlich gelten die äußeren 120/60/180 Sekunden mit `min(a + 60 s, t0 + 180 s)` und fünf Sekunden Reserve. Bis zur jeweils früheren Grenze muss die Bereinigung abgeschlossen sein.

Ein bei `t0 + 2 s` verlorener Koordinator verlangt spätestens bei `t0 + 7 s` die Eskalation und bei `t0 + 12 s` den Abschluss. Ein fest auf 20 Sekunden gesetzter Laufzeittimer verfehlt bereits diesen Fall.

Die lokale Timer-Dokumentation beschreibt für `WakeSystem=yes` eine während Suspend fortschreitende BOOTTIME-Uhr. Die Timeraktivierung allein belegt weder eine unmittelbare gruppenweite Stoppaktion noch die zeitgerechte Reaktion auf frühere Fehler. Auslösegenauigkeit, Managerlatenz und die weitere Jobverarbeitung verbrauchen Fristbudget. Suspend-Schutz bleibt erforderlich. Für den vorhandenen Pfad fehlt eine vorab übernommene, vom Writer und Koordinator unabhängige Bindung an `a`, `D − 5 s` und `D`.

### Abschlussbelege

| Ereignis | Erforderlicher eigener Nachweis |
|---|---|
| Stoppauftrag und Signal | Auslöser, BOOTTIME, gebundene Unit und Blattidentität, Auftrag, Signalweg und Ergebnis |
| Tatsächliches Ende | Je TID/TGID Geburtskennung, Exit-Zeit und tatsächliche Slotfreigabe. Blockierte Kernel-I/O kann das Ende trotz SIGKILL verzögern. |
| Wait und Reaping | Eltern- oder Adoptivbeziehung und Wait-Status jedes Kindes. Beim Ausfall des Beobachters muss die Ersatzinstanz feststehen und die Statusbelege erhalten. |
| Pipe-EOF | Letztes Schreibende einschließlich aller Duplikate geschlossen und EOF am Lesepunkt beobachtet. Ein Prozess kann seine Pipe vor dem Ende schließen, ein Nachfahre kann sie weiter offen halten. |
| Leerheit | Nach Beobachterende vor automatischer Entfernung am gehaltenen Blatt Boot-ID, InvocationID, Erzeugungskennung, Gerät/Inode, FD und Pfad abgleichen. `pids.current=0`, leere `cgroup.procs` und `cgroup.threads`, `populated 0`, keine Untergruppen und gesperrter Fremdeintritt. |
| Rücknahme | Bis `D` eigene Ressourcen von innen nach außen entfernt, Jobs abgeschlossen, Units, Pfade, temporäre Dateien und Rechte bereinigt, Boot-ID und ursprüngliche Controllerweitergabe bestätigt. |

Ein gehaltener Verzeichnis-FD dient der Identitätsprüfung. Die nötige Rückhaltung gegen automatische Entfernung ist eigens zu belegen. Weder ein erfolgreicher `StopUnit`-Auftrag noch SIGKILL oder das Verschwinden der Unit bestätigt den fristgerechten Abschluss.

## 5. Annahmegrenze und Schlussentscheidung

Der kleinste erforderliche Schritt ist die **Vorabqualifikation des vorhandenen konkreten Dienstpfads**. Dafür müssen zwei Bedingungen gemeinsam erfüllt sein.

1. **Geburt:** Der gebundene Manager muss das bereits abgenommene Blatt beim ersten Spawn zwingend verwenden. Ein Ausweichen auf Geburt außerhalb des Blatts muss vorab ausgeschlossen sein. Dazu gehören die anfänglichen Prozesslimits, alle Starthelfer und die verlustfreie Beobachtung ab der ersten TID.
2. **Stopp:** Eine vorbestehende allgemeine Instanz muss vor `t0` die früheste Störung eigenständig erkennen, bei acht Slots und blockiertem Writer ohne neue Geburt gruppenweit handeln und nach Ausfall des Beobachters Reaping, Leerheit und Rücknahme bis `D` nachweisen können.

Für beide Bedingungen fehlen Vorabbelege. Insbesondere wäre eine ausschließlich erfolgreiche Beobachtung des direkten Spawn-Zweigs unzureichend, solange der Ausweichpfad für den gebundenen Start erreichbar bleibt. Die untersuchten Service-Einstellungen liefern auch keine unabhängige Abschlussbeobachtung nach dem letzten internen Task.

Für ein späteres **PASS – OBSERVED PATH** gelten zusätzlich das vollständige Originalstaging, sechs überlappende Grundrollen, genau ein isolierter Platzhalterstart mit identitätsgebundenem READY und die lückenlose Bilanz aller Geburten, `exec`-Übergänge, Enden und Slotfreigaben bis null. Sechs Grundrollen lassen zwei Slots für `ldd` und Loader beziehungsweise Launcher und Bootstrap oder PID 1. Ein zusätzlicher überlappender Helfer benötigt Slot neun. Nur eine im Originalpfad erforderliche und eindeutig dem Blatt zugerechnete Ablehnung mit `pids.events:max`, passendem Aufruf und fehlender Geburt trägt **RESOURCE LIMIT REACHED**. `EAGAIN` allein genügt nicht.

Schutzverletzungen, Fristbruch und unbelegte Bereinigung haben als **FAIL** Vorrang. Bei gesicherter Bereinigung und unklarer Überlappung oder Ablehnungsursache gilt **INCONCLUSIVE**. Die ursprünglichen Belege sind mit Identitäten und Bytedigests vor der Entscheidung zu binden und nach Wait sowie bei Bestätigung erneut abzugleichen. Persistenz- oder Replayfehler stoppen den Verlauf. Alle Verläufe bleiben erhalten.

**Endentscheidung: P2 BLOCKED.** Keine unmittelbare Startvorbereitung und keine Einzelprobe. P1 behält seinen engen administrativen PASS. Die Untersuchung endete mit dem lesenden Abgleich. Es gab keine Dateiänderung, Testausführung, Aktivierung oder Netzwerknutzung.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED**
