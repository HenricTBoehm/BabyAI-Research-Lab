# EXP-01-MDP01-F06-R03-C – Dual-Domain Birth-Time Admission and Independent Stop Integration

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · 26.12.2026 · Auftrag Owner · F06-R02 §5 C

**HOLD.** Synthetischer Übergabevertrag PARTIAL. Gezielte synthetische Qualifikation FAIL. Tatsächliche begrenzte Prozessgeburt, tatsächlicher unabhängiger Rückfallstopp und äußerer Zielsystemabschluss jeweils NOT QUALIFIED. Synthetische Integrationsqualifikation OPEN – PACKAGE D. Debian-Zielqualifikation BLOCKED – PACKAGE E. Operativer Start BLOCKED. EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. Keine Baselineänderung, Exploration oder Pilotfreigabe.

## Ausgang und Bindungen

Projekt-HEAD und Tree laut B §1, Index und versionierter Arbeitsstand sauber. [AUSGANG.sha256 · Original](reference_models/exp01_mdp01_f06_r03_c/AUSGANG.sha256.original.txt) in reference_models/exp01_mdp01_f06_r03_c bindet alle 98 unversionierten, nicht ignorierten Dateien einschließlich aller 89 B-Eingänge und der neun B-Pfade. Ignorierte Laufdaten gehören nicht zum Git-Inventar. Privater sauberer SBC-06-Prüfstand SBC-06-Lesestand, Inventar ce39982a3f750eb5cfa54c639cb120609d55b824c70b32ec95923b9e25969b7e, 11/11. Commit und Tree sowie Plan entsprechen dem Auftrag.

Historische Entwicklungsbindung · 8da85aec24f23af465e12bf9c15a178a7f558289 1f54fda57abf62f0b801fa7d4100093f043ddffd

SBC-06-Lesestand 418fe2c064857e6dff796af8427300c5512d5b50 1ac8a72911bb819d8667ac1a860c2068f5482f60

- ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c
- ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md 990df07542b63fa49b8513cf357da8825873eb16a5bcfce162e8cd4c24593793
- ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md 4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7
- ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md 3544dabedbc76bd4aacaca27a7d4e9c0ec22ce71b5d490e6208ad875aec10f29
- ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md 925e487a2124196049e6c8e24942d7a876684778acdf97f0ace88f0b3f1cd1cc
- ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md 3a15d78fcbe283fbe66b4babff998fdd770d3a8824574873d64d8357c9f3316b

Die Tabellen A §1 (25) und B §1 (19) gelten mit ihren vollständigen Einzelbindungen. F06-R01 bestätigt die prospektive Entscheidung C. Beide P1-Berichte, P2-R01/R02 und SCP01-R01 sind über A gebunden. A-Original und Delta samt Nachtrag sowie B-Manifest, Positivliste und Ausgangsbestand stimmen. Lesender Abgleich aller lokalen MDP01-Manifeste vor C einschließlich F02/linux.py, F04/supervisor.py, R02/supervision.py, R06/launcher.py, R08-A/observer.py und B2-F01-R01/contract.py. B01 §7 42/42, B2-R01 34/34 Pfade und 7/7 Sammelwerte. Erste C-Vorprüfung verwendete irrtümlich nur Manifestzeilen, ergab R02-Abweichung und fehlendes R03-Manifest. Nach Pfad sortierte binäre Dateihashes einschließlich Manifest bestätigen alle sieben. Sämtliche historischen Vorbehalte und Fehlläufe aus A, Nachtrag, B sowie deren Quellen gelten fort. Insbesondere fünf SBC-02-Bezüge mit offener Archiv- und Übergabekette, frühere Fehlzuordnung lokaler Ersatzpfade, restauriertes A-Manifest nach Überschreibung, historische Import-, Werkzeug- und Snapshotprobleme. A 13/13, 15/15 und Nachtrag 20/20. B zuerst 18 OK, neun ERROR und ein FAIL bei geändertem Operator, nach genehmigter Korrektur 28/28. Ausschließlich lesende Bestätigung. C1 betrifft nur die letzte Evidenzlücke nach Validierung vor Annahme. C2 und alle B2-Sperren gelten weiter.

## Laufprotokoll

Ein C-Lauf, CPython 3.12.16 -ISB, SQLite 3.46.1, Importprüfung, zehn Methoden, privates tmpfs, mindestens 64 MiB und 1024 Inodes, timeout 55 s, Fail-fast. 1,826 s, Exit 1. Sechs OK, ein ERROR, drei offen. Keine Wiederholung. Der erste Lauf erbte umask 0002. Ich hatte die in B dokumentierte umask 077 bei der Vorprüfung und beim Aufruf ausgelassen. B2 append erzeugt synthetic.json mit xb, daher unter dieser Maske regulär 0664. R06 snapshot_file Zeile 250 verlangt unter anderem exakt 0600. Hold „unsafe evidence file“ bei B decision.py:109 vor B2-Replay und Außenübergabe. Der Modus ist aus dem Erzeugungspfad abgeleitet, das temporäre Verzeichnis wurde beim Verlassen der Fixture aufgelöst. Die Ursache bleibt ohne neuen Lauf unbestätigt. README ergänzt die Voraussetzung für einen separat genehmigten Lauf. Keine Formatlockerung. Kein positiver Abschlussbeleg.

## Akzeptanzmatrix

| Methode | Vektoren und erwartete Wirkung | Ergebnis |
|---|---|---|
| birth | G0–G10 Sollspur, Profil C, volle W und sechs A einschließlich Rückfall, vollständige Geburt/Wait-Kette | OK |
| blocked | operative Aktivierung verweigert | OK |
| capacity | W sechster Task, Speicher +1, CPU +1, fremde Generation, neuer Ursprung sperren | OK |
| earliest | frühester Anlass, kein Cleanup-Neustart, Arbeitsschranke | OK |
| fallback | Koordinator, Beobachter, Writer-I/O, volle W, FD-Verlust/Widerspruch, Owner, Widerruf, Arbeits- und Schlussfrist, Normalende. Separater Stopp bei D−5, Leerheit bei D. Fehlende Zustellung, falscher Akteur, Scope, Kanal, Ziel, Helfer, späte oder fehlende Eskalation und verspätete Leerheit sperren | OK |
| gate | Migration, fehlende Platzierung, ungeprüftes Abbild, anhebbare Grenze, späte Reservierung, Parentverlust, FD, Ausweichbild, Ziel, Bool statt Seriennummer, fehlende und zusätzliche Geburt, Stopphalterverlust | OK |
| handoff | G0–G8 bis B-Nachweiserstellung, G9/G10 mit B2-Annahme und Wiederholungssperre | ERROR vor äußerem Hook |
| interrupted | Verbrauch, Prepare, Dispatch, Commit vor Sendung, Update, erneute Zulassung nach Stopp | offen |
| member | Anfangsabbild zu groß, falscher Parent, fehlende Vorbindung oder Vererbung, fremdes Blatt, harte VA | offen |
| wait | pidfd, Status, Wait, Reaping, EOF, letzter Wait, Selbstbestätigung, gesicherter Beleg, falsche Leeridentität, Resttask, Außenbestätigung | offen |

## Bilanz und Plattformblockerregister

Profil C aus A. A 6 Tasks, 128 MiB, 25 %, davon Steuerung 5/96/15 und Rückfall 1/32/10. W 5/256/75. Gesamt 11/384/100, Periode 100000 µs, Swap, Zswap und Burst null. VA A 128, W-Host 256, F02 128 MiB je Prozess, zusammen höchstens 2048 MiB. Writer und vier W-Rollen, höchstens ein A-Messhelfer im freien Slot. Audit und Publisher seriell. Schreibgrenze 128 MiB einschließlich 6 MiB Sperrreserve. Alle weiteren Konten gemäß A.C und B, einschließlich 32 Schritte, 64 Starts, ein offener Austausch, hier acht feste Paare und 16 Starts. CLOCK_BOOTTIME t0 aus A/B. 120 s Arbeit, D=min(frühester Anlass+60 s,t0+180 s), bei Resten Eskalation bis D−5 s. Das Fehlermodell bestätigt höchstens einen synthetischen Stopp mit HOLD. Seine Zustell- und Leerzeitangaben ersetzen keinen Wait. Es gibt keine laufende autonome Überwachung. Die fest gebundene Sollspur ist eine synthetische Annahme, die Rollenrechte sind symbolisch. Die Fehlervektoren für den Rückfall laufen separat vom regulären B2-Pfad.

| Übergabe | Erwartete Quelle | Modell und fehlende reale Voraussetzung | Ausfall |
|---|---|---|---|
| G0 B01 LinuxV2 | bereits zuständiger Host-Reaper, Boot-ID, Manager, Vorfahren | Anchor und Außenbindung vor t0 modelliert. Echte Herkunft, Executor, atomare Erstplatzierung und Anfangsabbild offen | BLOCKED |
| G1 | unabhängige A-Halter und W-Gruppenobjekt | Zwei Halter, reserviertes Blatt und rekursiver Stop ohne Geburt. Gehaltene Rechte, FD-Konsistenz und Reaktion bei Last, blockiertem Writer oder Aufsichtsverlust offen | HOLD, Außenübernahme erforderlich |
| G2 | Beobachter, PTY, Bash und R06 entry | Bildkette, Parent, Enden gebunden. Echte exec-Identität und Kopienschluss offen | HOLD |
| G3 | R06 run und R02 Verbrauch | B-Verbrauch, Stop-Empfang, Zeit und Sperre. Atomare Widerrufsordnung und echte Uhr offen | HOLD |
| G4 R02 capture | run, pidfd und Capture | F04-Elternfolge und beide Ausgaben. Reales Subreaping und EOF offen | HOLD |
| G5 F04 _phase | direkter Writer-Fork und wait4 | Vorreservierung, W-Objekt, PhaseIO. VA vor Clone und Ausschluss jedes Ersatzstarts offen | BLOCKED |
| G6 F02 Sandbox.run | Writer, Staging, Namespace-Init | A-Rollenfolge, Filter und Pipes. Tatsächliche Helferüberschneidung, Filterabbau, Mapping, Limits und FD-Isolation offen | HOLD |
| G7 | F04 und gehaltenes W | Exit, EOF, Wait und leere Generation. Rekursive Zähler und Eintrittssperre real offen | HOLD |
| G8 | F04 Audit und Publisher | serielle Slots und Reaping. Reale Primärlesung und Exitbelege offen | HOLD |
| G9 | run, Entry, close, R08-A und B2 | Status, Result-FD, Inventar und Antwort über B. Synthetischer Handoff gescheitert, reale Wait-Kette offen | HOLD |
| G10 | unabhängiger äußerer Reaper | Übernahme, letzter Wait, Leerheit, Zähler, Rückbau, Rücklesung, FD-Schluss und Sicherung als Daten. Externe Instanz und dauerhafte Verwahrung offen | BLOCKED |

Keine Linux-Wirkung, Debian-Qualifikation oder Forschungsaussage aus den technischen Proben. Keine Änderung der historischen Modelle. Ende bei Paket C.
