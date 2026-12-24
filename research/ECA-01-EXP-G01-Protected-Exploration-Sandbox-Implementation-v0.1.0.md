# EXP-G01 – Protected Exploration Sandbox and Control Instance v0.1.0

Datum: 24.12.2026 · **DEVELOPMENT CANDIDATE – NO EXPLORATION AUTHORIZATION**

## 1. Auftrag und Reichweite

Owner-Auftrag vom 24.12.2026:

> Bitte EXP-G01 – Protected Exploration Sandbox und Kontrollinstanz als isolierte Python-Entwicklungsimplementierung vorbereiten. Keine explorativen Lernläufe, keine Netzwerkverbindung und keine Pilotfreigabe. 🙏🏻

Grundlage: EXP-01 Protected Exploration Sandbox Preparation v0.1.0 (unverändert beigefügt). Der Auftrag gestattet ausschließlich diese separate Entwicklungsimplementierung und strukturbezogene Prüfungen mit synthetischen Testdoubles. Keine Lerninteraktion, echte Seed-Zuweisung, Netzwerkbereitstellung oder Änderung der qualifizierten ECA-01-Baseline.

Die Implementierung ist ein nicht ausführungsautorisierter Referenzkandidat. Sie isoliert den Quellbereich und die semantischen Schnittstellen, nicht einen bereits laufenden Prozess auf Betriebssystemebene. Sie importiert keinen ECA-01-Code, keinen Learner, keine Netzwerk- oder Datenbankbibliothek. Die tatsächliche Laufzeitisolation ist Gegenstand eines künftigen, separat genehmigten Arbeitsschrittes.

## 2. EXP-W0: statische Weltdefinition

Sechs abstrakte Orte (intern 0–5), drei sichtbare Beobachtungssymbole (plain, marked, textured), drei Aktionen (observe, explore, switch). Keine externe Belohnung, keine reale Außenwelt, keine textuellen Kommandos.

| Interner Ort | Sichtbares Symbol | observe | explore | switch |
|---|---|---:|---:|---:|
| 0 | plain | 0 | 1 | 3 |
| 1 | marked | 1 | 2 | 4 |
| 2 | plain | 2 | 3 | 0 |
| 3 | textured | 3 | 4 | 5 |
| 4 | marked | 4 | 5 | 1 |
| 5 | plain | 5 | 0 | 2 |

Startkandidat: Ort 0. Die Folge explore bildet einen Ring, switch eine deterministische Permutation ohne Fixpunkte. Die statische Verifikation prüft die Struktur und Erreichbarkeit; sie spielt keine Trajektorie ab. Der private reine Übergangskern ist spezifiziert, wurde weder durch Tests noch CLI aufgerufen. Interne Ort-IDs und Übergangstabelle sind nicht Bestandteil des ObservationFrame. Python-modulinterne Privatheit ist **keine Sicherheitsgrenze**; später muss der isolierte Learner von Fixture und Verifier getrennt sein.

Die konkrete Graphstruktur, Symbolnamen und Startposition sind Entwicklungsentscheidungen dieses Kandidaten, keine genehmigten späteren Versuchsparameter.

## 3. Kontrollinstanz: separates, rein symbolisches Zustandsmodell

| Schnittstelle | Regel |
|---|---|
| initial | Nur symbolische Entwicklungsidentität, keine reale Zuweisung und kein Seed. |
| prepare | Erlaubte Aktion, exakter ObservationFrame-Typ, Entwicklungs-Scope und symbolische Grenz-/Identitätsclaims prüfen. Erzeugt ggf. eine gebundene Absicht; kein Dispatch. |
| confirm | Nur ausstehende Absicht; eindeutige Bindung an Manifest, Ordinal, Vorgänger-Head und Intent-ID. Erwartete Hash-Identität beider synthetischer Bestätigungen; kein Fortschritt ohne beide. |
| interrupt | HOLD; pending intent und zuvor bestätigte Belege bleiben erhalten. |
| launch | Bedingungslose Sperre; keine Auswertung von Argumenten oder Freigabebehauptungen, keine Callbacks. CLI Exit 2. |

SYNTHETIC_READY → SYNTHETIC_PENDING → SYNTHETIC_READY bzw. SYNTHETIC_LIMIT_REACHED. Bei Regelverletzungen/Unsicherheit HOLD. HOLD ist absorbierend für die angebotenen Übergänge; keine automatische Wiederholung oder Wiederaufnahme. Eine Absicht ist noch kein bestätigter Schritt. Hashes dienen der symbolischen Inhaltsbindung, sind weder Authentifizierung noch externe Verwahrung.

Controller und Fixture sind getrennte Module; es gibt absichtlich keinen ausführenden Adapter zwischen ihnen. Es gibt keinen Lernprozess, kein RNG, kein Aufrufprotokoll und keinen Learner-Updatepfad. Eine synthetische Bestätigung ist keine Bestätigung einer realen Weltwirkung, DB-Mutation oder Erfahrung. Das Modell prüft insbesondere nicht die tatsächliche Umweltkonsequenz und nicht die Echtheit der Messwerte. Fehlgeschlagene Bestätigungen erhalten den Pending-Zustand und Stoppgrund, speichern aber keine dauerhafte Rohbeweiskopie. Controller-Zustände sind Python-Dataclasses und keine manipulationssichere Autoritätsinstanz.

## 4. Grenzen und Trennung

Aus dem Entwurf übernommene symbolische Obergrenzen: 64 bestätigte Schritte, 120 s monotone Wandzeit, 128 MiB RAM, 16 MiB Ausgabe. Kleinere positive ganzzahlige Limits sind als Testparameter möglich; Werte an der Zeit-/RAM-/Ausgabegrenze werden abgewiesen. Keine echten Ressourcenmessungen, OS-Limits oder Quota. Sample-Claims sind explizite Testwerte, keine Attestierungen. Die Schrittzahl zählt nur symbolisch bestätigte Ereignisse, nicht tatsächlich durchgeführte Interaktionen. Eine echte externe Deadline muss unabhängig von Meldungen des Learners durchsetzbar sein.

Getrennte EXP-Identität, symbolischer Domain-Kandidat EXP-01-v1-CANDIDATE-UNRESERVED. Keine numerischen Seed-Werte, keine Seed-Erzeugung, keine tatsächliche Namespace-Reservierung, keine Lesung des Pilotregisters. Der für spätere Seed-Disjunktheit erforderliche Offline-Nachweis bleibt offen. Keine Nutzung der eingefrorenen Pilotdaten und keine Rückleitung von EXP-Daten in ECA-01.

## 5. Prüfungen

CPython 3.12.16; ausschließlich Standardbibliothek; separater Quellbereich.

    cd research/reference_models/exp01_g01
    python3.12 -B -W error::ResourceWarning -m unittest -v
    python3.12 -B guard.py

Ergebnis der ersten lokalen Entwicklungsprüfung: **22/22 Tests bestanden**, keine Skips, keine ResourceWarning, Exit 0. Das direkte CLI-Negativtest-Ergebnis ist Exit 2:

    EXP-G03 NOT AUTHORIZED; no exploration or pilot launch

Prüfbereiche: statische Graphstruktur, Beobachtungs- und Aktionsgrenze, strikte Limittypen, ungültiger Scope, fehlende symbolische Grenzbelege, Budget-/Zeitgrenze, fehlerhafte Identität, falsche/missende Belege, Doppelbestätigung, Unterbrechung, Erhalt bereits bestätigter synthetischer Belege bzw. ausstehender Absichten, absolute Launch-Verweigerung auch bei vorgetäuschter Freigabe und Callback.

Die Tests verwenden ausschließlich modellierte Eingabedaten und frei gebildete synthetische Hashbindungen. Keine Aufrufe des Fixture-Übergangskerns, keine Zustands-/Aktionsfolge eines Learners, keine echten Seeds oder Erfahrungen. Kein Netzwerkzugriff für Implementierung/Tests. Keine Aussage über die ECA-01-Gesamtregression; diese wurde hier nicht ausgeführt. Die qualifizierte Baseline wurde nicht editiert, ein Git-Commit der neuen Dateien liegt noch nicht vor.

## 6. Offene Nachweise und künftige Reihenfolge

1. Prüfen und separat binden: Quellen, exakter Laufzeitstand, Fixture, späterer Learner/Adapter samt Priors und Informationsgrenze. G01-Entwicklungsabschluss noch nicht behauptet.
2. Nach separatem Auftrag: tatsächliche lokale, unprivilegierte Prozess-/Dateisystem-/Netzisolation (ohne Verbindungen), minimaler Importbereich, unabhängige Ressourcenbegrenzung und separate Ausgabeorte; synthetische Negativtests.
3. Separat entwickeln und qualifizieren: tatsächliches EXP-Journal, langlebige atomare Belege, exklusive Pfade, Evidenzerhalt bei Fehlern, nachvollziehbare Wiederherstellungs- und Stoppregeln. Modellanpassung erst nach überprüfbarer lokaler Persistenz. Keine unabhängige operative Custody behauptet.
4. Prospektiv Seed-Domäne und vollständige Disjunktheit prüfen, ohne Pilot-Seeds als Learner-/Versuchseingaben zu verwenden. Keine Reservierung durch dieses Paket.
5. G02 erst schließen, wenn die realen Grenzen anhand der gepinnten Zielumgebung mit Testdoubles nachgewiesen sind. G03 bedarf auch dann einer separaten Owner-Entscheidung über exakt einen begrenzten Versuch.

| Gate | Disposition |
|---|---|
| EXP-G00 | PREPARED |
| EXP-G01 | DEVELOPMENT CANDIDATE PREPARED; geprüfter Teilumfang; Gesamtabschluss offen |
| EXP-G02 | OPEN |
| EXP-G03 | NOT AUTHORIZED |
| EXP-G04/G05 | BLOCKED |
| PRQ-05 Seed Freeze v2 | unverändert |
| OC01–OC12 | OPEN |
| PRQ-07 | HOLD |
| PRQ-10 | HOLD-NOT-AUTHORIZED |

Keine Lernläufe, Netzwerkbereitstellung, Custodian-Ernennung, operative Freigabe, Pilotfreigabe, Git-Veröffentlichung oder Pilotlauf.

## 7. SHA-256-Inventar der Kandidatenquellen

```text
848bbd1b966ffedf5095c4b4cafbc2f10080a19ad7af4fdae0d6fb3ed586c1ed  research/reference_models/exp01_g01/fixture.py
173b5517b50a169ca142879596b453745f62ed14eeaf0cfb1dc07e59a6467706  research/reference_models/exp01_g01/guard.py
aba05016c5cac7627dd482ad82c65d2a6b92ddff7a1ee75e579b321d2b5b0a54  research/reference_models/exp01_g01/test_guard.py
b364b74bb25b6cefea28af90911ea1eaa9ededa500cd8f8ca6f0f9b9a65b9b86  research/ECA-01-EXP-01-Protected-Exploration-Sandbox-Preparation-v0.1.0.md
```
