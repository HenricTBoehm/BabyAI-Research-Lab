# EXP-G02-F07 — K3-A-TQ01-P0-R01 v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.
## Linux/systemd Administrative Backend Integration

| Entscheidung | Ergebnis |
|---|---|
| Linux-/systemd-Implementierung | **PARTIAL** — Linux-Adapterlogik und typisierte systemd-Aufrufe liegen vor. Der gebundene PID-1-/Executor-Pfad, Produktivtransport und unabhängige Verwahrung fehlen. |
| P0-R01-Synthesequalifikation | **PASS** — 17/17 geforderte R01-Fälle und 11/11 zusätzliche Prüfungen; unveränderte P0-Regression 28/28. Gilt für die implementierten Adapterpfade und die synthetischen Ports. |
| P1-Provisionierungsbereitschaft | **BLOCKED** — [Vorlage](qualification/k3a_tq01_p0_r01/P1.md) liegt vor, technische Voraussetzungen und Owner-Bindung fehlen. |
| P2-Zielsystemqualifikation | **NOT AUTHORIZED** |
| K3-A-Übernahme | **HOLD** — Ressourcenübernahme dieses Pfads **BLOCKED**. |

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

### 1. Ausgangs- und Integritätsbefund

- SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71`: Tree
  `906b7d1364c4eed9a5bce6b21845c286f358d134`, 54/54 Commit-Blobs im
  Quellinventar; Vorfahr von SBC-02.
- SBC-02 `a392ae13df3472d629600e30764a3b7a30107193`: HEAD, Tree
  `e714e613d84c3e300d627ab89ac7853d454641ee`, 40/40 Commit-Blobs im
  Quellinventar; Index und getrackter Arbeitsbaum unverändert.
- K3-A v0.1.1–v0.1.4 und v0.1.0-Referenzentwurf, historische
  Lieferartefakte einschließlich Rebuild und manifeste Bindungen:
  Arbeitsmanifest 28/28, gesichertes Original 28/28,
  Build-Verzeichnisse 25/25, TQ01-Paket 7/7. Historische Binaries
  wurden für diesen Abgleich gelesen. Keine Neubindung.
- Der TQ01-Plan v0.1.0 wurde mit SHA-256
  `7cf7d8e29e7d0ae63d2bebac84f5215135181210b5b7be241ccffe2d2356fc8d`
  erfasst. P0-Manifest 11/11 einschließlich Ergebnisbericht v0.1.0.
  Vor Entwicklung liefen die bestehenden 18 Pflicht- und 10 Negativfälle
  unverändert erfolgreich (CPython 3.12.16; ein Testprozess, jeweils ein
  Task vor/nach der Suite; null erkannte operative Aufrufversuche).
- Vorher-/Nachher-Abgleich der bereits vorhandenen ungetrackten
  Entwicklungsdateien und getrackten Dateien: ausschließlich additive
  R01-Lieferdateien entsprechend [Positivliste](qualification/k3a_tq01_p0_r01/FILES.txt);
  [SHA-256-Quellmanifest](qualification/k3a_tq01_p0_r01/SHA256SUMS)
  vollständig nachgeprüft.

### 2. Implementierungsstand

| Funktion | Implementiert und geprüft | Vor P1/P2 zusätzlich erforderlich |
|---|---|---|
| Domain Identity | Run-ID bildet exakt reservierte Unit-Namen und sechs cgroup-Pfade. GetUnit/Id/ControlGroup/InvocationID werden typisiert abgeglichen; Reservierung enthält Boot und Managergeneration. FD-relative Auflösung ohne Symlinks; gehaltene und frisch aufgelöste Objekte auf Mount-ID, Gerät und Inode geprüft. | Authentisierte Manager- und Root-FD-Herkunft; exklusiver Mount-/Job-/Clone-Pfad, zuverlässig reservierte Invocation und Prozessplatzierung ab Geburt. |
| Clock Backend | `CLOCK_BOOTTIME` und x86-64-`itimerspec`, `TFD_TIMER_ABSTIME`, Einmal-Timer, strikt ausgewertete EOF-/Expiry-/Fehlerantworten. P0: `D=t0+6000 ms`, `C=min(t_stop+8000 ms,t0+14000 ms)`. Simulierte Suspend-Zeit zählt; bei `D` keine Aufnahme, bei `C` kein wissenschaftlicher PASS. | Operativer Anschluss an den Manager-Eventloop vor Clone, unabhängiger Dispatch bei blockiertem Client/Schreiber und vor fälligen Jobs; `D+250 ms` und Suspend-Schutz. BOOTTIME weckt hier nicht und verfügt nicht über Schedulinggarantien. |
| Administrative Stop | Eingezäunter Gate-/Stop-Pfad und ein Byte `1` über das FD des gebundenen Slice-`cgroup.kill`; zweite Identitätsprobe vor der Operation. Kurzwrite, `EACCES`, Ersatzobjekt und unkorrelierte Quittung sperren. Stoppquittung und beobachtetes Ende sind separat. | Autorisierter unabhängiger Stopp im Manager einschl. Teilstart/MainPID-Ausfall; echte Kernel-/Manager-Quittung und Stopprennen belegen. |
| Process Observation | Birth-Abgleich von pidfd-`Pid`, proc-Startzeit und cgroup-Mitgliedschaft; reaperseitige `waitid(P_PIDFD)`-Schnittstelle mit `WEXITED\|WNOHANG` und optional `WNOWAIT`. Reaper-Export muss Prozesse, terminalen Status, Reaping und EOF getrennt binden. | Echte Clone-/pidfd-Erzeugung, vollständige geordnete Birth-/Exit-/EOF- und Adoptionsbelege des Owners der Kind-Prozesse; keine Ableitung aus PID allein oder `ECHILD`. |
| Domain Retention | Manager-Haltequittung ist zwingend. Verlust blockiert Abschluss; erneute Originalitäts-/Gatter-/Leerheitsprüfung nach Evidenz-Sync, vor Freigabe. | Prune-Sperre im aktiven Manager für Teilstart, Deaktivierung und GC; sichere Quittung und Release-Readback. Offene FDs oder `RefUnit` sind kein nachgewiesener Prune-Hold. |
| Closure Verification | Rekursives `populated=0` auf allen erforderlichen, zweimal identifizierten `cgroup.events`-Objekten; P0 korreliert dies mit Geburt, Inventar, Exit-/Reaping-/EOF-Belegen und Stopp. Fehlend/unvollständig/verschwunden ist kein Leerheitsbeleg. | Äußere Probe nach Supervisor-Ende unabhängig vom Kandidaten; exklusive Startriegel und Fremdmigrationsschutz über das gesamte Beobachtungsintervall. |
| Persistent Interlock | Explizite Erstinitialisierung im neuen Verzeichnis; geschlossen ohne ausstehende Zulassung; frischer, autorisierter Grant; `OPEN` vor Start; laufend; unvollständig; fehlend oder beschädigt. Recovery liest und prüft, rekonstruiert keine Schreib-/Startfreigabe. Bestätigter Abschluss benötigt den P0-Entscheid und korreliertes Retention-Release. Kontrollierte Wiederfreigabe benötigt neuen Token, neue Lauf-ID und gesondert bestätigten bisherigen Kopf. | Authentisierter Owner, extern verankerter synchroner Kopf- und Ack-Pfad, administrativ getrennter Schreiber, Mount-/Schutz-/Platzbindung und Stromausfallverhalten. Ohne externen Anker kann ein gültig wirkender kürzerer Präfix einen entfernten Suffix nicht beweisen. |
| Evidence Store | O_EXCL-Dateikette mit Sequenz, Größe, SHA-256 und Vorgänger über Grant, P0-Records und Abschlussreceipt; exklusiver `flock`, Dateisync, Verzeichnissync, Wiederöffnung und Readback; Fehlerpräfixe bleiben unverändert. Grenze 16 KiB je Record, 128 Records und 256 KiB logische Bytes pro Store. Keine automatische Reparatur oder Wiederholung. | Getrennte Verwahrung, reservierte Bytes und fristgerechte Sync-Bestätigung. Private Test-FDs belegen weder ein unabhängiges administratives Mandat noch nichtflüchtige Hardwarepersistenz. |

Der Aufnahme-/Dispatch-/Prune-/Reaper-Port in `backend.py` setzt keine
fiktiven systemd-Methoden voraus. Nur der synthetische Manager beantwortet
diesen Port. Ein direkter Modulaufruf wurde separat mit Exitcode **1** und
`R01: operative Linux/systemd activation denied` verweigert.

### 3. Lokale statische Prüfung: systemd 257.13

Debian 13.7, Linux 6.12.122+deb13-amd64, x86-64, cgroup2 an
`/sys/fs/cgroup`; installiertes systemd `257.13-1~deb13u1` laut
`systemctl --version` und `dpkg-query`. Installierte Manager- und
Executor-Dateien stimmen mit TQ01-Quellinventar überein. `/proc/1/exe`
war für das unprivilegierte Prüfkonto (`CapEff=0`) nicht auflösbar: keine aktive Bytebindung.
Die installierte `manage-units`-Policy verlangt Admin-Authentisierung;
es wurde kein administrativer Grant oder D-Bus-Transport getestet.

`check_static.py` bestätigte **7 Methoden-Signaturen, 42 Readback-
Deklarationen und 30 Unit-Direktiven** in den installierten Manpages
`org.freedesktop.systemd1`, `systemd.unit`, `systemd.resource-control`,
`systemd.service`, `systemd.kill` und `systemd.exec`. Zuweisungstypen wie
`ExecStart=a(sasb)` und `Delegate=as` werden getrennt von den
Readback-Formen (`a(sasbttttuii)`, `Delegate=b`,
`DelegateControllers=as`) behandelt; Zuweisungen wurden nicht am Manager
erprobt. Linux-ABI-Referenzen: lokale `timerfd_create(2)`, `waitid(2)`,
`proc_pid_fdinfo(5)`, `proc_pid_stat(5)`, `cgroups(7)`, `open(2)` und
`fsync(2)` sowie der gebundene TQ01-Quellbefund.

- **Exklusivität:** Reservierte transiente Slice plus `Type=exec`-Service,
  keine Timer-/Scope-/Cleanup-Unit, kein Restart oder Zusatz-Hook. Start
  `StartTransientUnit(..., "fail", ..., [])`; der zurückgegebene Job
  ist kein Birth-Beleg. `TasksAccounting=yes`, `TasksMax=4`, `Delegate=pids`,
  `DelegateSubgroup=supervisor` und Festgrenzen in den Blättern. Private
  Netzsicht und `NoNewPrivileges=yes` ergänzen die noch nachzuweisende
  FD-/Mount-/Rechteabgabe. Eine Pfadzuweisung zu `ExecStart` ist kein
  Start über gepinnte Bytes.
- **Kombinierter Adapter/Koordinator fällt aus:** Supervisor muss
  Fallaufnahme sperren, den gebundenen Arbeitsbaum stoppen und reapen.
  K3-A-Fallbewaffnung, A3-Blattsemantik und der Supervisor-Build bleiben
  offen. **Supervisor fällt aus:** native `ExitType=main`-Behandlung
  mit `KillMode=control-group`, `SendSIGKILL=yes`, `FinalKillSignal=SIGKILL`;
  zusätzlich unabhängiger äußerer Stopp auf dem gehaltenen Slice-Objekt.
- **Fristen und Ende:** `RuntimeMaxSec=9s`, `TimeoutStartSec=3s`,
  `TimeoutStopSec=1s` und `TimeoutAbortSec=1s` sind relative
  Sicherungen. Kein Nachweis der absoluten Frist. `CollectMode=inactive`
  und Unit-Referenzen sind keine cgroup-Retention. Weder Unit-Inaktivität
  noch Erfolg von `StopUnit`/`KillUnit` ersetzen Kernel-Leerheit und
  Reaper-/EOF-Belege.

### 4. Prüfprotokoll

| Fälle | Befund im synthetischen R01-Lauf |
|---|---|
| T01–T04 | PASS: Managerparameter und erfolgreiche synthetische Schließung; fehlende Berechtigung, Invocation-/cgroup-Abweichung sowie Austausch beim Öffnen des Kill-FDs verweigert. |
| T05–T07 | PASS: absolute Timerfelder und Grenzdispatch ohne Controllerpoll, Suspend als Modellzeit; `EACCES` sperrt; Kill-Quittung bei offenen Tasks genügt nicht. |
| T08–T11 | PASS: fehlerhafte Exit-/EOF-Befunde, fehlende Domäne und verlorene Retention verhindern Abschluss; Supervisor-Ausfall mit verbleibendem Nachfahren bleibt offen. |
| T12–T15 | PASS: Teilschreibpräfix bleibt, verlorene Sync-Quittung bzw. Reopen-Fehler geben nichts frei, autorisierter neuer Grant nur am gebundenen Kopf; fehlende Erweiterung und mehrdeutige Busantwort verweigert. |
| T16–T17 | PASS: direkter Aufruf verweigert, ausschließlich synthetische Systemadapter. |
| 11 zusätzliche Tests | PASS: Create-/Write-/File-Sync-/Close-/Directory-Sync-/Reopen-Unterbrechungen als Subfälle; Init-Parent-Sync und fehlende Historie, konkurrierender Writer, verlorene Completion-Quittung, veränderte Historie, Retentionswechsel beim Sync, fehlerhafte Population/Tasklimits, Kill-Kurzwrite/Timer-errno, Birth-/Wait-Mismatch, Start- und Cleanup-Fristgrenzen. |

R01: **28/28** in etwa **0,2 s** in einem seriellen CPython-3.12.16-
Testprozess. Test-IPC/Kernel/Uhr rein synthetisch, Audit-Guard **0**
erkannte operative Aufrufversuche. Persistenztests verwenden ausschließlich
separate private temporäre Verzeichnisse unter `/tmp/opencode`. Die
abschließende synthetische Regression wiederholte P0 (28/28). Die allgemeine
Repository-Suite wurde wegen enthaltenen Learner-/Explorationstests nicht
gestartet. Die exakten Prüfkommandos stehen im
[README](qualification/k3a_tq01_p0_r01/README.md).

### 5. Task-Bilanz und Übergabegrenze

| Profil | Gleichzeitig zurechenbare Tasks | Grenze/Befund |
|---|---|---|
| Entwicklungstest | 1 Testprozess, 1 Task; Beobachter, Manager, Timer, Fixture, Schreibfehler und Stopps sind aufrufgebundene Modelle; keine Threads, Startstubs oder verwalteten Hilfsprozesse. | Entwicklungsprüfung ohne Nachweis des Zielprofils. |
| TQ01-Komponentenqualifikation, prospektiv | **6**: Supervisor/Executor bzw. dessen Startstub (1), Control/Stub (1), Fixture/Stub plus Kind (2), `tq01ctl` als Beobachter/Schlussprüfer (1), `tq01d` als unabhängiger Evidenzschreiber (1). | Nur bei unterbrechungsfreiem Slot-Übergang per `exec`. Kein weiterer Stub, Bus-/Polkit-Helfer, Launcher, I/O-Thread oder Logger. PID 1/Kernel sind bestehende Infrastruktur; zusätzliche laufbezogene Tasks oder nicht gereapte Identitäten belegen einen Slot. Max. 256 MiB VA je gezähltem Prozess, innen 128 MiB, Summe 1536 MiB, 120 s und prospektive Evidenzgrenzen gemäß TQ01-Plan; insgesamt nicht genehmigt. |
| K3-A v0.1.4 | **4** zulässig: Supervisor (1), kombinierter Adapter/Koordinator (1), Worker einschließlich Nachfahren (2). Für die zwei genannten Außenrollen gibt es keinen Slot. | **BLOCKED** für den R01/TQ01-Pfad. Max. 128 MiB VA je Prozess, 512 MiB summiert, 90 s gesamt, 2 MiB logische Evidenz inkl. zurechenbarer Zusatzbytes. `RLIMIT_AS`/`TasksMax`-Daten und Store-Limits belegen weder Betrag ab Geburt noch Gesamtwirksamkeit. |

P1 benötigt die fehlenden gepinnten Manager-/Executor-, Launcher- und
Beobachter-/Schreiberpfade und einen separaten Owner-Entscheid. P2
benötigt eigene Autorisierung der unveränderten TQ01-Sequenz und
Abnahme einschließlich der echten Berechtigungs- und Ausfallpfade.
Keine Provisionierung, operative Aktivierung, Baselineänderung,
privilegierte Systemoperation, Systemkonfigurationsänderung, Netznutzung,
Learner-Ausführung, Exploration, Commit, Push, Merge oder Pilotfreigabe.
