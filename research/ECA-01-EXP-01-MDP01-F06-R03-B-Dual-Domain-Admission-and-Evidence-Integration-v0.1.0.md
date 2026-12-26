# EXP-01-MDP01-F06-R03-B – Dual-Domain Admission and Evidence Integration

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · 26.12.2026 · Owner · ausschließlich Paket B gemäß F06-R02 §5

| Entscheidung | Status |
|---|---|
| Zulassungs- und Evidenzintegration im synthetischen Kandidaten | **IMPLEMENTED** |
| Gezielte synthetische Qualifikation | **PASS** im zweiten, freigegebenen Lauf |
| Tatsächliche Debian-Ressourcendurchsetzung | **NOT QUALIFIED** |
| Prozessgeburt und unabhängiger Rückfallstopp | **OPEN – PACKAGE C** |
| Operativer Start | **BLOCKED** |

EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. Der synthetische Operator bestätigt lokal nach B2. Die Entscheidung besitzt keine operative Gültigkeit. Ein qualifizierter Versuch enthält ausschließlich acht feste F01-Fixture-Paare und 16 serielle Drahtaustausche. Der Controller verwendet sein reines In-Process-Referenzmodell. Es gab weder externe Aktionen noch einen realen Learner-, System- oder Abschlussstart.

## 1. Ausgang und Quellen

Projekt-HEAD `8da85aec24f23af465e12bf9c15a178a7f558289`, Tree `1f54fda57abf62f0b801fa7d4100093f043ddffd`. Versionierter Index und Arbeitsstand sauber. Das [Ausgangsinventar · Original](reference_models/exp01_mdp01_f06_r03_b/AUSGANG.sha256.original.txt) enthält sämtliche 89 nicht ignorierten unversionierten Dateien mit SHA-256. Die Positivliste ist das Delta zu diesem Bestand. Die historischen Manifestpfade waren für diesen Auftrag schreibgeschützt im Sinne des Arbeitsauftrags. Ausschließlich neue Paket-B-Pfade wurden beschrieben.

Der private, saubere SBC-06-Prüfstand `SBC-06-Lesestand` ergab Commit `418fe2c064857e6dff796af8427300c5512d5b50` und Tree `1ac8a72911bb819d8667ac1a860c2068f5482f60`. Inventar `ce39982a3f750eb5cfa54c639cb120609d55b824c70b32ec95923b9e25969b7e` mit elf passenden Einträgen. F06-R01 bestätigt C als prospektiven Kandidaten. F06-R02 Abschnitt 5 legt die Paketgrenze fest. Alle 25 Bindungen aus R03-A §1 stimmen. Originalmanifest und Delta von A wurden lesend geprüft. Der Nachtrag dokumentiert 20/20 und die seinerzeit rückgängig gemachte Überschreibung des alten Manifests. Die damalige Überschreibung bleibt Teil der Herkunftsgeschichte. A- und andere historische Tests wurden nicht ausgeführt.

Zwölf historische lokale MDP01-Manifeste mit 230 Zeilen gegen die lokalen Quellbytes geprüft. Die 42 Referenzen aus B01 §7 und die 34 Pfade aus B2-F01-R01 sowie die sieben binären Paketdigests wurden erneut abgeglichen. Der erste rein lokale Zuordnungsversuch ersetzte relative SBC02-Pfade durch gleichnamige Arbeitsdateien und ergab fünf bzw. vier Abweichungen. Die Prüfung der tatsächlich referenzierten Pfade mittels Nur-Lese-Hash ergab volle Übereinstimmung. **Der Herkunftsvorbehalt für fünf SBC-02-Bezüge bleibt bestehen.** Eine Bytebestätigung belegt die gegenwärtige Lesefassung. Die ursprüngliche externe Archivierung und private Übergabekette bleiben offen. F01 passt auch lokal. F05, F02–04-Manifeste und F03/storage.py behalten ihre historischen Zuordnungen.

| Bindung | SHA-256 |
|---|---|
| `research/ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md` | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` |
| `research/ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md` | `990df07542b63fa49b8513cf357da8825873eb16a5bcfce162e8cd4c24593793` |
| `research/ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md` | `4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7` |
| `research/ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md` | `3544dabedbc76bd4aacaca27a7d4e9c0ec22ce71b5d490e6208ad875aec10f29` |
| `research/ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md` | `925e487a2124196049e6c8e24942d7a876684778acdf97f0ace88f0b3f1cd1cc` |
| `research/reference_models/exp01_mdp01_b2_f01/SHA256SUMS` | `94db179a425e0bd369af3e2e10580b88058778e5a6f7d0ab53996c17688c4f4b` |
| `research/reference_models/exp01_mdp01_b2_f01_r01/SHA256SUMS` | `fe9a408feea9dfe0e28e155a28f36fc30d5ace36b1573fa7f4d2f9c4b800c4a7` |
| `research/reference_models/exp01_mdp01_f01/SHA256SUMS` | `154fa47d3273ea00dba4dbdd008c8aec58e570f4de0543343c205321140f6b41` |
| `research/reference_models/exp01_mdp01_f02/SHA256SUMS` | `7b6a304491f41955f49c68621ee8a35b225c5afa0aae91df00dc043e109f63c9` |
| `research/reference_models/exp01_mdp01_f03/SHA256SUMS` | `be33d91e7f2e1862bab057dad9783f3b99d30d2a54631c8dd56dcf28d382ce8b` |
| `research/reference_models/exp01_mdp01_f04/SHA256SUMS` | `717fff7eacaee2e4339af7198146a0760933e9367843a1880b0f33433e042659` |
| `research/reference_models/exp01_mdp01_f05_r02/SHA256SUMS` | `10a118d92087dd41e51afd0968deb79a6ed1285c7dd469f3a95a8e58e6bbaf6e` |
| `research/reference_models/exp01_mdp01_f05_r04_r03/SHA256SUMS` | `0d6cab7b89385b051767a3e02f3ab3e8cf07a8412efbea2fcabfbe3047244efc` |
| `research/reference_models/exp01_mdp01_f05_r04_r05/SHA256SUMS` | `4be2e46ac6b9b48b7c99ce614fde0b7c41335dc268e34133bc765e3c21e2a555` |
| `research/reference_models/exp01_mdp01_f05_r04_r06/SHA256SUMS` | `a36888ccb209f5af125e513094adb3d582b389a262f608739108f509571f1595` |
| `research/reference_models/exp01_mdp01_f05_r04_r08_a/SHA256SUMS` | `d371f6587a344ef37dac08c4c9fb3a7acef76ae95fdf540169c2c55b6cb7a236` |
| `research/reference_models/exp01_mdp01_f05_r04_r08_b01/SHA256SUMS` | `6cfd5e252267c064b8e17eb1f3383d0cbb353a91cbb5faf028035641e1167fcd` |
| `research/reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS` | `56557767e489510f9c2fe454c37dd893b3f4af496e7c9b6a84481ab54444a8a5` |
| `research/reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.delta` | `5658b24f3d665eec3ff354e1683ac8dac2fd4813a7563f9790de645f769e0a66` |

## 2. Integrationsentscheidungen

**Zulassung und Ressourcen.** Ein privater synthetischer Testbereich dient als einmalige Zulassungsinstanz. Exklusiver Attempt-Beleg, privater Owner-Beleg, HOLD und Entscheidung werden mit dem B2-Anhangsmechanismus geschrieben. Der Schlüssel bindet Session, Quelle, Challenge, Boot, Invocation, Profil, beide Äste, Inodes, Generationen, t0 und den Digest der vollständigen A-Phasen und Buchungen. Die Sitzungskennung dient der Identität. Der Manifestdigest wird aus dem Sitzungsmanifest separat abgeleitet. F01 bindet das Journal über Session und Genesis sowie die Intents über den Binding-Digest und den vorherigen Checkpoint. Nur ein Originalwriter darf das Journal ändern.

A liefert die feste Verteilung mit 6/5 Tasks, 128/256 MiB Gruppen-RAM, 128/256 MiB Host-VA, 128 MiB F02-VA, 25/75 % Bandbreite und Swap null. Innerhalb A gelten 5+1 Tasks, 96+32 MiB und 15+10 %. Gesamtgrenzen sind 11 Tasks, 384 MiB, 2048 MiB VA, ein Kernäquivalent und 128 MiB Schreibrahmen einschließlich 6 MiB gesperrt und 4096 B Abschlussreserve in A. F04 reserviert Bestand und Starts. Die Ereignisfolge prüft die freigegebene A-Spur vorab und die jeweiligen Phasen seriell. SQLite- und Sidecarbelastungen sind vorab modellierte Reservierungen. Die tatsächlichen Kernelbytes sind offen. 32 äußere Versuche, Dispatches, Commits, Updates und 64 Starts begründen keine zusätzlichen integrierten Versuche. Der Kandidat endet bei 8/16. Die historische F02-Probenobergrenze 20 bleibt ungenutzt. 2048 B je Frame und 7170 B je Transport gelten weiter.

**Zeit und Stopp.** Eine synthetische BOOTTIME-Achse verknüpft A, F01, F04, R02, R06 und B2. Der Ursprung liegt vor der ersten reservierten Geburt. Arbeit endet spätestens nach 120 s. Ab dem frühesten Abschlussanlass gelten höchstens 60 s und insgesamt höchstens 180 s. Der serielle Ereignisplan ordnet Verbrauch, Startslot, Dispatch, Commit, Sync, Update und Checkpoint. Ein wirksamer Stopp wird dauerhaft als HOLD gespeichert. Schutz- und Beweissicherung bleiben möglich. Der Kandidat setzt einen vertrauenswürdigen seriellen Treiber voraus.

**Erfahrung.** Die F01-Frames mit F02-Bootstrap enthalten öffentliche Beobachtung, Aktionsvorschlag und gebundene bestätigte Erfahrung. Der ursprüngliche Controller bindet die Absicht vor dem Outcome. SQLite-Commit, Originalreceipt, Sync und CommitGate liegen vor der Updatefreigabe. Unmittelbar am Kanal folgen Typ-, Sequenz-, Update-, Byte-, Receipt- und Präfixprüfung. Die strikte B2-JSON-Prüfung arbeitet auch auf den als BLOB gelesenen tatsächlichen SQLite-Payloads und den nativen Detached Receipts. Der bestehende F01-Replay rekonstruiert verankerte vollständige Präfixe und das Abschlussmodell. Der Replay löst keine weitere Updatefreigabe aus. Ein Teilausfall beendet den Writer. Der separate historische B2-Zählbeleg bleibt eine zusätzliche Bedingung.

**Abschluss.** Der Adapter übernimmt für die Datenprobe den Verbrauch vor Schreibbeginn und verwendet die inneren R08-A- und B2-R01-Bindungen. Der erwartete Wait stammt aus dem freigegebenen A-Exit der Entry-Rolle mitsamt Geburtsidentität, Reaper, Generation, EOF und Status. Die Fixture bindet den R06-Inventardigest über die Prüfkette an Kopf, Modell, Checkpoint, Prozessberichte, Ereignisse und Transport. Die Challenge umfasst den ursprünglichen Snapshot. Die Gegenprüfung liest Journal, Inventar, Belegslots und Dateiidentitäten erneut. Exklusive Entscheidung mit Sync, anschließende custody-Prüfung und eigener Verlustbeleg erhalten die Einmaligkeit. C1 betrifft nur eine unerkannte Änderung nach letzter Abschlussprüfung bis zur Entscheidung. Vor Updates bleiben sämtliche Journalprüfungen verbindlich.

## 3. Prüfprotokoll

Die Eingangssuche bestätigte den historischen A-Befund lesend. Bei den isolierten Importvorprüfungen scheiterten direkter B2-Import an fehlendem _ctypes und ein gesperrter Inhibitor-Ersatz an der historischen R06-Importbindung. Der Offline-Adapter kompiliert ausschließlich ausgewählte Definitionen aus lokalen historischen Quellen. Er importiert den Starttreiber nicht. Zwei introspektive Hilfsskripte enthielten undefinierte Aliasnamen. Eine Vorprüfung des Dokumentgenerators deckte eine fehlende STAGE_SHA-Bindung auf. Eine fehlerhafte sed-Bereichsangabe betraf das Lesen des Quelltexts. Diese Vorprüfungen führten keine historische Testmethode aus. Interpreter und Quellen blieben unverändert.

Vor beiden unten aufgeführten Läufen wurden CPython 3.12.16 mit SQLite 3.46.1, isolierte Standardbibliothek, Quelldigest, Manifestdateien, 28 benannte Methoden, u.a. die Snapshot- und Inventarfunktionen, ein privates Verzeichnis mit mindestens 64 MiB/1024 freien Inodes und die 55-s-Begrenzung geprüft. Eingebundenes F01-Manifest `154fa47d3273ea00dba4dbdd008c8aec58e570f4de0543343c205321140f6b41`. Befehle im README. Ausschließlich B, ohne Discovery, allgemeine Regression oder automatische Wiederholung.

1. **FAIL**, 18,797 s. 18 OK, neun ERROR und ein FAIL. Die neun Fehler meldeten `missing original evidence`. Bei test_changed_operator fehlte der erwartete Abschlussanker. Der erste Adapter kopierte den Namensraum des R08-Beobachters. Die temporäre Erfassung von B2 erreichte den ursprünglichen Snapshot daher nicht. Der Pfad sperrte die Annahme. Der Auftrag wurde an dieser Stelle auf HOLD geführt.
2. **PASS**, 22,833 s. Nach der Korrekturgenehmigung des Owners wurde der korrigierte Kandidat separat mit erneuter Vorprüfung qualifiziert. Der historische Modulrumpf und der Beobachter verwenden jetzt dieselbe globale Snapshot-Bindung. Eine zusätzliche Identitätsprüfung sichert die gemeinsame Bindung. 28/28 OK, null Fehler, null Fehlschläge. Die historischen Quellen und Paket-A-Tests blieben unangetastet.

### Testzuordnung

Alle Namen beziehen sich auf test_integration.Integration. Die Tabelle zählt Methoden. Unterfälle sind in den einzelnen Vektoren enthalten.

| Testmethode | Lauf 1 | Lauf 2 |
|---|---|---|
| test_admission_once | OK | OK |
| test_answer | ERROR | OK |
| test_b2_journal | ERROR | OK |
| test_byte_budget | OK | OK |
| test_chain | ERROR | OK |
| test_challenge_slot | ERROR | OK |
| test_changed_operator | FAIL | OK |
| test_checkpoint | OK | OK |
| test_custody | ERROR | OK |
| test_denied_reply | ERROR | OK |
| test_detached | OK | OK |
| test_disabled | OK | OK |
| test_domains | OK | OK |
| test_foreign_anchor | OK | OK |
| test_gate | OK | OK |
| test_gate_before_writer | OK | OK |
| test_latched | OK | OK |
| test_lost_origin | ERROR | OK |
| test_missing_sync | OK | OK |
| test_origin | OK | OK |
| test_prior_before_decision | ERROR | OK |
| test_publisher | OK | OK |
| test_raw | OK | OK |
| test_receipt | OK | OK |
| test_resources | ERROR | OK |
| test_session_manifest | OK | OK |
| test_stop | OK | OK |
| test_wait | OK | OK |

| Kriterium | Prüfmethoden ohne test_-Präfix |
|---|---|
| Durchgängiger positiver Pfad, gemeinsamer Ursprung, Phasen, acht Schritte, je ein Update pro Commit, Replay und synthetischer B2-Entscheid | chain, custody |
| Einmalverbrauch, frühere Sperre, erneute Entscheidung, fremder Ursprung und Bindungen | admission_once, latched, prior_before_decision, foreign_anchor, domains, origin, lost_origin |
| Reservierung, SQL-Kontingent, Überschreitung um ein Byte, Arbeits- und Schlussfrist | resources, byte_budget |
| Stop vor Verbrauch, Writer, Dispatch, Prepare, Commit, nach Commit, vor und bei Update sowie Checkpoint | stop, missing_sync |
| Fehlender Commit, fehlender Sync, falsch gebundenes Receipt, fehlende oder veränderte Detached-Datei, doppeltes Update | gate_before_writer, missing_sync, receipt, detached, gate |
| Sitzungs-UUID und Manifestdigest, Rohbytes, doppelte Schlüssel, Float, NaN, UTF-8, Kanonizität, Checkpoint und B2-Journal | session_manifest, raw, checkpoint, b2_journal |
| Fremder oder widersprüchlicher Wait, verlorenes Publisher-EOF, veränderte Slots und fehlerhafte Bestätigung | wait, publisher, answer, denied_reply, changed_operator, challenge_slot |
| Nachträglich verlorene Evidenz und irreversible Disposition, operative Sperre | custody, disabled |

## 4. Offene Nachweise und Grenzen

Die Einzelinstanz ist ein lokaler Entwicklungsversuch mit festem Datensatz, privatem temporärem Bereich und simulierten Prozessereignissen. Kein echter externer Beobachter, keine persistente globale Identitätsautorität, keine reale Lease- oder Bedienerauthentisierung, keine atomare Kontinuität nach der letzten Prüfung. Der Adapter ersetzt im Fixture Mount-IDs durch lokale Geräteidentität und liefert die autorisierte synthetische Uhr. R06-Dokumente enthalten synthetische Messwerte. Die operative historische Zulassung und der Aufruf von B2.qualify bleiben außerhalb der Datenprobe. Die Loader-Auswahl überspringt den Treiberstart. Der AST-Adapter hängt von den geprüften Quellfassungen ab.

Offen bleiben Debian-Erstplatzierung und Vererbung, Taskvollständigkeit und IPC-Isolation am Ziel, Kernel-Schreibmessung unterhalb SQLite, effektive Stopprechte, rechtzeitige Reaktion unter Last, realer äußerer Wait, EOF, Rückbau und Zugriffskontinuität. Die Tests belegen die referenzielle Verknüpfung synthetischer Daten. Sie erlauben keine Aussage über reale Durchsetzung, Betrieb, Exploration, Lernen im Zielbetrieb oder Pilotfreigabe. Paket C–E wurden nicht begonnen. Keine Änderung von Baselines, keine Bereitstellung, keine Freigabe und kein Git-Schreibvorgang.

[Referenzmodell und Reproduktion](reference_models/exp01_mdp01_f06_r03_b/README.md) · [Positivliste · Original](reference_models/exp01_mdp01_f06_r03_b/POSITIVE-LIST.txt.original.txt) · [Prüfsummen · Original](reference_models/exp01_mdp01_f06_r03_b/SHA256SUMS.original.txt)
