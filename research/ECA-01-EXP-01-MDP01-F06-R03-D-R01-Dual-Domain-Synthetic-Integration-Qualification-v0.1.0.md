# EXP-01-MDP01-F06-R03-D-R01 – Dual-Domain Synthetic Integration Qualification

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

Korrekturstand v0.1.0 · Owner · einmalige additive Korrektur des D-Adapters

**PARTIAL · FAIL/HOLD**. Die Frühbindung funktioniert bis einschließlich writer. Der positive Pfad scheitert am anschließenden reserve-storage. Die B2-Annahme bleibt offen. Der geprüfte Korrekturstand ist eingefroren.

[Ursprungsbericht](ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) · [Korrektur · Text](reference_models/exp01_mdp01_f06_r03_d_r01/integration.py.txt) · [Einmalverfahren](reference_models/exp01_mdp01_f06_r03_d_r01/README.md) · [Eingangsinventar · Original](reference_models/exp01_mdp01_f06_r03_d_r01/AUSGANG.sha256.original.txt)

## Stand und Umfang

Die vollständigen Bindungen der Abschnitte 1–2 und sämtliche Herkunfts-, Archivierungs-, Qualifikations- und Evidenzvorbehalte des D-Erstberichts gelten fort. HEAD, Index, Tree, SBC-06 und Inventar, Profil C mit F06-R01/R02, 17 MDP01-Manifeste mit 262 Zeilen, die drei A/B/C-Listen, Nachträge, R01-Befunde, 42 B01-Pfade, 34 B2-R01-Pfade und sieben Sammelwerte erneut lesend geprüft. Alle 113 nicht ignorierten unversionierten Eingangspfade sind mit Hash gebunden. Die historische Komponentenbilanz 20 + 28 + 10 bleibt eine Lesebestätigung. Der erste D-Lauf bleibt FAIL/HOLD mit zwei OK, einem ERROR bei test_chain und zehn offenen Methoden in 2,056 s. Seine fehlerhafte anfängliche Methodenzählung und alle früheren Fehlbefunde bleiben erhalten.

R01.Session übernimmt D.Session. Sie liest das Soll der Schreibplätze vor dem ersten Frame aus dem bestehenden A-Ledger und initialisiert den Vergleichssaldo aus Profil C. Vor der erneuten Momentaufnahme von D prüft sie auf Abweichung. Keine Änderung der Pakete A–C, des D-Erststands, der Ressourcenbilanz, der Zeitbasis, von C1 oder einer Prüfbedingung. Die geladene Delta-Suite stimmt bytegenau mit dem D-Original überein.

## Einmaliger Befund

CPython 3.12.16 -ISB, SQLite 3.46.1, isolierte Standardbibliothek, verifizierte F01-Quellen, Offline-Adapter, R08-A/B2-Bindung und 13 namentlich geprüfte D-Methoden. Effektiv 0077, privates tmpfs, eigener UID, Probe 0700/0700/0600, Linkzahl der Datei eins, erfolgreicher R06-Snapshot. Die Vorprüfung lud die Definitionen ohne Testausführung. Unveränderte D-Grenzen mit 115 s Außenlimit, 3 s Nachfrist und 108 s CPU. Genau ein Lauf mit Fail-fast und Exit 1. **3 von 13 begonnen, 2 OK, 1 ERROR, 10 offen. Laufzeit 2,091 s.** Keine allgemeine Regression oder Wiederholung.

| Methode | Kriterium | Ergebnis |
|---|---|---|
| test_binding | Versuch, Generation, Uhr, Identität, Profil, Quelle und Ursprung | OK |
| test_birth_boundary | Ersatzstart, fehlende Platzierung und ungeprüftes Anfangsabbild | OK |
| test_chain | reguläre Integration bis Modellpräfix, Replay, äußerem Abschluss und B2 | ERROR vor Erstellung der F01-Sitzung |
| test_closed_target | Aktivierungssperre | offen |
| test_closure | Wait, EOF, Reaping, Resttask und Zeuge | offen |
| test_commit_boundary | Stopp, Receipt, Rohbytes, Sync und Manifest | offen |
| test_confirmation | Inventar nach Antwort | offen |
| test_deadline | Arbeitsfrist beim Sendegatter | offen |
| test_duplicate | erneute Updateanforderung | offen |
| test_independent_stop | volle W, Rückfall und D−5 | offen |
| test_once | Zweitverbrauch | offen |
| test_prefix | Checkpointverlust nach Update eins | offen |
| test_reservation | Reservierungs- und Budgetstörungen | offen |

## Abbruchanalyse

Der Ursprungsfehler war der Zugriff auf slots vor dessen Initialisierung. Im R01-Lauf wurde dieser Zugriff erfolgreich passiert. Die neue Vorprüfung in R01 integration.py:20 akzeptierte den bis dahin übereinstimmenden Saldo. Im anschließenden Aufruf des ursprünglichen D-Hooks setzte integration.py:44 das Vergleichskonto erneut auf das volle SQLite-Budget. In Zeile 48 meldete der strikte Vergleich von sql_left und allowance dann Hold mit „different value“. B continuity.py:248 löste das Gatter aus.

Die lesende Ablaufanalyse erklärt die Differenz. A transitions liefert vor writer fünf prepare-Phasen. B advance ruft gate für jede dieser Phasen auf. B belastet je prepare 131072 Byte DB plus 131072 Byte Sidecar. Aus 67108864 Byte folgen am Eintritt in reserve-storage rechnerisch 65798144 Byte. Der Reset verwirft so 1310720 Byte bereits fortgeschriebener Vergleichslast. Die Zahlen sind aus den gebundenen Quellen berechnet. Der Traceback enthält keinen direkten Speicherabzug der Variablen. Der Lauf belegt keine tatsächliche Datenbankbelegung und keine positive Übergabe. Das Vergleichskonto müsste über die Phasengrenze hinweg erhalten bleiben. Die bestehende Belastung in B ist Teil des Eingangsvertrags. Eine Korrektur von A, B oder C ergibt sich daraus nicht.

## Belege und Sperren

Vor Cleanup privat gesichert wurden Traceback und Metadaten einschließlich Eigentümer, Typ, Linkzahl, Größe und SHA-256. Fixture und logs jeweils 0700, attempt und hold je 103 Byte, Owner-Beleg 2671 Byte. Alle drei regulär 0600, eigener UID und ein Link. Kein Entscheidungsbeleg. Das private Protokoll und Metadateninventar liegen außerhalb des Repositories auf flüchtigem tmpfs mit Verzeichnis 0700 und Dateien 0600.

Die gesamte Plattformmatrix G0–G10 aus D §5 gilt fort. Reale begrenzte Prozessgeburt, Kernel-Ressourcenschutz, unabhängiger Rückfallstopp und letzter externer Abschluss jeweils NOT QUALIFIED. Debian-Zielqualifikation BLOCKED – PACKAGE E. Operativer Start BLOCKED. EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. E und SBC-07 wurden nicht begonnen.

## SHA-256-Bindungen

- research/ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md · 9bf6800fed05f2ecd39e5b04f7ae7b1a06f3b0563a63b0f2ad9255008f8f3474
- research/reference_models/exp01_mdp01_f06_r03_d/SHA256SUMS · 6672ced96c48095e13d2fe932d18f0a9356cd88161d0343d36dbabafb35962d8
- research/reference_models/exp01_mdp01_f06_r03_d/test_delta.py · 9724022f4ce58eeb8a1938ac73ece1f39f753f2502965d399ea4ec567a200c7f
- research/reference_models/exp01_mdp01_f06_r03_d/integration.py · 85ed60574e5d7a84c4d41145a2d228ba28d07ac6c627741b214671a06034b799
- research/reference_models/exp01_mdp01_f06_r03_d_r01/integration.py · c6b5ff0034e3a61f900aa21cfe67f9b779276387c2cba4e1cdb2b2673f539779
- research/reference_models/exp01_mdp01_f06_r03_d_r01/qualify.py · 755b34d7e87cbd5ce1c5d2ce1b6c8bc870680b4ab30bc18b41df04594aa6d31f
- research/reference_models/exp01_mdp01_f06_r03_d_r01/AUSGANG.sha256 · 2c316f484c88655cbe4b16c7af3ab09a7b6473d9ad0d02e5676df9389cd8bc07
- Privates Protokoll · 776455a7c6f3c3f046a080caed10b4f7d50ebaa6b08e910fcfa0182028e74fd8
- Beobachtungsinventar · 1f0af6e70fbe22a52a4e4618680eab7be2be9a182e7eff8a8ee1f6bb4b055ac3
- B-Quellensiegel im Lauf · 318304d7a515ee18745f756a81458e6acaff5045579a526095edd58159b3d010
