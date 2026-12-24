# ECA-01 / EXP-01 – F05-R02 – Analyse des inneren Learner-Starts v0.1.0

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

**Disposition: HOLD.** Beim ersten Versuch wurde der innere Launcher als beendet beobachtet, bevor der Controller einen lebenden Learner als PID-Namespace-Init identifiziert hatte. Ob der Learner nie gestartet wurde oder vor der Identifikation endete, ist aus den erhaltenen Belegen nicht entscheidbar. Der Code erklärt, warum die für diese Unterscheidung nötige Ausgabe fehlt: Er beobachtet zuerst den Prozessbaum und schließt bei einem Fehler anschließend die inneren Pipes, ohne sie zu lesen.

Grundlage sind die unveränderten R02-Quellen und die im
[Übergabebericht](ECA-01-EXP-G02-F05-R02-Debian-Development-Handover-v0.1.0-SBC-02-Redacted-v0.1.0.md)
verzeichneten Teilbelege vom 24.12.2026. Keine Quellen, Einstellungen oder
Evidenz wurden geändert; kein Launcher, keine Probe und keine
Acht-Schritt-Sitzung wurden erneut gestartet.

## 1. Gesicherte Befunde

1. **Die äußere Grenze war erreicht.** `fault/stdout.log` und
   `session/stdout.log` enthalten jeweils `PASS outer-boundaries-ready`.
   Der separate Timeout-Fall dokumentiert zwei beobachtete Exits,
   leeres stderr und keine Journaldatei. Dass die Sitzung anschließend
   das Manifest und `attempt-01.json` anlegte, belegt, dass ihr
   äußerer Host-Handshake abgeschlossen war. Der Timeout-Fall prüft
   den äußeren Init und einen wartenden Nachfahren; er führt weder
   die innere Namespace-Kette noch deren Beobachter aus.
2. **Der innere Launcher wurde von `Popen` übernommen.** In
   [`controller.py`, `inner`](reference_models/history/exp01_g02_f05_r02/r04/before/research/reference_models/exp01_g02_f05_r02/controller.py#L125)
   folgt `obs.capture(proc)` erst nach Rückkehr von `Popen`.
   `session/stderr.log` enthält genau
   `F05-R02 HOLD: launcher exited before leaf observation`. Die Meldung
   stammt aus [`ObservedTree.capture`](reference_models/exp01_g02_f04/controller.py#L64),
   wenn `proc.poll()` einen beendeten Launcher meldet und kein
   akzeptierter Leaf vorliegt. Sie unterscheidet weder Exitcode und
   Signal noch `unshare`-, Bubblewrap- und Python-Phase. Sie ist
   auch nicht die Meldung für ein bloß abgelaufenes Beobachtungsfenster
   (`isolated leaf not observed`).
3. **Keine Learner-Anfrage, kein W0-Aufruf und kein Erfahrungscommit.**
   `f.exchange` wird erst nach erfolgreicher Beobachtung aufgerufen und
   sendet erst nach vollständiger R01-Kernelevidenz und `READY`.
   [`Session.step`](reference_models/exp01_g02_f05_r02/adapter.py#L88)
   verlangt den erfolgreichen Vorschlagsaustausch vor F02-Prepare
   und W0-Aufruf. Die erhaltene SQLite-Datei wurde unveränderlich
   und nur lesend (`mode=ro&immutable=1`, `query_only`) geprüft:
   `metadata=1`, `pending=0`, `experience=0`. Der Receipt-Ordner ist
   leer, kein Checkpoint ist vorhanden, und `attempt-01.json` bindet
   den aus dem F02-Manifest berechneten Genesis-Head. SHA-256 der DB
   und Journal-Dateiliste blieben vor und nach dem Lesen gleich.
4. **Das innere stderr ist nicht das erhaltene Sitzungs-stderr.**
   Der innere Launcher erhält eigene stdout-/stderr-Pipes.
   [`f.exchange`](reference_models/exp01_g02_f02/controller.py#L48)
   würde sie erst nach `capture` lesen; im Fehlerpfad schließt
   [`f.cleanup`](reference_models/exp01_g02_f02/controller.py#L109)
   sie ungelesen. Auch der Wert von `poll()` wird nicht aufbewahrt.
   Fehlende innere Marker, ein fehlender Exitcode oder fehlende
   Fehlermeldungen in den Teilbelegen beweisen daher nicht, dass
   der Launcher oder Learner nichts ausgegeben hat.

## 2. Differentialdiagnose

| Möglichkeit | Vom Befund gestützt oder eingegrenzt | Was offen bleibt |
|---|---|---|
| **Startfehler** | `Popen` meldete keinen Fehler beim Start seines direkten Programms. Die danach ausgeführte Kette ist `unshare` → Bubblewrap → isolierter Interpreter und Probe. Ein Fehler innerhalb dieser Kette ist mit einem beendeten Launcher vereinbar. | Ob verschachtelte Namespace-Erzeugung, UID/GID-Mapping, Mounts, Interpreter-Exec oder der dynamische Loader scheiterte. Es gibt keinen erhaltenen inneren Rückgabestatus oder Fehlertext. |
| **Vorzeitige Beendigung** | Die Beendigung des **Launchers** vor erfolgreicher Beobachtung ist belegt. Ein bereits gestarteter Python-Prozess könnte vor `READY` an Entrypoint, Import, Quellbindung oder Probe scheitern, oder durch ein Signal enden. | Die Existenz und Lebensdauer des Python-Prozesses. Ein regulärer Worker wartet nach `READY` auf stdin; eine normale abgeschlossene Verarbeitung ohne die nie gesendete Anfrage erklärt den Befund nicht. |
| **Eingeschränkte procfs-Sichtbarkeit** | Die äußere Probe sah eine private, schreibbare procfs und sich selbst. Der innere Beobachter ist auf die Sicht dieser **äußeren** procfs angewiesen: `tree()` überspringt verschwundene oder unlesbare `status`-Einträge. Eine ausgelassene Kante im PPid-Baum kann einen Nachfahren aus der Kandidatenmenge entfernen. | Sichtbarkeit und Zugriff auf `status`, `cmdline` sowie `NSpid` dieses konkreten inneren Prozesses. Ein direkt propagierter `PermissionError` aus `cmdline` hätte eine andere Meldung erzeugt. Sichtbarkeit allein erklärt nicht, warum `poll()` den Launcher als beendet meldete. |
| **PID-Namespace-Zuordnung** | Die gefundene Kommandozeile muss mit `/runtime/bin/python3.12` beginnen und `/probe.py` enthalten. Erst bei einem lebenden pidfd-Kandidaten prüft der Beobachter, ob der letzte `NSpid`-Wert `1` ist. Eine ausdrücklich erkannte abweichende PID hätte `leaf not PID namespace init` ergeben; diese Meldung fehlt. | Ob überhaupt ein passender, lebender Kandidat bis zur `NSpid`-Prüfung gelangte. Die erfolgreiche äußere Zuordnung beweist keine innere Zuordnung. |
| **Race bei der Beobachtung** | PPid-Snapshot, `pidfd_open`, `cmdline`-/`status`-Lesen und `poll()` sind getrennte Schritte mit einem 10-ms-Pollintervall. Ein kurzer Prozess kann zwischen diesen Schritten verschwinden oder beim pidfd-Test bereits tot sein. | Ob ein kurzlebiger Leaf tatsächlich übersehen wurde und warum er bzw. sein Launcher endete. Ein reines Verpassen eines dauerhaft lebenden, wartenden Launchers würde eher zur anderen Deadline-Meldung führen. |
| **Laufzeit-/Isolationsvoraussetzungen** | Host-Preflight, Staging, äußere Boundary-Prüfung und Handshake wurden erreicht. Die gespeicherte Runtime-Inventarbindung stimmt mit der gemeldeten R01-Bindung überein. Das prüft nicht die tatsächliche Lauffähigkeit innerhalb der neuen verschachtelten Umgebung. | Innere Namespace-/Mount-, Capability-, seccomp-, FD-, Limit-, Interpreter- und Import-Prüfungen sind ohne innere Marker unbestätigt. Der bei einer älteren Variante berichtete `uid_map`-Fehler ist hier nicht belegt; das äußere procfs war nachweislich schreibbar, was ein tatsächliches Mapping noch nicht beweist. |

Der stärkste Befund ist damit **Launcher-Exit vor Leaf-Zuordnung**.
Ein früher Start- oder Probeabbruch und eine Beobachtungsrace können
gemeinsam auftreten. Die vorhandenen Daten rechtfertigen weder eine
Festlegung auf eine dieser Ursachen noch einen Eingriff in die
Isolationsgrenzen.

## 3. Minimaler Korrekturvorschlag – prospektiv

Zuerst nur den **Diagnosepfad an der inneren Launch-/Capture-Grenze**
ergänzen. Bei Start-, Beobachtungs- oder Readiness-Fehler sofort HOLD
festhalten. Vor dem Schließen der Pipes den bereits beobachteten
Rückgabestatus (Exitcode, Signal oder noch laufend) sichern und
verfügbare innere stdout-/stderr-Daten begrenzt und nicht blockierend
erfassen. Die primäre Fehlerursache darf durch einen Cleanup-Fehler
nicht verloren gehen. Eine vom Cleanup erzwungene Beendigung separat
kennzeichnen; sie ist kein Startbefund. Die gekappte Ausgabe mit
Kappungskennzeichen bleibt privat außerhalb von Git und zählt gegen
das vorhandene Evidenzbudget.

Falls die Ausgabe allein nicht trennt, am Beobachter **nur
Klassifikationen** aus den ohnehin benötigten Prüfungen erfassen:
Verschwinden (`ENOENT`/`ESRCH`), fehlender Zugriff, abweichende
Kommandozeile, fehlendes oder abweichendes `NSpid`, beendeter pidfd
oder Beobachtungsdeadline. Wo keine Identität belegt ist, bleibt der
Status „unbekannt“. Keine zusätzliche Prozess- oder Dateisystemsicht
gewähren. Eine funktionale Starter- oder Beobachterkorrektur erst aus
einem belegten Befund ableiten. Unverändert bleiben der pidfd-/PID-1-
Nachweis, alle Kernelmarker und `READY` vor jedem Request, Timeouts,
seccomp, Mounts, Namespace-Regeln, Ressourcenlimits und Cleanup.
Keine Wiederholung aus HOLD.

## 4. Prospektive Akzeptanzkriterien

Diese Kriterien sind nicht ausgeführt. Eine spätere isolierte
Startdiagnostik erfordert gesonderte Freigabe und kommt ohne W0,
Journal-Prepare, Modellupdate oder Acht-Schritt-Sitzung aus.

| Fall | Akzeptanzkriterium |
|---|---|
| Startfehler oder früher Child-Exit | Fehler vor `Popen`-Rückkehr, nach Launcher-Start und nach Interpreterstart sind über die verfügbaren Phasenbelege unterscheidbar. Exit-/Signalstatus und begrenzte ursprüngliche Fehlermeldung bleiben erhalten; fehlende Ausgabe wird als fehlend bezeichnet. |
| Procfs-Zugriffsfehler, falsche Zuordnung oder kurzer Prozess | Die Befunde unterscheiden, soweit beobachtbar, unlesbaren und verschwundenen Kandidaten, fehlende/abweichende `NSpid`-Bindung und einen bereits beendeten pidfd. Keiner gilt als Leaf-Nachweis. Nicht unterscheidbare Fälle bleiben HOLD. |
| Viel Ausgabe, offene Pipes oder hängender Child | Erfassung bleibt nicht blockierend, größen- und zeitbegrenzt; Kappung und Cleanup sind separat erkennbar. Der Launcher wird beendet und sein Exitstatus abgeholt; beobachtete Prozess-Exits und fehlende Nachweise werden getrennt dokumentiert. |
| Startdiagnostik mit lebendem Learner | Eindeutig gebundener pidfd für den richtigen Namespace-Init und alle bisherigen R01-Kernelmarker plus `READY`; ein Diagnosepfad sendet trotzdem keinen Learner-Request. Die Sicherheitsbedingungen für einen späteren separat genehmigten Test bleiben unverändert. |
| Evidenz und Freigabe | Fehlerspuren bleiben privat erhalten. Kein Fehlerfall erzeugt Erfahrungscommit, Checkpoint oder Supervisor-Akzeptanz. Bestehende Quellen und die qualifizierte Baseline bleiben im Rahmen dieses Auftrags unverändert. |

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 `HOLD-NOT-AUTHORIZED`.**
Keine Netzwerkverbindung oder Pilotfreigabe. SBC-01 bleibt ein separater
Arbeitsauftrag.
