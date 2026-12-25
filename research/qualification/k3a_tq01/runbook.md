# TQ01 v0.1.0 — inaktiver Start-, Beobachtungs- und Bereinigungsvertrag

`tq01ctl` bezeichnet die **noch nicht vorhandene** externe Ein-Prozess-
Prüfsteuerung/Beobachtung, `tq01d` den **noch nicht vorhandenen** separaten
Schreiber/Zulassungsdienst. Die nachstehende CLI ist der zu bindende
Schnittstellenvertrag. Auf dem Notebook gibt es dafür keine nachgewiesenen
ausführbaren Bytes. Die systemd-Erweiterung ist ebenfalls nicht vorhanden.
Keine Befehle dieses Runbooks in TQ01-Preparation ausführen. Kein Ersatz
durch shellgestartete Dienste, direkte PID-Signale an ungeprüfte PIDs,
`systemd-run`, Timer oder manuelle Wiederaufnahme.

## CLI und Vorprüfung

Künftiger Aufruf aus bereits authentisierter administrativer Sitzung, schon
vor `t0` und ohne parallel laufende Launcher/Pipelines. `--binding` verweist
auf den von P1 abgenommenen Byte-/Berechtigungsnachweis inklusive Pfad-Pins,
Boot-/Manager-Generation, Owner-Entscheid und Haltbarkeitsnachweis der Sperre.

```sh
/usr/libexec/k3a-tq01/tq01ctl preflight --binding /var/lib/k3a-tq01/p2.binding
/usr/libexec/k3a-tq01/tq01ctl qualify --binding /var/lib/k3a-tq01/p2.binding --sequence A,B,C,D,E,G,F --once
/usr/libexec/k3a-tq01/tq01ctl cleanup --binding /var/lib/k3a-tq01/p2.binding --inspect-only
```

`preflight` ist eine separate lesende P2-Vorprüfung; seine Prozessinstanz
muss beendet sein, bevor `qualify` beginnt. `qualify` führt die unten
benannten Kommandoprimitiven **im selben Prozess** aus. Das sind keine
einzeln aufrufbaren Wiederholungs- oder Startmöglichkeiten. `--inspect-only`
ist nach Ende der Sitzung zulässig, soweit separat genehmigt; eine aktive
Gefahrenabwehr setzt den bereits gebundenen Stoppweg ein, siehe Cleanup.

Referenzen für die P2-Vorprüfung bzw. für im Beobachter nachgebildete
Readbacks (keine separaten CLI-Prozesse in der Zeit-/Taskbilanz):

```sh
systemctl --system show -p Version -p SystemState
busctl --system introspect org.freedesktop.systemd1 /org/freedesktop/systemd1
systemctl --system show sleep.target suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target -p LoadState -p ActiveState -p Job
systemd-inhibit --list --no-pager
findmnt -T /var/lib/k3a-tq01 -o TARGET,SOURCE,FSTYPE,OPTIONS
```

Zusätzlich: SHA-256 der tatsächlich geöffneten Programmdateien und des
aktiven PID-1-/Executor-Pfads, aktive Endpunktschnittstelle samt Version,
alle reservierten IDs/Namen unbenutzt, UIDs/GIDs frei, keine weiteren
Zulassungspfade, autorisierter Systemmanager-Zugang und identifizierte
Reaper-Beobachtung. Suspend-Inhibitor `sleep:block`, Schlafjobs leer und
Schlaftargets effektiv maskiert (P1); keine privilegierte Umgehung, keine
Host-/Managerwartung oder konkurrierende Administration. Offline-Fixture
mit versiegelten Eingaben; kein Netztransport für Beobachtung. Filesystem
lokal, Verzeichnisse/Dateien geprüft und ausreichend begrenzt; Zustand
lesbar und Owner-Einmalzulassung bindbar. Fehler: keine Aufnahme. Der
lesende Vorlauf ersetzt die schnelle Wiederprüfung nach dem jeweiligen `t0`
nicht.

## Start- und Beobachtungsfolge pro Domäne

1. `BEGIN(case)` im Manager: BOOTTIME `t0` vor jedem fallbezogenen
   Staging; absoluten Rückfall mit `timerfd_create(CLOCK_BOOTTIME,
   TFD_NONBLOCK|TFD_CLOEXEC)` und `timerfd_settime(...,TFD_TIMER_ABSTIME,...)`
   auf `D=t0+6s` fest binden; Dispatcher priorisiert Fälligkeit vor Jobs.
   `tq01d` bestätigt dauerhaft verbrauchtes Token und `OPEN`. Kein Start
   bei fehlender Quittung, auch bei verspäteter Quittung. Timer während
   I/O und bei Supervisor-`SIGSTOP` handlungsfähig; I/O nur im Schreiber.
2. `STAGE_HELD`: Manager reserviert Slice/Service, realisiert die leeren
   cgroups und markiert Retention auch bei Teilstart. Beim Übergang zum
   `StartTransientUnit`-Job Startgatter und Generation prüfen, keine
   beliebige `ExecStart`-Eingabe. Vor dem Clone wirksame Hierarchie und
   Limits prüfen. Kein `AttachProcessesToUnit` oder nachträgliches Schreiben
   von `cgroup.procs` zur Startplatzierung. Genehmigter Birth-Pfad
   `clone3(CLONE_INTO_CGROUP|CLONE_PIDFD)` in das gebundene Blatt; Executor
   per `exec` im gleichen Slot. Einmalgatter bis zum tatsächlichen Clone
   geprüft. Supervisor/Control prüfen ihre Gatter erneut vor Fall-Clone.
3. `BIND` im unabhängigen Beobachter: Boot, Lauf, Unit/Invocation-ID,
   Mount-ID, Gerät/Inode, Verzeichnis- und `cgroup.events`-FDs (Slice,
   Service, Arbeitsbaum, Blätter); matchende aktuelle Pfadreferenz
   ausschließlich zum Vergleich. PID + Startzeit (`/proc/PID/stat` Feld 22,
   korrekt nach `comm` geparst), `pidfd`, cgroup-Zugehörigkeit, Threads,
   VmSize, AS-Limits, Rechte und FD-Sicht korrelieren. Eltern liefern
   Wait-Daten; PID 1 liefert in der gepinnten Reaper-Instrumentierung
   tatsächliches konsumierendes Wait/Reaping inkl. Adoption. Externe
   `pidfd`-Lesbarkeit ist Exit, kein Wait auf fremde Kinder. Birth-
   Beobachtung erfasst auch erfolglose Clone-/Exec-Stufen: tatsächliche
   Platzierung und Adressraum am ersten ausführbaren Punkt; spätestens
   dort lückenloser Instrumentierungsbeleg aus dem Startpfad, unabhängige
   Gegenprüfung von Readbacks und Ereignisfolge. Polling allein reicht
   dafür nicht. Bis `BIND` kein Übergang zur synthetischen Testarbeit.
4. `DRIVE` mit fester Fixture: FD 0–2 `/dev/null`, FD3 Eltern-Gate, FD4
   gemeinsame Statuspipe, FD5 Kinder-Gate; nur diese FDs nach `exec`.
   `R` vor Aufnahme, `G` gibt Fixture frei. `plain`: `X` und Exit 0.
   `limit`: `M` nach AS-Readbacks/1-MiB-Kontrollmapping und abgewiesenem
   128-MiB-Mapping; `C` vom ersten Kind; `P` löst genau einen überschüssigen
   `fork` aus; `L` nur bei `EAGAIN`; Kinder-Gate `C` erst nach `L`, dann
   Wait und `X`. `tail`: `T` vom Elternprozess, der mit 0 endet; `C` vom
   Kind (beliebige Reihenfolge zu `T`), kein Kinder-`C` zum Freigeben.
   Beim verbleibenden Kind bleibt das Schreibende offen. Keine
   Zeitmessung durch die Fixture; ausschließlich externer BOOTTIME-Befund.
   Der synthetische Supervisor ist `MainPID` und Elternprozess des
   Control-Tasks. Control ist Subreaper vor dem Fixture-Start; es bindet
   die Ausgänge seines Kindes und adoptiert/reapt gegebenenfalls das
   Tail-Kind. Der Supervisor ist selbst Subreaper für den Ausfall von
   Control. `FINISH_MAIN` lässt Control nach seinen vollständigen
   normalen Wait-/EOF-Befunden mit 0 enden, und den Supervisor nach
   seinem eigenen Wait und innerer Probe mit 0 enden. In A/B ist
   derselbe reguläre Endpfad Bestandteil von `END`; ein künstliches
   `StopUnit` davor zählt nicht. Für C/D bleibt dieser Endpfad
   geschlossen. Im Fehlerpfad übernimmt der jeweils nächste
   Subreaper bzw. PID 1; tatsächliche Übernahme wird immer beobachtet.
5. `STOP`: Aufnahme atomar im Manager für Manager-Jobs und an den
   Clone-Gattern sperren. Inneres Gate-Ticket allein darf nicht mehr
   starten. Start-vs.-Stopp muss serialisiert sein (kein blockierendes
   Warten des Dispatchers auf Start-IPC); ein gewonnener Clone wird vor
   Gruppenstopp im Ziel gesehen, ein verlorener nicht mehr zugelassen.
   `write(kill_fd,"1",1)` am **gehaltenen** Slice-Objekt für absoluten
   Notstopp; beim MainPID-Verlust nativen Service-Gruppenstopp separat
   beobachten. Autorisiertes `StopUnit(service,"replace")` für Job-
   Abschluss und ggf. `CancelJob(uint32)` für gebundene Startjobs sind
   ergänzend; kein Ersatz für Aufnahmeverriegelung oder Kernel-Stopp.
   Die Befunde `timer due`, Sperre, Dispatch, Schreibresultat, Exit und
   Reaping werden getrennt erfasst. Kein synchrones D-Bus-Warten im
   Fristpfad.
6. `END`: Supervisor-Ende und PID-1-Reaping binden; alle PID-FD-Exits,
   verfügbare Wait-Status/Adoption und EOF getrennt erfassen. Mit
   verriegelten Starts `populated=0` rekursiv für Service/Slice und
   erforderliche Blätter über gehaltene FDs bestätigen. `fstat/statx`
   und Mount-/Boot-/Pfadabgleich vor und nach Read; kein ggf. neues Objekt
   für alte Proben. Schreiber sichert Präfixe und Kanondatensätze,
   Datei- und Directory-`fsync`; der unabhängige Beobachter bindet das
   bestätigte Ergebnis mit eigener BOOTTIME-Messung, Identität und
   Status. Bei fehlender Bestätigung kein erfolgreicher Abschluss.
   Ein Neustart des Zulassungslesers rekonstruiert allein aus der
   dauerhaften Kette, startet niemals erneut. Unsichere Bestätigung
   bleibt gesperrt, auch wenn Dateiinhalt bereits „candidate“ lautet.

## Stopps, Bereinigung und Sollreihenfolge

- Normalpfad: Sperre bestätigen, `END`, erst dann Remove-Freigabe
  der gehaltenen cgroups (Kinder vor Eltern), Abschluss-Readback
  von Jobs/Units und kein Resttask. `UnrefUnit` erst nach gesichertem
  Abschluss (oder gesondert dokumentierter Vorfallentscheidung).
  Abwesenheit nach Entfernen ist ein Bereinigungsbefund, kein Beleg
  der früheren Leerheit.
- Abbruch vor Beginn ohne Anlage: BLOCKED, keine Startanfrage.
  Teilstart, unbekannte Identität, falsche Rechte, verlorene Beobachtung,
  Evidenzfehler oder Deadline: `STOP`, keine weiteren Starts, sichere
  Teilbelege und nutze, sofern noch möglich, `END`. Nie an einer
  gleichnamigen Ersatz-cgroup schreiben; bei nicht sicher bindbarem
  Ziel bleibt die Sperre und die Administration übernimmt den Vorfall.
  Wenn Stopp/Rückmeldung fehlt, nur die anhand der Pins wiedererkannten
  Domänen und Jobs administrativ behandeln. Keine breite PID-, Unit-
  oder Namenssuche mit anschließender Tötung.
- Die Uhr für `t_stop` startet mit dem frühesten verbindlichen
  Stoppereignis, einschließlich regulärer Endentscheidung oder
  verstrichener Sollfrist. `C=min(t_stop+8s,t0+14s)`; fehlende
  Schließung bei `C` ist endgültiger
  FAIL (in F absichtlich herbeigeführter Befund für den synthetischen
  Lauf). Danach getrennte physische Gefahrenabwehr, keine neuen Fälle,
  kein Retry und keine Veränderung des wissenschaftlichen Status.
  Ein außerhalb der Frist bestätigter Beleg markiert nur „physisch
  verspätet geschlossen“. Bei verlorenem Objekt/Reboot bleibt der
  ursprüngliche Schließungsnachweis offen. F endet stets mit gesperrtem
  Zulassungszustand und, ohne bestätigten Originalbeleg, Retention.
- Folge A→B→C→D→E→G→F einmal; jeder Schritt eigener Name und eigenes
  Token, kein automatisches Wiederholen. Der explizite P2-Owner-Entscheid
  benennt alle sieben Tokens. G provoziert einen inneren Fehler, verlangt
  trotzdem erfolgreiche äußere Schließung; erst nach bestätigtem
  Sollbefund ist das separat vorab autorisierte F zulässig. Diese Regel
  gibt einen K3-A-Fehlerlauf nicht wieder frei. F ist der letzte Schritt.

Das Paketinventar verifizieren: aus dem Repo-Root
`sha256sum -c research/qualification/k3a_tq01/SHA256SUMS`.
Das Manifest bindet die komplette Positivliste außer sich selbst.
