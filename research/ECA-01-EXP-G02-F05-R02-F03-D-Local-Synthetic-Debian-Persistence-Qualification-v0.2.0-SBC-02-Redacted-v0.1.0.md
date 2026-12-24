# EXP-G02-F05-R02-F03-D — Local Synthetic Debian Persistence Qualification

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Bericht v0.2.0 · 24.12.2026 · ergänzende Owner-Genehmigung zum Ressourcenrahmen

**STOP / HOLD in der Enforcement-Vorprüfung.** Die Obergrenzen sind jetzt verbindlich. Für den vorgesehenen F03-D-Lauf sind jedoch weder die sitzungsspezifische Prozessgrenze noch die aggregierte Evidenzspeichergrenze nachgewiesen. Ein gebundener Gesamt-Watchdog und ein nachgewiesener Cleanup aller Nachfahren fehlen ebenfalls. **0 von 11 Persistenzprüfungen ausgeführt.** Der [Bericht v0.1.0](ECA-01-EXP-G02-F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md) bleibt als historische Vorprüfung erhalten.

## 1. Genehmigte Grenzen und Durchsetzung

| Ressource | Obergrenze | Tatsächlicher Befund |
|---|---:|---|
| Gesamtdauer | 300 s | **Offen.** Der Aufruf der lesenden Vor-/Nachprüfung hatte ein eigenes `timeout` von 20 s mit 2 s Kill-Karenz. Für den Persistenzlauf war kein übergeordneter monotoner Watchdog gebunden, der Prüfphase und Cleanup gemeinsam erfasst. |
| Prüfphase | 240 s | **Offen.** Keine durchgesetzte Sitzungsdeadline, die nach spätestens 240 s weitere Tests unterbindet und den Cleanup einleitet. |
| Cleanup-Reserve | 60 s | **Offen.** Kein gebundener Mechanismus zum Beenden und Bestätigen aller Nachfahren in der Reserve. `cgroup.kill` war am bestehenden Terminal-Scope vorhanden; diese Gruppe war keine F03-D-Testgruppe und wurde nicht signalisiert. |
| Einzeltest | 20 s | **Offen.** Kein Teststarter mit eigener monotoner Einzeltestdeadline und Abbruch der zugehörigen Nachfahren gebunden. Der Timeout der Vorprüfung deckt diese Anforderung nicht ab. |
| Gleichzeitige Prozesse einschließlich Nachfahren | 4 | **Offen.** `cgroup2` und der `pids`-Controller sind vorhanden. Die bestehenden Scope- und Nutzerlimits waren keine F03-D-Sitzungsgrenze. Keine eigene F03-D-cgroup mit `pids.max` eingerichtet oder nachgewiesen. |
| Virtueller Adressraum pro Prozess | 128 MiB | **Kernelmechanismus in Kurzprobe bestätigt; Sitzungsbindung offen.** `prlimit --as=134217728:134217728` setzte vor `exec` das weiche und harte `RLIMIT_AS`. Die gestartete CPython-3.12-Probe las beide Werte zurück: Eine kleine anonyme Abbildung gelang, eine zusätzliche Abbildung von 128 MiB scheiterte mit `ENOMEM`, und das Anheben des harten Limits wurde abgewiesen. Kein Testprozess wurde damit gestartet. |
| Summiertes Adressraumbudget | 512 MiB | **Offen.** Vier kernelbegrenzt zulässige Prozesse zu je höchstens 128 MiB würden diese Grenze gemeinsam durchsetzen. Derzeit fehlt der Nachweis, dass beide Grenzen gleichzeitig für alle Sitzungsprozesse gelten. Eine cgroup-Speichergrenze misst keinen virtuellen Adressraum. |
| Zusätzlicher Evidenzspeicher | 128 MiB | **Offen.** Der genehmigte ext4-Pfad hatte Projekt-ID 0 ohne Projektvererbung (`lsattr -dp`); für den Lauf ist keine wirksame harte Gesamtquote nachgewiesen. Freier Platz, Einzelfilelimits oder nachträgliche Messung begrenzen die Summe aus DB, Sidecars, Receipts, temporären Dateien und Protokollen nicht. |
| Automatische Wiederholungen | 0 | Kein Persistenzlauf und keine Wiederholung. Für einen späteren Lauf muss der konkrete Starter jeden Fall höchstens einmal ausführen und nach einem Fehler ohne Retry oder Resume in den Cleanup wechseln. |

Es wurden keine Limits am bestehenden Terminal-Scope, keine Dateisystem- oder Quota-Einstellungen und keine Systemkonfiguration geändert. Die einzige dynamische Enforcement-Probe betraf den Adressraum ihres eigenen kurzlebigen Prozesses. Sie endete regulär mit Exit 0 und wurde vom Prüfprozess gereapt.

## 2. Ergebnis und beobachteter Verbrauch

| Evidenzklasse | Ergebnis |
|---|---|
| Lokale nichtflüchtige Speicherortqualifikation | Kanonischer Pfad, gebundenes lokales Nutzerkonto, Modus `0700` und lokaler ext4-Mount auf einem lokalen Blockgerät bestätigt. Keine dynamische Speicherort- oder Synchronisationsqualifikation. |
| Transaktionale Integrität | Nicht geprüft. Kein Schreibtest, Commit, Receipt, Fault-Injection, Replay oder dynamischer Gate-Test. |
| Prozess-Recovery | Nicht geprüft. Kein Wiederöffnungstest nach regulärem oder erzwungenem Prozessende. |
| Wiederlesbarkeit nach Systemneustart | Nicht geprüft. |
| Stromausfallsicherheit | Nicht nachgewiesen. |

- **Persistenzlauf:** 0 Testprozesse, 0 Testlaufzeit, 0 B zusätzliche Testevidenz. Der genehmigte Pfad blieb leer; es entstanden keine Fehler- oder Teilartefakte eines Persistenztests.
- **Gemessene Vor-/Nachprüfung einschließlich Kurzprobe:** 1,229 s monotone Laufzeit; Peak-RSS des Prüfprozesses 22.516 KiB und größter Peak-RSS eines beendeten direkten Kindprozesses 22.352 KiB. Der Prüfprozess wartete jeweils auf seinen einzigen gleichzeitig gestarteten direkten Kindprozess. Diese Messung umfasst weder den umgebenden Terminal-Scope noch dessen Prozesse und ergibt keinen aggregierten Lauf-Peak.
- **Adressraum-Kurzprobe:** `VmPeak` 18.332 KiB, `VmHWM` 12.440 KiB. Die abgewiesene Abbildung belegte keinen weiteren Adressraum. Die Werte sind Beobachtungen aus der Probe und keine Sitzungsmessung.

## 3. Integritätsnachprüfung

Die lesenden Abgleiche vor und nach der Enforcement-Probe lieferten dieselben Bindungen:

- `HEAD` `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`; **137/137** Baseline-Pfade in Inhalt und Git-Modus bestätigt. Index SHA-256 `ac075b0284aa4a4d69c2acad0be3a6873f1a000f094f6ecc11f6148404f308eb`.
- **54/54** SBC-01-Prüfsummen für Git-Blobs und Arbeitsdateien; **66/66** ECA-01-Pfade in Blob und Modus. Beide ECA-01-Referenzcommits banden Tree `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`.
- **42/42** historische Prüfsummeneinträge (20 Provenienz, 6 synthetische R01-Prüfungen, 12 R02-Host-, 4 R02-Launcher-Einträge), **12/12** R04-Einträge, **19/19** R05-Archiveinträge und **10/10** F03-B-Privateinträge. Das inventarisierte R05-Roh-JSON bestätigte `request_bytes_sent=0`. Historische Journale wurden nur gehasht.
- **25/25** F03-B-Quelldateien mit Aggregat `09942ba3bc5148862cd5095d3d0dc3ab9f2d1d914bf17c54656750c500520bae` und der separate Pin von `test_f03b.py` stimmten. Das R04-Aggregat (24 Dateien), das rekonstruierte frühere R02-Aggregat und der Acht-Schritt-Vektor stimmten ebenfalls. Der integrierte F03-B-Einstieg bleibt mit `QUALIFIED_STORAGE = None` gesperrt.
- Für v0.1.0 blieb SHA-256 `a5ef0dde9c061066a42404ce002985cdbb24798a170543bea51321ed2022529b` unverändert. Der genehmigte Pfad blieb derselbe Verzeichnis-Inode und leer.

## 4. Minimaler Korrekturvorschlag zur separaten Genehmigung

1. Einen kleinen einmaligen Test-Supervisor für die bereits genehmigten Fälle binden. Eine dedizierte cgroup-v2-Prozessgrenze muss den Supervisor, Hilfsprozesse und alle Nachfahren im Gesamtbudget berücksichtigen, etwa mit `pids.max=4` für die Sitzung und einer getrennt beendbaren Worker-Untergruppe. Für alle Sitzungsprozesse weiches und hartes `RLIMIT_AS=128 MiB` vor dem Programmstart setzen und nachweisen. Die Testprozesse dürfen nicht aus der gebundenen Gruppe wechseln können.
2. Eine harte ext4-Projektquote von höchstens 128 MiB für ein frisches, privates Sitzungsverzeichnis auf dem genehmigten Mount bereitstellen. Projektvererbung sowie die Erfassung sämtlicher DB-, temporärer und Protokolldateien auch bei Abbruch prüfen; zusätzliche beschreibbare Ablagen ausschließen. Die Quota nur mit isolierter synthetischer Vorprüfung verifizieren, ohne den Host-Speicher zu erschöpfen. Falls die Quote zusätzliche Provisionierung oder privilegierte Änderungen erfordert, bleibt deren Einrichtung separat zu genehmigen.
3. Im Supervisor absolute monotone Fristen ab Sitzungsstart binden: Testdeadline spätestens 20 s nach Teststart und nie später als die Prüfphasengrenze bei 240 s. Danach keine weiteren Starts. Die verbleibende Zeit bis 300 s dient ausschließlich dem Cleanup: nur die gebundene Worker-Gruppe beenden, direkte Kinder reapen und die leere Worker-Gruppe per `cgroup.events` (`populated=0`) bestätigen. Fehlende Exitbestätigung bis zur Gesamtdeadline bedeutet HOLD. Keine automatische Wiederholung; Teilbelege bleiben am ursprünglichen Ort.

Kein Neustart, Stromausfalltest, Learner-Start, Netzwerk, Exploration, integrierter R02-Lauf oder Pilot. Keine Baselineänderung, kein Commit, Push oder Merge. **Kein lokaler synthetischer oder operativer Persistenz-PASS.**

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
