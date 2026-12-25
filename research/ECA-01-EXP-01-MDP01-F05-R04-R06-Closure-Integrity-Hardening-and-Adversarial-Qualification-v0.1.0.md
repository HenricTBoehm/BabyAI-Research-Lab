# EXP-01 · MDP01 · F05-R04-R06 · Abschlussintegrität

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

**45/45 im finalen synthetischen Stand. Operativ STOP / HOLD.** R06 bindet den wartenden Beobachter an den Einmalverbrauch, liest die fünf technischen Slots und prüft das detaillierte Audit-Inventar. Vor und nach Operatorantwort müssen dieselben Bytes und Objektidentitäten vorliegen. Claim und Schlussmarker werden im gebundenen Ergebnisslot synchronisiert und rückgelesen.

## Verschärfung und Grenzen

* F01: Nur echte Integer für Exit und Wait, vollständiger Konsolen- und Auditvertrag. Der alte Befund zu bereits geprüften Cleanup-Feldern bleibt in seiner Herkunft offen.
* F02: Ein technischer Wait nach 130 Sekunden mit Schließung nach 131 Sekunden wäre selbst innerhalb der Gesamtzeit zu spät. Arbeit und Audit müssen vor 120 Sekunden schließen.
* F03: Konsum, Stoppbindung, technische Slots und referenzierte Belege werden an die technische Entscheidung gebunden. Auch ein bytegleicher Austausch während der Antwort muss auffallen.
* F04: Der tatsächliche Status wird innerhalb des einmaligen Wartens übergeben. Neuansatz nach Abbruch, falsche Instanz und erneute Entscheidung sperren.

| Historischer Stand | Resultat |
|---|---|
| Adapter für Entwicklungsfixture | 41 OK, 1 FAIL, 2 ERROR aus 44 |
| Adapter für Pfadtyp | 41 OK, 1 FAIL, 2 ERROR aus 44 |
| Vor zusätzlicher Bash-Fristprüfung | 44/44 OK |
| Final | 45/45 OK, keine Auslassung |

Insgesamt 177 Methodenausführungen und 171 OK. Die drei jeweils betroffenen integrierten Fälle der ersten beiden Serien hatten keinen gültigen Fixture-Nachweis. Die spätere Verschärfung sichert die Ablehnung verspäteter Annahme. Sie garantiert keinen physischen Stopp blockierter Arbeit. Der technische Schutz endet vor vollständiger äußerer Disposition. Der Endmarker bleibt ein Zwischenstand, sobald die betrachtete Instanz auch danach scheitern kann. R07 dokumentiert diese Reichweitengrenze.

---

[Zurück: R05](ECA-01-EXP-01-MDP01-F05-R04-R05-Minimal-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md) · [Weiter: R07](ECA-01-EXP-01-MDP01-F05-R04-R07-Proportionate-Closure-Semantics-and-Residual-Risk-Review-v0.1.0.md) · [Quellpaket](reference_models/exp01_mdp01_f05_r04_r06/README.md)

[Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
