# EXP-01 · MDP01 · F05-R04-R02 · Beaufsichtigtes Betriebsprofil

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

**Profilentwurf B genehmigt. Operative Bindung offen.** Die Entscheidung umfasste einen beaufsichtigten Entwicklungsentwurf für höchstens eine feste synthetische Sitzung. Sie ersetzte die technisch zu weitgehende Zusicherung des alten Vertrags nur im prospektiven Profil.

## Was zusammen nachzuweisen wäre

Frische technische Nachweise belegen den Zustand von Sitzung, Offline-Trennung, Strom, Deckel, Idle-Regeln, manuellen Schlafpfaden und Maskierung. Ein wirksamer Block muss vor Verbrauch bestehen und über das erforderliche Schutzfenster nachweisbar bleiben. Die lokale Aufsicht hält den Deckel offen, verhindert manuelles Schlafen und Reconnect, überwacht die Versorgung und hält einen getrennten externen Stoppweg bereit. Die Schutzpflicht reicht bis zum äußersten beobachteten Abschluss. Fehlende Bestätigung, FD-Verlust oder Abweichung führen zu STOP und endgültigem HOLD.

| Restrisiko | Nicht technisch ausgeschlossene Wirkung |
|---|---|
| R1 | Deckel-Fallback trotz Schlafblock |
| R2 | Nur stichprobenartig belegte Policy und privilegierte Umgehungen |
| R3 | Stromausfall, kritischer Akku oder Hardwarefehler |
| R4 | Zeitdiskrete Erkennung erst nach Rückkehr in den Userspace |
| R5 | Aufsichtsausfall, Hoststillstand oder unbeendbares Kernel-I/O |
| R6 | Kurzzeitiger oder außerhalb der Stichprobe liegender Reconnect |
| R7 | Ausfall der tatsächlich aufmerksamen menschlichen Aufsicht |

Die spätere ausdrückliche Annahme aller sieben Risiken ist fensterspezifisch. Der technische Vertrag verlangte deren getrennte Bindung samt eindeutiger Abschlussbestätigung. Die Richtwerte 30 Sekunden Vorstartfenster und 120/60/180 Sekunden nach BOOTTIME bleiben harte Schranken. Variante B der Suspend-Entscheidung, Variante B aus R07 und das spätere B2-Profil sind drei verschiedene Entscheidungen.

---

[Zurück: R01](ECA-01-EXP-01-MDP01-F05-R04-R01-Temporary-Suspend-Policy-Qualification-v0.1.0.md) · [Weiter: R03](ECA-01-EXP-01-MDP01-F05-R04-R03-Supervised-Admission-Contract-Implementation-and-Qualification-v0.1.0.md) · [Entscheidungsgrenze](ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.1.md)

[Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
