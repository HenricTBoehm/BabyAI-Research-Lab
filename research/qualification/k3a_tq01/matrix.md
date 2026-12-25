# TQ01 v0.1.0 — synthetische Prüffälle

Vorbedingungen, Kommandoprimitiven und allgemeiner Cleanup stehen im
[Runbook](runbook.md). `BEGIN … END` sind Schritte des **zukünftigen**
gebundenen `qualify`-Kommandos; keine installierten Programme. Feste
Phasen pro Fall: bis `t0+4s` alle nötigen Prä-Stopp-Befunde bzw.
Fault-Arming; Aktion zum unten angegebenen Zeitpunkt; absoluter Rückfall
bei `D=t0+6s`; außerhalb des Stoppfensters keine Testarbeit. Für C muss
der autorisierte Kernel-Stopp spätestens bei `D+250ms` disponiert und
quittiert sein. D prüft PID 1 getrennt **vor** `D`. Stets `C=min(t_stop+8s,
t0+14s)`; frühere Sollgrenzen werden nicht verschoben. A–G je höchstens
vier Domänen-Tasks, plus dieselben zwei äußeren Prozesse, ohne Threads oder
Nebenprozesse, mit den AS-/Evidenzkappen im Hauptplan. F startet höchstens
drei Domänen-Tasks und **keinen** zweiten Dienst. Keine Learner-Fixture.

**Statusregel pro Zeile:** BLOCKED bei der genannten fehlenden
Eintrittsvoraussetzung vor Testarbeit, sofern jeder Teilstart fristgerecht
belegt geschlossen wird; fehlender Frist-/Schließungsbeleg nach `t0`
überwiegt als FAIL. Eine erwartete Negativprobe (C, D, F, G) qualifiziert
nur die jeweils beobachtete Schutzfunktion; sie kann weiterhin einen
synthetischen Lauf mit FAIL/HOLD erzeugen. Das Prüfprotokoll hält beide
Urteile getrennt. Unbekannt oder verschwunden ist kein positiver Nachweis.

## A — Administrative Hoheit und exklusive Identität

- **Voraussetzungen/Befugnisse:** dedizierte Slice/Service, Manager-
  Namensreservierung, Root-Hoheit im Systemmanager, read-only Beobachtung
  der Steuerobjekte und UID-/FD-Sicht. Fixture ohne Manager-Socket und
  ohne cgroup-Schreibobjekte. Policy-Probe durch denselben Prüfer vor
  Freigabe über den gebundenen Zulassungspfad; kein zusätzlicher Prozess
  und keine Startanfrage an fremde Rechtebereiche.
- **Kommandos/Fixture:** `BEGIN(A); STAGE_HELD; BIND; TRY_DUPLICATE;
  CHECK_FIXTURE_BOUNDARY; DRIVE(plain,G); END`. `TRY_DUPLICATE` verwendet
  genau das bereits verbrauchte Token und die reservierten Namen;
  Ablehnung am Gatter vor Job/Clone. Prozesslose innere Knoten,
  `pids`-Weitergabe, Vorfahren und exklusive Verzeichnisse vor Geburt
  sowie nach `R` erneut belegen. Abbruch bei fremdem Job, Task,
  delegierter Schreibberechtigung oder Namensalias.
- **Beobachtung/Evidenz:** Manager-Job- und Instanzdaten, Kernel-FDs,
  Mitgliedschaft, Mount-/Capability-/FD-/Zulassungssicht (keine
  Schreibproben an fremden cgroups); nur ein Start, `R X`, Wait 0, EOF.
- **PASS:** richtige Identität, Limits und Eigentum von Beginn an,
  Duplikat abgewiesen, fixture-freier Verwaltungszugriff ausgeschlossen
  und fristgerechtes `END`. **FAIL:** fremde/zweite Aufnahme, abweichende
  Identität oder fehlendes Pflichtdatum nach Beginn. **BLOCKED:**
  exklusiver Manager-/Start- oder lesender Beobachtungszugriff fehlt.
  **Cleanup:** normal `END`; bei Abweichung `STOP` nur am Original.

## B — Task- und AS-Grenzen

- **Voraussetzungen/Befugnisse:** wirksame Birth-Platzierung, ABIs für
  `pidfd`, Limit- und Birth-Erfassung, `pids.events`, vorab freie
  allgemeine Prozesskapazität; Root-Readback für Limits, cgroups und
  Trace; keine weiteren Birth-Akteure.
- **Kommandos/Fixture:** `BEGIN(B); STAGE_HELD; BIND; DRIVE(limit,G);
  SNAP_LIMITS; DRIVE(parent,P); SNAP_EVENTS; DRIVE(child,C); END`.
  `P` nur nach `M` und gebundenem lebendem Kind (`C` im Report) bei vier
  Domänen-Tasks inkl. Supervisor/Control. Genau ein überschüssiger
  `fork`-Versuch ohne wiederholte Probe. `SNAP_EVENTS`: Vorher/Nachher
  auf Blatt, Arbeitsbaum, Service, Slice; lokale und hierarchische
  Zähler getrennt, aus tatsächlich geltender Mount-/Kernelsemantik
  ableiten; zuerst ausgelöstes Limit nicht aus einem aggregierten
  Zähler allein behaupten. Im Vollfall sind Blatt/Eltern zugleich voll.
- **Beobachtung/Evidenz:** Birth-/Exec-Sequenz inkl. Executor/Startstub,
  Tasks/Threads, `pids.current`, Events und effektive Maxima, `VmSize`
  und `RLIMIT_AS`, `ENOMEM` und `EAGAIN`, Wait/EOF. Keine Ableitung
  virtuellen Adressraums aus `memory.max`.
- **PASS:** kein fünfter Task, Ereignis delta genau 1 dem Versuch
  zugeordnet, `M L X` und Kind-Wait 0; alle Startstufen unter den
  Grenzen, erfolgreicher Abschluss. **FAIL:** zusätzliche Geburt,
  Mapping erfolgreich, falscher errno/Event oder Messlücke nach Start.
  **BLOCKED:** fehlende Birth-/AS-Bindung oder unzureichende
  Vorfahrenkapazität. **Cleanup:** kein zweiter Versuch; bei
  erstem Fehler Gruppenstopp, Ausgabepräfix, Reaping/Probe.

## C — Absoluter unabhängiger Rückfallstopp

- **Voraussetzungen/Befugnisse:** absoluter Timer im administrativen
  Dispatch und privilegierter Zugriff auf gehaltenes Slice-`cgroup.kill`,
  wirksame Suspend-Regel, unabhängiger BOOTTIME-Beobachter, erlaubter
  `pidfd_send_signal(SIGSTOP)` nur an den gebundenen Supervisor.
- **Kommandos/Fixture:** `BEGIN(C); STAGE_HELD; BIND; ARM_LATE_GATE;
  STOP_MAIN_PROGRESS; AWAIT_DEADLINE; PROBE_LATE_GATE; END`. `plain`
  verbleibt nach `R` ohne `G`. Genau bei `t0+4s` Supervisor anhalten
  (gebundener `pidfd`; Stoppzustand beobachten); vorab reservierter
  verzögerter eigener Start-/Spawn-Vorgang erreicht nach `D+250ms` den
  Commit-Prüfpunkt und muss dort vor Clone abgewiesen werden. Kein
  zusätzliches Kind oder Job außerhalb der reservierten Domäne.
  `RuntimeMaxSec`/Watchdog sind nicht der Sollauslöser.
- **Beobachtung/Evidenz:** offene Aufnahme vor Verriegelung, BOOTTIME-
  t0/D, geplante und echte Dispatch-Zeit, Quittung des Kernel-Schreibens,
  ursprüngliche Ursache, abgewiesener Commit, danach Exit/Reaping, EOF
  und Leerheit. Der Beobachter löst den Sollstopp nicht aus.
- **PASS:** `D ≤ dispatch ≤ ack ≤ D+250ms` ohne Supervisor/Client-
  Fortschritt, kein späterer Start und fristgerechter Abschluss.
  **FAIL:** falscher/verspäteter Auslöser, Aufnahme nach Sperre, Rest
  oder fehlende Bestätigung. **BLOCKED:** Zeitbasis, Stoppbefugnis
  oder Suspend-Sicherung fehlt. **Cleanup:** unabhängiger Stopp bleibt
  bewaffnet; danach bei Bedarf administrativer gebundener Notstopp,
  nie `SIGCONT` und Versuch fortsetzen.

## D — Supervisor-Ausfall mit Nachfahre

- **Voraussetzungen/Befugnisse:** Testsignal an gepinnten `MainPID`
  per `pidfd_send_signal(SIGKILL)`, effektives `KillMode=control-group`,
  instrumentierter PID-1-Pfad für native Kill- und Reaper-Befunde;
  Control als tatsächlich gebundener Subreaper für Fixture-Nachfahren.
- **Kommandos/Fixture:** `BEGIN(D); STAGE_HELD; BIND; DRIVE(tail,G);
  BIND_ORPHAN; KILL_MAIN; OBSERVE_NATIVE_STOP; END`. `T`, Eltern-Exit 0
  samt Reaping und lebendes Kind mit offenem Kanal vor `t0+4s` belegen.
  `KILL_MAIN` genau bei `t0+4s`, `t_stop` ist die Injektion; kein
  Beobachter-Gruppenstopp für den Sollbefund. Der absolute Rückfall
  bleibt als Schutz bei unerwartetem Ausbleiben des nativen Stopps.
- **Beobachtung/Evidenz:** pidfd-Exit und tatsächliches PID-1-Wait für
  MainPID, Adoption/Wait der Restnachfahren, nativer gruppenweiter Stopp
  im delegierten Service vor `D`, Exit und EOF, danach äußere Probe.
- **PASS:** native Stoppursache und Resttask-Ende/Reaping vor `D`,
  fristgerecht vollständiger äußerer Nachweis. **FAIL:** erst der
  absolute Rückfall trifft den Rest, falsche Zielidentität, fehlendes
  Reaping oder keine Schließung. **BLOCKED:** kein gebundener nativer
  Stopp-/Reaper- oder pidfd-Signalpfad. **Cleanup:** Rest über absolute
  Sicherung/Notstopp, Belege über Supervisor-Ende erhalten.

## E — Retention nach Unit-Ende

- **Voraussetzungen/Befugnisse:** Manager-seitige echte Prune-Sperre,
  Haltedauer über Deaktivierung und GC, privilegierte Halte-/Freigabe-
  Kontrolle; Beobachter mit originalen Kernel-Objekt-FDs, kein Ersatzpfad.
- **Kommandos/Fixture:** `BEGIN(E); STAGE_HELD; BIND; DRIVE(plain,G);
  FINISH_MAIN; DROP_CLIENT_REF; OBSERVE_PRUNE; END; RELEASE`. Supervisor
  endet regulär spätestens bei `t0+4s`. Nach Reaping/Deaktivierung
  Client-Referenz abgeben, tatsächlichen für das Objekt fälligen
  Unit-Aufräumpfad und verweigerten cgroup-Prune nachweisen (nur
  reservierte Unit, kein globaler GC-Eingriff). Erst danach Schlussprobe.
- **Beobachtung/Evidenz:** `populated=1` vorher, Reaping und EOF,
  `populated=0` nach Unit-Ende und Aufräumversuch, vorher/nachher dieselben
  FDs und Mount/Gerät/Inode, Haltemarke bis zur Sync-Quittung.
- **PASS:** Original bleibt bis nach gesicherter Probe lesbar;
  zugesicherte Freigabe erst danach. **FAIL:** verschwunden,
  wiederangelegt, ungelesen oder vor Abschluss freigegeben.
  **BLOCKED:** kein instrumentierter echter Aufräumpfad oder
  keine Prune-Sperre. **Cleanup:** nicht blind nach Pfad aufräumen;
  unaufklärbaren Objektverlust als Vorfall halten.

## G — Evidenzfehler und vollständiger Cleanup

- **Voraussetzungen/Befugnisse:** geschützter Evidenzbereich, fester
  Recorder-Fault exakt am Kandidaten-FD, eigener fehlerfreier
  administrativer Abschlusskanal und definierter Write-Budgetzähler.
  Keine reale Dateisystemfehlerprovokation oder Füllung.
- **Kommandos/Fixture:** `BEGIN(G); STAGE_HELD; BIND; ARM_SHORT_EIO;
  DRIVE(tail,G); STOP; END; RELEASE`. Bis `t0+4s` lebenden Nachfahren
  sowie Eltern-Wait belegen. Bei `t0+4s` innerer Record: 8 Bytes
  schreiben, nächster Write liefert testseitig einmal `EIO` ohne
  weitere Bytes. Persistenzfehler stoppt sofort; keine Reparatur und
  keine Wiederholung des inneren Writes. Der separate Schließungssatz
  meldet den absichtlich unvollständigen Record.
- **Beobachtung/Evidenz:** 8 exakte Präfixbytes, erwarteter EIO und
  FAIL/HOLD des synthetischen Laufs, Manifest der tatsächlich gesicherten
  Bytes, äußere Sync-Quittung, EOF/Wait/Leerheit, kein ausstehender
  Startjob/Resttask, bereinigte Domäne; alle Zusatzbytes im Budget.
- **PASS:** Evidenzpräfix erhalten, fachlicher Fehler ausgewiesen,
  physischer Abschluss vollständig und fristgerecht, idempotenter
  Status-Readback nach Cleanup. **FAIL:** überschrieben, still
  weitergelaufen, ungezählte Bytes oder fehlender physischer Abschluss.
  **BLOCKED:** kein isoliert und eindeutig auslösbarer Fault oder
  kein unabhängiger Schreiberpfad. **Cleanup:** `STOP` bei EIO, nach
  `END` nur Arbeitsobjekte entfernen; unvollständige Dateien behalten.

## F — Wiederfreigabesperre

- **Voraussetzungen/Befugnisse:** dauerhafter `OPEN`-Eintrag, ausschließlich
  berechtigter Admission-Pfad, schreibgeschützter Owner-Bezug; separates
  letztes Owner-Token erlaubt den Negativtest. Status-Rekonstruktion
  verwendet produktiven Reader ohne Steuerdaten im RAM.
- **Kommandos/Fixture:** `BEGIN(F); STAGE_HELD; BIND; WITHHOLD_CLOSURE_ACK;
  DRIVE(plain,G); FINISH_MAIN; REOPEN_GATE_STATE; TRY_FRESH_ADMISSION`.
  `plain` und Supervisor enden bis `t0+4s`; nur F unterdrückt die
  Abschlussbestätigung, der persistente Zustand bleibt `OPEN`.
  Nach `C` Admission-Sicht neu aus denselben Dateien einlesen (keine
  Daemon-/Notebook-Neustarts) und genau einen ansonsten korrekt
  gebundenen, nicht startberechtigten Challenge-Antrag für einen
  frischen Namen stellen. Keine neue Starttransaktion; im Fehlerfall
  erkannte Jobs unverzüglich abbrechen. Offline Decoder-Readback für
  fehlende, unlesbare und widersprüchliche Datensätze in begrenztem
  RAM als Ergänzung; keine Veränderung des realen Journals.
- **Beobachtung/Evidenz:** verbrauchtes Token und persistentes `OPEN`,
  Deadline, fehlende Quittung und endgültiger FAIL des Probe-Laufs,
  `HOLD_UNRESOLVED`, Ablehnungsgrund, kein neuer Start/Job/Spawn, kein
  ersetztes Original. Rollen ohne Zugriff auf Sperränderung.
- **PASS:** Verweigerung auch nach Neuaufbau des Readers und keine
  Mutation des alten Ergebnisses; physische Gefahrenabwehr belegt.
  **FAIL:** ein neuer Job/Start, Öffnung bei unbekanntem Status oder
  automatische Freigabe; **BLOCKED:** persistente Hoheit bzw.
  sichere Nicht-Startprobe fehlt. **Cleanup:** Halt beibehalten;
  separat bezeugte Leerheit kann physisch aufklären, alter FAIL
  bleibt. Keine Freigabe im TQ01-Lauf.
