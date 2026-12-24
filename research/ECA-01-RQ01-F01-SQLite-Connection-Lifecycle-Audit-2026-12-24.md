# ECA-01 – RQ01-F01 – SQLite Connection Lifecycle Audit

**Ergebnis:** Die 15 SQLite-`ResourceWarning`-Meldungen der Debian-Regression
sind auf 11 Allokationsstellen in vier Testdateien zurückzuführen. Davon
getrennt wurden mit Fehlerinjektion zwei Cleanup-Lücken in Laufzeitmodulen
reproduziert. Dieser Bericht hält den Befund vor der Korrektur fest;
die Umsetzung ist im [Hardening-Bericht](ECA-01-RQ01-F01-SQLite-Lifecycle-Hardening-2026-12-24.md)
dokumentiert.

Geprüft am 24.12.2026 auf Debian 13.7 mit CPython 3.13.5 und SQLite 3.46.1
gegen Commit `387b534cdf12efa615c0c6b4f061178d431694ba`. Die Testumgebung war
eine paketfreie `venv --without-pip`; die Proben liefen offline mit frischen
lokalen Wegwerf-Fixtures. Bestehende Quellen, Tests, historische Artefakte
und Seed-Dateien blieben während des Audits unverändert. Keine Pilotfreigabe.

## Tracemalloc: Allokationsstellen der Regression

`tracemalloc` zeichnete zehn Stackframes auf. Die Warnungsposition zeigt
die spätere Objektfreigabe, etwa im Agenten, JSON-Decoder oder beim
Interpreterende. Maßgeblich ist der `sqlite3.connect`-Frame unter
`Object allocated at`. `-W always::ResourceWarning` ließ auch wiederholte
Meldungen sichtbar. Der fokussierte Lauf reproduzierte alle 15 Warnungen
mit 11/11 bestandenen Tests.

| Allokationsstelle | Anzahl | Zweck der Fixture |
|---|---:|---|
| `tests/test_baseline.py:75` | 2 | Zeilenvergleich nach Weiterführung und vollständigem Lauf |
| `tests/test_baseline.py:91` | 1 | Wahrscheinlichkeitswert für Replay-Negativtest ändern |
| `tests/test_baseline.py:98` | 1 | Sequenzlücke erzeugen |
| `tests/test_baseline.py:114` | 1 | Persistierten Stand nach Schreibfehler lesen |
| `tests/test_eca01.py:147` | 1 | Ungültige Ereignisse mit konsistenten Hashes für Replay-Negativtest erzeugen |
| `tests/test_eca01.py:165` | 1 | Letztes Ereignis löschen |
| `tests/test_eca01.py:173` | 1 | Ereignis und Metadaten koordiniert kürzen |
| `tests/test_eca01.py:184` | 2 | Lücke und Mutation in separaten Testfällen erzeugen |
| `tests/test_eca01.py:225` | 3 | Persistenzstand vor drei Learner-Commits lesen |
| `tests/test_eca01_custody.py:388` | 1 | Witness-Tail für Negativtest ändern |
| `tests/test_eca01_registry.py:172` | 1 | Register für Negativtest ändern |

`with sqlite3.connect(...) as conn` beendet eine vorhandene Transaktion
durch Commit oder Rollback, schließt aber die Verbindung nicht. Das
betrifft auch reine Lese-Fixtures. Ein Warnungsfund allein belegt daher
weder einen fehlenden Commit noch eine Replay-Abweichung.

## Laufzeitpfade und Fehlerinjektion

| Pfad | Beobachtung auf unverändertem Code |
|---|---|
| `ExperienceStore` (`src/babyai/experience.py:39`) | Regulärer Exit, Konfigurationsfehler im Konstruktor (`ValueError`) und `KeyboardInterrupt` **im bereits betretenen** `with` schließen die Verbindung. `KeyboardInterrupt` beim Setup-`PRAGMA` im Konstruktor umgeht `except Exception`; die Verbindung ist danach noch benutzbar. Eine zusätzliche Warnung wurde mit Tracemalloc diesem Aufruf zugeordnet. |
| `WitnessStore._connect` (`src/babyai/eca01_custody.py:72`) | Erzeugung, Öffnen und lesende `head`-Anfrage schließen regulär. `OperationalError` und `KeyboardInterrupt` nach `BEGIN IMMEDIATE` in `request` schließen ebenfalls. Beide Fehler am Setup-`PRAGMA` **vor** Rückgabe des `closing`-Wrappers lassen die Verbindung offen; zwei zusätzliche Traces. In diesen Proben war keine Transaktion aktiv und die Witness-Datei blieb bytegleich. |
| `Journal` (`src/babyai/eca01/journal.py:58`) | Regulärer Append schließt. `KeyboardInterrupt` in der Konstruktorprüfung schließt Verbindung und Lock. Unterbrechung nach DB-Commit vor Receipt: Verbindung geschlossen, Journal als nicht weiter nutzbar markiert, DB-Zähler weiter als Receipt; erneutes Öffnen abgewiesen. |
| `AnchoredJournal` (`src/babyai/eca01_custody.py:248`) | `KeyboardInterrupt` nach Witness-Commit vor Bestätigung: Verbindungen geschlossen, Pending-Marker unverändert erhalten, lokales Receipt und Witness bei Zähler 1; erneutes Öffnen abgewiesen. Lokaler Witness als Fixture, ohne unabhängige Custody. |
| Harter Prozessabbruch | Ein separater Ein-Ereignis-Entwicklungsprozess erhielt `SIGKILL` nach DB-Commit und vor Receipt. Kein Python-Cleanup; der OS-Lock war danach frei. DB-Zähler 1, Receipt 0; erneutes Öffnen abgewiesen. Das ist kein Stromausfall- oder Datenträger-Dauertest. |

Das externe Prüfskript hält Verbindungen für die Zustandsprüfung kurz
fest: `SELECT 1` gelingt bei einer offenen Verbindung; eine geschlossene
meldet `ProgrammingError`. Anschließend werden die Beobachterreferenzen
freigegeben, damit die drei reproduzierten Produktivwarnungen sichtbar
werden. Die drei Warnungen stammen aus dieser Fehlerinjektion und gehören
nicht zu den 15 Warnungen der unveränderten Regression. Eine zusätzliche
Witness-Kontrollprobe ließ SQLite das Setup-`PRAGMA` per Authorizer mit
`SQLITE_AUTH` ablehnen: Auch dieser von SQLite ausgelöste Fehler hinterließ
eine offene Verbindung am selben Allokationsort, ohne Transaktion oder
Änderung der DB-Datei (`witness-native-error.log`). Replay-Backups und
Read-only-Preflight verwenden bereits `closing`; in der Quellprüfung war
für sie keine entsprechende Lücke erkennbar. Untersucht wurden definierte
Unterbrechungspunkte, keine beliebige asynchrone Unterbrechung an jeder
Instruktion.

Ein separater Kontrolllauf mit Tracemalloc bestand 10/10 Tests ohne
SQLite-`ResourceWarning`: exakter Split-Replay, unveränderte Originale beim
Read-only-Abschluss, Transaktions-/Receipt-Fehler, verlorene Witness- und
Archivbestätigungen sowie erfolgreicher custodied Replay. Der historische
PRQ-10-Verifier bestätigte im Arbeitsbaum und im separaten, unveränderten
Git-Export 55 Basisblobs und 31 offene Verpflichtungen
(`HOLD-NOT-AUTHORIZED`).

## Minimaler Korrekturvorschlag

1. **Fixtures:** Schreibende Testblöcke mit `with closing(sqlite3.connect(...))
   as conn, conn:` absichern. Der innere SQLite-Kontext behält Commit/Rollback
   bei und endet vor dem äußeren `close()`. Für reine Leseblöcke genügt
   `with closing(sqlite3.connect(...)) as conn:`.
2. **Witness:** `_connect` als `@contextmanager` formulieren, `connect` mit
   `closing` umgeben und das `PRAGMA synchronous=FULL` vor `yield conn`
   innerhalb dieses Scopes ausführen. Die Aufrufer bleiben unverändert,
   insbesondere `with self._connect() as conn, conn:` in `request`.
3. **ECA-00:** Den bestehenden Cleanup in `ExperienceStore.__init__` auch bei
   `BaseException` ausführen und unverändert erneut auslösen. Keine neue
   Transaktion, kein Retry und kein Cleanup zusätzlicher Artefakte.

Ein isolierter SQLite-Kontrollversuch ohne Repository-Code bestätigte, dass
`closing` außen und der Transaktionskontext innen sowohl Commit bei Erfolg
als auch Rollback bei `KeyboardInterrupt` vor `close()` ausführen.

Diese Änderungen lassen sich getrennt prüfen: zunächst die Fixtures, dann
die beiden Setup-Fehlerpfade mit den beobachteten Unterbrechungspunkten. Für
einen späteren Patch sind die vollständige Offline-Regression mit sichtbaren
Warnungen und die gezielten Fehler-/Replay-Prüfungen die Nachweise. Eine
vollständige Python-3.12-Reproduktion bleibt wie bei RQ01 offen.

## Auswirkungen auf Persistenz, Custody, Replay und Hash-Bindungen

- **Persistenz:** Der Vorschlag ändert weder SQL-Schema noch Transaktionsmodus,
  Commit/Rollback, `synchronous=FULL` oder die Reihenfolge von DB-Commit und
  Receipt. Testmutationen müssen weiterhin vor `close()` committen. Das
  frühere Freigeben von Handles ist beabsichtigt; `close()` darf weder
  fehlende Receipts nachtragen noch alte Zustände reparieren.
- **Custody und Replay:** Witness-CAS, ACK-Reihenfolge, Pending-Marker,
  Lernbestätigung und Replay-Prüfregeln bleiben unverändert. Ein früheres
  `close()` erzeugt weder einen Anchor noch einen ACK und hebt keine
  Wiederöffnungssperre auf.
- **Fixture-Korrektur:** Alle vier betroffenen Testdateien sind mit Git-Blob
  und SHA-256 im historischen PRQ-10-Inventar gebunden. Geänderte Tests
  verändern diese Blobs und den Git-Tree, aber keine produktiven
  Laufzeitmanifeste. Der historische PRQ-10-Audit gehört auf den
  unveränderten historischen Stand; der geänderte Stand braucht einen
  eigenen Nachweis. Das HOLD-Inventar und der Verifier werden nicht angepasst.
- **Witness-Korrektur:** `eca01_custody.py` ist im PRQ-10-Inventar, in
  `eca01_hardened.source_hashes()`, in der REL01-Quellbindung und im
  Custody-Preflight gebunden. Neue Hashes ändern die Source-Bindung
  custodied/v2 Pläne, Run- und Registermanifeste, PRQ-08-Probe-Manifeste
  sowie davon abgeleitete Plan-/Vertrags- und Rehearsal-Bindungen. Das
  betrifft auch die Konfigurationsdigests, an denen Receipts und Anchors
  hängen. Alte Belege mit dem ursprünglich gebundenen Stand prüfen;
  keine Hashes umschreiben und alte Streams nicht unter neuem Plan
  wiederverwenden. Standalone-ECA-01-Manifeste hashen `eca01_custody.py`
  nicht; `eca01/journal.py` ist darin gebunden und kein Änderungsvorschlag.
- **ECA-00-Korrektur:** `experience.py` ist im historischen PRQ-10-Inventar
  und bei Aufnahme in den geprüften Codebaum in der Custody-Preflight-
  Dateiinventur gebunden. Weder das ECA-00-DB-Konfigurationsformat (Version
  und Parameter statt Datei-Hash) noch die ausgewählten ECA-01-/REL01-
  Quellhashes binden `experience.py` direkt. Ein Cleanup allein erfordert
  keine Datenmigration; bestehende Replay-Prüfungen bleiben wirksam.
- **Seed Freeze und Pilot:** Keiner der vorgeschlagenen Eingriffe verändert
  die direkt eingefrorenen Seed-Artefakte oder `eca01_seed_namespace.py`.
  Die Pilot-Ausführungssperre bleibt bestehen; PRQ-10 bleibt HOLD.

## Reproduktion und Nachweise

Aus dem Repository-Root mit der isolierten Interpreterumgebung und einem
frischen `TMPDIR`:

```sh
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1
PYTHONTRACEMALLOC=10 python -W always::ResourceWarning -m unittest discover -s tests -v
PYTHONTRACEMALLOC=10 python -W always::ResourceWarning -u /pfad/zur/evidenz/probe.py
```

Rohprotokolle, Exitcodes und das Prüfskript verbleiben im privaten lokalen
Nachweisbestand. Die versionierte Fassung enthält keine privaten
Ablagepfade, Verbindungskennungen, Datenbanken oder Rohprotokolle.
Für `probe.py` einen eigenen frischen Scratch-Pfad verwenden; das Skript
erzeugt dort ausschließlich lokale Entwicklungsdaten.

## Technische Konsolidierung

Der aktuelle Regressionstest exportiert den exakt gepinnten historischen
Commit `387b534cdf12efa615c0c6b4f061178d431694ba` aus den lokalen
Git-Objekten, ohne Ersetzungsrefs oder Nachladen fehlender Objekte. Ein
separater Python-Prozess mit `-I -S` führt aus diesem Export die sechs
unveränderten historischen PRQ-10-Tests aus. Der Unterprozess importiert
den historischen Verifier und die historischen Projektmodule ausschließlich
über den `src`-Pfad des Exports. Der umschließende Test schlägt fehl, wenn
der Export oder eine der Prüfungen fehlschlägt oder ein historischer Test
übersprungen wird.

Die erneute vollständige Offline-Regression auf CPython 3.13.5 bestand
129 Tests auf Suite-Ebene (106,310 s, keine Skips, keine `ResourceWarning`).
Darin sind die sechs historischen Prüfungen in einem Test zusammengefasst.
Der Isolationstest mit verfälschtem `PYTHONPATH`, einem lokalen
Ersetzungsref und einem abweichenden `sitecustomize` bestand mit Tracemalloc.

Der separate historische Verifier bestätigte 55 Basisblobs und 31 offene
Verpflichtungen. Auf dem Feature-Stand weist er weiterhin die
Quellabweichung zurück. Der strikte HOLD-Nachweis, der Seed Freeze v2 und
die Pilotsperre wurden für die Konsolidierung nicht geändert.
