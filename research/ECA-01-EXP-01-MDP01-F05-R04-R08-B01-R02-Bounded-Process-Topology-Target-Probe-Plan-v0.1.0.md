# R08-B01-R02 – Prüfplan für die begrenzte Prozesstopologie am Zielsystem

Version 0.1.0 · **Zielprobe BLOCKED**

## Entscheidungsgrundlage

Die bereits erhobenen lesenden Befunde reichen für zwei notwendige
Qualifikationen nicht aus. Beide Nachweise müssen vor dem ersten Start
vorliegen. Die Zielprobe selbst darf diese Voraussetzungen nicht erst schaffen.

| Voraussetzung | Übernommener Befund | Erforderlicher Nachweis |
|---|---|---|
| Exklusive Laufdomäne | Exklusivität und wirksame Begrenzung am Ziel sind nicht qualifiziert. | Eindeutige Zuordnung aller Rollen und Nachkommen ab Start, Ausschluss fremder Tasks, wirksame Limits und kontrollierte Rücknahme der Domäne. |
| Unabhängiger Rückfallstopp | Die Stoppwirkung bei Ausfall der regulären Aufsicht ist nicht qualifiziert. | Eine außerhalb der Laufdomäne handlungsfähige Instanz überwacht die Frist eigenständig und kann alle verbliebenen Tasks auch bei Ausfall der Aufsicht fristgerecht beenden und die Leerung bestätigen. |

R08-B01 weist den Ressourcenvertrag synthetisch nach (44/44).
Die Rechnung mit sechs festen Rollen und zwei freien Helferslots ist eine
Modellannahme. Die tatsächliche Spitzenbelegung am Ziel bleibt offen.

## Prüfablauf nach gesonderter Freigabe

1. Vor dem Start beide Nachweise derselben Zielkonfiguration zuordnen.
   Rollen, Helfer, Zuständigkeiten und Grenzen festhalten. Bei fehlender
   oder uneindeutiger Zuordnung bleibt die Probe gesperrt.
2. In einer begrenzten Offline-Probe mit inerten Ersatzprozessen je Phase
   die gleichzeitig aktiven Tasks einschließlich Threads und kurzlebiger
   Helfer erfassen. Start, Regelbetrieb, Stopp und Aufräumen einbeziehen.
   Die maximale Belegung muss einschließlich aller Überlappungen innerhalb
   der acht Slots liegen. Bei lückenhafter Erfassung bleibt die Bewertung offen.
3. Für reguläres Ende und Ausfall der Aufsicht jeweils Auslöser, Stopp,
   Leerung und Rücknahme protokollieren. Es gelten die BOOTTIME-Fristen
   120/60/180 s und die Stoppgrenze min(Auslöser + 60 s, t0 + 180 s)
   mit 5 s Eskalationsreserve gemäß R08-B01.
4. Bei Grenzverletzung oder Verlust der Beobachtbarkeit abbrechen und
   die vollständige Beendigung nachweisen. Alle Verläufe erhalten.
   Bei Persistenz- oder Replayfehler stoppen. Fehlende Abschlussbelege
   sperren die Qualifikation.

## Abschluss

Beide Voraussetzungen bleiben offen. R08-B02 bis B04 und der operative
Abschlusslauf bleiben BLOCKED. EXP-G02 bleibt HOLD, EXP-G03 NOT AUTHORIZED
und PRQ-10 HOLD-NOT-AUTHORIZED. Eine Pilotfreigabe liegt nicht vor.

## Quellenbindung und Reichweite

Ziel ist SBC-05, Commit `9d22b756c3895c5a05970ce473585062a2f15b7a`.
Historische Referenzen sind [R08-B01 §§2–3, 8](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md)
mit den dort gebundenen Nachweisen und dem über F05-R01 angenommenen
MDP01-Profil sowie die lesende R08-B01-R01-Analyse gemäß Auftragsbefund.
R01 bleibt **UNDETERMINED**. Historisch wurden je F02-Start zwei Prozesse
beobachtet. Vier Identitäten begrenzen den Beobachtungsumfang. Daraus
folgt keine Vierfachüberlappung. Das Rollenmodell benötigt mindestens
acht gleichzeitige Tasks. Staging und Sandbox-Aufbau können mehr erfordern.
Die historischen Befunde werden übernommen, ohne erneute Qualifikation.

## Konkrete Besetzung für genau einen Versuch

Die folgende Festlegung präzisiert die Ersatzprozesse aus Schritt 2.
Die vorhandenen Mechanismen behalten ihre Prozessgrenzen, Elternbeziehungen,
Wartepunkte und Lebenszeiten. Nur die Nutzlast wird durch einen inerten,
einthreadigen PID-1-Platzhalter ersetzt. Die sechs Grundrollen müssen als
sechs gleichzeitig lebende, einzeln identifizierbare Tasks belegt sein.

| Phase | Tatsächliche Besetzung im Sollpfad | Modellzahl |
|---|---|---:|
| Eintritt | Sitzungsbeobachter mit Reaping, separater Stoppkanal, Bash mit R06-Entry per exec | 1 → 2 → 3 |
| Aufbau | zusätzlich R06-run, F04-Aufsicht, R02-Writer mit Session-Controller | 4 → 5 → 6 |
| Originales F02-Staging | alle sechs plus je serieller ldd-Aufruf und gegebenenfalls dessen Loader, vor nächster Auflösung vollständig warten | 6 → 7 → 8 → 6 |
| Ein Sandbox-Start | alle sechs plus unshare mit exec zu Bubblewrap, dazu Bootstrap bzw. PID 1 | 7 → 8 |
| READY und Stopp | sechs Grundrollen plus Launcher und wartende PID 1, danach beide reapen | 8 → 7 → 6 |
| Rückbau | Writer endet, F04 wartet auf Abschluss, R06-run endet, Entry, Stoppkanal und Beobachter enden | 5 → 4 → 3 → 0 |

Die Zahlen beschreiben den zu prüfenden Ablauf. Insbesondere bleibt offen,
ob Bootstrap und PID 1 überlappen. Kein künstliches Freigeben eines Slots,
kein Verkürzen der Abhängigkeitsliste für den Platzhalter. Originale serielle
Auflösung mit denselben Eingabedateien und Werkzeugen bis zum Nutzlastwechsel.
Vorab die Zuordnung zu den gebundenen F02-, F04-, R02- und R06-Fassungen
sowie die Möglichkeit eines sicheren Nutzlastwechsels belegen, sonst BLOCKED.

READY verlangt ein einmaliges Signal des identifizierten Platzhalters über
einen bestehenden isolierten Kanal nach abgeschlossenem Sandbox-Aufbau,
bestätigter PID 1 im Zielnamensraum und belegter Überlappung der Grundrollen.
Er wartet ausschließlich auf Stopp. Sofort bei READY regulären Stopp auslösen.
Bei Fehler, Ablehnung, Fristablauf oder Evidenzverlust weitere Starts sperren
und den Stopp einleiten. Der in Abschnitt „Prüfablauf“ genannte Aufsichtsausfall
ist ausschließlich durch vorhandene Vorabbelege abzudecken. Keine zusätzliche
Fehlerinjektion oder Wiederholung. Abweichungen zum B2-Pfad sind die Nutzlast,
das READY-Protokoll, die verkürzte Laufzeit, entfallende Folgeaufrufe und
fachliche Audit- und Publikationsarbeit. Kein Learner, kein Umgebungsschritt,
keine Erfahrung, keine Modellaktualisierung.

## Linux-Voraussetzungen und engeres Budget

Die folgenden Schnittstellen sind Kandidaten aus dem bestehenden Vertrag.
Die lesenden Befunde belegen keine betriebsbereite Zuordnung auf SBC-05.

- Vorab administrative Verantwortung, Delegation, Rechte für Eintritt,
  Stopp und Rücknahme sowie genaue Blattidentität und Boot-ID binden.
  Vom Root bis zum Blatt Controllerweitergabe, effektive Vorfahrengrenzen
  und freie Kapazität einschließlich konkurrierender Vorfahrenlast belegen.
  Keine ungeklärte engere Grenze. Im frischen leeren v2-Blatt vor der ersten
  kontrollierten Geburt einschließlich Entry-Vorlauf alle Werte wirksam
  zurücklesen. Nachträgliche Migration scheidet aus.
- Verbindlich gelten pids.max=8, memory.max=402653184 B, memory.swap.max=0
  ohne Vorlast oder Swap-Ausweichpfad und cpu.max höchstens 100000 je
  100000 µs ohne Burst. Für diese Probe vorgeschlagen sind 256 MiB
  Gruppenspeicher einschließlich Cache und Scratch sowie 50000 je 100000 µs.
  Acht Slots sind bereits das Minimum. Die engeren Werte sind unbestätigt.
- RLIMIT_AS weich und hart vererbt ab Geburt höchstens 256 MiB am Host,
  128 MiB bereits vor der ersten F02-Stufe. Damit maximal 8 × 256 MiB
  = 2 GiB summierter VA. CPU je Prozess höchstens 120 s Host und 8 s F02,
  Core-Verbot und sämtliche weiteren Einzel-, Ausgabe- und Schreibgrenzen
  gemäß B01 und F05 §§4–5 fortführen. Nur gebundene Pfade, kumulative
  Schreibprüfung vor jeder Anforderung einschließlich Messdaten.
- Vorschlag auf BOOTTIME ab t0 vor erstem Eintritt maximal 20 s bis READY,
  10 s für Stopp und Bereinigung, insgesamt 30 s. Frühere Grenze aus
  Auslöser + 10 s und t0 + 30 s anwenden, 5 s vorher eskalieren.
  Die äußeren 120/60/180 s bleiben verbindlich. Offline-, Isolations-,
  Suspend- und Aufsichtspflichten gelten durchgehend.
- Nur ein bereits vorhandener allgemeiner Systemdienst mit eigenständiger
  Frist und gesichertem Zugriff auf dieselbe Domäne kommt als externer
  Rückfallstopp infrage, etwa mit vorab nachgewiesener Wirkung von
  cgroup.kill. Jeder eigens benötigte Helfer einschließlich Mess- und
  Stopptasks zählt ab Geburt mit. Ein neuer externer Hilfsprozess wäre
  durch die Blattgrenze nicht erfasst und sperrt den Plan.

## Messprotokoll

Den vorhandenen Beobachterslot nutzen. Pro Phasenwechsel und bei Ablehnung
BOOTTIME, Blattidentität, pids.current, falls vorhanden frisches pids.peak
und Deltas von pids.events gegenüber dem leeren Ausgangszustand erfassen.
Lokale und hierarchische Zählersemantik samt Vorfahren berücksichtigen.
Periodische Stichproben liefern nur eine Untergrenze. Ein gültiger Peak
belegt die Höhe im Messfenster, allein keine Rollenfolge.

Soweit bereits verfügbar, verlustfreie Kernelereignisse für fork/clone
einschließlich Threads, exec, exit und Freigabe mit den Wait-Rückgaben
der zuständigen Eltern verbinden. Je Ereignis Zeit, Reihenfolge, Host-TID,
TGID, Geburtskennung, Elternkennung, Namespace-Zuordnung und Phase binden.
Exec als Identitätsübergang verfolgen. Ende und Reaping getrennt verbuchen.
Belegung aus Geburten und tatsächlicher Freigabe der Slots rekonstruieren
und mit Controllerwerten abgleichen. Bei Verlusten oder unklarer Reihenfolge
keine vollständige Geburtsfolge behaupten.

Für jeden fehlgeschlagenen Aufruf Operation, Aufrufer, benötigte Rolle,
Rückgabe und errno sichern. EAGAIN allein genügt nicht. Nur bei eindeutig
zugeordnetem Anstieg des max-Zählers am Blatt bei acht belegten Slots
und ausgeschlossenen konkurrierenden Ursachen wie Vorfahrengrenze oder
RLIMIT_NPROC die Acht-Task-Grenze zuschreiben. Exec-Fehler, OOM und andere
Engpässe getrennt erhalten. Auch verweigerte Starts ohne Kind protokollieren.

Nach Stopp Wait-Status aller Kinder einschließlich übernommener Waisen,
geschlossene Kanäle und entfernte temporäre Ressourcen belegen. Nach Ende
des letzten Beobachters durch die bestehende zuständige Instanz am selben
gebundenen Blatt pids.current=0, leere cgroup.procs und cgroup.threads
sowie cgroup.events populated=0 vor Rücknahme bestätigen.

## Prospektive Entscheidung

| Status | Kriterium |
|---|---|
| BLOCKED | Vor Eintritt fehlen Quellen- oder Zielbindung, administrative Garantien oder ein verlässlicher Messweg. |
| FAIL | Schutzverletzung, gescheiterter oder unbestätigter Cleanup oder belegter sonstiger Ablaufdefekt. Schutz und Cleanup haben Vorrang. |
| RESOURCE LIMIT REACHED | Ein erforderlicher weiterer Task scheitert nachweislich an pids.max=8. Stopp und Cleanup gelingen. Kein erneuter Versuch. |
| INCONCLUSIVE | Trotz grundsätzlich möglicher Probe lässt die Evidenz Überlappung oder Ablehnungsursache offen, etwa bei einer engeren Speichergrenze. |
| PASS – OBSERVED PATH | Originalstaging, einmaliger Start, READY, Stopp, Reaping und Cleanup gelingen unter wirksamen Grenzen mit belegter Spitzenbelegung und Rollenüberlappung. |

Selbst PASS belegt nur diesen Einzelverlauf. Die universelle Taskobergrenze
des B2-Pfads und die vollständige R08-B-Qualifikation bleiben offen.

## Owner-Entscheidungsvorlage · ohne Autorisierung

**A · Administrative Bereitstellung – offen.** Für SBC-05 am oben genannten
Commit Boot-ID, Blatt, Vorfahren, verantwortliche Stelle und Rücknahmerechte
eintragen. Separat über Einrichtung und Begrenzung des leeren Blatts gemäß
engerem Budget, vererbte Limits, Messzugriff, unabhängige Fristaufsicht,
Stoppbefugnis und Entfernung nach Leerheitsnachweis entscheiden.

**B · Einmalige Probe – gesperrt.** Erst nach belegter Bereitstellung und
frischer Ziel- und Quellenbindung separat über genau eine Sechsrollenprobe
mit Originalstaging und einem PID-1-Platzhalter entscheiden. Bindend sind
acht Tasks, 256 MiB RAM, 2 GiB VA, null Swap, ein halbes Kernäquivalent,
alle Einzel- und Pfadgrenzen, 20/10/30 s, das obige Ereignis- und
Zählerprotokoll, sofortiger Stopp bei READY oder Abbruchgrund, Eskalation,
Reaping und bestätigte Leerheit. Entscheidung, Verantwortliche und Datum
jeweils offen. Die Zielprobe bleibt **BLOCKED**.
