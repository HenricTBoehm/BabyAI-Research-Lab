# EXP-01 · MDP01 · B2-F01-R01 · Lesende Delta-Gegenprüfung

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

## Lesende Delta-Gegenprüfung

**OpenCode · PASS für den synthetischen Vertrag.** Das archivierte Delta bezieht sich auf die Quellen von [B2-F01-R01](ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md) und die mit diesem Kandidaten verbundenen früheren Prüfungen. Die erste Gegenprüfung von [B2-F01](ECA-01-EXP-01-MDP01-B2-F01-Minimal-Development-Acceptance-Contract-v0.1.0.md) endete mit **FAIL**. Die beiden Fassungen bleiben getrennt.

### Welche Übergänge der Review bestätigt

| Punkt | Prüfkriterium und belegte Wirkung |
|---|---|
| F1 · ursprünglicher Bestand | Der nach echtem Wait technisch geprüfte Satz bleibt maßgeblich. Eine nachfolgende Änderung des inneren Exitbelegs, ein bytegleicher Dateiaustausch, geänderte Logdaten oder ein fehlendes Objekt verhindern die Annahme. Der neue Vergleich beginnt vor Bildung des ersten B2-Ankers. |
| F2 · Journal | Die kanonischen Bytes werden vor dem Kindstart und bei jedem Replay geprüft. Auch gleichlautende Duplikate oder ein verborgenes Feld in einem inneren Objekt sperren. Jede Modelländerung braucht den passenden Commit. |
| F3 · Sperrwirkung | Der vor weiterer Prüfung exklusiv angelegte, synchronisierte und rückgelesene Marker bindet das bereits vorhandene HOLD. Der Verlust des HOLD nach dieser Erfassung erlaubt keinen Neustart. |
| F4 · gemeinsame Zeitbasis | Die äußere Uhr beginnt vor dem Versuch. Technische Kette und Beobachter müssen denselben Anfang verwenden. Vorbereitungsverzug verschafft keine zusätzliche Zeit. |

**Einschränkung zu F3:** Beim Verlust des Versuchsmarkers blieben HOLD und Verbrauchspfad gleichzeitig bestehen. Dieser Fall isoliert die Wirkung der beiden übrigen Sperren nicht. Die lokalen Zusicherungen setzen intakte Eltern und den genehmigten Operatorvertrauensrahmen voraus. Eine vollständige Löschung aller Spuren durch Administration ist davon nicht gedeckt.

### Welche historischen Nachweise geprüft wurden

Die lokale Einsicht bestätigt Exit 0, 55 verschiedene positive Einzelergebnisse ohne Skip und die anschließende Quellbindung. Die Zuordnung lautet 29 unverändert übernommene Methoden und 26 neue. Die ursprüngliche Dauer betrug 12,689 Sekunden. Die Aussage über Auslassungen stützt sich auf die Methodennamen. Ein Prozessstatus allein wäre unzureichend.

Der R01-Beleg umfasst fünf gebundene Dateien und eine Positivliste mit sechs Einträgen. Der externe Bericht ist Bestandteil der Liste. Der erste Vergleich im historischen README erfasst ausschließlich Paketdateien. Er zeigt deshalb eine Differenz von genau einem Bericht. Der Abgleich über das gesamte vorgesehene Set stimmt. Dieser Dokumentationsfehler blieb nicht blockierend. Der Bericht in SBC-05 und die Paketübersicht beschreiben die korrigierte Prüfreichweite. Das historische Original wurde nicht geändert.

### Die vier betrieblichen Folgerungen

1. **B01:** Ressourcen ab Erzeugung einschließlich Hilfs-, Fehler-, Aufsichts- und Stopprollen. Die neunte Erzeugung muss vor ihrer Wirkung scheitern.
2. **B02:** Kumulative Schreibanforderungen vorab berechnen, Fehlerreserve bewahren und gelöschte Dateien im Verbrauch belassen.
3. **B03:** Bei Ausfall der Aufsicht Arbeit sperren, auch unter I/O-Druck unabhängig stoppen und den vollständigen Prozessschluss belegen. Bis zur Entscheidung muss ein Abbruch der Annahme möglich bleiben.
4. **B04:** Frische Zielbindung, unveränderte Originale, freie Slots und durchgehende aktuelle Betriebsbefunde verlangen.

Der Abschnitt zu den Folgeschritten war konzeptionell. Die spätere [B01-Komponente](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md) liefert dazu einen separaten synthetischen Befund. C1 gilt nur im angenommenen Umfang. R08-B und der reale Abschluss bleiben gesperrt.

## Quellenstatus

Der dekodierte Text der archivierten OpenCode-Abschlussnachricht wurde gegen die im B01-Original gebundene Fassung abgeglichen. Der Review war rein lesend. Die obige Zusammenfassung enthält weder die Nachricht noch ihr Sitzungsprotokoll. Weder die Gegenprüfung noch die Redaktion umfassen eine neue Testausführung.

[Gebundene Vertragslogik](reference_models/exp01_mdp01_b2_f01_r01/contract.py.txt) · [Zusätzliche Fälle](reference_models/exp01_mdp01_b2_f01_r01/test_r01.py.txt) · [Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
