# EXP-G02-F07 — K3-A-TQ01-P1 v0.1.0
## Administrative Endpoint Provisioning Preparation — Eingangsbefund

**BLOCKED – TECHNICAL PRECONDITION.** Der abgeschlossene
[P0-R01-Ergebnisbericht](ECA-01-EXP-G02-F07-K3-A-TQ01-P0-R01-Linux-Systemd-Administrative-Backend-Integration-v0.1.0.md)
weist die Linux-/systemd-Implementierung als **PARTIAL** und die
P1-Provisionierungsbereitschaft als **BLOCKED** aus. Die verbindliche
Eingangsvoraussetzung ist damit nicht erfüllt. Die Prüfung endet an
dieser Schwelle. Ein Bereitstellungspaket unter
`research/qualification/k3a_tq01_p1/`, Installations- und Rückbauskripte,
neue Unit-Entwürfe und eine P1-Freigabevorlage werden deshalb nicht erstellt.
Die [historische R01-Vorlage](qualification/k3a_tq01_p0_r01/P1.md)
bleibt als **BLOCKED** gebundener Entwicklungsstand unverändert.

### Geprüfte Eingangsvoraussetzungen

| Voraussetzung | Befund |
|---|---|
| Vollständige Linux-/systemd-Implementierung | **Nicht erfüllt:** P0-R01-Entscheidung **PARTIAL**. |
| Synthetische R01-Integrationsqualifikation | **PASS bestätigt:** 28/28 erneut bestanden (17 Pflichtfälle, 11 zusätzliche Tests). |
| Historischer P0-Vertrag | **PASS bestätigt:** 28/28 unveränderte Tests erneut bestanden (18 Pflicht- und 10 Negativfälle). |
| Direkter operativer Start verweigert | Bestätigt: Aufruf des R01-Backend-Moduls endete mit Exitcode `1` und `R01: operative Linux/systemd activation denied`. |
| `READY FOR OWNER REVIEW` | **Nicht erfüllt:** Die gebundene Entscheidung lautet **BLOCKED**. |

Die beiden Suites liefen offline mit CPython 3.12.16 und synthetischen
Systemadaptern. Beide meldeten je einen Task vor und nach dem Testlauf und
null erkannte operative Aufrufversuche. Diese Ergebnisse bestätigen die
synthetischen Befunde; sie ändern die technische Einstufung nicht.

### Konkrete verbleibende Befunde

| Fehlender Nachweis | Bedeutung für den P1-Eingang |
|---|---|
| Gebundener PID-1-/Executor-Build und operativer Manager-Transport | Nur der synthetische Manager beantwortet den Aufnahme-/Dispatch-/Prune-/Reaper-Port. Es fehlen aktive Bytebindung, authentisierter Manager-Peer und der exklusive, vor dem Clone wirksame Startpfad mit gebundener Unit-/Invocation-/cgroup-Identität und Platzierung ab Geburt. |
| Unabhängige absolute Durchsetzung und kontrollierter Stopp | Die BOOTTIME-/timerfd-Parameter und der gebundene Slice-Stopp wurden synthetisch geprüft. Der Manager-Dispatch vor fälligen Jobs bei blockiertem Client oder Schreiber, der autorisierte Stopp bei Teilstart oder Supervisor-Ausfall sowie Stopprennen und Suspend-Schutz sind nicht nachgewiesen. Relative Unit-Timer schließen diese Lücke nicht. |
| Retention und äußerer Schließungsnachweis | Es fehlen Manager-interner Prune-Hold über Teilstart, Deaktivierung und GC, ein authentisierter Birth-/Wait-/Adoptions-/EOF-Export und die unabhängige Prüfung derselben cgroup-Objekte nach Supervisor-Ende. Unit-Referenzen und offene FDs belegen keinen Prune-Hold. |
| Unabhängige Evidenzverwahrung und Wiederfreigabesperre | Die Dateikette ist in privaten Testverzeichnissen geprüft. Es fehlen der gebundene getrennte Schreiber, authentisierte Owner-/Manager-Quittungen mit extern verankertem Ledgerkopf sowie nachgewiesene Mountbindung, Speicherreservierung und Persistenz. |

Ein späterer P1-Eingang erfordert einen entsprechend qualifizierten
und neu gebundenen Entwicklungsstand mit **COMPLETE** und
**READY FOR OWNER REVIEW**. Die synthetische Regression und die
Verweigerung des direkten Starts bleiben dabei eigenständige Bedingungen.

### Ressourcen und Freigabegrenzen

Das unveränderte K3-A-v0.1.4-Profil bleibt bei **vier gleichzeitig
existierenden Tasks, 128 MiB VA pro Prozess, 512 MiB summiertem VA,
90 Sekunden Gesamtdauer und 2 MiB logischer Evidenz**. Das historische
TQ01-Sechs-Task-Profil zählt Supervisor/Executor bzw. Startstub (1),
Control/Stub (1), Fixture mit Kind (2), Beobachter (1) und unabhängigen
Schreiber (1). Dass der reale Pfad mit diesen sechs Slots auskommt, ist
ohne die fehlenden Builds nicht belegt: Die Bilanz setzt Startstubs im
Zielslot und keine zusätzlichen Helfer, Threads oder gleichzeitig noch
nicht gereapten Identitäten voraus. Das TQ01-Profil ist **nicht genehmigt**;
eine Übernahme dieses Pfads in K3-A bleibt **BLOCKED – RESOURCE PROFILE**.
P2 bleibt **NOT AUTHORIZED**.

### Integrität und additiver Abschluss

| Bindung | Ergebnis |
|---|---|
| SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71` | 54/54 Commit-Blobs im Quellinventar; Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`; Vorfahr von SBC-02. |
| SBC-02 `a392ae13df3472d629600e30764a3b7a30107193` | 40/40 Commit-Blobs im Quellinventar; Tree `e714e613d84c3e300d627ab89ac7853d454641ee`; HEAD, Index und getrackter Arbeitsbaum unverändert. |
| K3-A v0.1.1–v0.1.4 und historische Lieferartefakte | Dokumente und Kandidatenbindungen einschließlich gesichertem Rebuild bestätigt: Arbeitsmanifest 28/28, gesicherte Originalbindung 28/28, Build-Verzeichnisse 25/25. |
| TQ01-Plan und TQ01-Paket | Plan-SHA-256 `7cf7d8e29e7d0ae63d2bebac84f5215135181210b5b7be241ccffe2d2356fc8d`; Paketmanifest 7/7. |
| P0- und P0-R01-Berichte und Quellen | Beide Paketmanifeste jeweils 11/11. SHA-256 der Manifeste: P0 `8f080a25191b0c3d4a331abbce6e4a7d9ae72fac63d7e681425e8b3377f00a31`, R01 `2209292de2d3ce74346deb75dd64e8bfdd4116551cdef5ba78b0ff05d03e0b32`. |
| Entwicklungsdiff | Die 50 vorgefundenen ungetrackten Dateien wurden vor und nach Bearbeitung bytegleich verifiziert. Einzige Addition ist dieser Eingangsbefund; keine Änderung an historischen Dateien. |

Keine Installation, Provisionierung, Aktivierung, privilegierte
Systemoperation, Systemkonfigurations- oder Baselineänderung. Kein Netzwerk,
Neustart, dynamischer Ziellauf, Learner-Start, Exploration, Commit, Push,
Merge oder Pilotfreigabe. Keine operative PASS-Entscheidung.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
