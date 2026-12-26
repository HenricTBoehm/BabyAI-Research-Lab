# ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0 · Ergebnisnachtrag 26.12.2026

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

Der geforderte Bericht lag bereits unversioniert vor. Dieser additive Nachtrag dokumentiert den aktuellen Auftrag. Die dort beschriebenen früheren Läufe gehören zum Ausgangsbestand.

## Implementierung

Ressourcenvertrag **IMPLEMENTED**. Die vorhandenen Module contract, adapter und synthetic liefern Profil, Phasen und reine Belegprüfung. qualification.assess ergänzt den festen C-Digest, Zeitkonsistenz für einzelne Tasks und Auslöser sowie den vollständigen Schlusswrite. operational_start verweigert jeden Aufruf.

## Quellen und Ausgang

Projekt HEAD und Tree `8da85aec24f23af465e12bf9c15a178a7f558289 1f54fda57abf62f0b801fa7d4100093f043ddffd`. Versionierter Bestand sauber. Alle 82 unversionierten Ausgangsdateien einschließlich Bericht und Modell mit Einzelhash in AUSGANG.sha256. Maßstab ist git status -uall ohne ignorierte Dateien. Privater sauberer SBC-06-Prüfstand mit Commit und Tree `418fe2c064857e6dff796af8427300c5512d5b50 1ac8a72911bb819d8667ac1a860c2068f5482f60`. Elf Inventareinträge geprüft. 25 Pfadbindungen aus §1 des Ausgangsberichts abgeglichen, einschließlich F06, R01, R02, B01 und F04. R02 SHA-256 `4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7`. Historische B01- und F04-Manifeste geprüft. Keine Baselineänderung.

## Bilanz

| Bereich | Tasks | RAM MiB | VA MiB konservativ | CPU % |
|---|---:|---:|---:|---:|
| Steuerung |5|96|640|15|
| Rückfall |1|32|128|10|
| A gesamt |6|128|768|25|
| W |5|256|1280|75|
| Gesamt |11|384|2048|100|

VA pro Prozess A/W-Host/F02 128/256/128 MiB. Swap null. Arbeit 10, mit Helfer 11, Audit und Publisher seriell 6/0. Gemeinsames BOOTTIME-t0, Arbeit 120 s, Schluss ab frühestem Anlass maximal 60 s, absolut 180 s. A 1 MiB inklusive 4096 B Schlussreserve, W 48+8+64+1 MiB, 6 MiB gesperrt. Äußere Grenzen je 32 Versuche, Dispatches, Commits und Updates sowie 64 serielle Starts. Integriert 8 Schritte und 16 Starts, F02 historisch 20 inklusive Proben. Erfolgsfixtures für 1 und 8 Schritte.

## Synthetische Komponentenqualifikation

**PASS**. Ein gezielter Lauf gemäß README, CPython 3.12.16, Vorprüfung von Interpreter, Imports und Manifesten erfolgreich. 20/20 Methoden in 1,376 s, null Fehler, Fehlläufe oder Wiederholungen in diesem Auftrag. test_profile deckt die 15 im Ausgangsbericht beschriebenen Methoden einschließlich der vier positiven Kombinationen und der Ablehnungen aus Paket A ab. test_qualification prüft die vollständige Achterfolge mit Helfer, zukünftigen Schlussanlass, CPU-Sprung, unvollständige Schlussbuchung und Aktivierungsversuch. Bei der Quellensuche waren python im PATH und das private Commit im Hauptrepository nicht auflösbar. Lokaler Interpreter und privater Prüfbestand waren verfügbar.

## Plattformgrenzen

Tatsächliche Debian-Ressourcendurchsetzung **NOT QUALIFIED**. Direkte Erstplatzierung, geerbte VA, Vorfahren unter Last, unabhängiger Stopp, vollständige Schreibmessung unter SQLite und externer letzter Wait bleiben offen. Operativer Start **BLOCKED**. EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.

Bei der Manifestprüfung fiel eine Namenskollision mit dem vorhandenen SHA256SUMS auf. Die ursprüngliche Liste wurde aus der historischen Positivliste bytegenau wiederhergestellt und gegen den Ausgangshash geprüft. Das Delta verwendet SHA256SUMS.delta.
