# EXP-01-MDP01-F01 — Minimal Session Controller Implementation and Synthetic Qualification v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

**Stand: 25.12.2026**

| Entscheidung | Ergebnis |
|---|---|
| MDP01-F01 IMPLEMENTATION | **COMPLETE** für den genehmigten synthetischen Entwicklungsumfang |
| SYNTHETIC QUALIFICATION | **PASS** — 24/24 Prüfungen |
| DEBIAN TARGET QUALIFICATION | **ausstehend** |
| EXPLORATION AUTHORIZATION | **NOT AUTHORIZED** |

**Owner-Entscheidung (25.12.2026):** MDP01 ist als Entwicklungskandidat
genehmigt. Die Genehmigung umfasst die isolierte Python-Entwicklungsimplementierung
und synthetische Entwicklungstests mit festen Testdaten. Tatsächliche
Explorations- oder Erfahrungssitzungen sind nicht genehmigt. W0 bleibt die
prospektive Umgebung. Der produktive Start- und Umgebungspfad ist hart gesperrt.
**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## Quellen und Architektur

Die [Implementierung, Prüfkommandos und das SHA-256-Manifest](reference_models/exp01_mdp01_f01/README.md)
binden das lokale [MDP01-Profil v0.1.0](ECA-01-EXP-01-MDP01-Minimum-Development-Profile-v0.1.0.md),
historische Quellen, Dokumente und die neuen ausführbaren Module. Die Manifestprüfung
verglich die Arbeitsquellen mit SBC-02, soweit sie dort vorhanden sind.
Das MDP01-Profildokument wurde als vorhandene lokale Quelle separat gehasht.

| Baseline | Commit | Tree | Inventar gegen Commit-Blobs |
|---|---|---|---:|
| SBC-01 | `f8d73886990f3ce3647ce07046fd5f5897f92c71` | `906b7d1364c4eed9a5bce6b21845c286f358d134` | 54/54 |
| SBC-02 | `a392ae13df3472d629600e30764a3b7a30107193` | `e714e613d84c3e300d627ab89ac7853d454641ee` | 40/40 |

SBC-01 ist Vorfahr von SBC-02. Die gebundenen historischen Befunde wurden
als Quellen geprüft; historische Zielsystemläufe wurden nicht wiederholt.

| Ursprung | Konkrete Verwendung in F01 |
|---|---|
| G01-F01-R01, G02-F01-R01 | Runtime-Trennung und Linux-Isolation als Anforderungen an den späteren Zielpfad; Launcher und Probe sind quellengebunden und wurden nicht gestartet. |
| G01-F02 | Unveränderter privater SQLite-Einzelwriter: persistenter Intent, Erfahrungscommit, getrenntes Receipt, Finalisierung und lesender Präfixaudit. |
| G01-F03, G02-F02 | Unveränderter statistischer Learner; neues, versioniertes Byte-Protokoll für einen Vorschlag und einen Commit pro Versuch. Größenprüfung kommt vor Dekodierung. Die Antwort muss Sitzung, vorherigen Head, Phase und Request-Hash binden. |
| G02-F03 | Controllerseitiges Einmal-Gate prüft die tatsächliche Datenbank und Receipt-Datei. Ein syntaktischer Commit-Frame allein reicht nicht. |
| G02-F04 A/B, F05-R01 | Vollständiger Modellcheckpoint; Veröffentlichung mit synchronisiertem Pending, exklusivem Link, Verzeichnissync und exakt geprüftem Readback. Exakte rationale Referenz aus F05-R01 dient als separater Testvergleich. |
| R02-F03-B | Descriptor- und Privatheitsprüfungen aus `durability.py` für DB, Receipt und Verzeichnisse; Sync vor Gate-Audit. Kein qualifizierter Mount aus R02 übernommen. |

Die Integration hat einen seriellen Controller, einen festen synthetischen
Environment Adapter, einen logischen Learner-Endpunkt und eine kleine
Sitzungsaufsicht. Der Controller erwartet eine öffentliche Beobachtung, prüft
Modell und Journal-Head, fordert den Vorschlag an und prüft das Aktionsalphabet
sowie die exakte Vorhersage. Der verkettete Intent wird synchronisiert und
zurückgelesen, bevor der Adapter genau ein vorab festgelegtes Outcome freigibt.
Nach Journalcommit, Receipt-Prüfung und Einmalfreigabe wird der Learner genau
einmal aktualisiert. Der Controller akzeptiert das Update erst nach vollständig
geprüfter Modellantwort und Checkpoint-Veröffentlichung. Bei Fehlern sperrt
HOLD alle weiteren Schritte; Commit- und Teilbelege bleiben erhalten.
Ein vorhandener Sitzungsordner wird nie als Writer geöffnet.

Der Learner erhält das bestehende Beobachtungs- und Aktionsalphabet, die
Gleichverteilung als Prior, den eigenen Modellzustand, die öffentliche
Beobachtung und beim Update die soeben verifizierte Erfahrung. Er erhält
keinen Fixture-Vektor, keinen zukünftigen Outcome, keine Orts-ID, keine
Übergangstabelle und keinen Evidenzpfad oder Writer. Die neun Kontexte, 27
Zählwerte, prequential Brier-Loss, lokaler Fortschritt, Novelty-Term und
ursprüngliche Tie-Regel (`observe`, `explore`, `switch`) bleiben unverändert.

Die neue Hülle enthält keine R02-Sandbox im Controller, keine Präfix-Worker
pro Schritt und keine allgemeine Aufsichtsarchitektur. Der synthetische
Byte-Endpunkt ruft das gepinnte, reine Modell im selben Python-Prozess auf;
die Schnittstelle ist damit funktional getrennt, aber keine OS-Sicherheitsgrenze.
Für die spätere flache Topologie bleibt der Controller außerhalb eines
vollständig isolierten Learner-Prozesses. HYB-01, K3-A und TQ01 sind keine
Implementierungsvoraussetzungen.

## Synthetische Entwicklungsqualifikation

Zuerst wurden auf Python 3.12.16 der Arithmetikvergleich und der feste
Acht-Schritt-Vektor geprüft (2/2). Danach bestanden alle 24 F01-Tests. Die
bestehende Offline-Repo-Testsuite bestand separat mit 129/129 Tests. Die
F01-Testdaten haben `seed: null`; die Sitzungs-UUID ist eine vom Fixture
unabhängige Identität. F01 hat keine Pilot-Seeds und keinen W0-Dispatcher
verwendet. Die bestehende Repo-Suite enthält separate historische Tests von
Seed-Metadaten und technischen Entwicklungsläufen; sie liefert keine
MDP01-Sitzungsevidenz.

| Schritt | Öffentliche Beobachtung | Aktion | Vorhersage (`plain`, `marked`, `textured`) | Synthetisches Outcome | Brier vor Update |
|---:|---|---|---|---|---:|
| 1 | plain | observe | 1/3, 1/3, 1/3 | plain | 2/3 |
| 2 | plain | explore | 1/3, 1/3, 1/3 | marked | 2/3 |
| 3 | marked | observe | 1/3, 1/3, 1/3 | marked | 2/3 |
| 4 | marked | explore | 1/3, 1/3, 1/3 | plain | 2/3 |
| 5 | plain | switch | 1/3, 1/3, 1/3 | plain | 2/3 |
| 6 | plain | observe | 1/2, 1/4, 1/4 | plain | 3/8 |
| 7 | plain | explore | 1/4, 1/2, 1/4 | marked | 3/8 |
| 8 | marked | switch | 1/3, 1/3, 1/3 | marked | 2/3 |

Finale Zählwerte nach Beobachtung und in kanonischer Aktionsreihenfolge:
`plain`: `(3,1,1)`, `(1,3,1)`, `(2,1,1)`; `marked`: `(1,2,1)`, `(2,1,1)`,
`(1,2,1)`; `textured`: je `(1,1,1)`. Der Replay vergleicht auch die vollständigen
Verlusthistorien und Modellbindungen jedes Schritts. Das ist eine
Funktionsprüfung, kein Wirksamkeits- oder Policyvergleich.

| Prüfungen | Ergebnis |
|---|---|
| MDP-F01-T01/T02 | PASS — exakter F05-R01-Referenzvergleich; acht synthetische Intents, Commits, Updates und Checkpoints. |
| MDP-F01-T03–T06 | PASS — unzulässige Aktion, fehlerhafte/übergroße Frames, fremde Identität und veralteter Head verweigert. |
| MDP-F01-T07–T09 | PASS — fehlender Commit, manipuliertes Receipt und erneutes Update verweigert. |
| MDP-F01-T10/T11 | PASS — Abbrüche vor/nach SQLite-Commit, nach Receipt-Sync und nach Finalisierung; Fehler vor Checkpoint-Link belässt Pending und sperrt den nächsten Schritt. |
| MDP-F01-T12 | PASS — lesende Rekonstruktion ab Genesis nach Schreiberende; manipulierter Checkpoint erkannt. |
| MDP-F01-T13–T15 | PASS — 32 abgeschlossene Schritte, Schritt 33 verweigert; Arbeits-/Austauschfrist, Rücksprung der Uhr sowie Kommunikations- und Evidenzgrenzen geprüft. |
| MDP-F01-T16–T19 | PASS — Unterbrechung führt zu HOLD; simulierter Stopp mit Resttask, fehlendem EOF, Fehler oder Fristablauf ergibt keinen Abschluss; Wiederaufnahme und operativer Start gesperrt. |
| MDP-F01-T20 | PASS — SHA-256-Pins, Baseline-Bäume und Inventare verifiziert. |
| MDP-F01-T21–T24 | PASS — ungültige Beobachtung, falsche Sequenz, falscher Modellinhalt, fehlerhafter Checkpoint-Readback und zu spät fertiggestellter Commit sperren die Fortsetzung; Intent ist vor Outcome gebunden. |

## Ressourcenbefund

- **Schritte und Zeit:** 32 Schrittversuche. Die monotone Uhr startet vor
  laufbezogenen Schreibvorgängen. Die Arbeitsphase endet nach 120 s, jeder
  Austausch nach spätestens 5 s oder früher an der Arbeitsgrenze. Cleanup
  endet spätestens bei `min(t_stop + 60 s, t0 + 180 s)`. Die Uhr und der
  Gruppenstopp wurden synthetisch geprüft; laufende blockierende Aufrufe
  werden durch diesen kooperativen Vertrag nicht präemptiv gestoppt.
  Automatische Wiederholungen, Netzwerkzugriffe und externe Aktionen: 0.
- **Tasks und Speicher:** synthetisch ein Python-Prozess mit einem
  Session-Thread, ohne Worker-, Logger- oder Replay-Prozess. Zwei aktuelle
  Modellkopien (je neun Zellen, höchstens 32 gespeicherte Verluste), genau
  ein ausstehender Austausch und ein Audit eines Präfixes mit maximal 32
  Records. Der größte gemessene Prozess-RSS des vollständigen Testprozesses
  war 30.368 KiB, einschließlich Testharness und geladener Module. Daraus
  folgen keine VA-, CPU- oder Gruppenlimits für den Zielpfad.
- **Kommunikation:** `32 × 2 × 2 × 2.048 = 262.144` Byte für beide Richtungen
  einschließlich LF, ohne READY-/Ende-Rahmen und ohne Diagnosekanal. Gemessen
  26.043 Byte beim Acht-Schritt-Vektor (größter Rahmen 1.330 Byte) und
  106.897 Byte beim Grenzvektor (größter Rahmen 1.398 Byte).
- **Evidenz:** 128 KiB SQLite-Seitenbudget nach Anlage des festen F02-Schemas,
  zwei 1-KiB-Kopfdaten-/Abschlussdateien und 32-mal maximal 4 KiB Intent,
  4 KiB Receipt und 8 KiB Checkpoint. Summe: **657.408 Byte** logischer
  persistenter Nutzdatenrahmen. Die Pending-Datei belegt beim Publizieren den
  betreffenden Checkpoint-Slot; Link und Pending können kurz denselben Inode
  benennen. Gemessen 57.408 Byte regulärer Dateien für den Acht-Schritt-Test
  und 183.785 Byte für den 32-Schritt-Grenztest einschließlich dessen
  HOLD-Befund. SQLite-Rollbackseiten, Dateisystemmetadaten, physische
  Belegung und Host-Logs sind nicht in diesem logischen Vertrag enthalten.

Commit, Sync und erneutes lokales Lesen waren Gegenstand der Tests. Das
qualifiziert weder unabhängige Verwahrung noch reale Stromausfallsicherheit oder
eine harte Dateisystemquote. Die künstlichen Fehlerzeitpunkte belegen auch
keinen tatsächlichen Gruppenstopp. Kein F03-D-, R02- oder K3-A-Ressourcenprofil
ist auf F01 übertragen worden.

## Offene Zielsystemnachweise und vorgeschlagene Debian-Prüfung

Alle folgenden Gegenstände sind **ausstehend** und benötigen eine gesonderte
Owner-Entscheidung für den exakt gebundenen Zielpfad:

1. **Isolation des integrierten Learners.** Python-3.12-Runtime und
   bestehenden G01/G02-R01-Launcher pinnen. Den flachen Pfad zunächst mit
   einem festen Testworker prüfen: Namespaces, read-only Mounts, Capabilities,
   `no_new_privs`, seccomp, FD-Inventar, nicht sichtbare Außen-Canary und
   fehlender Journalzugriff. Netz/IPC, Prozessvermehrung und unzulässige
   Schreibpfade müssen für die jeweils betroffene Rolle gesperrt sein.
2. **Fristgerechter Gruppenstopp.** Sitzungsgruppe ab Geburt und Stopprecht
   außerhalb des Controllers binden. Stopp bei blockiertem Controller-I/O,
   bei Teilstart und nach Verlust der Aufsicht am selben Gruppenobjekt
   prüfen. Externen Fristbeginn und Suspend-Regel festlegen; Auslösung und
   Ende getrennt messen.
3. **Vollständiger Prozess-Cleanup.** Für Normalende, Learner-Abbruch,
   Resttask und Operator-Stopp jeweils EOF, Wait/Reaping und Gruppenleerheit
   innerhalb der Reserve belegen. Ein Signal allein genügt nicht.
4. **Durchsetzbare Schreib- und Ressourcengrenzen.** Tatsächliche
   Prozess-/Threadspitze des flachen Pfads einschließlich Launcher und
   Teilstarts messen. An der konkreten Gruppe Task-, Speicher-, CPU- und
   Scratch-Limits einschließlich Fehlstarts prüfen. Persistente Schreibziele,
   SQLite-Sidecars, Staging und Manager-Logs vollständig bilanzieren; das
   Betriebsformat muss die in MDP01 verlangte vorab begrenzte Schreiboberfläche
   (feste Dateien oder gleichwertige Durchsetzung) erst nachweisen.
5. **Nichtflüchtiger Erfahrungscommit.** Privaten lokalen Mount und dessen
   Optionen binden. Fehler an DB-Commit, Receipt-Sync, Verzeichnissync und
   Checkpoint-Veröffentlichung auf diesem Pfad prüfen, einschließlich
   Platzmangel und Writer-Ende. Nach Writer-Ende unabhängig mit frisch
   geöffneten Deskriptoren gegen den erwarteten Head lesen.
6. **Kontrollierter Sitzungsabschluss.** Startverriegelung, unverbrauchte
   Lauf-ID, Abschlussbeleg und Replay am konkreten Zielpfad prüfen.
   Ein fehlender oder verspäteter Beleg hält die Sitzung gesperrt. Der
   synthetische Abschlussbefund ist kein Ersatz für reale Schließung.

## Abschlussprüfung des Entwicklungsdiffs

Die Dateien dieser Entwicklung wurden ausschließlich unter
`research/reference_models/exp01_mdp01_f01/` und mit diesem Bericht hinzugefügt.
Git-Index und getrackter Arbeitsbaum blieben unverändert; die schon vorliegenden
ungetrackten Quellen wurden gegen ihre vorab erfassten SHA-256-Werte geprüft.
Historische Register, Quellen, Baselines und Qualifikationsergebnisse bleiben
unverändert. Kein Commit, Push, Merge und keine operative Freigabe.
