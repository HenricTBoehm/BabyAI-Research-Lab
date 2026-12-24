# ECA-01 / EXP-01 – EXP-G02-F05-R02 – Debian Development Handover v0.1.0

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

**24.12.2026 · R02-Quellen im Arbeitsbaum vorhanden; strikter Zielsystemlauf HOLD.** 15 Offline-Vertragstests bestanden; der reale Timeout-Negativtest bestand. Die feste positive Sitzung wurde beim ersten isolierten Learner-Start gestoppt. Es liegt kein R02-Zielsystem-PASS vor.

## 1. Übernommene Evidenz und neuer Kandidat

Der [gemeldete R01-Zielsystem-PASS](ECA-01-EXP-G02-F05-R01-Debian-Target-Qualification-v0.1.0.md)
bleibt separat. Für einen **früheren, nicht mehr verfügbaren R02-Entwurf**
meldet die Übergabe acht W0-Kernelaufrufe und Journal-Commits mit
Checkpoints, 17 getrennte Präfix-Austausche, 34 beobachtete innere
Prozess-Exits, äußere Namespace-/Mount-Prüfungen und einen Timeout-Fall
mit zwei beobachteten Exits. Der geschlossene Journal-/Checkpoint-Audit,
39.834 vorgehaltene Bytes und ein Abschlussmarker wurden berichtet.
Der Executor verwendete ein anderes CPython-3.12.16-Präfix und umging
wegen UID-Mapping die Host-Tool-Eigentümerprüfung. Nach einem Fehler beim
Schreiben von `uid_map` blieb das äußere procfs privat und schreibbar,
das innere schreibgeschützt. Die finalen Quellen, Rohlogs und
Regressionsresultate dieses Entwurfs sind nicht verfügbar. Kein ZIP und
kein qualifizierter Lauf dieses Entwurfs werden daraus abgeleitet.

Die **neue** Implementierung liegt ausschließlich unter
`research/reference_models/exp01_g02_f05_r02/`. Der Controller prüft
den exakten R01-Controller und dessen transitive Quellbindungen,
bildet einen privaten Staging-Snapshot und behält Fixture, Script,
Kernelzustand und Journal auf der Controller-Seite. Der feste
Acht-Schritt-Vektor bleibt unverändert. Attempts werden vor der
Vorschlagsanfrage erfasst; F02-Prepare liegt vor dem tentativen
W0-Aufruf und der Commit-/Receipt-Audit vor der isolierten
Modellrekonstruktion. Das Speichern und Prüfen des Checkpoints liegt
vor der Übernahme des privaten Folgezustands. Fehler halten den
Vorgang an, ohne einen Ersatzlauf zu starten.

Die Learner-Root enthält den F03-Pure-Learner, die R01-Kernelprobe und
das neue Präfix-Protokoll. Ein Prozess empfängt höchstens einen
kanonischen Frame bis 2.048 Bytes mit Identität, Manifestbindung,
Sequenz und bestätigten früheren Tripeln; `PROPOSE` erhält zusätzlich
die aktuelle sichtbare Beobachtung. Die Antwort wird mit dem
controllerseitigen, unabhängig von F03 implementierten rationalen
Orakel verglichen. Das Protokoll enthält weder Fixture noch Script,
zukünftige Ergebnisse oder private Zustände. Die Handlungsfolge ist
vorab festgelegt; ein Vorschlag löst keinen frei gewählten
Weltübergang aus. Der synthetische Manifestwert `seed` ist `null`.

## 2. Aktueller Debian-Lauf

| Pfad | Beobachtung |
|---|---|
| `/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v` | **15/15 PASS**, 0,538 s, Exit 0, keine Skips oder gemeldete `ResourceWarning`. Der Kernel ist in der Suite gemockt; sie startet keine Learner-Sandbox. |
| `/usr/bin/python3 -I -S -B controller.py` | Exit **2**, `EXP-G03 NOT AUTHORIZED; use only --verify-development-only`. Zusatz- und interne Child-Argumente von außen werden in der Suite ebenfalls abgewiesen. |
| `/usr/bin/python3 -I -S -B -W error::ResourceWarning controller.py --verify-development-only` | **Exit 2 / HOLD**. Strikter Hostpfad ohne Tool-/Runtime-Override; äußerer Timeout-Fall bestand, positive Sitzung stoppte vor dem ersten Learner-Austausch. |

Die vollständige Kontrollausgabe bleibt privat archiviert.

In `session/stdout.log` steht nur `PASS outer-boundaries-ready`.
`session/stderr.log` enthält `F05-R02 HOLD: launcher exited before leaf observation`.
Das grenzt den Fehler auf den Start bzw. die Beobachtung des ersten
inneren Learner-Prozesses ein; der konkrete Startfehler wurde nicht
erfasst. Die äußere Boundary- und Host-Handshake-Prüfung wurde erreicht.
Der separate 4-s-Timeout-Fall hatte keine Lernnachricht und hinterließ
keine Journaldateien. In der positiven Sitzung sind nur der erste
Attempt, das Manifest und die initialisierte Journaldatei vorhanden;
es wurden weder ein W0-Schritt noch ein Erfahrungscommit oder
Checkpoint erreicht. Es gibt keine Supervisor-Akzeptanzdatei.
Gemäß Stop-Regel wurde kein zweiter Versuch unternommen.

### Zurückbehaltene lokale Evidenz

Privates Verzeichnis: `[privater Evidenzpfad]`.
Die persistierten Teilbelege wurden für diesen Bericht nur gelesen und
gehasht, nicht erneut als Journal geöffnet. Insgesamt **21.389 logische
Dateibytes**; diese temporäre lokale Ablage ist keine dauerhaft
qualifizierte, unabhängig administrierte Verwahrung.

| Datei relativ zum Evidenzverzeichnis | Bytes | SHA-256 |
|---|---:|---|
| `fault/stdout.log`, `session/stdout.log` (jeweils) | 28 | `7021820e4d8b653ae15011612ae3a5e0b1aaa8b55882096d7252f1565eebe80a` |
| `fault/stderr.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `fault/watchdog.json` | 80 | `0a3dc554515c2cb8a2c2cdbb3abff3437565ea7320fdbbf96310114ce782bd9d` |
| `outside-canary` | 26 | `04a5e1e805de302acc58c14d408fd4349baf475a7494bd8132c0e94bd67d4b5a` |
| `session/stderr.log` | 54 | `1e672aeb14da41e282a34e009fec1c36e567420cc71ca7db14456df8a3fc6683` |
| `session/data/session-manifest.json` | 481 | `54190215b49e2d0bff289f27b3a1d4b6ced0834599089f7e48cf11e7ff4dceb3` |
| `session/data/attempt-01.json` | 212 | `f69ddcbe9e4157d64000f7b81b3fbdec479179c4ddd2e7c31f5a620518e91a5d` |
| `session/data/journal/journal.sqlite3` | 20.480 | `c36ce8bc528563be8f9d234ef8eba4e3b132a59a24cb45214256e0451a89ff38` |

Manifestbindungen vor dem Fehler: Runtime-Source-Inventar
`2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7`,
Learner-Staged-Root-Inventar
`299ed638cc697f3ab437d7d39b297f67f6b249f40fdf9d8170fc2c43ca7d4031`,
aggregierte Quellbindung
`ffce83e0ef4aba0b4b2e1bad081bf1204f258552191fbe613950c96d7e1e76c9`.
Die Gleichheit des Runtime-Inventarwerts mit dem gemeldeten R01-Wert
ersetzt keinen R02-Ende-zu-Ende-Nachweis.

## 3. Verbleibende Grenzen und Disposition

- Die Ursache des inneren Startfehlers bleibt offen. Der nächste
  Entwicklungsschritt ist, den ursprünglichen inneren Startdiagnostik-
  Befund vor dem generischen Beobachtungsfehler begrenzt zu erhalten.
  Störungen dürfen nicht durch deaktivierte Toolprüfungen, Änderungen
  am Learner-seccomp oder einen automatischen Retry verdeckt werden.
- Die äußere seccomp-Denylist ist eine zusätzliche Grenze für den
  **vertrauenswürdigen** Controller, kein Schutz für beliebigen Code. Das
  äußere procfs muss für vertrauenswürdiges verschachteltes Namespace-
  Setup schreibbar bleiben. Die innere read-only-procfs-Prüfung und
  vollständige R01-Learner-Evidenz wurden im R02-Positivfall nicht erreicht.
- 120 s monotone Host-Frist ab Launch, 512 MiB Adressraum pro
  Controller-Prozess, 60 s CPU und 64 KiB pro Datei sowie externes
  Polling der 16 MiB logischen Evidence-Dateien sind keine aggregierte
  cgroup-Grenze oder harte Dateisystemquota. Host-Staging und
  nachgelagerter Audit liegen außerhalb der Launch-Frist.
- Audit des geschlossenen Journals, alle acht Attempts/Checkpoints,
  frischer finaler Replay und erfolgreicher Nachabgleich von Quellen und
  Staging bleiben für den strikten Positivlauf OPEN. Temporäre Logs und
  Digests etablieren keine unabhängige Retention.
- Alle 66 Dateien der qualifizierten ECA-01-Baseline (RQ01-F02-Tree
  `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`) sind bytegleich; ihr
  Blob-/Modusbestand blieb gegenüber Arbeits-HEAD `51f6ad2` unverändert.
  Keine Änderung früherer Quellen, historischer Evidenz oder Seeds.

SHA-256 der neuen Quellen:

```text
f3c5fcb14f1efd1f65f994671b611d0273c5cf74700086c52d75bc3afb5ddc4a  adapter.py
891a927f763925a48dedcce01eff7a132535cc7237b9009ef12f3f9be941d0b5  controller.py
a4838e37fa34570ada84dbcd540f790fcf9c5c8ebd4cdcb48f6dde18e36120df  protocol.py
f808dd4b0f00562ffde3b53c0539a523d48d407535091030b7f25a5bd346e981  test_r02.py
9fc950e1f5b70a5ba43add4e242a04e47bfd5de6f49effe7a4cb8f01d1ebf4bc  worker.py
```

Keine Netzwerkverbindung, keine Exploration, kein Pilot und kein
Commit, Push oder Merge. **EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10
`HOLD-NOT-AUTHORIZED`.**
