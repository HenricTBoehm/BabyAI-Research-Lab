# EXP-G02-F07 — K3-A-TQ01 v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.
## Administrative Enforcement Endpoint Qualification — Preparation

**BLOCKED – ADMINISTRATIVE PRECONDITION.** Auf dem Debian-Notebook ist
PID 1 als Systemmanager mit dokumentiertem Gruppenstopp verfügbar. Es
fehlen ein gebundener absoluter Rückfallpfad, Retention der identischen
cgroup, ein äußerer Abschluss und die dauerhafte Zulassungssperre. Der
inaktive Kandidat `k3a_tq01` legt Startpfad, Fixture, Matrix und messbare
Abnahmekriterien fest; der administrative Backend-Build fehlt. P1 und
P2 sind getrennte, offene Owner-Entscheidungen.

**BLOCKED – RESOURCE PROFILE für die Übernahme des TQ01-Endpunkts in
K3-A v0.1.4.** Die TQ01-Steuerung und der separate Schreiber sind
laufbezogen und zählen auch außerhalb der Slice. Vier K3-A-Slots plus
zwei Zusatz-Tasks sind sechs. Weder ein neuer Daemon noch ein Thread
wird als bestehende Infrastruktur verrechnet. Dies ist kein generelles
NO-GO für einen anders nachgewiesenen, vorbestehenden Endpunkt.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
F03-D bleibt STOP/HOLD (0/11 ausgeführt). Keine operative PASS-Entscheidung.

### 1. Verbindliche Bindungen

| Quelle | Abgleich |
|---|---|
| SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71` | Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`; 54/54 Inventarzeilen gegen Commit-Blobs. Vorfahr von SBC-02. |
| SBC-02 `a392ae13df3472d629600e30764a3b7a30107193` | HEAD, Tree `e714e613d84c3e300d627ab89ac7853d454641ee`; 40/40 Inventarzeilen gegen Commit-Blobs. Index und getrackter Arbeitsbaum unverändert; Baseline-Fortschreibung SBC-01→SBC-02 historisch 41 Adds. |
| K3-A v0.1.1–v0.1.4, README, SHA256SUMS | [Quellinventar](qualification/k3a_tq01/SOURCES.md) bindet exakte lokale Fassungen. Die vier K3-A-Dokumente und der alte Kandidatenbaum lagen bereits ungetrackt vor. v0.1.2–v0.1.4 sind keine Bestandteile der v0.1.1-Originalbindung. |
| Gesichertes Original | Arbeitsmanifest 28/28, `SHA256SUMS.original` bytegleich; `SHA256SUMS.bound` 28/28; `SHA256SUMS.build-directories` 25/25. Siehe Inventar für Einzelpins. |

Worker und Koordinator ohne ELF-Interpreter oder dynamische Sektion,
Observer-Archiv mit `observer.o`, `contract.o`, `linux_io.o`. Alle drei
Lieferartefakte sind bytegleich mit Original und gesichertem Rebuild.
Der historische Observer enthält Einbettungsfunktionen (kein installierter
Dienst). A1–A3 und Worker-Pins bleiben für K3-A maßgeblich; TQ01 verwendet
eigene feste Prozesse, die keinen historischen Kandidaten starten.

### 2. Notebook-Befund vom 25.12.2026

Debian **13.7 trixie**, x86-64, Linux **6.12.122+deb13-amd64**
(Paket `6.12.122-1`). PID 1 `/sbin/init`, cgroup `/init.scope`;
Systemmanager `running`, **257.13-1~deb13u1**, gleich CLI und
Paketversion; installierter `systemd-executor` vorhanden.
`/proc/1/exe` für das unprivilegierte Prüfkonto nicht auflösbar: Die Paketdatei
identifiziert nicht die aktiven Bytes. Ein Prozess-Snapshot belegt weder
die Clone-Grenzen noch den Adressraum über die Startstufen.

cgroup v2 bot die relevanten Controller an. Die im Benutzermanager-Teilbaum
vorgefundenen Rechte und die Controller-Sicht des Terminal-Scopes waren keine
Systemmanager-Delegation. Eine exklusive TQ-Slice war nicht vorhanden; Blank-,
Limit- und Eigentums-Readback bleiben vor Aufnahme erforderlich.

**Mechanismen und Grenzen:**

| Lokal geprüfte Schnittstelle/Dokumentation | Befund für TQ01 |
|---|---|
| `org.freedesktop.systemd1(5)`, `busctl … introspect` | Systembus mit PID 1, Methoden `StartTransientUnit`, `StopUnit`, `KillUnit`, `CancelJob`, `RefUnit/UnrefUnit` vorhanden. Privater `/run/systemd/private` root `0700`; User-Socket eigene Instanz. Systembus-Lesezugriff und installierter polkit `manage-units`-Eintrag (Admin-Authentisierung) sind kein Grant. Das unprivilegierte Prüfkonto hatte keine gebundene Autorisierung. Lokale Admin-Regeln nicht vollständig lesbar. Keine passenden `k3a*`/`tq01*`-Units gefunden; kein globaler Abwesenheitsbeweis. |
| `systemd.service(5)`, `systemd.kill(5)` | `ExitType=main`, MainPID-Verlust, `KillMode=control-group`, initiales Signal und `SendSIGKILL`/`FinalKillSignal`; PID 1 reapt eigene Kinder. `RuntimeMaxSec` relativ zum aktiven Dienst, Watchdog erst nach Startup, Stopp-Eskalation relativ zum Stopp (Manager-Default 90 s). `Restart=no` und keine Hooks für Kandidat. |
| `systemd.timer(5)`, `timerfd_create(2)` | Relative Unit-Timer und `WakeSystem=` sind keine vor Start bewaffnete absolute `CLOCK_BOOTTIME`-Frist. `TFD_TIMER_ABSTIME` dokumentiert; BOOTTIME zählt Suspend, disponiert im Schlaf aber keinen Nutzercode. |
| `systemd.resource-control(5)`, `systemd.exec(5)`, `systemd.unit(5)` | `TasksMax`, `Delegate=pids`, `DelegateSubgroup`, `LimitAS`, `CollectMode` und Unit-Referenzen dokumentiert. Unit-GC und cgroup-Prune unterscheiden; weder RefUnit noch offene Kernel-FDs verhindern nachgewiesen die Löschung. `DelegateSubgroup` beweist keine ab Geburt wirksame Platzierung und `LimitAS` schrumpft keine Mappings. |
| Kerneldateien und lokale `cgroups(7)`, `clone(2)`, `pidfd_open(2)`, `waitid(2)`, `proc_pid_stat(5)` | In `system.slice` messbar: `cgroup.events` (`populated`, `frozen`), `cgroup.freeze`, root `cgroup.kill` (nur Schreibrecht), `pids.current/max/peak/events/events.local`. `/boot/config` u.a. `CGROUP_PIDS`, `TIMERFD`, `PID_NS`; UAPI-Header `CLONE_INTO_CGROUP`, `CLONE_PIDFD`, pidfd-Syscalls. `/proc` lesbar für ausgewählte Daten. Unterstützte APIs sind keine erprobte Syscall-/Seccomp-/LSM- oder Reaping-Kette. |
| `org.freedesktop.login1(5)`, `systemd-inhibit --list` | `/sys/power/state`: `freeze mem`, `mem_sleep`: `s2idle [deep]`. Kein aktiver `sleep:block`; nur Delay bzw. Key/Lid-Handler. `suspend.target` bereits maskiert, übrige Schlaftargets nicht vollständig. `Inhibit` liefert gehaltenen FD und braucht zuständige Autorisierung; keine Suspend-Probe. `core_pattern=core`; wirksame Dump-Unterbindung später nachweisen. |
| Lokale Dateisystemprüfung, `fsync(2)` | Lokales ext4 und ein getrennter flüchtiger Bereich wurden beobachtet; der vorgeschlagene private Evidenzbereich war noch nicht vorhanden. Freier Platz bestätigt keine reservierten Bytes, dauerhafte Schreibfähigkeit, Sync-Latenz oder Stromausfallgarantie. |

### 3. Festgelegter Endpunkt für die Komponentenprüfung

**Eine transiente Slice, ein transienter Dienst.** Root besitzt die
Manager-/cgroup-Steuergrenze; allein der reservierte Startpfad setzt
`MainPID`, Jobgeneration und Limits. Nach dem Start hat die synthetische
Fixture feste nichtprivilegierte Identität, keine Mount-, Manager-,
Netz-, cgroup-Schreib- oder Evidenzrechte. Supervisor/Control bekommen
nur benannte FDs (Gate, eigene Kinder-/cgroup-Kontrolle, Status), keine
Änderungsrechte an äußeren Grenzdateien, Ledger oder Supervisor des
anderen Slots. Kein Scope, keine Timer-/Cleanup-Unit, kein Stop-Hook.

| Funktion | Zuständigkeit/implementierungsreife Abnahmegrenze |
|---|---|
| Exklusive Identität | Standard-PID 1: Manager-Namen, Limits und Jobs. Ergänzung im selben Manager: reservierte Generation, Hold-Markierung vor Realisierung, Clone-Gate und immutable FD-/Objektbindung. Weder Besitz von Pfaden noch PID-Zahl reichen. |
| Absoluter unabhängiger Stopp | Ergänzung **im PID-1-Start-/Jobpfad**: absoluter BOOTTIME-Event-Dispatch vor verzögerten Jobs, keine blockierende Evidenz-/D-Bus-Rundreise, ausschließlich gebundenes Slice-`cgroup.kill`. PID 1 übernimmt außerdem den nativen Gruppenstopp bei MainPID-Verlust. Für spätere K3-A-Integration wären zusätzlich W/T, unabhängige Fallbewaffnung, die A3-250-ms-Semantik und die Frühstopp-Cleanup-Frist gemäß v0.1.4 zu binden; der TQ01-6-s-Timer ist dafür kein Nachweis. |
| Retention | Manager-Erweiterung blockiert cgroup-Prune aller gehaltenen Objekte (inkl. Exit, Startfehler, Deaktivierung und GC) bis zur Schließungsquittung und erneutem Gate-Readback. Der Beobachter hält FDs zur Identitätsprobe. Bei Manager-/Kernel-Reset keine zugesicherte Retention: offener Vorfall, Ledger bleibt gesperrt. |
| Abschluss nach Supervisor | Manager protokolliert konsumierende Wait-/Adoptionsereignisse. Externer `tq01ctl` (ein Thread/Task, kein eigener Helfer) liest Kernel-/Reaper-Befunde, prüft Zeit und Objektidentität unabhängig von der Fixture und erhält die Sync-Bestätigung. Berechtigungen: Root-Readback für `/proc`/cgroup/Manager-Befunde und eng reservierte administrative Testaktionen nur per Backend; kein privater Ledger-Schreibzugriff aus der Fixture. |
| Wiederfreigabesperre/Evidenz | Externer `tq01d` (ein Thread/Task) macht als einziger die dauerhaften Zulassungs- und Abschlusswrites. Root-kontrolliertes Verzeichnis, dedizierte Schreiberidentität mit nur Ledger-/Evidenz-FDs und authentisiertem lokalem IPC; keine allgemeine Start-/Killbefugnis. Das Gatter im Manager akzeptiert ausschließlich die gesicherte Einmalentscheidung. Schreib-/Sync-Blockade sperrt, hält PID-1-Dispatch handlungsfähig; Server- oder Bestätigungsverlust bedeutet HOLD. |

Die Ergänzung erfordert einen **gebundenen Manager-Build**; lokale
Standarddokumentation zeigt keinen Plug-in-/Konfigurationspunkt für
Prune-Sperre, Dispatch und Reaper-Export. Ein äußerer Daemon allein kann
die Manager-interne Retention nicht übernehmen. Ein solcher Build samt
Executor, Schreiber, Beobachter und synthetischem Supervisor/Control ist
**noch nicht vorhanden**. Der Entwurf erfindet keine ausführbaren
Systemkommandos dafür: [Runbook](qualification/k3a_tq01/runbook.md)
gibt die verbindlichen künftigen Aufrufe, der
[Eigenschaftsentwurf](qualification/k3a_tq01/transient.properties.txt)
die systemd-Seite, [fixture.c](qualification/k3a_tq01/fixture.c) den
statisch prüfbaren festen Worker. Das ist der kleinste hier festgelegte
Pfad mit Standard-Managerstopp, echter Retention und ohne einen
weiteren per Lauf gestarteten Watchdog; keine Aussage über hard-realtime
Garantie. PID-1-/Kernel-Stillstand, I/O-Stall, nicht unterbrechbarer Task
und Suspend trotz Sperre können den Abschluss verhindern. STOP/FAIL/HOLD
bleibt in diesen Fällen zwingend; keine scheinsichere Zeitverlängerung.

**Dauerhafte Sperre.** Vorgesehen root-eigener Parent (`0700`), getrennte
exklusive Schreib-FDs und `0600`-Dateien, gebundener Mount, kein Symlink-
oder Fremd-Mount-Wechsel. Ein serialisierter Schreiber, bootübergreifende
Owner-/Ziel-/Token-/ID- und Generationsbindung, unveränderliche Statussätze
mit Sequenz, Größe und SHA-256, `O_EXCL` und Datei-/Verzeichnis-Sync.
`OPEN` liegt vor Manager-Start dauerhaft vor; verlorene oder nicht
korrelierbare Bestätigung öffnet nichts. Abschluss bindet Original-
Objekte, Zeiten, Reaping/EOF, Digest und bestätigten Sync; Betrieb nach
Crash/Reboot oder unbekanntem Status startet geschlossen. Fehlende,
unlesbare, unvollständige oder widersprüchliche Einträge werden als
sperrend behandelt. Nach Abschluss ist das Token verbraucht. Nur
separate Owner-Entscheidung mit neuer Lauf-ID und gesichertem Bezug auf
alte Evidenz ermöglicht eine weitere Aufnahme. Kein berechtigter
generischer Startpfad neben dem Gatter; direkte Root-Umgehung bleibt eine
explizite administrative Vertrauensgrenze.

### 4. Ressourcen und Prüfmatrix

**K3-A unverändert:** vier gleichzeitig existierende Tasks (Supervisor
1, kombinierter Adapter/Koordinator 1, Fixture inkl. Nachfahren 2);
128 MiB VA pro Prozess ab Geburt und 512 MiB Summe; Prüfphase ≤60 s,
gesamt ≤90 s, je Fall ≤10 s, Cleanup ab frühestem Stopp ≤30 s;
2 MiB logische Evidenz (sieben Slots à 256 KiB und gemeinsam 256 KiB
Zusatzreserve); null automatische Wiederholungen. `memory.max` ist
keine VA-Grenze. Auch PID-1-Clone/geerbte Mappings, Executor, FDs,
Evidenzzusatzbytes und Teilstarts bleiben offene Nachweise. Der Owner
muss für K3-A einen belegten vorbestehenden Pfad ohne zusätzliche
Laufaufgabe vorlegen oder einen **separaten** Ziel-/Infrastruktur- bzw.
Profilentscheid treffen. P2 kann das nicht ersetzen.

**TQ01 separat, prospektiv und nicht genehmigt:**

| Ressource | Harte P2-Sollgrenze |
|---|---|
| Tasks | Max. 6 gleichzeitig inkl. Threads, Nachfahren und nicht gereapter PIDs: max. 4 in Slice/Service (Supervisor/Executor bzw. Startstub 1, Control/Stub 1, Fixture/Stub und Kind max. 2), plus `tq01ctl` 1 und `tq01d` 1. Kein zusätzlicher `sudo`-/Shell-Launcher, polkit-Dialog, Core-Handler, I/O-Hilfsthread, Ereignis-/Trace-Collector, Unit-Hook oder weiterer Job-Executor mit Laufbezug. PID 1, Kernel und vorhandene lokale Systemdienste sind Infrastruktur; ihre neu erzeugte Laufaufgabe wäre mitzuzählen und ist ohne freien Slot unzulässig. Externe Prüfer starten vor den Tracks in ihren gezählten Slots; keine parallelen Preflight-/Cleanup-CLIs. |
| VA | Max. 256 MiB aktueller VA je gezähltem Prozess ab erster Startstufe (inkl. PID-1-Clone, Executor und beider Außenprozesse), Summe max. 1536 MiB; Soft/Hard-AS vor Kandidatenarbeit max. 256 MiB, im Dienst und bei allen Fallprozessen 128 MiB Soft/Hard. Birth-Evidenz und geerbte Mappings prüfen; fehlender Vorabnachweis blockiert. Keine Aussage zu physischem RAM, Swap oder CPU-Quote. `RLIMIT_CORE=0`, kein Core-Handler. |
| Zeit | Je Fall `BEGIN` vor Setup, max. 4 s bis zur gebundenen Beobachtung/Aktion, `D=t0+6s` absoluter Rückfall, `C=min(t_stop+8s,t0+14s)`; Gesamt-Sitzung max. 120 s BOOTTIME ab erstem Start der gezählten Prüfer inkl. Endbericht, Setup und der F-Diagnose nach `C`. Unwiderrufliche FAIL-Entscheidung bei `C`; maximal bis Sitzungsende nur endliche F-Nicht-Start-Diagnose und Schließungsprotokoll, kein weiterer Teststart. Danach Vorfallbearbeitung getrennt. |
| Logische Evidenz | Max. 2 MiB pro Fall: `binding`, `timeline`, `kernel`, `inner`, `closure`, `ledger` je max. 256 KiB, alle temporären und zurechenbaren Manager-/Journal-/Sperrbytes gemeinsam max. 512 KiB. Sitzung max. 15 MiB (7×2 MiB plus gemeinsam 1 MiB für Präflight, kontrollierte Außenprozesse, Index/Sitzungsschluss). Kein Budgetgewinn durch Löschen, kein unbegrenzter Journal- oder Tracing-Stream. Gezielte Manager-Meldungen müssen begrenzt und mitgezählt werden; nur generische, nicht zurechenbare Host-Telemetrie und FS-Metadaten ausgenommen nach Owner-Abnahme. Kein Quotenersatz durch freien Plattenplatz. |
| Folge | A → B → C → D → E → G → F genau einmal, keine automatische Wiederholung. Bei unerwarteter Abweichung keine weiteren Fälle. |

Vollständige Gates, Kommandos, Sollzeiten, unabhängige Beobachtung,
Evidenz, PASS/FAIL/BLOCKED und Cleanup je Prüfung stehen in der
[Qualifikationsmatrix](qualification/k3a_tq01/matrix.md) und den
[Start-/Bereinigungsanweisungen](qualification/k3a_tq01/runbook.md).
Zeitpunkt eines Kill-Requests, tatsächlicher Exit, Reaping, EOF und
Leerheit bleiben getrennte Befunde. Später physischer Abschluss ändert
keinen FAIL.

### 5. P1 — Owner-Vorlage: Administrative Provisionierung

**Entscheidung:** ☐ HOLD ☐ gesondert freigeben nach Vorliegen der unten
benannten Pins. **Owner / verantwortlicher Administrator / Ziel / Boot /
Beginn / Ablauf / Nachweise:** offen. P1 ist derzeit nicht vollziehbar:
Manager-/Executor-Handoff und zusätzliche Backend-Bytes fehlen.

Prospektiv zulässiger Umfang nach schriftlicher Bindung, auf diesem
Notebook in genau einem reservierten Wartungsfenster:

1. **Bytes und Hoheit:** lokal und offline geprüfte Pins für PID 1 und
   Executor samt Retention/Startgatter/Reaper-/Stoppintegration vorlegen;
   mit tatsächlich aktivem Manager abgleichen. Nur versionsgepinnten
   `tq01ctl`, `tq01d`, Supervisor, Control, Fixture unter
   `/usr/libexec/k3a-tq01/` root-eigen und nicht für Laufrollen
   beschreibbar bereitstellen. Keine neuen allgemeingültigen
   sudo-/polkit-Regeln. Root-Admin verantwortet Systemmanager,
   Host-cgroup und Suspend; reserviert numerische UIDs/GIDs
   `61170` (Schreiber), `61171` (Fixture) nach kollisionsfreier
   lokaler Identitätsprüfung; keine Logins, Zusatzgruppen oder
   aktiven Aufgaben unter diesen IDs. Zugriff der Fixture auf
   Admin- und Compliance-Pfade über Mount-/FD-/Rechteisolation ausschließen.
   Die stehende Administrator-Sitzung ist separat zu binden. Kein
   ungeprüfter PID-1-Tausch: Aktivierung/Handoff einer neuen PID-1-Fassung
   wäre eine eigene explizite Wartungsfreigabe mit geprüftem Rückweg;
   ohne aktiven passenden Manager keine P1-Abnahme und kein P2.
2. **Evidenz:** `/var/lib/k3a-tq01` und root-kontrolliertes
   `p2.binding` sowie private `ledger/`, `evidence/` bereitstellen;
   Schreiber nur mit übergebenen gebundenen FDs/Rechten in seinem
   Bereich. Mount, Eigentum, Offline-Speicher, Sync-Pfad, fehlende
   Fremdschreibrechte und Budgetmechanismus prüfen. Initialzustand
   geschlossen, ohne vorab verbrauchtes Lauf-Token. Keine Änderung
   globaler Quoten oder Journald-Konfiguration.
3. **Suspend-/Offline-Sicherung:** im freigegebenen Fenster rootseitig
   nur die fehlenden Runtime-Masken (`sleep.target`, `hibernate.target`,
   `hybrid-sleep.target`, `suspend-then-hibernate.target`; `suspend.target`
   bereits maskiert, unverändert) unter `/run/systemd/system` einrichten
   und effektiv geladene Sperren, keine Sleep-Jobs und einen gehaltenen
   `sleep:block`-FD vor `t0` bestätigen. FD-Übernahme durch einen
   gezählten Außenprozess, kein `systemd-inhibit`-Wrapper im Lauf.
   Kein direkter Kernel-Suspend, keine Fremdadministration, keine
   Änderung der globalen Netzwerkpolitik. Fixe Offline-/Mount-/IPC-
   Sicht gilt für alle synthetischen Prozesse.
4. **Gültigkeit/Risiken/Rückbau:** nur im benannten Boot und
   Wartungsfenster, max. 4 Stunden ab P1-Beginn; P2 nur innerhalb
   desselben Fensters. Risiken: PID-1-Regression betrifft den
   gesamten Host, Suspend vorübergehend gesperrt, Root-Pfade und
   ext4-Evidenz brauchen exklusive Hoheit, fehlerhafte Retention
   hält Ressourcen, Sync-Ausfall hält Sperre. Vor Rückbau nur die
   gebundenen Jobs/Domänen schließen und dies belegen; offene
   Gefahren als Vorfall behalten. Temporäre FDs/Masken, hinzugefügte
   Programme/Rechte und Reservierungen anhand vorher/nachher Inventar
   zurücknehmen; vorbestehende Suspend-Maske unverändert. Im Fall
   eines separat genehmigten Managerwechsels muss dessen Wartungsplan
   den Originalzustand einschließlich aktiver Bytes, Jobs und Limits
   wiederherstellen. Evidenz und offenes Ledger geschützt erhalten
   (ggf. nach nachgewiesener sicherer administrativer Übergabe), nie
   löschen oder durch Rückbau den Gate-Status öffnen.

P1 bereitet ausschließlich Infrastruktur vor. Keine Lern-, Fixture-
oder TQ01-Zielausführung aus P1; insbesondere kein Probe-Start zur
Erteilung einer nachträglichen P2-Genehmigung.

### 6. P2 — Owner-Vorlage: einmalige synthetische TQ01-Qualifikation

**Entscheidung:** ☐ HOLD ☐ einmalig genehmigen nach erfolgreicher P1
und erneuter Vorprüfung. **Owner / Administrator / Notebook / Boot /
P1-Abnahme / Ablauf / sieben reservierte IDs und Tokens / positive
Liste und SHA-256 des endgültig gebauten Kandidaten:** offen.

Bindung an `k3a_tq01` v0.1.0, das vorliegende Manifest und die vor P2
zusätzlich erforderlichen Backend-/Launcher-/Manager-Bytes. Änderungen
der Fixtures, Parameter oder Software-Pins erfordern erneute Bindung.
Anzuwenden: die feste Folge A,B,C,D,E,G,F, Profil in §4 und exakt der
einmalige `qualify`-Aufruf aus dem Runbook. Fehlende Voraussetzungen,
falsche Identität, ungebundene Befugnis, Budget-/Fristabweichungen,
Persistenz-/Beobachtungsverlust oder fehlende Retention: abbrechen,
verriegeln, gebundenen Stopp auslösen und fristgerechte Schließung
nachweisen. Knappheit oder Verspätung führt nicht zu einer Wiederholung.
F bleibt absichtlich gesperrt und wird nur als separater Vorfall
abschließend administriert, ohne automatische Freigabe. P2 bestätigt
gegebenenfalls einzelne synthetische Funktionen; weder K3-A-Ausführung
noch Pilot oder EXP-G03 folgen daraus.

### 7. Abschluss der Vorbereitung

Die einzige neue Datei außerhalb des separaten Kandidatenverzeichnisses
ist dieser angeforderte Plan. Die historische K3-A-Arbeitskopie,
Originalbindung und beide Commit-Baselines sind erhalten; die
[Positivliste](qualification/k3a_tq01/FILES.txt) identifiziert den rein
additiven Entwicklungsdiff. Lesender System- und Quellenabgleich:
keine Installation, Provisionierung, Aktivierung, cgroup-Anlage,
Rechte-/Quotenänderung, kein Netzwerk oder Neustart. Keine vorbereiteten
Prüfkommandos, Builds, dynamischen Qualifikationsläufe oder Learner
ausgeführt; keine Erfahrung erzeugt. Kein Commit, Push, Merge oder Pilot.
