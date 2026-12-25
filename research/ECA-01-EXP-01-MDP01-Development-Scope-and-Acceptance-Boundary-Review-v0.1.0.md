# EXP-01 · MDP01 · Entwicklungsumfang und Grenze der Annahme

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

**Konzeptbefund vor der Owner-Entscheidung.** Der Review ordnet die Entwicklung der Frage unter, ob ein Erfahrungsdatensatz von einer eigenen sichtbarkeitsgebundenen Wahl stammt. Ein fest vorgesetztes Testvektorprotokoll beantwortet nur die Frage, ob die Verarbeitung rekonstruierbar ist.

| Bereich | Urteil über den damaligen Stand |
|---|---|
| A · Acht feste Schritte | Herkunft und deterministisches Nachlesen prüfen. Der historische Auditbruch sperrt den integrierten Befund. |
| B · Eigene Aktion | Handlung vor dem Outcome binden, angenommene Wahl genau einmal wirken lassen, vor Lernänderung committen und ab Genesis ohne zweite Wirkung nachprüfen. |
| Wissenschaftlicher Pilot | Eigene Verwahrung, vorab festgelegte Auswertung und unabhängige Freigabe bleiben zusätzlich erforderlich. |

Der Review analysiert Einmalrecht, Baselines, Genesis, Isolation, Kausalität, Journal, Checkpoints, Replay, Hostbindung, Fristen, Speicher, Schreibwege, Beobachtung und abschließende Verwahrung. Der historische Katalog bleibt in der lokalen Originalfassung erhalten. Die publizierte Kurzfassung fasst ihn nach Entscheidungswirkung zusammen.

Die frühere Stichprobe mit vier Tasks bei 42 Identitäten ist ein Messpunkt. Acht Slots ab Geburt können nur bei lückenloser Limitvererbung die 2-GiB-Aussage stützen. Die allgemeinen 128 MiB logische Schreibanforderungen brauchen Vorabbilanzierung. Gespeicherte Nutzbytes sagen wenig über Wiederholungen und Fehlerpfade. Zeitüberschreitungen und Replayfehler sperren die Annahme.

B1 blieb im Zeitpunkt des Reviews maßgeblich. B2 wurde als engere, prospektive lokale Aussage erwogen. B3 hätte stärkere unabhängige Verwahrung verlangt. Erst eine separate Entscheidung konnte B2 auswählen. Ein späterer adaptiver Pfad muss Vorschlag, Vorhersage, Wirkung, Experience-Commit und Modellzustand kausal belegen. Das schützt vor einer Verwechslung von Fixtures mit Explorationsdaten. Die Technikfreigaben, der einmalige Abschluss, die offene Entwicklungsfrage und eine Pilotentscheidung sind getrennt.

---

[Zurück: R08-A](ECA-01-EXP-01-MDP01-F05-R04-R08-A-Proportionate-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md) · [Weiter: Owner](ECA-01-EXP-01-MDP01-B2-Owner-Profile-Acceptance-and-Implementation-Boundary-v0.1.0.md)

[Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
