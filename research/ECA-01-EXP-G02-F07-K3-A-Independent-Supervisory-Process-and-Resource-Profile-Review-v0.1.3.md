# EXP-G02-F07 — K3-A v0.1.3

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.
## Independent Supervisory Process and Resource Profile Review

**Statische Prüfung · Ausführung BLOCKED.** Ein fünfter Task kann unabhängig
vom Adapter den Arbeitsbaum stoppen und dessen Leerheit nach Adapterende
prüfen. Er kann den letzten Nachweis für die Gesamthülle, zu der er selbst
gehört, nicht erbringen. Der vorhandene systemd-Systemmanager bietet einen
eigenständigen Notstopp für den Supervisor-Ausfall; ein fristgebundener
administrativer Start- und Abschlussendpunkt für K3-A ist auf dem Notebook
weiterhin nicht nachgewiesen.

**Bevorzugte Entwurfsvariante: C.** Ein gemeinsamer innerer Adapter/Koordinator
und ein separater Supervisor bieten für A1–A3 dieselbe äußere Stopp- und
Beobachtungsgrenze wie B bei vier statt fünf Tasks. Diese Präferenz ist
eine Entwurfsentscheidung. Weder ein Ressourcenprofil noch die Umsetzung
oder Ausführung sind damit genehmigt.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
F03-D bleibt **STOP / HOLD, 0/11 ausgeführt**. F03-D und R02 behalten ihre
eigenen Profile und Nachweispflichten; kein RR-Gate wird geschlossen.

## 1. Quellen, Herkunft und statischer Zielbefund

| Prüfgrundlage | Lokal verifizierter Befund |
|---|---|
| SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71` | Commit und Tree `906b7d1364c4eed9a5bce6b21845c286f358d134` vorhanden; Commit ist Vorfahr von SBC-02. Alle 54 Inventarzeilen stimmen mit den Blobs am angegebenen Commit überein. |
| SBC-02 `a392ae13df3472d629600e30764a3b7a30107193` | `HEAD`, Tree `e714e613d84c3e300d627ab89ac7853d454641ee`; alle 40 Inventarzeilen stimmen mit den Blobs am Commit überein. Index und getrackter Arbeitsbaum entsprechen dem Commit. |
| [Plan v0.1.1](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.1.md) und [Plan v0.1.2](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.2.md) | Beide lagen vor der Prüfung ungetrackt vor. v0.1.1 ist im Originalmanifest gebunden (`8bffe6fe0d0ac69c67898c3aba51435fa4a0b070b54a30abf32dbd573ff65da0`). v0.1.2 ist prospektiv und separat als gelesene lokale Fassung identifiziert (`fb0ac5c13e01edc581e54e743e0ce823999852cb8c17bd6ce7ef00a075b6be90`); es gehört nicht zur Originalbindung. |
| [README](qualification/k3a/README.md) und [SHA256SUMS](qualification/k3a/SHA256SUMS) | Alle 28 Einträge im Arbeitsbestand stimmen, einschließlich README, Plan, drei Herkunftsdokumenten, Quell-/Testdateien, Build-Regeln, statischen Linkereingaben und drei Lieferartefakten. Die drei Herkunftsdokumente stimmen zusätzlich mit den SBC-02-Blobs überein. |
| Gesichertes Original im privaten K3-A-Originalarchiv | `SHA256SUMS.original` ist bytegleich mit dem Repository-Manifest (`f92184e700710db05ba32eaa85da9124eda43f5a543670d65c406ed937eb4540`). `SHA256SUMS.bound` enthält dieselben 28 Pfad-/Digest-Bindungen relativ zum Sicherungsroot; 28/28 stimmen. `SHA256SUMS.build-directories`: 25/25, einschließlich Maps, Objekten und Testbinärdateien. |
| Älterer K3-A-Entwurf v0.1.0 | Der in der README benannte lokale Download stimmt mit dem dortigen Digest `dba3927743c076fbdd78519a56c6b553db7296b1747b3388a8ceea2b1c370782` überein. Er ist als nicht genehmigt und nicht ausgeführt gekennzeichnet. Die Datei belegt weder einen Ableitungspfad zu v0.1.1 noch ein genehmigtes Ressourcenprofil. |

| Lieferartefakt v0.1.1 | SHA-256 in Arbeitsbestand, gesichertem Original und gesichertem Rebuild |
|---|---|
| `k3a-worker` | `dc87d29b712abeeb3b8a2db132323204c5fc93087cf5b1017ca27ad88518c108` |
| `k3a-coordinator` | `59167ef6e0c3a901eda3c0ca3f504fbeaf5d7025b003d3b91bb1925c97482f7a` |
| `libk3a-observer.a` | `41a461aea2377e6df28014cb903801540aac7fcb8e26d0714e1459918b3b906d` |

`readelf` zeigt für Worker und Koordinator keinen ELF-Interpreter und
keine dynamische Sektion; `ar` listet `observer.o`, `contract.o` und
`linux_io.o`. Die README dokumentiert historische Analyzer- und synthetische
Vertragstests mit ersetzten Kernel-/I/O-Aufrufen. Die gebundenen Build- und
Testartefakte belegen ihre Identität; sie sind kein erneuter Testbefund
und kein Nachweis auf dem Zielkernel. `observer.c` enthält Aufsichtsfunktionen
zum Einbetten und keine eigenständige äußere Instanz. `watch_begin()` nimmt
seine eigene aktuelle Zeit; `watch_arm()` erwartet vier Plätze und einen
vorhandenen Koordinator; `watch_reap()` erwartet Elternschaft. Der
Koordinator setzt die v0.1.1-Topologie und seinen Pipe-/FD-Vertrag voraus.
Ein Supervisor, Adapter oder administrativer Abschlussvertrag für v0.1.2
oder v0.1.3 ist durch diese Artefakte nicht gebunden.

Die gebundene [F07-Bestandsaufnahme](ECA-01-EXP-G02-F07-Unified-Resource-Enforcement-and-Session-Supervision-Feasibility-Assessment-v0.1.0-SBC-02-Redacted-v0.1.0.md)
ist die SBC-02-Redaktionsfassung. [F07-F01](ECA-01-EXP-G02-F07-F01-Unified-Session-Supervisor-Architecture-and-Target-Environment-Specification-v0.1.0-Chat-Reconstruction.md)
ist eine Chat-Rekonstruktion; der historische PASS in
[F07-F02](ECA-01-EXP-G02-F07-F02-Executable-Session-Supervisor-Reference-Model-v0.1.0.md)
betrifft ausschließlich das symbolische Modell. Die dort dokumentierte
R02-F04/F05-Quellenlücke liefert keine Zusatzanforderung für A1–A3.

**Notebook, nur lesend:** Debian 13.7, Kernel `6.12.122+deb13-amd64`,
PID 1 `systemd` in `/init.scope`, installiertes Paket `257.13-1~deb13u1`,
`systemd-executor` als Datei vorhanden. Der cgroup-v2-Mount bietet `pids`
an; `pids` steht auch in `cgroup.subtree_control` der Hierarchiewurzel.
`/run/systemd/private` wurde als root-eigener Socket mit Modus `0700`
gelesen (v0.1.2 dokumentierte historisch `0600`). Daraus folgt weder
Autorisierung noch eine Bindung der aktiven Manager-Bytes. `/sys/power/state`
listet `freeze mem`; eine wirksame Suspend-Regel oder Wecklatenz ist damit
nicht belegt. Der aktuelle Wert von `core_pattern` ist `core`, kein
Pipe-Handler; die Einstellung für einen später gebundenen Lauf ist erneut
zu bestätigen. Mechanismusgrundlagen: lokal installierte Manpages
`systemd.service(5)`, `systemd.kill(5)`, `systemd.exec(5)`,
`systemd.resource-control(5)`, `systemd.unit(5)`, `systemd.timer(5)`,
`org.freedesktop.systemd1(5)`, `cgroups(7)` und `timerfd_create(2)`.
Dokumentierte Schnittstellen ersetzen keine Prüfung des Start-,
Delegations- und Retention-Pfads auf diesem Boot.

## 2. Architekturvergleich und administrative Vertrauensgrenze

| Variante | Entwicklung und Administration | Fehlerunabhängigkeit und Ressourcendurchsetzung | Nachweisbarkeit und operativer Aufwand |
|---|---|---|---|
| **A — v0.1.2: vier Tasks** | Adapter neu; Koordinator und Observer anpassen. Eine transiente Slice und ein Dienst mit Adapter als `MainPID`. Vorbestehender Endpunkt außerhalb der Slice erforderlich. | Koordinator und Adapter sind getrennt. PID 1 kann auf Adapterende und konfigurierte Timeouts reagieren. Bei blockiertem Adapter fehlt der gebundene absolute Stopp- und Beobachtungspfad. Hülle `4`, Worker-Blatt `2`. | Wenige Laufrollen; zentrale Nachweise für `t0`, Startsperre, Retention und Abschluss bleiben beim nicht gebundenen Endpunkt. **BLOCKED.** |
| **B — fünf Tasks** | Zusätzlich neuer einkanaliger Supervisor; Adapter-Prozessgrenze bleibt. Dieselbe Zahl von Manager-Units als Zielannahme: Supervisor als `MainPID`, Adapter als sein Kind in separatem Arbeitsbaum. Delegation und Rechte für diese Trennung neu binden. | Supervisor hat eigenen Timer, Startgatter und Stoppzugriff für den Arbeitsbaum. Adapter-/Koordinatorblockade kann ihn nicht über deren IPC oder Dateischreiber anhalten. Hülle `5`, Arbeitsbaum `4`, Blatt `2`; PID 1 bleibt Rückfall für die Gesamthülle. | Nach Adapterende unabhängige Arbeitsbaumprobe; zusätzliche Nachrichten, Wait-/Adoptionsübergänge und Rechte zu prüfen. Supervisor-Ende und Gesamthüllenprobe bleiben administrativ. **Prospektiv, BLOCKED.** |
| **C — vier Tasks mit getrenntem Supervisor** | Adapter- und Koordinatorfunktionen im selben inneren Task zusammenführen; Supervisor und dessen Verwaltungsrechte separat halten. Gleiche administrativen Voraussetzungen wie B; gemeinsame innere Rechte neu minimieren und binden. | Ein innerer Ausfall umfasst dann beide Funktionen. Supervisor kann den gesamten inneren Arbeitsbaum weiterhin unabhängig stoppen und beobachten. Hülle `4`, Arbeitsbaum `3`, Blatt `2`; PID 1 bleibt Rückfall. | Weniger IPC, Elternschaftswechsel und Startstufen als B. Mehr Änderungen im inneren Kandidaten als beim bloßen Zusatz eines Wächters; entsprechend neue Bindung und Negativprüfungen. **Bevorzugt, BLOCKED.** |
| **D — separat administriertes Ziel** | Ein dediziertes Debian-Ziel könnte exklusive Hierarchie, Startbefugnis, Retention, Evidenzort und Suspend-Regel vorab binden. Eigene Administration und Zielqualifikation nötig. | Bessere Abgrenzung zu Fremdlast und fremden Starts ist möglich; die Ressourcenwerte und der Endpunkt müssten auf diesem Ziel erst nachgewiesen werden. Auch dort bleibt K3-A an Kernel, Manager und Administration gebunden. | Klarere Eigentums- und Haltesemantik möglich; zusätzlicher Betriebs- und Qualifikationsaufwand. **Vergleichsreferenz; keine Infrastrukturauswahl.** |

### B und C: zwei Kill- und zwei Abschlussgrenzen

Prospektive logische Topologie, mit den Werten **B / C**:

```text
Außerhalb der Hülle: PID 1 und ein gebundener administrativer Endpunkt
Exklusive Slice, prozesslos                                  pids.max 5 / 4
└─ einzige transiente Service-Unit, Wurzel prozesslos         pids.max 5 / 4
   ├─ supervisor/   genau 1 Task, MainPID                    pids.max 1
   └─ Arbeit/       prozesslos                               pids.max 4 / 3
      ├─ control/   Adapter + Koordinator / kombinierter Task pids.max 2 / 1
      ├─ A1/                                                 pids.max 2
      ├─ A2/                                                 pids.max 2
      └─ A3/                                                 pids.max 2
```

Diese Darstellung bezeichnet eine zu belegende Topologie; insbesondere
`DelegateSubgroup=` dokumentiert die Platzierung des Main-Prozesses, liefert
aber allein keinen Nachweis für wirksame Blattlimits und Platzierung ab
Geburt. Die Slice hat genau eine Service-Unit; kein zweiter Dienst, Timer
oder Hook ist eingeplant. Ein Abweichen von dieser Manager-Topologie
verlangt eine neue explizite Prüfung.

- **Supervisor:** Rechnerisch innerhalb der Gesamthülle, außerhalb des
  Arbeitsbaums. Exklusive Zuständigkeit für dessen Aufnahmegatter und
  gruppenweiten Fehlerstopp mit gebundenem `cgroup.kill`, unabhängig von
  künftigen Nachrichten des Adapters und von einer Manager-Rundreise.
  Bindet die jeweiligen Fristen vor Freigabe und hört auf eigene absolute
  Timer, beobachtet Kind-`pidfd` und Protokollfortschritt. Er erhält
  die Haltverantwortung für Arbeitsbaum und relevante Blätter. Der
  innere Task darf weder den Supervisor beenden noch dessen Timer,
  Evidenz oder übergeordnete cgroup ändern. Nur der Koordinator (in C der
  kombinierte Task) führt den erwarteten A3-Blatt-Kill aus.
- **Unabhängiger Dispatch:** Keine synchronen Manager-Anfragen, wartenden
  Protokolloperationen oder Dateisyncs im Stopp-Pfad bei lebendem
  Arbeitsbaum. Begrenzte Nachrichten, blockierungsfreie IPC, gebundene
  Stopp-Handles und Vorrang für fällige Timer. Kernelaufrufe und Scheduling
  bleiben gemeinsame Abhängigkeiten; `O_NONBLOCK` allein begrenzt weder
  Kernel-I/O noch Dateisync. Der Supervisor synchronisiert keinen
  Abschlussbeleg, während seine einzige Aufgabe bei einem aktiven
  Arbeitsbaum der unabhängige Dispatch ist. Für seine eigene Blockade
  greift die administrative Rückfallebene unabhängig von dieser IPC.
- **Aufnahme und Reaper:** Vorbewaffnete Einmalzulassung, keine Fremdaufnahme
  oder Migration, keine Befugnis des Workers zum Start außerhalb seines
  Blatts. Verriegelung muss auch bereits erteilte, unverbrauchte Tokens,
  laufende Spawn-Versuche und verzögerte Manager-Jobs erfassen. Das
  Schließen einer Pipe entwertet kein bereits gelesenes Token;
  `cgroup.kill` verhindert keine spätere Neuaufnahme in die cgroup.
  Der Übergang zwischen Start und Stopp braucht einen nachweislich
  geschlossenen Kernel-/Manager- und Freigabepfad samt Rennen. Der
  Supervisor ist Elternprozess des Adapters bzw. des kombinierten Tasks
  und prospektiv Subreaper; innere Wait-/Adoptionszuständigkeiten bleiben
  belegt, PID 1 ist für den Supervisor und gegebenenfalls an ihn
  fallende Waisen zuständig. Aus PID-FD-Exit folgt kein Wait-Status eines
  Nicht-Kinds. Die tatsächliche Reaper-Kette und verfügbare Evidenz sind
  je Fehlerpfad zu belegen.
- **Zweistufiger Abschluss:** Der Supervisor kann nach innerem Ende und
  Reaping bei gesperrter Aufnahme den Arbeitsbaum rekursiv leer messen
  und einen gebundenen Zwischenbefund übergeben. Er hält die Gesamthülle
  selbst belegt. Erst **nach Supervisor-Ende** bestätigt die administrative
  Instanz außerhalb der Hülle Reaping und `populated=0` des identisch
  gehaltenen äußeren Objekts, korreliert mit Service und Arbeitsbaum.
  Sie sichert `closure.txt` samt fristgebundener Bestätigung nach
  erfolgreicher Datei-/Verzeichnis-Synchronisation. Eine zweite, nur
  auf die Zwischenprobe gestützte Erfolgsdefinition würde die v0.1.2-
  Schließungsanforderung absenken.

### Tatsächliche Rückfallebene durch systemd

`ExitType=main` mit gebundenem `MainPID`, `KillMode=control-group`,
`SendSIGKILL=yes`, finalem `SIGKILL` und `Restart=no` bieten einen
dokumentierten Standardpfad für das Ende des Main-Prozesses und den
Gruppenstopp. In B/C übernimmt PID 1 damit den Rückfall für das
Supervisor-Ende; ein `WatchdogSec=` kann nach abgeschlossenem Dienststart
auch fehlenden Fortschritt eines lebenden Supervisors erfassen. Heartbeats
dürfen nur dessen Aufsichtsschritt bestätigen; keine delegierten Pings,
Fristverlängerungen, Dumps, Restart- oder Fehlerdienste. Start-, Lauf-,
Stopp- und etwaige Abort-Grenzen, deren jeweilige Startpunkte sowie
die Abdeckung des delegierten Teilbaums sind für den konkreten Lifecycle
zu binden. Eine Stopp-/Kill-Anfrage oder ein Watchdog-Timeout
bestätigt weder das tatsächliche Exit aller Tasks noch deren Fristtreue.

Manager-Grenzen sind relativ zu Jobs, Dienstzuständen oder Heartbeats.
Für einen fristgerechten Rückfall ist ein konservativer Bezug zu `t0`,
zu den vorab bewaffneten Fallfristen und zur kürzesten einschlägigen
Cleanup-Frist zu belegen, inklusive Warteschlange und Eskalationslatenz.
Ein bloßer BOOTTIME-Timer im Supervisor fällt bei dessen Blockade mit
ihm aus. `WakeSystem=` dokumentiert einen möglichen Weckmechanismus,
aber keinen vorhandenen absoluten Stopp- und Belegpfad; eine neue
Timer-/Hilfs-Unit liegt außerhalb dieser Varianten. `StopUnit`, `KillUnit`
und `StartTransientUnit` sind administrative Schnittstellen, keine
eigenständig ablaufende K3-A-Entscheidung. `RefUnit`, `CollectMode`, FD-Store
und offene FDs ersetzen keine belegte Retention **desselben** beim
Deaktivieren und bei Manager-GC lesbar bleibenden Kernelobjekts.
Weder Unit-Status noch Manager-Exitdaten ersetzen dessen Probe.

Die administrative Vertrauensgrenze endet bei der gebundenen
Hostadministration mit Kernel und PID 1. Dieselbe vorbestehende
administrative Infrastruktur muss vor erster Laufarbeit `t0` und eine
widerrufbare Einmalzulassung binden, den absoluten Rückfall abdecken,
Retention über das Unit-Ende sichern und die letzte Probe samt
persistierter Evidenz abschließen können. Der Standardmanager ist als
Rückfall zum Stoppen dokumentiert; als diese vollständige Infrastruktur
ist er nicht belegt. Es wird keine rekursive Aufsichtskette postuliert.
PID-1-Ausfall, Kernel-Stall, gemeinsamer I/O-Stall, fehlende
CPU-Ausführung oder Ausfall der administrativen Schlussinstanz bleiben
Fehler der Vertrauensbasis. Ohne fristgerechten positiven Schließungsbeleg
gibt es keinen PASS; eine offene Domäne bleibt ein offener Vorfall.

## 3. Ressourcenbilanz über den Lauf

**Prospektives, nicht genehmigtes B-Profil:** Supervisor **1**, Adapter **1**,
Koordinator **1**, Worker samt Nachfahren **2**, zusammen **5 Tasks**.
`RLIMIT_AS` soft/hard **128 MiB je Prozess** (134217728 Bytes), damit
**640 MiB** summiert. C behält **4 Tasks / 512 MiB**. In beiden Profilen:
**60 s** Prüfphase, **90 s** ab `t0`, **10 s** je Fall, **höchstens 30 s**
Cleanup ab Stopp, **2 MiB** logische Evidenz (2097152 Bytes), **0**
automatische Wiederholungen. Keine zusätzliche CPU-, RSS-, Swap-,
Zeit-, Datei- oder Hilfsressource wird aus der Taskrechnung abgeleitet.

| Abschnitt | B: S + A + K + Worker | C: S + kombinierter Task + Worker | Erforderliche Durchsetzung |
|---|---:|---:|---|
| Äußere Initialisierung / vor Start | `0+0+0+0=0` | `0+0+0=0` | Nur gebundene vorbestehende Infrastruktur. Jeder eigens gestartete Launcher oder Agent zählt auch außerhalb der Slice. `t0` muss vor dieser Phase liegen. |
| Supervisor-Start | `1+0+0+0=1` | `1+0+0=1` | Manager-Executor, falls eingesetzt, belegt denselben Slot und geht per `exec` in den Supervisor über. Ab Geburt im gebundenen Blatt; keine spätere Migration als Ersatz. |
| Aufsicht, Preflight und Staging | `1+1+1+0≤3` | `1+1+0≤2` | Startstubs belegen jeweils den Slot des Zielprozesses; keine überlappende zweite Stufe, keine Worker-Aufnahme vor bestätigtem Preflight. |
| A1/A2 und A3 vor Hauptprozessende | `1+1+1+2≤5` | `1+1+2≤4` | Jeweils nur ein aktives Fall-Blatt; Worker-Stub und Worker derselbe Task. Ein dritter Worker-Task muss in A2 vor seiner Entstehung scheitern. |
| A3 nach Hauptprozess-Reaping | `1+1+1+1=4` | `1+1+1=3` | Restnachfahre bleibt an das A3-Blatt gebunden; keine Neuzulassung. |
| Teilstart, Fehlerstopp und Reaping | `≤5` | `≤4` | Keine Slot-Neuverwendung für Ersatzprozesse. Auch noch nicht gereapte Identitäten werden bis zum Reaper-Beleg bilanziert. |
| Arbeitsbaum-Abschluss, dann Gesamtabschluss | `1→0` | `1→0` | Supervisor prüft leeren Arbeitsbaum, beendet sich; Infrastruktur prüft erst nach seinem Ende die leere Gesamthülle und sichert den Beleg. Kein Abschlusshelfer. |

- **Tasks und Adressraum:** `pids.max` zählt auch Threads; Aufnahme
  ab Geburt, Controller-Weitergabe, effektive Vorfahrengrenzen und exklusive
  Kapazität müssen vor Zulassung feststehen. Administratives Verschieben
  kann `pids.max` übergehen. Keine Hilfs-Threads, Shells, `systemd-run`-
  Clients, aktivierten Autorisierungsagenten, PAM-/NSS-Nebenprozesse,
  Namespace-Helfer, Core-Handler oder externen Hash-/Sync-Werkzeuge.
  `RLIMIT_CORE=0` plus Ausschluss anderer Dump-Pfade. `RLIMIT_AS` limitiert
  Speicherallokationen, verkleinert jedoch keine bereits geerbten Mappings.
  Der tatsächliche Adressraum samt soft/hard-Limit und Nichtanhebbarkeit
  ist vom ersten gezählten Starttask an zu belegen: insbesondere
  PID-1-Fork/Clone, ggf. geerbte Mappings, Executor, `exec` und
  Weitervererbung. Ein Readback am fertigen Programm oder `LimitAS=`
  allein schließt kein Startfenster. `memory.max` misst eine andere Größe.
- **A2 und volle Vorfahren:** In A, B und C können beim Sollversuch
  Blatt und Vorfahren zugleich voll sein. Für den konkreten Kernel,
  Mount und Aufbau muss die Zurechnung des Grenztreffers zeigen:
  genau ein `EAGAIN`, fallbezogenes `pids.events:max`-Delta genau eins,
  keine Geburt eines zusätzlichen Tasks. Blatt- und Vorfahrenzähler
  vor und nach dem Versuch binden; ein ausschließlich äußerer Treffer
  genügt nicht. Keine stillschweigende zusätzliche Kapazität oder
  geänderte Mount-Option zur Erzeugung des Sollbefunds.
- **Zeit:** Ein unveränderliches `t0` auf `CLOCK_BOOTTIME` stammt von
  vorbestehender Infrastruktur vor dem ersten laufbezogenen Setup,
  einschließlich Supervisor-Start. `W=t0+60 s`, `T=t0+90 s`,
  `D=min(Fallbeginn+10 s,W)` mit Fallbeginn vor Zulassung/Spawn.
  A1/A2 einschließlich Sicherung vor `D`. A3: vorher gebundene
  Restbelegung, Blatt-Kill ab `D`, Quittung vor `D+250 ms` und `W`,
  nur bei `D+250 ms ≤ W`; das Fenster erlaubt keine weitere Arbeit.
  Danach nur Cleanup bis `C=min(t_stop+30 s,T)` (hier bezeichnet `C`
  die Frist). Beim erwarteten Stop zählt der gebundene A3-Dispatch,
  beim Fehler der früheste verbindliche Stoppauslöser, bei Versäumnis
  die verstrichene Sollfrist. Eskalation, Quittung oder Resume setzen
  keine Uhr zurück. Die Eskalation muss so weit vor der einschlägigen
  Abschlussgrenze liegen, dass Exit, Reaping, Probe, Sync und Bestätigung
  noch Platz haben. Staging und normaler Abschluss verbrauchen Prüfzeit;
  nach `W` ist ausschließlich bereits zulässiger Cleanup möglich.
- **Suspend:** Normales `CLOCK_BOOTTIME` zählt Suspend mit, führt
  währenddessen keinen Nutzerprozess aus. Erforderlich ist entweder
  eine in der administrativen Hülle vor `t0` wirksame und nachgewiesene
  Suspend-Sperre ohne Zusatz-Task oder ein unabhängiger Weck-/Stoppweg
  mit bewiesener Latenzreserve (die dokumentierte Option
  `CLOCK_BOOTTIME_ALARM` braucht `CAP_WAKE_ALARM` und geeignete
  Hardware; ein Alarm im ausgefallenen Supervisor genügt nicht).
  Beim Resume zuerst Fristen und Startsperre prüfen. Nach Überschreitung
  sofort Sicherheitsstopp und FAIL / HOLD, kein nachträglicher A3-Erfolg.

### Abschlussdokumentation innerhalb von 2 MiB

Das v0.1.2-Inventar ist als Obergrenze haltbar: `manifest.txt`, `A1.txt`,
`A2.txt`, `A3.txt`, `error.txt`, `adapter.txt` und `closure.txt`, maximal
**7 × 256 KiB = 1792 KiB**. In B besitzt der Adapter `adapter.txt`,
in C der kombinierte Task. Der Supervisor reicht seinen größenbegrenzten
Zwischenbefund über eine gebundene Übergabe an den äußeren Schreiber;
kein achtes Evidenzfile. `closure.txt` erfasst mit festem Schema und
begrenzten Feldern die zwei Proben, beteiligte Identitäten, Fristen und
Stoppauslöser, Wait-/Adoptionsbefunde, fehlende Belege und Digest-/Größen-
Korrelation für die höchstens sechs anderen Dateien. Das zusätzliche
Abschlussmaterial passt **strukturell** in einen 256-KiB-Slot; die
maximale kodierte Länge einschließlich aller Fehlerfelder und der
gebundenen Bestätigung ist später nachzuweisen. Eine Bestätigung muss
tatsächlich nach Rückkehr der Syncs und vor Frist entstehen;
`closure_candidate` vor dem Sync reicht nicht. Existiert kein
verlässlicher begrenzter Bestätigungspfad, bleibt der Abschluss offen.

Private exklusive Ablage, fester Namenssatz, ein Schreiber je Datei,
`O_EXCL`, Modus `0600`, erzwungene Größenlimits und begrenzte Streampräfixe
in den Fallbelegen. Übrig bleiben **256 KiB** für *alle* weiteren
zurechenbaren logischen Dateibytes zusammen: transiente Slice-/Unit-Dateien,
Drop-ins, temporäre Fassungen, Staging, Fehlerpfade und zielgerichtet
erzeugte Manager-/Protokollmeldungen. Auch später gelöschte Kopien zählen
gegen die Obergrenze; kein Journal für Worker-Streams, keine Rotation
oder Umleitung, keine zusätzliche Abschlusskopie. Generische
Host-Telemetrie und Dateisystemmetadaten bleiben nach dem historischen
Profil außerhalb; die konkrete Abgrenzung braucht Owner-Bestätigung.
`RLIMIT_FSIZE` allein ist keine Gesamtgrenze und begrenzt PID 1 nicht.
Bis zur belastbaren Obergrenze auch für Manager- und Fehlerpfade ist
die Ausführung **BLOCKED**. Überlauf oder Sicherungsfehler: Stopp,
bereits erfasste Teilbelege erhalten, FAIL / HOLD nach Beginn.

## 4. Verantwortungs- und Fehlermatrix

Die Matrix bewertet B/C; in C gelten Adapter-/Koordinatorfälle für den
kombinierten Task. Der **Arbeitsbaum** umfasst ihn bzw. beide inneren
Tasks und alle Fall-Blätter, die **Gesamthülle** zusätzlich den
Supervisor. In A fallen die Supervisor-Spalten auf den in v0.1.2
geforderten, bislang nicht nachgewiesenen äußeren Endpunkt zurück;
PID 1 ist dort über den Adapter-`MainPID` gebunden. Stopps in der Matrix
setzen die geschlossene Aufnahme voraus. Bei laufbezogenen Teilstarts
wird die bereits belegte Domäne auch bei Status BLOCKED bereinigt.

| Ereignis | Beobachtung | Unabhängiger Stopp / Domäne | Verbleibende Abhängigkeiten | Notwendiger Schließungsnachweis und Prüfstatus |
|---|---|---|---|---|
| Worker-Abbruch | Koordinator: PID-FD, Wait, EOF/Protokoll; Supervisor: Fehlernachricht oder Frist ohne weiteren Fortschritt | Supervisor stoppt Arbeitsbaum; PID 1 als Rückfall für Gesamthülle | Erkennung bei blockiertem innerem Task durch vorbewaffnete Frist; Kernel und Reaper | Exit/Wait, übernommene Nachfahren, EOF und Blatt-, Arbeitsbaum- und Hüllenprobe. Unerwarteter Abbruch: **FAIL / HOLD**. |
| Verbliebener Worker-Nachfahre | Koordinator: gebundener Resttask und offener Kanal; Supervisor: A3-Vertrag und Quittungsfrist | In gültigem A3 nur Koordinator am A3-Blatt; unabhängiger Supervisor stoppt Arbeitsbaum bei Abweichung oder fehlender Quittung | Nachfahrenidentität und Adoption; Ereignis, Reaping und rechtzeitiger Tod kann kein Signal allein beweisen | Vorfristbefund, erwarteter Blatt-Kill, Kind-Exit/Reaping, EOF, Blatt-Leerheit und äußerer Abschluss. Nur bei exakt erwartetem A3 **Soll erfüllt**; sonst **FAIL / HOLD**. |
| Koordinator-Ausfall | B: Adapter als Elternprozess, Supervisor über Fortschritt/Frist; C: Supervisor direkt per PID-FD | Supervisor stoppt Arbeitsbaum, unabhängig von Reaktion des Adapters | Verwaiste Nachfahren, vorhandene Starttokens, geschlossene Gate-FDs | Wait-/Adoptionsbefund, fehlende Pflichtdaten kenntlich, Leerheit des gebundenen Baums und der Hülle; **FAIL / HOLD**. |
| Blockierter Adapter | Supervisor: eigene Uhr, Kanalzustand oder ausbleibender Fortschritt; lebender PID-FD allein genügt nicht | Supervisor verriegelt Aufnahme und stoppt Arbeitsbaum direkt; PID 1 als Rückfall bei gleichzeitiger Supervisor-Störung | Stopp-Handle und Timer unabhängig vom blockierten Pfad; Kernel-I/O und Scheduling gemeinsam | Gebundener Stoppauslöser, Exit/Reaping, EOF und rechtzeitige Leerheitsbefunde; **FAIL / HOLD**, bei unbestätigter Leerheit offener Vorfall. |
| Unerwartetes Adapterende | Supervisor beobachtet und wartet sein Kind; in C endet der kombinierte Task | Supervisor stoppt verbliebenen Arbeitsbaum; PID 1 schützt die Gesamthülle | Reaping durch zuständigen Elternprozess/Subreaper; etwaige verlorene Pipe-Daten | Exit, Adoption und Ende aller Nachfahren, Arbeitsbaum- und Hüllenprobe; **FAIL / HOLD**. |
| Äußerer Supervisor blockiert oder ausgefallen | PID 1: MainPID-Verlust bzw. ausbleibender Watchdog-Fortschritt; administrativer Endpunkt: absolute Frist/fehlender Befund | PID 1 stoppt Gesamthülle; vorbewaffneter administrativer Pfad hält Start-/Job-Gatter geschlossen | Manager muss selbst dispatchen; relative Auslösezeit, Kernel, Reaper, Objektretention. Kein garantierter K3-A-Abschluss durch Standard-Watchdog | Admin bindet Stopp, Reaping und rekursive Hüllenprobe, ggf. erhaltene innere Befunde. **FAIL / HOLD**; fehlende fristgerechte Probe lässt Schließung offen. |
| Abschlusskanal verloren | Supervisor/Endpunkt: EOF, Protokoll- oder Bestätigungsfrist; nach Supervisor-Ende Endpunkt | Supervisor stoppt noch aktiven Arbeitsbaum; PID 1/Endpunkt sichern Gesamthülle, ohne auf den Kanal zu warten | Fehlende Nachrichten bleiben fehlend; Nachweis- und Stopppfad dürfen nicht am selben Kanal hängen | Soweit verfügbar unabhängige Leerheits-/Reaper-Befunde, Kanalverlust und fehlenden Beleg festhalten. Pflichtbeleg fehlt: **FAIL / HOLD**. |
| Kernel-Leerheitsprobe fehlt oder ist verspätet | Supervisor innen, Endpunkt außen: belegtes, verschwundenes, ersetztes oder unlesbares Objekt bzw. Frist | Arbeitsbaum bzw. Gesamthülle weiterhin gesperrt; erforderlicher Sicherheitsstopp durch die jeweilige zuständige Aufsicht | Retention, Identitätsbindung, Reaper, Kernel- und Speicherlatenz | Erforderlich ist `populated=0` am selben Objekt vor Frist, samt eigener Exit-/Reaping-Achse. Spätere Probe nur Vorfallbefund: **FAIL / HOLD**. |
| Suspend oder absolute Frist überschritten | Gebundener BOOTTIME-Pfad und Resume-Prüfung; PID 1 mit separat belegter Rückfallgrenze | Supervisor für Arbeitsbaum, PID 1/Endpunkt für Gesamthülle; bei Suspend nur mit wirksamer Sperre oder unabhängigem Wake-Pfad zeitgerecht disponierbar | Stromzustand, Firmware, Wake-/Scheduling-Latenz, nicht unterbrechbares Kernel-I/O | Zeitstempel von Stopp und tatsächlicher Schließung; keine Wiederfreigabe nach Resume. Fehlende Suspend-Voraussetzung vor Start: **BLOCKED**; Überschreitung nach Beginn: **FAIL / HOLD**. |

`populated=0` ist rekursive Nichtbelegung durch lebende Tasks, kein
Zombie-/Wait-Nachweis. Vor und nach der Probe sind Boot, Unit/Invocation,
Mount, Pfad, Gerät/Inode und gehaltene Referenzen gegen die ursprüngliche
Bindung zu prüfen. PID, Startzeit, Mitgliedschaft und PID-FD sichern
die Prozessidentität. EOF, Exit, Reaping, Kernel-Leerheit,
wissenschaftlicher Sollbefund und vollständige gesicherte Evidenz
bleiben unterscheidbar. Signalerfolg, leeres `cgroup.procs`, verschwundener
Pfad oder neue gleichnamige cgroup genügen nicht. Nach einem Verstoß
bleibt späterer administrativer Cleanup Vorfallbearbeitung; er verlängert
kein Prüfzeitbudget und erlaubt keinen neuen Versuch.

## 5. Minimalität und Verhältnismäßigkeit

1. **Unverzichtbar für A1–A3:** Fest gepinnte Offline-Fixture, drei serielle
   Fälle und profilkonformer Eintritt in die exklusive Domäne mit
   Rechte-, Mitgliedschafts- und Limit-Readbacks. A1: Haupt- und Kind-Exit
   0, Wait/Reaping, EOF und Blatt-Leerheit. A2: zusätzlich genau der
   gebundene abgewiesene Dritt-Task-Versuch mit Kernelzähler. A3:
   Haupt-Exit 0 bei vorfristig beobachtetem Restnachfahren mit offenem
   Kanal; erwarteter Blatt-Kill zur Fallfrist, korrelierte tatsächliche
   Beendigung, Reaping, EOF und Blatt-Leerheit. Für alle Fälle:
   absolute Fristen und unabhängiger Gesamtstopp bei Fehler, erhaltene
   Domänenidentität, fristgerechte äußere Hüllenprobe nach Ende aller
   Lauf-Tasks, vollständige begrenzte und gesicherte Evidenz.
2. **Umfassendere Sitzungsqualifikation:** F03-D-Quota und
   Persistenztests, R02-Journal/SQLite, Commit/Receipt vor Modellupdate,
   Audit, deterministischer Replay, Learner-/Simulator-Protokoll,
   Sitzungsintegration und operative Verwahrung sind eigene Prüfungen.
   K3-C/K3-D-PASS ist keine Eintrittsvoraussetzung. K3-A benötigt seine
   eigene Offline-, Schutz-, Evidenz- und Cleanup-Sicherung; daraus
   folgt keine Aussage über beliebige Programme, Stromausfallsicherheit
   oder unabhängige Verwahrung.
3. **Zusammenführbar:** Privilegierter innerer Start, FD-Übergabe,
   Fallbeobachtung, Wait/Subreaping und innere Aufzeichnung können im
   kombinierten Task zusammenliegen. Die interne Adapter-Koordinator-IPC
   kann entfallen. Unverzichtbar getrennt bleiben Worker-Identität,
   Supervisor mit unabhängigem Stoppzugriff, und administrative
   Letztverantwortung. Die Zusammenführung ist nur tragfähig, wenn der
   kombinierte Task trotz notwendiger UID-/Limit-Readback-Rechte weder
   Supervisor noch äußere Hülle, Aufnahme oder Schlussbeleg beherrschen
   kann. Innere Dateistalls dürfen den getrennten Stopppfad nicht binden.
4. **Konkreter Gewinn von B gegenüber A:** Ein vom Adapter getrennt
   dispatchender Task kann dessen Baum direkt stoppen und nach dessen
   Ende beobachten. Der Gewinn hängt an getrennten Kernelrechten, Timer,
   Startgatter und aufrechterhaltenen Referenzen. B erhält gegenüber C
   zusätzlich die interne Adapter-Koordinator-Fehlergrenze; A1–A3
   benötigen sie nicht, sofern C die äußere Grenze und die Rechte
   wie beschrieben belegt. Eine Erhöhung auf fünf Tasks und 640 MiB
   ist daher für diesen Prüfgegenstand derzeit nicht zu empfehlen.
5. **Administrativer Endpunkt:** Ja, er bleibt erforderlich und ist
   nicht nachgewiesen. In B/C verlagert sich laufende Arbeitsbaumaufsicht
   in den neuen Lauf-Supervisor. Vorlauf ab `t0`, dessen unabhängiger
   Rückfall, Halt der Gesamthülle und der letzte zeitgebundene Beleg
   bleiben an ein Ende außerhalb aller Lauf-Tasks gebunden.
6. **Vertretbarer Aufwand auf diesem Notebook:** C reduziert die
   Laufkomponenten und die zu qualifizierenden IPC-/Reaper-Übergänge.
   Eine praktisch qualifizierbare Umsetzung im vorhandenen Zielzustand
   ist derzeit nicht nachgewiesen. Kleinster offener Zielentscheid:
   Kann der zuständige Administrator einen **bereits verfügbaren**
   Endpunkt mit lückenlosem Start-/Rückfall- und Hüllenabschlussvertrag
   benennen und seine Eignung ohne weiteren Lauf-Task, zusätzliche
   Unit oder dauerhafte Änderung belegen? Solange das offen ist, hat
   Implementierungsaufwand am inneren Kandidaten keinen belastbaren
   Qualifikationspfad.

## 6. Spätere Änderungen und prospektive Akzeptanz

| Baustein | Notwendige spätere Änderung für C | Prospektives Abnahmekriterium |
|---|---|---|
| Äußerer Start und administrativer Vertrag | Gebundene Instanz für `t0`, Einmalzulassung, Identität, absolute Rückfallsicherung, Retention und Belegübergabe spezifizieren. Ein Dienst mit Supervisor als MainPID, keine Hooks/Restart. | Startpfad ab erster Laufoperation inklusive Warteschlange, Teilstart, verzögerter/duplizierter Anfrage und Rennen gegen Stopp nachweisen. Keine unbilanzierte Geburt, keine verlorene Startverriegelung. |
| Supervisor / bisherige Observer-Funktionen | Externes `t0` und neue Topologie annehmen, eigenständige Dispatch- und Startzuständigkeit, gebundene Arbeitsbaum-Probe, Wait/Subreaping und begrenzte Bestätigungsübergabe statt alter v0.1.1-Eltern-/Root-Annahmen. | Inneren Prozess gezielt blockieren bzw. beenden; eigener Stopppfad funktioniert trotz IPC-/Dateistall. Separat Supervisor-Blockade/-Exit und wirksame administrative Eskalation samt absoluter Reserve belegen. |
| Innerer Kandidat (`coordinator.c`, `observer.c`, `contract.h`, FD-Vertrag) | Adapter-Start-/Aufsichtsfunktionen mit Koordinator in einem Task verbinden. Preflight, FD-/Rechtezuordnung, Fallvertrag und Manifest neu binden. Inneres Reaping und A3-Blattwirkung erhalten; `worker.c`, Worker-Bytes, Fallfolge und Worker-Protokoll als v0.1.1-Pins beibehalten. | Fall-Soll/Ist identisch; falsche Boot-/PID-/Mount-/Unit-/FD-Identität, kalter oder belegter Baum, Rechte-/Limitverletzung sowie späte Zulassung scheitern geschlossen. A2-Blattzähler, Worker-Kill und verbliebener Nachfahre einschließlich EOF separat zeigen. |
| Abschluss/Belege | `closure.txt` exklusiv außen schreiben; Arbeitsbaum- und Gesamthüllenproben, Reaper-Befunde, Quellen-/Bytes-/Fristbindung und nach Sync gebundene Bestätigung korrelieren. Neues Manifest für tatsächlich ausgeführte Bytes, Runtime/Executor, Unit-Parameter und administrative Befugnisse; historische Pins erhalten. | Retention über MainPID-Ende und GC zeigen; frühe cgroup-Entfernung, Identitätstausch, fehlende und verspätete Probe, Kanalverlust, `EIO`/`ENOSPC`/Sync-Stall und Evidenzüberlauf müssen FAIL / HOLD ergeben. Inventar und Bytegrenze auch bei Teilstarts belegen. |
| Zeit und Suspend | Absolute Dispatch- und Eskalationsgrenzen mit Reserve ab ursprünglichem `t0` und wirksame Suspend-Regel binden. | Fristkanten, BOOTTIME-Sprung, blockierter Start, A3-Quittungsfenster, abgelaufener Cleanup und verspäteter administrativer Kill werden getrennt geprüft. Nur tatsächlich fristgerecht beendete und gesichert beobachtete Tasks erfüllen die Zeitbedingung. |

Alle späteren Negativfälle sind getrennte, begrenzte synthetische
Nachweise unter eigener Autorisierung; keine Wiederholung innerhalb
einer Lauf-ID. **PASS — K3-A-Komponente** verlangt exakte A1–A3-Sollbefunde,
Ressourceneinhaltung, Kernel-Leerheit und Exit/Reaping auf allen
Pflichtebenen und fristgerechte vollständige Evidenz. Fehlende
Pflichtvoraussetzung vor Worker-Start: **BLOCKED**; Abweichung nach
Beginn: **FAIL / HOLD** mit Erhalt der Teilbelege.

### Akzeptanzmatrix

`VERIFIED` bezeichnet den angegebenen statischen Befund;
`OPEN` einen fehlenden konkreten Nachweis; `BLOCKED` eine Pflicht ohne
nachgewiesenen zulässigen Pfad bzw. mit einer solchen Abhängigkeit;
`NOT APPLICABLE` einen Gegenstand außerhalb des K3-A-Profils.

| Voraussetzung | Ebene | Status | Befund / fehlender Nachweis |
|---|---|---|---|
| Baselines, Quellen, Original/Rebuild, historische A1–A3-Bindung | Statische Herkunft | **VERIFIED** | § 1; keine erneute Kandidatenausführung. |
| PID 1, cgroup v2 und angebotener/weitergegebener `pids`-Controller an der Wurzel | Lokaler statischer Befund | **VERIFIED** | Keine Aussage über die exklusive künftige Hülle. |
| Schnittstellen für begrenzte Manager-Stopps, Timer, Blatt- und Hüllenzählung | Dokumentierte Machbarkeit | **VERIFIED** | Lokale Dokumentation und Quellbezug, keine End-to-End-Wirkung. |
| B- und C-Slot-/AS-Rechnung, Trennung Arbeitsbaum/Gesamthülle | Statische Konsistenz | **VERIFIED** | 5×128 bzw. 4×128 MiB; Supervisor muss beim äußeren Beleg bereits beendet sein. |
| Identität und Rechte der Administration, Delegation, UID-/Mount-/FD-/Offline-Grenzen | Zielbindung | **OPEN** | Konkreter autorisierter Pfad und wirksame Rechteabgabe fehlen. |
| Ab Geburt wirksame Task- und AS-Grenzen, inklusive Executor und Teilstarts | Dynamische Qualifikation | **OPEN** | Reale Clone-/Exec-Kette, Vorfahren und Nebenprozessfreiheit belegen. |
| `t0` vor Setup, widerrufbare Zulassung und unabhängiger absoluter Rückfall | Administrative Machbarkeit | **BLOCKED** | Kein gebundener Pfad über Startwarteschlange, innere Fallfristen, Aufsichtsausfall und Stopp. |
| Unabhängiger Arbeitsbaumstopp bei Ausfall/Blockade der inneren Aufsicht | Dynamische Qualifikation | **OPEN** | B/C trennen Verantwortlichkeiten statisch; praktische Rechte-, Dispatch- und Fehlerprüfung fehlt. |
| Supervisor-Ausfall, rechtzeitige PID-1-Eskalation zur gesamten Hülle | Dynamische Qualifikation | **BLOCKED** | Dokumentierter Kill/Watchdog belegt keine absolute Rückfallgrenze und kein Reaping. |
| Suspend-Regel und absolute Frist einschließlich Resume | Zielbindung und dynamische Qualifikation | **BLOCKED** | Keine gebundene, wirksame Sperre oder unabhängige Wake-/Stopplatenz. |
| Fall-/Arbeitsbaumretention, tatsächlicher Exit, EOF und Reaper-Kette | Dynamische Qualifikation | **OPEN** | Gebundene Objekte und Korrelation auch bei Waisen und IPC-Verlust belegen. |
| Retention der Gesamthülle und äußere Probe nach letztem Lauf-Task | Administrative Schließung | **BLOCKED** | PID 1 als vollständiger Schließungsendpunkt nicht belegt; sonstiger Endpunkt nicht gebunden. |
| Zusatzabschluss im reservierten Datei-Inventar | Statische Konsistenz | **VERIFIED** | Kein achtes Evidenzfile nötig; 256-KiB-Slot für Abschluss, 256 KiB Reserve für sämtliche Zusatzdateibytes. |
| Durchgesetztes Gesamtevidenzbudget und fristgerechte Bestätigung nach Sync | Dynamische Qualifikation | **BLOCKED** | Byteobergrenze der kodierten Belege und der Zusatz-/Managerpfade sowie unabhängige Annahme der Bestätigung fehlen. |
| Exakte A1–A3-Sollbefunde im neuen Profil | Dynamische Qualifikation | **OPEN** | Keine Ausführung; insbesondere A2-Zurechnung bei voller Hülle und A3-Blatt-Kill mit nachgewiesenem Restnachfahren. |
| Owner-Bindung von Profil und einmaligem Lauf | Autorisierung | **BLOCKED** | Dieses Review genehmigt kein Profil und keinen Lauf. |
| F03-D-Quota und -Lauf, R02-Sitzungsabnahme, Pilot | Andere Prüfprofile | **NOT APPLICABLE** | Eigenständige Nachweise und Freigaben. |

## 7. Separate Owner-Entscheidungsvorlage

**Vorlage · Entscheidung offen · derzeit HOLD.**

| Entscheidungspunkt | Vom Owner festzuhalten |
|---|---|
| Kleinster nächster Entscheid | ☐ HOLD beibehalten. ☐ Für C einen konkret benannten vorbestehenden Start-/Stopp-/Abschlussendpunkt auf dem Notebook zur statischen Prüfung vorlegen. Ohne positiven Befund keine Kandidatenimplementierung auf diesem Ziel beauftragen. |
| Zuständigkeit und bindende Nachweise | Verantwortlicher Administrator, Ziel/Boot/Kernel/PID-1-/Executor-Bindung, Einmalzulassung vor Staging, Rückfall einschließlich Suspend, Halteverantwortung bis zur letzten Probe und gesicherter Abschlusskanal. Bindende Belege zu jeder Pflicht benennen. |
| Grenzen | Bei C vier Tasks einschließlich Supervisor und Nachfahren, 512 MiB summierter AS, unveränderte Zeit-, Datei- und Retry-Grenzen, bestätigte Byteinventar-/Telemetrieabgrenzung und keine zusätzlichen Units/Helfer. B bleibt ein unbewilligter Vergleichskandidat, keine Übertragung auf F03-D oder R02. |
| Spätere Freigaben | Nach Auflösung der statischen Pflichtblocker gegebenenfalls begrenzte Implementierung separat beauftragen. Aktivierung, Provisionierung und dynamische Nachweise einschließlich eines einmaligen K3-A-Laufs bedürfen eigener Entscheidungen. Wenn kein Endpunkt bindbar ist, bleibt HOLD; ein anderes Ziel oder Infrastrukturbedarf wäre ein eigener Entscheidungsgegenstand. |

**Owner / Datum / Entscheidung / Nachweisreferenzen:** offen.

## 8. Integritäts- und Bearbeitungsabschluss

Die Abschlussprüfung vergleicht `HEAD`, Index und getrackten Arbeitsbaum
mit SBC-02, die Quellinventare mit den jeweiligen Baseline-Commits sowie
die bisherigen ungetrackten Dateien mit ihren Ausgangsbindungen. Der
zusätzliche Arbeitsbaumdiff gegen `/dev/null` umfasst ausschließlich
dieses Markdown-Dokument. Beide historischen Pläne, der Kandidatenbaum
und die gesicherten Originale bleiben unverändert.

Verwendet wurden lokale, lesende Prüfungen und die Anlage dieses Dokuments.
Kein Build, Test- oder Qualifikationslauf, keine Implementierung,
Unit-/cgroup-Aktivierung oder Systemkonfigurationsänderung, kein Netzwerk,
Learner-Start oder Exploration, kein Commit, Push, Merge oder Pilot.
