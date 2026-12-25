# EXP-G02-F07 — K3-A-Komponentenqualifikationsplan v0.1.2

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.
## Transient Systemd Adapter Profile Revision

**Prospektiver Entwicklungskandidat · Ausführung BLOCKED.** Das Profil bindet den
vorhandenen systemd-Systemmanager als äußere Stoppinstanz und rechnet genau einen
flüchtigen Aufsichtsadapter in die Vier-Task-Hülle ein. Ein vorbestehender
administrativer Endpunkt für den unabhängigen absoluten Stopp **und** den
abschließenden äußeren Leerheitsnachweis ist für das Ziel nicht nachgewiesen.
Die verfügbaren Standardmechanismen von systemd erfüllen diese kombinierte
Anforderung in der vorgegebenen Topologie nicht.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
F03-D bleibt **STOP / HOLD, 0/11 ausgeführt**. F03-D und vollständige
R02-Sitzungen behalten ihre eigenen Profile und Nachweispflichten; ein
K3-A-Ergebnis schließt kein RR-Gate und erteilt keine Pilotfreigabe.

## 1. Quellenbindung und statischer Ausgangsbefund

- **SBC-01:** `f8d73886990f3ce3647ce07046fd5f5897f92c71`.
  **SBC-02:** `a392ae13df3472d629600e30764a3b7a30107193`. Beide Commitobjekte
  sind lokal vorhanden; SBC-01 ist Vorfahr von SBC-02, SBC-02 ist `HEAD`.
  Index und getrackter Arbeitsbaum entsprachen vor der Revision SBC-02.
  Der [Plan v0.1.1](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.1.md)
  sowie [`research/qualification/k3a/`](qualification/k3a/README.md) lagen
  bereits ungetrackt vor; sie gehören nicht zum Commit SBC-02.
- Maßgeblich für den Originalkandidaten sind der Plan v0.1.1 (SHA-256
  `8bffe6fe0d0ac69c67898c3aba51435fa4a0b070b54a30abf32dbd573ff65da0`),
  [README](qualification/k3a/README.md) und
  [SHA256SUMS](qualification/k3a/SHA256SUMS). Alle 28 Einträge stimmen im
  Arbeitsbestand überein: Herkunftsdokumente, Plan, Quellen, Header,
  Tests, Build-Regeln, statische Linkereingaben und drei Binärartefakte.
- Im gesicherten Original unter im privaten K3-A-Originalarchiv
  ist `SHA256SUMS.original` bytegleich mit dem Repository-seitigen
  `SHA256SUMS` (SHA-256
  `f92184e700710db05ba32eaa85da9124eda43f5a543670d65c406ed937eb4540`).
  `SHA256SUMS.bound` bindet dieselben 28 Einträge relativ zum Sicherungsroot;
  alle stimmen. Alle 25 Einträge in `SHA256SUMS.build-directories` stimmen
  im gesicherten Original, einschließlich der Linker-Maps, Objekte und
  Testbinärdateien. Original und gesicherter Rebuild binden dieselben
  drei Lieferartefakte:

  | Artefakt | SHA-256 |
  |---|---|
  | `k3a-worker` | `dc87d29b712abeeb3b8a2db132323204c5fc93087cf5b1017ca27ad88518c108` |
  | `k3a-coordinator` | `59167ef6e0c3a901eda3c0ca3f504fbeaf5d7025b003d3b91bb1925c97482f7a` |
  | `libk3a-observer.a` | `41a461aea2377e6df28014cb903801540aac7fcb8e26d0714e1459918b3b906d` |

  Statische ELF-/Archivprüfung: Worker und Koordinator ohne `INTERP` und
  dynamische Sektion; das Archiv enthält `observer.o`, `contract.o` und
  `linux_io.o`. Übereinstimmende Bytes und historische Rebuild-Belege
  sind kein neuer Build- oder Ausführungsnachweis.
- Quellenbasis der Machbarkeitsbewertung: die
  [F07-Bestandsaufnahme](ECA-01-EXP-G02-F07-Unified-Resource-Enforcement-and-Session-Supervision-Feasibility-Assessment-v0.1.0-SBC-02-Redacted-v0.1.0.md),
  die in v0.1.1 gebundenen F07-F01-/F07-F02-Unterlagen, die README und
  die Auftragsvorgaben zum transienten Profil. Ein separates gebundenes
  Ergebnisdokument zur adapterbezogenen Machbarkeitsanalyse war in diesen
  Quellen und im gesicherten Original nicht auffindbar. Die nachstehende
  Endpunktbewertung stützt sich auf die tatsächlichen Artefakte, lokale
  Schnittstellendokumentation und ausschließlich lesende Hostbefunde.
- **Lokaler Befund:** PID 1 meldet `systemd` in `/init.scope`;
  der lesend abgefragte Systemmanager meldet `running` und
  `257.13-1~deb13u1`, entsprechend dem installierten Debian-Paket.
  Kernel `6.12.122+deb13-amd64`, cgroup v2; `pids` wird angeboten und an
  der Hierarchiewurzel weitergereicht. `/run/systemd/private` ist ein
  root-eigener Socket mit Modus `0600`. Der aktive PID-1-Binärpfad konnte
  über `/proc/1/exe` nicht gelesen werden; die Paketversion ist keine
  Bindung der aktiven Prozessbytes. Lesbarkeit der Managerdaten und
  Controller-Verfügbarkeit belegen weder administrative Hoheit noch
  zulässige Delegation, Zielbindung oder Stoppwirkung.

## 2. Zielarchitektur und administrative Hoheit

```text
Außerhalb der Laufdomäne:
  Vorhandener systemd-Systemmanager (äußere Stoppinstanz)
  Vorbestehender administrativer Endpunkt (Pflicht; nicht nachgewiesen)

Prozesslose transiente Slice                         pids.max = 4
└─ einzige transiente Service-Unit, Wurzel prozesslos  pids.max ≤ 4, effektiv 4
   ├─ control/                                      pids.max = 2
   │  ├─ Adapter (MainPID, ein Task)
   │  └─ Koordinator (direktes Adapterkind, ein Task)
   ├─ A1/                                           pids.max = 2
   ├─ A2/                                           pids.max = 2
   └─ A3/                                           pids.max = 2
```

PID 1 verwaltet die Slice und die Servicegrenze; die innere Hierarchie
ist exklusiv an die vertrauenswürdige Aufsicht delegiert, etwa über
`Delegate=pids` und `DelegateSubgroup=control`. Die Servicewurzel muss
`+pids` an die Blätter weitergeben können und frei von direkt abgelegten
Tasks sein. Die Slice hat genau diese eine Service-Unit als Mitglied.
Der Administrator muss effektive Grenzwerte und Kapazität an sämtlichen
Vorfahren, den leeren Ausgangszustand, die Controller-Weitergabe, die
Zuständigkeiten und die geschlossene Aufnahme belegen. Die Grenzen
gelten vor dem jeweiligen Start. Ein autorisierter Einzelstart mit
eindeutigen Unit-Namen darf nicht an fremde Instanzen anknüpfen oder
durch Abhängigkeiten andere laufbezogene Prozesse erzeugen.

Der Adapter bleibt im `control`-Blatt, auch während A3. Eine Service-Semantik
mit Adapter als `MainPID` und `ExitType=main` ist der Entwicklungspfad:
Das Ende des A3-Worker-Hauptprozesses beendet die Unit nicht; das Adapterende
kann dagegen den Manager-Stopp auslösen. `Restart=no`, gruppenweite
Stoppwirkung (`KillMode=control-group`, finaler `SIGKILL`,
`SendSIGKILL=yes`) und endliche Start-/Lauf-/Stoppgrenzen sind zusätzliche
Manager-Sicherungen. Kein `ExecStartPre`/`ExecStartPost`, `ExecStop`/
`ExecStopPost`, Reload-Hook oder Fehlerdienst; keine Fristverlängerung durch
Unit-Notifikationen. Die tatsächliche Stoppwirkung für den delegierten
Teilbaum und das Verhalten bei Rennen mit Starts sind nachzuweisen.

Der Worker behält die getrennte, unprivilegierte UID/GID, leere
Zusatzgruppen, keine Capabilities, `NoNewPrivileges`, die gebundene
read-only Programm-/Laufzeitsicht und die Offline-Isolation. Kein
Manager-Steuerkanal, kein cgroup-Schreibrecht, keine Fremdaufnahme oder
Migration und keine administrativen FDs für den Worker. Adapter und
Koordinator erhalten ausschließlich die für ihre Rollen gebundenen
Rechte, einschließlich der für den bisherigen Startstub und die
UID-übergreifenden Readbacks notwendigen Befugnisse. Ein erreichbarer
User-Manager oder ein bestehender Terminal-Scope greift nicht als Ersatz.
Die privilegierte Zieladministration gehört zur Vertrauensgrenze.

### Prüfung des vorbestehenden administrativen Endpunkts

Der Endpunkt muss vor dem Adapter und unabhängig von dessen Prozess
verfügbar sein. Er bindet Ziel/Boot, Lauf-ID, Slice/Service, einmalige
Startbefugnis und `t0`; er hält das äußere Frist- und Startgatter,
verriegelt auch ausstehende Aktivierungen beim Stopp und veranlasst den
gruppenweiten Zwangsstopp über den Systemmanager. Er muss die gebundene
Domäne nach dem Adapterende selbst prüfen, zuständige Reaper-Befunde
aufnehmen und den äußeren Abschlussbeleg fristgerecht sichern können.
Blockierende Evidenz-I/O oder Manager-Anfragen des Adapters dürfen diesen
Stoppweg nicht verzögern. Der Endpunkt darf keinen neuen Prozess, Thread,
keine zusätzliche Unit und keine neue dauerhafte Konfiguration erfordern.

| Vorhandener Mechanismus | Tragweite und Grenze für dieses Profil |
|---|---|
| Systemmanager-API (`StartTransientUnit`, `StopUnit`, `KillUnit`) und Kernel-Gruppenstopp | Die lokale Schnittstellendokumentation beschreibt transiente Units und Stopp-/Kill-Anforderungen. Eine Anfrage benötigt aber einen autorisierten, weiterhin verfügbaren Auslöser. Sie belegt keine absolute Zeitbindung, keinen unabhängigen Abschlussbeleg und keine gesicherte Retention. Die konkrete transiente Slice-/Service-Bindung ist vorzuprüfen; insbesondere wird die Anlage der Slice über den `aux`-Parameter nicht vorausgesetzt. |
| `TimeoutStartSec=`, `RuntimeMaxSec=`, `TimeoutStopSec=` und Service-Watchdog | Relative Startpunkte bzw. Heartbeats. Sie umfassen nicht von sich aus die Zeit von externem `t0` über Staging und Startwarteschlange bis zum Cleanup und bilden die absoluten, fallbezogenen `CLOCK_BOOTTIME`-Fristen nicht ab. Auch ein konservativ kürzeres Backup beweist weder den Stopp im richtigen Zeitfenster noch Leerheit. |
| systemd-Timer | Laut lokalem `systemd.timer(5)` kann `OnBootSec=` mit `WakeSystem=` die suspendzählende Zeitbasis nutzen; dabei gelten Aktivierungs- und Genauigkeitsregeln. Eine Timer-Unit ist eine zusätzliche Unit und aktiviert einen Zieljob. Ein geeigneter bereits vorhandener Stopp- und Belegpfad ist nicht belegt; ein zusätzlicher Timer mit Hilfsdienst erfüllt dieses Profil nicht. |
| Unit-Referenzen, Sammelregeln und FD-Store | `RefUnit`/`UnrefUnit`, `CollectMode` und FD-Aufbewahrung betreffen Unit-Objekte bzw. Deskriptoren. Weder Unit-Lebensdauer noch ein offener FD beweisen, dass systemd/Kernelseite die cgroup nach dem Stopp bis zur Probe identisch und lesbar erhält. Der FD-Store führt keine Fristaktion aus und schreibt keinen Nachweis. |
| Vorhandene Admin-Schnittstelle, v0.1.1-Observer | Der Manager-Socket ist ein Steuertransport. `libk3a-observer.a` ist ein einzubettendes Archiv; eine solche Einbettung in einem vorbestehenden autorisierten, unabhängig dispatchenden Prozess ist nicht belegt. Ein Shell-Client, `systemd-run`, ein zusätzlicher Daemon, ein Stopphook oder ein nur vom Adapter bedienter Endpunkt schließen diese Lücke im Profil nicht. |

Quellen für die Mechanismen: lokal installierte Handbuchseiten
`org.freedesktop.systemd1(5)`, `systemd.service(5)`, `systemd.timer(5)`,
`systemd.kill(5)`, `systemd.resource-control(5)` und `systemd.unit(5)`.
**Entscheidung: BLOCKED.** Mit den konkret vorgefundenen Standardmechanismen
ist die Kombination aus absoluter Stoppdurchsetzung ab externem `t0`,
überlebender Beobachtung und abschließendem Beleg unter den Profilgrenzen
nicht realisiert. Ein anderweitig vorbestehender Endpunkt müsste positiv
identifiziert, administrativ gebunden und synthetisch nachgewiesen werden.
Die Bewertung behauptet keine allgemeine Unmöglichkeit für andere
Zielumgebungen oder ein gesondert genehmigtes Infrastrukturprofil.

## 3. Ressourcen- und Task-Bilanz

| Ressource | Verbindliche Obergrenze |
|---|---|
| Gleichzeitig existierende Tasks einschließlich Threads und Helfern | **4**, davon Adapter **1**, Koordinator **1**, Worker samt Nachfahren **2** |
| Virtueller Adressraum | Weiches und hartes `RLIMIT_AS` **128 MiB** (134217728 Bytes) pro Laufprozess; summiert **512 MiB** |
| Prüfphase / Gesamtdauer | **60 s / 90 s** ab `t0` |
| Einzelfall / Cleanup | **10 s** pro Fall, **30 s** ab Stopp, zusätzlich durch die jeweiligen absoluten Gesamtgrenzen gekappt |
| Logische Evidenz | **2 MiB** (2097152 Bytes), höchstens **7 Evidenzdateien à 256 KiB** |
| Automatische Wiederholungen | **0**; kein Ersatzlauf, Resume oder Restart |

| Phase | Adapter-Slot | Koordinator-Slot | Worker-Zweig | Max. gleichzeitig |
|---|---:|---:|---:|---:|
| Äußeres Staging, leere Slice, bis Service-Start | 0 | 0 | 0 | **0** bei nachweislich prozessloser Vorbereitung durch vorbestehende Infrastruktur |
| Start der Unit | 1 | 0 | 0 | **1**; `systemd-executor`, soweit eingesetzt, muss als derselbe einzelne Starttask im Adapter-Slot liegen und per `exec` in den Adapter übergehen |
| Start des Koordinators, FD-Übergabe, Vorprüfung | 1 | 1 | 0 | **2**; Startstub und Koordinator sind derselbe Task |
| Normalbetrieb, einschließlich A2 | 1 | 1 | 2 | **4**; Worker-Startstub und Worker nutzen denselben Task; der dritte Worker-Task in A2 muss vor Entstehung scheitern |
| A3 nach Hauptprozessende | 1 | 1 | 1 | **3** nach Reaping des Hauptprozesses; kein neuer Fall |
| Fehler, Abbruch, Reaping | ≤1 | ≤1 | ≤2 | **≤4**, ohne Ersatzprozesse; nicht gereapte Identitäten bleiben in der Abschlussbilanz |
| Äußerer Abschluss | 0 | 0 | 0 | **0** nach belegtem Ende und Reaping; nur vorbestehende Infrastruktur |

Der frühere Reserveplatz ist belegt. PID 1 und ein belegter vorbestehender
Endpunkt wären Infrastruktur; jeder dafür neu erzeugte Lauf-Task zählt,
auch wenn er außerhalb der Unit auftritt oder nur kurz lebt. Der Startpfad
muss für Fork/Clone, cgroup-Platzierung und `exec` im Manager nachgewiesen
werden: Ein unbilanzierter Launcher, ein außerhalb der Hülle geborener
Executor, Shells, PAM-/Policy-Aktivierung mit neuen Prozessen, Namespace-
Helfer, Hash-Werkzeuge, Core-Handler und Abschlusshelfer sind unzulässig.
Der Manager darf die Last nicht erst nach Start in die Hülle migrieren.
Für jede Startstufe sind wirksame AS-Grenze und Vererbung zu prüfen; der
Readback am fertigen Adapter beweist das Limit des Manager-Startstubs
nicht. Zulässig sind weder ein unbegrenztes Startfenster noch eine
nachträgliche Grenzanhebung. Teilstarts und Fehlerpfade zählen mit.
`RLIMIT_CORE=0` und Ausschluss eines anderweitig gestarteten Core-Handlers
sind Pflicht. Die Bilanz bezieht sich auf virtuellen Adressraum; aus ihr
folgt kein physisches Speicher-, Swap- oder CPU-Budget.

### Dateiinventar und zusätzliche Artefakte

Der Koordinator besitzt exklusiv `manifest.txt`, `A1.txt`, `A2.txt`,
`A3.txt`, `error.txt`; der Adapter exklusiv `adapter.txt` für Übergabe,
Aufsicht und Reaping; nur der vorbestehende Endpunkt besitzt
`closure.txt`. Dies sind **7 × 256 KiB = 1792 KiB** im Worst Case; es
bleiben **256 KiB** für *alle zusammen* zusätzlich zurechenbaren logischen
Dateibytes. Diese Reserve ist keine achte Evidenzdatei. Bisherige
Streampräfixe bleiben im jeweiligen Fallbeleg, keine separaten Rohkopien.
Ein privates exklusives lokales Verzeichnis, fester Namenssatz,
ein Schreiber je Datei, `O_EXCL`, Modus `0600`, `RLIMIT_FSIZE` für die
inneren Schreiber und ein gleichwertiger harter Endpunkt-Schreibrahmen
begrenzen die Dateien. Kein Überschreiben, keine Rotation, keine
Zwischenkopien. Bei Überlauf: Stopp, Präfix erhalten, FAIL/HOLD.

Das zusätzliche Byteinventar muss insbesondere transiente Unit-/Slice-Dateien,
vom Manager erzeugte Drop-ins und temporäre Fassungen, laufbezogene
Staging-/Protokolldateien und zurechenbare persistierte Meldungen
einschließen, soweit sie entstehen. Maßgeblich ist eine Obergrenze für
die Summe der erzeugten logischen Dateibytes einschließlich temporärer
Kopien und später entfernter Laufdateien; Löschen erzeugt kein neues
Budget. Stdout/stderr des Dienstes gehen nicht ins
Journal; kein Dump, keine Logumleitung, kein separates Startprotokoll.
Generische Host-Telemetrie und Dateisystemmetadaten bleiben nach dem
historischen Profil außerhalb der logischen Evidenzbilanz; gezielt
erzeugte Laufbelege oder zusätzliche laufbezogene Protokolle zählen
unabhängig vom Ablageort. Der Owner muss die konkrete Abgrenzung anhand
des Inventars bestätigen. Ob der tatsächliche Managerpfad inklusive
Fehlervarianten und zurechenbarer Meldungen in **256 KiB** passt, ist
**OPEN**. Ohne belastbare Obergrenze für diese Pfade ist die Ausführung
**BLOCKED**. Die Dateirechnung ist keine Quoten- oder Persistenzqualifikation.

## 4. Zeit, Stopp und Nachweise

1. **Zeitursprung und Zulassung.** Der vorbestehende Endpunkt erfasst `t0`
   auf `CLOCK_BOOTTIME` **vor der ersten laufbezogenen Initialisierung**,
   also vor Lauf-Staging, laufbezogenen Datei-/FD- und Unit-Anlagen,
   Startanfragen und Preflight. Er bindet denselben Wert an die
   Startfreigabe und den unabhängigen äußeren Dispatch. Vor jeglicher
   Startfreigabe muss der äußere Stoppweg bewaffnet und vor einer
   verspäteten Manager-Aktivierung geschützt sein. Adapter und
   Koordinator übernehmen das gebundene `t0`; `watch_begin()` liest
   die aktuelle Uhr nur zur Validierung (u. a. Zukunft, Überlauf,
   abgelaufene Arbeitsfrist), nie zum Neustart der Zeitbasis.
2. **Absolute Fristen.** Arbeitsgrenze `W=t0+60 s`, Gesamtgrenze
   `T=t0+90 s`. Für jeden Fall mit Beginn `b` gilt `D=min(b+10 s,W)`;
   `b` liegt vor Fall-Zulassung und Spawn. A1/A2 müssen einschließlich
   Schließung und Sicherung vor `D` fertig sein. A3 behält den
   erwarteten Blatt-Kill ab `D` nach belegter Restbelegung; die
   historische **250-ms-Dispatch-Toleranz** für Kill-/Stoppquittung
   ist kein zusätzlicher Arbeitszeitraum. A3 wird nur zugelassen,
   wenn `D+250 ms ≤ W`; die Quittung muss vor beiden Grenzen eintreffen.
   Bei gültigem A3-Stopp folgt ausschließlich Cleanup. Dessen Obergrenze
   ist `C=min(t_stop+30 s,T)`, ebenso beim unerwarteten Stopp.
   `t_stop` ist der früheste verbindliche Stoppauslöser: beim gültigen
   A3 der gebundene Zeitpunkt des Blatt-Stoppdispatchs, bei einer
   versäumten Frist die maßgebliche Frist, nicht der verspätete
   Dispatch oder die spätere Quittung. Eskalation setzt keine Uhr zurück.
3. **Dispatch und Ausfälle.** Der Adapter multiplexiert einen
   serialisierten Aufsichtskanal (Anforderung/Quittung über das
   gebundene Pipe-Paar) mit absoluten `timerfd`-Fristen und
   Koordinator-`pidfd`. Fallreihenfolge und Nachrichten werden vor
   `ARMED` bzw. `CASE_ACK` gebunden. Der äußere Endpunkt muss die
   gültigen Grenzen schon vor der jeweiligen Aufnahme kennen oder
   konservativ früher stoppen können. Er muss eine verspätete
   Zulassung verhindern, auch bei blockierter Einordnung, IPC oder
   Sicherung. Bei A1/A2-Fristablauf, fehlender A3-Quittung im erlaubten
   Fenster, Adapterverlust/-blockade, unerwartetem Koordinatorende oder
   Protokollfehler verriegelt die zuständige Aufsicht alle Starts und
   löst den Stopp des gesamten gebundenen Teilbaums aus. Die äußere
   Sicherung bleibt bis nach Adapterende wirksam und benötigt nach
   einem Fehler keine weitere Nachricht. Für eine bereits bestätigte
   A3-Cleanup-Phase gilt eine absolute äußere Eskalationsgrenze mit
   nachgewiesenem Spielraum **vor** `C` für Reaping, Probe und Sicherung;
   ein erst bei `C` gesendeter Kill erfüllt den Nachweis nicht.
   Die konkrete unabhängige Dispatch-Implementierbarkeit bleibt blockiert.
4. **Suspend und Überziehung.** `CLOCK_BOOTTIME` zählt Suspend mit.
   Ein normaler BOOTTIME-Timer garantiert keinen Code-Dispatch während
   Suspend. Das Ziel braucht eine nachgewiesene wirksame Suspend-Regel
   ohne Hilfsprozess oder einen nachgewiesenen unabhängigen
   BOOTTIME-Stoppweg mit passender Wake-Semantik. Beim Resume zuerst
   Fristen prüfen, keine verspätete Freigabe und kein nachträglicher
   A3-Erfolg; bei Überschreitung sofort Sicherheitsstopp und FAIL/HOLD.
   Nicht unterbrechbares Kernel-I/O, Manager- oder Kernel-Ausfall und
   verspätete Schließung bleiben offene Vorfälle bzw. Grenzverletzungen.
   Ein später erfolgreicher Sicherheits-Cleanup heilt die Fristverletzung
   nicht.
5. **Gruppenstopp, EOF und Reaping.** Im erwarteten A3 tötet der
   Koordinator ausschließlich das gebundene A3-Blatt mit `cgroup.kill`.
   Beim Fehlerstopp muss die gesamte Service-Domäne nach gesperrter
   Aufnahme erfasst sein, einschließlich aller Blätter und beider
   Aufsichtsprozesse; die Slice bleibt für die äußere Probe gehalten.
   Der Worker reapt sein Kind bei A1/A2 (korrelierter Wait-Status);
   der Koordinator reapt den Worker und als Subreaper den verwaisten
   A3-Nachfahren. Der Adapter wartet den Koordinator per gebundenem
   `waitid(P_PIDFD)` und muss bei Koordinatorverlust über eine vorab
   gebundene Subreaper-Kette übernommene Nachfahren reapen können.
   PID 1 wartet den Adapter; bei Adapterverlust muss der zuständige
   äußere Reaper auch übernommene Nachfahren nachweislich erfassen.
   Offene Writer-FDs dürfen bei der Übergabe nicht dupliziert bleiben;
   Ende der Streams und EOF sind separat zu erfassen. `pidfd`-Lesbarkeit
   zeigt Exit, belegt aber weder Wait-Status eines Nicht-Kinds noch
   Reaping. Ohne identitätsgebundenen Befund zu Reaper und Verschwinden
   aus der gebundenen Prozessidentität bleibt der Cleanup unbestätigt.
6. **Retention und Kernel-Leerheit.** Vor Aufnahme: Boot-ID,
   Unit-/Invocation-ID, cgroup-Pfad, cgroup2-Mount/-Identität,
   Gerät/Inode und gehaltene Verzeichnis-/Ereignisreferenzen binden.
   Prozessidentitäten umfassen PID, Startzeit, Mitgliedschaft und
   `pidfd`. Jedes Fall-Blatt bleibt bis zum identitätsgebundenen
   inneren Abschlussbeleg erhalten. Die Service- und Slice-cgroup
   bleiben bis zum gesicherten äußeren Abschlussbeleg erhalten;
   bei ausgefallener innerer Aufsicht muss der Endpunkt die für
   Fehlerbefunde relevanten Blätter weiterhin prüfen können. Die
   Halteverantwortung muss den Adapterausfall überleben und gegenüber
   Deaktivierung und Manager-GC gesichert sein. Mit verriegelter
   Aufnahme `cgroup.events: populated=0` am selben Objekt lesen,
   mit Identitätsprüfung vor und nach der Probe: innen je Fall,
   außen rekursiv für die prozesslose Slice nach Koordinator- und
   Adapterende, korreliert mit dem Service. Erst nach Sicherung der
   Nachweise und erneuter Prüfung der Startsperre darf die Domäne
   freigegeben werden. Ein verschwundener Pfad, ein später gleichnamiges
   Objekt, leeres `cgroup.procs`, EOF oder ein Unit-Status genügen nicht.

### A1–A3 und Ergebnisachsen

| Fall | Unveränderter Sollbefund |
|---|---|
| **A1** | Gebundener Start von Hauptprozess und genau einem Kind, Rechte/Limit-/Mitgliedschafts-Readbacks vor Freigabe; beide Exit 0, korrelierter Kind-Wait-Status, Reaping, EOF und Blatt-Leerheit. |
| **A2** | Zwei belegte Worker-Tasks; genau ein abgewiesener zusätzlicher Erzeugungsversuch mit `EAGAIN` und fallbezogenem `pids.events:max`-Delta von genau eins, kein zusätzlicher Task; danach Abschluss wie A1. Da auch die äußere Hülle bei vier Tasks ausgelastet ist, ist die Zählersemantik am gebundenen Blatt und seinen Vorfahren ausdrücklich zu belegen. Ein bloßer äußerer Grenztreffer ersetzt den fallbezogenen Befund nicht. |
| **A3** | Gebundener Hauptprozess endet mit Exit 0, Kind bleibt vor der Frist nachweislich im Blatt und hält den Statuskanal offen. Nur der erwartete Blatt-Kill zur Fallfrist mit gebundenem Kind-Exit, Reaping, EOF und Blatt-Leerheit erfüllt den Sollbefund. Ein Gesamtstopp oder ein Koordinator-/Adapterausfall ist kein A3-Erfolg. |

Der Abschluss unterscheidet vier Achsen: **Kernel-Leerheit** ist der
rekursive cgroup-Befund; **Exit/Reaping** ist der Prozess-/Wait-Befund;
**wissenschaftlicher Prüfstatus** ist der Soll/Ist-Vergleich der drei
Fälle; **Evidenzvollständigkeit** erfordert die vollständigen gebundenen
und fristgerecht gesicherten Belege. Der äußere Abschluss korreliert
alle erwarteten Belege über die gebundene Lauf-ID, Quell-/Planbindungen,
Identitäten sowie Dateigrößen und Prüfsummen; tatsächlich fehlende
Dateien bleiben als fehlend ausgewiesen. Sicherung umfasst die
geprüften Datei- und Verzeichnis-Syncs und die vom Endpunkt gebundene
Bestätigung nach deren Rückkehr. Ein erwarteter A3-Signalexit kann
zum Soll passen. Ein Exit 0, ein leeres Blatt oder eine intakte
Teilaufzeichnung genügt jeweils nicht für PASS. Vor Worker-Start fehlende
Pflichtvoraussetzung: **BLOCKED**. Nach Beginn Abweichung, Fristverletzung,
Persistierungsfehler oder fehlender Pflichtbeleg: **FAIL / HOLD**;
vorhandene Teilbelege erhalten, keine Fortsetzung oder Wiederholung.
**PASS — K3-A-Komponente** erfordert alle vier Achsen, exakte A1–A3-Sollbefunde
und vollständige Einhaltung des K3-A-Profils.

## 5. Prospektive Änderungsmatrix

| Betroffenes Modul | Notwendige Änderung | Begründung | Später erforderlicher synthetischer Nachweis |
|---|---|---|---|
| `coordinator.c`: `preflight()`, gebundene Eingaben; `observer.c`: `watch_arm()` | Die alte Ein-Task-Kontrollgruppe und flache Laufwurzel durch den gebundenen Slice-/Service-Pfad, `control` mit zwei Tasks und drei leere Fall-Blätter ersetzen. Slice-Limit 4, wirksame Vorfahren, Platzierung beider Prozessidentitäten, exklusive Topologie und Rechte vor Worker-Start prüfen. Aufruf-/Pfadkennung aktualisieren. | Der Adapter belegt den alten Reserveplatz. Die alten Prüfungen (`pids.current=1`, `control` mit Limit 1, unbegrenzte Vorfahren) passen nicht zur neuen Hülle. | Falsche Pfade, fremder Task, limitierender Vorfahr, frühe Aufnahme, fehlendes `pids`, Blatt mit Altlast oder vertauschte FD-Identität führen zur Ablehnung. A2: Grenzpfad und Kernelzähler trotz gleichzeitig voller Slice. |
| `observer.c` / `observer.h`: `watch_begin()`; Koordinator-Zeitbindung | Extern gebundenes `t0` annehmen und gegen Boot-/Laufbindung, aktuelle Uhr, Überlaufschutz und absolute Fristen prüfen. `case_due()`/`stop_due()`-Grenzen und die A3-Dispatch-Regel beibehalten; bei versäumten Fristen konservativ vom maßgeblichen Auslöser rechnen. | Start und Staging dürfen kein neues Zeitbudget erhalten. | Künstliche Uhr: Stagingverzug, falsches/zukünftiges `t0`, Überlauf, exakte Fristgrenzen, Suspend-Sprung, verpasste A3-Quittung und kein Cleanup-Neustart. |
| Ein neuer flüchtiger Adapter mit wiederverwendeter Observer-Logik | Ein Task, Service-MainPID, kein Helper. Koordinator aus gepinnten Bytes im `control`-Blatt starten und als Kind überwachen; gebundenen `pidfd`, nichtblockierendes Pipe-Paar und absolute Timer dispatchen; Reaping/Subreaping und begrenzten Adapterbeleg liefern. Koordinator-FDs `0–2` an `/dev/null`, `3` gebundene Servicewurzel, `4` privates Evidenzverzeichnis, `5` gepinntes Worker-ELF, `6/7` gebundene Pipe-Enden. Worker behält nur seine bisherigen `0–2`. | Start-, Status- und Wait-Zuständigkeit in einem Aufsichtspfad; kein neuer Worker-Pfad. | Prozess-/FD-Inventar ab Manager-Starttask, gepinnte `exec`-Bytes, keine FD-Lecks, Blockaden und Teilstarts, Pipe-EOF, Koordinatorverlust mit Nachfahren, Adapterverlust mit unabhängigem Stopp. |
| `coordinator.c`: `manifest()`; `contract.h`, Build-/Quellbindung und Kandidatenprüfsummen | Neue Plan-/Profildigests und versionierte Bindung für Adapter, Koordinator, unveränderte Worker-Bytes, Quellen/Build-Eingaben und relevante Runtime; Manager und Executor, Endpunkt, Unit-Parameter, Ziel/Boot, Identitäten, FD-Vertrag, Fristen, Rechte und Artefaktinventar erfassen. Tatsächlich ausgeführte Bytes aus geprüften FDs bzw. über einen nachweislich unvertauschbaren Manager-Startpfad binden. Historische Pins getrennt erhalten. | v0.1.1-Plan-Digest und alte Root-/FD-Annahmen dürfen keine v0.1.2-Konfiguration bestätigen. | Falscher Digest/Boot/Unit, Pfadtausch, inkonsistente `t0`-Werte, Fremdmanifest und FD-Verwechslung werden abgelehnt; Worker-Digest entspricht v0.1.1. |
| `observer.c`: Abschlusslogik; Schnittstelle zum vorbestehenden administrativen Endpunkt | Inneren Adapterbeleg vom äußeren `closure.txt` trennen. Die bisherige äußere Datei für Slice-/Service-Identität, absolute Zeiten, Stoppauslöser, beobachtete Leerheit, Reaper-/Exit-Befunde, EOF-/Evidenzkorrelation und Abschlussstatus erweitern. Nur der Endpunkt schreibt sie nach Adapterende. Seine fristgerechte Sicherungsbestätigung binden; ein vor dem Sync geschriebener Status (`closure_candidate`) ist kein Erfolgsbeleg. Kein zusätzlicher Endpunkt-Prozess. | Nur eine noch handlungsfähige Instanz außerhalb der Hülle kann die abschließende Kernelprobe und Sicherung belegen. | Identitätstausch, frühe cgroup-Entfernung, ausbleibendes Reaping, belegter Teilbaum, fehlende/verspätete Endpunktbestätigung, Schreib-/Sync-Fehler und Budgetüberlauf führen zu nicht bestandenem Abschluss; Teilbelege bleiben erhalten. |

`worker.c`, Worker-Binärbytes, Fallreihenfolge und Worker-Protokoll
bleiben unverändert. Die Matrix beschreibt Entwicklungsbedarf; sie
ändert keine Quelle und setzt keine Implementierung des äußeren
Endpunkts voraus.

## 6. Akzeptanz und Befundgrenzen

**VERIFIED** = mit dem benannten statischen Beleg bestätigt; **OPEN** =
konkret fehlender Nachweis; **BLOCKED** = Pflichtbedingung hat gegenwärtig
keinen nachgewiesenen zulässigen Pfad oder scheitert an einer solchen
Abhängigkeit; **NOT APPLICABLE** = außerhalb des Profils. Kein statischer
Befund ist eine praktische K3-A-Qualifikation.

| Voraussetzung | Status | Begründung / späterer Nachweis |
|---|---|---|
| Historische Quellen- und Artefaktbindung | **VERIFIED** | Commit-/Prüfsummenabgleich und statische Artefaktprüfung nach § 1. |
| Systemmanager, cgroup v2 und angebotener `pids`-Controller | **VERIFIED** | Lesender Befund am lokalen System; keine Aussage über den künftig exklusiven Zielbaum. |
| Administrative Hoheit und Delegation | **OPEN** | Konkrete autorisierte Ziel-/Boot-/Admin-Bindung, Anlage und Hoheit der exklusiven transienten Hierarchie, wirksame `pids`-Weitergabe, Rechteabgabe, geschützte FD-/Mount-/Netz-Sicht und Kernel-/LSM-Semantik fehlen. |
| Lückenlose Task- und Ressourcenbilanz | **OPEN** | Slotrechnung ist konsistent. Ab Geburt wirksame Hülle und Limits auch für den Manager-Executor, keine Nebenprozesse, effektive Limits der Vorfahren und Budget der Zusatzartefakte sind nicht nachgewiesen. |
| Unabhängige absolute Fristdurchsetzung | **BLOCKED** | Kein gebundener Endpunkt für `CLOCK_BOOTTIME` ab externem `t0`, einschließlich blockiertem Manager-Startpfad, Fallfristen, A3-Übergang und Cleanup. Relative Servicegrenzen reichen nicht. |
| Ausfall oder Blockade des Adapters | **BLOCKED** | `MainPID`-Verlust kann den Manager-Stopp auslösen; ein lebender blockierter Adapter, ausstehende Starts und Abschluss nach Adapterverlust sind damit nicht abgedeckt. Unabhängige Injektion von Exit, Blockade und I/O-Stall erforderlich. |
| Ausfall des Koordinators | **OPEN** | Direkte Elternschaft und `pidfd`-/Pipe-Überwachung sind spezifiziert; unvollständige Quittungen, Adoption lebender Enkel, gruppenweiter Stopp und Wait-Befunde sind ungeprüft. Der End-to-End-Abschluss hängt zusätzlich vom äußeren Endpunkt ab. |
| Vollständiger Nachfahren-Cleanup | **OPEN** | Gruppenstopp samt Sperre gegen verspätete Starts, Reaper-Kette bis PID 1, EOF-/Wait-Korrelation und Umgang mit nicht rechtzeitig endenden Tasks praktisch nachweisen. |
| Suspend und Zeitüberschreitungen | **BLOCKED** | BOOTTIME-Semantik ist bekannt; eine wirksame profilkonforme Suspend-Regel bzw. ein nachgewiesener unabhängiger Stoppweg für diese Situation fehlt. |
| Retention und äußerer Leerheitsnachweis | **BLOCKED** | Keine belegte Retention derselben Kernelobjekte über Unit-Ende und Adapterausfall sowie kein vorbestehender äußerer Zeuge und Schreiber. |
| Evidenzintegrität | **BLOCKED** | Statische Dateirechnung ist vorhanden; harte Obergrenzen für Zusatzartefakte, überprüfte Exklusivität, Digest-/FD-Korrelation und sichere fristgerechte Endpunktquittung fehlen. |
| Historische Fallsemantik A1–A3 im Plan | **VERIFIED** | Vorgaben und Worker-Bindung statisch gegen v0.1.1 geprüft; dies ist keine Aussage über die Ausführung unter der neuen Hülle. |
| A1–A3 unter dem transienten Profil | **OPEN** | Später alle Sollbefunde synthetisch nachweisen, insbesondere Blatt-Zähler bei A2 und unveränderte A3-Fallfrist mit ausschließlich innerem erwarteten Kill. |
| Übertragung auf F03-D, vollständige R02-Sitzungen oder Pilot | **NOT APPLICABLE** | Eigenständige Profile, Evidenzanforderungen und Owner-Freigaben. |

## 7. Separate Owner-Entscheidungsvorlage — spätere Implementierung

**Vorlage, keine Freigabe. Status: Entscheidung offen; derzeit HOLD.**

| Entscheidungspunkt | Vom Owner festzuhalten |
|---|---|
| Disposition | ☐ HOLD beibehalten · ☐ Statische Prüfung eines konkret benannten vorbestehenden Endpunkts beauftragen · ☐ Nach dokumentierter Auflösung der Endpunkt-/Retention-Blocker ausschließlich eine begrenzte Kandidatenimplementierung separat genehmigen |
| Ziel und Administration | Gebundenes Debian-Ziel, Boot-/Manager-/Executor-Bindung, verantwortlicher Administrator, konkret vorbestehender Endpunkt und dessen Autorität für Startverriegelung, absoluten Stopp, Reaping-Befunde, Retention und äußeren Abschlussbeleg. |
| Profilgrenzen | Vier Tasks ohne Reserve, keine weiteren laufbezogenen Prozesse oder Units, exakter Start- und FD-Pfad, Suspend-Regel und Zeitreserve für Cleanup, privater Evidenzort einschließlich vollständiger Bytebilanz und Abgrenzung der Host-Telemetrie. |
| Umfang einer späteren Entwicklungsfreigabe | Nur die Module aus § 5, unveränderter Worker und historische Artefakte. Synthetische Nachweise mit negativen Pfaden separat festlegen; eine Implementierungsfreigabe autorisiert weder Systemprovisionierung noch Unit-/cgroup-Aktivierung oder einen Qualifikationslauf. |
| Wenn der Endpunkt fehlt | HOLD; ggf. bereits geeignetes Ziel benennen oder einen Infrastrukturvorschlag mit eigenen Grenzen und Genehmigungen vorlegen. Kein stillschweigender Zusatzdienst, keine Lockerung von Frist, Retention oder Taskgrenze. |

**Entscheidung / Owner / Datum / Referenz auf verbindliche Belege:** offen.
Ein späterer einmaliger K3-A-Qualifikationslauf erfordert eine eigene
Owner-Entscheidung nach Schließung aller Pflichtbedingungen. EXP-G02,
EXP-G03 und PRQ-10 bleiben in den eingangs genannten Zuständen.

## 8. Abschluss dieser Revision

Einzige Ergänzung ist dieses Dokument. Abschlussprüfung: `HEAD` und Index
entsprechen weiterhin SBC-02; SBC-01 bleibt dessen nachgewiesener Vorfahr.
Die historischen Dateien und v0.1.1-Prüfsummen stimmen weiterhin mit
Arbeitsbestand und gesichertem Original überein. Der separate Diff gegen
`/dev/null` weist ausschließlich die neue Markdown-Datei aus; die bereits
vorhandenen ungetrackten v0.1.1-Dateien bleiben unverändert.

Die Bearbeitung bestand aus lesender lokaler Verifikation und Dokumentation:
kein Build oder Testlauf, keine Implementierung, keine Unit-/cgroup-Aktivierung,
keine Systemkonfigurationsänderung, kein Netzwerk, kein Qualifikationslauf,
kein Learner-Start, keine Exploration, kein Commit, Push oder Merge.
