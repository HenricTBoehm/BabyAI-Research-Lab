# ECA-01 – EXP-G01-F03 – Debian Target Qualification v0.1.0

**Prüfdatum: 24.12.2026 · PASS für die lokale synthetische F03-Komponentenprüfung auf dem Debian-Zielsystem.** Die integrierte Prozess-, Kommunikations- und Sicherheitsqualifikation steht aus. **EXP-G02 bleibt OPEN, EXP-G03 bleibt NOT AUTHORIZED, PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**

## 1. Zielsystemergebnisse

Die folgenden Ergebnisse wurden für die lokale Prüfung auf dem
Debian-13.7-Zielsystem übermittelt. Sie ergänzen den
[F03-Entwicklungsbericht](ECA-01-EXP-G01-F03-Protected-Learner-Interface-and-Experiential-Learning-Model-v0.1.0.md),
in dem die Notebook-Reproduktion noch offen war. Es wurden für diese
Dokumentation keine Prüfungen erneut ausgeführt.

| Prüfung | Ergebnis | Dauer | Exitcode |
|---|---|---:|---:|
| F03-Suite unter System-CPython 3.13.5 | **32/32 PASS**, keine Skips, keine `ResourceWarning` | 0,328 s | 0 |
| F03-Suite unter CPython 3.12.16 | **32/32 PASS**, keine Skips, keine `ResourceWarning` | 0,368 s | 0 |
| Direkter Aufruf von `controller.py` | Ausführung wie vorgesehen gesperrt | – | 2 |
| Direkter Aufruf von `learner.py` | Ausführung wie vorgesehen gesperrt | – | 2 |
| F02-Quellbindung | **Verifiziert**; lokaler SHA-256 stimmt mit der im F03-Controller hinterlegten Bindung überein | – | – |

Die Laufzeiten gelten für die gemeldeten Testsuiten. Sie sind keine
Latenz- oder Ressourcenmessung eines getrennten Learner-Prozesses.
Die beiden Exitcodes 2 belegen die Sperre der direkten CLI-Einstiege;
sie prüfen keine Betriebssystemgrenze.

## 2. Quellbindung und Baseline-Abgleich

`research/reference_models/exp01_g01_f02/journal.py` hat SHA-256
`4cdf2bce418a0a8d0e5b1d92dfa6ea7802c4cde377583ab7c16299da7b92a60d`.
Der lesend berechnete Wert stimmt mit `F02_SHA256` in
`research/reference_models/exp01_g01_f03/controller.py` und dem
Kandidateninventar im F02-Bericht überein. Auch die übrigen
Kandidatenquellen stimmen mit den dokumentierten Inventarwerten
der beiden Entwicklungsberichte überein:

| Kandidatenquelle | SHA-256 |
|---|---|
| F02 `test_journal.py` | `f4d9ebefecaa6cf43372bfbcda8d2efe4e18f65354fbe43a6730fe6453545ed6` |
| F03 `controller.py` | `6aa35757407d9306490fe896c3c0b6f4cbddddede0b33486a79da182e6549508` |
| F03 `learner.py` | `f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99` |
| F03 `test_f03.py` | `4dee9359b91af9bf420552a8bd512aed57e4b5e31c725fed5b1cdc555fe8e0bc` |

Die lokal vorliegenden F02- und F03-Paketdateien wurden zusätzlich
byteweise mit den entsprechenden Arbeitsbaumdateien abgeglichen.
Die Quellbindung weist Dateiidentität nach; sie ist weder eine
Transportauthentisierung noch eine Ausführungsfreigabe.

Die in [RQ01-F02](ECA-01-RQ01-F02-Prospective-Technical-Baseline-Requalification-v0.1.1.md)
qualifizierte ECA-01-Baseline besteht aus dem Kandidaten
`32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` und dem technischen Merge
`97547a09ee88794bb36c8191cddf3f94238ae2be`, beide mit Git-Tree
`4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`. Alle **66 Baseline-Pfade**
haben in diesen beiden Commits und im Arbeits-HEAD
`51f6ad2dcc3c86d94f0d5a94a0ba084987e41ff9` dieselben Blob-IDs und
Git-Dateimodi. Alle 66 Dateien im Arbeitsbaum stimmen byteweise
mit ihren qualifizierten Blobs überein. Die zwölf zusätzlichen
versionierten Pfade erklären den abweichenden Gesamt-Tree des
Arbeits-HEADs. RQ01-F02-Bericht, historisches PRQ-10-Register und
Seed Freeze v2 wurden zusätzlich gegen `HEAD` byteweise abgeglichen.
Dies ist eine Identitätsprüfung, keine erneute Baseline-Regression.

## 3. Konsolidierter Entwicklungsstand F01–F03

| Baustein | Vorliegender Entwicklungsnachweis | Verbleibende Grenze |
|---|---|---|
| **F01/R01 – Isolation und Laufzeittrennung** | Die [strikte Debian-Zielsystemprüfung](ECA-01-EXP-G01-F01-R01-Debian-Target-Qualification-v0.1.0.md) dokumentiert 22/22 Entwicklungstests, 29/29 Kernel- und Laufzeitprüfungen, Entwicklungs-Exit 0 und zwei Ablehnungen mit Exit 2. System-Controller 3.13.5 und isolierte Probe 3.12.16 sind getrennt. | Der feste Entwicklungsprüfpfad qualifiziert die tatsächlich verwendete Probe. Die Isolation des späteren F03-Learner-Prozesses mit seinen eigenen Importen und Kommunikationskanälen ist daraus nicht ableitbar. |
| **F02 – Persistentes Erfahrungsjournal** | Der [F02-Bericht](ECA-01-EXP-G01-F02-Persistent-Experience-Journal-and-Integrity-Qualification-v0.1.0.md) dokumentiert für die Entwicklungsumgebung 41/41 synthetische Tests je Laufzeit und je zehn Unterfälle zu abrupten Prozessabbrüchen. SQLite, getrennte Receipts, Pending und lesender Audit bilden die lokale Persistenzgrenze. Der F03-Entwicklungsbericht nennt zusätzlich eine bestandene synthetische F02-Zielregression; separate Abschlussdokumentation und CLI-Evidenz weist er als ausstehend aus. Der F02-Bericht selbst führt die strikte Dell-Reproduktion noch als OPEN. | F03 bestätigt die Quellbindung und prüft das Zusammenspiel mit F02 im synthetischen Adapter. Der vorliegende F03-Nachweis ersetzt keine separat protokollierte F02-Zielsystemprüfung. Lokale DB und Receipt liefern keine unabhängig verwahrte Latest-Head-Auskunft und keinen Nachweis für Stromausfalldauerhaftigkeit. |
| **F03 – Geschützte Learner-Schnittstelle und Referenzmodell** | Auf dem Debian-Zielsystem sind die synthetischen Komponentenprüfungen unter beiden Laufzeiten bestanden. Der In-Process-Adapter prüft gebundene Byte-Nachrichten, das synthetische F02-Receipt und den Audit von DB plus Receipts vor der Modellaktualisierung. Der exakte Replay prüft deterministische Konsistenz auf gebundener synthetischer Evidenz. | Keine gestartete Learner-Umgebung, kein realer IPC-Transport, keine Weltübergänge und kein Lernlauf. Ein gültiger Hash oder eine synthetische Commit-Nachricht belegt für sich keine Persistenz, Gegenstellenidentität oder Lernwirkung. |

## 4. Ausstehende integrierte Qualifikation

Für EXP-G02 sind die drei Bausteine im gemeinsamen Ablauf zu prüfen:

- **Prozess:** separat beaufsichtigter Learner-Prozess mit tatsächlich
  benötigter Laufzeit und Imports; F01-Grenzen für Dateisystem,
  Netzwerk, Prozessrechte und Ressourcen unter dieser Konfiguration
  nachweisen. Der Controller behält alleinigen Journalzugriff.
- **Kommunikation:** begrenzten realen IPC-Kanal und seine
  Gegenstellen-/Sitzungsbindung sowie das Verhalten bei Teilnachrichten,
  falschen, doppelten oder verspäteten Nachrichten, Verbindungsabbruch
  und Neustart prüfen. Eine gültige synthetische Nachricht im selben
  Prozess ist dafür kein Nachweis.
- **Sicherheit und Wiederanlauf:** nachweisen, dass nur ein tatsächlich
  bestätigter Journalzustand ein Modellupdate auslösen kann und dass
  unklare Commits, verlorene Bestätigungen, Pending oder Replay-Abweichungen
  zum Stopp führen, ohne automatische Fortsetzung oder Überschreiben der
  Evidenz. Integrierte Limits und unabhängige Aufsicht sind separat zu
  prüfen. Forensischer Replay ist keine Wiederaufnahmefreigabe.

**Disposition:** Synthetische F03-Zielsystemprüfung PASS; keine
integrierte EXP-G01- oder EXP-G02-Qualifikation. Es wurden keine
bestehenden Quellen oder historischen Nachweise geändert, keine
zusätzlichen Lernläufe oder Netzwerkverbindungen ausgelöst und
kein Commit, Push oder Merge vorgenommen.

**EXP-G02 OPEN · EXP-G03 NOT AUTHORIZED · PRQ-10 `HOLD-NOT-AUTHORIZED`.**
