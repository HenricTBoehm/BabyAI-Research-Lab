# MDP01-F05-R02 – synthetische Abschlussvorbedingungen

**SBC-04-Veröffentlichungsfassung (redaktionell neu gefasst).** Das Paket dient der statischen Prüfung. Zielpfade, private Originale, konkrete Zulassungsdaten und Kommandoblöcke fehlen. Die `.py.txt`-Dateien sind Quelltext-Lesefassungen mit Kennzeichnung. Das [Manifest](SHA256SUMS) bindet diese Dateien und dieses README; es ersetzt keinen Originalpin.

- [`bindings.py.txt`](bindings.py.txt): Quellpins, private Ablage und exklusiver, dauerhafter Einmalverbrauch.
- [`launcher.py.txt`](launcher.py.txt): historischer Aufrufvertrag mit Originalbindung, Vorprüfungen, Ergebnis- und Nachaudit-Gates.
- [`inhibitor.py.txt`](inhibitor.py.txt) und [`supervision.py.txt`](supervision.py.txt): logind-Lebensdauer, Capture, Zeitgrenzen und bestätigter Prozessschluss.
- [`test_bindings.py.txt`](test_bindings.py.txt) und [`test_supervision.py.txt`](test_supervision.py.txt): historische synthetische Vertragsquellen.

Der [R02-Bericht](../../ECA-01-EXP-01-MDP01-F05-R02-Synthetic-Final-Run-Preconditions-Implementation-and-Qualification-v0.1.0.md) dokumentiert 20/20 bestandene Vertragsprüfungen. Der [R03-Bericht](../../ECA-01-EXP-01-MDP01-F05-R03-Target-Runtime-Preconditions-Qualification-v0.1.0.md) dokumentiert die Grenzen der historischen Laufzeitprüfung. SBC-03 bleibt Referenz für die veröffentlichten Bytes; der private Originalkandidat ist separat gebunden. Der synthetische Abschlusslauf bleibt **BLOCKED**.
