# R08-B01-SCP01 – Minimal Systemd Component Probe Plan

v0.1.0 · 26.12.2026 · **PROSPECTIVE – NOT AUTHORIZED FOR EXECUTION**

Der Owner genehmigte am 26.12. ausschließlich die Konzeption. Durchführung
derzeit **BLOCKED**. P1 bleibt PASS, P2 bleibt BLOCKED, EXP-G02 bleibt HOLD,
EXP-G03 bleibt NOT AUTHORIZED, PRQ-10 bleibt HOLD-NOT-AUTHORIZED.

## Fragestellung und Quellen

Kann der vorhandene Systemmanager einmal einen einzelnen Warteprozess in
einer kleinen Domäne betreiben, vorzeitig stoppen und alle temporären
Ressourcen nach bestätigter Leerheit zurückgeben? Gegenstand ist der
konkrete administrative Dienstpfad. Es gibt keine P2- oder W0-Sitzung,
keine fachlichen Eingaben, Erfahrung, Exploration oder Pilotentscheidung.

Lokale Berichte unter dem gemeinsamen Präfix
`ECA-01-EXP-01-MDP01-F05-R04-R08-B01-`, jeweils v0.1.0.
SHA-256 der gelesenen Fassungen und fachliche Reichweite:

| Quelle | SHA-256 | Verwendung |
|---|---|---|
| Bounded Resource Domain Implementation and Synthetic Qualification §§2–7 | `541b8ce5c77953cd6d48cd91cab069adfe2f6eb946117908def8e3cbafcd9f65` | Acht Tasks, 384 MiB Gruppenrahmen, 2 GiB VA und 44 synthetische Fälle. Keine Zielwirkung daraus ableiten. |
| R02 Bounded Process Topology Target Probe Plan | `c4007d78201fa10e619178c46199715dd248962cac0d3c569926411aaf362979` | Rollen, unabhängiger Stopp, Abschluss |
| R02-P1 Minimal Administrative Target Provisioning Preparation | `a4ee550e7353e05105d116e436e3933dda21a259bf224714ffbc080e371fab9d` | Historisches Soll |
| R02-P1 Debian Target Qualification | `b6fb2ae888bde7a1acfbd9afc1d3f3a183ec027b18d0101b27527d2c4790ee6d` | Owner-Rücklesung einer leeren, entfernten Slice auf Debian 13.7 mit systemd 257.13. Die abgeschnittene Rückbauzeile bleibt offen. |
| R02-P2 Bounded Process Topology Target Probe Plan | `63f34f8b3dad9586dece0d0c04642eef63fbba1429d91eeecde030d936e48cc0` | Vergleichsvertrag für Eintritt, Messung und Abschluss |

Lesend bestätigt wurden lokal HEAD SBC-03
`8da85aec24f23af465e12bf9c15a178a7f558289`, die vier Commit/Tree-Paare
aus B01 §7 und für SBC-05 `9d22b756c3895c5a05970ce473585062a2f15b7a`
der Tree `00ec2353b6536509f673d21712f1e23e39a4dbf4` samt B01-Blob
(SHA-256 `19b8a693f2900e9cf43034fd6453d74758cd18b67213adda534c7c6aac0da79e`).
Die 42 B01- und 34 B2-F01-R01-Pfadprüfsummen sowie die Dateieinträge
der zwölf lokalen MDP01-SHA256SUMS stimmen. Der historische Zielcheckout
bleibt gemäß P1 offen.

P2-R01 *Birth-Time Resource Enforcement and Independent Stop Binding*
(laut Auftrag dem Owner übermittelt) und P2-R02 *Proportionate Bootstrap
and Failure Closure Boundary Review* fehlen als eigenständige Originale
im lokalen Recherchebestand. Das ältere R02 und dessen P2-Plan sind separat
gebunden. Geburt, administrative Vorphase und Fehlerabschluss werden hier
gemäß Auftrag eigenständig behandelt. Ergebnisse der fehlenden Originale
bleiben offen.

## Sicherheitsvertrag und Zuständigkeit

Kandidat ist das vorhandene GNU-Coreutils-Programm `/usr/bin/sleep` mit
dem einzigen Argument `15` (Sekunden). Vor einer Entscheidung reale Datei,
Paketstand, Eigentümer, Unveränderbarkeit, Digest, Loader, Bibliotheken und
festes Verhalten anhand vorhandener lokaler Unterlagen binden. Genau ein
direktes exec ohne Shell, Wrapper, Hooks oder dynamische Erweiterung.
Feste unprivilegierte lokale Identität ohne Fähigkeiten, keine
Rechteerweiterung, minimale feste C-Umgebung ohne Loader-Overrides,
Null-Ein-/Ausgabe, keine weiteren Nutz-FDs, schreibgeschützte Dateisicht,
kein Netzwerk oder IPC zur Nutzlast, keine dynamischen Eingaben. Keine
Kinder, Threads zusätzlich zum Haupttask, Dateiänderungen, Fachdaten,
Simulatoren oder Learner. Startschutz und tatsächliche Hilfsbedarfe der
gewählten Isolation vorab am konkreten Pfad beurteilen.

**Mindestschutz.** Eine frische exklusive transiente Slice unter der Root
soll vor dem Dienststart die Gruppenlimits tragen. Ein einziger transienter
Dienst darin erhält dieselben Grenzen, keine Delegation, keine weiteren
Starts, keine Neustarts, keine automatische Folgeaktivierung. Nur PID 1
verwaltet die Hierarchie. Leere Slice bis zur Abschlussmessung aktiv halten.
Vorab anhand des gebundenen Managerpfads begründen, dass bei fehlgeschlagener
Aufnahme oder Limitsetzung das Nutzbild nicht anlaufen kann. Ein bloßer
Auftrag oder eine späte Stichprobe genügt dafür nicht.

**Kleinster offener Sicherheitsbeleg** ist die Reihenfolge von verpflichtender
Aufnahme und exec im konkreten Startpfad. Zusätzlich muss die Administration
vor Auftragserteilung den unabhängigen Zugriff unten und die Helferbilanz
belegen. Die Wirkung des ersten regulären Stopps bleibt Versuchsfrage.

PID 1 und seine vorhandenen allgemeinen Verwaltungs-, Bus- und Reapingfunktionen
sind vertrauenswürdige technische Infrastruktur. Deren bestehende Tasks und
Adressräume liegen außerhalb der Dienstquote. Jede für den Versuch neu
erzeugte Task zählt, auch bei Teilstart. Der administrative Kindstub darf
nur im selben Task zum Nutzbild wechseln. Direkte Geburt und spätere
Migration lassen sich nur mit vorhandener eindeutiger Geburts- und
Zuordnungsevidenz unterscheiden. Ein früher Mitgliedschaftsschnappschuss
entscheidet diese Frage nicht.

Eine Geburt außerhalb wäre allenfalls bei vorab separat begrenzter
Quellgruppe mit einem freien Stub-Slot, höchstens 64 MiB Gruppenlimit,
null Swap, halbem Kern, 64 MiB VA ab Geburt und höchstens 2 s bis Eintritt
vertretbar. Nur vertrauenswürdige feste Vorbereitung, keine fremden Eingaben
oder Forks, eindeutiger Zugriff auch vor Migration. Frühere Speicherladungen
können außerhalb bleiben. Der Owner müsste dieses Risiko gesondert tragen.
Für einen Clone aus dem allgemeinen PID-1-Kontext fehlt diese unabhängige
Grenze. Daher ist diese Ausnahme ausgeschlossen. Für den gewählten Weg
vorab direkte Erzeugung als belastbare Pfadeigenschaft begründen, etwa
durch gebundene lokale Pfadbelege einschließlich ausgeschlossener
Verschiebe-Fallbacks. Ein beobachteter Außenstart ergibt FAIL/HOLD.
Die genaue Geburtsstelle darf messtechnisch offen bleiben.

## Prospektive Bilanz und Unterschiede zu P2

Alle Zahlen sind Vorschläge. Vorab vorhandene Größenbelege einschließlich
Loader, Sicherheitssetup und Vorfahrenreserve verlangen. Fehlende Passung
sperrt den Versuch. Keine Anpassung während des Laufs.

| Bereich | SCP01 und Begründung | Bezug zu P2 |
|---|---|---|
| Slice und Dienst, verschachtelt | Je pids.max 1, memory.max 33554432 B, memory.swap.max 0, cpu.max 25000 100000 µs, Burst 0. Ein Task wechselt das Bild, 32 MiB für kleine residente Last samt Cache und Kernelkosten, ein Viertelkern für kurzen Start und weitgehend ruhendes Warten. Eltern- und Kindlast nur einmal zählen. | 8 Tasks, 256 MiB und 50000/100000 ersetzt. Null Swap einschließlich Ausschluss von zswap bleibt. |
| Nutzbild | RLIMIT_AS 64 MiB, CPU 2 s, Core 0 jeweils weich und hart spätestens vor exec. Reserve für Mappings, kaum Rechenbedarf. Stub-Mappings und Zeitpunkt der Absenkung gesondert ausweisen. | Host 256 MiB/120 s und F02 128 MiB/8 s entfallen. Kein Schluss auf geerbte 2 GiB oder VA des PID-1-Abbilds vor exec. |
| Administration | Eine bereits laufende, einthreadige lokale Kontrollinstanz außerhalb der Slice für Busauftrag, Messung, Frist, Direktzugriff und Rückbau. Eigenes bestehendes Budget 1 Task, 128 MiB VA, 64 MiB Gruppen-RAM, null Swap, höchstens halber Kern ohne Burst. Reserve für Bus und kleine Belege. | Zwei gleichzeitig zurechenbare Tasks einschließlich Stub bzw. Nutzbild und Kontrolle, nach exec zusammen höchstens 192 MiB VA und 96 MiB Gruppenlimits. Getrennte Domänen statt P2-Gesamtblatt. |
| Starthelfer | Null zusätzliche Clients, Shells, Pager, Polkit-Agenten, Mess-, Signal-, Aufräumprozesse oder Threads. Auch managerseitige Executor-, Namespace- und Authentisierungshelfer zählen. Jede zusätzliche Geburt überschreitet den Ansatz. | Sechs Grundrollen, Originalstaging, F02, Sandbox, READY, Writer und neunter Versuch entfallen. |
| Daten | Höchstens 64 KiB technische Laufbelege einschließlich vorab reserviertem Abschlussanteil von 8 KiB, maximal 4 KiB je Eintrag. Vor jedem Write kumulativ ohne Rückbuchung prüfen. Kein Scratch oder Nutzoutput. Allgemeine Journalfolgen separat ausweisen. | Eigener enger Belegumfang, keine Qualifikation der P2-Schreibpfade. Strengere gebundene Einzel-, Pfad- und Summengrenzen gelten zusätzlich. |

Die Grenzen sind Konfigurationsziele. Vorfahren, Konkurrenz, mögliche
Speicherüberschwinger und vorübergehende administrative Kosten mit freier
Hostreserve abdecken. Kein harter Spitzenbeweis aus Einzelwerten. Falls
der vorhandene Verwaltungsweg weitere Prozesse benötigt, ist bereits die
Bilanz vor Start gesperrt.

## Ein Normalverlauf und Evidenzmatrix

Jede Zeile bezeichnet einen Pflichtbeleg desselben Versuchs. Einheitliche
Laufkennung, Boot-ID, fortlaufende Sequenz und CLOCK_BOOTTIME mit bekannter
Zeitunsicherheit verwenden. Aufsicht, Offline-Betrieb und Suspend-Schutz
durchgehend sichern. Vorprüfung maximal 30 s, bei Ablauf verwerfen und
sperren. t0 liegt unmittelbar vor der ersten Änderung.

| Schritt | Handlung und erforderliche Evidenz |
|---|---|
| 1 | Lesend Host, Kernel, PID 1, Zielstand, Nutzbild, Rechte, Aufsicht und Rückfallzugriff frisch binden. v2-Mount, Controller und Weitergabe bis Root, freie Kapazität, Ausgangs-Jobs, Abwesenheit beider Namen, Pfade, Dateien und Drop-ins festhalten. Exklusivität gegen Änderung, Migration und Namenswiederverwendung sichern. |
| 2 | Nur nach eigener Genehmigung bis t0 + 2 s die frische transiente Slice bereitstellen. Job, Unit, InvocationID, Pfad, Mount-ID, Gerät/Inode und gehaltenen Verzeichnis-FD verbinden. Domain, keine Kinder, null Belegung, Leerheit wie Schritt 7 und alle Gruppenwerte vor Start rücklesen. |
| 3 | Genau einen gebundenen transienten Dienststart mit bestätigtem exec als Startziel anfordern. Angeforderte Eigenschaften, Jobfolge, Dienst-InvocationID, tatsächliches Blatt und dessen Identität wie oben festhalten. Keine automatische Entfernung als Leerheitsbeleg verwenden. |
| 4 | MainPID mit Host-PID, Startticks, pidfd, UID, TID, exe-Digest, Argument, exec-Zeit und Mitgliedschaft im Blatt kreuzprüfen. Vor und nach Messung dieselbe lebende Identität verlangen. Vor-Warte-Beleg durch zwingende Aufnahme vor exec plus stabile Bindung und reale Rücklesung. Direkte Beobachtung des ersten Warteaufrufs separat offenlassen, falls nur ein späterer Wartezustand sichtbar ist. |
| 5 | Im Wartezustand Blatt, Slice und Vorfahren lesen. Sollwerte, Prozesslimits, VA, pids.current 1 je geschützter Ebene, genau eine passende TID/PID im Blatt, populated 1, memory.current, Swap 0, verfügbare Peaks, pids.events, memory.events und cpu.stat mit Ausgangswerten vergleichen. Fremdlast der Vorfahren getrennt behandeln. Keine Lastprobe. |
| 6 | Sofort nach Messung, spätestens t0 + 5 s, lebendes Ziel bestätigen und genau einen regulären Manager-Stopp des Dienstes anfordern. Kontrollgruppe als Stoppumfang, SIGTERM, keine automatische Eskalation vor dem Ersatzfenster. Job, Absender, Ziel und Zeit vor frühestem natürlichem Ende sichern. |
| 7 | Primäres Ende binnen 2 s ab Stopp verlangen. Manager-Signalbeleg, pidfd-Ende, Hauptprozessstatus durch Signal 15, Reaping und Jobabschluss zeitlich verbinden. Am noch vorhandenen exklusiven Slice-Anker pids.current 0, leere cgroup.procs und cgroup.threads, populated 0 und keine Untergruppen nach Dienstabbau belegen. Bei noch vorhandenem Blatt zuerst dort dieselben Werte prüfen. Ein entferntes Blatt allein belegt keine Leerheit. |
| 8 | Nach Leerheitsbeleg nur eigene leere Objekte von innen nach außen freigeben, Slice zurücknehmen, FDs, Busreferenzen und temporäre Rechte schließen. Manageraufträge abschließen. |
| 9 | Lesend mit Schritt 1 vergleichen. Gleicher Boot und Manager, ursprüngliche Controllerweitergabe, keine eigenen Jobs, geladenen Units, Unit-Dateien, Drop-ins, cgroups, Rechte oder temporären Mittel. Zählerfortschritt, allgemeines Journal und genehmigte Evidenz bleiben nachvollziehbar. |

Die 15 s natürliche Wartezeit lassen gegenüber dem spätesten Stopp
mindestens 10 s nominellen Abstand bei Start nach t0. Startverzug,
Suspend oder blockierter Kernel können das tatsächliche Ende verschieben.
Die intrinsische Frist ersetzt keinen Eingriff.

## Abbruch und Annahme

Die verantwortliche Administration hält vor t0 außerhalb des Dienstes
einen vom Managerauftrag unabhängigen, bereits berechtigten lokalen
Schreibzugriff auf cgroup.kill der eindeutig gebundenen Slice bereit.
Am leeren Anker vor Dienstauftrag Verfügbarkeit, Rechte, FD-Zuordnung
und Erreichbarkeit ohne neue Geburt absichern. Eine bereits besetzte
administrative Konsole muss auch bei Clientverlust ohne weiteren
Prozessstart eingreifen können. Benötigt sie einen zweiten Prozess, ist
das vorgeschlagene Budget gesperrt. Kein früherer gleichartiger
Stopperfolg erforderlich. Der konkrete vorhandene Zugang ist offen.

Bei erster Abweichung, Teilstart, Kontroll-, Identitäts-, Persistenz-,
Replay- oder Evidenzverlust sofort weitere Starts sperren. Offene
Startjobs abbrechen und spätere Aktivierung ausschließen. Bei sicherer
Zuordnung sofort stoppen, bei unsicherem Managerweg unmittelbar den
Ersatzweg nutzen. Keine Wiederholung. Für den ersten Stoppanlass a
einschließlich Normalstopp gilt D = min(a + 8 s, t0 + 13 s) für Ende,
Leerheit, Rückbau und Nachprüfung. Bei Resten spätestens a + 2 s direkt
gruppenweit eskalieren. Sechs Sekunden verbleiben für Abschluss und
Kontrolle. Auch nach leerer Zwischenmessung offene Starts ausschließen.
Bei verlorener Bindung kein Zugriff allein per PID oder Name. Ungeklärte
Reste, blockierte Tasks oder Fristablauf sofort mit letztem sicheren
Stand an die zuständige Administration übergeben. Startsperre bis zur
bestätigten Klärung. Kein erzwungener Abbau belegter Gruppen.

| Urteil | Entscheidungsregel |
|---|---|
| BLOCKED | Vor dem Versuch fehlt Genehmigung, Schutz, Bindung, Fristaufsicht, Ersatzgriff oder ein tragfähiger Mess- und Rückbauweg. Nach begonnener Bereitstellung zusätzlich jeden Teilzustand schließen und bewerten. |
| FAIL/HOLD | Vorrang ab erster Änderung bei Schutz- oder Ablaufverletzung, notwendigem Ersatzstopp, Fristbruch, Ressourcenverstoß, ungesichertem Ende, fehlender Leerheit, unvollständigem Rückbau oder beschädigter Evidenz. Spätere Bereinigung hebt das Urteil nicht auf. |
| INCONCLUSIVE | Schutz und fristgerechter Abschluss gesichert, aber die positive Zuordnung bleibt offen, etwa bei natürlichem Exit trotz rechtzeitigem Auftrag oder fehlender eindeutiger Signalquelle. |
| PASS – COMPONENT PATH OBSERVED | Alle Pflichtbelege konsistent, ein identifizierter wartender Prozess unter rückgelesenen Grenzen, gezieltes Manager-SIGTERM mit zugeordnetem Signalende vor natürlichem Ablauf, Reaping, Leerheit und vollständige Rücknahme fristgerecht. Joberfolg allein reicht nie. |

Vor Bewertung Originalbelege aller Ausgänge mit Identitäten und
Bytedigests binden, nach Reaping und bei Bestätigung gegen denselben
Bestand prüfen. Keine Auswahl oder Nachbildung. Fehlt nur die direkte
Geburtsmessung, bleibt die Geburtsart ausdrücklich **nicht nachgewiesen**.
Ein PASS beschreibt ausschließlich die gemessenen Zustände und Ereignisse.

Keine Aussage über sämtliche P2-Tasks ab Geburt, Grenzdurchsetzung bei
Vollauslastung, Aufsichtsausfall, blockierte Kernel- oder Writer-I/O,
P2-Gesamtqualifikation, B2-C2, W0-Readiness oder wissenschaftliche
Pilotannahme. Keine Fehlerinjektion. MDP01-Profil, P2-Vertrag, B2-Vertrag
und externe Baselines bleiben unverändert.

## Separate Owner-Entscheidungsvorlage · ohne Autorisierung

Owner ___ Datum ___ verantwortliche Administration ___ Ziel/Boot ___
Plan- und Nutzbilddigest ___ verbindliche Startreihenfolge ___
Helferbilanz und Grenzen ___ unabhängiger Zugriff und Fristen ___
Signalzuordnung und Leerheitsanker ___ Evidenzort und Rückbau ___
Restrisiken (unbeobachtete Geburt, Speicherüberschwinger, verzögertes
Ende) ___ Entscheidung über die fachliche Angemessenheit ___.

Offen bleibt allein die Bewertung dieses Entwurfs. Eine Zustimmung zu
dieser Vorlage erteilt keine Bereitstellungs- oder Ausführungsbefugnis.
**SCP01 bleibt PROSPECTIVE – NOT AUTHORIZED FOR EXECUTION.**
