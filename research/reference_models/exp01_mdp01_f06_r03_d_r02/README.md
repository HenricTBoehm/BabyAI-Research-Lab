# F06-R03-D-R02 · einmaliges serielles Verfahren

> **SBC-07 · Nur zur Prüfung.** Archivierte Paketübersicht. Kommandos, Interpreter- und private Belegpfade sind entfernt. Die historischen Referenzen gelten für die Originalebene. Technische Dateien sind ausschließlich als gesperrte Texte eingebunden. [Zuordnung und Grenzen](../../ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

Die Voraussetzungen des damaligen Versuchs sind im Paketbericht dokumentiert.

Der ursprüngliche Delta-Testtext wird wie bei D-R01 mit SHA-256-Pin und eigenem Importkontext geladen. Die ursprünglichen 13 Methoden und sechs zusätzliche Methoden laufen seriell in einer gemeinsamen Fail-fast-Auswahl. prepare bezeichnet zwei Zeitpunkte. Die historische Störung mit genau einer Nachricht zielt auf den Writer. Der separate Fall phase-prepare prüft den ersten Eintritt mit leerem Kanal. Durchgehend bleiben alle Gatter aktiv. Die zusammengesetzte Doppel-/Löschstörung ändert ausschließlich die lokale Negativfixture. Im positiven Pfad bleibt B alleiniger Kontoinhaber.

Die private Fixture-Probe verlangt 0700 und 0600, reale eigene UID, genau einen Link und R06-Rücklesung. Mindestens 64 MiB und 1024 freie Inodes. Die Subshell begrenzt den Prüftreiber. Voraussetzung sind die im Bericht beschriebenen Buchungs- und Quellenprüfungen. Bei unerwartetem Fehler verbleiben die benannte Fixture und die Ausgabe außerhalb von Git in privater temporärer Bereich. Nur erfolgreich geprüfte Szenarien räumen auf. Ein später genehmigter Versuch erhält durch B ein neues Quellensiegel, das dann auch das Abschlussmanifest dieser Korrektur erfasst.
