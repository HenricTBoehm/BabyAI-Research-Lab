# R08-B01-R02-P2 – Bounded Process Topology Target Probe Plan

Version 0.1.0 · 26.12.2026 · **BLOCKED · keine Startgenehmigung**

Eine einzige synthetische Offline-Probe soll klären, ob die reale Startkette
mit sechs gleichzeitig lebenden Grundrollen bis zum isolierten Platzhalter
in acht Slots passt. Der [P1-Befund](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Debian-Target-Qualification-v0.1.0.md)
belegt die inzwischen zurückgenommene leere Konfiguration. Der erste offene
Schritt ist die direkte Geburt bereits des Sitzungsbeobachters im wirksam
begrenzten, exklusiven Blatt. Auch der unabhängige Rückfallstopp muss vorab
belegt sein. Die Probe darf keinen dieser Vorabbelege selbst erzeugen.

## Bindung vor einer Entscheidung

Es gelten die [historischen Bindungen des P1-Berichts](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Debian-Target-Qualification-v0.1.0.md#lesender-quellenabgleich),
der [R02-Prüfplan](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md)
und P1-B/C. R01 bleibt UNDETERMINED. Die 44 synthetischen B01-Fälle
und die historische F04-Stichprobe liefern keine Zielspitze.

Vor jeder Freigabe SBC-05, Tree, tatsächlichen Zielcheckout, gebundene
F02-, F04-, F05-R02- und R06-Dateien, Werkzeuge, Eingaben, Platzhalter und
Planfassung per Identität und Digest abgleichen. Host, Kernel, Manager,
Boot-ID, Laufkennung, Mount, Unit, InvocationID, Erzeugungskennung und
Gerät/Inode des tatsächlichen Blatts samt gehaltenem Verzeichnis-FD frisch
binden. Bei Dienstuntergruppe jede Ebene bis zur Root einschließen.
Verantwortliche, Zugriffsrechte, Rückhaltung und Rücknahme vorab festlegen.

| Prüfpunkt | Vor der ersten kontrollierten Geburt erforderlich |
|---|---|
| Eintritt | Leeres v2-domain-Blatt ohne Untergruppen, Vorlast oder Fremdzugriff. cpu, memory und pids an jeder Kante, effektive Limits und freie Vorfahrenkapazität unter Konkurrenz belegen. Fremdeintritte, Migration, Limitänderung und Ausbruch ausschließen. Direkte Geburt etwa über das in P1-B betrachtete gebundene Ziel-FD bleibt im vorhandenen Pfad unbelegt. Ein geteilter Scope mit späterem Verschieben scheidet aus. |
| Gruppenschutz | `pids.max=8` für alle TIDs, `memory.max=268435456` B einschließlich Cache, Scratch, tmpfs und Pipes ab Erstbelastung, `memory.swap.max=0` ohne Swap- oder zswap-Ausweg, `cpu.max=50000 100000` µs ohne Burst. Effektive Rücklesung und vorhandene Wirkungsbelege einschließlich möglicher Speicherüberschwinger verlangen. |
| Prozessschutz | RLIMIT_AS weich und hart höchstens 256 MiB am Host und 128 MiB vor erster F02-Geburt einschließlich unshare und Bootstrap. Vererbung und vorhandene Mappings prüfen. Summiert höchstens 2 GiB VA bei vollständiger Bindung. CPU je Prozess höchstens 120 s Host bzw. 8 s F02, Core-Verbot. Alle B01- und F05-§§4–5-Pfad-, Einzel-, Ausgabe- und Schreibgrenzen einschließlich kumulativer Vorprüfung der Messwrites ohne Rückbuchung fortführen. |
| Betriebsbedingungen | Offline-Isolation, Suspend-Schutz und Aufsicht durchgehend sichern. Jeder eigens benötigte Admin-, Mess-, Stopp- oder Cleanup-Task zählt einschließlich Threads und Teilstarts. Nur vorbestehende allgemeine Dienste in ihrer bisherigen Funktion liegen außerhalb. |

## Einziger Sollverlauf nach separater Genehmigung

Die Zahlen sind Hypothesen. Elternbeziehungen, Wait-Punkte und Lebenszeiten
bleiben an den Originalpfad gebunden. Ausschließlich ein inerter,
einthreadiger PID-1-Platzhalter ersetzt die Nutzlast. Fachliche Folgeaufrufe,
Audit und Publikation entfallen. Kein Learner, keine Exploration, keine
Erfahrung oder Modelländerung.

| Phase | Gleichzeitigkeit und entscheidender Beleg |
|---|---|
| Eintritt und Aufbau | Sitzungsbeobachter mit Reaping, separater Stoppkanal und Bash mit R06-Entry per exec ergeben zunächst drei Tasks. R06-run, F04-Aufsicht und R02-Writer mit Session-Controller ergänzen sie auf sechs. Alle sechs über das Entscheidungsfenster einzeln verfolgen. |
| Originalstaging | Identische F02-Eingaben und vollständige Abhängigkeitsliste seriell auflösen. Je ldd samt Subshells und Loader bis zum Wait bilanzieren. Sechs plus zwei passen gerade. Ein dritter überlappender Helfer benötigt Slot neun. |
| Ein Start | unshare mit exec zu Bubblewrap belegt Slot sieben. Bootstrap oder PID 1 belegt Slot acht. Überlappen beide zusätzlich zum Launcher, wäre ein neunter Task erforderlich. Vier historische F02-Identitäten belegen keine Gleichzeitigkeit. |
| READY und Ende | Nach belegter Isolation, PID 1 im Zielnamensraum und Sechsrollenüberlappung genau ein identitätsgebundenes READY über bestehenden isolierten Kanal. Platzhalter wartet ausschließlich auf Stopp. Sofort stoppen, Sandboxzweig vollständig abwarten, danach Writer, F04, run, Entry, Stoppkanal und zuletzt Beobachter bis null verfolgen. |

R06-Entry, F04-Subreaping, R02-Stoppsocket und Gruppen-Wait sowie
R08-A-Beobachtung sind nur in ihrer belegten Reichweite verwendbar.
Die gebundenen Nachweise zeigen keinen durchgängigen Aufruf, der nach
Originalstaging sicher nur die Nutzlast wechselt und dieses READY liefert.
Ein verkürztes Staging oder vorzeitiges Beenden einer Grundrolle verfälscht
die zu messende Überlappung.

## Messung und Grenzereignis

Im vorhandenen Beobachterslot vom leeren Ausgangszustand bis zum letzten
Übergang pro Phase und Ablehnung CLOCK_BOOTTIME, Blattidentität,
`pids.current`, verfügbares frisches `pids.peak`, Deltas von `pids.events`
und gegebenenfalls lokalen Ereignissen samt Vorfahren erfassen. Limits,
Speicher- und Swapbelegung, OOM-Ereignisse und CPU-Zähler mitführen.
Verlustfreie vorhandene Kernelbelege für fork/clone einschließlich Threads,
exec, exit und tatsächliche Slotfreigabe nach Zeit und Sequenz mit Host-TID,
TGID, Geburtskennung, Elternidentität, Namespace, Rolle und Wait verbinden.
Exec ersetzt das Prozessbild. Erst die Slotfreigabe vermindert die Bilanz.
Die maximale gleichzeitige Belegung mit dem Controller abgleichen.
Stichproben liefern eine Untergrenze, ein Peak allein liefert keine Rollenfolge.
Ein durchgehend verlustfreier Messweg einschließlich Beobachtergeburt und
-ende ohne weiteren Messprozess ist am Ziel offen.

Nur einen im Originalablauf erforderlichen neunten Geburtsversuch aus dem
gebundenen Blatt auswerten. Aufrufer, Operation, Phase, Rolle, Rückgabe,
errno und fehlende Kindgeburt sichern. Bei acht belegten Slots muss der
Anstieg von `pids.events:max` eindeutig diesem Blatt und Aufruf zuzuordnen
sein. Vorfahren, konkurrierende Versuche, RLIMIT_NPROC und andere Engpässe
ausschließen. EAGAIN allein reicht nicht. OOM und exec-Fehler getrennt
ausweisen. Ohne solchen Versuch bleibt die Abweisung unbeobachtet.
Eine künstliche Zusatzgeburt würde den R02-Ablauf ändern. Für einen
zwingenden Ablehnungsnachweis fehlt dann ein passender gebundener Vorbeleg.

## Stopp und Schließung

Vor t0 muss ein bereits bestehender allgemeiner Dienst außerhalb des Blatts
die unabhängige Frist und den Zugriff auf genau diese Domäne nachweislich
übernommen haben. Vorabbelege müssen Teilstart, Aufsichtsausfall, blockierten
Writer und acht belegte Slots einschließen. Die Slice hat keinen überwachten
Hauptprozess. Der interne Socket endet mit run. Ein Diensttimeout allein
deckt Vorlauf und frühere Störungen unzureichend ab. Offen ist die belegte
Kette vom frühesten Auslöser über gruppenweiten Zugriff etwa per cgroup.kill
ohne zusätzliche Geburt bis zur fristgerechten Leerheitsbestätigung.
Aufsichtsausfall ausschließlich anhand solcher Vorabbelege bewerten.

1. t0 auf CLOCK_BOOTTIME vor erstem Eintritt setzen. Spätestens nach 20 s
   Prüfphase stoppen. READY, Ablehnung, Teilfehler, Kontrollverlust,
   Identitätsabweichung, Evidenzverlust oder Frist lösen beim ersten
   Auftreten sofort Startsperre und Stopp aus. Persistenz- oder Replayfehler
   sperren jede Fortsetzung. Alle Verläufe erhalten. Keine Fehlerinjektion,
   Ersatzstarts oder Wiederholung.
2. Für Auslöserzeit a gilt D = min(a + 10 s, t0 + 30 s). Spätestens
   D − 5 s bei verbliebenen Tasks gruppenweit eskalieren. Die äußeren
   120/60/180 s mit min(a + 60 s, t0 + 180 s) und gleicher Reserve gelten
   zusätzlich. Signale, tatsächliche Enden und Wait-Status jedes Kindes
   einschließlich adoptierter Waisen getrennt belegen. Blockierte I/O kann
   das Ende verzögern. Bei Ausfall des Reapers muss die zuständige
   Ersatzinstanz bereits feststehen.
3. Kanäle schließen und temporäre Arbeitsmittel entfernen. Nach letztem
   Beobachter muss eine vorhandene unabhängige Instanz vor automatischer
   Entfernung am gehaltenen Blatt Boot, InvocationID, FD und Pfadidentität
   abgleichen, Fremdeintritt ausschließen und `pids.current=0`, leere
   `cgroup.procs` und `cgroup.threads`, `populated 0` und keine Untergruppen
   bestätigen. Diese Rückhaltung samt Abschlussbeobachtung ist offen.
4. Nur eindeutig eigene leere Ressourcen von innen nach außen zurücknehmen,
   FDs und temporäre Rechte freigeben. Bis D Jobabschluss, Entfernung von
   Pfaden, Units und flüchtigen Dateien, unveränderte Boot-ID und ursprüngliche
   Controllerweitergabe dokumentieren. Bei Identitätsverlust namensbasierten
   Zugriff sperren und ungeklärte Reste der verantwortlichen Administration
   melden. Fristüberschreitung bleibt auch bei späterer Leerung ein Fehler.

Nach B2-F01-R01 den ursprünglichen Belegbestand samt Identitäten und
Bytedigests vor der Entscheidung binden und nach Wait sowie bei Bestätigung
gegen denselben Bestand prüfen. Fehlende, mehrdeutige oder ausgetauschte
Belege sperren die Annahme. Der konkrete Belegweg für P2 ist offen.

## Bewertung nach R02

| Ergebnis | Bedingung |
|---|---|
| BLOCKED | Vor Eintritt fehlt mindestens eine Voraussetzung. Derzeit gilt dies bereits für die erste Geburt und den unabhängigen Stopp. |
| FAIL | Schutzverletzung einschließlich erfolgreicher neunter Geburt, Ablaufdefekt, Fristbruch oder fehlgeschlagene bzw. unbelegte Bereinigung. Vorrang vor allen weiteren Bewertungen. |
| RESOURCE LIMIT REACHED | Erforderlicher neunter Task eindeutig am Blatt abgewiesen, Stopp und Rücknahme vollständig belegt. Der Sollpfad passt in diesem Verlauf nicht. |
| INCONCLUSIVE | Trotz gesicherter Bereinigung bleiben Überlappung oder Ablehnungsursache unklar. |
| PASS – OBSERVED PATH | Originalstaging, Einzelstart, READY, Stopp, Wait, Leerheit und Rücknahme mit lückenloser Spitzen- und Rollenbilanz unter wirksamen Grenzen belegt. |

Die Bewertung gilt nur für den beobachteten Verlauf. Eine allgemeine
B2-Obergrenze und vollständige R08-B-Qualifikation bleiben offen.

## Separate Owner-Entscheidungsvorlage · ohne Autorisierung

**A · Neue administrative Bereitstellung – offen.** Owner ___ Datum ___
Administration ___ Host/Boot ___ Quellenstand ___ Blatt und Vorfahren ___
Rechte und Rücknahme ___ Entscheidung ___. Umfang ausschließlich frische
leere Bereitstellung, lesende Abnahme und sichere Rücknahme bei Sperre.

**B · Einzelprobe – BLOCKED.** Owner ___ Datum ___ Entscheidung ___
Versuchskennung ___ frische Abnahme A ___ Nachweis Eintritt und Limits ___
Originalpfad und READY ___ Messung und Grenzbelege ___ unabhängiger Stopp
und Reaper ___ Leerheitsprüfung und Rückbauverantwortung ___.
Erst nach vollständiger Zuordnung separat über genau einen Versuch gemäß
diesem Plan entscheiden. Beide Entscheidungen sind offen. Keine
Pilotfreigabe. EXP-G02 bleibt HOLD, EXP-G03 NOT AUTHORIZED und PRQ-10
HOLD-NOT-AUTHORIZED.
