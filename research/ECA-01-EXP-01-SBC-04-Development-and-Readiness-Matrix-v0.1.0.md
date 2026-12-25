# EXP-01-SBC-04 – Development and Readiness Matrix v0.1.0

**25.12.2026 · Historische Befunde, statisch konsolidiert.** Die Befunde gelten jeweils im Umfang der damaligen Prüfung.

| Gegenstand | Historischer Befund / Status | Grenze |
|---|---|---|
| MDP01-F01 | **24/24 PASS** | Synthetischer Controllervertrag. Die historische Repo-Regression ist ein separater Befund. |
| MDP01-F02 | **16/16 PASS** | Komponentennachweis für den gebundenen isolierten Learner-Pfad, keine Host-Offline-Zusage. |
| MDP01-F03 | **18/18 PASS** | Begrenzter Persistenzvertrag. Der separate historische Acht-Schritt-Fall begründet keine allgemeine Custody-, Quoten- oder Stromausfallsicherheitsaussage. |
| MDP01-F04 | **21/21 Komponententests PASS; integrierter Abschluss HOLD** | Der ursprüngliche integrierte Audit endete mit Exit 2. Quellenkorrektur und lesende Nachprüfung heben den HOLD nicht auf. Der korrigierte Abschluss ist nicht ausgeführt. |
| MDP01-F05 / R01 | F05 historisch **HOLD – PROFILE DECISION REQUIRED**; R01 nahm das Profil prospektiv an, der Lauf blieb **BLOCKED**. | Profilannahme ist keine Laufgenehmigung. |
| MDP01-F05-R02 | **20/20 Vertragsprüfungen PASS** (8 Bindungsfälle, 12 Prozess-/Zeitfälle). | Ausgabegrenzen, Aufsicht, private Ablage und Einmalverbrauch sind im berichteten Umfang belegt. Die tatsächliche Laufumgebung und eine konkrete Einmalzulassung bleiben getrennte Vorbedingungen. |
| MDP01-F05-R03: Herkunft | **PASS** | Original- und Veröffentlichungsstände unterschieden. Der Vertragsabgleich war kein erneuter 20/20-Lauf. |
| MDP01-F05-R03: Suspend | **PASS / PARTIAL** | Erwerb, Haltedauer, Freigabe und Verlustbehandlung des Inhibitors: PASS im geprüften Umfang. Physische Unterdrückung für alle vorgesehenen Idle-, Deckel- und manuellen Schlafpfade: PARTIAL. |
| MDP01-F05-R03: Host-Offline | **FAIL** | Der historische Hostzustand scheiterte am Offline-Gate. Die Isolation des Learner-Pfads ersetzt keine Offline-Zusage für Host oder Controller. |
| Historische R02-Verfahrensabweichung | **Nicht gewertet** | Die irrtümlich begonnene allgemeine Repo-Regression wurde abgebrochen (berichteter Exit 143). Vollständiger Umfang und Cleanup sind nicht belegt. |
| Synthetischer Abschlusslauf | **BLOCKED** | Offline-Bereitschaft, beaufsichtigter Suspend-Schutz und separate Owner-Entscheidung fehlen. Keine echte Einmalzulassung ausgestellt oder verbraucht. |
| MDP01-F05-R04 | **Prospektiver nächster Schritt** | Die offenen Laufzeitbedingungen klären und erst danach eine getrennte Owner-Entscheidung vorbereiten. R04 ist hier weder durchgeführt noch freigegeben. |

**Historische Summe: 99 bestandene Komponenten- und Vertragsprüfungen** (24 + 16 + 18 + 21 + 20). Die Summe ist weder eine neue Regression noch eine operative Gesamtqualifikation. R03-Befunde, separate historische Regressionen und die R02-Verfahrensabweichung gehen nicht in die Summe ein.

Referenzen: [SBC-03-Matrix](ECA-01-EXP-01-SBC-03-Prospective-MDP01-Development-Checkpoint-v0.1.0.md#3-konsolidierte-entwicklungs--und-readiness-matrix), [R02-Bericht](ECA-01-EXP-01-MDP01-F05-R02-Synthetic-Final-Run-Preconditions-Implementation-and-Qualification-v0.1.0.md), [R03-Bericht](ECA-01-EXP-01-MDP01-F05-R03-Target-Runtime-Preconditions-Qualification-v0.1.0.md).

**MDP01 NOT AUTHORIZED FOR EXPLORATION · EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED · keine Pilotfreigabe.**
