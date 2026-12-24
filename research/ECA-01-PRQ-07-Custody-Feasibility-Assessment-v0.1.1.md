# ECA-01 – PRQ-07 – Custody Feasibility Assessment v0.1.1

**Disposition: konzeptionell machbar unter Bedingungen; operativ nicht qualifiziert.**
**B+C ist seit dem 24.12.2026 als prospektiver Architektur- und
Entwicklungskandidat ausgewählt.** Genehmigt ist ausschließlich die
konzeptionelle Ausarbeitung von F01–F03. Infrastruktur, tatsächliche
Rollen und Betrieb bleiben ungeprüft und ohne Freigabe. Der vollständige
Wortlaut steht in [Abschnitt 7](#7-owner-entscheidung-vom-24122026).

Für den vorhandenen Prototyp ist **A+C** der Weg mit dem geringsten
Entwicklungsaufwand, sofern eine unabhängige Administration des Linux-Hosts
tatsächlich durchgesetzt werden kann. Für das vorhandene Notebook ist diese
Voraussetzung in der beobachteten Konfiguration nicht nachgewiesen. Soll
der Experiment Operator die administrative Kontrolle über das Notebook
behalten, ist **B+C** die geeignetere Zielarchitektur. Dafür fehlt jedoch
ein freigegebener und qualifizierter Transport. **C allein genügt nicht.**
Das sind die technischen Befunde aus [v0.1.0](ECA-01-PRQ-07-Custody-Feasibility-Assessment-v0.1.0.md);
die separate Kandidatenauswahl ändert diese Befunde nicht.

**PRQ-07 bleibt HOLD; OC01–OC12 bleiben OPEN. PRQ-10 bleibt
`HOLD-NOT-AUTHORIZED`.** Die technische Entwicklungsfreigabe nach RQ01-F02
ist kein Nachweis operativer Verwahrung.

## 1. Grundlage und Abgrenzung

Bewerteter Commit: `06c6337fe3b344206cba65c53823f9234ab4954e`, Git-Tree
`77ef0c3b0c77ab17f6dbab3cba56c2aa6512a990`. `HEAD` stand auf diesem
Commit; `git fsck --full --no-dangling` meldete keine Fehler. Gegenüber
dem technisch qualifizierten Kandidaten `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485`
enthält die Baseline nur den RQ01-F02-Bericht und den PRQ-07-Qualifikationsplan
als Ergänzungen. Code und Tests sind gegenüber diesem Kandidaten unverändert.

Maßgeblich sind der [PRQ-07-Qualifikationsplan](ECA-01-PRQ-07-Independent-Operational-Custody-Qualification-Plan-v0.1.0.md),
das [PRQ-07-Offline-Verfahren](ECA-01-PRQ-07-Offline-Custody-Qualification-Procedure-v0.1.0.md),
der [PRQ-08-Ressourcenvertrag](ECA-01-PRQ-08-Resource-Qualification-v0.1.0.md),
das [PRQ-10-Review](ECA-01-PRQ-10-Final-Pilot-Readiness-Review-v0.1.0.md)
mit seinem [historischen Register](ECA-01-PRQ-10-Readiness-Register-v0.1.0.json)
und die [technische Qualifikation RQ01-F02](ECA-01-RQ01-F02-Prospective-Technical-Baseline-Requalification-v0.1.1.md).
Ergänzend wurden die [Custody-Hardening-Nachweise](ECA-01-Custody-Hardening-PRQ-F01-v0.1.0.md),
der [REL01-Entwurf](ECA-01-REL01-Pilot-Orchestrator-Design-v0.1.0.md)
und der Quellstand gelesen.

Die Bewertung trennt:

- **Technische Machbarkeit:** Was Linux und der Prototyp in den
  dokumentierten Entwicklungsfällen leisten und was noch fehlt.
- **Organisatorische Unabhängigkeit:** Wer Schutzgrenzen tatsächlich
  verwaltet, zurücksetzen oder ersetzen kann. Sie folgt weder aus
  verschiedenen UIDs noch aus getrennten Geräten, falls dieselbe Person
  beide kontrolliert.
- **Operative Qualifikation:** Nachweise aus genehmigten Prüfungen am
  vorgesehenen Ziel, unter den tatsächlichen Rollen und Speichergrenzen,
  unabhängig geprüft. Kein solcher Nachweis wurde hier erhoben.

## 2. Debian-Notebook: lesende Bestandsaufnahme

Geprüft wurden Linux- und Debian-Version, CPU- und RAM-Inventar,
Dateisystemtyp, momentaner Platz-/Inode-Bestand, Prozessmerkmale,
aktive Gruppen aus der lokalen Gruppendatei, Eigentum und effektive
Schreibbarkeit des Entwicklungscodes und des benutzerlokalen
Interpreters sowie Interpreter- und SQLite-Versionen. Keine
Zugriffsversuche auf einen geschützten Store, keine Abfrage über `sudo`,
kein Socket-Aufbau und keine Netzwerkverbindung.

| Bereich | Beobachtung | Schluss für PRQ-07 |
|---|---|---|
| Plattform und Laufzeit | Debian 13.7 (trixie), x86-64, Linux `6.12.122+deb13-amd64`; CPython 3.13.5 und benutzerlokales 3.12.16 mit SQLite 3.46.1. Beide Interpreter stellen die Konstanten für `AF_UNIX` und `SO_PEERCRED` bereit. RQ01-F02 dokumentiert funktionierende lokale Peer- und Replay-Tests und je 129/129 bestandene Entwicklungsregressionstests. | Technische Grundlage für A und für eine spätere Operator-Rolle in B. Keine neue Prüfung von Socket-Zugangsrechten, fremder Zielkonfiguration oder unabhängigen Rollen. |
| Administrativer Kontext | Geprüfte Sitzung mit Nicht-root-EUID und ohne effektive Linux-Capabilities. Die Gruppe `sudo` ist aktiv; die zentrale Policy war nicht lesbar. Keine Prüfung tatsächlich erlaubter privilegierter Befehle. | Ein unprivilegierter Momentzustand belegt keinen dauerhaften Ausschluss von Administration. Die aktive administrative Gruppe ist ein Gegenindiz; der effektive Rechteumfang bleibt ungeklärt. |
| Vertrauenswürdige Software | Checkout, geprüftes Custody-Modul und benutzerlokaler Python-Präfix gehören dem geprüften Benutzer und sind für ihn beschreibbar. | Diese Entwicklungsinstallation ist kein geschützter Custody-Runtime-Pfad. Ein Hash der aktuellen Bytes ersetzt weder unabhängige Installation noch Kontrolle von Importpfaden, Interpreter und Dienstkonfiguration. |
| Speicher und Reserven | Arbeitsbaum auf beschreibbarem ext4, rund 18,96 GiB frei bei 92 % Belegung, ca. 14,82 Mio. freie Inodes. Scratch auf tmpfs mit rund 7,33 GiB und 1,04 Mio. freien Inodes. 4 Kerne / 8 logische CPUs, 15,50 GiB RAM gesamt, rund 11,16 GiB verfügbar. | Momentaufnahme ohne Kapazitäts-, Durabilitäts- oder Stromausfallnachweis. tmpfs ist Scratch, kein dauerhafter Evidenzspeicher. Die ext4-Option `errors=remount-ro` sagt nichts über unabhängige Retention oder physische Stores aus. RQ01 bleibt OPEN. |
| Wiederherstellung und Verwaltung | Keine Bestätigung über Konto-Recovery, Firmware-/Boot-Kontrolle, physische Eingriffsmöglichkeiten, ACLs eines künftigen Custody-Pfads, Snapshots, Backups oder Restore-Berechtigungen erhoben. Kein unabhängiges Archiv oder Latest-Head-Verfahren attestiert. | Keine Aussage, dass solche Systeme oder Rechte fehlen. Für den geprüften Nutzer-/Pfadzustand ist keine operative Eignung von A belegt. |

Die aktive `sudo`-Gruppe allein beweist weder einen bestimmten Root-Zugriff
noch die Identität eines zukünftigen Operators. Umgekehrt beweisen
Nicht-root-EUID und leere effektive Capabilities keine Unabhängigkeit.
Solange die administrativen und physischen Wiederherstellungspfade nicht
nachweislich getrennt sind, darf das Notebook nicht als unabhängige
Verwahrungsumgebung eingeplant werden.

## 3. Vertrauensgrenzen und Architekturvergleich

Der Operator darf seine Arbeitsdaten schreiben und zulässige
Witness-Anfragen stellen. Er darf weder die Witness-DB noch deren
Dienstidentität, Speicher, vertrauenswürdigen Code, Restore oder
Schlüsselverwaltung kontrollieren. Der Custodian kontrolliert die
Verwahrung, darf aber keine Operator-Ergebnisse umschreiben. Die
Latest-Head-/Archivautorität muss für den gemeinsamen Rollback-Fall
außerhalb der Rücksetzbefugnis **beider** liegen. Der unabhängige
operative Reviewer beurteilt Rechte und Nachweise ohne Selbstprüfung.
Owner-Entscheidung und wissenschaftlicher Review bleiben davon getrennt.
Gemeinsame Administration von Backup, Schlüsseln, Account-Recovery,
physischem Zugriff oder Hypervisor ist ebenso relevant wie gemeinsame
Root-Rechte im Gastbetriebssystem.

| Kriterium | A – ein unabhängig administrierter Linux-Host | B – separat administriertes Custody-System | C – unabhängiges Archiv und Latest-Head-Verwahrung |
|---|---|---|---|
| Technische Machbarkeit | Bedingt mit vorhandenem AF_UNIX/`SO_PEERCRED`; keine Host-zu-Host-Erweiterung erforderlich. | Konzeptionell machbar. Kein qualifizierter hostübergreifender Transport im Prototyp. Ein lokaler UID-Nachweis gilt nicht für einen entfernten Host. | Als Ergänzung zu A oder B machbar; kein Ersatz für synchronen Witness-Commit und Ereignis-ACK. |
| Administrative Unabhängigkeit | Operator ohne effektive Rechte an privilegierter Verwaltung, Dienst, Laufzeit, Storage, Backup und Recovery. Ein unabhängiger Host-Administrator bleibt Vertrauensanker für beide lokalen Rollen. | Separates System und getrennte Administration einschließlich Control Plane, Recovery, Storage und Credentials. Gemeinsame Wiederherstellungsautorität würde den Vorteil aufheben. | Archiv- und Head-Autorität außerhalb der Rollback-Befugnis von Operator **und** Witness-Verwaltung. Schreib-/Ersetzungs-/Löschbefugnis von bloßer Lese- und Quarantäne-Restore-Befugnis trennen. |
| Manipulation und Rollback | Erkennt lokale Rücksetzungen relativ zu einem unveränderten Witness. Gemeinsamer Hostschaden, privilegierte Änderungen oder kohärente Rücksetzung gemeinsamer Stände liegen außerhalb dieses Schutzes. | Ein Operator-Host-Rollback setzt den separaten Witness normalerweise nicht zurück. Ein Rücksetzen auch des Witness oder ein Vertrauensbruch dort bleibt ohne C nicht erkennbar. Transportfehler oder unsicherer ACK müssen zum Stopp führen. | Erkennt veraltete zusammenpassende Stände gegenüber einer jüngeren, authentifizierten externen Bestätigung. Ersetzt keine fehlende Bestätigung; die unbestätigte Zeitspanne ist expliziter Restbereich. Ein Archiv dient dem Restore, ein Head allein enthält keine Daten. |
| Technischer und organisatorischer Aufwand | Geringster Transport-Entwicklungsaufwand. Hoher organisatorischer Aufwand, wenn heutige Administratorrechte, Recovery oder physischer Zugriff entzogen oder auf unabhängige Verwaltung übertragen werden müssen. | Höchster Integrationsaufwand: zweites Gerät, unabhängiger Betrieb, gesonderter Transportentwurf, Gegenstellen-Authentisierung, Vertrauensanker und Umgang mit Ausfällen, unklaren oder verlorenen ACKs. | Zusätzliches Medium oder separater Speicher unter unabhängiger Verwaltung, Versionierung, authentifizierte Übergaben, Aufbewahrung, bestätigter Restore in Quarantäne und regelmäßiger Abgleich. Aufwand steigt mit Bestätigungstakt und Wiederherstellungsbedarf. |
| Freigabekriterium für weitere Planung | Nur weiterverfolgen, wenn Administration und Wiederherstellung tatsächlich getrennt werden können. Zweiter Benutzer auf dem heute vom Operator administrierten Rechner genügt nicht. | Vorziehen, wenn der Operator sein System administrieren muss. Erst nach separater Transportgenehmigung und -qualifikation als operative Option bewerten. | Für den gemeinsamen Rollback-Fall bei A und B erforderlich. Als alleinige Custody-Option nicht zulässig. |

Für C sind zwei Nachweise auseinanderzuhalten: eine **authentifizierte
Bestätigung des zuletzt bekannten Zustands** (Store-/Stream- und
Planidentität, Count, Head und Bestätigungsreihenfolge) und ein
**vollständiges archiviertes Datenpaket** mit authentifiziertem
Transfernachweis. Dieses umfasst DB, Receipt, Pending-Zustand,
konsistente SQLite-Sicherung bzw. erforderliche Sidecars, Register,
Plan-/Quell-/Laufzeitbindung, Witness-Nachweis und Fehlerprotokolle.
Die spätere Verfahrensentscheidung muss Bestätigungstakt, maximalen
unbestätigten Zeitraum und verbindliche Stopppunkte festlegen. Vor
Enrollment ist die Ausgangslage zu bestätigen; vor Wiederaufnahme,
Wiederherstellung oder terminaler Einstufung müssen neuester bestätigter
Zustand und Archivbelege tatsächlich geprüft werden. Unbekannte,
widersprüchliche oder veraltete Bestätigung bedeutet HOLD. Restore nur
auf Quarantänekopien, ohne Rückschreiben in Originale oder Hochstufung
einer alten Witness-Replik zum aktuellen Stand. Hashes sind
Integritätsbelege relativ zu einem vertrauenswürdigen Referenzwert;
sie bestätigen weder dessen Ursprung noch Aktualität.

**Ursprüngliche Empfehlung (v0.1.0):** A+C als erste Option für eine gesonderte Designentscheidung
prüfen, weil der lokale Transport bereits implementiert ist. Die
Rechte- und Restore-Trennung ist ein Ausschlusskriterium, kein Nachteil,
der durch niedrige Kosten ausgeglichen werden kann. Falls sie am Notebook
nicht realisierbar ist, das Notebook höchstens als Operator-Host in B+C
einplanen. Vor einer Umsetzung sind eine unabhängige Administration und
der separate Transportentwurf nachzuweisen. Gibt es keine unabhängige
Latest-Head-/Archivautorität, bleibt auch B für dieses Bedrohungsmodell
unzureichend. Diese Empfehlung dokumentiert den Stand vor der separaten
Auswahl von B+C als Entwicklungskandidat.

## 4. Python-Prototyp: vorhandene Unterstützung und Lücken

| Funktion | Vorhanden an der Baseline | Weiterer Bedarf für den operativen Umfang |
|---|---|---|
| Lokaler Transport und Identitätsbindung | [`eca01_custody.py`](../src/babyai/eca01_custody.py#L159) prüft in beiden Richtungen die Peer-UID über `SO_PEERCRED`; der Client prüft zusätzlich die gepinnte Store-ID. Der Stdio-Broker prüft gemeldete UID und Store-ID, bindet diese aber nicht an Kernel-Peer-Credentials. | Geschützte Dienst- und Laufzeitumgebung sowie authentifizierte Erstübergabe und bestätigte tatsächliche Rechte für A. Stdio nur über einen separat qualifizierten vertrauenswürdigen Ausführungspfad. Für B Authentisierung der Gegenstelle, Bindung von Anfrage und ACK sowie Timeout- und Wiederanlaufverhalten separat entwerfen, implementieren und qualifizieren. |
| Preflight und Quellinventar | [`eca01_custody_preflight.py`](../src/babyai/eca01_custody_preflight.py#L41) prüft Dateityp, Besitzer, Modus, Elternpfade, Store-/Socket-Identität und SHA-256 der Python-Dateien. Die Operator-Seite prüft gepinnten Digest, getrennte Nicht-root-UIDs, fehlende Schreibbarkeit und Ersetzbarkeit des Codes sowie verweigerten direkten Store-Zugriff. Nach bestandener Rollen-Vorprüfung fragt sie auch den Witness-Head ab. | Den Digest über eine unabhängige Übergabe authentisieren und durch den Reviewer prüfen lassen. Preflight deckt nicht sämtliche ACLs, privilegierte Gruppen, Account-Recovery, Boot, Firmware, Import-/Servicekonfiguration oder Backup-/Restore-Pfade ab. Er kann keinen unabhängigen Admin nachweisen. Auch ein positiver Preflight ist nur Vorbefund. |
| Monotone Speicherung und Fail-closed | `WitnessStore` hält Stream und Anchor-Historie in einer SQLite-Transaktion mit Compare-and-Swap und `synchronous=FULL`. `AnchoredJournal` verlangt die Bestätigung vor Fortsetzung und hält bei offener Transaktion den Pending-Marker; gleiche Heads überstimmen ihn nicht. Entwicklungsnachweise belegen dies unter getesteten Fehlern, nicht unter tatsächlichem Stromverlust. | Durchsetzung der Speicher- und Prozessgrenze außerhalb des Python-Codes; Rechte auf zulässige Streams/Operationen und Ablaufgrenzen für den gewählten Einsatz bewerten. Ein Witness bestätigt den Fortschritt von Digests, nicht die Ereignissemantik. Keine automatische Wiederaufnahme bei unklarem ACK. |
| Integrität, Latest-Head und exakter Replay | `WitnessStore.audit` prüft die interne Kette; der Vergleich von Witness, Receipt und DB-Metadaten wird in [`diagnose`](../src/babyai/eca01_hardened.py#L194) als Triage getrennt vom [exakten Replay einer SQLite-Kopie](../src/babyai/eca01_hardened.py#L108). Geprüft werden auch Größen und Hashes von Original-DB und Receipt. | Ein extern bestätigter Latest-Head ist nicht implementiert. Die interne Kette eines konsistent älteren Stores kann gültig erscheinen; erforderlich ist ein unabhängiger, authentifizierter Vergleich an den verbindlichen Stopppunkten. Quarantäne-Restore und Replay mit exakter Runtime-/Codebindung müssen getrennt nachgewiesen werden. |
| Archivierung, Restore und ACK | [`archive_verified`](../src/babyai/eca01_resources.py#L113) kopiert lokal DB und Receipt mit Größen-/Hashprüfung. [`archive_proof`](../src/babyai/eca01_orchestrator.py#L82) ist ausdrücklich `local-development-copy-only`; ein ACK bindet diesen lokalen Manifestdigest, keine unabhängige Übernahme. | Vollständigen Drittarchivtransfer inklusive Sidecars bzw. konsistenter Sicherungen und Pending-Zustand, extern bestätigte Übernahme und Aufbewahrung, separaten Quarantäne-Restore und authentifizierten ACK entwerfen. Falls automatisiert: echte Drittbestätigungen mit Terminal-/Wiederaufnahmebedingungen verknüpfen, nicht lokale ACKs umdeuten. |
| Ressourcen und Freigabe | Die PRQ-08-Instrumentierung misst definierte Entwicklungsphasen; lokales Inventar liefert nur Untergrenzen für die Gesamtspitze. REL01 nutzt für das Entwicklungs-CLI Stdio und verweigert Pilotbetrieb. | Gemeinsame Messgrenze für Operator, Witness, Archiv, Transfer, temporäre Sicherungen und gegebenenfalls mehrere Geräte; vollständige Kosten auch fehlgeschlagener Versuche. Keine operative Autorisierungsintegration und keine Freigabe aus der technischen Owner-Entscheidung. |

`head` ist fachlich eine Abfrage, verwendet aber auf der Serverseite
eine SQLite-Verbindung in `mode=rw` mit `BEGIN IMMEDIATE`. Der
Preflight-Operatorpfad würde außerdem einen Socket öffnen. Weder der
Preflight noch `diagnose`, `audit` oder Replay wurden als Ersatz für
die rein passive Notebook-Bestandsaufnahme ausgeführt.

## 5. OC01–OC12: Voraussetzungen und noch fehlende Evidenz

Alle Zeilen bleiben **OPEN**. Abhängigkeiten folgen dem historischen
PRQ-10-Register. Die Beispiele in der mittleren Spalte sind vorhandene
Projektfunktionen oder dokumentierte Entwicklungsnachweise; sie sind
keine erneuten Prüfungen auf dem Notebook und keine operativen Belege.

| ID / Voraussetzung | Technische Unterstützung | Für eine spätere Qualifikation mindestens erforderlich |
|---|---|---|
| OC01 / keine | Prospektive Rollen- und Topologiematrix. | Separater Owner-Entscheid über willige, unabhängige Rollen und Topologie; tatsächliche Zuständigkeiten für OS, Konten, Vertrauensanker, physische Zugriffe und Recovery erfassen; unabhängige Konfliktprüfung. |
| OC02 / OC01 | Zwei Preflight-Berichte, Pinning, lokale Peer-Prüfung. | Genehmigter frischer Test-Witness, unabhängige authentifizierte Übermittlung der Identität und Quellbindung, positive Prüfung unter tatsächlichen Rollen und Abweisung falscher oder fehlender Identität. Für B entsprechendes qualifiziertes Gegenstellenverfahren. |
| OC03 / OC02 | Prüfungen von POSIX-Metadaten, Elternpfaden und direktem Lese-/Schreib-Open. | Reviewer prüft tatsächliche Gruppen, ACLs, Privilegien, Dienst, Interpreter, Importpfade, Backup, Snapshots und Recovery. Operator darf den Store nicht direkt lesen oder schreiben und darf Store, Identität, vertrauenswürdigen Quellpfad oder unabhängiges Archiv nicht ändern, ersetzen oder zurücksetzen. Nachweis der Zugriffsverweigerung nur nach Freigabe auf isolierten Testdateien. |
| OC04 / OC03 | Gebundene Entwicklungsgenesis, Run- und Register-Anchors, ACK vor Fortsetzung und Witness-Kettenaudit. | Genehmigte frische Entwicklungs-IDs und Stores, echte Verwaltungstrennung; beobachtete ACK-Reihenfolge und übereinstimmende Zustände für Run und Register mit unabhängiger Bestätigung. |
| OC05 / OC04 | Entwicklungsnachweise zu Rollback lokaler Artefakte bei unverändertem Witness, falscher Identität und Wiederverwendung. | Getrennte Tests mit Wegwerf-Artefakten auf dem Ziel und Nachweis der Abweisung gegen unabhängig bekannten neuesten Head. Keine Änderung oder stillschweigende Ersetzung von Originalen. |
| OC06 / OC04 | Pending-/Stoppmechanismus, simulierte Fehler vor und nach Commit, einschließlich ACK-Verlust. | Vor lokalem Commit, nach DB-Commit vor Receipt, vor Witness-Commit und nach Witness-Commit vor ACK gezielt auf freigegebenen Fixtures prüfen; genaue Vor-/Nachbestände und verbleibende Unsicherheit erfassen. |
| OC07 / OC04 | Stopp bei ungültiger/fehlender Witness-Antwort; REL01 prüft simulierte lokale Archiv-ACKs. | Ausfall echter Witness-, Archiv- und Bestätigungswege unter genehmigten Grenzen prüfen; weder stiller Retry noch Wiederaufnahme oder terminale Einstufung ohne Nachweis. |
| OC08 / OC04 | Interner Kettenaudit; dokumentierte Neustart-Funktion und bekannte Grenze beim gemeinsamen Rollback. | Neustart mit unabhängig bestätigter neuester Identität/Head nachweisen; separat genehmigte veraltete Witness-Wiederherstellung trotz kohärenter lokaler Belege abweisen. |
| OC09 / OC04, OC08 | Lokaler Byte-/Manifestvergleich und Replay auf SQLite-Kopie. | Unabhängig verwaltetes vollständiges Archivpaket, authentifizierte Übernahme, Quarantäne-Restore, exakter Replay und Abgleich mit neuestem unabhängig bekanntem Zustand. |
| OC10 / OC04 | Transaktions- und Prozessfehler sind technisch simuliert; keine physische Zusage. | Sicherer, isolierter, speicherspezifischer Störfallnachweis mit vorab genehmigter Methode. Kein Eingriff an einem produktiven oder gemeinsamen Store; ohne sichere Methode OPEN. |
| OC11 / OC05–OC10 | Triage und konservativer Stopp; keine Reparaturautomatik. | Unabhängiger Reviewer genehmigt Reconciliation, Verbleib und Disposition aller Fälle sowie Retention, Zugriff, Löschung und Wiederherstellungspolitik. Pending-Marker und Originalbelege bei Unsicherheit erhalten. |
| OC12 / RQ07 | PRQ-08-Messschema und lokaler Entwicklungsrunner als Ausgangspunkt. | Unabhängige Bestätigung vollständiger Zielmessungen, Archiv-/Restore-Kosten, gemeinsamer Speicher- und Zeitgrenzen und der genehmigten Caps; auch fehlgeschlagene Versuche vollständig belegen. |

## 6. Entscheidungsreife und empfohlene Reihenfolge

Die Entscheidung über die prospektive Ausarbeitung ist zugunsten von B+C
gefallen. Für eine spätere Infrastruktur- oder Betriebsentscheidung
braucht der Owner eine
Privilegien- und Wiederherstellungsmatrix mit bestätigten Rollenübernahmen
und offengelegten Konflikten, den Schutzumfang der Runtime, unabhängige
Latest-Head-/Archivautoritäten, authentifizierte Übergabe- und
Aufbewahrungsregeln, einen maximalen Bestätigungsabstand und
explizite Stopppunkte. Diese Angaben wurden nicht erhoben oder festgelegt.

Eine spätere separate Genehmigung der tatsächlichen Topologie und Rollen
geht OC01→OC02→OC03 voraus. Erst danach wären separat genehmigte
Entwicklungsprüfungen mit Wegwerf-Artefakten ab OC04 möglich; OC09 folgt auf OC08,
OC11 auf OC05–OC10. Bei unklaren Rechten, unbekanntem Latest-Head oder
fehlenden ACKs nicht fortfahren. Für PRQ-08 bleibt RQ01 eigenständig;
**RQ02 verlangt RQ01 und OC01–OC11, nicht OC12**. Auf RQ02 und die
einschlägigen REL02-Voraussetzungen folgen erst zukünftig separat
genehmigte Vollhorizont-Entwicklungsproben. RQ07 stützt sich auf RQ04–RQ06,
SQ03 und REL02; erst darauf kann OC12 unabhängig bestätigt werden. Es
wurden weder Ressourcen-Caps noch ein wissenschaftlicher Vertrag
abgeleitet. Momentaufnahmen und frühere lokale Entwicklungsmessungen
ersetzen keine Messung des finalen gemeinsamen Ressourcenbereichs.

Ein späterer Nachweis muss Rollen, Runtime, Code, Speicher, Store- und
Planbindung sowie Review und Disposition an den exakten Zielstand
binden. Dieses Assessment ändert weder historische Nachweise noch
PRQ-05 Seed Freeze v2. Keine operative Prüfung, keine Provisionierung,
keine Custodian-Ernennung, keine Gate-Schließung und keine Pilotfreigabe.
**PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**

## 7. Owner-Entscheidung vom 24.12.2026

> Ich genehmige B+C als prospektiven Architektur- und Entwicklungskandidaten für PRQ-07.
>
> Ich genehmige zunächst ausschließlich die konzeptionelle Ausarbeitung von PRQ-07-F01, F02 und F03.
>
> Keine Infrastrukturentscheidung, keine Netzwerkbereitstellung, keine Änderung der qualifizierten technischen Baseline, keine Custodian-Ernennung, keine operative Freigabe und kein Pilotlauf.
>
> OC01–OC12 bleiben OPEN.
>
> PRQ-10 bleibt HOLD-NOT-AUTHORIZED.
>
> htb

Diese Entscheidung ist von der technischen Entwicklungsfreigabe nach
RQ01-F02 getrennt. Sie bestimmt, welche Architektur ausgearbeitet wird,
und schließt weder OC01 noch eine andere Verpflichtung. Die früheren
Notebook-, Vergleichs- und Prototypbefunde gelten unverändert.

- [PRQ-07-F01: Authenticated Custody Transport](ECA-01-PRQ-07-F01-Authenticated-Custody-Transport-Design-v0.1.0.md)
- [PRQ-07-F02: Independent Latest-Head Authority](ECA-01-PRQ-07-F02-Independent-Latest-Head-Authority-Design-v0.1.0.md)
- [PRQ-07-F03: Independent Archive and Restore](ECA-01-PRQ-07-F03-Independent-Archive-and-Restore-Design-v0.1.0.md)
- [Architekturübergreifende Konsistenzprüfung](ECA-01-PRQ-07-BC-Custody-Architecture-Consistency-Review-v0.1.0.md)
