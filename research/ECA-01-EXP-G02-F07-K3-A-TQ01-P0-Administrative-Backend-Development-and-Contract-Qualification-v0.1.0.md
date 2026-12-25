# EXP-G02-F07 — K3-A-TQ01-P0 v0.1.0
## Administrative Backend Development and Contract Qualification

| Entscheidung | Ergebnis |
|---|---|
| **P0 – Implementierung** | **Vollständig für den isolierten synthetischen Schnittstellenvertrag einer einzelnen Laufdomäne. Unvollständig als administratives Linux-/systemd-Zielbackend.** Der Adapterentwurf verweigert alle operativen Aufrufe. |
| **P0 – synthetische Vertragsqualifikation** | **PASS** – 18/18 Pflichtfälle und 10/10 ergänzende Negativfälle. |
| **P1 – administrative Provisionierung** | **HOLD** – kein gebundener Manager-/Executor-Build, keine Provisionierung oder Abnahme. |
| **P2 – dynamische Debian-Zielqualifikation** | **NOT AUTHORIZED** – keine Ausführung der Sequenz A,B,C,D,E,G,F; P1 und eigenständige Owner-Freigabe fehlen. |
| **K3-A – Übernahme** | **HOLD** – keine Übernahme; administrativer Endpunkt und Einhaltung des v0.1.4-Profils bleiben unbelegt. |

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

### 1. Entwicklungsumfang

Additives Paket: [README und exakte Offline-Kommandos](qualification/k3a_tq01_p0/README.md),
[Positivliste](qualification/k3a_tq01_p0/FILES.txt),
[SHA-256-Quellmanifest](qualification/k3a_tq01_p0/SHA256SUMS).
CPython 3.12 mit Standardbibliothek; keine neue externe Abhängigkeit.

| Vertragsfunktion | Implementierung und Grenze des Befunds |
|---|---|
| **Domain Binding** | Owner-Entscheid und Einmaltoken binden Quellen-/Kandidaten-Digests, Ziel, Boot, Lauf, Unit/Invocation, Managergeneration und cgroup-Objekte samt Mount, Gerät/Inode und gehaltenen Referenzen. Staging und Geburt werden gegen diese Reservierung geprüft. Ein abweichendes Objekt wird weder gestoppt noch als Original geschlossen. |
| **Deadline Authority** | Übernimmt externes, genehmigungsgebundenes `t0`. Für die einzelne TQ01-Domäne gelten `D=t0+6 s`, `C=min(t_stop+8 s,t0+14 s)`; bei `D` keine Aufnahme, bei `C` ohne bestätigten Nachweis endgültig FAIL. Der synthetische Plattformtimer wird vor `OPEN`-I/O bewaffnet und vor zeitgleichen Startversuchen disponiert. Ein späterer Dispatch ersetzt den früheren Stoppauslöser nicht. |
| **Emergency Stop** | Synthetisches Gatter sperrt vor Dispatch den Gruppenstart. Supervisor-Verlust und der absolute Rückfall werden unabhängig von Backend-Polling und innerer Arbeit simuliert. Stoppanforderung, Gatter, Dispatch, Quittung und beobachtetes Ende sind separate Befunde. |
| **Domain Retention** | Gehaltene Objekte widerstehen der simulierten Prune-Anfrage. Freigabe erfordert gesicherten Abschluss und erneuten Gatter-/Originalobjektabgleich. Physische Retention-Freigabe öffnet das Zulassungsgatter nicht. |
| **Closure Verification** | Gebundene Geburt, PID-/Startzeit-/pidfd-Mitgliedschaft, Exit, Reaping/Wait und EOF werden von rekursivem `populated=0` getrennt geprüft. Kernelbelege binden Vorher-/Nachher-Identitäten aller erforderlichen Objekte. Fehlende oder ersetzte Pfade und unbestätigte Stopps genügen nicht. Fehlende Wissenschaftsevidenz verhindert PASS auch bei physischem Abschluss. |
| **Persistent Release Interlock** | Exklusives privates Testledger, `O_EXCL`-Datensätze, Datei- und Verzeichnis-`fsync`, bestätigtes `OPEN` vor Start. Unterbrochene Präfixe bleiben liegen; kein Retry. Auch ein syntaktisch lesbarer Abschluss öffnet nach Wiederöffnung kein Gatter. Weder Recovery noch ein neuer Antrag startet eine weitere Domäne. |
| **Evidence Binding** | Kanonisches Ledger mit Sequenz, Größe, SHA-256 und Vorgängerdigest. Ereignisse referenzieren das bindende `OPEN` und damit Sitzung, Domäne und absolute Fristen; der Abschluss referenziert den konkreten Closure-Kandidaten, Bestätigungszeit, Verspätung und Prüfstatus. Digest-Konsistenz allein heilt keinen semantischen Bindungswiderspruch. |

`PREPARED`, `RUNNING`, `STOP_REQUESTED`, `CLEANUP_PENDING`,
`CLOSED_VERIFIED` und `HOLD_UNRESOLVED` sind getrennt vom wissenschaftlichen
Status. Der Prozesszustand liegt separat im synthetischen Kernelmodell.
`finish` kann im laufenden Modell einen verspäteten physischen Abschluss
belegen; ein früherer FAIL bleibt erhalten. Der wiedergeöffnete Reader
erteilt keine Ausführungs- oder Schließungsquittung.

### 2. Prüfprotokoll

| Fälle | Ergebnis und Befund |
|---|---|
| P0-T01 | PASS – regulärer Start, Retention bis zum gesicherten Abschluss, danach physisch geschlossen. |
| P0-T02, T03, T04 | PASS – fehlende/falsche Zulassung und andere Sitzung verweigert; Ersatzobjekt auch mit gleichem Pfad weder getroffen noch geschlossen. |
| P0-T05, T06, T07 | PASS – externe Frist exakt bei `D`, verspäteter Start gesperrt, Rückfall ohne Polling sowie separater Supervisor-Verlustpfad. |
| P0-T08, T09, T10, T11 | PASS – Stoppquittung ohne Ende, Restnachfahre, fehlender Kernelbeleg und verschwundener Pfad ergeben keinen Abschluss. |
| P0-T12, T13, T14 | PASS – verspäteter physischer Schluss bei bleibendem FAIL; HOLD nach Öffnen des Ledgers; abgebrochener Schreibpräfix erhalten und Interlock geschlossen. |
| P0-T15, T16 | PASS – neu gehashte, widersprüchliche Closure-Domäne abgewiesen; keine automatische oder doppelte Aufnahme. |
| P0-T17, T18 | PASS – alle Adaptermethoden verweigern; injizierte Ports und suiteweiter Audit-Guard ergeben null erkannte operative Aufrufversuche. Der separate direkte Modulaufruf endete erwartungsgemäß mit Exitcode 1. |
| 10 zusätzliche Fälle | PASS – Verlust der Sync-Quittung, fehlende gebundene Geburt/EOF, Objekttausch während des letzten Syncs, leere cgroup ohne Reaping/EOF, Rückfall nach unquittiertem Frühstopp, fehlendes Ledger/konkurrierender Schreiber, fehlende Wissenschaftsevidenz, verspätetes `OPEN`, fehlende Stoppquittung, Cleanup-Grenze während Sync. |

Referenzlauf: **CPython 3.12.16**, **0,050767 s** gemessene Wall-Time,
ein Testprozess, je **ein Task** im eigenen `/proc/self/task` vor und nach
der Suite, keine parallelen Worker. Feste Testidentitäten, deterministische
Modellzeit, private temporäre Verzeichnisse. 28 Ledger, 138 Datensatzdateien
am jeweiligen Testende, **128 281 logische Bytes** Endsumme, **131 197
geschriebene logische Bytes** einschließlich des im Manipulationstest
ersetzten Datensatzes; größter Ledger am Testende **8 241 Bytes**. Das sind
P0-Messwerte und keine Host-Quota-, VA- oder Laufzeitdurchsetzung.
Die allgemeine Repository-Suite wurde nicht ausgeführt: Sie enthält
separat gebundene Learner-/Explorationstests außerhalb von P0.

### 3. Nicht nachgewiesene Zielsystemeigenschaften

- **Hoheit und Ausführung:** Authentisierte Owner-/Administrator-/Boot-Bindung,
  exklusiver Manager- und Clone-Pfad, unveränderbare aktive Manager-/Executor-Bytes,
  wirksame Startplatzierung, Vorfahrenlimits, UID-/GID-/Capability-Abgabe,
  FD-/Mount-/IPC-/Offline-Isolation und Ausschluss von Nebenpfaden oder
  privilegierter Umgehung. Im Modell ist die injizierte Zulassung Teil der
  Test-Trust-Boundary; eine Digest-Bindung ist keine Authentisierung.
- **Unabhängige Ziel-Durchsetzung:** Kein nachgewiesener PID-1-Dispatch,
  `CLOCK_BOOTTIME`-Timer, Stopprennen gegen echte Jobs und Clones,
  Supervisor-Ausfallpfad, reale `cgroup.kill`-Quittung oder 250-ms-Latenz.
  Keine Suspend-Sperre, kein Weckpfad und keine Garantie bei Kernel-,
  Scheduling-, Manager-, I/O-Stall oder nicht unterbrechbaren Tasks.
- **Retention und physische Schließung:** Kein Managerinterner Prune-Hold
  über Deaktivierung und GC, kein gebundener Kernel-/Reaper-Export,
  keine echten Wait-/Adoptions-/EOF-/Kernelproben und kein Freigabe-Readback
  realer Units/Objekte. Im P0 bleibt ein Teilstart ohne belastbare Birth-
  Quittung HOLD; Wiederöffnung setzt keine Vorfallbearbeitung fort.
- **Dauerhafte administrative Verwahrung:** Der Modellschreiber läuft im
  selben Testprozess wie der Controller. Private temporäre Dateien und
  Sync-Fehlerinjektion liefern weder Nachweis eines exklusiven separaten
  Schreibers/Zeugen noch Stromausfallsicherheit, reservierte Plattenbytes,
  autorisierte Übergabe, extern verankerten Rollback-Schutz oder fristgerechte
  Ziel-Sync-Latenz. Die P0-Dateikette ermöglicht keine Owner-Wiederfreigabe
  eines vorhandenen Ledgers. Ein vollständig entfernter Suffix kann ohne
  äußeren Anker unentdeckt bleiben; auch dann sperrt jede Wiederöffnung.
- **Profile:** K3-A v0.1.4 bleibt bei vier Tasks, 128 MiB VA pro Prozess,
  512 MiB summiert, 90 s gesamt und 2 MiB logischer Evidenz. VA/Task-Limits
  ab Geburt, Core-Dump-Ausschluss, Evidenzgrenzen einschließlich Managerbytes
  und fristgerechte Ausführung sind nicht nachgewiesen. Das TQ01-Sechs-Task-
  Profil ist ein nicht genehmigter Zielsystemkandidat. P0 verwendet die
  TQ01-Einzeldomänenfristen; K3-A W/T, Fallbewaffnung, die A3-Blattsemantik
  und die vollständige TQ01-Fallfolge werden dadurch nicht qualifiziert.

### 4. Zur separaten Owner-Entscheidung

P1 und P2 im TQ01-Plan v0.1.0 bleiben unverändert. Für eine spätere Revision
sind folgende Entscheidungen mit neuen Pins erforderlich:

1. **P1:** Den tatsächlich aktiven Manager-/Executor-Build und den
   gebundenen Beobachter-/Schreiber-/Launcher-Pfad vorlegen. Explizit
   zu binden sind das Vor-Clone-Gatter, der nicht blockierende
   Fristdispatch, Prune-Hold, Reaper-Export, Authentisierung der
   `OPEN`-/Schließungsquittungen, Wiederanlauf-/Vorfallverfahren und
   die eigene Wartungs- und Rückbaufreigabe. Die P0-Mock-Quittungen
   und der verweigernde Adapter erfüllen diese Pins nicht.
2. **P2:** Nach P1-Abnahme das endgültige Paket, die aktive Bootbindung,
   das unverwechselbare Einmalgatter für die sieben genehmigten
   Testtokens, die unveränderte Sollfolge und das tatsächlich durchgesetzte
   Zielprofil separat genehmigen. Erwartete Negativbefunde werden getrennt
   vom physischen Abschluss und von der administrativen Interlock-Entscheidung
   bewertet. P0 liefert keine Ersatzqualifikation und kein P2-Token.
3. **K3-A:** Übernahme gesondert entscheiden, erst nach einem belegten
   Endpunkt im unveränderten Vier-Task-Profil oder einer separat
   genehmigten Ziel-/Infrastruktur-/Profilentscheidung.

### 5. Integritäts- und Bearbeitungsabschluss

SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71`: 54/54 Commit-Blobs.
SBC-02 `a392ae13df3472d629600e30764a3b7a30107193`: 40/40 Commit-Blobs,
unveränderter HEAD, Index und getrackter Arbeitsbaum. SBC-01 ist Vorfahr
von SBC-02. TQ01-Paket 7/7, K3-A-Arbeitsmanifest 28/28, gesichertes
Original 28/28 und Build-Verzeichnisse 25/25; K3-A v0.1.1–v0.1.4 und
die historischen Lieferartefakte einschließlich Rebuild bestätigt.
Der Vorher-/Nachher-Abgleich ergibt ausschließlich die in der P0-Positivliste
benannten neuen Dateien. Das P0-Manifest wurde vollständig nachgeprüft.

Keine Provisionierung, Unit-/cgroup-Aktivierung, Systemkonfigurationsänderung,
Netznutzung, Learner- oder Fixture-Ausführung, Exploration, Commit, Push,
Merge oder Pilotfreigabe.
