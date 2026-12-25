# R08-B01 · Ressourcenadapter

**SBC-05 · Statische Lesefassung** · [Befund und Einschränkungen](../../ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md)

Der Ressourcenvertrag beschreibt einen exklusiven Teilbaum, simulierte Geburtsgrenzen und die Ablehnung eines neunten Tasks. Der Linux-Adapter verweigert operative Aufrufe.

Die Modellbelegung hat in der Spitze keine Reserve. Eine höhere Gleichzeitigkeit im historischen Pfad bleibt offen. Der synthetische Status kann keine Zielzulassung erzeugen.

## Erhaltene Quellen

- [adapter.py.txt](adapter.py.txt) — Inaktive Planung und Auswertung.
- [contract.py.txt](contract.py.txt) — Vertragslogik und Sperren.
- [synthetic.py.txt](synthetic.py.txt) — Modellierte Domäne.
- [test_domain.py.txt](test_domain.py.txt) — Historische synthetische Prüffälle.

## Redaktion und Integrität

Die Quelltexte sind als Text gekennzeichnet. Bindungswerte, lokale Zuordnungen und ausführungsbezogene Angaben wurden, soweit vorhanden, neutralisiert. Das README ersetzt die private Befehlsfolge. Ein Import oder Start wird durch diese Fassung nicht unterstützt. Der Bericht hält die historischen Ergebnisse fest. Es gab keine neue Qualifikationsserie für SBC-05.

Das [Paketmanifest](SHA256SUMS) bindet die Lesefassungen und diese Übersicht. Die Originalbindung bleibt im [Checkpoint](../../ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) getrennt ausgewiesen.

Die [Paketpositivliste](POSITIVE-LIST.txt) umfasst die Dateien dieses Veröffentlichungsverzeichnisses einschließlich Manifest und Liste. Der externe Bericht ist im globalen Inventar erfasst. Der historische Listenvertrag gilt für die damaligen Originalpfade.
