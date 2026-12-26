> SBC-06 · BLOCKED. Alle Bash-Anleitungen sind prospektiv. Jede Ausführung erfordert eine separate Owner-Freigabe. Frühere Genehmigungen sind verbraucht.

# R08-B01-R02-P1 · Temporäre Bereitstellung auf dem Debian-Notebook

v0.1.0 · **P1 offen · P2 BLOCKED**

Eine leere transiente Slice lässt sich als administrative Vorstufe planen.
Die bestehende Evidenz reicht weder für den begrenzten Eintritt ab Geburt
noch für die unabhängige fristgerechte Schließung. Die Anleitung endet
deshalb beim Rückbau der leeren Slice. Kein Kommando zur Bereitstellung
oder Rücknahme wurde ausgeführt.

## Bindung

- SBC-05, `9d22b756c3895c5a05970ce473585062a2f15b7a`, dort R08-B01
  v0.1.0, redaktionelle Lesefassung. Lokaler HEAD bei Aufnahme
  `8da85aec24f23af465e12bf9c15a178a7f558289`. Die Zielgleichheit ist offen.
- [R02-Prüfplan](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md) einschließlich der dort
  überlieferten R01-Befunde (Status offen, zwei historische F02-Prozesse,
  vier Identitäten als Beobachtungsgrenze). Ein eigener R01-Bericht war
  lokal nicht auffindbar. [B01 §§1–3 und 8](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md)
  bindet das über F05-R01 genehmigte Profil F05 §§4–5 und 44/44 synthetische Fälle.
- Historische Bezüge im selben Verzeichnis: G02-F07 Unified Resource
  Enforcement and Session Supervision Feasibility Assessment (SBC-02,
  Terminal-Scope mit memory und pids), K3-A Component Qualification Plan
  v0.1.2 (Manager-Socket und fehlende unabhängige Einbettung), TQ01
  [Quellinventar](qualification/k3a_tq01/SOURCES.md) und
  [TQ01-P1](ECA-01-EXP-G02-F07-K3-A-TQ01-P1-Administrative-Endpoint-Provisioning-Preparation-v0.1.0.md)
  mit P0-R01 PARTIAL und gesperrter Bereitstellung. Übernommen ohne
  Neuqualifikation. Auch die harmlose Einzelprobe braucht eigene Stoppbelege.

## P1-A · Sicht der lesenden Sitzung

Debian 13.7 trixie, Kernel 6.12.122+deb13-amd64, installiertes Paket systemd
257.13-1~deb13u1. Das Managerbinary und systemd-run sind vorhanden, der
Befehl systemd fehlt im PATH. Sichtbare PID 1 ist [Prozessname entfernt]. Die laufende
Hostversion bleibt unbestätigt. [Sitzungsdaten entfernt]
[Sitzungsdaten entfernt]
Die abgebildeten Eigentümer belegen keine Hostvollmacht. Zuständig für
die geplante Slice ist der Systemmanager unter einem vom Owner benannten
Hostadministrator. Weder Delegation noch Polkit-Befugnis sind nachgewiesen.

| v2-Ebene | verfügbar | an Kinder weitergegeben | pids.max |
|---|---|---|---|
| Wurzel | cpuset cpu io memory hugetlb pids rdma misc | cpu memory pids | entfällt |
| system.slice | cpu memory pids | memory pids | max |
| user.slice | cpu memory pids | cpu memory pids | max |
| [private Ebene] | [redigiert] | [redigiert] | [redigiert] |
| [private Ebene] | [redigiert] | [redigiert] | [redigiert] |
| app.slice | cpu memory pids | memory pids | max |
| Terminal-Slice | memory pids | memory pids | max |
| [private Ebene] | [redigiert] | [redigiert] | [redigiert] |

Alle gezeigten Nichtwurzelebenen melden memory.max und memory.swap.max
jeweils max, cpu.max soweit vorhanden max 100000. Dort ist cgroup.kill
sichtbar. Am Root fehlen cgroup.kill und cgroup.events. Vorhandensein
belegt keine Schreibrechte. Den geteilten Terminalpfad ausschließen.

## P1-B · Kleinste leere Domäne

Eine neue Slice ohne Bindestrich im Stamm direkt unter der v2-Wurzel
vermeidet zusätzliche Vorfahren. Als leeres Blatt nur für P1 halten.
Eine spätere Service-Unit erzeugt regelmäßig eine eigene Untergruppe.
Damit wäre die Slice eine Hülle und der Dienst ein neues Blatt. Die
P1-Abnahme lässt sich darauf nicht übertragen. Ein Scope mit nachträglicher
PID-Zuordnung scheidet aus. Kernelkandidat für direkte Geburt ist clone3
mit CLONE_INTO_CGROUP und vorab gebundenem Ziel-FD. Verfügbarkeit im
tatsächlichen Startpfad, Rechte und geschlossene Migration sind offen.

| Einstellung | Rücklesewert und Bedeutung |
|---|---|
| TasksMax=8 | pids.max=8 einschließlich Threads und temporärer Stubs |
| MemoryMax=256M | memory.max=268435456 B gemäß engerem R02-Vorschlag. Abstand zu 384 MiB, mögliche kurzzeitige Überschreitung und Erstbelastung bleiben nachzuweisen. |
| MemorySwapMax=0 | memory.swap.max=0, zusätzlich leere Swap-Bilanz und Ausschluss von zswap-Ausweichpfaden prüfen |
| CPUQuota=50%, CPUQuotaPeriodSec=100ms | cpu.max=50000 100000, kein Burst. Bandbreite unter einem Kernäquivalent, keine Affinitätsgarantie. |
| LimitAS=256M:256M | Nur für einen späteren Serviceprozess und dessen Erben. Keine Wirkung als Slice-Limit. F02 benötigt 128 MiB weich und hart vor der ersten Zweiggeburt. |

Die Summe bleibt nur bei durchgehender Bindung aller Adressräume unter
oder gleich 8 × 256 MiB = 2 GiB. Ein nach dem Fork gesetztes Limit deckt
den Startstub und geerbte Mappings nicht ab. Dem gemeinsamen Writer
pauschal 128 MiB zu geben würde den Hostpfad verändern. Der rechtzeitige
Zweigwechsel ist unbelegt. Host/F02 behalten 120/8 CPU-s, Core-Verbot,
alle Einzel-, Ausgabe-, kumulativen Schreib-, Offline- und Isolationsgrenzen.

| Phase | Gleichzeitig zu bilanzieren | Slots im Modell |
|---|---|---:|
| Leere P1-Slice | keine Nutzprozesse | 0 |
| Start | erster Startstub, nur bei nachgewiesenem exec im selben Slot zum Beobachter, dann Stoppkanal und Bash/Entry | 1 → 3 |
| Aufbau | zusätzlich R06-run, F04-Aufsicht, R02-Writer mit Controller | 4 → 6 |
| Staging | sechs plus ldd und Loader seriell, jeweils reapen | 7 → 8 → 6 |
| Start und READY | sechs plus unshare/exec Bubblewrap und Bootstrap oder PID 1 | 7 → 8 |
| Überlappungsfall | sechs plus Launcher, Bootstrap und PID 1 | 9, verweigern |
| Stopp und Rücknahme | Stopp und Beobachter bereits enthalten, Sandbox reapen, Writer, Aufsicht, run und Eintrittsrollen schließen | 8 → 6 → 0 |

Jeder gleichzeitig zusätzliche Executor, Pre-/Post-Hook, Logger, Thread,
Messclient, Stopper oder Startrest kostet mindestens einen weiteren Slot.
Auch die Vorstufe außerhalb des Blatts wäre zu zählen und bereits ein
Platzierungsfehler. Nur vorbestehende allgemeine Managerfunktion und
menschliche Bedienung erzeugen keinen Zusatzslot. Die untenstehenden
Verwaltungsclients sind ausschließlich für die getrennte, leere P1-Phase
vorgesehen. Im P2-Fenster einschließlich Schließung sind solche Hilfsaufrufe
ausgeschlossen. Die tatsächliche Spitze bleibt offen.

## P1-C · Unabhängigkeit und Fristen

Für einen späteren Dienst wären KillMode=control-group, SendSIGKILL=yes,
Restart=no und ein begrenztes TimeoutStopSec Kandidaten. Ein früher
Hauptprozessverlust muss auch bei Teilstart den Stopp auslösen. Eine Slice
selbst besitzt keinen solchen Hauptprozess. RuntimeMaxSec eines Dienstes
deckt den Vorlauf vor Aktivierung und eine frühere Störung nicht zuverlässig
ab. TimeoutStartSec und TimeoutStopSec ergeben zusammen keine absolute
BOOTTIME-Garantie. Die vorhandenen Rollen dürfen bei Kontrollverlust,
OOM oder vollem pids-Budget keine weitere Geburt zum Stoppen benötigen.

Ab t0 vor Eintritt gelten 120/60/180 s auf BOOTTIME, spätestens
min(Auslöser + 60 s, t0 + 180 s), Eskalation 5 s vorher. R02 verschärft
auf 20/10/30 s und min(Auslöser + 10 s, t0 + 30 s) mit gleicher Reserve.
READY, Fehler, Aufsichtsverlust oder Frist lösen sofort Stopp aus.
Suspendauflagen bleiben bestehen. Der Manager müsste unabhängig den
frühesten Auslöser erkennen und die Eskalation auch bei blockierter
Kontrolle fristgerecht bedienen. Diese Bindung ist offen.

1. Stoppauslösung mit Zeit und Domänenkennung erfassen.
2. Gruppenweite Signalisierung einschließlich verbliebener Nachfahren
   über bestehenden Manager oder vorab berechtigtes cgroup.kill vorsehen.
   Selbst SIGKILL kann bei ununterbrechbarer I/O ausstehen.
3. Tatsächliche Enden und Wait-Ergebnisse durch Eltern und zuständige
   Reaper einschließlich verwaister Kinder separat belegen.
4. Nach dem letzten Task dieselbe noch gehaltene Domäne leer bestätigen.
   Weder ein erfolgreicher Job noch ein verschwundener Pfad genügt.

Für den letzten Schritt fehlt ein nachgewiesener unabhängiger Beobachter
mit durchgehender Identitätsbindung vor automatischer Entfernung. Auch
die physische Beendigung bei blockierter I/O ist zeitlich ungesichert.
**BLOCKED** für den unabhängigen Rückfallstopp.

## P1-D · Manuelle Anleitung nach separater Entscheidung

Alle folgenden Blöcke sind Vorlagen. Nur in einer bereits autorisierten
Host-Shell mit Systembuszugriff, bestätigtem Systemmanager und ohne
interaktive Rechteerweiterung verwenden. Vorher Zuständigkeit für
StartTransientUnit, StopUnit und erforderlichenfalls ResetFailedUnit
auf genau diese neue Slice sowie Einsicht in deren Kerneldateien klären.
Bei Namenskonflikt, abweichendem Ziel oder unklaren Rechten abbrechen.

**1 · Lesend, mit lokalen Shellvariablen.** Ausgangswerte im vorhandenen
Owner-Protokoll festhalten. Die Unit muss frei von Dateien, Drop-ins,
Ladezustand und Jobs sein. Auch hierarchische Standard-Drop-ins prüfen.

```bash
u=mdp01r02p1.slice
r=/sys/fs/cgroup
d=$r/$u
cat /etc/os-release /proc/sys/kernel/random/boot_id /proc/1/comm
uname -r
git rev-parse HEAD
systemctl --system show -p Version -p SystemState
stat -fc %T "$r"
cat "$r/cgroup.controllers" "$r/cgroup.subtree_control"
systemctl --system list-units --all "$u"
systemctl --system list-unit-files "$u"
systemctl --system list-jobs
test ! -e "$d"
```

Nur bei bestätigtem SBC-05, cgroup2fs, unveränderter Root-Weitergabe
cpu memory pids und freiem Namen fortfahren. Fehler von Abwesenheit
unterscheiden. Keine Controller nachschalten.

**2 · Zustandsändernd, nur P1.** Ein einziger transienter Slice-Auftrag
ohne Startprogramm. Bei Fehler zuerst auf Teilanlage prüfen, nie blind
wiederholen oder eine fremde Unit stoppen.

```bash
busctl --system --allow-interactive-authorization=no call org.freedesktop.systemd1 \
  /org/freedesktop/systemd1 org.freedesktop.systemd1.Manager StartTransientUnit \
  'ssa(sv)a(sa(sv))' "$u" fail 6 TasksMax t 8 MemoryMax t 268435456 \
  MemorySwapMax t 0 CPUQuotaPerSecUSec t 500000 CPUQuotaPeriodUSec t 100000 \
  Description s 'MDP01 R02 P1 empty domain' 0
```

**3 · Lesend.** Jobabschluss abwarten, aktive transiente Unit, eindeutige
InvocationID und ControlGroup exakt /mdp01r02p1.slice verlangen. Boot-ID,
InvocationID und Gerät/Inode festhalten. Verzeichnis-FD bis zur Rücknahme
offen halten. Jede fehlende Pflichtdatei oder Abweichung sperrt die Abnahme.

```bash
systemctl --system show "$u" -p ActiveState -p Transient -p InvocationID -p ControlGroup -p DropInPaths
exec {leaf}<"$d"
b=/proc/$$/fd/$leaf
stat -Lc '%d:%i' "$b" "$d"
cat "$b"/{cgroup.type,cgroup.controllers,cgroup.subtree_control,pids.max,memory.max,memory.swap.max,cpu.max}
cat "$b"/{pids.current,pids.events,memory.current,memory.swap.current,memory.events}
ls -l "$b"/{cgroup.kill,cgroup.events}
ls -A "$b/"
```

Domain-Typ domain, keine Untergruppen, keine fremden Schreibrechte,
keine Vorlast und die Tabellenwerte verlangen. Falls vorhanden cpu.max.burst
und memory.zswap.current auf null prüfen. Root-Werte erneut vergleichen.
Die leere Slice ermöglicht nur Konfigurationsabnahme. Vererbung, wirksame
Durchsetzung und Rückfallstopp bleiben ohne vorhandene Wirkungsbelege offen.
Vor P2 wären unabhängige Fristbindung und Stoppzugriff vor t0 zu bestätigen.
Es gibt keinen belegten Aktivierungsbefehl dafür. Hier endet die Vorbereitung.

**4 · Lesende Schließungsprüfung vor Entfernung.** Erneut identische
Boot-ID, InvocationID, Pfad und beide Gerät/Inode-Paare verlangen.
Bei Identitätsverlust keine namensbasierte Rücknahme. Bei unerwartetem
Besatz sperren und an die zuständige Administration übergeben.

```bash
cat /proc/sys/kernel/random/boot_id
systemctl --system show "$u" -p InvocationID -p ControlGroup
stat -Lc '%d:%i' "$b" "$d"
cat "$b"/{pids.current,cgroup.procs,cgroup.threads,cgroup.events}
```

Erforderlich sind 0 Tasks, beide Listen leer und populated 0 bei weiterhin
ausgeschlossenem Fremdeintritt. Eine manuelle Folge von Abfragen allein
schließt einen zwischenzeitlichen Austausch nicht aus.

**5 · Zustandsändernder Rückbau nur der eigenen leeren Slice.**
Bei bestätigter eigener Fehlereinheit nach Sicherung der Befunde zusätzlich
gezielt `systemctl --system --no-ask-password reset-failed "$u"` verwenden.
Bei Teilanlage ohne sichere Zuordnung bleibt der Rückbau offen.

```bash
systemctl --system --no-ask-password stop "$u"
exec {leaf}<&-
```

**6 · Lesend.** Schritt 1 wiederholen. Job beendet, Pfad und Unit entladen,
keine transiente Datei oder Restressource, gleiche Boot-ID, Root-Controller
und ursprüngliche Konfiguration verlangen. Abweichungen protokollieren,
bei ungeklärtem Rest keine Abnahme. Journalhistorie bleibt erhalten.
Ein späterer Neuaufbau benötigt eine neue Identitätsbindung.

## P1-E · Entscheidungsvorlagen

**P1 · offen, keine Genehmigung.** Owner ___ Datum ___ Host/Boot ___
Administration ___ Entscheidung ___. Umfang ausschließlich Schritt 1–6
für die leere flüchtige Slice mit acht Slots, 256 MiB, Swap 0 und 50 %
CPU einschließlich Rücknahme. Abnahmeprotokoll ___ . Kein Prozessstart
in der Slice. Die fehlenden Eintritts- und Stoppgarantien bleiben offen.

**P2 · BLOCKED.** Owner ___ Datum ___ frische Zielbindung ___ P1-Abnahme ___.
Separat zu entscheiden wäre genau eine R02-Probe mit sechs Grundrollen,
Originalstaging, einem isolierten PID-1-Platzhalter, READY, Stopp, Wait
und Cleanup unter den obigen Grenzen und dem R02-Messprofil. Erforderlich
sind erneut geprüfte wirksame Grenzen ab Geburt, vollständige Taskbilanz,
unabhängiger Rückfallstopp und identitätsgebundene Schließung. P1 erteilt
keine Startfreigabe. EXP-G02 bleibt HOLD, EXP-G03 NOT AUTHORIZED und
PRQ-10 HOLD-NOT-AUTHORIZED. Keine Pilotfreigabe.
