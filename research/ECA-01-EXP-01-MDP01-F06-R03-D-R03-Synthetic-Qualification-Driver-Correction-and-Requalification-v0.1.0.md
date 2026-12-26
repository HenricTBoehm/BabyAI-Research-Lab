# EXP-01-MDP01-F06-R03-D-R03 – Synthetic Qualification Driver Correction and Requalification

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · Owner · gesonderte Freigabe zur Korrektur der beiden Prüftreiberfehler und zu genau einem vollständigen Lauf

**Gezielte synthetische D-R03-Qualifikation PASS.** Ein serieller Lauf mit 19/19 OK in 18,542 s, Exit 0. Das Ergebnis gilt für den eingefrorenen D-R02-Adapter unter dem ergänzten Prüftreiber. Die Sperre gegen gelöschte Buchungen trat mit dem geforderten Grund ein. Beide in R02 offenen Zusatzmethoden bestanden. Keine Wiederholung.

[Prüftreiber · Text](reference_models/exp01_mdp01_f06_r03_d_r03/qualify.py.txt) · [Kandidatenbindung · Text](reference_models/exp01_mdp01_f06_r03_d_r03/integration.py.txt) · [Verfahren](reference_models/exp01_mdp01_f06_r03_d_r03/README.md) · [Eingangsbestand · Original](reference_models/exp01_mdp01_f06_r03_d_r03/AUSGANG.sha256.original.txt) · [Positivliste · Original](reference_models/exp01_mdp01_f06_r03_d_r03/POSITIVE-LIST.txt.original.txt) · [Manifest · Original](reference_models/exp01_mdp01_f06_r03_d_r03/SHA256SUMS.original.txt) · [D-R02-Bericht](ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md)

## 1. Korrekturgrenze

D-R03 ist ein eigener, additiver Prüfstand. Der relative Import stellt dieselbe Session-Klasse aus D-R02 bereit. Vor dem Lauf wurde ihre Objektidentität geprüft. Die 13 ursprünglichen D-Methoden sind über den unveränderten SHA-256-Pin geladen. Die Zuordnung der zwei prepare-Zeitpunkte, die sechs Störvektoren, Ressourcenprüfungen, Replay- und Annahmekriterien entsprechen R02.

1. Nur für test_erased verlangt der Prüftreiber den konkreten über B eingebundenen R02-bindings.Hold und die Meldung „lost storage prefix“. Die Prüfung mit identischem Typ schließt fremde RuntimeError-Instanzen aus. Die betroffenen übrigen Vergleichsfälle verlangen konkret den Hold-Typ aus dem B01-Vertrag. Die bereits bestehenden Prüfungen auf dauerhaften HOLD, fehlende Entscheidung, Updategrenze, gesperrten Wiedereintritt und Präfixzahl gelten fort.
2. Der Treiber importiert sys in seinem eigenen Namensraum. Nach der unittest-Zusammenfassung übergibt er das Ergebnis regulär an sys.exit. Der erfolgreiche Exit 0 bestätigt den Abschluss dieses Pfads. Der Fehler-Exit wurde im genehmigten Lauf nicht künstlich ausgelöst.

## 2. Stände, Provenienz und Vorprüfung

Die vollständigen Quellen- und Verfahrensbindungen aus D, D-R01 und D-R02 einschließlich ihrer Einzelreferenzen und Plattformmatrix gelten weiter. Projekt- und SBC-06-Stand einschließlich Tree, Inventar 11/11 und privater sauberer Arbeitskopie, F06/R01/R02, 19 bestehende MDP01-Manifeste mit 274 Zeilen, die drei A/B/C-Listen, D/R01/R02-Listen und Ausgangsinventare wurden lesend geprüft. Die 25 A- und 19 B-Bindungen, 42 B01-Pfade, 34 B2-R01-Pfade und sieben Sammelwerte stimmen. Das neue Inventar enthält alle 127 nicht ignorierten, unversionierten Eingangspfade. Der versionierte Ausgangsbestand und Index waren sauber. Die drei Code- und Inventarpfade der Korrektur waren vor dem Lauf vorhanden. Die Abschlussdokumente kamen danach hinzu.

Alle historischen Vorbehalte einschließlich der fünf mittelbaren SBC-02-Bezüge, der zurückgenommenen Manifestüberschreibung in A, der früheren Fehlversuche, der Bedienabweichung bei C, der offenen Archivkette und des eng begrenzten C1-Fensters gelten fort. Lesend bestätigte Komponentenbefunde A 20/20, B nach Korrektur 28/28, C-R01 10/10. Keine Ausführung der 58 Methoden. D und D-R01 bleiben mit je zwei OK und einem ERROR in test_chain auf FAIL/HOLD. D-R02 bleibt mit 16 OK, einem FAIL in test_erased, zwei offenen Methoden und dem anschließenden NameError auf FAIL/HOLD. Die positiven Teilbefunde werden ihrem jeweiligen Stand zugerechnet.

| Datei | SHA-256 |
|---|---|
| [ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md) | `994ebf90ec8373b3756ae42c454624feb64daf220fd35c399e9333f7dc836575` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.original.txt) | `56557767e489510f9c2fe454c37dd893b3f4af496e7c9b6a84481ab54444a8a5` |
| [SHA256SUMS.delta · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.delta.original.txt) | `5658b24f3d665eec3ff354e1683ac8dac2fd4813a7563f9790de645f769e0a66` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_b/SHA256SUMS.original.txt) | `3739dc3c4eeeeb577423ef79e5d5942c47a45871486038260f0a18daa3c21997` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_c/SHA256SUMS.original.txt) | `4638527945d8853a3bbdb4323e8a46b11e12a22bb9293a6a90494711b73840cf` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_d/SHA256SUMS.original.txt) | `6672ced96c48095e13d2fe932d18f0a9356cd88161d0343d36dbabafb35962d8` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_d_r01/SHA256SUMS.original.txt) | `d9201d09a558897f31ebd5b40ebaea04fffb81cde00ae2006e5e8eed387596af` |
| [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_d_r02/SHA256SUMS.original.txt) | `70d1b7fd724cc0ec54bc361469e2fa6bb6c9203939f37d2724d1d32deb74bd29` |
| [test_delta.py · Text](reference_models/exp01_mdp01_f06_r03_d/test_delta.py.txt) | `9724022f4ce58eeb8a1938ac73ece1f39f753f2502965d399ea4ec567a200c7f` |
| [integration.py · Text](reference_models/exp01_mdp01_f06_r03_d_r02/integration.py.txt) | `ca7366e3867ac6e5aeebaa4e0e078a234b671c09ec24c081c5b9bbafed1f39c7` |
| [qualify.py · Text](reference_models/exp01_mdp01_f06_r03_d_r02/qualify.py.txt) | `b56e8e039f64992e9da6f238670d136bb6aecdc3f3a4f23705eb1ca6a3ea165e` |
| [AUSGANG.sha256 · Original](reference_models/exp01_mdp01_f06_r03_d_r03/AUSGANG.sha256.original.txt) | `0d7ea35d5eb9cc9e21f9ca73f5dc7fa96e97dfa9837e1e073bf5d0d4476c49c7` |
| [qualify.py · Text](reference_models/exp01_mdp01_f06_r03_d_r03/qualify.py.txt) | `b49f80dfbaf88ac12f91570250a4c3c996afca9930f3cb50d64ee8ebe8d9757b` |
| [integration.py · Text](reference_models/exp01_mdp01_f06_r03_d_r03/integration.py.txt) | `903642cba2afee0e357f7e9412191e76546e508616ddb08b093edea9be5d4fa0` |

Gemeinsame Quellenbindung B zur Prüfzeit vor Erstellung des neuen R03-Abschlussmanifests, Laufprotokoll und Laufzeitwerte siehe unten. B erfasst neue Modellmanifeste über sources(). Ein späterer freigegebener Versuch müsste sämtliche Quellen und Einmalwerte neu binden.

## 3. Einziger Prüfversuch

CPython 3.12.16 -ISB, SQLite 3.46.1, isolierte Standardbibliothek und CPython-Assertions aktiv. F01-Bindung, lokaler B-Adapter und gemeinsamer R08-A/B2-Kontext geprüft. Effektive umask 0077, privates tmpfs, eigene UID, Verzeichnisse 0700 und Probe 0600 mit genau einem Link. Originaler B2-Anhang und R06-Rücklesung erfolgreich. Mindestens 64 MiB und 1024 freie Inodes. Treibergrenzen 115 s mit 3 s Nachfrist, 108 s CPU, 384 MiB VA, 8192 KiB je Datei, 128 Deskriptoren und Core-Limit null. Die gesonderte Vorprüfung ermittelte 19 eindeutige Methoden ohne Aufruf. Der einzige Lauf prüfte die Voraussetzungen erneut im selben Prozess und führte die gesamte Auswahl mit failfast=True aus.

**Ergebnis** – 13/13 D und 6/6 Ressourcenmethoden, null Fehler, Fehlschläge, Auslassungen oder Wiederholungen. Die erwarteten HOLDs gehören zu den bestandenen Störfällen. Im positiven synthetischen Pfad wurden acht serielle Präfixe mit je einem autorisierten Update pro Commit, 16 Austauschen, vollständigem Replay, Checkpointbindung, äußerem Abschluss und lokalem B2-Nachentscheid geprüft.

| Methode | Kriterium | Befund |
|---|---|---|
| test_binding | Versuch, Quelle, Profil, Generation und Zeitanker | OK |
| test_birth_boundary | Gesperrter Startzweig, Platzierung und Anfangsabbild | OK |
| test_chain | A–B–C, serieller Commit, Replay, Checkpointbytes, Abschluss und B2-Review | OK |
| test_closed_target | Aktivierung gesperrt | OK |
| test_closure | Wait, Reaping, EOF, Resttask, äußerer Zeuge | OK |
| test_commit_boundary | Stop, Receipt, Rohbytes, Sync und Manifest | OK |
| test_confirmation | zusätzlicher Pfad nach Antwort | OK |
| test_deadline | Ablauf beim Sendegatter | OK |
| test_duplicate | Updatewiederholung gesperrt | OK |
| test_independent_stop | Volle W, Koordinatorverlust und Eskalation | OK |
| test_once | Verbrauch und verbotener Wiedereintritt | OK |
| test_prefix | fehlender Checkpoint sperrt Folgeversuch | OK |
| test_reservation | Schreiblast, Reservierung, SQL und Startsaldo | OK |
| test_early | Budgetnullung beim ersten Vorbereitungsframe | OK |
| test_reset | Rücksetzung nach fünf Belastungen | OK |
| test_double_debit | doppelter Abzug mit doppeltem Ereignis | OK |
| test_erased | Entfernung und Gegenbuchung, spezifischer StorageHold | OK |
| test_credit | unzulässige Freigabe vor Commit | OK |
| test_cumulative | ein Byte Abweichung vor finish nach acht Updates | OK |

## 4. Buchungsbefund und Reichweite

Der gesetzte Anfangsrahmen beträgt 67.108.864 Byte. Fünf gebuchte prepare-Einheiten zu 262.144 Byte verursachen die Differenz von 1.310.720 Byte. Der protokollierte Saldo vor reserve-storage war **65.798.144 Byte**. Nach dessen doppelter Belastung bestätigte die Zusatzprobe 65.273.856 Byte. Vor dem ersten Writer-Commit standen 65.011.712 Byte bereit. Die acht Paare mit je einer Vorbereitungs- und zwei Commit-Einheiten ergeben einschließlich der frühen Phasen 31 Einheiten oder 8.126.464 Byte insgesamt. Vor finish maß die letzte Probe **58.982.400 Byte**, bevor sie die Abweichung um ein Byte einspielte. Das Abschlussgatter sperrte die manipulierte Fixture. Kein zusätzlicher positiver Durchlauf.

B bleibt der einzige fortschreibende Vertrag. Die Grenze von 128 MiB, die 6 MiB gesperrte Fehlerreserve, die 4096 Byte Schlussdeckung und die übrigen Grenzen von Profil C gelten unverändert. Keine Erstattung, zusätzliche Zulassung oder Erweiterung von C1. Das private Protokoll liegt mit 0600 im privaten Verzeichnis 0700 auf flüchtigem tmpfs außerhalb des Repositorys. Der Bericht enthält den Hash und die fachlichen Ergebnisse.

SHA-256 des privaten Laufprotokolls `75f43dfbbbb0cbf247ccdae85dbe2207141ecc705d00414e0f70e8d2473f3c0b`. F01 und B zur Laufzeit `154fa47d3273ea00dba4dbdd008c8aec58e570f4de0543343c205321140f6b41`, `fe128121da81561f39610e21669cfb3784bef96e5c6da9e02bbc093ff162e47c`. Alle 39 protokollierten Fixture-Verzeichnisse waren nach dem Abschluss entfernt.

## 5. Entscheidung

Die Integration der gebundenen synthetischen A–B–C-Kette ist IMPLEMENTED. D-R03 ist für die gezielte synthetische Prüfung PASS. Sämtliche G0–G10-Plattformblocker aus D §5 bleiben offen. Echte begrenzte Prozessgeburt, Kernel-Ressourcendurchsetzung, tatsächlicher unabhängiger Rückfallstopp und äußerer Zielsystemabschluss jeweils NOT QUALIFIED. Der erfolgreiche synthetische Nachweis belegt keine Zielwirkung. Für die Debian-Zielqualifikation fehlen die unabhängigen Belege gemäß F06-R02 §4, der Zielvertrag und die gesonderte Owner-Freigabe. Debian-Zielqualifikation BLOCKED – PACKAGE E. Operativer Start BLOCKED.

EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. Paket E und SBC-07 blieben geschlossen. Kein Lernprozess, kein Abschlusslauf, keine Bereitstellung, kein Netzwerk, kein Commit und keine Pilotfreigabe.
