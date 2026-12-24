# EXP-01-SBC-02 — Entwicklungs- und Readiness-Matrix v0.1.0

**24.12.2026 · [Owner-Vorlage und Quellenbindung](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).**
Alle Testresultate zu R02 und F03-B/D sind historische Befunde.
SBC-02 hat sie durch Quellen- und Inventarabgleich eingeordnet.

## Entwicklungsstände und Evidenzklassen

| Stand | Implementierung / Konzept | Synthetischer Komponentenbefund | Dynamischer Zielsystembefund und Grenze |
|---|---|---|---|
| F05-R01 | Historischer Baseline-Kandidat | 29/29 Offline-Tests; in SBC-01 gebunden | Gemeldeter PASS des festen Vorläufers, acht Attempts/Commits/Checkpoints und 17 Austausche; statische Tripel, kein W0-Kerneldispatch. |
| Frühere R02-Zwischenvariante | Vollständiger Quellstand fehlt | Regression nicht verifizierbar | Acht Kernelaufrufe und weitere Ergebnisse überliefert; keine qualifizierte Zielausführung nachweisbar. |
| Striktes R02 (ursprünglich) | Feste Acht-Schritt-Integration implementiert und historisch gebunden | 15/15 Vertragstests mit gemocktem Kernel | Äußere Timeout-Kontrolle PASS; positive Sitzung HOLD vor erster innerer Leaf-Identifikation. Kein Learner-Request, W0-Schritt, Erfahrungscommit oder Checkpoint. |
| F01-R01, v0.1.0 und v0.2.0 | Zwei Diagnose-Quellvarianten erhalten | 16/16 in v0.1.0 gemeldet; v0.2.0 final 23/23, vorangegangene 21er-Versuche einschließlich FAIL inventarisiert | Kein dynamischer Start-PASS für diese Stufe. |
| F01-R02 | Kontrollierter Einmalstart mit Vor-R04-Stand | Vorprüfungen historisch belegt | HOLD: Launcher Exit 1, tmpfs-`ENOENT`, kein READY und null Request-Bytes. |
| F01-R03 | Statische Mount-Analyse, Korrekturvorschlag | – | Ursache des R02-Diagnosefehlers am geprüften Bubblewrap-Stand eingegrenzt. Ursache des ursprünglichen integrierten Fehlers offen. |
| F01-R04 | Minimale Mount-Korrektur und neuer Diagnose-Starter-Pin | 13/13 R04-Fixtures, 15/15 R02 und 23/23 Diagnostik auf CPython 3.13.5; frühere 3.12-Kandidatenläufe wegen `_ctypes` unvollständig | R04 selbst ohne Sandbox-Start. |
| F01-R05 | R04-Stand, separater Diagnosestarter | 13/13 R04-Vorprüfungen berichtet | **PASS nur für den einmaligen Nur-Start**: Prozessidentität und pidfd, 29 Kernelmarker, READY, EOF und bestätigter Cleanup der gebundenen Prozesse. Null Request-Bytes, kein W0-Schritt, kein Commit. Einmalfreigabe verbraucht. |
| R02-F02 | Prospektiver Gesamt-Sitzungsplan | Kein zusätzlicher Prüfpass | **BLOCKED**: vollständige korrigierte Sitzung nicht ausgeführt; Host-Enforcement, Persistenz und Fehler-Cleanup offen. |
| R02-F03-B | Isolierter Persistenzkandidat; `QUALIFIED_STORAGE = None` | **PASS**, final 20 F03-B-Fixtures plus 15 R02-Vertragstests unter 3.13.5. Die gebundene Logdatei dokumentiert zusammen 35 bestandene Tests. | **BLOCKED**: keine gebundene operative Storage-Konfiguration oder integrierte Requalifikation. |
| R02-F03-D v0.1.0 | Lesende Vorprüfung | 0/11 Persistenztests | **STOP / HOLD**: zunächst fehlende verbindliche Ressourcengrenzen. |
| R02-F03-D v0.2.0 | Enforcement-Vorprüfung mit gebundenen Höchstwerten | **0/11 Persistenztests**, kein Persistenz-PASS | **BLOCKED / STOP / HOLD**: historische kurzlebige `RLIMIT_AS`-Probe bestätigt nur den Einzelprozess-Mechanismus. Sitzungsweite Kopplung aller Limits, harte Quote, Watchdog und Nachfahren-Cleanup fehlen. |
| F06 | Dokumentarische Readiness- und Owner-Entscheidungsvorlage | – | R05-PASS bleibt eng begrenzt; volle R02-Sitzung BLOCKED. |
| F07 | Machbarkeitsanalyse und konzeptionelles Supervisor-Modell | – | Kein vollständiger Enforcement-Nachweis. Lokale und dedizierte Zielumgebung sind offene Optionen. |
| F07-F01 | Als konzeptionelle Chat-Rekonstruktion vom Owner akzeptiert, extern gebundener Hash bestätigt; statisch mit F07-F02 verglichen | – | Kein historisches Original und kein operativ qualifizierter Architekturstand. TE01–TE12 bleiben Zielsystemanforderungen. |
| F07-F02 | Isoliertes, symbolisches Referenzmodell; ZIP-Soll-Hash, Archivstruktur und interne Bindungen bestätigt | **32/32 PASS** in SBC-02 unter CPython 3.12.16; direkter Start-Negativtest **PASS (Exit 2)** | Keine OS-Enforcement-, R02-, Persistenz- oder Learner-Qualifikation. |

Für F03-D bleiben die Höchstwerte **300 s** gesamt, **240 s** Prüfphase,
**60 s** Cleanup-Reserve, **20 s** pro Test, **4** gleichzeitige Prozesse
einschließlich Nachfahren, **128 MiB** virtueller Adressraum pro Prozess,
**512 MiB** virtueller Adressraum summiert, **128 MiB** zusätzlicher
Evidenzspeicher, **0** automatische Wiederholungen in Kraft. Erforderlich
bleiben der gebundene Gesamt-Watchdog einschließlich Hostphasen und
Einzeltestfristen, Prozesslimit und `RLIMIT_AS` gemeinsam für alle erfassten
Prozesse, eine harte Gesamtgrenze für alle Schreibziele einschließlich
Logs und Temporärdateien sowie bestätigter Nachfahren-Cleanup in der Reserve.
Diese Grenzen gehören zum F03-D-Profil; die integrierte R02-Sitzung
benötigt eigene gebundene Nachweise.

## RR01–RR12

Die Dispositionen folgen F06 und der F07-Machbarkeitsanalyse. Historische
und statische PASS-Angaben gelten nur für den jeweils benannten Umfang.

| Gate | Erhaltener Status | Offener Nachweis |
|---|---|---|
| RR01 – Quellen und Runtime | PARTIAL Gesamt, PASS R05-Bindungen | Profil, Zielhost, Runtime, Kandidat, Supervisor und vollständiges Staging des tatsächlichen Laufs. |
| RR02 – W0-Fixture und Alphabet | PASS statisch | Exakte Bindung von Fixture, Alphabet und festem Vektor; dynamische Kausalität unter RR04. |
| RR03 – Learner-Isolation | PASS dynamischer Nur-Start, integriert offen | Identität, Mounts, Namespaces, seccomp, Netzwerk-/FD-Grenzen, READY und Exit am exakten Sitzungsweg. |
| RR04 – Beobachtungs-/Aktionskausalität | PARTIAL fester synthetischer Kandidat; OPEN Exploration | Acht fest vorab spezifizierte Zielsystemübergänge und Bindung sichtbarer Vor-/Nachbeobachtungen an Intent und Receipt. Explorative Kausalität separat. |
| RR05 – Commit vor Update | Historischer Einzelrecord-PASS; R02 PARTIAL | Nichtflüchtiger Commit, synchronisierter Receipt und vollständiger Audit vor Präfix über alle Ordinale; Fail-closed bei Unsicherheit. |
| RR06 – Kontinuität und Rekonstruktion | PARTIAL | Geschlossener Journal-/Checkpoint-Audit, acht konsistente Records/Receipts und Checkpoints, 17 geordnete Austausche, frischer deterministischer Replay; No-resume. |
| RR07 – Gesamtrahmen und Grenzen | PARTIAL; Ausführung blockiert | Gebundene Gesamtaufsicht und Fristen aller Hostphasen, Prozess-/Ressourcengrenzen, Evidenzquote und Netzwerkgrenzen; gemeinsame Durchsetzung auf dem konkreten Profil. |
| RR08 – Fehlerpfade und Cleanup | PASS historische feste Fälle und R05-Cleanup; Gesamtausführung PARTIAL | Früher Startfehler, Timeout/Controller-Stopp, Supervisor-Ausfall, Bindungs- und Persistenzfehler; bestätigtes Reaping, EOF, Exit und leere gebundene Worker-Gruppe. |
| RR09 – Seed-/Datenraumtrennung | PARTIAL; seedloses Design statisch | Frische Lauf-ID, `seed: null`, tatsächliche Staging-/Bind-/Speichertrennung und Abwesenheit von Pilot-Eingaben. |
| RR10 – Dauerhaftigkeit und Retention | PARTIAL; nichtflüchtiger Commit vor Update BLOCKED | Gebundener Speicherort ab erster Mutation, Sync-/Fehlernachweis, lesender Closure-Audit und unveränderte Retention von Erfolgs- und Teilbelegen. Keine unabhängige Latest-Head-Qualifikation. |
| RR11 – Parameter, Stopps und Beobachtung | PARTIAL; keine Ausführungsfreigabe | Exakte Profil-, Limit-, Stop- und Evidenzsemantik, fehlende R02-F04/F05-Referenzen, separate Owner-Freigabe. |
| RR12 – Release-Governance | Historischer Verweigerungs-PASS; F07-F02-Direktstart-Verweigerung separat reproduziert | Der Exit-2-Befund gilt für das Referenzmodell. Keine Stufenfreigabe durch technische Komponentenprüfung. |

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
