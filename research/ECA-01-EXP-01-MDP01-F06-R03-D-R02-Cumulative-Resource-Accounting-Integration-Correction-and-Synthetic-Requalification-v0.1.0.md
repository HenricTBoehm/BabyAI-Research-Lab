# EXP-01-MDP01-F06-R03-D-R02 – Cumulative Resource Accounting Integration Correction and Synthetic Requalification

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · Owner · einmalige additive Korrektur des D-Adapters

**Synthetische Requalifikation FAIL · STOP/HOLD.** Der reguläre Übergang A–B–C bis zur lokalen synthetischen B2-Annahme gelang. Alle 13 D-Methoden bestanden unter der unten ausgewiesenen zeitlichen Zuordnung der Störung. Die ergänzende Prüfung für die Entfernung einer Buchung brach an meiner zu engen Ausnahmetypprüfung ab. Der Adapter hatte den Versuch auf HOLD gesetzt. Die beiden folgenden Negativmethoden blieben offen. Die einmalige Genehmigung ist verbraucht.

| Entscheidung | Stand |
|---|---|
| Kumulative D-Integration des festen A–B–C-Pfads | IMPLEMENTED |
| Gezielte synthetische Integrationsqualifikation einschließlich der Ergänzungen | FAIL/HOLD |
| Tatsächliche begrenzte Prozessgeburt, Kernel-Ressourcenschutz, unabhängiger Rückfallstopp und externer Zielabschluss | jeweils NOT QUALIFIED |
| Debian-Zielqualifikation | BLOCKED – PACKAGE E |
| Operativer Start | BLOCKED |

EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. E und SBC-07 blieben geschlossen. Kein Commit und keine Baselineänderung.

[Adapter · Text](reference_models/exp01_mdp01_f06_r03_d_r02/integration.py.txt) · [Prüftreiber · Text](reference_models/exp01_mdp01_f06_r03_d_r02/qualify.py.txt) · [Prüfverfahren](reference_models/exp01_mdp01_f06_r03_d_r02/README.md) · [Ausgangsinventar · Original](reference_models/exp01_mdp01_f06_r03_d_r02/AUSGANG.sha256.original.txt) · [Positivliste · Original](reference_models/exp01_mdp01_f06_r03_d_r02/POSITIVE-LIST.txt.original.txt) · [Prüfsummen · Original](reference_models/exp01_mdp01_f06_r03_d_r02/SHA256SUMS.original.txt)

## 1. Lesende Eingangsprüfung

Vor der ersten D-R02-Datei waren die 120 nicht ignorierten, unversionierten Bestandspfade vollständig über 106 Grundpfade und die beiden D-Listen zu je sieben Dateien erklärbar. Jeder Pfad ist im Ausgangsinventar mit SHA-256 gebunden. Versionierter Projektstand und Index waren sauber. Die ignorierten Laufdaten und Interpreter-Caches bleiben außerhalb des Git-Deltas. Die historische private Arbeitskopie wurde ausschließlich lesend geprüft.

Die Quellenverzeichnisse aus D §1 und D-R01 einschließlich aller Einzelbindungen und Provenienzvorbehalte sind Bestandteil dieses Befunds. Verifiziert wurden HEAD/Tree, SBC-06-Commit/Tree und elf Inventarzeilen, F06/R01 mit Profil C, R02 §5, alle 18 lokalen MDP01-Manifeste mit 268 Zeilen, die Eingangsinventare 82/89/98/106/113 und zugehörigen Positivlisten 14/9/7/7/7. Die 25 A- und 19 B-Bindungen, die 42 B01-Pfade, 34 B2-F01-R01-Pfade und sieben Sammelwerte stimmen. Die erste Hilfsabfrage wählte wegen des Musters *.md in der R01-Liste die README. Die eindeutige Auswahl des Berichts unter research/ und der direkte Digestvergleich bestätigten beide ursprünglichen Befunde vor der Implementierung.

Die fünf mittelbaren SBC-02-Bezüge einschließlich der früheren Fehlzuordnung und offenen Archivkette, die restaurierte Manifestüberschreibung in A, der ursprüngliche B-Fehllauf mit neun Fehlern und einem Fehlschlag, C-FAIL/HOLD samt fehlender Maske und unbestätigtem damaligem Modus sowie alle übrigen historischen Vorbehalte bestehen fort. Die erfolgreichen Einzelbefunde A 20/20, korrigiertes B 28/28 und C-R01 10/10 sind lesend gebunden. D endete nach 2,056 s vor Initialisierung von slots, D-R01 nach 2,091 s am Vergleich nach Rücksetzung. Beide bleiben FAIL/HOLD mit je zwei OK, einem ERROR in test_chain und zehn offenen Methoden. Die abweichende Methodenzählung in der ersten D-Vorprüfung bleibt dokumentiert. Keine Wiederholung dieser historischen Läufe.

| Quellbindung | SHA-256 |
|---|---|
| [ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md) | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` |
| [ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md) | `990df07542b63fa49b8513cf357da8825873eb16a5bcfce162e8cd4c24593793` |
| [ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md) | `4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7` |
| [ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md) | `3544dabedbc76bd4aacaca27a7d4e9c0ec22ce71b5d490e6208ad875aec10f29` |
| [ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md) | `925e487a2124196049e6c8e24942d7a876684778acdf97f0ace88f0b3f1cd1cc` |
| [ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md) | `3a15d78fcbe283fbe66b4babff998fdd770d3a8824574873d64d8357c9f3316b` |
| [ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md) | `50dd52cc1ea29c7eabea999c46229effbf4a829bfda72826d7d97bf6b4cf4ee9` |
| [ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md) | `cc5b2d80224a3e17092b1c5f10cb4df14071648a3632e2473a2b7018173ce795` |
| [ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) | `9bf6800fed05f2ecd39e5b04f7ae7b1a06f3b0563a63b0f2ad9255008f8f3474` |
| [ECA-01-EXP-01-MDP01-F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) | `7174f0155e2122c3349ce784460f4c34dff533ef6807faab460b67f34d6c6572` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.original.txt) | `56557767e489510f9c2fe454c37dd893b3f4af496e7c9b6a84481ab54444a8a5` |
| [SHA256SUMS.delta · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.delta.original.txt) | `5658b24f3d665eec3ff354e1683ac8dac2fd4813a7563f9790de645f769e0a66` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_b/SHA256SUMS.original.txt) | `3739dc3c4eeeeb577423ef79e5d5942c47a45871486038260f0a18daa3c21997` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_c/SHA256SUMS.original.txt) | `4638527945d8853a3bbdb4323e8a46b11e12a22bb9293a6a90494711b73840cf` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_d/SHA256SUMS.original.txt) | `6672ced96c48095e13d2fe932d18f0a9356cd88161d0343d36dbabafb35962d8` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_d_r01/SHA256SUMS.original.txt) | `d9201d09a558897f31ebd5b40ebaea04fffb81cde00ae2006e5e8eed387596af` |
| [test_delta.py · Text](reference_models/exp01_mdp01_f06_r03_d/test_delta.py.txt) | `9724022f4ce58eeb8a1938ac73ece1f39f753f2502965d399ea4ec567a200c7f` |
| [integration.py · Text](reference_models/exp01_mdp01_f06_r03_d/integration.py.txt) | `85ed60574e5d7a84c4d41145a2d228ba28d07ac6c627741b214671a06034b799` |
| [integration.py · Text](reference_models/exp01_mdp01_f06_r03_d_r01/integration.py.txt) | `c6b5ff0034e3a61f900aa21cfe67f9b779276387c2cba4e1cdb2b2673f539779` |
| [integration.py · Text](reference_models/exp01_mdp01_f06_r03_d_r02/integration.py.txt) | `ca7366e3867ac6e5aeebaa4e0e078a234b671c09ec24c081c5b9bbafed1f39c7` |
| [qualify.py · Text](reference_models/exp01_mdp01_f06_r03_d_r02/qualify.py.txt) | `b56e8e039f64992e9da6f238670d136bb6aecdc3f3a4f23705eb1ca6a3ea165e` |
| [AUSGANG.sha256 · Original](reference_models/exp01_mdp01_f06_r03_d_r02/AUSGANG.sha256.original.txt) | `a1336267843adfa3bf9f8d5c09911c38ec37a5d671af23c2e9a45bf7baf429fe` |

Projekt Commit und Tree `8da85aec24f23af465e12bf9c15a178a7f558289 1f54fda57abf62f0b801fa7d4100093f043ddffd`

SBC-06 Commit und Tree `418fe2c064857e6dff796af8427300c5512d5b50 1ac8a72911bb819d8667ac1a860c2068f5482f60`

SBC-06-Inventar `ce39982a3f750eb5cfa54c639cb120609d55b824c70b32ec95923b9e25969b7e`.

## 2. Buchungskette und eng begrenztes Delta

Vor der Implementierung wurden A contract.transitions, synthetic.trace und ledger, die A-Ressourcenprüfung, B continuity.Attempt.admit, advance, gate, Writer, Evidence, Channel und experience, C.Candidate sowie die Übergaben von D und R01 gelesen. B setzt sql_left genau einmal bei der Zulassung. Das Gatter ruft zuerst den Hook auf und prüft dann Belegung, Zeit, Phasen und Zulassungsbytes. Vor der Weitergabe zieht es die Gebühr ab und hängt erst danach Name, Seriennummer und BOOTTIME an events an. Ein beendeter Prozess oder das Entfernen des DELETE-Sidecars erstattet keine Anforderung.

**Tatsächlich beobachtet** wurden in test_reset die fünf abgeschlossenen prepare-Einträge und 65.798.144 Byte unmittelbar vor reserve-storage. Die Störung wurde erst nach den Beobachtungen eingespielt. Profil C gibt 67.108.864 Byte vor. 131.072 Byte DB plus 131.072 Byte Sidecar bilden eine Einheit. Fünf mal 262.144 ergeben **1.310.720 Byte**. Die Differenz des R01-Berichts ist somit für die identische B-Fixture direkt bestätigt. Die historische R01-Messlücke bleibt bestehen.

| Statischer Übergang | Belastung in Paaren | Fortgeschriebener Rest in Byte |
|---|---:|---:|
| consume, Zulassung, attempt, empty | 0 | 67.108.864 |
| prepare 1–5, je ein Paar vor Freigabe | 5 | 66.846.720 / 66.584.576 / 66.322.432 / 66.060.288 / 65.798.144 |
| writer | 0 | 65.798.144 |
| reserve-storage | 2 | 65.273.856 |
| erstes Writer-prepare nach der Vorschlagsantwort | 1 | 65.011.712 |
| erster Commit | 2 | 64.487.424 |
| Commit 2–4 | je 1 + 2 | 63.700.992 / 62.914.560 / 62.128.128 |
| Commit 5–8 | je 1 + 2 | 61.341.696 / 60.555.264 / 59.768.832 / 58.982.400 |
| finish, Audit, Veröffentlichung und Außenübergabe | 0 | 58.982.400 |

Es gelten 22 belastete Gatter mit 31 Einheiten und zusammen 8.126.464 Byte. Die Tabelle gibt die aus den Verträgen abgeleiteten Sollstände wieder. Zusätzlich wurde der Stand nach reserve-storage im Doppelbuchungsfall mit 65.273.856 Byte explizit geprüft. Der Regelfall vergleicht jeden abgeschlossenen Stand und den Endwert. Der gesonderte Ein-Byte-Fehler am Ende blieb offen.

D-R02 verwendet die unveränderte B-Instanz als einzige schreibende Budgetstelle. Der alte eigenständige allowance-Saldo entfällt. R02 bindet vor Eintritt die Schreibplätze an das genehmigte A-Ledger und projiziert aus den gebundenen Frames die zulässigen Ereignisidentitäten. Reihenfolge, Phasenseriennummer, Uhr, Werte und Typen werden gegen das vorhandene B-Präfix geprüft. Ein Anker merkt sich das letzte verifizierte Belastungsereignis. Vor einer belasteten Operation muss der nächste Platz passen. Nach dem B-Gatter muss die Geldgröße aus den tatsächlich abgeschlossenen Ereignissen exakt dem Rest entsprechen. Am Schluss gilt Vollständigkeit. Der Adapter schreibt den B-Saldo ausschließlich in den isolierten Störproben. Es gibt keine Erhöhung, Rückstellung oder Freigabe von verbrauchten Beträgen.

Der Versuchsschlüssel und der B2-Außenpfad belegten in D denselben Attributnamen binding. B decision.handoff bindet dort den Pfad für das externe Inventar. R02 hält den ursprünglichen, unverändert verglichenen Versuch einschließlich des gebundenen Budgetplans getrennt unter trial_binding. Das verhindert ein Überschreiben des Bezugs der Buchungskette bis zur letzten Annahme. Der übrige Serien-, Nachrichten-, Replay- und Übergabecode von D bleibt erhalten.

## 3. Statische Vorprüfung des vollständigen Plans

- G0–G4. Einmalverbrauch, Quelle, Profil, Versuch, BOOTTIME, Rollen, reservierte Blätter, unveränderte Genehmigung und Platzreste vor der F01-Sitzung. A bewertet die identische Acht-Schritt-Fixture und C prüft die Belege ab Geburt. Die fünf anfänglichen Phasen tragen den gleichen Ereignisnamen wie die spätere Writer-Vorbereitung. B belastet beide. Das ist die gebundene synthetische Gebührenregel. Aus ihr lässt sich keine Anzahl realer SQLite-Schreibvorgänge ableiten.
- G5–G6. 187 statisch gebundene Frames, Staging, 16 Austausche mit 16 tree-release-Übergängen und acht seriellen Schritten. Auf die ungerade Austauschfolge folgen Writer-prepare, Intent, Commit, Sync, Rohbyteprüfung, Receipt und zwei Autorisierungsprüfungen um die Updatefreigabe. Genau eine Aktualisierung je Commit. Der zweite Austausch führt zur Kontrollpunktpublikation und zum Replay vor dem nächsten Dispatch. Journal, Manifest, Sitzungskennung, Kopf, Modell, Drahtbelege und Checkpoint bleiben je Präfix gebunden. Keine zusätzliche Fortschreibung am zweiten tree-release.
- G7–G10. finish verlangt die vollständige Buchungsfolge. Leere W-Domäne vor Audit, Audit-Freigabe vor Publikation, publish-release, Rückkehr über cleanup, äußeren Wait und R08-A. Inventar vor der Übergabe, bei äußerer Übernahme sowie im B2-Vertrag vor und nach der Antwort. Schlussmarke bei 2 800 000 000 ns und äußerer Abschluss bei 2 870 000 000 ns in der festen A-Spur mit t0 bei 1 000 000 000 ns. Gemeinsame Fristen 120/60/180 s und D−5 unverändert. C1 gilt allein für das akzeptierte letzte Kontinuitätsfenster.
- A-, W- und Rückfalllimits bleiben 6/128/25, 5/256/75 und 1/32/10 in Tasks, MiB und Prozent. Der Vorabrahmen umfasst 127.926.272 von 134.217.728 Byte Schreibvolumen. **6.291.456 Byte Fehlerreserve** bleiben gesperrt. Die Schlussbuchung final umfasst separat 4.096 Byte im Admin-Budget von 1.048.576 Byte. Die genehmigte Acht-Schritt-Spur enthält 36.864 Byte Admin-Anforderungen einschließlich final. A prüft die Schlussdeckung vor dem letzten Slot und deckelt jede einzelne Anforderung. Die SQL-Prüfung verschiebt keinen Betrag zwischen diesen Konten.

## 4. Vorbedingungen und Ablauf

CPython 3.12.16 -ISB, SQLite 3.46.1, isolierte Standardbibliothek, F01-Quellen, B-Offlineadapter, R08-A/B2-Namensraum, die gebundenen 13 D-Methoden und sechs zusätzliche Methoden vorab bestätigt. Privates tmpfs, mindestens 64 MiB und 1024 Inodes, effektive umask 0077, Eigentümer, Fixture und logs jeweils 0700, reguläre Probe 0600 mit einer Verknüpfung, B2-Append und R06-Rücklesung erfolgreich. Prozesslokale Hülle mit 115 s Außenlimit, 3 s Nachfrist, 108 s CPU, 384 MiB VA, 8192 KiB je Datei, 128 Deskriptoren und gesperrtem Core-Dump. Vorprüfung ohne Ausführung einer Testmethode.

Die SHA-256-gebundene D-Suite lief im privaten Importkontext mit dem R02-Adapter. Der lokale Probe-Untertyp trennt die Injektion bei A-prepare vor Sitzungsaufbau vom Writer-prepare nach genau einem Vorschlag. Das frühere unpräzise Namensmatching hätte bereits den ersten Vorbereitungsframe getroffen. Beide Fälle liefen mit sämtlichen Gattern. Der historische Testtext, alle 13 Erwartungen und die A–C-Implementierungen blieben unverändert.

**Ein Lauf, seriell, Fail-fast.** 19 ausgewählt, 17 begonnen, 16 OK, ein Assertion-Fehlschlag, zwei offen. unittest meldet 17,184 s. Prozess-Exit 1. Kein Timeout. Erfasste Negativsperren sind erwartete technische Ergebnisse. Der positive Pfad bestätigte acht Checkpointpräfixe, acht verifizierte Schritte und 16 Austausche einschließlich äußerem Wait und lokaler synthetischer B2-Prüfung. Das erste Präfix belegt genau einen Schritt. Der feste B2-Vertrag bleibt an alle acht Paare gebunden.

| Methode | Kriterium | Ergebnis |
|---|---|---|
| test_binding | Versuch, Generation, Quelle, Profil und Fristursprung | OK |
| test_birth_boundary | Spawnzweig, Platzierung und Anfangsabbild | OK |
| test_chain | serielle Übergabe, Slotbindung, Commit bis Replay, Wait, EOF, äußerer Beleg und B2-Nachprüfung | OK |
| test_closed_target | operative Sperre | OK |
| test_closure | Wait-/EOF-/Reaping-Lücke, Resttask und fehlender Zeuge | OK |
| test_commit_boundary | Widerruf, Receipt, Rohbytes, Sync und Manifest | OK |
| test_confirmation | geändertes Inventar nach Antwort | OK |
| test_deadline | Arbeitsfrist beim Sendegatter | OK |
| test_duplicate | erneuter Updateantrag | OK |
| test_independent_stop | volle W und Koordinatorausfall, Eskalation und Kanal | OK |
| test_once | Verbrauch und Wiederverwendung gesperrt | OK |
| test_prefix | fehlender Checkpoint verbietet nächsten Dispatch | OK |
| test_reservation | zusätzliche Last, fehlende Reservierung, SQL, Slotwechsel und Startsaldo | OK |
| test_early | Budgetnullung in erster A-Vorbereitung vor Sitzung | OK |
| test_reset | Reset nach fünf prepare vor reserve-storage | OK |
| test_double_debit | doppelte Reserve mit passendem zusätzlichem Abzug | OK |
| test_erased | gelöschte Reserve mit rechnerischer Gegenbuchung | FAIL im Test nach protokolliertem HOLD |
| test_credit | Gutschrift der ersten Writer-Vorbereitung vor Commit | offen |
| test_cumulative | Saldoabweichung um ein Byte bei acht Updates vor finish | offen |

## 5. Abbruch und Beweissicherung

test_erased entfernte vor dem ersten Dispatch in der lokalen Störfixture die Zeile reserve-storage und addierte 524.288 Byte. Die Präfixbindung wies die Kombination mit HOLD und der Diagnose „lost storage prefix“ zurück. D.rejected prüfte die Sperrdatei, die fehlende Entscheidung, die Updatesperre und die Ablehnung des erneuten Eintritts. Anschließend scheiterte meine zu enge Assertion in qualify.py:43. Sie erwartet ValueError. Die Überprüfung des verlorenen Präfixes verwendet B.require aus R02 bindings mit Hold als RuntimeError. A/C exact verwendet dagegen eine ebenfalls Hold genannte ValueError-Unterklasse. Der beabsichtigte Sperreffekt allein erfüllt die gesamte Methode nicht.

Nach der Ergebniszeile versuchte der Prüftreiber in qualify.py:116 sys.exit aufzurufen. Ich hatte sys in diesem Modul nicht importiert. Der eigenständige NameError trat nach dem Fail-fast-Stopp auf. Der Exitstatus stammt daher vom unbehandelten Ausnahmeweg. Die vorangehende unittest-Fehlermeldung bleibt separat belegt. Keine Folgekorrektur, keine zweite Ausführung, kein Fortsetzen ab Methode 18.

Die Fehlerfixture blieb vor der Bereinigung außerhalb von Git in privatem tmpfs erhalten. Fünf Verzeichnisse 0700, sechs reguläre Dateien 0600, eigener Benutzer. attempt und hold je 103 Byte, inhaltsgleich und mit je einem Link. Kein decision-Beleg. Privates Protokoll und Metadateninventar jeweils 0600 unter 0700. Größen, Linkzahlen, Eigentümer, Modi und Digests wurden vor Cleanup festgehalten und nochmals lesend abgeglichen. Die privaten Daten sind flüchtig. Es gibt keine Zusage dauerhafter Verwahrung.

Privater Trace SHA-256 `b8e1411f4d8928950b3bb02b6694b3fa6b3c9e7a05f126e8d38f2777d55d6803`. Metadateninventar `b4becc29773e730d870ace4b7198be909f9b0940425119b737878a14fb20f10a`. B-Quellensiegel vor dem neuen Abschlussmanifest `697a1b2c92d183f97bb200b3a0cadcfb97ae27697266483c83a3cbe245cdffb8`. Das B-Siegel bezieht die Adapterquellen und die damaligen Modellmanifeste ein.

## 6. Qualifikationsgrenzen

Alle Herkunfts-, Archivierungs- und Evidenzvorbehalte aus A bis D-R01 gelten weiter. Die historischen FAIL/HOLD-Stände bleiben eigenständig. Das Eintrittsregister G0–G10 aus D §5 bleibt vollständig offen. Es fehlen insbesondere wirksame Begrenzung ab Geburt über alle realen Zweige, unabhängiger Stopp unter Last, physischer Journal- und Reservebeleg, gruppenweiter rechtzeitiger Exit und unabhängige letzte Schließung. Die Zeitwerte und die erfolgreiche synthetische Kette belegen ausschließlich die Offline-Fixture. Die gesamte D-R02-Qualifikation bleibt gesperrt. Keine Bereitstellung, Aktivierung, Exploration, Pilotfreigabe, Abschlussausführung oder Netzverbindung. Ende des einmaligen Auftrags.
