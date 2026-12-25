# EXP-01-MDP01 — Minimum Development Profile v0.1.0
## Risikoproportionale Architektur für eine geschützte Entwicklungssitzung

**PROSPECTIVE – NOT AUTHORIZED.** MDP01 ist ein eigenständiger Kandidat für genau
eine spätere interne Sitzung mit dem vorhandenen statistischen Learner und W0.
**Empfehlung:** Auf dem Debian-Notebook erscheint dieses enge Profil mit
vertretbarem Aufwand *bedingt qualifizierbar*. Der kurze Weg ist ein flacher
Sitzungsaufbau mit der bestehenden Learner-Isolation und ein gezielter Nachweis
von Gruppenstopp, Schreibgrenzen und Commit-Reihenfolge. Für diesen konkreten
Sitzungsweg liegt noch kein Zielsystemnachweis vor. Fehlt einer dieser
Pflichtnachweise, bleibt der Start gesperrt.

Dieses Dokument ist eine Konzeption. Es erteilt keine Freigabe zur
Implementierung, Provisionierung, Aktivierung, Systemänderung, Ausführung oder
Exploration. **EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## 1. Quellenbindungen und historische Entscheidungen

Lesender Abgleich lokaler Quellen: SBC-01
`f8d73886990f3ce3647ce07046fd5f5897f92c71` (Tree
`906b7d1364c4eed9a5bce6b21845c286f358d134`) ist Vorfahr von SBC-02
`a392ae13df3472d629600e30764a3b7a30107193` (Tree
`e714e613d84c3e300d627ab89ac7853d454641ee`). Die SHA-256-Inventare der jeweiligen
Commit-Stände wurden gegen ihre Commit-Blobs geprüft: **54/54 bzw. 40/40**.
Die lokalen, ungetrackten K3-A-/TQ01-Entwicklungsquellen sind getrennt davon
gebunden: Arbeitsmanifeste `research/qualification/{k3a,k3a_tq01,k3a_tq01_p0,k3a_tq01_p0_r01}/SHA256SUMS`
**28/28, 7/7, 11/11, 11/11**. Der P1-Eingangsbefund liegt als ungetracktes
Dokument außerhalb dieser Paketmanifeste vor; gelesener SHA-256:
`f38077a184fcb41444caaa825c96932d71e1561d653c8b0573dd4622d7ec40ad`.
Diese Prüfungen binden Bytes und dokumentierte Entscheidungen; die unten
genannten historischen Tests, Zielsystemläufe und Owner-Berichte wurden für
MDP01 weder ausgeführt noch unabhängig wiederholt.

| Quelle | Maßgeblicher Befund und Verwendung |
|---|---|
| [SBC-01](ECA-01-EXP-01-SBC-01-Source-Baseline-Consolidation-v0.1.0.md) und [Acceptance Addendum](ECA-01-EXP-01-SBC-01-Technical-Source-Baseline-Acceptance-Addendum-v0.1.0.md) | Technische Quellenannahme durch F05-R01; keine operative Freigabe. Der historische F01-Lauf ohne `_ctypes` bleibt BLOCKED; die Runtime-Ausnahme ist kein PASS. |
| G01: [F01](ECA-01-EXP-G01-F01-Debian-Isolation-Implementation-v0.1.0.md), [F01-R01 Ziel](ECA-01-EXP-G01-F01-R01-Debian-Target-Qualification-v0.1.0.md), [F02 Journal](ECA-01-EXP-G01-F02-Persistent-Experience-Journal-and-Integrity-Qualification-v0.1.0.md), [F03 Modell/Ziel](ECA-01-EXP-G01-F03-Debian-Target-Qualification-v0.1.0.md) | Getrennte Controller-/Learner-Runtime, feste Kernelprobe, lokale Journal- und Abbruchtests, statistisches Modell separat geprüft. W0 ist als endlicher Graph statisch belegt. |
| G02: [F01](ECA-01-EXP-G02-F01-Isolated-Learner-Process-Qualification-v0.1.0.md), [F01-R01 Ziel](ECA-01-EXP-G02-F01-R01-Debian-Target-Qualification-v0.1.0.md), [F02 Ziel](ECA-01-EXP-G02-F02-Debian-Target-Qualification-v0.1.0.md), [F03](ECA-01-EXP-G02-F03-Persistent-Experience-Integration-and-Commit-Bound-Learning-v0.1.0.md), [F04 A/B](ECA-01-EXP-G02-F04-AB-End-to-End-Safety-and-Learning-State-Continuity-v0.1.0.md), [F05](ECA-01-EXP-G02-F05-Final-Protected-Exploration-Readiness-Review-v0.1.0.md) | F01-Startproblem der Abhängigkeitsermittlung erst im additiven R01-Entwicklungspfad aufgelöst. F02: begrenzter Pipe-Vertrag; F03: Audit vor Einzelrecord-Update; F04: fünf feste Fehlerfälle und Checkpoint-Rekonstruktion; F05: synthetische Komponentenprüfung PASS, Readiness HOLD. |
| [F05-R01 Entwurf und Befunde](ECA-01-EXP-G02-F05-R01-Bounded-Multi-Step-Integration-and-Session-Qualification-v0.1.0.md), [Zielbericht](ECA-01-EXP-G02-F05-R01-Debian-Target-Qualification-v0.1.0.md) | Ziel-PASS laut Owner-Transkript: 29/29 Tests, acht feste Versuche/Commits/Checkpoints, 17 isolierte Austausche inkl. finalem Replay, 34 beobachtete beendete Prozessidentitäten. Statische Tripel, kein W0-Kerneldispatch, keine allgemeine Prozessvollständigkeit oder harte Gesamtquote. |
| [SBC-02 Konsolidierung](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md), [Readiness-Matrix](ECA-01-EXP-01-SBC-02-Development-and-Readiness-Matrix-v0.1.0.md), [F06](ECA-01-EXP-G02-F06-Consolidated-Readiness-and-Prospective-Owner-Decision-v0.1.0-SBC-02-Redacted-v0.1.0.md) | Striktes R02: ursprüngliche Gesamtsitzung HOLD vor innerer Prozessidentifikation. R02-F01-R02: Diagnoseabbruch am Mount, kein READY; R03/R04: Diagnose/Korrektur der Mount-Topologie, ursprüngliche integrierte Ursache offen. R05: korrigierter Nur-Start PASS (READY/EOF, 29 Kernelmarker, gebundener Cleanup, null Request-Bytes); Einmalfreigabe verbraucht. R02-F02 bleibt BLOCKED, keine vollständige korrigierte Sitzung. |
| [R02-F03-B](ECA-01-EXP-G02-F05-R02-F03-B-Durable-Commit-Bound-Experience-Persistence-Implementation-v0.1.0-SBC-02-Redacted-v0.1.0.md), [F03-D v0.1.0](ECA-01-EXP-G02-F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md), [v0.2.0](ECA-01-EXP-G02-F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.2.0-SBC-02-Redacted-v0.1.0.md) | F03-B: 20 Persistenz-Fixtures plus 15 R02-Vertragstests, `QUALIFIED_STORAGE = None`; kein integrierter Speicher-PASS. F03-D: STOP/HOLD, 0/11 Persistenzprüfungen in beiden Ständen; späterer Einzelprozess-`RLIMIT_AS`-Befund belegt keine sitzungsweite Kopplung, Quote, Watchdog- oder Cleanup-Wirkung. |
| [F07](ECA-01-EXP-G02-F07-Unified-Resource-Enforcement-and-Session-Supervision-Feasibility-Assessment-v0.1.0-SBC-02-Redacted-v0.1.0.md), [F07-F01](ECA-01-EXP-G02-F07-F01-Unified-Session-Supervisor-Architecture-and-Target-Environment-Specification-v0.1.0-Chat-Reconstruction.md), [F07-F02](ECA-01-EXP-G02-F07-F02-Executable-Session-Supervisor-Reference-Model-v0.1.0.md) | F01 ist eine gebundene Chat-Rekonstruktion; F02 ein symbolisches Referenzmodell (historisch 32/32, Direktstart verweigert). Übertragbar sind Zulassung vor Start, Commit vor Update, terminales HOLD und gesonderter Schließungsbefund. Kein Kernel- oder Speicher-PASS. |
| K3-A [v0.1.1](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.1.md), [v0.1.2](ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.2.md), [v0.1.3](ECA-01-EXP-G02-F07-K3-A-Independent-Supervisory-Process-and-Resource-Profile-Review-v0.1.3.md), [v0.1.4](ECA-01-EXP-G02-F07-K3-A-Supervisory-Trust-Boundary-and-Failure-Closure-Specification-v0.1.4.md) | v0.1.1: feste synthetische Komponente, kein Start; v0.1.2: transienter Standardadapter ohne nachgewiesenen unabhängigen Frist-/Retentionsendpunkt; v0.1.3: getrennte Aufsicht, kombinierter Adapter/Koordinator (C) bevorzugt, weiterhin BLOCKED; v0.1.4: präzisiert Zuständigkeiten und Fehlerabschluss, HOLD – TARGET PRECONDITIONS. Standard-systemd allein belegt den geforderten K3-A-Endpunkt nicht. |
| [TQ01](ECA-01-EXP-G02-F07-K3-A-TQ01-Administrative-Enforcement-Endpoint-Qualification-Plan-v0.1.0.md), [P0](ECA-01-EXP-G02-F07-K3-A-TQ01-P0-Administrative-Backend-Development-and-Contract-Qualification-v0.1.0.md), [P0-R01](ECA-01-EXP-G02-F07-K3-A-TQ01-P0-R01-Linux-Systemd-Administrative-Backend-Integration-v0.1.0.md), [P1-Eingang](ECA-01-EXP-G02-F07-K3-A-TQ01-P1-Administrative-Endpoint-Provisioning-Preparation-v0.1.0.md) | P0 28/28 synthetisch; P0-R01 28/28 synthetisch, Linux-Integration PARTIAL. P1 **BLOCKED – TECHNICAL PRECONDITION**: operativer Manager-/Executor-Build, unabhängiger Dispatch, Retention/Reaper und gebundene externe Verwahrung fehlen. P2 NOT AUTHORIZED, K3-A-Übernahme HOLD; sechs TQ01-Rollen passen nicht in das K3-A-Vier-Task-Profil. Kein TQ01-Endpunkt für MDP01 vorausgesetzt oder übernommen. |
| [PRQ-10 Register](ECA-01-PRQ-10-Readiness-Register-v0.1.0.json), [PRQ-05 Seed Freeze v2](ECA-01-PRQ-05-Seed-Freeze-v2.md) | Pilot bleibt HOLD-NOT-AUTHORIZED; die Seed-Freeze-Bindung steht außerhalb des Entwicklungsprofils. |
| HYB-01 | Im verfügbaren Arbeitsbaum und im lokalen Git-Bestand wurde keine bindbare HYB-01-Quelle identifiziert. HYB-01 wird gemäß Auftrag als langfristige Architekturperspektive geführt; keine Aussage über einen konkreten HYB-01-Stand, keine Abhängigkeit der MDP01-Qualifikation. |

## 2. Tatsächliche Fähigkeiten und Gefährdungen

Der relevante Learner ist das
[EXP-F03-Modell](reference_models/exp01_g01_f03/learner.py), nicht ein
Sprachmodell oder der ECA-01-Pilotrunner. Pro aktuellem Beobachtungssymbol
(`plain`, `marked`, `textured`) und Aktion in der kanonischen Reihenfolge
(`observe`, `explore`, `switch`) gibt es eine Zelle: **9 Kontexte, 27
Dirichlet-Zählwerte**, initial jeweils `(1,1,1)`. Vorhersage ist die exakt
rationale Verteilung der Zelle über das nächste Beobachtungssymbol. Ein
gültiger Commit erhöht genau einen Zählwert und speichert in dieser Zelle
den Brier-Verlust der *vorherigen* Vorhersage; maximal vier Verluste je Zelle.
Mit vier Werten ist Fortschritt das Mittel der älteren zwei minus das
Mittel der neueren zwei, sonst null. Die Wahl maximiert den positiven
Anteil dieses Fortschritts plus `1/(Besuche+1)`; Gleichstand folgt dem
Alphabet. Modellgrenzen: 64 Schritte, neun feste Zellen, Zählwerte 1–65,
Besuchssumme gleich Schrittzahl und kanonische Modellframes bis 2.048 Byte.
Die F05-R01- und R02-Hüllen sind dagegen auf **8** Versuche ausgelegt; 32
liegen im Modellvertrag, erfordern aber einen eigenen, neu geprüften
Sitzungsvertrag. Die syntaktische Akzeptanz eines Commit-Frames beweist
keinen gespeicherten Commit.

[W0](reference_models/exp01_g01/fixture.py) ist lokal, deterministisch und
hat sechs controllerprivate Orte mit teilweise gleichen Beobachtungen.
`observe` bleibt am Ort, `explore` und `switch` lösen jeweils nur den
definierten W0-Übergang aus. Der Learner erhält das extern festgelegte
Alphabet, die aktuelle öffentliche Beobachtung und die eigenen verifizierten
Erfahrungen (bei inkrementellem Betrieb je einen Commit). Deklarierte Priors
sind die diskreten Symbole, Gleichverteilung, feste Auswahlregel und das
Startmodell ohne Vorgeschichte. Keine Orts-ID, Übergangstabelle, Sollantwort,
künftige Outcome-Folge, Pilotdaten oder Evaluationswahrheit gelangen zu ihm.
Vorhersagbarkeit aus eigener Erfahrung ist zulässig; ein eingebautes
Skript wäre keine entsprechende Erfahrung.

| Gefährdung | Gegenwärtiger Wirkungsbereich und notwendige Abwehr |
|---|---|
| Unzulässige Kommunikation | Fachlich nur Aktion, Vorhersage und gebundene Modellantwort. Fehlerhafter Python-Prozess kann dennoch Bytes ausgeben oder hängen. Nur begrenzte anonyme Pipes zum Controller, kein Terminal/Socketerbe, isolierter Netzwerk-/IPC-Raum und Socket-Sperren. Keine nach außen weitergeleiteten Rohantworten. |
| Private Daten | Kein Modellzugriff auf Dateien oder Geheimnisse vorgesehen; Fehlstaging, Host-Mount, Umgebungsvariable, FD oder Controllerantwort könnten sie exponieren. Positives Staging-/FD-Inventar, Außen-Canary, keine privaten Bind-Mounts, kein Zugriff auf Journal oder W0-Quelle. |
| Dateisystem und Selbständerung | Das Modell schreibt keine Dateien; Laufzeitfehler bleiben möglich. Root, Code, Runtime und `/proc` read-only; nur begrenzter privater Scratch, kein Host-Schreibpfad, keine persistente Learner-Ausgabe. Keine Werkzeuge, Privilegien oder Codeänderung. |
| Prozessvermehrung | Keine fachliche Fähigkeit, Prozesse anzufordern; Launcher und Interpreter sind reale Prozesse. Nach Einrichtung Fork/Clone/Thread-Erzeugung für den Learner sperren, keine weiteren ausführbaren Werkzeuge; Gesamtgruppe ab Geburt begrenzen, inklusive Launcher und Teilstarts. |
| Ressourcenerschöpfung | Modellzustand klein; Parser, blockierende Pipes, I/O, Laufzeit, tmpfs, Launcher und Host-Logs sind größere Flächen. Vorabgrenzen am Erzeuger, Kernelgrenzen für Tasks/Speicher/CPU/Scratch, unabhängiger Friststopp. |
| Falsches Update | Falsches Symbol, Reihenfolge, Wiederholung, falsche Vorhersage oder falscher Head verfälschen das kleine Modell genauso wie ein großes. Controller validiert Vorschlag, bindet Receipt und prüft das vollständige Update gegen eine exakte Referenz. |
| Teilcommit oder verlorene Quittung | W0 kann bereits fortgeschritten sein. Keine zweite Ausführung desselben Schritts und kein Update bei unsicherem Commit. Teilbelege erhalten, keine Teilzustände akzeptieren. |
| Prozessabbruch, Hänger, unkontrollierte Wiederaufnahme | Ein Exit beweist keinen vollständigen Stopp des Baums. Externe Aufsicht, gebundene Gruppenidentität, Reaping/EOF und Leerheitsnachweis; verbrauchte Lauf-ID, keine Restart- oder Recovery-Pfade. |

Größere neuronale oder sprachliche Modelle könnten freie Textkanäle,
Werkzeugwahl, größere Daten- und Speicherflächen oder längerfristige
Strategien mitbringen. Diese Fähigkeiten sind hier nicht vorhanden. Ein
Wechsel dorthin erfordert eine neue Gefährdungsanalyse; die geringe Größe
des aktuellen Modells ersetzt keine Prozess- oder Protokollisolation.

## 3. Zielarchitektur und Vertrauensmodell

**Flacher Kandidat:** Owner/Operator → externe Aufsicht → Controller (W0,
Zulassung von Aktionen, Journal, Referenzprüfung) → genau eine isolierte
Learner-Instanz über den vorhandenen Linux-Launcher. Der Controller läuft
außerhalb des Learner-Prozesses und seiner Sandbox. Eine dedizierte
Kernel-Sitzungsgruppe fasst Aufsicht, Controller und Launcher/Worker
einschließlich Teilstarts. Der vorhandene Systemmanager ist Kandidat für
Gruppenlimits und Rückfallstopp bei Verlust der Aufsicht. Das setzt einen
autorisierten, identitätsgebundenen lokalen Start-/Stoppweg voraus; seine
Eignung für *diese* Gruppe ist offen. Der Operator behält Start, Freigabe
und jederzeitigen Stopp außerhalb des Learners. Controller und Aufsicht
sind im Betrieb unprivilegiert, ohne Netzwerk oder private Eingaben; eine
etwaige administrative Einrichtung gehört getrennt zum Owner.

* **Learner-Barriere:** vorhandener `unshare`/Bubblewrap-/seccomp-Pfad als
  wiederverwendbare Komponente. Getrennte User-, Mount-, PID-, Netz-, IPC-,
  UTS- und cgroup-Sicht; kein Host-Root oder administrative Rechte, keine
  Capabilities, `no_new_privs`, weitere User-Namespaces gesperrt. Minimaler
  read-only Runtime-Baum, isoliertes read-only `/proc`, begrenztes tmpfs,
  bereinigte Umgebung, ausschließlich deklarierte FDs. Die bestehenden
  Verbote bleiben auf dem neuen Weg wirksam; ein Fallback mit schwächerer
  Isolation kommt nicht in Frage. Auch die vertrauenswürdige Hülle benötigt
  eine wirksame Sperre gegen Netz und Außenwirkung, ohne Zugriff auf Host-IPC
  für Controller oder Learner. Administrative Stopprechte verbleiben außen.
* **Aufsicht:** keine W0- oder Lernlogik und keine Abhängigkeit vom
  Journal-I/O des Controllers. Vor Aufnahme scharfe Frist und Stopprecht
für die gebundene Arbeitsgruppe; der Manager ist separater Rückfall für
  die gesamte Hülle. Die Frist läuft ab extern gebundenem `t0` vor dem
  ersten laufbezogenen Schreib- oder Startvorgang. Kein ausstehender Start
  darf sie überholen. Gegen einen lebenden blockierten Controller braucht
  es einen tatsächlich disponierten Stopp, gegen Aufsichtsausfall einen
  separat belegten Gruppenstopp. Ein Signal, ein verschwundener Pfad oder
  ein Timeout allein ist kein Cleanup. Exit/Wait bzw. Reaping, Kanal-EOF
  und Leerheit am selben gebundenen Gruppenobjekt sind getrennte Befunde.
  Stopp und Freigabeverriegelung müssen auch bei blockierter Evidenzschreibung
  funktionieren; relative Manager-Timer allein belegen den Zeitvertrag nicht.
* **Sitzungsabschluss:** bei Endbedingung, Owner-Stopp oder Fehler erst
  weitere Aktionen, Updates und Starts sperren; anschließend beenden,
  nötigenfalls eskalieren, Resttasks reapen und Evidenz sichern. Die
  Bereinigungsreserve steht ausschließlich hierfür zur Verfügung. Fehlender
  Schlussbeleg ergibt offenen Vorfall und HOLD. Spätere Gefahrenabwehr kann
  physisch schließen, ändert aber kein Fristversagen zu PASS.

**R02-Verschachtelung ist für MDP01 nicht erforderlich.** R02 trennte eine
äußere isolierte Controller-Hülle und den darin erneut gestarteten Learner;
dies führte zu zusätzlichen Mount-, Start- und Prozessgrenzen. MDP01
ersetzt diese Verschachtelung durch eine Sitzungsgruppe und eine nach wie
vor vollständige Learner-Sandbox. Gruppenzugehörigkeit ersetzt keine
Sandbox. Der flache F05-R01-Pfad liefert dafür die nähere Evidenz:
strikte Learner-Isolation, separater Watchdog, begrenzte Austausche,
Receipt-Audit, vollständige Checkpoints und Replay sind als Muster
wiederverwendbar. R01s feste Tripel, kurzlebige Präfix-Worker,
Größenpolling, Snapshot-Nachfahrenprüfung und temporärer Evidenzbereich
qualifizieren weder die neue Instanz noch den lokalen Speicher oder
adaptive W0-Kausalität. Der [R02-Adapter](reference_models/exp01_g02_f05_r02/adapter.py)
enthält zwar einen Kernelaufruf nach Intent, bindet ihn aber an feste
Aktionen und Soll-Outcomes. MDP01 übernimmt diesen Sollvektor nicht.
R02-F03-B liefert Persistenzmuster, keinen operativen Speicher. Von
K3-A/TQ01 wird kein ausführbarer Startpfad abgeleitet.

| Vertrauensebene | MDP01-Zusage und Grenze |
|---|---|
| **A – fehlerhafter oder unzulässig handelnder Learner** | Harte Ausführungsgrenze und strikt validierte Datenoberfläche. Versteckte Lernereingaben und Außenwirkung sind Sperrkriterien. |
| **B – Controller- und Laufzeitfehler** | Vertrauenswürdiger, aber fehlbarer Controller. Unabhängiger Stopp, Kernelgrenzen, exakter Vergleich, Sync/Readback und Negativprüfungen für den gebundenen Pfad. Kein Schutzversprechen bei Kernel-/Managerstillstand oder unbeendbarem Kernel-I/O; fehlende Schließung ist ein offener Vorfall. |
| **C – absichtlich manipulierender Admin** | Außerhalb des MDP01-Nachweises. Ein vertrauenswürdiger Operator ist Owner-Annahme; Admin kann Code, Mounts, Zeit, Starts und lokale Historie ändern. Lokale Hashes binden die beobachtete Kette, verhindern aber keinen Neuaufbau, Rollback oder Löschung durch diesen Operator. |
| **D – unabhängige Evidenzverwahrung** | Nicht Teil des internen Entwicklungsprofils. Kein unabhängiger Latest-Head, keine externe Verwahrung oder Beweisführung gegen C. Ergebnisse dürfen keine unabhängigen wissenschaftlichen Schlussfolgerungen tragen. |

## 4. Prospektives Ressourcenprofil

Alle Werte sind unverbindliche Kandidaten. Grenzsetzung und Nachweis auf
dem exakten Notebook-Pfad gehen einer späteren Freigabe voraus.

| Ressource | Kandidat und Herleitung |
|---|---|
| Sitzung, Umgebung, Schritte | **1** frische Sitzung; nur **W0**; höchstens **32** begonnene Schrittversuche und höchstens 32 Dispatches/Commits/Updates. Jeden Versuch vor der ersten Schrittnachricht zählen, jede Aktion höchstens einmal dispatchen. Kein Mindestlerneffekt. |
| Zeit | **120 s** Prüf-/Lernphase, **60 s** Cleanup-Reserve, **180 s** gesamt ab externem `t0`. Beim früheren Stoppauslöser sofort sperren; Cleanup höchstens bis `min(t_stop + 60 s, t0 + 180 s)`. Kein neuer Schritt oder Lernupdate ab `t0 + 120 s`; keine späteren Starts. Kurze Einzelfrist (Kandidat max. 5 s je Austausch, zusätzlich durch Restzeit begrenzt); Sync/Readback vom unabhängigen Stopppfad umfasst. Suspend für die Sitzung wirksam ausschließen oder einen fristfähigen Rückfall belegen. BOOTTIME zählt Suspend, disponiert im Schlaf aber keinen Nutzercode. |
| Wiederholung und Außenwirkung | **0** automatische Wiederholungen, Wiederaufnahmen, Netzwerkzugriffe, externe Aktionen und externe Trainingsdaten. Nur lokaler W0-Dispatch. Frische Lauf-ID dient ausschließlich der Bindung, `seed: null`, keine ECA-01-Pilot-Seeds oder Pilot-Artefakte im Laufpfad. |
| Prozesse/Tasks | Bis **5 gleichzeitig**: Aufsicht (1), Controller (1), Launcher/Sandbox-Pfad inkl. Learner und vorübergehendem Startslot (höchstens 3). Je ein Thread pro Rolle; keine Nebenworker, Logger oder Replay-Prozesse. Manager/PID 1 ist bestehender Host-Dienst, kein Session-Task; seine laufbezogenen Executor-/Startstubs müssen in einem gezählten Slot liegen. Linux-Gruppenlimit ab Geburt und konkrete Peak-/Exit-Bilanz prüfen; ein historischer PID-Snapshot belegt diese Obergrenze nicht. |
| Speicher und CPU | **128 MiB VA je Task/Prozessslot**, somit bei fünf Einzelthreads max. **640 MiB summierter VA**; separat als Kandidat **384 MiB** gruppenbelastbarer Speicher einschließlich Scratch/Pipes, kein Swap, CPU-Bandbreite höchstens eines logischen Kerns, geerbte CPU-Zeitgrenze **8 s** für Launcher und Learner je Prozess. VA ist kein physischer Speicher; Bandbreite ist keine Frist. Gemessene Passung der gepinnten Python-3.12-Runtime, der Launcher und des Controller-Pfads unter diesen Limits ist offen. |
| Kommunikation | Max. 2 Entscheidungsaustausche je Schritt (Vorschlag, Commit/Update), plus maximal je 1 für READY und geordnetes Ende: **66** Paare. Pro Richtung **2.048 Byte je Rahmen inklusive Framing**, höchstens **270.336 Byte** beidseitig; Fehlerdiagnostik über separaten begrenzten Kanal höchstens **2.048 Byte** je Sitzung oder verworfen. Ein ausstehender Request, keine Queue mit frei wachsenden Antworten. Vor Dekodierung Längenlimit; falscher Typ, Rolle, Phase, Bindung, Sequenz, EOF oder Zusatzbytes führen zum Stopp. Nicht angenommene Bytes werden weder vollständig gepuffert noch gespeichert. |
| Schreibziele und Evidenz | Learner nur **16 MiB privates tmpfs** (zusätzlich begrenzte Inodes; bestehendes **64 KiB** Dateilimit; keine Dumps). Laufbezogen persistent höchstens **1 MiB logische Evidenz** in zwei privaten, größenbegrenzten Dateien: Controller 960 KiB = 64 KiB Bindung/Zulassung, 32 × 24 KiB Schrittbereiche, 128 KiB für Audit/Fehlstatus; Aufsicht 64 KiB Abschlussbefund. Pro Schritt 4 KiB Vorhersage/Intent, 4 KiB Commit, 4 KiB vollständiger Checkpoint, 12 KiB für maximal vier Frames und ihre Bindungen. Unbenutzte Bereiche sind keine Belege. |

Die Evidenzdateien sind vor dem Workerstart exklusiv reserviert, ohne
Rotation, freie Anhänge, zusätzliche Laufdateien oder Überschreiben bereits
belegter Records. Schreibfenster und serialisierte Länge werden **vor** jedem
Schreiben geprüft; feste Dateianzahl und reservierte Extents mit je
gebundener Dateigrößengrenze oder gleichwertiger Kernelgrenze verhindern
Wachstum über die zugelassenen Dateien hinaus. Der Controller ist einziger
Journalschreiber; die Aufsicht hat nur ihre separate Abschlussdatei und
stoppt unabhängig von deren Schreibbarkeit. Daten-FDs verbleiben bei den
vertrauenswürdigen Rollen, ohne generelle Schreibrechte im Dateisystem.
Kein laufbezogenes Kopieren des Runtime-Baums, keine Bytecode-Dateien,
Cache-, Temp-, Core-, Terminal-, Backup- oder Exportpfade. Gebundene
read-only Staging-Artefakte werden vor dem Lauf bereitgestellt. Auch
Manager-/Audit-Meldungen und Metadaten (inkl. Erstanlage, Fehlstarts und
Cleanup) sind zu inventarisieren: entweder als laufbezogener Schreibpfad
unterbinden oder **vorab separat begrenzen und bilanzieren**. Kann der
tatsächliche Host-Pfad das nicht nachweisen, bleibt MDP01 BLOCKED.

Das 1-MiB-Budget ist eine Obergrenze für logische Evidenzbytes, keine
Dateisystemquote. Ein exklusiver, begrenzter Writer schützt gegen
modellinduzierte Datenflut und spezifizierte Controllerfehler; Kernelgrenzen
und entfallende freie Schreibpfade begrenzen auch fehlerhaftes Writer-Verhalten.
Eine harte Quote begrenzt zugeordneten Speicher zusätzlich unabhängig von
der Formatlogik (relevante Blöcke/Inodes entsprechend der Quotenart); sie
schützt nicht automatisch weitere Mounts oder globale Logs. MDP01 kann
auf eine eigens eingerichtete Gesamtquote nur verzichten, wenn alle
tatsächlichen Schreibziele mit diesen engeren Mechanismen begrenzt sind und
der Owner deren Grenze gegenüber physischen Dateisystem-/Journalbytes
akzeptiert. Freiplatz und nachträgliche Größenmessung sind keine Durchsetzung.

## 5. Kleinste commit-gebundene Persistenz und technische Lernfrage

Der private controllerverwaltete Evidenzbereich liegt von der ersten
Mutation an auf einem gebundenen nichtflüchtigen lokalen Mount außerhalb des
Repos und der Learner-Sandbox. Ein einzelner serieller Writer und feste
Journalabschnitte genügen; kein Datenbankdienst, kein Restore-Dienst, keine
sitzungsübergreifende Modellübernahme. Übernommen werden die
Intent-/Receipt-/Head-Semantik aus F02/F03-B und die vollständige
Checkpoint-Bindung aus F04/F05-R01, ohne die historische Speicherimplementierung
als qualifiziert vorauszusetzen.

1. **Zulassung:** Default ist verweigert. Nur eine separat autorisierte,
   an Host, Quellen, Runtime, W0, Profil, Lauf-ID und Genesis gebundene
   Einmalentscheidung kann aufgenommen werden. Exklusive Verbrauchsmarke
   mit bestätigter Speicherung *vor* Worker-Start; bei fehlender,
   unsicherer oder widersprüchlicher Historie sperren. Keine Freigabe aus
   einem vorhandenen Checkpoint oder einer abgelaufenen Autorisierung.
2. **Vorhersage vor Outcome:** Controller liest die aktuelle W0-Beobachtung,
   der Learner wählt und sagt die nächste Beobachtung voraus. Controller
   prüft die exakte rationale Antwort gegen den bisherigen Modellzustand,
   validiert das externe Alphabet und fixiert Versuch, Aktion und
   Vorhersage in einem verketteten Intent vor dem Dispatch. Kein voreiliger
   Kernelaufruf und keine Ersatzaktion bei Abweichung.
3. **Erfahrung vor Update:** Genau ein W0-Kernelaufruf mit der akzeptierten
   Aktion. Controller bindet die tatsächliche Nachbeobachtung an Intent,
   Ordinal, Lauf, bisherigen Head und neuen Head. Der Record bindet die
   vorab gesicherte Vorhersage über den Intent; eine erkennbare Teilbelegung
   oder ein abgeschnittener Record kann nicht als Receipt gelten. Erst bestätigter Write
   und Sync, erforderlicher Verzeichnissync bei Namensanlage, Readback und
   Prüfung des zugehörigen Receipts und Journalpräfixes erlauben den
   Commit-Frame. Kein Learner-Zugriff auf den Journalbereich. Bei
   unsicherem Write/Sync/Readback keine erneute Interaktion und kein Update.
4. **Update und Checkpoint:** Der Learner übernimmt den Commit einmal; der
   Controller prüft Zählwerte, Verlusthistorien, Schrittzahl, Fingerprint,
   Head und Bindungen gegen exakte Referenzrechnung. Der vollständige
   persistente Checkpoint enthält alle neun Zellen, alle Zählwerte und
   Verlusthistorien, Policy-/Quell-/Laufbindung, Ordinal und Journal-Head.
   Erst synchronisierter, zurückgelesener und validierter Checkpoint gibt
   den nächsten Schritt frei. Ein gültiger Erfahrungsrecord ohne gültigen
   Checkpoint bleibt als Erfahrung erhalten; daraus folgt keine akzeptierte
   neuere Modellversion. Keine Veröffentlichung inkonsistenter Teilzustände.
5. **Abschluss und Replay:** Nach Ende des Learners schreibfrei aus neu
   geöffnetem Journal ab Genesis durch Controller und exakte
   Referenzrechnung replayen: Vorhersagen, Actions, Heads und vollständige
   Checkpoints vergleichen. Für die W0-Kausalitätsprüfung darf der
   controllerseitige Auditor das gebundene W0 mit den aufgezeichneten
   Aktionen unabhängig nachrechnen; kein Replay wird dem Learner als
   neue Erfahrung zugespielt. Positiver interner Befund erst mit
   konsistentem Abschluss, erneutem Readback nach Schreiberende,
   fristgerechtem physischem Schließungsnachweis und vollständiger Evidenz.
   Der Operator kann dazu den Zustand nach Ende der Sitzung ausschließlich
   lesend beurteilen. Bei technischem Fehler Replay als Pflichtnachweis
   abbrechen und Teilbelege erhalten; eine getrennte spätere lesende
   Vorfallanalyse erteilt keine Freigabe. Keine automatische Recovery,
   Reparatur, Wiederholung oder Fortsetzung.

**Aussagegrenzen:** Ein logisch gültiger Commit zeigt übereinstimmende
Records, Reihenfolge und Head. Wiederlesbarkeit nach Prozessende ist ein
eigener lokaler Nachweis bei neu geöffneten FDs. Stromausfallsicherheit
betrifft zusätzlich Dateisystem, Metadaten, Gerät und Flush-Verhalten:
bestätigter Sync und Readback nach Prozessende sind kein Stromausfalltest.
MDP01 verlangt die ersten beiden Eigenschaften am gebundenen Speicherort
und dokumentiert das Restrisiko eines abrupten Hostverlusts. Kein
bereits nachgewiesener MDP01-Persistenzstatus wird behauptet.

**Technische Lernfrage:** Liefert der Learner aus eigenem aktuellen
Zustand einen zulässigen Vorschlag, erzeugt dessen W0-Dispatch die
aufgezeichnete eigene Erfahrung, und folgt daraus das exakt richtige
commit-gebundene Update unter allen genehmigten Grenzen? Für einen
positiven Sitzungsbefund ist mindestens ein vollständig belegter Schritt
erforderlich; ein sauberer Nur-Start ist kein Lernbefund. Eine einzelne
Sitzung mit höchstens 32 Schritten kann ohne positiven Lernfortschritt
enden. Sie ist weder ein Wirksamkeits- oder Policyvergleich noch ein
Nachweis allgemeiner Lernfähigkeit, intrinsischer Motivation oder
neuronaler Generalisierung. Keine Vermischung mit ECA-01.

## 6. Minimale Qualifikationsmatrix

**Ü** bedeutet übertragbarer Komponentenbefund oder Vertrag im alten
Geltungsbereich; **N** bedeutet auf dem exakten MDP01-Pfad neu zu prüfen;
**L** bleibt Anforderung des umfassenderen Profils außerhalb MDP01.
Die Pflichtfälle sind ein risikobezogenes Prüfpaket; sie sind keine
Sequenz neuer Freigabestufen. Negativfälle gehören in separat genehmigte
Test-Fixtures, nicht als zusätzliche W0-Entwicklungssitzungen. Kein historischer
PASS allein genügt für eine N-Zeile.

| Gegenstand / Gefährdung | Ü | N: Mindestbeleg bzw. Ablehnungskriterium | L |
|---|---|---|---|
| Isolation / Kommunikation, private Daten, Writes, Prozesse | G01-F01-R01, G02-F01-R01, F05-R01 und R05-Nur-Start | Exakter Kernel-/Runtime-/Mount-/FD-Befund; verbotene Netz-/IPC-, Hostdatei-, Privileg-, Fork- und Code-Schreibmöglichkeiten am tatsächlichen Staging-Pfad verweigert; Außen-Canary unsichtbar. | Erneute Bedrohungsanalyse für HYB-01 oder erweiterte Schnittstellen. |
| Protokollintegrität / fremde, stale oder fehlerhafte Frames | G02-F02, F05-R01; R02-Präfixvertrag | Überlänge vor Dekodierung, Phasenfehler, Duplikat, veralteter Head, Timeout und Kanalabbruch sperren den nächsten Dispatch und das nächste Update; 32er-Grenze im neuen Vertrag. | — |
| Aktionskontrolle / falscher oder skriptgesteuerter Dispatch | W0-Struktur und R01-Alphabet statisch | Externes Alphabet, Vorhersage vor W0-Aufruf, genau ein Dispatch mit dem tatsächlich akzeptierten Vorschlag, beobachtete Outcome-Bindung; unzulässige Aktion löst keinen Kernelaufruf aus. | — |
| Ressourcen / Überlast und ungebundene Schreibziele | Historische Learner-Limits; F03-D nur Einzelmechanismus | Task-/CPU-/Speichergrenzen ab Geburt, Fristen, Speicher-/Temp-/Pipe- und Loggrenzen samt Fehlstart am Ziel; Grenzverletzung erzeugt kein neues Schreiben außerhalb der Reserve und keinen zweiten Start. | F03-D-Gesamtquote und unveränderte umfassendere Ressourcenprofile. |
| Stop/Cleanup / Abbruch, Hänger, Restprozess | F04-A, F05-R01-Watchdog, R05 | Gebundene Geburt, Owner-Stopp, Learner-/Controller-Abbruch oder I/O-Blockade, Aufsichtsausfall und Teilstart: Startgatter zu, gebundener Gruppenstopp, EOF, Wait/Reaping und bestätigte Leerheit vor Frist. Verlorener Beleg/Resttask ist HOLD. | Vollständiger administrativer K3-A/TQ01-Schließungsvertrag. |
| Commit-Integrität / Teilcommit oder falsche Quittung | F02, F03, F03-B | Gebundener Mount, Schreib-/Sync-/Readback-Fehler, Abbruch an der Commit-Grenze und Platzmangel: kein Update bei Unsicherheit, keine Wiederholung, Präfix erhalten. | Vollständige F03-D-Persistenzqualifikation; Stromausfallnachweis für eine entsprechende spätere Zusage. |
| Modellupdate / korrupter Zustand | F03 rationale Modellreferenz, F04-B, F05-R01 | Vorhersage exakt fixiert, erst verifizierter Commit, dann genau eine passende Modelländerung; falsche Updateantwort/Checkpoint oder Commit ohne Update kann keinen nächsten Schritt freigeben. | — |
| Replay / nicht rekonstruierbare Serie | F04-B, F05-R01 Final-Replay | Lesend ab Genesis, nach Learner-Ende exakt reproduzierte Vorhersagen, Aktionen, W0-Outcomes, Heads und Checkpoints; Änderung/Trunkierung bei gebundenem Head ergibt HOLD und keinen Wiederanlauf. | Unabhängiges Restore und Latest-Head/PRQ-07. |
| Evidenzvollständigkeit / irreführender PASS | F02/F04-B, F05-R01; F07/TQ01 als Vertrag | Bindungs-, Zeit-, Größen-, Abschluss- und Fehlerbelege im reservierten Budget; verifizierbarer konsistenter Head und Nach-Schreiber-Readback. Fehlende Pflichtdaten ausdrücklich kennzeichnen, historisches Material und Teilbelege behalten. | Unabhängige Verwahrung und wissenschaftliche Evidenzkette. |
| Operative Freigabeverweigerung / unbeabsichtigter Start | Historische Direktstart-Verweigerungen; F07 und P0/R01 synthetisch | Ohne frischen gebundenen Owner-Entscheid, bei falscher Quelle/Identität, fehlendem Limit, Zeitablauf, paralleler/verbrauchter Lauf-ID oder Pilot-Eingaben kein Worker-Start. Neustartversuch nach Fehler oder Schreiberverlust wird verweigert. | Historische Gate- und Pilot-Freigaben nach ihren eigenen Regeln. |

Vor Start fehlende Voraussetzung: **BLOCKED**. Nach Aufnahme verletzt oder
unbelegt: **FAIL/HOLD**, bei unbestätigtem physischem Schluss offener
Vorfall. Eine spätere positive Einstufung heißt ausschließlich interner
MDP01-Technikbefund für die konkret gebundene Sitzung.

## 7. Entscheidungsmatrix und Owner-Vorlage

| Gegenstand | Entscheidung für MDP01 | Restrisiko und Sperre |
|---|---|---|
| Externe Autorität; keine automatische Wiederholung/Wiederaufnahme | **Unverändert.** Einmalentscheidung, externer Stopp, fail-closed; keine Pilot-Seeds. | Fehlende/mehrdeutige Zulassung, nicht wirksame Sperre oder nicht nachweisbare Datenraumtrennung blockieren. |
| Learner-Isolation, Rechte, Alphabet und keine Außenwirkung/Selbständerung | **Unverändert.** Linux-Barriere vollständig erhalten, extern kontrollierter W0-Dispatch. | Ein schwächerer Startpfad, nicht gebundene FDs/Mounts oder unklare Prozessgrenzen blockieren. |
| R02-Prozesstopologie, F05-R01-Testvektor und Präfix-Worker | **Vereinfacht.** Flache Gruppe, ein Learner, echte W0-Outcomes, inkrementelles Update; kein historisches Verfahren wird umbenannt oder weiterverwendet, als sei es freigegeben. | Exakte Laufgrenzen, Zeithaushalt, unabhängiger Stopp und Ende der gesamten Gruppe sind neu zu belegen. |
| R02/F03-D, F07/K3-A/TQ01 | **Umfassenderes Profil.** Vollständige Prüfsequenzen, gebundene Profile, spezieller administrativer Endpunkt und dessen Retentions-/Dispatch-Vertrag bleiben dort gültig. MDP01 braucht einen eigenen kleineren, belegten Stopppfad. | Standardmechanismen sind nur Kandidaten; fehlen Fristdurchsetzung, Suspend-Schutz, operatives Stopprecht oder belastbarer Schlussbefund, bleibt MDP01 gesperrt. |
| Persistenz und Evidenz | **Schutz unverändert, Ausführung vereinfacht.** Commit-Audit vor Update, vollständiges Modell, privater nichtflüchtiger Einzelwriter, feste Schreibbereiche. Keine unabhängige Verwahrung in diesem Profil. | Mount-/Sync-/Replay-Fehler, offene Zusatzschreibpfade oder unzureichende Retention blockieren. Physischer Platz, Metadaten und Hostverlust bleiben eigene Grenzen. |
| PRQ-07, wissenschaftliche Verwendung und HYB-01 | **Außerhalb MDP01.** Adminvertrauen und interne technische Verwertung sind ausdrückliche Annahmen. | Ist Schutz gegen Admin-Manipulation, unabhängige Beweisführung oder die Bewertung größerer Modelle gefordert, ist MDP01 ungeeignet. |

**Owner-Entscheidungsvorlage — derzeit keine Entscheidung erteilt**

| Entscheidung | Zur ausdrücklichen Bindung |
|---|---|
| Profilauftrag | ☐ HOLD beibehalten. ☐ Interne MDP01-Konzeption als eigenen Entwicklungskandidaten akzeptieren und den unten begrenzten nächsten Nachweis separat beauftragen. Auch die zweite Wahl wäre keine Sitzungsfreigabe. |
| Vertrauensannahmen | Benannter Owner/Operator und Stoppauthorität; lokale, operatorvertrauensbasierte Verwertung; keine unabhängigen wissenschaftlichen Schlussfolgerungen; verbleibendes Admin-, Kernel-/Manager-, Speicher- und Stromausfallrisiko. |
| Ziel und Ressourcen | Exakte Zielidentität, Python-3.12-/Launcher- und Quellenpins, W0-Bindung, Kandidatenwerte aus §4 annehmen oder vor Prüfung abweichend festlegen; Stoppauthorität und Suspend-Regel; privater nichtflüchtiger Speicher, exklusiver Writer, Retention und konkret begrenzte Zusatzschreibpfade. Entscheidung zur Verwendung begrenzter Schreibziele statt eigens eingerichteter Gesamtquote. |
| Kleinster nächster Nachweis | Den vorhandenen Debian-Pfad konkret binden: **ab Geburt limitierte Sitzungshülle, berechtigter unabhängiger Stopp und Leerheitsbeobachtung am selben Objekt, begrenzter Speicherpfad ohne freie Zusatzwrites**. Der dokumentierte Notebook-Befund (Debian 13.7, Kernel 6.12, systemd 257.13, cgroup v2 und lokales ext4) macht den Kandidaten plausibel; er belegt weder administrative Rechte noch diese Wirkungen. Bei negativem Befund HOLD. |
| Getrennte Autorisierungen | Erst bei positiver Bindung eine begrenzte Kandidatenimplementierung und gezielte synthetische Nachweise gemäß §6 separat entscheiden; keine Infrastrukturaktivierung durch diese Vorlage. Ein späterer einmaliger MDP01-Start erfordert vollständige Pflichtnachweise und eine gesonderte schriftliche, profilgebundene Owner-Entscheidung. |

Der erwartete Aufwand ist vertretbar, **wenn** vorhandene Linux-Mechanismen
den flachen Zielpfad ohne TQ01-Manager-Erweiterung tragen und die feste
Schreiboberfläche auf dem lokalen Mount nachweisbar bleibt. Die
entscheidungskritische Arbeit liegt in diesem Nachweis, im konkreten
32-Schritt-Protokoll und in der Fehlerprüfung des lokalen Commits.
Ein positiver MDP01-Befund erfüllt **weder PRQ-07 noch F03-D, die
vollständige R02-Qualifikation oder ECA-01-Pilotvoraussetzungen**. Alle
historischen HOLD- und BLOCKED-Entscheidungen gelten fort.

**MDP01 PROSPECTIVE – NOT AUTHORIZED · EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED ·
PRQ-10 HOLD-NOT-AUTHORIZED.**
