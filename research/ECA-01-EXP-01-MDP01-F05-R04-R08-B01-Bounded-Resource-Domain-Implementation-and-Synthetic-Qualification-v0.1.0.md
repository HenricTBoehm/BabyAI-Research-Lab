# EXP-01 · MDP01 · F05-R04-R08-B01 · Begrenzte Ressourcendomäne

25.12.2026 · SBC-05 · Redaktionelle Lesefassung

**PASS für den synthetischen Vertrag, 44/44. Linux-Durchsetzung NOT QUALIFIED.** Das Paket bildet eine geschlossene simulierte Domäne ab. Jede operative Anwendung sperrt. Der Bericht bestätigt die vorgängige lesende R01-Gegenprüfung und trennt Ressourcen, Schreibbilanz, Rückfall und aktuelle Betriebsbindung.

## Der harte Unterschied zwischen acht und neun

Sechs Grundrollen sind Beobachtung mit Cleanup, Stopp, Einstieg, technische Steuerung, Aufsicht und Writer mit Session-Controller. Maximal zwei Helfer passen daneben. Der serielle Entwurf wechselt die Hilfsrollen erst nach nachgewiesenem Ende. Sitzungsbezogene Hilfen, Logger, Threads, Loader, Teilstarts, übernommene Reste und zusätzliche Aufsicht zählen vom ersten Moment an. Bestehende Dienste sind nur im Umfang ihrer allgemeinen Funktion ausgenommen.

| Phase der modellierten Domäne | Gleichzeitige Tasks | VA-Schranke in MiB |
|---|---:|---:|
| Versiegelt und leer, Beobachter, Stopp, Shell | 0 → 1 → 2 → 3 | 0 → 256 → 512 → 768 |
| Vorprüfung, Aufsicht, Writer | 4 → 5 → 6 | 1024 → 1280 → 1536 |
| Staging, Loader, vollständiges Ende | 7 → 8 → 6 | 1792 → 2048 → 1536 |
| Launcher, Bootstrap, serieller Austausch, Reaping | 7 → 8 → 8 → 7 → 6 | 1664 → 1792 → 1792 → 1664 → 1536 |
| Writer-Ende, Audit, Veröffentlichung jeweils getrennt | 5 → 6 → 5 → 6 → 5 | 1280 → 1536 → 1280 → 1536 → 1280 |
| Cleanup, technischer Wait, Abschlussprüfer, äußeres Wait | 4 → 3 → 4 → 3 | 1024 → 768 → 1024 → 768 |
| Entscheidung, Stoppende, bestätigte Leerheit | 2 → 1 → 0 | 512 → 256 → 0 |

Die 16 symbolischen Austausche repräsentieren acht feste Schritte. Im Fehlerfall muss der vorhandene Satz ohne weiteren Task aufräumen. 6 + 3 Staging-Rollen ergeben neun. 6 + 4 Launcher-Identitäten ergeben zehn, falls alle gleichzeitig leben. Beide Varianten sind **BLOCKED – RESOURCE PROFILE**. Vier historische Stichprobenplätze bei insgesamt 42 Identitäten belegen die tatsächliche Spitze nicht.

## Was der Adapter auswertet

Der unveränderliche Ganzzahlvertrag bindet acht Tasks, 402.653.184 Byte Gruppenlast, null Swap, CPU-Quote und Periode je 100.000 µs, 256 MiB Host-VA und 128 MiB Sandbox-VA. Die 2 GiB VA folgen nur aus wirksamer Geburtsgrenze und vererbten weichen und harten Einzelgrenzen. Threads kosten Tasks und teilen VA. Cache, Pipes und Scratch sind in der Gruppe zu erfassen. Der Vertrag trennt Readback und Wirkungsbeleg. Die Modellrechnung setzt eine private vollständige Kette mit zwei Vorfahren voraus.

Identität, Frische, Controllerangebot, administrative Zuordnung, Weitergabe, Konfiguration, Rücklesung, Geburtsbindung, Sperre gegen Änderungen, Phasenfolge und zurückgehaltene leere Domäne werden separat überprüft. Einige Proben sind benannte Simulationen. Das geschlossene Rollenmodell weist selbst ungeplante Threads unterhalb der Obergrenze ab. Ein isolierter Rollenaufruf beweist keine vollständige Phase. Ein eigener frischer Sollkontext und der Abgleich der ganzen Folge sind erforderlich.

## Entwicklungsbefund

Die Vorprüfung war erfolgreich. Der einzige gezielte Controllerlauf endete mit 44 OK, ohne Skip. Die ersten 30 Methoden behandeln die Pflichtfälle, 31 den vollständigen Positivpfad mit gesperrtem Start, 32–44 prüfen weitere Grenzverletzungen. Bei der anschließenden Inventarprüfung waren die falsche Paketanzahl des früheren B2-Verzeichnisses, der zusätzliche externe Bericht im Listenvergleich und ein Escape-Hinweis in der Ad-hoc-Auswertung zu korrigieren. Das eigene neue Manifest erschien zusätzlich im späteren Gesamtvergleich. Die korrigierte historische Teilmenge und der vollständige Abgleich stimmten. Es gab keinen zweiten Suite-Lauf.

## Prospektive Zielprüfung

Eine separate Owner-Entscheidung müsste Zuständigkeit, exklusive Zielbindung vor der ersten Geburt und Rücknahme festlegen. Jede Vorfahrenebene, die vererbten Grenzen einschließlich frühester Mappings, die Abrechnung von Cache und temporären Seiten sowie die tatsächliche Ablehnung eines neunten Tasks brauchen eigene Nachweise. Auch eine vorübergehende Speicherüberschreitung muss wirksam ausgeschlossen sein. Negativfälle zu Teilstart, Migration, Überlast, unabhängiger Eskalation und Rückhaltung bis zum bestätigten Ende bleiben offen. Konfiguration und Durchsetzung sind getrennte Entscheidungen. Der aktuelle Stand bietet keine Bereitstellung und keine Freigabe.

---

[Zurück: B2-F01-R01](ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md) · [Quellpaket](reference_models/exp01_mdp01_f05_r04_r08_b01/README.md)

[Checkpoint](ECA-01-EXP-01-SBC-05-B2-Acceptance-and-Resource-Enforcement-Development-Checkpoint-v0.1.0.md) · [Readiness](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)
