# EXP-01 · MDP01 · B2-F01-R01 · Bindung der Originale und striktes Replay

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

**Synthetische Qualifikation 55/55 · lesende Delta-Gegenprüfung PASS im Vertragsumfang.** Der ursprüngliche B2-F01-Kandidat bleibt unverändert. Die historische Erstbewertung seiner Schwächen und die [Gegenprüfung der Änderungen](ECA-01-EXP-01-MDP01-B2-F01-R01-Read-Only-Delta-Counterreview-v0.1.0.md) sind getrennt.

## Warum der Erststand scheiterte und was R01 ändert

| Befund | Korrektur an der geprüften Grenze | Aussagegrenze |
|---|---|---|
| F1: Ein nach Wait von 0 auf 1 geänderter innerer Exit konnte vor der ersten B2-Verankerung als neuer Ausgangssatz dienen. | Die einmal instrumentierte R08-A-Lektüre liefert die ursprünglich geprüften Slotbytes, Identitäten und das Audit-Inventar. Der Vertrag vergleicht damit Status, technischen Präfix, Claim, Operatorvorschlag und fertige Zeile vor und nach Antwort sowie bei Nachprüfung. | C1 bleibt für das ausdrücklich akzeptierte letzte Fenster. |
| F2: Mehrere Commitfelder konnten durch das letzte passende Feld verdeckt werden. | Bis 4.096 Bytes lesen. UTF-8 und eindeutige dekodierte Schlüssel auf allen Ebenen verlangen. Fließwerte und Sonderzahlen abweisen. Genau 17 kanonische Objekte müssen bytegleich rückkodierbar sein. | Acht gezählte Übergänge mit Prüfung vor jeder Zustandsänderung, Bindung von Modell, Update und Checkpoint. Kein Originalmodell. |
| F3: Vor dem Versuch angelegtes HOLD konnte nach einzelnem Verlust zu einer offenen Identität führen. | Vor weiterer Prüfung exklusiv anlegen, frühere Sperre mitvermerken, synchronisieren und rücklesen. Auch ein Teilmarker sperrt. | Keine unabhängige Verwahrung gegen vollständige administrative Löschung. |
| F4: Der spätere Verbrauch konnte eine neue Fristbasis liefern. | Ein BOOTTIME-Ursprung vor dem Versuchsmarker für private Treiberkopie, Verbrauch, Wait und Abschluss. | Vor 120 Sekunden Arbeitsschluss, vor 180 Sekunden Wait und synchronisierte Entscheidung. Keine physische Beendigungsgarantie. |

## Entwicklung und Reichweite

Eine Ressourcenprüfung gelang. Die erste Modulprüfung endete vor Testbeginn mit Exit 1. Der doppelte Import stieß auf den R02-Schutz. Nach Umstellung auf einmaliges Laden bestand die Modulprüfung. Die einzige vollständige gezielte Serie umfasste 29 geerbte Referenzfälle und 26 neue Fälle. 55 eindeutige Einzelresultate meldeten OK, Exit 0. Die Einzelmethoden sind in beiden Lesepaketen erhalten.

F1 und F2 sind im geprüften synthetischen Pfad bestanden. F3 gilt im vereinbarten Vertrauensmodell. Die gemeinsame Zeitbasis ist synthetisch geprüft. Der finale positive Fall enthält den tatsächlichen Wait eines harmlosen Prozesses. Das Sitzungsfenster, der produktive Commitpfad, unabhängige Verwahrung und R08-B bleiben offen. Der frühere reine Paketvergleich im README ließ den externen Bericht aus. Die vollständige ursprüngliche Positivliste ist korrekt.

---

[Zurück: B2-F01](ECA-01-EXP-01-MDP01-B2-F01-Minimal-Development-Acceptance-Contract-v0.1.0.md) · [Weiter: R08-B01](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md) · [Quellpaket](reference_models/exp01_mdp01_b2_f01_r01/README.md) · [Delta-Gegenprüfung](ECA-01-EXP-01-MDP01-B2-F01-R01-Read-Only-Delta-Counterreview-v0.1.0.md)

[Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
