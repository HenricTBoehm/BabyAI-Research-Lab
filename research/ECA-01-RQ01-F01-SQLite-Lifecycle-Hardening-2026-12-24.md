# ECA-01 – RQ01-F01 – SQLite Lifecycle Hardening

Implementierung zur Prüfung: `946a16baa1cec00d2ca4313f54226a7190caf33c`
(Tree `7ec0af6a8f3345464550b9fa2fa743a60e60d9a2`), Branch
`feature/eca-01-rq01-f01-sqlite-lifecycle`, Basis
`387b534cdf12efa615c0c6b4f061178d431694ba`. Umfang: technische Entwicklung.
**PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**

## Änderungen und technische Nachweise

- **Vollständige Offline-Regression: 134/134 bestanden**, keine Skips,
  keine `ResourceWarning`, Exit 0 in 364,294 s. Laufzeit: isoliertes
  CPython 3.13.5 mit SQLite 3.46.1 auf Debian 13.7; Tracemalloc in
  Test- und Kindprozessen aktiv.
- Elf Fixture-Stellen schließen SQLite-Verbindungen explizit. Bei
  Schreib-Fixtures beendet der innere SQLite-Kontext die Transaktion, bevor
  der äußere `closing`-Kontext die Verbindung schließt.
- `WitnessStore._connect` schließt auch bei einem Fehler während
  `PRAGMA synchronous=FULL`. `ExperienceStore.__init__` schließt auch bei
  `BaseException` und gibt die ursprüngliche Unterbrechung weiter.
  SQL, Transaktionsreihenfolge, ACK, Receipt und Pending-Marker wurden in
  den Laufzeitmodulen nicht geändert.
- Vier neue Tests prüfen die Schließung nach einer regulären Witness-Anfrage,
  den echten SQLite-Fehler `SQLITE_AUTH` am Setup-`PRAGMA` und die Schließung
  samt unverändert weitergereichtem `KeyboardInterrupt` in beiden Stores.
  Auf der alten Revision schlugen genau die drei Fehlerpfad-Tests fehl.
- Gezielter Lauf: 11/11 bestanden, einschließlich AF_UNIX/`SO_PEERCRED` und
  aller sechs PRQ-10-Tests; keine `ResourceWarning`.
- Weitere gezielte Läufe mit zehn Frames: 18/18 Analyse- und
  Pilot-Sperrtests sowie 9/9 SQLite-, Persistenz-, Custody- und Replay-Tests
  mit Scratch auf ext4 bestanden, ohne `ResourceWarning`.
- Direkte Witness-CLI-Kontrolle mit Tracemalloc: `init`, `head`, `enroll`,
  `advance`, veraltetes `advance` (abgewiesen) und `audit` lieferten alle
  leeres stderr. Dieser Check erfasst die Kindprozessausgaben, die der
  reguläre Stdio-Client bei erfolgreichem Transport intern hält.
- Ein SQLite-Trigger erzwang in einer separaten Witness-Fixture einen
  Fehler beim Stream-Update nach dem Anchor-Insert. Der Insert wurde
  zurückgerollt, die Verbindung geschlossen und kein Advance bestätigt.
  Je 100 unabhängige lesende Anfragen und injizierte Setup-Fehler ließen
  bei deaktivierter zyklischer GC Deskriptorzahl und Witness-Datei
  unverändert.
- Die Unterbrechungsproben aus dem Audit wurden wiederholt: Nach
  `KeyboardInterrupt` zwischen DB-Commit und Receipt sowie zwischen
  Witness-Commit und ACK blieben Receipt-Abweichung bzw. Pending-Marker
  erhalten. Auch nach `SIGKILL` zwischen DB-Commit und Receipt wurde
  Wiederöffnung abgewiesen. Keine SQLite-`ResourceWarning` in den Proben.
- Offline-Vergleich auf Debian 13.7, CPython 3.13.5, SQLite 3.46.1: Bisherige
  und neue Revision erzeugten bei 13 → 105 Entwicklungsschritten identische
  Ergebnisse und DB-Artefaktbytes in ECA-00 und Standalone-ECA-01, einschließlich
  des ECA-01-Receipts. Eine custodied v2-Entwicklungszuweisung (3 → 8 Schritte,
  Abschluss nach Replay) ergab identische Ereignisnutzdaten, Zähler und
  Auswertungen nach Ausschluss von Manifest und Head. Manifest, Head und die
  davon abhängigen Planbindungen änderten sich erwartungsgemäß. Seed-Bindung
  und Hash der Kandidaten-Entscheidungsregeln waren identisch. Ein zusätzlicher
  Vergleich über beide Fixtures und alle vier Policies ergab bei jeweils
  acht Schritten identische Einzelergebnisse und DB-/Receipt-Bytes.
  Dies ist ein technischer Gleichheitsnachweis für die geprüften Pfade.
- `pilot-status` meldete `execution_enabled=false` und
  `pilot_authorized=false`. Die CLI lehnte `pilot` mit identischer
  HOLD-Meldung und Exit 2 ab. Keine Pilotinteraktionen, keine
  Custodian-Ernennung und kein Merge.

## Historische Hash-Bindungen

Der unveränderte PRQ-10-Verifier meldet auf dem Feature-Branch erwartungsgemäß
Exit 1 und `Baseline content mismatch: .github/workflows/tests.yml`. Eine
vollständige Prüfung des Inventars ergab **7 von 55 abweichende Einträge**:
den CI-Workflow, `src/babyai/eca01_custody.py`, `src/babyai/experience.py`
und `tests/test_baseline.py`, `tests/test_eca01.py`,
`tests/test_eca01_custody.py`, `tests/test_eca01_registry.py`. Alte und neue
Git-Blob-IDs und SHA-256-Werte stehen in `source-impact.log`.

Der separat exportierte Commit `387b534cdf12efa615c0c6b4f061178d431694ba`
bestand die unveränderte Prüfung: 55/55 Blobs der im Register gebundenen
Basis `d3b1fc492e27122760bbd1297a2f50b0da73570d`, 31 offene Verpflichtungen,
`HOLD-NOT-AUTHORIZED`. Im Export bestanden auch die sechs ursprünglichen
PRQ-10-Tests. Die sechs dokumentarischen Regressionstests des Features verwenden
nun denselben fest gepinnten lokalen Git-Export und behalten ihre
Negativprüfungen. Der CI-Checkout erhält dafür die Historie; der Testjob
selbst exportiert nur lokale Git-Objekte. Eine flache Kopie ohne das
historische Objekt ist für diese Tests nicht ausreichend. Register,
Verifier und PRQ-10-Bewertung bleiben bytegleich. Alle vier Artefakte des
PRQ-05 Seed Freeze v2 stimmen mit den eingefrorenen Git-Blobs und rohen
SHA-256-Werten überein; Regeln, Reihenfolge und Seed-Dateien bleiben
unverändert.

| Bindung | Auswirkung der neuen Revision |
|---|---|
| Custody-Preflight (PRQ-07) | Der Hash von `eca01_custody.py` und, soweit im attestierten Baum enthalten, von `experience.py` ändert die Quellinventur, den Attestationsdigest und die dazugehörige gepinnte Operator-Übergabe. Vorhandene Attestationen bleiben an den alten Stand gebunden. |
| Hardened- und v2-Register/Run-Pläne | `eca01_hardened.source_hashes()` bindet `eca01_custody.py`. Die Änderung setzt sich in Plan-, Manifest- und Konfigurationsdigests sowie in den davon abhängigen Receipt-, Head-, Register- und Witness-Bindungen fort. Ein alter Entwicklungsplan wurde auf der neuen Revision abgewiesen; der neue Plan mit identischen Assignments wurde akzeptiert. |
| PRQ-08 | Der Probe-Plan und die gebundenen Ressourcenbelege ändern sich durch die Custody-Quellbindung. Der direkte Instrumentierungscode bleibt unverändert. |
| PRQ-09 | Der statische Kandidatenvergleich zeigte nur Änderungen an Plan- und Vertrags-Hash. Der direkte Analyse-Quellhash, Regeln, Roster, Reihenfolge und die nicht gesetzten Caps blieben gleich. Neue Plan-/Vertragsbindungen gelten auch für daran gebundene Kosten- und Analysebelege. |
| REL01 / PRQ-10-Dossier | Der REL01-Quellhash sowie Plan- und Rehearsal-Bindung ändern sich direkt oder transitiv, einschließlich daraus abgeleiteter Kontroll-, Archiv- und Abschlussbelege. Die historische HOLD-Evidenz bleibt auf ihrem Commit. |
| ECA-00 und Standalone-ECA-01 | ECA-00 bindet seine DB-Konfiguration über Version, Parameter und Python; `experience.py` ist darin nicht direkt gehasht. Standalone-ECA-01 bindet seine unveränderten ECA-01-Module und ausgewählte Simulatorquellen. Unter identischer Laufzeit bestätigte der Vergleich gleiche Ergebnisse und Artefaktbytes. |

## Prospektive Requalifikation

1. **Historie erhalten.** Alten Commit/Tree, HOLD-Snapshot, Seed Freeze,
   Journale, Receipts und Witness-/Archivbelege gemeinsam erhalten. Den
   unveränderten Verifier und historischen Replay mit deren gebundenem
   Stand ausführen. Alte Pläne, laufende Streams, Receipts und Anchors nicht
   umschreiben, migrieren oder unter neuen Source-Hashes wiederverwenden.
2. **Neue Revision binden und technisch prüfen.** Separaten Commit/Tree,
   Toolchain und Umgebung protokollieren; neue Source-, Plan-, Manifest-,
   Probe- und Rehearsal-Hashes erfassen und dem historischen Nachweis
   gegenüberstellen. Vollständige Offline-Regression auf Debian 3.13.5
   und mit dem vorgesehenen Python 3.12 wiederholen. Auf frischen
   Entwicklungs-IDs und -Stores Closure, Persistenz/Replays, AF_UNIX,
   alte Planablehnung, verlorene ACKs und Fail-closed-Verhalten belegen.
3. **Operative Nachweise separat erbringen.** Erst nach Festlegung der
   Zielkonfiguration und separat genehmigter Rollen die neue
   Custody-Quellattestation und unabhängige Archiv-/Restore- und
   Kontinuitätsnachweise nach PRQ-07 qualifizieren. PRQ-08-Messgrenzen,
   Entwicklungsmessungen, Reserven und Caps mit den neuen Bindungen
   erneut prüfen. PRQ-09-Kandidatenvertrag prospektiv an den geprüften
   Plan, unveränderte Regeln/Reihenfolge und genehmigte Caps binden;
   anschließend unabhängig prüfen und freigeben lassen.
4. **Dossier neu versionieren.** REL01-/PRQ-10-Nachweise und
   Negativtests an die exakte neue Revision binden; ursprünglichen
   HOLD-Snapshot nicht aktualisieren. Unabhängige Prüfung und ein
   gegebenenfalls späterer, separater Owner-Entscheid wären weitere
   Schritte. Diese Implementierung ändert keinen Gate-Status.

## Reproduktion

Mit isolierter Debian-Python-3.13.5-Umgebung, frischem `TMPDIR` und ohne
Paketinstallation:

```sh
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
  PYTHONWARNINGS=always::ResourceWarning PYTHONTRACEMALLOC=1 \
  timeout --kill-after=10s 600s python -m unittest discover -s tests -v
```

Runner und Kindprozesse zeichnen jeweils einen Allokationsframe auf und
zeigen ResourceWarnings ohne Filterung nach Häufigkeit. Der zusätzliche
Versuch mit zehn Frames im Runner wurde nach 600 s durch das Zeitlimit
beendet (Exit 124; bis dahin keine `ResourceWarning`) und zählt nicht als
bestandene Regression. Die gezielten Lifecycle- und historischen Tests
liefen vollständig mit zehn Frames.
Historischen Audit aus dem Repository separat reproduzieren (mit demselben
Interpreter und einem frischen, privaten `TMPDIR`):

```sh
historical="$(mktemp -d)"
git archive 387b534cdf12efa615c0c6b4f061178d431694ba | tar -xf - -C "$historical"
(cd "$historical" && PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 \
  python research/qualification/eca01_prq10_verify.py)
```

Rohprotokolle, Hashinventar, Prüfsummen und Vergleichsskript liegen
privat außerhalb von Git im lokalen Nachweisverzeichnis
`eca01-rq01-f01-hardening-2026-12-24.iUtMc9` unter
`~/.local/state/babyai-research-lab/`. Python 3.12 steht auf dem Host
weiterhin nicht vollständig zur Verfügung.
