# EXP-01-MDP01-F06-R03-B · Offline-Kandidat

> **SBC-07 · Nur zur Prüfung.** Archivierte Paketübersicht. Kommandos, Interpreter- und private Belegpfade sind entfernt. Die historischen Referenzen gelten für die Originalebene. Technische Dateien sind ausschließlich als gesperrte Texte eingebunden. [Zuordnung und Grenzen](../../ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

Die Voraussetzungen des damaligen Versuchs sind im Paketbericht dokumentiert.

## Lesepfad

- `continuity.Attempt` besitzt in der seriellen Fixture ein neues, leeres, privates Verzeichnis. Einmalverbrauch, Freigaben, aktiver Stop und Dateibindungen laufen über dieses Objekt. Die Test-Hooks modellieren festgelegte Zwischenpositionen. Die Uhr stammt aus dem Paket-A-Trace in Nanosekunden. Die Freigabe endet dauerhaft bei HOLD.
- `continuity.py` verwendet A mit Helfer, F04-Zulassung und Reservierung, den F01-Controller mit festem EIGHT-Vektor, F02-Transportformat, F01-Persistenz und das originale synthetische SQLite-Journal. Nur der vorhandene Journalwriter führt Transaktionen aus. Die Drahtdaten enthalten die zugelassenen F01-Nachrichten. Die Versuchsbindung bleibt beim Controller. Überprüfte Präfixe dienen ausschließlich der Integritätsprüfung des aktiven Versuchs.
- `history.py` kompiliert benannte historische Definitionen mit isoliertem Modulnamensraum. Der R06-Treiber würde über R02 das hier fehlende _ctypes und operative Komponenten laden. Die Fixture verwendet die Lease, die Snapshot- und Inventarfunktionen, das Dokumentenformat, den R08-A-Beobachter und B2-R01 ohne Treiberstart. Der Gerätewert st_dev ersetzt ausschließlich im privaten Fixture-Verzeichnis die Mount-ID. Zielmounts und echte PID-Beobachtung sind offen.
- `decision.py` verknüpft Auditdokumente, lokalen Replay, Prozessrollen, Modell und Checkpoint. B2s Zähljournal ist ein zusätzliches Prüfobjekt. Der Updatepfad liest die tatsächlichen SQLite-Rohbytes und die abgesetzten Receipts. Das Risiko C1 betrifft ausschließlich das Zeitfenster nach letzter Abschlussvalidierung. Der lokale synthetische Status hat keine operative Wirkung.
- `AUSGANG.sha256` inventarisiert den vorhandenen unversionierten Bestand. Die Positivliste enthält den Bericht und alle Paketdateien einschließlich des Manifests. Das Manifest enthält alle Positivpfade außer sich selbst. Alle Pfade sind projektbezogen.

Ein Testfall erhält ein frisches, automatisch aufgeräumtes temporäres Verzeichnis. Die festen Beobachtungen und die Ereignisfolge sind reproduzierbar. Sitzungsidentität, Challenge, Inodes, Quelldigest und Operatorbeleg sind versuchsspezifisch. Der Kandidat verlangt einen vertrauenswürdigen seriellen Testtreiber. Er ist kein Zulassungsdienst.
