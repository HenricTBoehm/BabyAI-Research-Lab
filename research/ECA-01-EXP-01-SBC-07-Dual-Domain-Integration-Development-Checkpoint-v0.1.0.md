# EXP-01-SBC-07 · Dual-Domain Integration Development Checkpoint

**PREPARED FOR OWNER REVIEW** · v0.1.0 · additive Lesefassung zur gesonderten lokalen Commit-Entscheidung

Für den synthetischen Pfad bis D-R03 liegen die vier positiven Paketbefunde vor. Der unabhängige Nachweis auf dem Zielsystem fehlt. **Paket E und operativer Start bleiben gesperrt.** Die [Entwicklungs- und Bereitschaftsmatrix](ECA-01-EXP-01-SBC-07-Development-and-Readiness-Matrix-v0.1.0.md) enthält die historischen Fehlläufe, den jeweiligen Evidenzumfang und alle offenen technischen Eintritte. [Positivliste](ECA-01-EXP-01-SBC-07-Positive-File-List-v0.1.0.txt) und [SHA-256-Inventar](ECA-01-EXP-01-SBC-07-Source-Inventory-v0.1.0.sha256) bestimmen die genaue Vorlage.

## Owner-Entscheidung

Zur Entscheidung steht ausschließlich ein späterer lokaler Commit aus dem geprüften Index mit der unten gebundenen Basis als einzigem Parent. Für eine Annahme müssen Branch, unveränderter Ausgangscommit, Prüf-Tree und Inventardigest mit der separaten Übergabe übereinstimmen. Bei abweichenden Bytes oder einer ungeklärten Bindung bleibt die Vorlage auf HOLD. Bei Rückstellung bleibt der Kandidat zur Prüfung erhalten.

**Vorgesehene Commit-Nachricht** · `EXP-01: preserve SBC-07 dual-domain integration development checkpoint`

Die Prüffassung enthält keinen Eigenbezug auf ihren errechneten Tree. Der vollständige Tree und der Hash des Abschlussinventars stehen in der externen Owner-Vorlage. Ein Push mit seinen CI-Folgen erfordert eine weitere Entscheidung. Weder die vorliegende Dokumentation noch ein lokaler Entwicklungscommit ersetzen ein operatives Zulassungsrecht.

## 1. Ausgang und Delta

| Bindung | Geprüfter Stand |
|---|---|
| SBC-06 | `feature/exp01-sbc06-resource-domain-scp01-checkpoint` |
| Commit | `418fe2c064857e6dff796af8427300c5512d5b50` |
| Tree | `1ac8a72911bb819d8667ac1a860c2068f5482f60` |
| [SBC-06-Quellinventar](ECA-01-EXP-01-SBC-06-Source-Inventory-v0.1.0.sha256) | `ce39982a3f750eb5cfa54c639cb120609d55b824c70b32ec95923b9e25969b7e` · 11/11 und eigener zwölfter Pfad über Tree und [Liste](ECA-01-EXP-01-SBC-06-Positive-File-List-v0.1.0.txt) |
| Prüfzweig SBC-07 | `feature/exp01-sbc07-dual-domain-integration-checkpoint` |
| Bestand | 356 bestehende reguläre Blobs samt Dateimodi beibehalten, keine Löschung, Umbenennung oder Änderung |
| Fachlicher Umfang | 62 vorhandene Originalpfade, darunter 12 Berichte und 6 technische Paketstände mit eigenen Beschreibungen |
| Neues Delta | 66 zusätzliche Dateien einschließlich der vier SBC-07-Dokumente, alle Modus 100644. 422 Einträge insgesamt |
| Publikationsinventar | 65 Bindungen der neuen Pfade. Nur das Inventar selbst ist ausgenommen. Die Positivliste steht im Inventar und enthält beide Listen. |

Ausgangspunkt ist die eigenständig geprüfte private Kopie von SBC-06. Commit und Tree wurden über die Git-Objektbytes, alle Bestandseinträge über Modus, Blob-ID und Arbeitsbytes kontrolliert. Der direkte Elternvergleich weist genau die zwölf SBC-06-Additionen aus. Der Entwicklungsbestand ist ein anderer historischer Lesestand. Sein HEAD ist `8da85aec24f23af465e12bf9c15a178a7f558289`, sein Tree `1f54fda57abf62f0b801fa7d4100093f043ddffd`. Die 134 nicht ignorierten unversionierten Pfade teilen sich in 72 bereits früher zugeordnete Eingänge und 62 F06-Originale. Die Kontrollgrenze umfasst auch die privaten Versionen der Entwicklungsdateien und den Index. Der Prüfort ist eine private, lokal unabhängige Kopie ohne Remote, alternierende Objektdatenbank oder gemeinsame Objekt-Hardlinks. Die Vorschau liegt im getrennten Prüfindex. Der normale Kopieindex verbleibt auf SBC-06.

### Lesereihenfolge

| Abschnitt | Dokumente | Rolle im Abgleich |
|---|---|---|
| Profil | [F06-Dual-Domain-Resource-and-Trust-Profile-Revision](ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md) → [F06-R01-Owner-Profile-Acceptance-and-Source-Binding](ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md) → [F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan](ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md) | Varianten, prospektive Entscheidung C, Bedingungen und Übergänge |
| A | [F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md) → [F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md) | Erstbefund, Manifestwiederherstellung, zusätzliche Verträge und 20/20 |
| B | [F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration](ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md) | Zulassung vor Evidenz, Korrektur des Snapshot-Bezugs, 28/28 |
| C | [F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration](ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md) → [F06-R03-C-R01-Controlled-Synthetic-Requalification](ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md) | Erstbefund und eigene synthetische Requalifikation mit der korrigierten Maske |
| D | [F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification](ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) → [F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification](ECA-01-EXP-01-MDP01-F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) → [F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification](ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md) → [F06-R03-D-R03-Synthetic-Qualification-Driver-Correction-and-Requalification](ECA-01-EXP-01-MDP01-F06-R03-D-R03-Synthetic-Qualification-Driver-Correction-and-Requalification-v0.1.0.md) | Zwei frühe Adapterabbrüche, Saldenkorrektur mit Prüftreiberfehler und letzte Treiberqualifikation am gebundenen R02-Adapter |

Die älteren Aussagen über noch offene Nachfolgepakete datieren vom jeweiligen Bericht. Für die spätere synthetische Delta-Qualifikation ist der separate D-R03-Befund maßgeblich. Alle historischen Sperren behalten ihren jeweiligen Geltungsbereich.

## 2. Umfang und Beleggrenzen

Der gestufte Eingangsabgleich löst die Paketgrenzen auf. Jedes Element der acht historischen Positivlisten wurde gegen die zugehörigen Quellbytes und Paketverzeichnisse geprüft. D-R01, D-R02 und D-R03 sind eigene Eingänge. Allein der letzte Korrekturordner wäre unvollständig, weil er die frühere Suite und den R02-Adapter bindet.

| Originalbestand | Historisches Ausgangsinventar | Positivpfade | Originalmanifestzeilen |
|---|---:|---:|---:|
| [A · Original und Nachtrag](reference_models/exp01_mdp01_f06_r03_a/README.md) | [82](reference_models/exp01_mdp01_f06_r03_a/AUSGANG.sha256.original.txt) | [7](reference_models/exp01_mdp01_f06_r03_a/POSITIVE-LIST.txt.original.txt) + [7](reference_models/exp01_mdp01_f06_r03_a/POSITIVLISTE.txt.original.txt) | [6](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.original.txt) + [6](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.delta.original.txt) |
| [B](reference_models/exp01_mdp01_f06_r03_b/README.md) | [89](reference_models/exp01_mdp01_f06_r03_b/AUSGANG.sha256.original.txt) | [9](reference_models/exp01_mdp01_f06_r03_b/POSITIVE-LIST.txt.original.txt) | [8](reference_models/exp01_mdp01_f06_r03_b/SHA256SUMS.original.txt) |
| [C](reference_models/exp01_mdp01_f06_r03_c/README.md) | [98](reference_models/exp01_mdp01_f06_r03_c/AUSGANG.sha256.original.txt) | [7](reference_models/exp01_mdp01_f06_r03_c/POSITIVE-LIST.txt.original.txt) | [6](reference_models/exp01_mdp01_f06_r03_c/SHA256SUMS.original.txt) |
| [D](reference_models/exp01_mdp01_f06_r03_d/README.md) | [106](reference_models/exp01_mdp01_f06_r03_d/AUSGANG.sha256.original.txt) | [7](reference_models/exp01_mdp01_f06_r03_d/POSITIVE-LIST.txt.original.txt) | [6](reference_models/exp01_mdp01_f06_r03_d/SHA256SUMS.original.txt) |
| [D-R01](reference_models/exp01_mdp01_f06_r03_d_r01/README.md) | [113](reference_models/exp01_mdp01_f06_r03_d_r01/AUSGANG.sha256.original.txt) | [7](reference_models/exp01_mdp01_f06_r03_d_r01/POSITIVE-LIST.txt.original.txt) | [6](reference_models/exp01_mdp01_f06_r03_d_r01/SHA256SUMS.original.txt) |
| [D-R02](reference_models/exp01_mdp01_f06_r03_d_r02/README.md) | [120](reference_models/exp01_mdp01_f06_r03_d_r02/AUSGANG.sha256.original.txt) | [7](reference_models/exp01_mdp01_f06_r03_d_r02/POSITIVE-LIST.txt.original.txt) | [6](reference_models/exp01_mdp01_f06_r03_d_r02/SHA256SUMS.original.txt) |
| [D-R03](reference_models/exp01_mdp01_f06_r03_d_r03/README.md) | [127](reference_models/exp01_mdp01_f06_r03_d_r03/AUSGANG.sha256.original.txt) | [7](reference_models/exp01_mdp01_f06_r03_d_r03/POSITIVE-LIST.txt.original.txt) | [6](reference_models/exp01_mdp01_f06_r03_d_r03/SHA256SUMS.original.txt) |

Die sieben Ausgangslisten enthalten 735 Zeilen mit wiederkehrenden Pfaden. Ihr Bezugspunkt ist die damalige Entwicklungswurzel. Der erste Eingang A enthält bereits sieben A-Pfade einschließlich des ursprünglichen Manifests. Die acht Positivlisten binden zusammen 58 verschiedene Pfade. Dazu kommen F06, R01, R02 und der durch das erste D-Inventar gebundene C-R01-Bericht. Es gibt keine Lücke zwischen dem letzten Eingang von 127 und dem Entwicklungsbestand mit 134 Pfaden. Die 72 fremden Vorbedingungen wurden ausschließlich als Herkunft geprüft. Sie werden nicht zusätzlich eingebracht.

A führt zwei getrennte Listen mit verschiedenen historischen Schreibweisen. Der damalige Nachtrag dokumentiert die Namenskollision und die Wiederherstellung des überschriebenen Manifests aus der ursprünglichen Liste mit passendem Eingangsdigest. Das Delta bindet den Nachtrag und lässt den Originalstand getrennt. Es wurden alle 50 Zeilen der acht F06-Summenverzeichnisse gegen die originalen Paketbytes geprüft. Die 58 Listeneinträge enthalten zusätzlich die acht Manifeste selbst. Alle 735 Inventarzeilen und 102 Pfadbindungen der Berichtstabellen und Einzelverweise bestanden den Leseabgleich. Das schließt die drei Planfassungen, die doppelte Bindung der Entscheidung an F06, den A-Nachtrag, die 25 A- und 19 B-Verweise, die F06-Nachfolgeberichte und die eingetragenen Prüftreiberpins ein.

Für die Überlieferung der D-Läufe wurde der B-Quellenwert anhand der statischen Dateiauswahl vor dem jeweiligen Paketabschluss rekonstruiert. Die im historischen Hauptstand bereits versionierten Dateien zählen mit. Die zusätzlichen Quellen ergeben sich aus dem jeweiligen Eingangsinventar und den damaligen Kandidatenmodulen. Das eigene spätere Abschlussmanifest gehört nicht zum Laufzeitwert. Die vier Werte über 76, 79, 82 und 85 eindeutige Eingänge stimmen mit den Berichten. Eine nachträgliche Berechnung über den gesamten heutigen Veröffentlichungsbestand wäre eine andere Bindung. Keine Anwendungs- oder Testmodule wurden importiert oder ausgeführt.

## 3. Herkunft, Redaktion und Integrität

Historische Pfade und Summen beschreiben den ursprünglichen Namensraum. Das Publikationsinventar bezieht sich ausschließlich auf die Bytes im isolierten Index. Die Zuordnung unten bindet für jede übernommene Quelle beide Seiten separat. Zum Abgleich eines historischen Verzeichnisses zuerst dessen eigenen Hash prüfen, die Originalpfade über die Zuordnung auflösen und anschließend die jeweilige Publikationssumme aus dem neuen Inventar verwenden. Die 72 älteren Eingänge bleiben Originalreferenzen mit eigener SBC-Herkunft.

| Kennung | Redaktion | Anzahl |
|---|---|---:|
| R | Historischer Bericht unter gleichem Namen, mit Lesehinweis. Private Ortsangaben, persönliche Kürzel, Freigabeformulare und Ausführungsbeispiele sind entfernt oder verdichtet. Der Beschluss ist als Zusammenfassung markiert. Links zeigen auf die veröffentlichten Gegenstücke. | 12 |
| L | Paketübersicht als README mit historischem Zweck und Grenzen. Shellblöcke und lokale Ablagen entfernt. | 7 |
| T | Entwicklungsquelle, Referenz- oder Testtext einschließlich Adapter und Prüftreiber als gekennzeichnete .py.txt-Lesefassung ohne Import- oder Ausführungsrolle. Nachlaufleerraum bereinigt, konkrete lokale Fixture-Wurzel abstrahiert. | 20 |
| H | Historisches Paketmanifest, Delta, Ausgangsinventar oder Positivliste. Unveränderte Bytes unter dem zusätzlichen Suffix .original.txt kennzeichnen den archivierten Namensraum. | 23 |

Im Inneren der H-Dateien sind die Originalpfade und ursprünglichen SHA-256-Werte absichtlich unverändert. Sie sind keine Prüfanweisungen für die hier umbenannten und redigierten Fassungen. Die beiden gleichlautenden A-Listen in unterschiedlichen Sprachen bezeichnen verschiedene Teilmengen. Historische Berichtsverweise, Pinwerte und Quellensiegel bleiben Originalangaben. Beim Folgen eines Links kann die redigierte Datei deshalb einen anderen Hash haben. Das neue Inventar ist die einzige vollständige Prüfsummenbindung der 66 Publikationspfade abzüglich seines eigenen Namens. Keines der früheren Manifeste wurde neu ausgestellt.

Owner-Zitate und einmalige Genehmigungen haben in den Lesefassungen rein historische Bedeutung. Die technischen Texte enthalten deklarierte Protokollschemata, synthetische Parameter und Prüfideen. Sie sind keine ausführbare Installation. Im Delta fehlen reale Zulassungsdaten, Operatorantworten, Geräte- und Sitzungskennungen, absolute lokale Ablagen, Compilerartefakte, Dumps, Logs, private Metadateninventare, Datenbanken, Quittungen, Checkpoints, Fixture-Verzeichnisse, Schlüssel und Zugangsdaten. Die öffentlichen Hashes von privaten Belegen dienen nur der Referenz. Die redaktionellen Fassungen beanspruchen keine bytegleiche Rekonstruktion des operativen Ursprungs.

### Fünf mittelbare SBC-02-Referenzen

Die historischen Berichte B01 §7 und B2-F01-R01 nennen 42 und 34 Pfade. 37 und 29 lassen sich im selben privaten Entwicklungsbestand unmittelbar zuordnen. In den neun übrigen Zeilen stecken fünf verschiedene Herkunftspfade. F01 passt in beiden lokalen Beständen zusätzlich direkt. Die übrigen fünf früheren Ersatzzuordnungen in B01 und vier in B2 können durch falsche lokale Gleichnamigkeit irreführen. Das Ersetzen der historischen Pfadwurzel war ein dokumentierter Fehlversuch.

| Bezug und Anzahl der Nennungen | damaliger Originalwert | in SBC-06 erreichbarer Publikationsstand |
|---|---|---|
| [F05](ECA-01-EXP-01-MDP01-F05-Final-Readiness-Review-and-Proportionate-Release-Profile-v0.1.0.md) · 2 | `7e82073e810e3c35c2f290a90f6ce44d5cf789f4d20ca6cb09cf34f4261c82ae` | `8667acfd33bea69ac84b4fb99fb655d27cd735030416c7e3fbb80bfa2c2fa65e` |
| [F02/SHA256SUMS](reference_models/exp01_mdp01_f02/SHA256SUMS) · 2 | `323b6177e726ce5d5ee77eabed575e8c4fd29923b9d72b06bb7dc8c8d4b865bf` | `7b6a304491f41955f49c68621ee8a35b225c5afa0aae91df00dc043e109f63c9` |
| [F03/SHA256SUMS](reference_models/exp01_mdp01_f03/SHA256SUMS) · 2 | `ac3efd44090b428673dfef04765c08d40e28b39b89be5113a42fe8aa5bc69ff5` | `be33d91e7f2e1862bab057dad9783f3b99d30d2a54631c8dd56dcf28d382ce8b` |
| [F03/storage.py](reference_models/exp01_mdp01_f03/storage.py) · 1 | `048c58239023f044afdbdec667a0fce3a6c884fd33cc99b2276d1862285c02e7` | `7e20af5452daa98b92b97b80b7afdec3f28c46232be7c94f4fb789b82b8eec2f` |
| [F04/SHA256SUMS](reference_models/exp01_mdp01_f04/SHA256SUMS) · 2 | `053edefe375cab3d55807bf75ee1d191357d4c030852f441021cf8aa11e01243` | `717fff7eacaee2e4339af7198146a0760933e9367843a1880b0f33433e042659` |

Der überlieferte Pfadabgleich 42/42 und 34/34 gehört zu den früheren Berichten. Die drei alten F02–04-Manifestwerte sind im SBC-03-Checkpoint dokumentiert. Bei F03 wurde die private Parent- und Gerätebindung entfernt. Für den F05-Bericht und die Speicherquelle bleibt die überlieferte Referenz eigenständig. Die ursprüngliche externe SBC-02-Archivierung und ihre Übertragung bleiben offen. Die lokale Prüfsumme einer gleichnamigen Publikation kann den ursprünglichen Beleg nicht ersetzen.

### Ältere Eingänge und Einschränkungen

Alle 72 Ausgangswerte lassen sich den vorhandenen Herkunftstabellen aus SBC-04 bis SBC-06 zuordnen. Drei liegen bytegleich in SBC-06 vor. 43 sind unter demselben Namen in bearbeiteter Form vorhanden und 26 über statische Texte mit zusätzlicher Endung. Die Publikationsbytes wurden getrennt geprüft. MDP01, F05 und F05-R01 stimmen mit der direkten Leseschicht überein. Für B01 gilt weiterhin die Trennung von gebundenem Original und redigierter SBC-05-Fassung. P2-R01 bezieht sich auf die zweite Fassung. Der heutige Vergleich umfasst auch die 8 geerbten Quellinventare und die 16 historischen Paketmanifeste mit insgesamt 573 Einzelzeilen. Die SBC-06-Prüfung betraf alle 11 Einträge der eigenen historischen Publikation.

Der Owner kann Originalwortlaut und Publikationsfassung anhand der folgenden Tabelle getrennt beurteilen. Für die Vorgänger bleiben die damaligen Archivlücken bestehen. Die Anerkennung von C1 betrifft ausschließlich den letzten unentdeckten Evidenzübergang gemäß B2-Profil. Fehlende Originaldaten, dokumentierte Abbrüche oder Belegwechsel werden durch das Ergebnis von D-R03 nicht aufgehoben.

## 4. Git-Prüfgrenze und CI

SBC-07 prüft die Objekte des isolierten Index gegen SBC-06. Der zulässige Pfadumfang ist die exakte Menge der Positivliste. Alle publizierten Bytes einschließlich der Liste und der beiden Konsolidierungsberichte werden aus dem Index gegen SHA-256 geprüft. Das Inventar ist durch den extern ausgewiesenen Git-Tree gebunden. Die Ausführungsbits aller Altpfade bleiben erhalten. Die Prüfungen umfassen auch den Ausschluss von Symlinks, abweichenden Filtern, privaten Pfaden, unerwarteten Dateitypen, Änderungen am Workflow und fehlerhaften relativen Links. Der Prüf-Tree und der Befund von Git diff --cached --check stehen in der gesonderten Owner-Übergabe, damit keine zyklische Hashbindung entsteht.

Der unveränderte Workflow [Offline tests](../.github/workflows/tests.yml) reagiert auf push und pull_request ohne Pfadfilter. Ein späterer Push oder eine passende PR-Aktion kann den vollständigen Job auf ubuntu-latest mit Lesezugriff, vollständiger Historie, Python 3.12 und `PYTHONPATH=src python -m unittest discover -s tests -v` auslösen. Dazu gehören die PRQ-10-Prüfungen mit lokalem historischem HOLD-Checkout. Alle Ergänzungen liegen unter research/ und außerhalb der Discovery-Wurzel tests/. Sämtliche technischen Lesetexte enden auf .py.txt. CI-Konfiguration und Tests bleiben unverändert. Es gab weder einen Workflow-Start noch einen Remote-Abgleich.

## 5. Prüfschritte für die lokale Entscheidung

1. Den unabhängigen Stand auf dem SBC-06-Commit halten. Nur den isolierten Index der Owner-Vorlage betrachten.
2. Dessen Additionspfade einschließlich der vier SBC-07-Dokumente mit der sortierten Positivliste abgleichen. Je bestehendem Pfad Modus und Blob-ID mit dem Ausgangsbaum vergleichen.
3. Das Inventar aus dem Index lesen, alle dort genannten Blobs bytegenau prüfen und das daraus abgeleitete Tree-Objekt mit der separaten Vorlage vergleichen. Bei Abweichung HOLD.
4. Eine Entscheidung über den lokalen Commit muss diesen Tree und den vorgesehenen Parent ausdrücklich binden. Ein Remote-Vorgang bleibt einer eigenen Entscheidung einschließlich CI unterstellt.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.** Der synthetische Checkpoint ändert keinen Gate- oder Einsatzstatus.

## 6. Exakte Zuordnung der 62 Originalpfade

Alle Pfade beziehen sich auf die Projektwurzel. Jede Zeile benennt den ursprünglichen Dateinamen und verlinkt den zugehörigen veröffentlichten Pfad. Bei R und L bleibt der Pfad erhalten, T ergänzt .txt und H ergänzt .original.txt. Die getrennten SHA-256-Spalten gelten jeweils für die vollständige Datei einschließlich eines etwaigen Publikationsvermerks.

### Berichte und Planungsunterlagen

Ausgangspunkt `research/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-Dual-Domain-Resource-and-Trust-Profile-Revision-v0.1.0.md) | R | `b4555ee5fa188d1d79ebd5d9b60babc1e6b27752e59cc941d595b65e5656278c` | `a4e6204ac5183d34b6d755e1b502dfc5ffe683f92ae4f9e9ac3e5bc97f0317da` |
| `ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R01-Owner-Profile-Acceptance-and-Source-Binding-v0.1.0.md) | R | `990df07542b63fa49b8513cf357da8825873eb16a5bcfce162e8cd4c24593793` | `53739cb1bf7f9c6eb8a555dbdd3f2d48b95d21028470fa055dd3bb6be832aa86` |
| `ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R02-Dual-Domain-Implementation-Delta-and-Integration-Plan-v0.1.0.md) | R | `4a26cc062575b3391a5d87c1e8d4080cfaf62f6b16f7dfc249b12066a4af24e7` | `6d08618e084ef469533f09af68ff74db866a7e3b4cc9cc39fede107a33383540` |
| `ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md` | [ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0-Nachtrag.md) | R | `3544dabedbc76bd4aacaca27a7d4e9c0ec22ce71b5d490e6208ad875aec10f29` | `96b63cca06f5fd455c277ffc172b368e5ce464d76f8761b62b37321e02e9773b` |
| `ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-A-Dual-Domain-Resource-Contract-Implementation-and-Synthetic-Qualification-v0.1.0.md) | R | `925e487a2124196049e6c8e24942d7a876684778acdf97f0ace88f0b3f1cd1cc` | `516b901cce687c804d3b1983722898967593fcabb51ecb156ccf6340d6b6e719` |
| `ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-B-Dual-Domain-Admission-and-Evidence-Integration-v0.1.0.md) | R | `3a15d78fcbe283fbe66b4babff998fdd770d3a8824574873d64d8357c9f3316b` | `7804e422b37f2826a6ac3319055bfdf35a38336a735e3e0d70a8311819bf1205` |
| `ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-C-Dual-Domain-Birth-Time-Admission-and-Independent-Stop-Integration-v0.1.0.md) | R | `50dd52cc1ea29c7eabea999c46229effbf4a829bfda72826d7d97bf6b4cf4ee9` | `38949883d2c5694fcb6b3df3ec92da93aa79777e652a708394d8c01c87f9a3d9` |
| `ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-C-R01-Controlled-Synthetic-Requalification-v0.1.0.md) | R | `cc5b2d80224a3e17092b1c5f10cb4df14071648a3632e2473a2b7018173ce795` | `d46353a09335c124478912e1e12702e183a7c59cb81cae17c18c1be069f890cf` |
| `ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) | R | `9bf6800fed05f2ecd39e5b04f7ae7b1a06f3b0563a63b0f2ad9255008f8f3474` | `6bf0a133ad986484b1aaf9baa94d60819aae155e87ae36a19df9bf82d32bebfb` |
| `ECA-01-EXP-01-MDP01-F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-R01-Dual-Domain-Synthetic-Integration-Qualification-v0.1.0.md) | R | `7174f0155e2122c3349ce784460f4c34dff533ef6807faab460b67f34d6c6572` | `13cf9517e0b82ee17f5e723d70574421d8255256c1d09818016f347f08b652ae` |
| `ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-R02-Cumulative-Resource-Accounting-Integration-Correction-and-Synthetic-Requalification-v0.1.0.md) | R | `994ebf90ec8373b3756ae42c454624feb64daf220fd35c399e9333f7dc836575` | `84b0db2c37f6b5b06dedac5db5ad08c22437a933a464e19c7ea8e5badd58abe9` |
| `ECA-01-EXP-01-MDP01-F06-R03-D-R03-Synthetic-Qualification-Driver-Correction-and-Requalification-v0.1.0.md` | [ECA-01-EXP-01-MDP01-F06-R03-D-R03-Synthetic-Qualification-Driver-Correction-and-Requalification-v0.1.0.md](ECA-01-EXP-01-MDP01-F06-R03-D-R03-Synthetic-Qualification-Driver-Correction-and-Requalification-v0.1.0.md) | R | `747334f8c9b5cb454af65def9b6e7927503ac22b96ef20580ca8bbbf5ff76c3f` | `8fabeb572a53c5feaa9b711b518f9ae3514c6782695823b635c782282c0678c5` |

### R03-A

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_a/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_a/AUSGANG.sha256.original.txt) | H | `b80667b170351dc6d4ec3ef0090dd7f6a4f660c5804c0a259c0adfa965667105` | `b80667b170351dc6d4ec3ef0090dd7f6a4f660c5804c0a259c0adfa965667105` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_a/POSITIVE-LIST.txt.original.txt) | H | `aecb8fcb2d3e69cc54593d6966f9a1e0cfb6404db918811949ab72c17a0eee9a` | `aecb8fcb2d3e69cc54593d6966f9a1e0cfb6404db918811949ab72c17a0eee9a` |
| `POSITIVLISTE.txt` | [POSITIVLISTE.txt.original.txt](reference_models/exp01_mdp01_f06_r03_a/POSITIVLISTE.txt.original.txt) | H | `47f05231b1b4c2001cc9a801ead217035a5a6825b07e78cb352e574b2a6122a5` | `47f05231b1b4c2001cc9a801ead217035a5a6825b07e78cb352e574b2a6122a5` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_a/README.md) | L | `2097bd1ac80366927defadeae01048f262754c411bdd4d876d8393faec11399e` | `fd2369affdf609a720d96b0b51b06a74d97ec784846d4ea9b7260197cb8e245a` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.original.txt) | H | `56557767e489510f9c2fe454c37dd893b3f4af496e7c9b6a84481ab54444a8a5` | `56557767e489510f9c2fe454c37dd893b3f4af496e7c9b6a84481ab54444a8a5` |
| `SHA256SUMS.delta` | [SHA256SUMS.delta.original.txt](reference_models/exp01_mdp01_f06_r03_a/SHA256SUMS.delta.original.txt) | H | `5658b24f3d665eec3ff354e1683ac8dac2fd4813a7563f9790de645f769e0a66` | `5658b24f3d665eec3ff354e1683ac8dac2fd4813a7563f9790de645f769e0a66` |
| `adapter.py` | [adapter.py.txt](reference_models/exp01_mdp01_f06_r03_a/adapter.py.txt) | T | `4b8e8b047227962baf6297783bf02c905bbbeeea704d66ab340404c860effdbb` | `a8cc7e3a453a792407be4c83742d92bb67999ec01c010819d30e92bc6c5ae26c` |
| `contract.py` | [contract.py.txt](reference_models/exp01_mdp01_f06_r03_a/contract.py.txt) | T | `7463c8de5ad4adf136f80b1bd1894cd9e713d530229244ca60116706f37a45d1` | `15122431473e23bf0bda737b8b31cd76f4891d5228d98323ddbf89024ed7615e` |
| `qualification.py` | [qualification.py.txt](reference_models/exp01_mdp01_f06_r03_a/qualification.py.txt) | T | `0f46ad52c0d1aaab11b4bfa56a77602b8a1b205d879acfb7dceb955d817fbb43` | `037fa4e093384e5db0970eeb656e7342f6b165aedb1b2c68211aea5f5aebb229` |
| `synthetic.py` | [synthetic.py.txt](reference_models/exp01_mdp01_f06_r03_a/synthetic.py.txt) | T | `1c557e0281be7e49d6c2804f8c7f858213d7f405272ff968c1a2df414699b8c2` | `c748e4f051e7fd9feb071afe22adb9e1d824ae9cf593da525e52345bc65e0484` |
| `test_profile.py` | [test_profile.py.txt](reference_models/exp01_mdp01_f06_r03_a/test_profile.py.txt) | T | `21b7e9ee498bb44a36d9ec497a30332791a25dcf0e48bdb0a038ff07d58fddb5` | `0b61e3d67a9e084efa5897fb78ef8afd3516109b39eba147a01e7de09424a575` |
| `test_qualification.py` | [test_qualification.py.txt](reference_models/exp01_mdp01_f06_r03_a/test_qualification.py.txt) | T | `395f7829d591cd707425b029278990df04ba8c62393aace34b2c8de7a9e01a50` | `b83fe8d8eea972d2a51c74185571739551d3931bb40db55df747ea080d3467eb` |

### R03-B

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_b/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_b/AUSGANG.sha256.original.txt) | H | `d04eb7d650746765f0863c26509020a55fc27579ca76538cd91d40ece0ca071e` | `d04eb7d650746765f0863c26509020a55fc27579ca76538cd91d40ece0ca071e` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_b/POSITIVE-LIST.txt.original.txt) | H | `8521990bc5f5b4f3e9910bbe15787ccb239252b80e11d35529046797ba719b29` | `8521990bc5f5b4f3e9910bbe15787ccb239252b80e11d35529046797ba719b29` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_b/README.md) | L | `6da62557df6e6d0581a6376d2c66b92e05d55c9fe144719ae504c1d7aa1b7580` | `9ac3f5986d19b68066c673f99df265f803a5c0609b9e36dfd29f0410bc4a2703` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_b/SHA256SUMS.original.txt) | H | `3739dc3c4eeeeb577423ef79e5d5942c47a45871486038260f0a18daa3c21997` | `3739dc3c4eeeeb577423ef79e5d5942c47a45871486038260f0a18daa3c21997` |
| `continuity.py` | [continuity.py.txt](reference_models/exp01_mdp01_f06_r03_b/continuity.py.txt) | T | `14c8b05f19525ffe90e81fa35a99b8c25c7a8925c08234ffb614a2c777dfa019` | `94cb794f86e62993ced56b8c6d35d001d71566bab7293ef51dcda95598b98c41` |
| `decision.py` | [decision.py.txt](reference_models/exp01_mdp01_f06_r03_b/decision.py.txt) | T | `565f5a0d3cd8815e8b83b12603b7bde16e659b5f178e30bdc4f7c43bec60b6c2` | `142003932bbcd61b62994460c7070e90de7262610787989aacaab0d9fec4476d` |
| `history.py` | [history.py.txt](reference_models/exp01_mdp01_f06_r03_b/history.py.txt) | T | `7c2c63bb87d35b439e893b04fb57a638c4282aa240169302973ccc179765daa8` | `552e860aff593697abf2680a1d8f4076a2a0a285fdab0819687c66e13c592ad6` |
| `test_integration.py` | [test_integration.py.txt](reference_models/exp01_mdp01_f06_r03_b/test_integration.py.txt) | T | `eb9787e4e6069e8b79eb85e62cd684a3a14f9898af765f9c6c34d069e5d25997` | `599cc43e27a8a274f6b32753defddb9f33f9e3d6ed93f4253253a201c1f2b87e` |

### R03-C

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_c/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_c/AUSGANG.sha256.original.txt) | H | `2c84546160c59e063e63bc2cc98f7d197cb181e639aca499ad83acc5400214dd` | `2c84546160c59e063e63bc2cc98f7d197cb181e639aca499ad83acc5400214dd` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_c/POSITIVE-LIST.txt.original.txt) | H | `ba0d196d46312639987ca55d9cb8bc5cf489d151f5a585051aea5445a7268051` | `ba0d196d46312639987ca55d9cb8bc5cf489d151f5a585051aea5445a7268051` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_c/README.md) | L | `07f4b0f0e85283787119143a753790d1ff05a412b4feb0de333e1fb05b5555b6` | `42a0393cc04720413459fb8699fe428c3b80d5661ac372b8d615a0951ffea1df` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_c/SHA256SUMS.original.txt) | H | `4638527945d8853a3bbdb4323e8a46b11e12a22bb9293a6a90494711b73840cf` | `4638527945d8853a3bbdb4323e8a46b11e12a22bb9293a6a90494711b73840cf` |
| `contract.py` | [contract.py.txt](reference_models/exp01_mdp01_f06_r03_c/contract.py.txt) | T | `372be4bd340732e2c55f21bfd668eca4a7921634d352d7b329d2bea8cb8d3d48` | `a38ea0d62685e27a91b5f9503c1e2e99a2f7313de8226f4fcd6ddb7ac932fda3` |
| `test_candidate.py` | [test_candidate.py.txt](reference_models/exp01_mdp01_f06_r03_c/test_candidate.py.txt) | T | `9a5cc9ff9b0c84a6646554cc5ae720496bd9c0c7cb51053ca8e0e58a2801b5a7` | `219f4bd8df04b474e4303b13fe5e72d31859600c7ca2de3f52cbb792513a7200` |

### R03-D

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_d/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_d/AUSGANG.sha256.original.txt) | H | `51cd4c22eb80d2b76106aa0053f34b579a5dfbcd7ca7f78b584a227310129dc3` | `51cd4c22eb80d2b76106aa0053f34b579a5dfbcd7ca7f78b584a227310129dc3` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_d/POSITIVE-LIST.txt.original.txt) | H | `e425bdea9d88f1ae9c120c0a89c99103736894fc4b172003e482998602449675` | `e425bdea9d88f1ae9c120c0a89c99103736894fc4b172003e482998602449675` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_d/README.md) | L | `171ce9103bc5bc551144de282c426fc7b177758c4a25dd03515481a9ac017511` | `bcbf0efbd4f1c36502eb19c09bbfa1038b9ea5c6603e95382b2a7eda5f930588` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_d/SHA256SUMS.original.txt) | H | `6672ced96c48095e13d2fe932d18f0a9356cd88161d0343d36dbabafb35962d8` | `6672ced96c48095e13d2fe932d18f0a9356cd88161d0343d36dbabafb35962d8` |
| `integration.py` | [integration.py.txt](reference_models/exp01_mdp01_f06_r03_d/integration.py.txt) | T | `85ed60574e5d7a84c4d41145a2d228ba28d07ac6c627741b214671a06034b799` | `165323956769e3cd69a7a1b521525b3c3c7e028a7a722732d9f1487344b26299` |
| `test_delta.py` | [test_delta.py.txt](reference_models/exp01_mdp01_f06_r03_d/test_delta.py.txt) | T | `9724022f4ce58eeb8a1938ac73ece1f39f753f2502965d399ea4ec567a200c7f` | `729e721f521ffd9fdfc07992f094c6a91ac4a8a47749375b3c04c06b9046d99c` |

### R03-D-R01

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_d_r01/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_d_r01/AUSGANG.sha256.original.txt) | H | `2c316f484c88655cbe4b16c7af3ab09a7b6473d9ad0d02e5676df9389cd8bc07` | `2c316f484c88655cbe4b16c7af3ab09a7b6473d9ad0d02e5676df9389cd8bc07` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_d_r01/POSITIVE-LIST.txt.original.txt) | H | `42e9a2296d3a8547ee953cb66da816aead14b35e2aece75f499062050ba75573` | `42e9a2296d3a8547ee953cb66da816aead14b35e2aece75f499062050ba75573` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_d_r01/README.md) | L | `ada803f8872a00120e61797d566e9b0cd564b7ad24f0874959314a9d9e065f87` | `c46b2c6f9ee6b6e02caefd4adf20590942e94c94374af8235d645cb42ee9ae01` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_d_r01/SHA256SUMS.original.txt) | H | `d9201d09a558897f31ebd5b40ebaea04fffb81cde00ae2006e5e8eed387596af` | `d9201d09a558897f31ebd5b40ebaea04fffb81cde00ae2006e5e8eed387596af` |
| `integration.py` | [integration.py.txt](reference_models/exp01_mdp01_f06_r03_d_r01/integration.py.txt) | T | `c6b5ff0034e3a61f900aa21cfe67f9b779276387c2cba4e1cdb2b2673f539779` | `12d132f13ab85f9eba7f12f29b53662d6f677dfd284fbd80f6f370013b0d3055` |
| `qualify.py` | [qualify.py.txt](reference_models/exp01_mdp01_f06_r03_d_r01/qualify.py.txt) | T | `755b34d7e87cbd5ce1c5d2ce1b6c8bc870680b4ab30bc18b41df04594aa6d31f` | `520b42e7eef7a707a79a49ebf7739dec09f745efa9d530556d056e48ff40e0fc` |

### R03-D-R02

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_d_r02/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_d_r02/AUSGANG.sha256.original.txt) | H | `a1336267843adfa3bf9f8d5c09911c38ec37a5d671af23c2e9a45bf7baf429fe` | `a1336267843adfa3bf9f8d5c09911c38ec37a5d671af23c2e9a45bf7baf429fe` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_d_r02/POSITIVE-LIST.txt.original.txt) | H | `a833af533596fc9cfbd9bd02fba0c5eefafacea7f3d9202201c36e6bbe3094f9` | `a833af533596fc9cfbd9bd02fba0c5eefafacea7f3d9202201c36e6bbe3094f9` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_d_r02/README.md) | L | `8bb57d6568cd30cc6d1fa8e6a13508ea5f14b8e9e092285461b6413ee4694bfb` | `db8f2c76700484233dcba6f09d1bae480be7dba6f30559f9be09bea5fad70cf9` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_d_r02/SHA256SUMS.original.txt) | H | `70d1b7fd724cc0ec54bc361469e2fa6bb6c9203939f37d2724d1d32deb74bd29` | `70d1b7fd724cc0ec54bc361469e2fa6bb6c9203939f37d2724d1d32deb74bd29` |
| `integration.py` | [integration.py.txt](reference_models/exp01_mdp01_f06_r03_d_r02/integration.py.txt) | T | `ca7366e3867ac6e5aeebaa4e0e078a234b671c09ec24c081c5b9bbafed1f39c7` | `7c34a2b6b275a801a2ba4e470b973431e05133f46a313c1cf8e2c24aec370a9a` |
| `qualify.py` | [qualify.py.txt](reference_models/exp01_mdp01_f06_r03_d_r02/qualify.py.txt) | T | `b56e8e039f64992e9da6f238670d136bb6aecdc3f3a4f23705eb1ca6a3ea165e` | `c1f9d8f7541cb056d2da5363374a263954e09134f6f748c9ce1463639d49c9d7` |

### R03-D-R03

Ausgangspunkt `research/reference_models/exp01_mdp01_f06_r03_d_r03/`

| Original im Verzeichnis | Veröffentlichung | Redaktion | SHA-256 Original | SHA-256 Veröffentlichung |
|---|---|---|---|---|
| `AUSGANG.sha256` | [AUSGANG.sha256.original.txt](reference_models/exp01_mdp01_f06_r03_d_r03/AUSGANG.sha256.original.txt) | H | `0d7ea35d5eb9cc9e21f9ca73f5dc7fa96e97dfa9837e1e073bf5d0d4476c49c7` | `0d7ea35d5eb9cc9e21f9ca73f5dc7fa96e97dfa9837e1e073bf5d0d4476c49c7` |
| `POSITIVE-LIST.txt` | [POSITIVE-LIST.txt.original.txt](reference_models/exp01_mdp01_f06_r03_d_r03/POSITIVE-LIST.txt.original.txt) | H | `a88dd9f34af8bc69fa35bda109ecbbc024d643548cd306a7121fc3b9ba0da529` | `a88dd9f34af8bc69fa35bda109ecbbc024d643548cd306a7121fc3b9ba0da529` |
| `README.md` | [README.md](reference_models/exp01_mdp01_f06_r03_d_r03/README.md) | L | `7962b062509ef7fcf48f5401a741a1d1d4cbf0cd3bcf78098bd45c62740b0b02` | `9080cd7a2825cb47a5b88b968a88fb5a9fc36bdf6f62ea2a701175b581abeb0b` |
| `SHA256SUMS` | [SHA256SUMS.original.txt](reference_models/exp01_mdp01_f06_r03_d_r03/SHA256SUMS.original.txt) | H | `94a88ee91b4a5a487da01c14ba0686de78060358c1c2177af6376659772b785b` | `94a88ee91b4a5a487da01c14ba0686de78060358c1c2177af6376659772b785b` |
| `integration.py` | [integration.py.txt](reference_models/exp01_mdp01_f06_r03_d_r03/integration.py.txt) | T | `903642cba2afee0e357f7e9412191e76546e508616ddb08b093edea9be5d4fa0` | `8e543aec2eb47b3b958911ecbd4f6fae319025e58a6fec1e0e40f5104025e08f` |
| `qualify.py` | [qualify.py.txt](reference_models/exp01_mdp01_f06_r03_d_r03/qualify.py.txt) | T | `b49f80dfbaf88ac12f91570250a4c3c996afca9930f3cb50d64ee8ebe8d9757b` | `e42a4fc106644db3ac7a2dfb3800980ff26e6f934571582b7464b65ae338f181` |
