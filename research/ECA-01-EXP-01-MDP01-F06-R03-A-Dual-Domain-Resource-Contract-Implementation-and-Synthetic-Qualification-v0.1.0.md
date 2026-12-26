# EXP-01-MDP01-F06-R03-A – Dual-Domain Resource Contract Implementation and Synthetic Qualification

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · Paket A gemäß F06-R02 §5 · Variante C · ausschließlich offline

**Ergebnis: SYNTHETIC CONTRACT VERIFIED für die angegebenen Datenvektoren.** 15 von 15 gezielt benannten Testmethoden in der abschließenden Prüfung erfolgreich. Alle vier positiven Kombinationen aus Schrittformat und Helferbelegung wurden synthetisch angenommen. Die negativen Varianten endeten wie erwartet in HOLD bzw. bei direkter Vorfahrenprüfung in der Vertragsausnahme. Der gesamte Zielpfad bleibt BLOCKED.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.** Der Auftrag enthält genau die Entwicklung und synthetische Prüfung von A. B–E bleiben außerhalb der Genehmigung. Keine Entscheidung über Start, Pilot, Basisstand oder Erkundung.

## 1. Vorprüfung und Quellbindung

Vor dem Anlegen des Pakets wurden die privaten SBC-06-Objekte, die lokale Profilentscheidung, der genehmigte Plan und die historischen Quelllisten lesend abgeglichen. Der saubere Prüfbestand unter `SBC-06-Lesestand` hat HEAD `418fe2c064857e6dff796af8427300c5512d5b50`, Tree `1ac8a72911bb819d8667ac1a860c2068f5482f60`. Das vom Tree gebundene Inventar und seine elf Einträge stimmen. Keine erneute externe Beschaffung. Maßgeblich sind die privaten Entwicklungsbytes.

| Quelle | SHA-256 |
|---|---|
| research/ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` |
| research/ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md | `990df07542b63fa49b8513cf357da8825873eb16a5bcfce162e8cd4c24593793` |
| research/ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md | `4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7` |
| research/ECA-01-EXP-01-SBC-06-Source-Inventory-v0.1.0.sha256 | `ce39982a3f750eb5cfa54c639cb120609d55b824c70b32ec95923b9e25969b7e` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md | `541b8ce5c77953cd6d48cd91cab069adfe2f6eb946117908def8e3cbafcd9f65` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md | `c4007d78201fa10e619178c46199715dd248962cac0d3c569926411aaf362979` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Debian-Target-Qualification-v0.1.0.md | `b6fb2ae888bde7a1acfbd9afc1d3f3a183ec027b18d0101b27527d2c4790ee6d` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Minimal-Administrative-Target-Provisioning-Preparation-v0.1.0.md | `a4ee550e7353e05105d116e436e3933dda21a259bf224714ffbc080e371fab9d` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P2-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md | `63f34f8b3dad9586dece0d0c04642eef63fbba1429d91eeecde030d936e48cc0` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P2-R01-Birth-Time-Resource-Enforcement-and-Independent-Stop-Binding-v0.1.0.md | `83256f5652673e505982fac3a44b74ea6e25dc34291ce2100c3bfbf8a45099af` |
| research/ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P2-R02-Proportionate-Bootstrap-and-Failure-Closure-Boundary-Review-v0.1.0.md | `cb5bdc460690b841bf2edfd2a327358c44893bf8bcef9f944dd13189c683b0b6` |
| research/ECA-01-EXP-01-R08-B01-SCP01-Minimal-Systemd-Component-Probe-Plan-v0.1.0.md | `d9e3015bea080aba100b459a53d11ed941609ec6286ff56403e28a80a5ce7fbf` |
| research/ECA-01-EXP-01-R08-B01-SCP01-R01-Minimal-Start-Path-and-Target-Preflight-Preparation-v0.1.0.md | `4312784c10c5942c0d5a5771b8e840cd8fdababe703f4ca9408b4ecb6077cccf` |
| research/ECA-01-EXP-01-MDP01-F05-Final-Readiness-Review-and-Proportionate-Release-Profile-v0.1.0.md | `8667acfd33bea69ac84b4fb99fb655d27cd735030416c7e3fbb80bfa2c2fa65e` |
| research/ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md | `4f736d2475e12a1f6b97e6dddb45c0fa71e1597a539edc62f1eda1a5c07d4271` |
| research/reference_models/exp01_mdp01_f05_r04_r08_b01/SHA256SUMS | `6cfd5e252267c064b8e17eb1f3383d0cbb353a91cbb5faf028035641e1167fcd` |
| research/reference_models/exp01_mdp01_f05_r04_r08_b01/contract.py | `43d774ea8c689923d3dfa6b8676bb6a1c8dcaa1783764515513e75394ec5d8c9` |
| research/reference_models/exp01_mdp01_f05_r04_r08_b01/adapter.py | `4a812acc1ec43c9132e97d22019c928b644a77795d9bdb3ff6a484ba997fc6ac` |
| research/reference_models/exp01_mdp01_f01/persistence.py | `be2cb9acfa782f7513409dfb4783120f9c1c2093b86cbf10828426e002b842f5` |
| research/reference_models/exp01_mdp01_f02/linux.py | `b729bcc18ab529e1c743d25c5cd693e154bc60184383fb33d48f5f90454a127e` |
| research/reference_models/exp01_mdp01_f02/transport.py | `320739654640cef9787b06fefae827f4c1293656ddd3be735f35e148cb465eae` |
| research/reference_models/exp01_mdp01_f03/storage.py | `7e20af5452daa98b92b97b80b7afdec3f28c46232be7c94f4fb789b82b8eec2f` |
| research/reference_models/exp01_mdp01_f04/budget.py | `5ab2135783da1db6e0f9cdff8f023e86e3864adab0a707b9e49b19a413588f9b` |
| research/reference_models/exp01_mdp01_f04/run_debian.py | `eb337eede7e55c6208106ce5cac6f989148d082e8192a986e07a9da9254f7aac` |
| research/reference_models/exp01_mdp01_f04/supervisor.py | `ad6418ffc772f0bc4ee89d35e06ac23a371d3c3ce265ff6dea6220dd8856a68f` |

Die drei Dokumentbindungen stimmen mit der Freigabekette überein. Alle zwölf lokalen MDP01-Manifeste mit 230 Dateizeilen sowie sieben binäre Sammelwerte stimmen. Die lokalen Referenzen von B01 §7 und B2-F01-R01 sind lesbar und passend. Der Vorbehalt der fünf über SBC-02 mittelbaren Bezüge aus F06-R01 bleibt bestehen. P2-R01/R02 bleiben rekonstruierte Quellen, B01 privat und SBC-05-Lesestand getrennt. R08-B bleibt unvollständig. Der historische B01-Vertrag behält acht Tasks und seine eigene Kennung.

## 2. Positivliste und Schnittstelle

Ausschließlich die Pfade in [POSITIVE-LIST.txt · Original](reference_models/exp01_mdp01_f06_r03_a/POSITIVE-LIST.txt.original.txt) gehören zu R03-A. [SHA256SUMS · Original](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.original.txt) bindet alle anderen Einträge einschließlich dieses Berichts und der Liste. Das Manifest selbst ist der letzte Listeneintrag. Vollständige Pfade gelten ab Projektwurzel.

| Datei | Umfang |
|---|---|
| [contract.py · Text](reference_models/exp01_mdp01_f06_r03_a/contract.py.txt) | Unveränderliche C-Werte, Inventar, Rollenfolgen, Summen und Belegtypen. B01 liefert Rollenpräfixe, F02-Rollen, Tasktyp und Sperrregel. C besitzt eine eigenständige Profilkennung. |
| [adapter.py · Text](reference_models/exp01_mdp01_f06_r03_a/adapter.py.txt) | Reine Prüfung über `assess(expected, evidence, now_ns)`. Ausschließlich B01-Status SYNTHETIC oder HOLD. Keine Linux-Schreib-, Start- oder Zulassungsschnittstelle. |
| [synthetic.py · Text](reference_models/exp01_mdp01_f06_r03_a/synthetic.py.txt) | Deterministische Hierarchie, logische Buchungen, unabhängige Elternzuordnung der Muster und vollständige synthetische Zeitleiste. |
| [test_profile.py · Text](reference_models/exp01_mdp01_f06_r03_a/test_profile.py.txt) | Positiv- und Mutationsvektoren nur für A. Historische B01-Testmodule bleiben außerhalb des Aufrufs. |

C-Profil-SHA-256 über die sortierte kompakte JSON-Darstellung von `asdict(C)` ist `31275955773d7be934c9e4e95dc7e5e7113d47ed2209ae89bfc7b2618a76e534`. Der Profilwert bindet die Felder und Dateiklassen. Die separaten Quellhashes binden zusätzlich Übergangsregeln und Prüfcode. B01-`Binding` erzwingt die alte Kennung. Deshalb verknüpft C ein eigenes erwartetes Objekt mit Versuch, Boot, Invocation, Challenge, Quellpin, Mount, t0, sechs Objekten, Schrittformat, Helfervariante und vorgegebenen Operationsgrenzen. Der Aufrufer liefert diesen Sollwert unabhängig von der Evidenz. Der Vergleich prüft Struktur und Identität, keine Signatur, Authentizität der Messung oder dauerhafte Einmaligkeit.

## 3. Ressourcenbilanz

CPU in µs je 100.000 µs, Burst 0. VA weich und hart vererbt ab Geburt. Die Eltern enthalten ihre Kinder.

| Knoten | Taskplätze | RAM MiB | VA je Prozess MiB | VA konservativ MiB | CPU |
|---|---:|---:|---:|---:|---:|
| A Steuerung | 5 | 96 | 128 | 640 | 15.000 |
| A Rückfall | 1 | 32 | 128 | 128 | 10.000 |
| A gesamt | 6 | 128 | 128 | 768 | 25.000 |
| W | 5 | 256 | 256 Host, 128 F02 | 1.280 | 75.000 |
| Sitzung | 11 | 384 | rollenbezogen | 2.048 | 100.000 |

Sechs A-Prozesse und fünf konservativ als Host berechnete W-Prozesse ergeben 2.048 MiB VA. Im F02-Maximalvektor mit A-Helfer sind es 6 × 128 + 256 + 4 × 128 = 1.536 MiB. Bei vier Staginghelfern erreicht W rechnerisch 1.280 MiB. CPU-Zeit je Host 120 s, je F02-Identität 8 s. CPU-Zähler je Geburt monoton. Core, Swap, zswap, OOM-Ereignisse und A-Scratch null. W enthält Stage bis 48 MiB und tmpfs bis 16 MiB, Einzeldatei 64 KiB. Rechnerisch verbleiben 192 MiB für sonstige Ladungen. Mindestens 64 MiB und 1.024 freie Inodes vorab. Das separate tmpfs-Inodelimit ist ein Pflichtwert des Vektors. Die Fixture nutzt 256 als Beispieldatum.

**Topologie.** Geschlossene synthetische Kette Wurzel → Sitzung → A und W, unter A Steuerung und Rückfall. Die beiden Vorfahren modellieren exakt die erforderliche freie Hülle als konservativen Eingabefall. Unbekannte Kettenlänge und abweichende Vorfahren sind außerhalb dieser Positivliste. Controller, Eltern-Inode, eindeutige Inodes und Generationen, Exklusivität, keine gemeinsame OOM-Gruppe, keine Drosselung und durchgehend identische Rücklesung sind Pflicht. A-Ladung entspricht der Summe seiner Blätter. Ein überzogenes Kind bleibt auch bei freiem Geschwister gesperrt.

**Rollen.** Der Beobachter und der separate Stopp haben einen allgemeinen äußeren Reaper. Entry, run und F04 bilden die serielle Elternkette. Der Controller ist zugleich einziger Writer in W. Die Datenfolge bildet zwei alternative Spitzen nacheinander ab. Der Stage-Zweig enthält vier Plätze für ldd, Shell, Subshell und Loader. Der F02-Zweig enthält Launcher mit exec im selben Slot, Bootstrap, Namespace-Init und Learner-Stellplatz. Beide Folgen sind konservative synthetische Elternannahmen. Der optionale A-Helfer ist an den Beobachter gebunden. Die fünf Grundrollen plus fünf W-Tasks ergeben zehn, mit Helfer elf. Nach bestätigter W-Leerheit belegen Audit und Publisher einzeln den freien A-Platz unter F04. run endet vor dem separaten close-Kind von Entry.

Die zugelassene Folge enthält ausschließlich Prozessführer. Zusätzliche TIDs, versteckte Threads und ungebundene Executor sperren auch bei freien Plätzen. Austritte zählen bis zum Freigabebeleg. Fortbestehende Rollen behalten Identität, Elterngeburt, Domäne und Limits. Eine neue Geburt folgt strikt auf die vorausgehende Aufnahme. Das Modell prüft diese vollständige deklarierte Folge. Übersprungene Kurzgeburten lassen sich aus isolierten Stichproben am Ziel nicht ausschließen.

**Uhr.** Extern vorgegebene CLOCK_BOOTTIME in ns. Start bis einschließlich Audit und Publikation unter 120 s ab t0, maximal 60 s Schluss und 180 s insgesamt. READY 3 s, Austausch 5 s, lokaler Abbau 3 s unter der äußeren Grenze. Der positive Pfad setzt den regulären Stopp bei Ende der Publikation an. Ein früherer Auslöser sperrt diese Erfolgsspur. Sperre und Stopp sofort zum ersten Anlass a. D = min(a + 60 s, t0 + 180 s). Bei verbleibenden Tasks spätestens D − 5 s eskalieren. Nach D bleibt die Evidenz auf HOLD. Der Datenvertrag wertet Zeitpunkte aus. Keine eigene Uhr und kein operativer Timer.

**Kanäle.** Die äußere Rechnung bleibt 32 begonnene Schritte einschließlich Fehler, je 32 Dispatches, Commits und Updates, 64 Starts, maximal eine offene Anfrage. Nur die erfolgreichen Formate 1 und 8 mit zwei seriellen Starts je Schritt sind synthetisch repräsentiert. 16 integrierte Starts und historisch 20 einschließlich Proben bleiben enger. Zusätzliche Proben sind in dieser Folge gesperrt. Vier logische Frames à 2.048 B je Schritt ergeben 262.144 B außen. Je Start drei Transportanteile à 2.048 B, 1.024 B stderr und zwei Erkennungsbytes ergeben 7.170 B, also 114.720 B bei 16 bzw. 458.880 B bei 64. Logische Frames werden nicht zusätzlich als Hostwrites gebucht. Drei Kontrollpipes mit jeweils 4 KiB.

## 4. Schreib- und Platzrechnung

| Konto | Obergrenze oder Reservierung |
|---|---|
| A kumulativ | 1 MiB inklusive äußerer Belege und Schlussreserve |
| W kumulativ | 48 MiB Stage, 64 × 128 KiB Filter, 64 MiB SQLite, 1 MiB sonstige inklusive 31 B Canary |
| Gesamt | 122 MiB belegt im Vertrag, 6 MiB von 128 MiB unverfügbar |
| A erhalten | 4/12/4/4 KiB extern plus Audit 4 und Closure 8 KiB. 36.864 B in sechs Slots, 4 KiB bis zum letzten Slot reserviert. |
| W erhalten | DB und DELETE-Sidecar je 128 KiB, Bindung 1 KiB, Genesis 8 KiB und vier Dokumente à 4 KiB. Je Schritt 4 + 4 + 8 + 4 + 4 KiB in fünf Slots. Bei 32 rechnerisch 1.074.176 B in 168 Slots. Sidecar am erfolgreichen Ende leer. |
| A + W | 349.184 B/19 bei einem Schritt, 521.216 B/54 bei acht. Bei 32 rein rechnerisch 1.111.040 B/174. Privates Inventar 1.086.464 B/170 plus außen 24.576 B/4. |
| Spitze | 1.111.040 + 50.331.648 + 131.072 + 31 = 51.573.791 B, 174 + 256 + 1 + 1 = 432 Dateien. tmpfs separat. |

Logische Slots binden Rolle und Einzelcap. Stage und Filter zählen temporär, der Write-Versuch zählt dauerhaft. Der Modellbeleg trennt angeforderte und erhaltene Bytes. Auch fehlgeschlagene SQLite-Versuche verbrauchen das Kontingent. Die Fixture bindet Metadaten-, Sync- und Löschversuche je logischem Ziel an synthetische Beispielwerte 4/3/1. Diese Werte sind keine neuen Profilgrenzen. Tatsächliche Namensbindung, vollständige Aufzeichnung ab erstem Versuch und physische Durchsetzung bleiben offen.

## 5. Gezielte synthetische Qualifikation

Historisch benanntes Modul unter CPython 3.12.16, isoliert und ohne Bytecode-Ausgabe. Der Aufruf ist entfernt.

Der erste gezielte Durchgang ergab 13/13. Die abschließende Fassung ergänzt zwei Grenzprüfungen für Eskalation und kumulative Teilbudgets. **15/15 Testmethoden, null Fehler und null unerwartete Vertragsresultate.** Beide Durchgänge sind hier erfasst. Unterfälle zählen nicht als unabhängige Sitzungen.

| Methoden in test_profile.py, Präfix test_ | Geprüfte Grenze und Ergebnis |
|---|---|
| sums, positive | Historische 8er-Hülle und eigene Kennung, alle Summen, 1/8 jeweils mit und ohne Helfer. 5+1/5, Arbeit 10, Helfer 11, Audit und Publisher 6/0 bestätigt. |
| capacity_and_roles, first_image_and_va | Zwölfter Task, zweiter Rückfall, sechstes W, A-Helfer plus Audit, Thread, Fremdrolle, unerlaubte Blattwechsel, falsche VA vor oder nach Geburt, VA-Vererbung und CPU-Zeit abgewiesen. |
| invalid_trusted_chain, replacement_at_constant_path, session_binding | Fehlende Vorfahren, geliehene Quote, Burst, Objektalias, Inode- oder Generationswechsel bei gleichem Namen, verdrehte Sitzung, boolesche Zahl und fremder Beleg abgewiesen. |
| charges, ledger, controlled_bytes | Volle zulässige Gruppenladung und volles Write-Teilbudget akzeptiert. Ein Byte mehr, Unterzählung, doppelte Slots, Erstattung, falsche Eigentümer, vertauschte Schlussreserve, fehlende Operationen, Überlauf der Dateien und Kanäle abgewiesen. |
| sequence_and_reaping, external_closure | Phasenausfall, Restbelegung, fehlender Wait, falscher Reaper, fehlendes EOF, fehlende Außenübernahme und fehlerhafte Rückbaufolge abgewiesen. |
| time, escalation_boundary | Uhrreset, früherer Stopp und verspätete Teilfristen gesperrt. Bei Resten an D−5 ist Eskalation fällig. D mit rechtzeitiger Eskalation im Ressourcenmodell zulässig, D+1 ns gesperrt. |
| no_operational_status | Unvollständige und typfalsche Daten ergeben HOLD. Positive Daten ergeben ausschließlich den synthetischen Status. |

## 6. Aussagegrenze und verbleibende Sperren

Diese Prüfung vergleicht deklarierte Daten mit einem vorgegebenen Soll. Der äußere Reaper, gehaltene Objekte, letzte Zähler, pidfd, Exit 0, Wait, EOF, Entlastung, Übernahme vor Rückfallende, bestätigte Leerheit und Rücklesung sind synthetische Eingaben. Ein formal schlüssiger Datensatz ist kein Nachweis der Herkunft oder Vollständigkeit einer Messung. Fehlerpfade führen zu HOLD. Es gibt keine Startentscheidung und keinen automatischen Wiederanlauf.

Offen bleiben insbesondere wirksame Grenzen ab jeder Erstgeburt samt systemd-Ausweichpfad und geerbtem Anfangsabbild, Vorfahrenlast, tatsächliche Helferüberschneidung, Isolation und effektive Rechte, Cache- und tmpfs-Ladung, CPU-Latenz und Audit unter 128 MiB VA. Bei vollem W sind unabhängiger Zugriff und Rückfall ohne Nachladen oder neue Geburt nachzuweisen. Die bereits vor t0 verfügbare allgemeine Außeninstanz für letzten Exit, Objektleerheit und vollständigen Rückbau bleibt Voraussetzung. Der operative B01-Linux-Adapter bleibt gesperrt. P1 behält seine historische Reichweite, P2 und SCP01 bleiben eigenständige gesperrte Profile. Keine Zielmessung, keine Kernelqualifikation, keine Aussage über Lernfortschritt oder Machbarkeit.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
