# EXP-G02-F07 — K3-A-Prüfplan v0.1.1

**Status: dokumentarischer Prüfplan · Ausführung BLOCKED.** K3-A prüft die
Aufnahme in eine begrenzte Linux-Prozessdomäne und deren nachweisbare
Schließung. Der Plan erteilt keine Implementierungs-, Infrastruktur- oder
Ausführungsgenehmigung. **EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

Eine separat versionierte K3-A-Vorlage v0.1.0 war im Arbeitsbaum nicht
auffindbar. Diese Fassung ist eine eigenständige Konsolidierung auf Grundlage
der [F07-Bestandsaufnahme](ECA-01-EXP-G02-F07-Unified-Resource-Enforcement-and-Session-Supervision-Feasibility-Assessment-v0.1.0-SBC-02-Redacted-v0.1.0.md)
und der [F07-F01-Architektur](ECA-01-EXP-G02-F07-F01-Unified-Session-Supervisor-Architecture-and-Target-Environment-Specification-v0.1.0-Chat-Reconstruction.md).
Das [F07-F02-Referenzmodell](ECA-01-EXP-G02-F07-F02-Executable-Session-Supervisor-Reference-Model-v0.1.0.md)
liefert symbolische Entwicklungsevidenz; es ist keine laufende Schutzinstanz.

## 1. Prüfgegenstand und Abhängigkeiten

K3-A qualifiziert ausschließlich den gebundenen Pfad **Start in die Domäne →
Taskgrenze → reguläres oder erzwungenes Ende → Schließungsnachweis** für eine
feste synthetische Last. Eintrittsvoraussetzungen sind ein separat genehmigter
Kandidat, das unten definierte Testprogramm, ein gebundenes Debian-Ziel,
nachgewiesene Befugnisse und die testbezogenen Sicherungen dieses Plans.
Weder ein K3-C-/K3-D-Artefakt noch ein PASS aus diesen Paketen ist
Eintrittsvoraussetzung. Für die begrenzte Testevidenz und die unabhängige
Stoppaufsicht genügen die unten beschriebenen, separat vorgeprüften
Testmechanismen. Ein späterer K3-C-/K3-D-Nachweis darf den K3-A-Befund für
den identischen Pfad als Teilbeleg verwenden. Schutz, Nachweis und Abnahme
des jeweiligen operativen Profils bleiben eigenständig.

### Festes synthetisches Testprogramm

Ein einziges lokales, quellgeprüftes Programm mit drei fest verdrahteten
Fällen in der Reihenfolge unten. Nur feste Fallkennungen und ein gebundener
lokaler Start-/Statuskanal sind zulässige Eingaben. Das Programm hat keine
Shell, keine Plugins oder frei wählbaren Befehle, keine Netz- oder
Dateischreibfunktionen und keine Learner-, Simulator-, Journal- oder
Replay-Abhängigkeiten. Es erzeugt höchstens einen gleichzeitig lebenden
Nachfahren, mit Ausnahme **eines** erwartbar abzuweisenden Erzeugungsversuchs
in A2. Alle Prozesse und Ausgaben sind vorab bestimmbar; es gibt keine
Zufallsdaten oder Pilot-Seeds. Die folgende Tabelle ist die normative
Verhaltensspezifikation, kein vorhandenes ausführbares Artefakt.

| Fall | Vorgegebene Aktion | Pflichtbefund |
|---|---|---|
| **A1 – reguläres Ende** | Hauptprozess und genau ein kurzlebiges Kind melden sich am Startkanal und warten auf die Identitätsbindung. Nach Freigabe endet das Kind mit Exit 0; der Hauptprozess reapt es und endet mit Exit 0. | Rechte, `RLIMIT_AS` und Zugehörigkeit beim Start belegt; gebundene Exits, Wait-Status des Kindes, Reaping des Hauptprozesses, EOF und leere Fall-Domäne. |
| **A2 – Taskgrenze** | Hauptprozess und ein wartendes Kind belegen beide Plätze im Fall-Blatt. Ein einzelner zusätzlicher Erzeugungsversuch muss scheitern. Danach reguläres Ende wie in A1. | `EAGAIN`, Anstieg des fallbezogenen `pids.events`-Zählers für das Limit gegenüber dem Startwert, kein zusätzlich gestarteter Task und vollständiger Abschluss wie in A1. Ein `EAGAIN` ohne passenden Kernelbeleg genügt nicht. |
| **A3 – Frist und Restnachfahre** | Hauptprozess und wartendes Kind werden vor Freigabe gebunden. Der Hauptprozess endet mit Exit 0; das Kind bleibt ohne weitere Arbeit am Leben und hält einen Ausgabekanal offen. | Hauptprozessende und belegte Restbelegung vor der Frist; keine Erfolgsannahme bei diesem Hauptprozess-Exit. Zur Fallfrist Starts verriegeln, nur das Fall-Blatt zwangsbeenden, gebundenen Kind-Exit, EOF und Schließung nachweisen. Nur dieser vorgegebene Fristablauf gilt als erwartetes Ergebnis. |

Der Prüfer akzeptiert keine bloßen Selbstauskünfte des Programms über
Kernelgrenzen oder Prozessende. Der normale Verlust eines Elternprozesses
in A3 ist kein Test eines ausgefallenen operativen Supervisors. Vor einem
Lauf müssen Owner und Prüfer Quellstand, ausführbare Bytes, Laufzeit und
transitive Abhängigkeiten, Fallfolge, erlaubte Argumente/Umgebung/FDs,
Start- und Aufsichtspfad und Sollbefunde eindeutig binden. Bei Python gilt
die Repository-Vorgabe Python 3.12. Keine Ad-hoc-Ersatzprogramme.

## 2. Testprofil und Eignung vorhandener Linux-Mechanismen

Die Zahlen gelten **nur für K3-A**. Die F07-Bestandsaufnahme belegt
vorhandene Schnittstellen, aber noch keine geeignete dedizierte Domäne oder
berechtigte Manager-Konfiguration auf dem aktuellen Host.

| Ressource | K3-A-Rahmen und erforderliche Durchsetzung |
|---|---|
| **Tasks** | Eine exklusive cgroup-v2-Laufdomäne mit `pids.max=4` für alle eigens gestarteten Prozesse und Threads, einschließlich Koordinator, Aufsicht und Helfern. Jeweils nur ein aktives Fall-Blatt mit `pids.max=2`, darunter Hauptprozess und Kind; ein Platz für einen schlanken einkanaligen Koordinator, ein Platz Reserve. Vorbestehender Kernel bzw. Systemmanager sind Host-Infrastruktur; neu gestartete laufbezogene Aufsicht oder Helfer zählen. Effektive Limits an Blatt und Vorfahren, leeren Ausgangszustand und Platzierung vor Ausführung des Testprogramms belegen. Keine nachträgliche Migration eines angelaufenen Workers. |
| **Adressraum** | Weiches und hartes `RLIMIT_AS=128 MiB` vor `exec` für jeden gestarteten Laufprozess; effektive Werte nach dem Start, Vererbung und fehlende Rechte zur Anhebung belegen. Zusammen mit höchstens vier Tasks ergibt das höchstens 512 MiB virtuellen Adressraum. `memory.max` begrenzt eine andere Größe; aus diesem Test folgt keine Aussage über ein operatives physisches Speicherbudget. Keine Core-Dumps. |
| **Zeit** | `t0` vor der ersten laufbezogenen Initialisierung. Absolute Grenzen auf `CLOCK_BOOTTIME`: **60 s** Arbeitsphase, **90 s** insgesamt, **10 s** je Fall einschließlich Start und normalem Abschluss, nie über `t0+60 s`. Ab einem Stopp höchstens **30 s** für Beendigung, Reaping, EOF, Schließungsbeleg und Sicherung, nie über `t0+90 s`. Staging, Preflight und normaler Abschluss zählen mit. Drei serielle Fälle lassen bis zu 30 s für sonstige Arbeit; **0** automatische Wiederholungen, kein Resume oder Ersatzlauf. |
| **Testdateien und Streams** | Lokal privat außerhalb von Git, höchstens **2 MiB logische Dateibytes** für sämtliche erzeugten Testartefakte einschließlich Manifest, Streams, temporärer Daten und Teilbelege. Höchstens acht vorab bestimmte, ohne Überschreiben beschreibbare Dateien zu je **256 KiB**, davon zwei für Fehler- und Abschlussbelege. Der Koordinator schreibt als einziger in die ihm zugewiesenen Dateien, zusätzlich begrenzt durch `RLIMIT_FSIZE=256 KiB`. Die separate Abschlussdatei darf nur die vorbestehende administrative Aufsicht außerhalb der Laufdomäne schreiben, über einen vorgeprüften Schreibpfad mit derselben festen Bytegrenze, ohne neuen Prozess. Keine weiteren Schreibziele, Dateikopien, Rotation oder nachträgliche Umleitung. Das Testprogramm erhält ausschließlich begrenzte Pipes und darf keine Dateien anlegen. Ausgaben werden am Leser begrenzt; Überlauf stoppt den Versuch unter Erhalt des erfassten Präfixes. Keine Testausgaben im Systemjournal, keine zusätzlichen Dumps. |

- **Prozessaufsicht:** cgroup v2 mit `pids.max`, `pids.events`,
  `cgroup.events` und `cgroup.kill` deckt die Testdomäne ab, sofern sie
  exklusiv und migrationsgeschützt ist. Eine bereits autorisierte
  administrativ verwaltete Hierarchie oder flüchtige systemd-Dienste mit
  wirksamem `TasksMax=`, ohne Worker-Delegation, kommen infrage. Die
  systemd-Variante ist nur zulässig, wenn tatsächliche Platzierung, effektive
  Limits, die unabhängige Stoppfunktion und die Beobachtbarkeit **bis zur
  Schließung** gesichert sind. Für A3 muss der Dienst nach dem Hauptprozessende
  bis zur Fallfrist aktiv bleiben, etwa mit `ExitType=cgroup`, sofern die
  Zielversion dies unterstützt. Ein geteilter Terminal-Scope, PID-Namespace,
  Prozessgruppen-Kill oder benutzerweites `RLIMIT_NPROC` reicht nicht aus.
- **Unabhängige Zeitaufsicht:** Absolute `timerfd`-Fristen auf
  `CLOCK_BOOTTIME` im vom Testprogramm getrennten Koordinator. Der
  Deadlinepfad darf nicht an einem blockierenden Start, Pipe-Lesen oder
  Dateischreiben hängen. Ein vorbestehender vertrauenswürdiger Manager muss
  unabhängig vom Koordinator Starts und Laufzeit absichern und bei dessen
  Ausfall die ganze **zugehörige** Laufdomäne stoppen. Bei systemd sind
  endliche Start-, Lauf- und Stoppgrenzen, gruppenweiter Kill mit finalem
  `SIGKILL` und `Restart=no` mögliche Sicherungen. Ihre relativen Startpunkte
  und die Manager-Zuständigkeit für den gesamten Testbaum sind vorab gegen
  das absolute Budget nachzuweisen. Beispiel zur Dimensionierung: Aktivierung
  bis `t0+10 s`, höchstens 45 s Laufzeit ab Aktivierung und 5 s bis zur
  Zwangsbeendigung; passt nur, wenn der konkrete Manager auch blockierende
  Starts erfasst und keine Phase das Budget zurücksetzt. Ein Service-Ende
  des Koordinators allein stoppt keine fremde oder separat verwaltete Unit.
- **Dateien/Offline-Betrieb:** Das feste Dateiinventar mit genau einem
  vertrauenswürdigen Schreiber je Datei ersetzt für diese begrenzte Last eine harte
  Gesamtquote. `RLIMIT_FSIZE` allein würde das nicht leisten. Read-only
  Programm und Laufzeit, private Schreibablage nur für den Sammler, saubere
  FD-Liste und ein Netzwerk-Namespace ohne externe Schnittstellen bzw.
  gleichwertige nachgewiesene Sperre begrenzen die Testlast. Kernel- und
  Manager-Metadaten außerhalb der Testablage sind Host-Telemetrie; der
  2-MiB-Nachweis umfasst weder diese noch Dateisystemmetadaten oder
  Blockallokation. Ein tmpfs wäre nur Scratch und kein Persistenznachweis.

## 3. Administrative Vertrauensgrenze und Eintrittsprüfung

Vertraut werden der Owner als Genehmigungsinstanz, der vorgängig gebundene
Administrator, Kernel, zuständiger Manager und der geprüfte Koordinator samt
Evidenzschreiber. Die Beweiskraft ist an diesen Host und diese
Administration gebunden. Das feste Testprogramm ist inhaltlich
vertrauenswürdig, erhält aber keine Verwaltungsrechte: getrennte
unprivilegierte Identität gegenüber Aufsicht und Evidenz, keine effektiven
Capabilities oder Privilegienanhebung (`NoNewPrivileges`), kein Zugriff auf
Manager-Steuerkanäle, keine schreibbaren cgroup-Steuerdateien oder geerbten
Verwaltungs-FDs. Keine Migration in andere cgroups, keine Delegation an
Worker und keine fremden Prozesse oder Manager-Starts in der Testdomäne.
Dass der Administrator selbst Limits, Mitgliedschaft oder Evidenz ändern
könnte, ist eine Annahme der Vertrauensgrenze; unabhängige Verwahrung oder
Schutz vor privilegierter Manipulation wird nicht nachgewiesen.

Vor dem ersten Worker-Start sind frische Lauf-ID, Ziel/Boot-ID, Runtime und
Programmpins, UID-/Berechtigungsgrenzen, Manager-/Unit-Bindung,
Domänenidentität und Kontrollrechte, Task- und AS-Rahmen, Uhr und
Stoppzuständigkeit, erlaubte FDs und Ablagen sowie vollständige
Beobachtbarkeit der Fall-Blätter zu protokollieren. Insbesondere muss die
vorbestehende Aufsicht den abschließenden Kernelbefund nach Koordinatorende
noch innerhalb der Gesamtfrist erfassen und in die reservierte Datei
schreiben können. Kein Ersatz durch
Schreibrechte an einem bestehenden Scope oder durch einen erreichbaren
User-Manager-Socket. Kann der vorhandene Zielzustand eine Pflichtbedingung
nicht tragen, **BLOCKED** vor Start; keine spontane Privilegienerhöhung,
Provisionierung oder Änderung des Testprofils.

## 4. Schließungsnachweis und Ergebnis

1. **Binden und beobachten.** Eine frische, exklusive Lauf-cgroup und je
   Fall ein eindeutiges Blatt binden (Boot-ID, cgroup-Pfad und
   Kernelidentität des Verzeichnisses, ggf. Unit/Invocation-ID). Identität
   jedes erwarteten Prozesses vor der Freigabe aufnehmen: PID plus
   Startzeit, Zugehörigkeit und gebundener `pidfd`. Fall-Blatt und
   Ereignisquelle bis zum Schließungsbeleg durch den Manager halten; ein
   vorzeitig verschwundener Pfad ist kein Leerheitsbeleg.
2. **Starts schließen, danach beenden.** Für das beendete Blatt jede
   weitere Aufnahme und jeden Restart sperren; bei Stopp den gesamten
   Startpfad verriegeln. Für A3 zur Deadline `cgroup.kill` nur auf dem
   gebundenen Fall-Blatt bzw. nachweislich gleichwertige gruppenweite
   Zwangsbeendigung. Bei unerwartetem Fehler auch die unabhängige
   Manager-Aufsicht für die verbleibende Laufdomäne einsetzen.
3. **Exit, EOF, Reaping und Leerheit zusammen belegen.** Auf Exit der
   gebundenen `pidfd`s warten. Reaping und Exit-/Signalstatus für direkt
   gewartete Kinder durch den jeweiligen zuständigen Elternprozess bzw.
   Manager belegen. Für den verwaisten Nachfahren in A3 die Übergabe an
   den zuständigen Reaper und sein Verschwinden aus der gebundenen
   Identität bestätigen; `pidfd`-Lesbarkeit allein liefert für ein
   Nicht-Kind keinen Wait-Status und beweist kein Reaping. Die erfassten
   Streams bis EOF lesen und `cgroup.events: populated=0` rekursiv über
   das gebundene Blatt bestätigen. Nach Koordinatorende zusätzlich
   `populated=0` für die gesamte Laufdomäne durch eine Instanz außerhalb
   dieser Domäne bestätigen. PID-Reuse darf nicht als Exit-Beleg dienen;
   leeres `cgroup.procs`, Hauptprozessende, EOF oder ein gesendetes Signal
   allein reichen ebenfalls nicht.
4. **Abschluss binden.** Roh- und Teilbelege privat am gebundenen Ort
   erhalten. Abschlussbeleg mit Lauf-/Fall-ID, Soll/Ist, Fristen,
   Identitäten, Limitbefunden, Exit/Reaping, EOF und Leerheitsbefunden
   unverwechselbar ans Manifest binden. Erst danach die Domäne freigeben
   und keine späteren Starts unter derselben Lauf-ID erlauben.

**PASS – K3-A-Komponente:** Alle drei Fälle entsprechen exakt dem Soll, der
Ressourcenrahmen ist eingehalten, und die Fall- und Laufdomänen sind
fristgerecht geschlossen sowie vollständig belegt. **BLOCKED:** Fehlende
Genehmigung oder Pflichtvoraussetzung vor Worker-Start. **FAIL / HOLD:**
Nach Beginn Abweichung, abgelaufene unerwartete Frist, Persistierungsfehler
der Prüfevidenz oder fehlender Schließungsbeleg. Keine Wiederholung,
Reparatur oder Fortsetzung; unbestätigt lebende Prozesse als offenen
Vorfall dokumentieren. Eine verstrichene Gesamtfrist mit verbliebenem
Prozess ist eine Grenzverletzung, auch wenn der Prozess später endet.

## 5. Offene Owner-Entscheidungen und unveränderte Folgeanforderungen

1. **K3-A-Ziel und Ausführung:** Owner bindet separat Testprogramm,
   Kandidat, Ziel, Administrator, Schutzprofil und einen einmaligen Lauf.
   Ohne belegbare exklusive cgroup und unabhängige Stoppaufsicht auf dem
   vorhandenen Host ist ein bereits geeignetes Ziel auszuwählen oder
   benötigte Provisionierung gesondert vorzulegen. Die Behandlung
   anfallender Host-Telemetrie und die private Aufbewahrung der begrenzten
   Testevidenz sind ausdrücklich zu bestätigen.
2. **Grenzfälle:** Nicht unterbrechbares Kernel-I/O, Suspend und Kernel-
   oder Manager-Ausfall können die tatsächliche Beendigung verzögern.
   `CLOCK_BOOTTIME` zählt Suspend mit, ermöglicht aber keine Aktion während
   des Suspend. Fehlende rechtzeitige Schließung bleibt FAIL/HOLD.
   Garantien darüber hinaus, etwa eine externe Eskalation, erfordern eine
   gesonderte Entscheidung über Infrastruktur, Zuständigkeit und Nachweis.
   Die feste Testlast belegt weder Isolation beliebiger Programme noch
   vollständige Prozesshistorie oder Ausfallsicherheit des operativen
   Supervisors.
3. **F03-D unverändert:** **STOP / HOLD, 0/11 ausgeführt.** Der
   [genehmigte F03-D-Rahmen](ECA-01-EXP-G02-F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.2.0-SBC-02-Redacted-v0.1.0.md)
   bleibt verbindlich: 300 s gesamt, 240 s Prüfung, 60 s Cleanup, 20 s je
   Einzeltest, vier Prozesse einschließlich Aufsicht und Nachfahren,
   128 MiB AS pro Prozess, 512 MiB AS gesamt, 128 MiB aggregierte zusätzliche
   Evidenz einschließlich Logs und temporärer Dateien, keine automatische
   Wiederholung. Der genehmigte private nichtflüchtige ext4-Pfad, hart
   durchgesetzte Gesamtgrenze und vollständiger Zeit-/Cleanup-Nachweis
   bleiben Vorbedingungen. Auf diesem Mount ist keine aktive harte Quote
   belegt. Die K3-A-Dateibilanz ersetzt weder Quote noch
   Persistenzqualifikation.
4. **R02 und EXP-G03 unverändert:** Der
   [R02-Gesamtsitzungsplan](ECA-01-EXP-G02-F05-R02-F02-Whole-Session-Synthetic-Qualification-Plan-v0.1.0-SBC-02-Redacted-v0.1.0.md)
   behält sein eigenes Profil, seine Kandidatenbindung und alle offenen
   Nachweise zur ganzen Sitzung einschließlich Isolation, Commit/Receipt
   vor Update, Audit, Replay, Retention und Cleanup. Die Quellenlücke
   R02-F04/F05 bleibt offen. Ein K3-A-PASS schließt kein RR-Gate.
   EXP-G03 bleibt **NOT AUTHORIZED** und erfordert eine eigenständige
   Owner-Entscheidung; daraus folgt keine Pilotfreigabe.

**Bearbeitungsumfang v0.1.1:** Nur Dokumentation und lesender Quellenabgleich.
Keine Implementierung, keine Testausführung, keine Systemänderung,
kein Learner-Start und keine Pilotfreigabe.
