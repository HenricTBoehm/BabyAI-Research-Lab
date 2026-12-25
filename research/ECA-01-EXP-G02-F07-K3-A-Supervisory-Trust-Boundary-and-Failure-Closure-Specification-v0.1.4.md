# EXP-G02-F07 — K3-A v0.1.4

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.
## Supervisory Trust Boundary and Failure Closure Specification

**Empfehlung: HOLD – TARGET PRECONDITIONS.** Variante C hat eine konsistente
Vertrauensgrenze. Das Debian-Notebook ist im vorgefundenen Zustand für dieses
Profil nicht zur Qualifikation freigabefähig. PID 1 bietet einen dokumentierten
Rückfallstopp, aber kein nachgewiesenes Gesamtverfahren für absolute Fristen,
Retention, äußeren Schließungsbeleg und ausfallsichere Wiederfreigabesperre.
Der dafür nötige vorbestehende administrative Endpunkt ist nicht gebunden.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
F03-D bleibt **STOP / HOLD, 0/11 ausgeführt**. F03-D und R02 behalten ihre
eigenen Profile und Nachweispflichten; kein RR-Gate wird geschlossen.
Diese Spezifikation ist konzeptionell und statisch; sie erteilt keine
Entwicklungs-, System-, Ausführungs- oder Pilotfreigabe.

## 1. Quellenbindungen

| Prüfgrundlage | Lokal verifizierter Befund |
|---|---|
| SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71` | Commit und Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`; 54/54 Zeilen des SBC-01-Quellinventars stimmen mit den Blobs dieses Commits. SBC-01 ist Vorfahr von SBC-02. |
| SBC-02 `a392ae13df3472d629600e30764a3b7a30107193` | `HEAD`, Tree `e714e613d84c3e300d627ab89ac7853d454641ee`; 40/40 Zeilen des SBC-02-Quellinventars stimmen mit den Blobs dieses Commits. Index und getrackter Arbeitsbaum entsprechen dem Commit. |
| [Plan v0.1.1](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.1.md) | SHA-256 `8bffe6fe0d0ac69c67898c3aba51435fa4a0b070b54a30abf32dbd573ff65da0`; Bestandteil der historischen Originalbindung. |
| [Plan v0.1.2](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.2.md) | SHA-256 `fb0ac5c13e01edc581e54e743e0ce823999852cb8c17bd6ce7ef00a075b6be90`; prospektive lokale Fassung. |
| [Review v0.1.3](ECA-01-EXP-G02-F07-K3-A-Independent-Supervisory-Process-and-Resource-Profile-Review-v0.1.3.md) | SHA-256 `3af14aeceaea53eb981119f22b57b46a555be4fa807f51e3b179c1c7a604f58e`; lokale Entwurfsgrundlage für C. |
| [README](qualification/k3a/README.md) und [SHA256SUMS](qualification/k3a/SHA256SUMS) | README: `5f596e6224c6faead7e60857523e75c325f3446761be599d93cc0d83de664c31`. Manifest: `f92184e700710db05ba32eaa85da9124eda43f5a543670d65c406ed937eb4540`; 28/28 Einträge im Arbeitsbestand stimmen, einschließlich der drei auch gegen SBC-02 gebundenen F07-Herkunftsdokumente, Quellen, Tests, Linkereingaben und Lieferartefakte. |
| im privaten K3-A-Originalarchiv | `SHA256SUMS.original` ist bytegleich mit `SHA256SUMS`. `SHA256SUMS.bound` enthält dieselben 28 Pfad-/Digest-Bindungen relativ zum Sicherungsroot (28/28 bestätigt); `SHA256SUMS.build-directories` bindet 25/25 weitere Manifestzeilen, darunter Maps, Objekte und Testbinärdateien. |

Die drei Plan-/Review-Dateien und der Kandidatenbaum lagen bereits
ungetrackt vor. v0.1.2 und v0.1.3 gehören weder zu SBC-02 noch zur
v0.1.1-Originalbindung. Der in der README benannte lokale v0.1.0-Entwurf
stimmt mit `dba3927743c076fbdd78519a56c6b553db7296b1747b3388a8ceea2b1c370782`
überein; er ist als nicht genehmigt und nicht ausgeführt gekennzeichnet.
Der Abgleich belegt keine Ableitung von v0.1.1 aus diesem Entwurf.

| Lieferartefakt v0.1.1 | SHA-256, bytegleich in Arbeitsbestand, gesichertem Original und gesichertem Rebuild |
|---|---|
| `k3a-worker` | `dc87d29b712abeeb3b8a2db132323204c5fc93087cf5b1017ca27ad88518c108` |
| `k3a-coordinator` | `59167ef6e0c3a901eda3c0ca3f504fbeaf5d7025b003d3b91bb1925c97482f7a` |
| `libk3a-observer.a` | `41a461aea2377e6df28014cb903801540aac7fcb8e26d0714e1459918b3b906d` |

Worker und Koordinator haben statisch keinen ELF-Interpreter und keine
dynamische Sektion; das Archiv enthält `observer.o`, `contract.o` und
`linux_io.o`. `observer.c` liefert Einbettungsfunktionen des alten
Kandidaten, keinen eigenständigen Supervisor oder installierten
administrativen Endpunkt. Die dokumentierten historischen synthetischen
Tests und der symbolische F07-F02-Befund sind keine Zielsystemnachweise.
Für C bleiben Worker-Bytes, Protokoll und serielle A1–A3-Sollfolge gepinnt;
die alten Koordinator-/Observer-Bytes belegen keinen Kandidaten für C.

## 2. Administrative Vertrauensgrenze und Zuständigkeit

Die Gesamthülle ist eine exklusive, prozesslose transiente Slice mit genau
einer transienten Service-Unit. Die prozesslose Servicewurzel enthält das
Supervisor-Blatt und den prozesslosen Arbeitsbaum. Im Arbeitsbaum liegen
das Blatt des kombinierten Tasks und die drei Fall-Blätter; höchstens ein
Fall-Blatt ist aktiv. PID 1 und der zu bindende vorbestehende administrative
Endpunkt liegen außerhalb der Hülle. Der Endpunkt bezeichnet eine konkrete
ausführende Funktion vorhandener Infrastruktur, keine zusätzliche Unit,
keinen neu gestarteten Prozess und keine weitere Aufsichtsebene.

| Rolle | Technische Befugnis und Laufzeitaufgabe | Fehlergrenze und Verantwortung |
|---|---|---|
| Worker und Nachfahren | Feste Offline-Fixture, getrennte unprivilegierte UID/GID, `NoNewPrivileges`, keine Capabilities oder Zusatzgruppen; nur gebundene Pipes, schreibgeschützte Programm-/Laufzeitsicht. Keine cgroup-/Manager-Steuerrechte, Verwaltungs-FDs, Migration oder externe Netzschnittstelle. | Fehler bleiben im Fall-Blatt; keine Befugnis zur Zulassung, zur Beurteilung eigener Kernelgrenzen oder zum Schreiben der Evidenz. |
| Kombinierter Adapter/Koordinator | Ein Task; gebundener Fallstart, irreversible Rechteabgabe im Startstub, Limit-/Mitgliedschafts-Readbacks, Fall-I/O, Wait/Subreaping und innere Evidenz. Nur hier liegt der erwartete A3-Blatt-Kill. | Ein Fehler kann beide inneren Funktionen gleichzeitig ausfallen lassen. Die nötigen UID-/Readback-Rechte dürfen weder Zugriff auf den Supervisor noch Änderung der äußeren Limits, Sperren, Timer, gehaltenen Objekte oder Abschlussevidenz erlauben. |
| Unabhängiger Supervisor | Ein Task, `MainPID`, Elternprozess des kombinierten Tasks und vorgesehener Subreaper; eigenständige Fallzulassung, absolute Timer, `pidfd`-Beobachtung, gebundener Gruppenstopp und Leerheitsprobe für den Arbeitsbaum. | Unabhängig vom inneren IPC-/Dateipfad. Liefert den inneren Abschlussbefund und endet; kann den äußeren Abschluss nach seinem eigenen Ende nicht bezeugen. Bei Ausfall greift der äußere Rückfall. |
| Vorhandener systemd-Systemmanager | Verwaltet Slice, Servicegrenze und Jobs; bindet den Supervisor als `MainPID`, stellt den dokumentierten Gruppenstopp und den Reaper-Pfad für sein Kind bereit. | Rückfallstopp bei Verlust oder überwachten Stillstand des Supervisors, soweit der Manager selbst handlungsfähig ist. Unit-Zustand, Kill und Exit-Status allein sind kein Schließungsbeleg. |
| Externe administrative Verantwortung | Der **gebundene vorbestehende Endpunkt** beherrscht Einmalzulassung, `t0`, absolute Rückfallsicherung, Aufnahmesperre, Retention und die abschließende Probe samt Evidenzsicherung. Der **verantwortliche Administrator** trägt die Zuständigkeit für Hoheit, Evidenzerhalt und Gefahrenabwehr. Der **Owner** entscheidet über Bindung und eine etwaige spätere Wiederfreigabe. | Menschliche Entscheidung ersetzt keinen fristgebundenen Dispatch. Der Endpunkt muss Supervisor-Ausfall überstehen und darf nicht auf neue Nachrichten des Supervisors angewiesen sein. Ohne gebundenen Endpunkt gibt es keine Startbefugnis. |

**Trusted Computing Base (TCB).** Für Durchsetzung und Nachweis werden der
Hostkernel einschließlich cgroup-, PID-, Uhr-, Rechte- und Dateisystempfad,
PID 1 samt Start-/Executor-Pfad, der administrative Endpunkt mit Sperr- und
Evidenzpfad sowie der Supervisor und die privilegierten Funktionen des
kombinierten Tasks vertraut. Die Worker-Fixture ist als Prüfeingabe
inhaltlich gepinnt und liegt außerhalb der administrativen TCB.

Außerhalb des Selbstnachweises liegen die Integrität der Host- und
Bootkette, die korrekte Tätigkeit der privilegierten Administration und
des Owners, der Ausschluss konkurrierender privilegierter Eingriffe und
die Verfügbarkeit der gemeinsamen Kernel-, Scheduling-, Energie- und
Speicherpfade. K3-A kann konkrete Bindungen und den beobachteten Ablauf
prüfen. Es kann weder seine eigene TCB unabhängig attestieren noch Schutz
vor privilegierter Manipulation, unabhängige Verwahrung oder erfolgreiche
Schließung trotz Ausfall dieser TCB beweisen. Die administrative Annahme
ist kein operativer Nachweis. Hier endet die Aufsichtskette.

## 3. Verbindliches Ressourcenprofil

| Ressource | Obergrenze |
|---|---:|
| Unabhängiger Supervisor | 1 Task |
| Kombinierter Adapter/Koordinator | 1 Task |
| Worker einschließlich aller Nachfahren | 2 Tasks |
| Gesamte Task-Anzahl | 4 |
| Virtueller Adressraum pro Prozess, soft/hard | 128 MiB (134217728 Bytes) |
| Summiertes Adressraumbudget | 512 MiB |
| Prüfphase | 60 s |
| Gesamtdauer | 90 s |
| Einzelfall | 10 s |
| Cleanup ab Stopp | höchstens 30 s |
| Logische Evidenz | 2 MiB (2097152 Bytes) |
| Automatische Wiederholungen | 0 |

**Durchsetzung ab Geburt.** `pids.max`: Slice und Servicegrenze effektiv
4, Supervisor-Blatt 1, Arbeitsbaum 3, Kontrollblatt 1, je Fall-Blatt 2.
Leerer Ausgangszustand, Controller-Weitergabe, wirksame Vorfahrengrenzen
und Kapazität, Exklusivität und Verbot fremder Aufnahme oder Migration
sind nachzuweisen. Das Tasklimit zählt Threads. Jede eigens erzeugte
Laufaufgabe zählt auch außerhalb der Slice und bei Teilstart oder Fehler.
Ein Executor oder Startstub darf nur im Slot seines Zielprozesses laufen
und per `exec` in diesen übergehen; Platzierung durch nachträgliche
Migration genügt nicht. Kein zusätzlicher Launcher, Aufsichts-/Abschlusshelfer,
Thread, Unit-Hook, PAM-/Autorisierungsnebenprozess oder Core-Handler.
Vorhandener PID 1 und ein belegter vorbestehender Endpunkt sind Infrastruktur.
Nach Ende des Arbeitsbaums bleibt höchstens der Supervisor; beim äußeren
Abschluss sind keine Lauf-Tasks mehr vorhanden. Noch nicht gereapte
Identitäten bleiben bis zum Reaper-Beleg in der Abschlussbilanz.

Tatsächlicher Adressraum und wirksames, nicht anhebbares `RLIMIT_AS` sind
ab der ersten gezählten Startstufe einschließlich PID-1-Clone,
geerbter Mappings, Executor und `exec` zu belegen. `LimitAS=` oder ein
Readback erst am Zielprogramm schließt kein Startfenster; `RLIMIT_AS`
verkleinert geerbte Mappings nicht. `memory.max` begrenzt eine andere Größe.
Keine physische Speicher-, Swap- oder CPU-Qualifikation. `RLIMIT_CORE=0`
und Ausschluss anderweitiger Dump-Pfade sind Pflicht.

**Evidenzbudget.** Private exklusive lokale Ablage außerhalb von Git:
`manifest.txt`, `A1.txt`, `A2.txt`, `A3.txt`, `error.txt`, `adapter.txt`,
`closure.txt`; höchstens **7 × 256 KiB = 1792 KiB**. Je Datei ein Schreiber,
`O_EXCL`, Modus `0600`, erzwungene Größenlimits, begrenzte Streampräfixe.
Der kombinierte Task besitzt die inneren Dateien; nur der Endpunkt
schreibt `closure.txt` und nimmt den begrenzten Supervisor-Befund auf.
Die verbleibenden **256 KiB** umfassen zusammen alle zusätzlich
zurechenbaren logischen Dateibytes (auch temporäre Unit-/Staging-Dateien,
später Gelöschtes, gezielte Manager-Meldungen und laufbezogene
Sperr-/Bestätigungsdatensätze im administrativen Pfad). Kein achtes
Evidenzfile, keine Rotation, keine Streamausgabe ins Journal, kein
Überschreiben oder Zurückgewinnen von Budget durch Löschen.
Generische Host-Telemetrie und Dateisystemmetadaten bleiben nach dem
historischen Profil außerhalb; der Owner muss die konkrete Abgrenzung
bestätigen. `RLIMIT_FSIZE` allein beweist weder das Gesamtbudget noch
die Bytes des Managers. Überlauf oder Sicherungsfehler: Stopp,
Teilbelege erhalten, FAIL/HOLD nach Beginn.

## 4. Zeit-, Stopp- und Schließungssemantik

1. **Zeitursprung und Vorbewaffnung.** Der Endpunkt nimmt einmalig `t0`
   auf `CLOCK_BOOTTIME` vor jeder laufbezogenen Initialisierung,
   einschließlich laufbezogener Freigabeaufzeichnung, Staging, Datei-/FD-
   oder Unit-Anlage, Startanfrage und Preflight. Er bindet Ziel, Boot,
   Lauf-ID und Fristen. Kein Supervisor-Start und kein Fallstart, bevor
   der jeweils nötige unabhängige Rückfall und die Sperre gegen verspätete
   Aufnahme wirksam sind. Start, Preflight und Staging erhalten kein
   eigenes Zeitbudget.
2. **Absolute Fristen.** `W=t0+60 s` ist das Ende der Prüfphase,
   `T=t0+90 s` die Gesamtgrenze. Für Fallbeginn `b` vor Zulassung und
   Spawn gilt `D=min(b+10 s,W)`. A1/A2 einschließlich Fallabschluss
   und Sicherung vor `D`. A3 nur wenn `D+250 ms ≤ W`: Hauptprozess
   Exit 0, vor `D` gebundener lebender Restnachfahre mit offenem Kanal;
   zur Fallfrist Aufnahme sperren und ab `D` nur das A3-Blatt stoppen.
   Die gebundene Stoppquittung muss vor `D+250 ms` und vor `W` vorliegen.
   Das Fenster erlaubt ausschließlich Stoppdispatch, keine weitere
   Testarbeit; Gesamtstopp ersetzt den erwarteten Blatt-Kill nicht.
   A2 verlangt genau einen abgewiesenen Dritt-Task-Versuch mit `EAGAIN`,
   keinen zusätzlich entstandenen Task und exakt ein fallbezogenes
   `pids.events:max`-Delta; Blatt und gleichzeitig volle Vorfahren sind
   separat zu korrelieren. A1 und A2 verlangen reguläre Exits, Wait,
   Reaping, EOF und Blatt-Leerheit.
3. **Stoppzeit und Fristüberschreitung.** `t_stop` ist der früheste
   verbindliche Stoppauslöser: im gültigen A3 der gebundene Dispatch
   des Blatt-Stopps, bei Fehler der früheste maßgebliche Fehlerauslöser,
   bei versäumtem Dispatch die verstrichene Sollfrist. Cleanup endet
   spätestens bei `C=min(t_stop+30 s,T)`. Wiederaufnahme, Quittung und
   Eskalation setzen keine Uhr zurück. Ab `W` ist ausschließlich bereits
   zulässiger Cleanup möglich. Eskalation braucht vor `C` belegte Reserve
   für Exit, Reaping, Probe und Sicherung. Fehlt bei `C` oder jedenfalls
   bei `T` der vollständige Schließungsnachweis, ist der Lauf FAIL,
   unabhängig davon, wann der Ausfall festgestellt wird.
4. **Aufnahme sperren, Stopp auslösen.** Fristablauf ist ein Uhrbefund;
   Sperre und tatsächlicher Stoppdispatch sind eigene Ereignisse.
   Die Sperre muss gegen verzögerte Manager-Jobs, bereits gelesene
   Einmaltokens und laufende Spawn-Versuche wirksam sein. Jeder mit dem
   Stopp konkurrierende Start muss entweder verhindert werden oder vor
   dem gebundenen Stopp nachweislich in dessen Zielbaum erfasst sein;
   keine spätere Aufnahme. Pipe-Schließen, `CancelJob` oder ein einmaliger
   Kill allein belegen das Rennen nicht. Der Supervisor sperrt den
   Arbeitsbaum und stoppt ihn mit gebundenem `cgroup.kill`, auch wenn
   der kombinierte Task blockiert. Sein absoluter `timerfd`-Dispatch
   benutzt keine synchrone Manager-Rundreise, wartende IPC oder Syncs
   bei lebendem Arbeitsbaum. Bei Supervisor-Verlust oder -Blockade
   schützt PID 1 die Gesamthülle; der vorbewaffnete äußere Pfad muss
   auch ohne weitere Nachricht die absolute Rückfall- und Startsperre
   halten. Gruppenstopp und Eskalation sind Anforderungen an die
   Durchsetzung, keine Bestätigung der Beendigung.
5. **Exit, Reaping und EOF getrennt beobachten.** Prozessidentitäten
   mit PID, Startzeit, Zugehörigkeit und gebundenem `pidfd` korrelieren.
   `pidfd`-Exit ist keine Reaping-Aussage und kein fremder Wait-Status.
   Der Worker reapt sein Kind in A1/A2; der kombinierte Task reapt den
   Worker und den adoptierten A3-Nachfahren. Der Supervisor reapt den
   kombinierten Task und im Fehlerfall an ihn fallende Waisen; PID 1
   reapt den Supervisor und gegebenenfalls an ihn fallende Waisen.
   Tatsächliche Adoption, Wait/Reaping und verfügbare Statusbelege müssen
   je Pfad korreliert werden. Gebundene Streams bis EOF beobachten;
   verlorene oder geleakte Schreibenden und fehlende Statusdaten als
   solche ausweisen. EOF ist weder Exit- noch Leerheitsnachweis.
6. **Identität halten und rekursiv leer messen.** Vor Aufnahme Boot-ID,
   Lauf-ID, Unit-/Invocation-ID, cgroup2-Mount/-Identität, Pfad,
   Gerät/Inode und gehaltene Verzeichnis-/Ereignisreferenzen binden.
   Die für den Nachweis relevanten Blätter und den Arbeitsbaum bis zu
   ihren gebundenen Proben, Service und Slice bis **nach** dem gesicherten
   äußeren Nachweis halten; Retention muss Supervisor-Ausfall, Unit-Ende
   und Manager-GC überstehen. Bei verriegelter Aufnahme
   `cgroup.events: populated=0` rekursiv am **selben** Objekt bestätigen,
   mit Identitätsprüfungen vor und nach dem Lesen. Der kombinierte Task
   prüft die Blätter, der Supervisor den Arbeitsbaum nach innerem Ende,
   der Endpunkt außerhalb der Hülle zuletzt die Slice nach Ende und
   belegtem Reaping des Supervisors, korreliert mit dem Service. Die
   Leerheitsprobe erfasst lebende Tasks, keinen Zombie-/Wait-Nachweis.
   Ein Kill, leeres `cgroup.procs`, Managerstatus, verschwundener Pfad
   oder gleichnamiges Ersatzobjekt genügen nicht.
7. **Evidenz sichern, getrennt entscheiden.** `closure.txt` bindet
   Lauf-/Quell-/Kandidatenidentität, Fristen, Stoppauslöser und Dispatch,
   innere und äußere Proben, Exit-/Reaper- und EOF-Befunde, fehlende
   Pflichtdaten sowie Größen und Prüfsummen der vorhandenen Belege.
   Der Endpunkt bestätigt die Sicherung erst nach erfolgreicher Datei-
   und Verzeichnissynchronisation, mit korrelierter BOOTTIME-Zeit und
   verlässlicher Annahme innerhalb der Frist. Eine vor dem Sync erzeugte
   `closure_candidate`-Markierung, ein verlorenes oder verspätetes
   Bestätigungsergebnis genügen nicht. Fehlende Fallbelege bleiben
   fehlend, auch wenn die Prozessdomäne nachweislich geschlossen ist.
   Die Freigabe des gehaltenen Kernelobjekts nach gesichertem Nachweis
   und erneut geprüfter Aufnahmesperre ist keine Wiederfreigabe für
   weitere Läufe; darüber entscheidet der Owner separat.

**Suspend und nicht fristgerecht beendbare Tasks.** `CLOCK_BOOTTIME`
zählt Suspend mit, führt währenddessen aber keinen Nutzercode aus.
Vor `t0` ist entweder eine profilkonform wirksame Suspend-Sperre oder
ein unabhängiger BOOTTIME-Weck-/Stoppweg mit belegter Latenzreserve
erforderlich. `CLOCK_BOOTTIME_ALARM` allein reicht nicht: geeignete
Hardware, `CAP_WAKE_ALARM` und ein den Supervisor-Ausfall überlebender
Dispatch wären zu belegen. Beim Resume zuerst Fristen und Sperre prüfen,
bei Überschreitung Sicherheitsstopp, FAIL/HOLD und kein nachträglicher
A3-Erfolg. Nicht unterbrechbares Kernel-I/O, fehlende CPU-Ausführung,
Kernel-, Manager-, Endpunkt- oder I/O-Ausfall können auch nach `SIGKILL`
rechtzeitiges Ende oder dessen Beleg verhindern. Ab der Frist ist weitere
Gefahrenabwehr separat protokollierte Vorfallbearbeitung. Sie verlängert
weder das Testbudget noch ermöglicht sie einen rückwirkenden PASS.

## 5. Zustandsmodell und Wiederfreigabesperre

Der Lebenszyklus wird getrennt von **Prüfstatus**, **Evidenzstatus** und
**administrativer Wiederfreigabe** geführt. Exit, Reaping, EOF und
Leerheit werden unabhängig geführt; unbekannt zählt nicht als erfüllt.

| Zustand | Eintritt und erlaubter Übergang |
|---|---|
| `PREPARED` | Voraussetzungen und Einmalentscheidung vorgeprüft, keine laufbezogene Initialisierung und keine Startfreigabe. Fehlende Pflichtvoraussetzung: BLOCKED. Mit gebundenem `t0` beginnt `RUNNING`. |
| `RUNNING` | Umfasst Initialisierung, Teilstarts und Prüfphase. Nur vorbewaffnete serielle A1–A3-Zulassungen. Erwarteter A3-Stopp, Fehler oder Frist führen zu `STOP_REQUESTED`; bei fehlendem Rückfall-/Sperrbeleg bleibt kein zulässiger weiterer Start. |
| `STOP_REQUESTED` | Stoppentscheidung und `t_stop` gebunden; Zulassung widerrufen, tatsächliche Verriegelung und Dispatch separat verifizieren. Bei bestätigter Startsperre und disponiertem Stopp nach `CLEANUP_PENDING`; bei unaufklärbarer Sperre, Identität oder fehlender Zuständigkeit nach `HOLD_UNRESOLVED`. |
| `CLEANUP_PENDING` | Ausschließlich Beendigung, Reaping, EOF, Proben und Sicherung; im gültigen A3 zunächst gezielter Blatt-Stopp, sonst gruppenweiter Fehlerstopp. Mit gesichertem physischem Schließungsbeleg nach `CLOSED_VERIFIED`. Bei fehlendem Beleg zur Frist oder bei unauflösbarer Beobachtung nach `HOLD_UNRESOLVED`. |
| `CLOSED_VERIFIED` | Gesicherter, identitätsgebundener physischer Schließungsnachweis liegt vor; die alte Lauf-ID bleibt verbraucht. Keine automatische administrative Wiederfreigabe. Der wissenschaftliche Status kann PASS, FAIL oder bei rechtzeitig geschlossenem Teilstart vor dem ersten Worker BLOCKED sein. |
| `HOLD_UNRESOLVED` | Aufnahme bleibt gesperrt; möglicher Resttask oder mangelhafter Schließungsbeleg ist offener Vorfall. Nur zuständige administrative Gefahrenabwehr und separat gesicherte Aufklärung. Bei später vollständig belegter physischer Schließung nach `CLOSED_VERIFIED` mit Kennzeichnung „verspätet“, soweit verspätet; niemals zurück nach `RUNNING`. |

**Prüfentscheidung.** PASS erfordert exakte A1–A3-Sollbefunde,
lückenlose Profileinhaltung und vollständige, fristgerecht gesicherte
Evidenz. BLOCKED vor Worker-Start bezeichnet eine fehlende
Eintrittsvoraussetzung; es entbindet einen Teilstart nicht von Stopp und
Schließung. Abweichung im begonnenen Test und jede verfehlte verbindliche
Schließungsfrist nach `t0` ergeben einen endgültigen FAIL, auch ohne
Worker-Start. Physische Schließung mit fehlenden wissenschaftlichen
Belegen ergibt FAIL und administrativen HOLD, auch wenn der physische
Zustand bereits `CLOSED_VERIFIED` ist. Eine späte Probe am identisch
gehaltenen Objekt kann den physischen Zustand klären; ein verloren
gegangenes Objekt oder ein Reboot lässt den ursprünglichen
Schließungsnachweis offen. Anderweitig belegte Gefahrenabwehr wird dann
als eigener Vorfallbefund dokumentiert.

**Künftiger Sperrvertrag – derzeit nicht vorhanden bzw. nicht
nachgewiesen.** Nur der gebundene administrative Startpfad darf K3-A auf
dem Ziel zulassen. Er muss ausfallüberdauernd, manipulationsgeschützt
gegenüber sämtlichen Laufrollen und standardmäßig geschlossen sein:

- Nach `t0`, **vor** einer möglicherweise wirksamen Startanfrage, hält
  der Endpunkt exklusiv und dauerhaft nachvollziehbar eine verbrauchte
  Einmalzulassung und den Vorsorgestatus „Lauf offen“ fest. Dieser bindet
  Owner-Entscheidung, Ziel, Boot, Lauf-ID, reservierte Unit, Zeit und die
  jeweils bereits bekannten Domänenidentitäten; spätere Bindungen
  werden vor der jeweiligen Aufnahme ergänzt. Die Entscheidung ist
  gegen parallele oder duplizierte Startanfragen zu serialisieren.
  Ein nicht sicher bestätigter Sperreintrag erlaubt keinen Start.
- Nach Supervisor- oder Endpunktausfall, Neustart oder Verlust der
  Bestätigung gilt ein offener, fehlender, unlesbarer, widersprüchlicher
  oder nicht rekonstruierbarer Vorgang als sperrend. Die Sperre hängt
  weder vom letzten Supervisor-Write noch von RAM, Unit-GC,
  `Restart=no` oder einem Bootwechsel ab. Auch ausstehende Aktivierungen
  sind einzubeziehen. Der Endpunkt muss alle zulässigen K3-A-Startwege
  kontrollieren; das Unterlassen direkter privilegierter Umgehung ist
  eine administrative Vertrauensannahme.
- Kein weiterer Start auf dem betroffenen Ziel, kein automatischer
  Restart, keine Wiederholung, keine Wiederverwendung einer möglicherweise
  aktiven Domäne und keine Überschreibung bisheriger Evidenz. Separate
  administrative Klärung und gesicherte, referenzierte Owner-Entscheidung
  sind Voraussetzung für eine künftige Zulassung mit **neuer** Lauf-ID
  und frischer Domäne. Offene Gefahr sperrt die Wiederfreigabe. Eine
  solche Entscheidung ändert den wissenschaftlichen Befund des alten
  Laufs nicht. Vorfallaufzeichnungen nach Frist werden getrennt geführt.

## 6. Fehlerabschlussmatrix

| Fehler oder Befund | Auslöser, Zuständigkeit und unmittelbare Folge | Abschluss und Status |
|---|---|---|
| Unerwarteter Worker-Abbruch, zusätzlicher Task oder Restnachfahre außerhalb des A3-Solls | Kombinierter Task meldet gebundenen Befund; bei Verlust des Fortschritts greift der Supervisor unabhängig per Frist. Weitere Zulassungen sperren, Arbeitsbaum stoppen. | Exit/Reaping, EOF, Blatt-, Baum- und Hüllenprobe getrennt. FAIL/HOLD; bei fehlender Schließung `HOLD_UNRESOLVED`. |
| Kombinierter Task endet oder blockiert, IPC oder inneres Datei-I/O hängt | Supervisor: Kind-`pidfd`, Protokoll- oder absolute Frist; keine Antwort abwarten. Gebundener Arbeitsbaum-Kill, Waisen-Reaping; PID 1 als Rückfall. | Innere Datenlücken erhalten; äußere Probe nach Supervisor-Ende. FAIL/HOLD. |
| Supervisor endet, blockiert oder Start bleibt hängen | Gebundener `MainPID`-Verlust, Startgrenze oder ausbleibender Watchdog-Fortschritt; PID 1 stoppt die gesamte Hülle. Äußerer Pfad hält Sperre, absolute Rückfallsicherung und Retention ohne Supervisor-Nachricht. | Gruppenstopp allein genügt nicht; Endpunkt muss die Reaper-/Leerheitsbefunde und verbleibende Evidenz sichern. FAIL/HOLD nach Beginn; unbestätigt `HOLD_UNRESOLVED`. |
| Ausstehender Start, fremde Aufnahme, falsche Identität oder Pfad vor Probe entfernt | Start sperren, disjunkte Identitäten nicht vermischen; nur gebundene Domäne stoppen, administrativ aufklären. | Fehlende Voraussetzung vor Start BLOCKED, nach Beginn FAIL/HOLD. Keine Schlussfolgerung aus Ersatzpfad; bei fehlendem Originalnachweis `HOLD_UNRESOLVED`. |
| Pflichtdaten fehlen, Abschlusskanal verloren, `EIO`/`ENOSPC`, Sync hängt oder Bytebudget überschritten | Bei lebendem Arbeitsbaum unabhängigen Stopp auslösen; außen vorhandene Präfixe sichern, ohne Ersatzartefakte oder Wiederholung. | Fehlenden Beleg ausweisen, FAIL/HOLD. Ist auch physische Schließung nicht belastbar gesichert: `HOLD_UNRESOLVED`. |
| Suspend über maßgebliche Frist, unbeendbarer Task, Kernel-/PID-1-/Endpunktausfall, Frist ohne vollständigen Schluss | Sperre bleibt wirksam; Sicherheitsstopp sobald möglich, keine Fortsetzung. Ausfall und spätere Gefahrenabwehr getrennt dokumentieren. | FAIL/HOLD, bei fehlendem physischen Nachweis `HOLD_UNRESOLVED`. Späterer belastbarer Nachweis kann physisch schließen, niemals den FAIL heilen. |

## 7. Zielsystembewertung — ausschließlich lesend

**Festgestellt am 25.12.2026:** Debian 13.7 (`trixie`), Kernel
`6.12.122+deb13-amd64`; PID 1 ist `systemd` in `/init.scope`. Der
Systemmanager meldet `running` und `257.13-1~deb13u1`, entsprechend
der Paketversion. `/usr/lib/systemd/systemd-executor` ist vorhanden.
`/proc/1/exe` war nicht auflösbar: Paketversion und installierte
Dateien belegen die aktiven Prozessbytes nicht. Der cgroup2-Mount ist
`rw` mit `nsdelegate,memory_recursiveprot`; `pids` wird an der Wurzel
und unter `system.slice` angeboten und weitergereicht.
`system.slice` ist eine Domain-cgroup mit `pids.max=max`, lesbarem
`cgroup.events` und root-eigenem `cgroup.kill` (Schreibrecht für
Eigentümer). Die Wurzel und `system.slice` gehören root; der private
Manager-Socket gehört root und hat Modus `0700`. Die Prüfidentität
das unprivilegierte Prüfkonto ohne effektive Capabilities läuft in einem Benutzer-/Terminal-Scope.
Die Mitgliedschaft in der Gruppe `sudo` ist keine gebundene Befugnis und
wurde nicht erprobt. Die lesende Manager-Abfrage zeigte keine geladenen
Units oder Unit-Dateien mit Namen `k3a*`; das beweist nicht die Abwesenheit
anderweitiger Infrastruktur. `/sys/power/state` meldet `freeze mem`,
`core_pattern` ist aktuell `core`; daraus folgen weder Suspend-Sperre
noch Ausschluss von Dumps für einen künftigen Lauf.

**Dokumentierte Mechanismen:** lokal installierte `systemd.service(5)`,
`systemd.kill(5)`, `systemd.exec(5)`, `systemd.resource-control(5)`,
`systemd.unit(5)`, `systemd.timer(5)`, `org.freedesktop.systemd1(5)`,
`cgroups(7)`, `clone(2)`, `getrlimit(2)`, `waitid(2)` und
`timerfd_create(2)`. Benutzeroberfläche, Kerneldatei oder Manpage belegen
keine effektive Wirkung in der noch nicht eingerichteten Zieltopologie.

| Prüffrage | Antwort für das vorhandene Ziel |
|---|---|
| 1. Unabhängiger Rückfallstopp durch PID 1? | **Als Mechanismus ja.** Gebundener `MainPID`, `ExitType=main`, `KillMode=control-group`, `SendSIGKILL=yes`, finaler `SIGKILL`, `Restart=no` und endliche Start-/Lauf-/Stopp-/ggf. Abortgrenzen sind der dokumentierte Pfad. `WatchdogSec=` kann nach Dienststart einen lebenden, blockierten Supervisor erfassen; nur der Supervisor darf eigenen Aufsichtsfortschritt melden. Keine Fristverlängerungen, Hooks oder Fehlerdienste. Relative Startpunkte, Manager-Warteschlange, Watchdog-/Eskalationslatenz und Wirkung im delegierten Baum sind nicht gegen die kürzeste absolute Frist belegt. Eine neue Timer-/Hilfs-Unit ist nicht Teil dieses Profils. |
| 2. Gemeinsame exklusive Domäne mit Retention? | **Statisch plausibel für die Verwaltung, für Retention nicht nachgewiesen.** Transiente Slice/Service, `TasksMax=`, `Delegate=pids`, `DelegateSubgroup=` liefern Bausteine. Eine exklusive Zuständigkeit mit wirksamer Platzierung und Limits ab Geburt ist nicht belegt. Unit-Referenzen (`RefUnit`), `CollectMode`, FD-Store oder offene FDs beweisen nicht, dass die identische cgroup über Deaktivierung und GC bis zur Probe lesbar gehalten wird. |
| 3. Wer belegt äußere Leerheit nach Supervisor-Ende? | **Nur ein gebundener, weiterhin handlungsfähiger vorbestehender Endpunkt außerhalb der Hülle** kann das gehaltene Objekt direkt prüfen und unter Einbezug der Reaper-Befunde den Schluss sichern. PID 1 ist zuständiger Manager und Reaper für den Supervisor; sein Standardpfad ist nicht als vollständiger Abschlussendpunkt belegt. Ein manueller Blick nach dem Lauf belegt keine fristgerechte Schließung. |
| 4. Welche konkreten Befugnisse fehlen? | Für die Prüfidentität weder gewährt noch belegt: Systemmanager-Rechte für transiente Start-/Stopp-/Kill- und Jobkontrolle, exklusiver cgroup-Besitz bzw. eng gebundene Delegation auf dem richtigen Vorfahren (Controller, Limits, Anlegen/Halten, `cgroup.kill`, keine Fremdmigration), Rechte zur UID-/GID-Abgabe und zu UID-übergreifenden `/proc`-/Limit-Readbacks, zur FD-/Namespace-/Offline-Bindung und zur Einsicht in korrelierbare Manager-/Reaper-Befunde. Ebenso fehlen gebundene Befugnisse für Suspend-Sicherung, privaten Evidenzort und alleinige dauerhafte Sperr-/Freigabeverwaltung. Die konkrete Administratoridentität samt autorisiertem Pfad ist offen. |
| 5. Qualifizierung ohne dauerhafte Systemänderung? | **Derzeit kein nachgewiesener Pfad.** Flüchtige Units lösen weder Halte- und Schließungsvertrag noch persistente Sperre. Ohne dauerhafte Konfigurationsänderung ist das nur prüfbar, wenn die nötige Infrastruktur und Rechte bereits vorhanden und konkret bindbar sind. Persistente Sperr- und Evidenzdaten in einem bereits geeigneten administrativen Pfad wären Laufdaten; dessen Existenz oder Eignung wird hier nicht unterstellt. |
| 6. Welche Fälle bleiben prinzipbedingt FAIL/HOLD? | Nicht unterbrechbare Tasks, fehlender Dispatch bei Suspend, Kernel-/PID-1-/Endpunktausfall, Scheduling- oder Speicherstillstand und verlorene Identitäts-/Reaper-/Sync-Belege. Kill oder Timeout garantieren weder erfolgreichen Cleanup noch einen fristgerechten Nachweis. |

Keine dynamischen Proben; insbesondere keine Aktivierung und keine
Erprobung von Start, Delegation, Kill, Wecken, Retention oder Reaping.

## 8. Abschließende Entscheidungsmatrix

`VERIFIED` bezeichnet ausschließlich den jeweils genannten statischen
Befund. `OPEN` bezeichnet einen konkreten ausstehenden Nachweis.
`BLOCKED` bezeichnet eine Pflichtbedingung ohne nachgewiesenen
zulässigen Pfad oder mit einer solchen Abhängigkeit.
`NOT APPLICABLE` bezeichnet einen Gegenstand außerhalb des K3-A-Profils.

| Voraussetzung | Status | Nachweis oder fehlende Zielvoraussetzung |
|---|---|---|
| Baselines, Quellen, Original/Rebuild, historische A1–A3-Bindung | VERIFIED | Quellen- und Artefaktabgleich in § 1. |
| Aktiver Systemmanager, cgroup v2, `pids` und Kernel-Schnittstellen | VERIFIED | Lesender Hostbefund zu vorhandenen Objekten, nicht zur künftigen Hülle. |
| Dokumentierter PID-1-Rückfall und statische Vier-Slot-/AS-Rechnung | VERIFIED | Mechanismus bzw. statische Konsistenz; keine Ablaufgarantie. |
| Aktive Manager-/Executor-Bindung und konkrete Admin-/Delegationsrechte | OPEN | Autorisierter Startpfad, Prozessbytes, effektive Vorfahrengrenzen, abgeschottete Rechte-, Mount-, FD- und Netzsicht. |
| Task- und AS-Grenzen ab Geburt, auch bei Teilstart | OPEN | Tatsächlicher Clone-/Exec-Pfad, Platzierung und geerbte Mappings ohne Nebenprozesse. |
| Unabhängiger Arbeitsbaumstopp, Reaping/EOF, A1–A3 | OPEN | Laufnachweise für inneren Ausfall, Waisen, Blattretention und A2-Zurechnung bei voller Hülle fehlen. |
| `t0`, ausfallsichere Einmalzulassung und absolute Rückfallgrenzen | BLOCKED | Kein gebundener administrativer Pfad über Startwarteschlange, Supervisor-Ausfall und Eskalation; Wirkung von PID 1 im Zielbaum unbelegt. |
| Suspend-Regel bzw. unabhängiger Weck-/Stoppweg | BLOCKED | Kein gebundener Nachweis für Wirksamkeit und Zeitreserve ohne Hilfs-Task. |
| Retention von Service und Slice nach Supervisor-/Unit-Ende | BLOCKED | Kein verbindlicher Haltepfad über Deaktivierung und GC. |
| Äußerer identitätsgebundener Leerheits-/Reaper-Beleg und fristgerechte Sicherung | BLOCKED | Kein gebundener äußerer Zeuge und Schreiber mit autorisiertem Zugriff und gesicherter Bestätigung. |
| Statische Evidenzrechnung | VERIFIED | Sieben begrenzte Slots plus gemeinsame Reserve; keine Aussage über erzwingbare Bytegrenzen. |
| Durchgesetztes Gesamtevidenzbudget | BLOCKED | Zusatzbytes von Manager, Teilstart, Sperr- und Fehlerpfaden sowie konkrete Telemetrieabgrenzung offen. |
| Ausfallüberdauernde Wiederfreigabesperre | BLOCKED | Kein gebundener exklusiver Zulassungspfad mit dauerhaft rekonstruierbarem Fail-closed-Zustand. |
| Separate Owner-Autorisierung und einmalige Zielqualifikation | BLOCKED | Keine Freigabe durch diese statische Spezifikation. |
| F03-D-Quota/-Lauf, R02-Sitzungsabnahme und Pilot | NOT APPLICABLE | Eigenständige Profile und Entscheidungen. |

**Abschließende Empfehlung: HOLD – TARGET PRECONDITIONS.** Die
festgestellten Lücken betreffen konkret bindbare Ziel- und
Administrationsvoraussetzungen. Die statische Prüfung hat keine
grundsätzliche Unvereinbarkeit des Vier-Task-Profils mit diesem Host
nachgewiesen; sie liefert auch keinen zulässigen vollständigen Pfad
mit den vorhandenen Standardmechanismen. Bis neue konkrete Evidenz
zu diesen Pflichtbedingungen vorliegt, keine weitere Architekturiteration.

## 9. Owner-Entscheidungsvorlage

| Entscheidungspunkt | Einzutragende Entscheidung bzw. Nachweisreferenz |
|---|---|
| Disposition | ☐ HOLD beibehalten. ☐ Einen konkret benannten **vorbestehenden** Endpunkt und dessen vorhandene Befugnisse zur lesenden Prüfung vorlegen. |
| Verantwortliche und Zielbindung | Owner, verantwortlicher Administrator, administrativer Endpunkt, Notebook/Boot, Kernel, aktive PID-1-/Executor-Bindung, autorisierter exklusiver Manager-/Delegationspfad. |
| Pflichtbelege für Neubewertung | Durchsetzung ab Geburt ohne Zusatz-Task oder weitere Unit; vorbewaffneter BOOTTIME-Start- und Rückfallpfad einschließlich Suspend; identische Retention über Supervisor-Ende/GC; äußerer Reaper-/Leerheitsbefund und fristgerechte Evidenzsicherung; dauerhaft rekonstruierbare Einmal-/Wiederfreigabesperre. Zu jedem Punkt vorhandenen Mechanismus, Befugnis und Beleg benennen. |
| Unveränderte Grenzen | Vier Tasks, 128/512 MiB AS, 60/90/10/30 s, 2 MiB, null automatische Wiederholungen. Privaten Evidenzort und Abgrenzung der Zusatzbytes/Host-Telemetrie bestätigen. |
| Spätere Freigaben | Erst nach Auflösung der statischen Pflichtblocker kann eine begrenzte Implementierung separat entschieden werden. Provisionierung, Aktivierung und dynamische Nachweise einschließlich eines einmaligen K3-A-Laufs bedürfen eigener Genehmigungen. Falls kein Endpunkt bindbar ist, bleibt HOLD; ein anderes Ziel oder geänderte Infrastruktur bzw. ein geändertes Profil bedarf eines eigenen Owner-Entscheids. |

**Owner / Administrator / Datum / Entscheidung / Nachweisreferenzen:** offen.

## 10. Integritäts- und Bearbeitungsabschluss

Der Abschlussabgleich bestätigt SBC-01 als Vorfahr, `HEAD`, Index und
getrackten Arbeitsbaum auf SBC-02 sowie die beiden Inventare und die
historischen Plan-, Kandidaten- und Originalbindungen. Gegenüber dem
Ausgangsbestand ist ausschließlich dieses Markdown-Dokument hinzugekommen;
der separate Diff gegen `/dev/null` ist rein additiv.

Nur lesende lokale Verifikation und Dokumentation: keine Implementierung,
kein Build oder Testlauf, keine Baseline- oder Systemänderung, keine
Unit-/cgroup-Aktivierung, kein Netzwerk, kein Qualifikationslauf,
kein Learner-Start oder Exploration, kein Commit, Push, Merge oder Pilot.
