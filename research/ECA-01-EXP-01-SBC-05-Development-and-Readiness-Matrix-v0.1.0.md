# EXP-01 · MDP01 · SBC-05 · Entwicklung und Readiness

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

**Welche Entscheidung trägt der jeweilige Befund?** Die Zeilen beziehen sich auf ihren historischen Quellstand. Für eine Betriebsentscheidung zählt die restriktivste noch offene Bedingung.

| Stand | Geprüfte Aussage | Disposition | Erhaltene Grenze |
|---|---|---|---|
| [R04.0](ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.0.md) | Herkunft, Inhibitor und Kapazitätsstichprobe | Host-Offline FAIL · Deckel PARTIAL | Der Controller war erreichbar. Sandbox-Isolation schützt den Host nicht. |
| [R04.1](ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.1.md) | Owner legt Zeitpunkt fest | STOP / HOLD | Netztrennung vor dem später separat entschiedenen Start nachzuweisen. Früherer FAIL erhalten. |
| [R01](ECA-01-EXP-01-MDP01-F05-R04-R01-Temporary-Suspend-Policy-Qualification-v0.1.0.md) | Begrenzte Prüfung der temporären Deckelregel | HOLD vor Änderung | Aktive Übernahme und Rückkehr waren nicht sicher überprüfbar. |
| [R02](ECA-01-EXP-01-MDP01-F05-R04-R02-Supervised-Suspend-Operating-Profile-v0.1.0.md) | Variante B · Beaufsichtigter Suspend-Vertrag | Konzept genehmigt | Sieben Risiken fensterbezogen offen. Keine technische Zusage für alle Schlafwege. |
| [R03](ECA-01-EXP-01-MDP01-F05-R04-R03-Supervised-Admission-Contract-Implementation-and-Qualification-v0.1.0.md) | Revidierte Einmalzulassung · 18/18 final | PASS synthetisch | Bus-Fixture historisch fehlerhaft. Die Schlussfunktion war nicht operativ verbunden. |
| [R04](ECA-01-EXP-01-MDP01-F05-R04-R04-Operational-Start-Path-Verification-and-One-Time-Release-Preparation-v0.1.0.md) | Lesende Startpfadprüfung | BLOCKED | Altpfad erreichbar, einmalige Gesamtannahme nicht belegt. |
| [R05](ECA-01-EXP-01-MDP01-F05-R04-R05-Minimal-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md) | 22/22 synthetisch | Historisch bereit zur gesonderten Entscheidung | Falscher Zahltyp, verkürzter Audit, Frist, Änderungsfenster und Neustart von außen. |
| [R06](ECA-01-EXP-01-MDP01-F05-R04-R06-Closure-Integrity-Hardening-and-Adversarial-Qualification-v0.1.0.md) | 45/45 final, 22 übernommene Fälle | PASS synthetisch | Zwei frühe Fehlerstände. Dauerhafte Evidenz und äußerster Wait offen. |
| [R07](ECA-01-EXP-01-MDP01-F05-R04-R07-Proportionate-Closure-Semantics-and-Residual-Risk-Review-v0.1.0.md) | Lesende Befundmatrix 01–10 | 8 gelöst, 2 teilweise | Historische Positivbehauptung 01/02 unbelegt. C1 und C2 sperren die Freigabe. |
| [R08-A](ECA-01-EXP-01-MDP01-F05-R04-R08-A-Proportionate-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md) | Äußerer Wait und technische Zwischenmeldung | PARTIAL / HOLD | 0 Methoden im Fehlstart. 12 OK und 1 ERROR, danach isolierter FAIL. Nur 2/2 am Ende. Fall 15 offen. |
| [Scope](ECA-01-EXP-01-MDP01-Development-Scope-and-Acceptance-Boundary-Review-v0.1.0.md) | Abgrenzung feste Vektoren / eigene Wahl / Pilot | Konzept | B1 blieb vor der gesonderten Entscheidung maßgeblich. |
| [Owner](ECA-01-EXP-01-MDP01-B2-Owner-Profile-Acceptance-and-Implementation-Boundary-v0.1.0.md) | Prospektive B2-Grenze | Profil bestätigt | Nur verbliebenes C1-Fenster. Getrennte Entwicklungserlaubnis. Kein Laufrecht. |
| [B2-F01](ECA-01-EXP-01-MDP01-B2-F01-Minimal-Development-Acceptance-Contract-v0.1.0.md) | 29/29 positiv im damaligen Umfang | Gegenprüfung FAIL | Evidenzneubindung, mehrdeutiges Journal, Sperrverlust und spätere Fristbasis. |
| [B2-F01-R01](ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md) | 55/55 historisch · 29 + 26 | PASS synthetisch | Ein Modulabbruch vor Testbeginn. Keine administrative Löschfestigkeit. |
| [Delta](ECA-01-EXP-01-MDP01-B2-F01-R01-Read-Only-Delta-Counterreview-v0.1.0.md) | Lesender OpenCode-Abgleich | PASS im synthetischen Umfang | Einzelwirkung bei Markerentfernung nur begrenzt belegt. Externer Bericht im Listenvergleich. |
| [R08-B01](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md) | 44/44 · inaktiver Linux-Vertrag | PASS synthetisch | Spitze acht ohne Reserve. Tatsächlicher Pfad und Durchsetzung offen. |

## Was vor einer gesonderten Betriebsentscheidung fehlt

| Gegenstand | Stand | Fehlender Beleg |
|---|---|---|
| Historische F01–F03 | Qualifiziert in den jeweiligen Teilumfängen | Keine neue Messung. SBC-03 enthält eine redigierte Speicherfassung. |
| F04 ursprünglich | **HOLD** | Audit Exit 2 nach acht Commits und 16 isolierten Austauschen. Manifestdigest und UUID wurden verwechselt. Die Leser-Korrektur ist nicht durch einen integrierten Neulauf belegt. |
| C1 | B1 offen · B2 akzeptierter Rest | Der letzte Übergang bleibt im lokalen Vertrauensprofil. Fehlende Evidenz sperrt den vollständigen Nachweis. |
| C2 | R08-A PARTIAL · R01 synthetisch bestanden | Der reale Kontrollpfad benötigt gebundenen äußeren Wait, vollständige Nachprüfung und einmalige Entscheidung. |
| Taskbilanz | **BLOCKED** am Ziel | Sechs Basisrollen lassen zwei zusätzliche Tasks zu. Die tatsächliche Überlappung einschließlich Helper, Fehler und Threads ist unbelegt. |
| Linux-Zielkonfiguration | **NOT VERIFIED** | Vollständige Ahnenkette, Delegation, Zuständigkeit und rückgelesene exklusive Domäne fehlen. |
| Linux-Wirksamkeit | **NOT QUALIFIED** | Durchsetzung ab Geburt, abgelehnter neunter Task, physische Speicherwirkung, Swap, CPU und Cleanup offen. |
| Administrative Bereitstellung | **BLOCKED** | Keine gesonderte Entscheidung, keine eingriffsgebundene Rücknahme. |
| R08-B02 | **BLOCKED** | Schreibbilanz vor jeder Anforderung einschließlich Fehlpfaden und Abschlussreserve. |
| R08-B03 | **BLOCKED** | Unabhängiger Rückfall, gebundener Stopp, Eskalation, Wait, EOF, Leerheit, Schutz bis zur Entscheidung. |
| R08-B04 | **BLOCKED** | Frische Ziel-, Toolchain-, Offline-, Suspend-, Staging-, Kapazitäts- und Operatorbindung. |
| Einmaliger F04-8 | **BLOCKED / STOP / HOLD** | Alle Gatter desselben Kandidaten sowie getrennte Owner-Entscheidung erforderlich. |
| W0 | **BLOCKED** | Prospektive Wahl vor Outcome, exakte Commit- und Replaykette sowie eigene Entscheidung fehlen. |
| EXP-G02 | **HOLD** | Entwicklungsnachweis unvollständig. |
| EXP-G03 | **NOT AUTHORIZED** | Keine Explorationszulassung. |
| PRQ-07 / PRQ-08 / PRQ-09 | **HOLD** | OC01–12, RQ01–07 und SQ01–05 bleiben offen. |
| PRQ-10 | **HOLD-NOT-AUTHORIZED** | REL01–07, unabhängige Empfehlung und Owner-Freigabe fehlen. |

## Fachlicher Anspruch

Ein Wait belegt das Ende einer konkreten Instanz. Ein fehlerfreier Zähler-Replay belegt die kleine gebundene Testfunktion. Beide können gleichzeitig korrekt sein, während für den vollständigen Lauf die Stoppgarantie fehlt. Für ein wissenschaftliches Ergebnis müssen zusätzlich Wahl, Konsequenz und unabhängige Verwahrung einer frischen Sitzung belegt werden.

[Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
