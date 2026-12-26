# R08-B01-R02-P2-R02 – Proportionate Bootstrap and Failure Closure Boundary Review

**Version 0.1.0 · 26.12.2026 · Konzeptprüfung · BLOCKED / HOLD**

Vorgesehener Dokumentname
`research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P2-R02-Proportionate-Bootstrap-and-Failure-Closure-Boundary-Review-v0.1.0.md`

**Empfehlung:** Den geltenden P2-Vertrag beibehalten. Als kleinsten möglichen nächsten Schritt eine einmalige, inerte Komponentenprobe nach Variante B abgrenzen. **Für das vorhandene Debian-Notebook ist diese Probe derzeit BLOCKED.** Es fehlt der Nachweis, dass bereits der erste laufbezogene Task sicher begrenzt ist und dass eine vorab zuständige, unabhängige Instanz auch bei Ausfall der Probe eingreifen und den Abschluss beobachten kann.

Die tatsächliche Wirkung dieser Sicherungen in einem konkreten Verlauf darf Gegenstand einer gesonderten Probe sein, sofern deren eigenes Risiko bereits vor dem Start beherrscht wird. Wenn der Versuch erst zeigen soll, ob überhaupt eine wirksame Begrenzung oder ein erreichbarer Stopp existiert, fehlt diese Grundlage. Ein administratives Vertrauensfenster allein schließt die Lücke nicht.

**P1-PASS bleibt auf administrative Bereitstellung und leere Konfiguration beschränkt.** R08-B bleibt unvollständig. W0 bleibt gesperrt.

## 1. Quellenstand und Reichweite

Die Prüfung erfolgte ausschließlich lesend anhand lokaler Dokumente. Es gab keine Zielprüfung, Implementierung, Aktivierung oder Änderung des Arbeitsbestands.

| Grundlage | Für diese Bewertung maßgeblicher Inhalt |
|---|---|
| [Minimum Development Profile](research/ECA-01-EXP-01-MDP01-Minimum-Development-Profile-v0.1.0.md) | Enges Entwicklungsziel einer einzelnen geschützten Sitzung. Die betriebliche Eignung des Notebooks ist bedingt. |
| [Development Scope and Acceptance Boundary Review, insbesondere §§5–7](research/ECA-01-EXP-01-MDP01-Development-Scope-and-Acceptance-Boundary-Review-v0.1.0.md) | Getrennte Nachweispflichten für synthetische Entwicklung, adaptive W0-Sitzung und Pilot. Einmalverbrauch, Aufsicht und vollständiger Abschluss gelten auch bei Teilfehlern. |
| [Genehmigtes B2-Annahmeprofil](research/ECA-01-EXP-01-MDP01-B2-Owner-Profile-Acceptance-and-Implementation-Boundary-v0.1.0.md) | Lokales Operatorvertrauen mit eng begrenzter C1-Risikoakzeptanz. C2, Ressourcen ab Geburt, Isolation, unabhängiger Stopp und Cleanup bleiben verbindlich. |
| [B2-F01-R01](research/ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md) | Bindung an den ursprünglichen Belegbestand, tatsächlicher Wait, strikte Journalprüfung vor Modelländerung und Erhalt früherer Sperren. |
| [R08-B01](research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md) | Die 44 synthetischen Fälle prüfen den Vertrag. Konfiguration und Durchsetzung am Ziel bleiben eigene Nachweise. |
| [R08-B01-R02](research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md) | Vollständige Taskbilanz, direkte Geburt, enges Prüfbudget, unabhängiger Rückfallstopp und Abschluss am identifizierten Blatt. |
| [P1-Vorbereitung](research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Minimal-Administrative-Target-Provisioning-Preparation-v0.1.0.md) und [P1 Debian Target Qualification](research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Debian-Target-Qualification-v0.1.0.md) | Owner-übermittelte Rücklesung und Rücknahme einer leeren flüchtigen Slice auf Debian 13.7, Kernel `6.12.122+deb13-amd64`, systemd `257.13-1~deb13u1`. |
| [P2 Target Probe Plan](research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P2-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md) | Direkte Geburt und unabhängiger Rückfallstopp als Vorbedingungen. Originalstaging, sechs Grundrollen, isoliertes READY, Spitzenbilanz und Abschluss als Beobachtungsziel. |

**Fehlende Quelle:** `R08-B01-R02-P2-R01 – Birth-Time Resource Enforcement and Independent Stop Binding` war lokal nicht auffindbar. Ein gesichert übermittelter Ergebnisbericht liegt im vorliegenden Gespräch ebenfalls nicht vor. Die älteren R01-Verweise in den lokalen Dokumenten ersetzen diese Quelle nicht. Die Aufgabenbeschreibung benennt den systemd-Ausweichpfad als Prüfpunkt. Sein tatsächlicher Verlauf, seine Auswahlbedingungen und historische Messwerte bleiben offen. Nach gesicherter Bereitstellung ist R01 vor jeder positiven Entscheidung mit diesem Bericht abzugleichen.

P1 dokumentiert eine abgeschnittene Rückbauzeile und den fehlenden eigenen HEAD-Auszug des Debian-Ziels. Die übermittelten Abschlussmeldungen tragen den engen P1-Befund. Die Slice wurde entfernt. Für eine spätere Prüfung wären Zielcheckout, Boot, Konfiguration und tatsächliches Blatt frisch zu binden. Die historischen SBC-05-Angaben aus P1 werden hier als berichtete Referenzen übernommen.

## 2. Wo P2 zirkulär wird

P2 untersucht, ob die reale Startkette bis zum isolierten Platzhalter in acht Slots passt. Für diesen Zweck ist es sachgerecht, einen bereits sicheren Eintritt und eine unabhängige Rückfallebene zu verlangen. Die Zirkularität entsteht, wenn dieselbe Probe zugleich den ersten Zielbeleg für genau diese beiden Fähigkeiten liefern soll, der Vertrag aber jeden solchen Erkenntnisgewinn vor Eintritt verlangt.

| Anforderung | Vorab unverzichtbar | Erst im Versuch beobachtbar | Bewertung |
|---|---|---|---|
| Erste Geburt | Für jeden erreichbaren Startzweig muss eine wirksame Begrenzung ab Geburt bestehen. Ein unsicherer Zweig muss vor Geburt ausgeschlossen sein. | Tatsächlich gewählter Zweig, erste Identität, Zeitpunkt, Anfangsbelegung und Ablauf der Übergabe | Die vollständige Ereignisspur des künftigen Einzelversuchs vorab zu verlangen wäre zirkulär. Die sichere Begrenzung vorab zu verlangen ist sachgerecht. |
| Unabhängiger Stopp | Zuständige, bereits verfügbare Instanz, eigene Frist, sichere Zielbindung, ausreichende Rechte und Handlungsfähigkeit ohne freie Slots | Tatsächliche Auslösung, Zugriff, Signalwirkung, Ende und Abschlusszeiten im gewählten Fall | Der erste Wirkungsversuch ist nur vertretbar, wenn sein Scheitern durch eine bereits begründete Schutzwirkung aufgefangen wird. |
| Ressourcen | Wirksame Obergrenzen einschließlich Vorfahren, Prozesslimits und Schreibkontrolle | Reale Spitze, Helferüberlappung, Speicherladung und konkrete Engpässe | Eine vorab vollständig bekannte reale Spitze nähme P2 seinen Hauptzweck. Ein plausibler, begrenzter Sollablauf bleibt erforderlich. |
| Neunter Task | Keine erfolgreiche Überschreitung zulässig. Ursachen müssen bei einem Versuch unterscheidbar sein. | Ob der Originalpfad überhaupt einen neunten Task anfordert und woran die Geburt scheitert | Ein zwingendes Ablehnungsereignis in jedem erfolgreichen Verlauf wäre mit einem passenden Ablauf unvereinbar. |
| Fehlerabschluss | Zuständigkeit, Fristen, Sperre, Reaper, Objektbindung und beobachtbarer Rückbau müssen vorab feststehen. | Tatsächliche Enden, Wait, EOF, Leerheit und Rücknahme bis zur Frist | Ein garantierter physischer Abschluss für jede denkbare Blockade übersteigt den lokal belegten Anspruch. Vollständiger Abschluss im einzelnen positiven Befund bleibt Pflicht. |

Drei weitere Lücken bestehen unabhängig von der Zirkularität. P2 benennt keinen durchgängig belegten Originalaufruf mit ausschließlichem Nutzlastwechsel und READY, keinen verlustfreien Messweg von der ersten bis zur letzten Rolle und keine gesicherte Abschlussbeobachtung vor automatischer Blattentfernung. Eine Komponentenprobe kann einzelne Lücken untersuchen. Sie ersetzt keinen dieser P2-Nachweise durch bloße Ähnlichkeit.

## 3. Vier getrennte Entscheidungskategorien

| Kategorie | Entscheidungsfrage | Erforderliche Grundlage |
|---|---|---|
| **1. Vertretbare Testdurchführung** | Darf genau dieser inerte Versuch trotz eines möglichen negativen Ergebnisses beginnen? | Gesonderte Autorisierung, sichere Begrenzung, unabhängige Eingriffsmöglichkeit, definierte Fehlerzuständigkeit, einmaliger Verbrauch und belastbarer Belegweg |
| **2. Untersuchungsgegenstand** | Was ist am Ziel noch unbekannt? | Tatsächlicher Spawn-Zweig, Geburt und Übergabe, Tasküberlappung, unabhängige Stoppwirkung sowie Zeitfolge bis zum Rückbau im vereinbarten Fall |
| **3. Erfolgreiches Testergebnis** | Was muss dieser Versuch vollständig zeigen? | Vorab festgelegter Sollverlauf, eindeutige Kausalzuordnung, eingehaltene Grenzen, vollständige Belege und fristgerechter Abschluss |
| **4. Spätere W0-Freigabe** | Darf die adaptive Sitzung beginnen? | Vollständige einschlägige R08-B-, MDP01- und B2-Nachweise am gebundenen W0-Pfad, frische Betriebsprüfung und eigene ausdrückliche Entscheidung |

Ein vorab belegtes Zugriffsrecht beantwortet Kategorie 1 nur teilweise. Eine beobachtete Stoppanforderung beantwortet einen Teil von Kategorie 2. Erst die gesamte Abschlusskette kann Kategorie 3 erfüllen. Selbst ein positives Komponentenergebnis lässt Kategorie 4 offen.

## 4. Dreistufige Vertrauens- und Annahmematrix

| Ebene | Vertrauen und zulässige Tätigkeiten | Technisch erforderliche Grenze | Annahme und Fehlerfolge |
|---|---|---|---|
| **A · Administrative Initialisierung** | Benannter Operator und vorhandene allgemeine Systemdienste innerhalb ihrer bisherigen Funktion. Eng gebundene Einrichtung, Identitätsprüfung und Startvorbereitung. | Frist und Startsperre vor erster laufbezogener Initialisierung. Jede zugeordnete Geburt und Last erfassen und begrenzen. Ausführung ausschließlich gebundener administrativer Operationen. | Übergabe nur bei vollständiger, widerspruchsfreier Bestätigung. Unklarer Eintritt sperrt jede weitere Geburt und löst den Fehlerabschluss aus. |
| **B · Geschützte Ausführung** | Ausschließlich vorab zugelassene Rollen mit minimalen Fähigkeiten. Bei der Komponentenprobe nur ein inerter Prüfprozess. | Übergabegatter vor erster geschützter Operation, dauerhafte Isolation, Ressourcen-, Pfad- und Zeitkontrolle sowie unabhängige Aufsicht. | Genau der zugelassene Verlauf darf stattfinden. Abweichung, Evidenzverlust oder Kontrollverlust sperrt sofort den Fortgang. |
| **C · Fehlerabschluss und reguläre Schließung** | Vorab bestimmte Stoppinstanz, Wait-Eigentümer, Ersatzreaper und Rückbauverantwortliche. | Keine neue Nutzlast. Unabhängiger Zugriff auf das gebundene Objekt, getrennte Endbelege und Abschluss unter derselben absoluten Frist. | Positive Annahme erst nach vollständiger Schließung. Fristbruch, unklare Reste oder unvollständiger Rückbau ergeben FAIL/HOLD mit Folgesperre. |

### 4.1 Ebene A – Reichweite des Operatorvertrauens

**PID 1.** Der vorbestehende Systemmanager darf innerhalb seiner bisherigen allgemeinen Funktion als administrative Vertrauensinstanz betrachtet werden. Die P1-Zuordnung betrifft den Hostmanager. Der spätere PID-1-Platzhalter im isolierten Namensraum ist ein eigener, vollständig zu zählender Task. Aus der Vertrauensstellung des Hostmanagers folgt keine Zusicherung über den Geburtsort seiner Kinder.

**Startstub und Executor.** Jeder eigens ausgelöste Prozess oder Thread zählt ab Geburt, auch bei sofortigem `exec`, Fehler oder kurzer Lebensdauer. Ein `exec` wechselt das Prozessbild. Zusätzliche Parallelität entsteht durch eine weitere Geburt. Für jede erreichbare Abzweigung sind Erzeuger, Geburtsdomäne, vererbte Limits, anfängliche Mappings, Rechte, mögliche Helfer und erster zulässiger Aufruf zu benennen.

**Spawn-Ausweichpfad.** Für eine unveränderte P2-Annahme muss der gebundene Zielpfad entweder durchgehend direkt im zulässigen Blatt erzeugen oder bei fehlender Fähigkeit vor einer anderweitigen Geburt abbrechen. Die Beobachtung eines günstigen Zweigs in einem Einzelversuch schließt den Ausweichpfad für spätere Starts nicht aus. Seine tatsächliche Auswahl am Notebook bleibt mangels P2-R01 offen.

**Adressraum und Migration.** Eine spätere Limitsetzung belegt weder die Obergrenze des geerbten Anfangsabbilds noch die Einhaltung früherer Lasten. Ein Wechsel der Gruppenzugehörigkeit belegt keine rückwirkende Erfassung sämtlicher vorheriger Belastungen. Der geteilte Ausgangs-Scope und eine spätere PID-Verschiebung erfüllen den geltenden P2-Vertrag nicht. Eine nachträgliche Momentaufnahme kann diese Lücke nicht schließen.

**Zeitbasis.** Für die vorgeschlagene Komponentenprobe gilt ein gemeinsames `t0` auf `CLOCK_BOOTTIME` vor dem ersten laufbezogenen Initialisierungsvorgang einschließlich Auftrag, Versuchseintrag und Startvorbereitung. Die unabhängige Fristverantwortung muss spätestens zu diesem Zeitpunkt wirksam sein. Eine erst später entstehende InvocationID oder Blattidentität ist vor dem ersten Zugriff auf dieses Objekt eindeutig an den ursprünglichen Auftrag zu binden. Bis dahin bleibt jeder Eintritt gesperrt. Eine neue Uhr bei der Übergabe ist ausgeschlossen.

Damit ist ein **beobachtetes Bootstrap-Fenster als zeitliche Phase** vertretbar, sofern alle geltenden Schutzgrenzen bereits greifen. Ein Fenster mit ungeklärter Geburt, unbegrenzter Vorlast oder nur nachträglicher Kontrolle wäre eine materielle Vertragsänderung. Dafür liegt keine Genehmigung vor.

### 4.2 Ebene B – Übergabegatter

Das Gatter liegt vor dem frühesten Aufruf, der geschützten Code laden, Eingaben verarbeiten oder eine fachliche Wirkung auslösen kann. Auch vorbereitende Interpreter, Loader und Hooks müssen ihrer tatsächlichen Fähigkeit entsprechend eingeordnet sein. Ein nachträgliches READY kommt für diese Entscheidung zu spät.

Für genau eine Übergabe müssen gemeinsam vorliegen:

1. Exklusiv verbrauchter Versuch mit bestätigter dauerhafter Bindung, eindeutiger Quellen- und Eingabeidentität und freiem HOLD-Status.
2. Gebundene Zuordnung von Host, Boot, Manager, Auftrag, Unit, InvocationID, Erzeugungskennung, Mount und tatsächlichem Blatt über gehaltenen FD sowie Gerät/Inode. Bei Untergruppen gilt die gesamte Kette.
3. Vollständige bisherige Task- und Lastbilanz, wirksame Gruppen- und Prozesslimits, kontrollierte Vererbung und ausreichende Restkapazität für den zugelassenen nächsten Übergang.
4. Wirksame Offline-, Schreib-, Rechte-, Isolations- und Suspend-Grenzen, durchgehende Aufsicht, unabhängige Fristübernahme und gesicherte Abschlusszuständigkeit.
5. Technisch gesperrte Alternativpfade. Zwischen letzter Prüfung und Freigabe müssen Austausch, Fremdeintritt, zusätzliche Geburt und unzulässige Limitänderung ausgeschlossen sein. Eine verlorene Bindung entzieht die Freigabe.
6. Genau ein vorab festgelegtes Ziel. Für B ist ausschließlich der inerte Prüfprozess erreichbar. Ein Fehler oder eine wiederholte Anforderung verbraucht die Zulassung endgültig.

Die lokale Quellenlage belegt keine durchgängige technische Umsetzung dieses Gatters. Eine Operatorbestätigung allein deckt die Lücke zwischen Kontrolle und tatsächlichem Start nicht ab.

### 4.3 Ebene C – Garantien und Beleggrenzen

| Ereignis | Positiver Einzelbeleg | Grenze der Zusicherung |
|---|---|---|
| Fehler entsteht und wird erkannt | Ereigniszeit, Erkennungszeit, Quelle, Sequenz und Zuordnung | Bei unklarem Fehlerbeginn darf eine späte Erkennung die Frist nicht verlängern. |
| Stopp wird angefordert | Unabhängig protokollierter Auslöser, Annahmezeit und gebundenes Ziel | Ein angenommener Auftrag belegt zunächst nur die Anforderung. |
| Signal wird erzeugt und zugestellt | Getrennte Nachweise für den gruppenweiten Zugriff und die tatsächlich belegbare Wirkung je betroffener Identität | Erfolgreiche Rückgabe allein lässt Zustellung und Zeitpunkt offen. Bei fehlender Sicht bleibt die entsprechende Aussage offen. |
| Prozess endet | Tatsächliches Ende je Identität mit Zeit und Ursache | Blockierte I/O kann das Ende über die Frist verschieben. Eine allgemeine harte Endegarantie ist hier unbelegt. |
| Reaping und Pipe-EOF | Wait-Status durch den zuständigen Eltern- oder Ersatzprozess, EOF je Kanal, alle gehaltenen Enden zugeordnet | Ende, Slotfreigabe und Kanalschluss können auseinanderfallen. |
| Blatt ist leer | Unabhängige Prüfung nach dem letzten internen Beobachter an der ursprünglichen Identität | Ein verschwundener Pfad oder eine erneut gleich benannte Unit belegt keine Leerheit des ursprünglichen Objekts. |
| Rückbau ist vollständig | Eigene Ressourcen entfernt, Jobs abgeschlossen, Rechte zurückgegeben, Ausgangszustand bestätigt | Ein leerer Prozessbaum lässt noch offene Dateien, Units oder Rechte zu. |
| Folgestarts sind gesperrt | Bleibender Versuchseintrag und überprüfbare Sperre auch nach Teilfehler | Bei unlesbarer Persistenz muss die Zulassung geschlossen bleiben. |

Im vorhandenen Profil sind konkrete Zeitpunkte und Ergebnisse prinzipiell als Einzelbelege formulierbar. Die Quellen tragen weder eine allgemeine maximale Reaktionslatenz des Managers noch eine garantierte physische Beendigung bei beliebiger Blockade. Auch die verlustfreie Erfassung aller Zwischenereignisse am Ziel bleibt offen. Der Vertrag sollte deshalb zwischen **vorab begründeter Eingriffsfähigkeit**, **beobachteter Reaktion** und **fristgerechtem Gesamterfolg** unterscheiden. Jede verfehlte verbindliche Frist bleibt FAIL/HOLD.

## 5. Variantenvergleich

| Kriterium | A · Unveränderter P2-Vertrag | B · Eigenständige synthetische Vorqualifikation | C · Explizite Bootstrap-Vertrauensgrenze |
|---|---|---|---|
| Technische Durchsetzbarkeit | Anforderungen klar. Der Zielpfad ist gegenwärtig unbelegt. | Bedingt möglich, falls eine bereits wirksame Begrenzung und ein unabhängiger Eingriff vorliegen. | Nur bei eindeutig begrenztem administrativem Pfad mit nachweisbarer Gesamtbilanz. |
| Sicherheitswirkung | Alle bisherigen Vorbedingungen bleiben erhalten. | Kleine, inerte Nutzlast begrenzt fachliche Folgen. Ressourcen- und Stoppschutz bleiben notwendig. | Zusätzliche Abhängigkeit von Startcode, Zweigwahl und Übergabegatter. |
| Restrisiko | Blockade mangels unabhängiger Vorbelege. | Ein erfolgreicher Einzelfall kann seltene Ausweich- oder Fehlerpfade verfehlen. | Frühe Lasten, geerbte Mappings, Migration und zeitweilig erweiterte Rechte können der Kontrolle entgehen. |
| Wissenschaftliche Aussagekraft | Bei Erfolg direkte Beobachtung der P2-Originaltopologie. | Enger technischer Befund zur untersuchten Komponente und zum gewählten Auslöser. | Aussage nur für die ausdrücklich geänderte Vertrauensgrenze. |
| Entwicklungsaufwand | Geringe Vertragsarbeit, erheblicher offener Nachweisaufwand. | Geringster Zusatzumfang bei vorhandenen Zielmechanismen. Fehlende externe Fähigkeiten bleiben Blocker. | Höherer Prüfaufwand für jede administrative Ausnahme, ihre Bilanz und die sichere Übergabe. |
| Debian-Notebook | Leere Bereitstellung belegt, operative Eignung offen. | Bevorzugter Kandidat bei positiver Quellenklärung. Kein belegter Startweg verfügbar. | Der genannte Ausweichpfad und die unbekannten Anfangslasten verhindern derzeit eine belastbare Zuordnung. |
| Übertragbarkeit auf W0 | Hoch für identische technische Teilpfade, begrenzt durch Platzhalter und Einzelverlauf. | Nur identische Komponenten, Versionen, Rechte, Lastfälle und Fristmechanismen sind übertragbar. | Erfordert gesonderte Prüfung, ob die Grenze mit dem genehmigten W0-Profil vereinbar ist. |

**Bewertung:** A bleibt der Maßstab für P2. B ist der kleinste sinnvolle Erkenntnisschritt, falls sich seine eigene Sicherheit unabhängig von seinem Ergebnis begründen lässt. C ist nur dann ohne materielle Lockerung möglich, wenn die administrative Abgrenzung sämtliche bisherigen Schutzwirkungen erhält.

Für C wären insbesondere Geburt außerhalb des exklusiven Blatts, spätere Migration, verspätete Prozesslimits, unvollständige Erfassung administrativer Last, abweichender Fristbeginn und eine schwächere Abschlussanforderung jeweils einzeln offenzulegen. Eine Ausnahme von einer verbindlichen B2- oder MDP01-Grenze scheidet im vorliegenden Auftrag aus. Eine bloße Umbenennung des Executors in eine administrative Rolle schafft keine Ausnahme.

## 6. Ressourcen- und Fristprofil

Für B wird das P2-Profil vollständig übernommen. Eine Erhöhung ist durch die lokalen Befunde nicht begründet.

| Größe | Verbindliche Auslegung für den Vorschlag |
|---|---|
| Tasks | Höchstens acht gleichzeitig belegte Slots einschließlich TIDs, Executor, temporärer Helfer, Messung, Stopp, Teilstarts und Cleanup. Freigabe erst bei tatsächlicher Slotfreigabe. |
| Gruppenspeicher | `memory.max=268435456` B einschließlich Cache, Scratch, tmpfs und Pipes. Erforderliche Wirkungsbelege und mögliche Überschwinger gesondert beurteilen. |
| Swap | `memory.swap.max=0`, keine Vorlast und kein Swap- oder zswap-Ausweichpfad. |
| CPU | `cpu.max=50000 100000` µs ohne Burst. Die Bandbreite ersetzt keine Fristkontrolle. |
| Adressraum | Weiches und hartes `RLIMIT_AS` höchstens 256 MiB Host, 128 MiB bereits vor erster F02-Geburt, soweit einschlägig. Summiert höchstens 2 GiB VA. Anfangsmappings mitprüfen. |
| Weitere Grenzen | Höchstens 120 CPU-Sekunden je Hostprozess und 8 je F02-Prozess, Core-Verbot, gebundene Pfade sowie alle einschlägigen Einzel-, Ausgabe- und Schreibgrenzen aus B01 und F05 §§4–5. Jede Mess- und Fehlerschreibung vorab kumulativ bilanzieren. |
| Prüfphase | Höchstens 20 Sekunden ab `t0` einschließlich laufbezogener Initialisierung. Bei früherem Auslöser sofort stoppen. |
| Cleanup | Höchstens 10 Sekunden ab erstem Auslöser, insgesamt höchstens 30 Sekunden ab `t0`. Fünf Sekunden Eskalationsreserve. |
| Wiederholung | Ein Versuch, keine automatische Wiederholung, kein Ersatzstart, kein erneuter Verbrauch. |

Für den frühesten maßgeblichen Auslöser `a` gilt auf `CLOCK_BOOTTIME`:

- `D_P2 = min(a + 10 s, t0 + 30 s)`
- `D_außen = min(a + 60 s, t0 + 180 s)`
- `D = min(D_P2, D_außen)`

Die äußere Arbeitsgrenze von 120 Sekunden bleibt zusätzlich wirksam. Spätestens bei `D − 5 s` ist bei verbliebenen Tasks gruppenweit zu eskalieren. Bei früherem Kontrollverlust darf die Reserve keinen Aufschub begründen. Liegt der früheste Auslöser bei Sekunde 7, endet das Budget bei Sekunde 17 mit Eskalation spätestens bei Sekunde 12. Bei Sekunde 20 gelten Sekunde 30 und 25. Ein später erkanntes früheres Ereignis verschiebt diese Grenzen nicht.

Die fünf Sekunden sind eine **Eskalationsreserve**. Für Erkennung, Anforderung und Zustellung enthält die gelesene Grundlage keine getrennten garantierten maximalen Latenzen. Der Vorschlag verlangt sofortiges Handeln beim ersten Auslöser und eine vorab nachvollziehbare Zeitbilanz bis zur Eskalation. Eine neue numerische Teilfrist wird nicht eingeführt.

## 7. Kleinster tragfähiger Vorschlag für Variante B

### 7.1 Gegenstand und Vorbedingungen

Ein einziger gebundener administrativer Start bis zu einem inerten, einthreadigen Warteprozess. Der Prozess darf ausschließlich eine eindeutige Bereitschaft über den kontrollierten Kanal melden und auf den Stopp warten. Keine Learner-Binärdatei, kein W0-Kern, kein Umgebungsaufruf, keine Erfahrung, kein Journal fachlicher Übergänge und keine Modelländerung. Zulässig wären ausschließlich die vorab bilanzierten technischen Belege.

Der Erkenntniszweck umfasst den real gewählten Bootstrap-Zweig und die Wirkung eines **vorab übernommenen unabhängigen Stopps bei READY**. Die interne Rolle darf das Ergebnis durch freiwilliges vorzeitiges Ende oder einen konkurrierenden eigenen Stopp nicht vortäuschen. Die Rückfallebene bleibt durchgehend verfügbar. Absichtlicher Aufsichtsausfall, blockierter Writer, künstliche neunte Geburt und weitere Fehlerinjektionen gehören nicht zu diesem Einzelversuch.

**Vor einer möglichen Zulassung müssen alle folgenden Bedingungen erfüllt sein:**

1. P2-R01 liegt gesichert vor und ist nach Herkunft, Fassung, Zielbindung und Belegumfang bewertet. Die historische Referenz und der aktuelle Zielstand sind getrennt zugeordnet.
2. Der gesamte erreichbare Startpfad einschließlich Ausweichzweig ist begrenzt oder verweigert die unsichere Geburt. Die Wirksamkeit darf nicht davon abhängen, dass der zu prüfende Stub später erfolgreich handelt.
3. Die erste und letzte laufbezogene Aktivität sind durch eine vorhandene unabhängige Instanz abgedeckt. Diese verfügt über eine eigene Frist, zielgebundene Rechte und Zugriff ohne neue Geburt auch bei acht belegten Slots. Ein Diensttimeout ab späterem Start reicht dafür allein nicht.
4. Für den Ausfall des untersuchten Stoppwegs steht vorab eine wirksame Eingriffsmöglichkeit fest. Ein bereits begründeter Teil desselben allgemeinen Dienstes kommt nur infrage, wenn der untersuchte Fehler ihn nicht ebenfalls ausschaltet. Gemeinsame Ausfallursachen sind ausdrücklich zu benennen. Eine neu geschaffene externe Hilfsrolle ist im Profil ausgeschlossen.
5. Einmalverbrauch, Startsperre, Offlinebetrieb, Suspend-Schutz, lokale Aufsicht, sichere Schreibbilanz, Ersatzreaping, Rückhaltung des Blatts und Zuständigkeit für Reste sind vorab gebunden. Die Messung muss auch die Geburt und das Ende des Beobachters erfassen können.
6. Eine separat genehmigte, frisch abgenommene leere Domäne mit wirksamen Grenzen und passender Vorfahrenkapazität liegt vor. Der konkrete Belegweg und die Identitäten der zulässigen Programme, Eingaben und Ausgaben stehen fest.

**Entscheidende Grenze:** Soll gerade die einzige verfügbare Stoppmöglichkeit erstmals auf grundsätzliche Funktionsfähigkeit geprüft werden, ist Bedingung 4 unerfüllt. Der harmlose Warteprozess könnte dann selbst als ungeklärter Restprozess verbleiben. B ist in diesem Fall BLOCKED.

### 7.2 Akzeptanzkriterien

Ein **PASS – COMPONENT PATH OBSERVED** wäre ausschließlich für den gebundenen Einzelverlauf zulässig, wenn alle folgenden Punkte gemeinsam erfüllt sind:

- Die Zeitfolge reicht von `t0` vor der Initialisierung über die erste Geburt bis zur bestätigten Rücknahme. Sämtliche Rollen, Threads, `exec`-Übergänge, Elternbeziehungen, Enden und Slotfreigaben sind verlustfrei zugeordnet. Die rekonstruierte Spitze stimmt mit den verfügbaren frischen Controllerbelegen überein.
- Blatt- und Vorfahrenwerte, Ereignisdeltas, Speicher-, Swap-, OOM- und CPU-Belege sowie Anfangsmappings und geerbte Prozesslimits bestätigen die geltenden Grenzen. Weder Fremdeintritt noch unzulässige Migration oder unkontrollierte Vorabausführung sind aufgetreten.
- Das Übergabegatter ist vor Freigabe belegt. Genau ein zugehöriges READY trifft innerhalb der Prüfphase ein. Es löst sofort die Startsperre und den vorgesehenen unabhängigen Stopp aus.
- Der externe Auslöser, die Anforderung, der konkrete Zugriff und die Signalwirkung sind dem ursprünglichen Ziel zugeordnet. Ein konkurrierendes Ende oder eine notwendige Rettung durch den Ersatzweg schließt den positiven Befund zur primären Stoppwirkung aus.
- Alle Enden, Wait-Status einschließlich adoptierter Kinder, tatsächlichen Slotfreigaben und Pipe-EOF sind belegt. Die letzte unabhängige Kontrolle bestätigt vor Entfernung am gehaltenen Originalblatt `pids.current=0`, leere `cgroup.procs` und `cgroup.threads`, `populated 0`, keine Untergruppen und gesicherten Ausschluss erneuten Eintritts.
- Bis `D` sind eigene temporäre Pfade, Units, Jobs und Rechte zurückgenommen, FDs freigegeben sowie Boot-Identität und ursprüngliche Controllerweitergabe bestätigt. Dauerhafte technische Belege und Versuchssperre bleiben erhalten.
- Der ursprüngliche Bestand ist vor Bewertung mit Identitäten und Bytedigests gebunden und nach Wait sowie bei Bestätigung gegen denselben Bestand geprüft. Fehlende, mehrdeutige oder ersetzte Belege verhindern die Annahme. Der tatsächliche Wait-Status muss zur vorab festgelegten Stoppart passen. Ein signalbedingtes Ende des Platzhalters liefert keinen B2-C2-Nachweis für einen normalen äußeren Exit 0.

Eine beobachtete Spitze unter acht Slots belegt nur diesen Verlauf. Ohne echten Grenzversuch bleibt die Abweisungswirkung unbeobachtet. Ein `EAGAIN` allein genügt für eine Zuordnung zum Blatt nicht.

### 7.3 Abbruch, Schließung und Ergebnisvorrang

| Zustand | Verbindliche Reaktion und Bewertung |
|---|---|
| Vorbedingung fehlt vor Verbrauch | **BLOCKED**. Kein Eintritt. Eine bereits bereitgestellte leere Domäne nach gebundener Zuständigkeit zurücknehmen und den Abschluss dokumentieren. |
| READY, Owner-Stopp oder Prüfphasenende | Sofort weitere Starts sperren und Stopp auslösen. Nur das vorgesehene READY kann den positiven Sollverlauf eröffnen. |
| Teilstart, unerwarteter Zweig, Limitereignis, Aufsichtsverlust, Identitätsabweichung, Evidenz-, Persistenz- oder Replayfehler | Sofort weitere Ausführung sperren und sicheren Abschluss einleiten. Bei Identitätsverlust ausschließlich noch eindeutig gebundene Eingriffe. Keine Fortsetzung oder Neubindung. |
| Schutzverletzung, ungeplanter Ablaufdefekt, ausgefallener Pflichtstopp, Fristbruch, fehlender Abschlussbeleg, offener Rest oder unvollständiger Cleanup | **FAIL/HOLD** mit Vorrang vor allen positiven Teilbefunden. Spätere Leerung als Nachtrag erhalten. Weitere Ausführungen bleiben gesperrt. |
| Sichere, vollständige Schließung, aber Forschungsfrage wegen mehrdeutiger Ursache unbeantwortet | **INCONCLUSIVE/HOLD**, sofern sämtliche Sicherheits- und Abschlussbelege vollständig sind. |
| Alle Annahmekriterien erfüllt | **PASS – COMPONENT PATH OBSERVED** für den angegebenen Fall. Der Versuch bleibt verbraucht. P2 und W0 erhalten daraus keine automatische Zulassung. |

Bei ungeklärten Resten bleiben Zuordnung, letzte gesicherte Beobachtung, offene Rechte, betroffene Ressourcen und verantwortliche Administration dokumentiert. Die Sperre gilt über das Fristende hinaus. Ein Rückbau allein anhand eines wiederverwendbaren Namens ist ausgeschlossen. Sämtliche Ausgangsverläufe einschließlich Nullfortschritt bleiben erhalten.

Die P2-Kategorie **RESOURCE LIMIT REACHED** bleibt dem dort definierten zwingenden neunten Geburtsversuch mit eindeutiger Blattzuordnung und vollständigem Abschluss vorbehalten. Für die verkürzte Komponentenprobe ist ein solcher Versuch kein Sollbestandteil.

## 8. Übertragbarkeit auf P2 und W0

B kann den tatsächlich beobachteten Startzweig, eine konkrete Übergabe und die unabhängige Reaktion auf READY belegen. Für P2 bleiben die sechs gleichzeitig lebenden Grundrollen, das vollständige Originalstaging einschließlich `ldd`-Helfern, die Überlappung von Launcher, Bootstrap und Namespace-PID 1 sowie die reale Spitzenbilanz offen. Auch Teilstart, ausgefallene Aufsicht, blockierter Writer und acht belegte Slots benötigen weiterhin passende eigenständige Belege. Ein erfolgreicher READY-Stopp deckt diese Fälle nicht ab.

Für W0 bleiben zusätzlich verbindlich:

- Frische Genesis, deklarierte Priors, ausschließlich öffentliche Beobachtungen und zulässige Aktionen, vollständige Learner-Isolation und Ausschluss von verborgenem Simulatorzustand, Übergangstabellen und Evaluationstruth.
- Offlinebetrieb, privater Writer, kontrollierte Schreibpfade, vollständige Ressourcenbilanz ab Geburt, unabhängige Aufsicht, Einmalzulassung und vollständiger Cleanup.
- Genau eine Modellaktualisierung je verifiziertem Commit nach dauerhafter Bestätigung, Rücklesung und Präfixprüfung. Strikte Validierung der ursprünglichen Journalbytes, vollständiger Replay und Checkpointabgleich bleiben Pflicht. Persistenz- oder Replayfehler stoppen den Fortgang.
- Tatsächlich beobachteter normaler äußerer Exit 0 derselben Instanz, gebundene Operatorentscheidung, fristgerechte Synchronisierung und Rücklesung sowie erneute Prüfung desselben Bestands. C1 betrifft ausschließlich das akzeptierte letzte unentdeckte Kontinuitätsrisiko. Erkannte Abweichungen und unklare Reihenfolgen führen zu HOLD.
- Gesonderter Nachweis des adaptiven W0-Pfads und seiner durchgängigen Zählergrenzen. Die acht festen synthetischen Schritte liefern keinen Nachweis für eine adaptive Sitzung mit bis zu 32 begonnenen Versuchen.

Der technische Einzelbefund erlaubt keine Aussage über Lernfortschritt, Explorationsqualität oder Rangfolge von Policies. Die wissenschaftliche Pilotannahme und unabhängige Evidenzverwahrung bleiben gesondert geregelt.

## 9. Register verbleibender Restrisiken

| ID | Restrisiko | Entscheidungsfolge |
|---|---|---|
| R1 | P2-R01 fehlt. Zielbefunde zum Ausweichpfad und zum Stopp sind ungeklärt. | Positive Zielentscheidung bis zum gesicherten Quellenabgleich gesperrt. |
| R2 | Startstub oder Executor entsteht außerhalb des Blatts oder mit zu großen Anfangsmappings. | Ohne präventive Begrenzung BLOCKED. Festgestellter Verstoß nach Beginn führt zu FAIL/HOLD. |
| R3 | Temporäre Helfer oder Threads entgehen der Beobachtung. | Kein Spitzen- oder Rollenbefund aus Stichproben allein. Ungeklärte Schutzwirkung sperrt die Annahme. |
| R4 | Manager, Fristgeber und Rückfallzugriff teilen eine Ausfallursache. | Vorab Unabhängigkeit gegenüber dem untersuchten Fehler nachweisen. Andernfalls BLOCKED. |
| R5 | I/O-Blockade, verzögerte Signalwirkung oder ausbleibendes Reaping überschreiten `D`. | FAIL/HOLD einschließlich Folgesperre. Späteren Abschluss separat festhalten. |
| R6 | Automatische Blattentfernung, Wiederverwendung oder Identitätsverlust verhindert die letzte Kontrolle. | Rückhaltung und externe Abschlussbeobachtung vorab sichern. Fehlende Leerheitsbestätigung führt zu FAIL/HOLD. |
| R7 | Speicherüberschwinger, Vorfahrenkonkurrenz oder frühe Lasten bleiben trotz passender Rücklesewerte offen. | Leere P1-Werte reichen nicht aus. Ungeklärte wirksame Schutzgrenze blockiert den Eintritt. |
| R8 | Messung und Abschluss verbrauchen selbst Slots, Schreibbudget oder Zeit. | Vorab vollständig bilanzieren. Kein zusätzlicher ungezählter Helfer und keine Rückbuchung gelöschter Daten. |
| R9 | Ein günstiger Verlauf verdeckt alternative Zweige oder Fehler unter Vollbelegung. | Aussage auf die beobachtete Konstellation begrenzen. Keine allgemeine P2- oder W0-Qualifikation. |
| R10 | Lokales Operatorvertrauen lässt das genehmigte C1-Restfenster und vollständigen administrativen Verlust offen. | Nur genehmigte Reichweite übernehmen. Erkannten Verlust samt ursprünglichem Ergebnis erhalten und weitere Verwertung sperren. |

## 10. Empfehlung und konkreter Blocker

Der kleinste nächste Schritt ist der **gesicherte Abgleich des fehlenden P2-R01-Berichts mit zwei konkreten Vorbedingungen**:

1. Welche bereits wirksame Grenze erfasst den ersten laufbezogenen Task einschließlich jedes erreichbaren systemd-Ausweichpfads, seiner Anfangsmappings und seiner temporären Helfer?
2. Welche bereits vorhandene Instanz übernimmt spätestens zu `t0` die unabhängige Frist, kann beim Scheitern des untersuchten Stoppwegs ohne neue Geburt auf das richtige Objekt einwirken und nach dem letzten internen Task dessen Leerheit vor Entfernung bezeugen?

Bleibt eine dieser Fragen offen, fehlt ein technisch belastbarer Pfad für B. Insbesondere kann eine Probe die einzige Schutzfunktion, von der ihre eigene sichere Durchführung abhängt, nicht durch ihren späteren Erfolg rückwirkend rechtfertigen. Für diesen Fall endet die Bewertung bei **BLOCKED**. Eine zusätzliche Forschungsstufe oder eine allgemeine Supervisor-Architektur ergibt sich daraus nicht.

## 11. Separate Owner-Entscheidungsvorlage · ohne Autorisierung

**Gegenstand:** Verhältnismäßigkeit der P2-Vorabnachweise und Reichweite einer möglichen einmaligen Komponentenprobe.

| Entscheidungspunkt | Vorlage | Status |
|---|---|---|
| A · P2-Vertrag | Bestehende Eintritts-, Schutz-, Mess- und Abschlussanforderungen beibehalten. | Geltende Ausgangsbasis |
| B · Konzeptionelle Abgrenzung | Die beobachtete Wirkung im einzelnen READY-Fall als eigenen Prüfgegenstand anerkennen, sofern die unabhängigen Vorbedingungen aus §7.1 erfüllt sind. | Offen, derzeit BLOCKED |
| C · Administrative Vertrauensgrenze | Ausschließlich die vorhandene allgemeine Funktion von PID 1 und bestehenden Diensten zuordnen. Jede darüber hinausgehende Ausnahme einzeln mit Schutzwirkung, betroffenen Grenzen und verbleibendem Risiko vorlegen. | Keine Ausnahme genehmigt |
| Fehlerabschluss | Erkennung, Anforderung, Zustellung, Ende, Wait, EOF, Leerheit und Rückbau getrennt bewerten. Vollständigen Abschluss bis `D` für jeden positiven Befund verlangen. | Zur Bestätigung offen |
| Ressourcenprofil | Acht Tasks, 256 MiB, kein Swap, 50 % CPU, 20/10/30 Sekunden, fünf Sekunden Reserve, einmaliger Verbrauch. | Keine Änderung vorgeschlagen |
| Administrative Bereitstellung | Frische eigene Entscheidung mit Host, Boot, Blatt, Vorfahren, Rechten, Rückhaltung und Rücknahme erforderlich. | Keine Autorisierung |
| Einmalige Komponentenprobe | Gesonderte Entscheidung erst nach belegter Erfüllung sämtlicher Eintrittsbedingungen. | BLOCKED |
| P2, W0 und Pilot | Jeweils eigener vollständiger Nachweis und eigene Entscheidung erforderlich. | Gesperrt |

**Dokumentationsfelder**

Owner ___ · Datum ___ · geprüfte Berichtsfassung ___
P2-R01-Herkunft und Digest ___ · Zielstand und Tree ___
Geburts- und Ausweichpfadbeleg ___ · unabhängige Stoppbindung ___
Ersatzreaper und Abschlussbeobachtung ___ · offene Abweichungen ___
Konzeptionelle Entscheidung ___ · Begründung ___

**Gesamtstatus:** P1 PASS – ADMINISTRATIVE PROVISIONING AND EMPTY DOMAIN CONFIGURATION. P2 BLOCKED. R08-B unvollständig. EXP-G02 bleibt HOLD. EXP-G03 bleibt NOT AUTHORIZED. PRQ-10 bleibt HOLD-NOT-AUTHORIZED.
