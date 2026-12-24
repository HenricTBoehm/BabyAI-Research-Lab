# EXP-01-SBC-02 — Prospective Development Consolidation v0.1.0

**24.12.2026 · Technische und dokumentarische Konsolidierung abgeschlossen.**
F07-F02 wurde aus dem bereitgestellten Originalpaket übernommen:
**32/32 synthetische Tests PASS; Direktstart verweigert (Exit 2)**.
Beide F07-Eingangsdateien stimmen mit den extern bestätigten
SHA-256-Sollwerten überein. F07-F01 ist mit Owner-Akzeptanz ausdrücklich
als konzeptionelle Chat-Rekonstruktion aufgenommen.
F03-D bleibt **BLOCKED / STOP / HOLD**. Kein RR-Gate wird neu geschlossen.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## 1. Baseline und Herkunft

Arbeitsort: `BabyAI-Research-Lab-SBC02`. Verbindlicher Commit
`f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree
`906b7d1364c4eed9a5bce6b21845c286f358d134`.
Die drei Eingangsworktrees wurden ausschließlich lesend geprüft:

| Kürzel | Worktree und Git-Herkunft | Relevanter Arbeitsbaumstand |
|---|---|---|
| MAIN | `BabyAI-Research-Lab`, `51f6ad2dcc3c86d94f0d5a94a0ba084987e41ff9`, Tree `f980a68a574968ea5251af1b07ee1f49916c7da7` | 64 unversionierte Pfade, darunter elf R02-Pfade (fünf Integrationsquellen, drei ursprüngliche Diagnosequellen, drei Berichte). Alle elf stimmen byteweise mit dem privaten Provenienz-Snapshot `R02/ORIGINAL` überein. Älteres Material bis F05-R01 ist über SBC-01 erfasst. |
| STARTUP | `BabyAI-Research-Lab-R02-Startup`, derselbe Commit und Tree wie SBC-02 | 23 unversionierte Pfade: zwölf Python-Dateien, elf Berichte. R04/R05-Quellen, F03-B-Variante, beide F03-D-Berichte, F06 und F07. |
| SBC-01 | `BabyAI-Research-Lab-SBC01`, `dbb5ae31ee0dab1fbe3e4269744c616b983cf45c`, identischer Tree zur Ausgangsbaseline | Sauberer Arbeitsbaum. Seine 137 Pfade sind die unverändert erhaltene technische Baseline. |

`R04/BEFORE` bezeichnet den inventarisierten Vorher-Snapshot zu R04.
`R04/FIXTURE` bezeichnet den im R04-Verifikationsinventar gebundenen
Testquelltext. Kandidatenquellen bleiben unter `research/reference_models/`.
Dort enthält `history/exp01_g02_f05_r02/` nur die abweichenden Bytes der
früheren Stände und die historische R04-Fixture. Gemeinsame Quellen sind
nur einmal abgelegt. Das Historienverzeichnis ist kein eigener ausführbarer
Kandidat. Die Produktions- und Baseline-Testpfade wurden nicht erweitert.

- Der ursprüngliche R02-Controller und der R04-Controller unterscheiden
  sich. R02/F01-R01 v0.1.0 enthält drei eigene Diagnosevarianten; v0.2.0
  änderte alle drei. Vor R04 war der Controller unverändert gegenüber
  dem ursprünglichen R02; R04 änderte den Controller und den Starter-Pin,
  während Diagnosebibliothek und Diagnosetest auf v0.2.0 blieben.
  Der R05-PASS gehört zum R04-Stand mit dem korrigierten Starter-Pin.
- F03-B liegt in getrennten Dateien neben dem R04-Kandidaten. Der
  integrierte Einstieg bleibt mit `QUALIFIED_STORAGE = None` gesperrt.
  Die vier F03-B-Dateien stimmen mit den einzeln dokumentierten Pins überein.
- Die kanonischen `sources`-Aggregate wurden unabhängig aus den
  Pfad-/Pin-Deklarationen und Quellbytes gebildet, ohne Module auszuführen:

  | Bindung | Dateien | SHA-256 |
  |---|---:|---|
  | Striktes R02 vor R04, mit historischem Controller | 24 | `ffce83e0ef4aba0b4b2e1bad081bf1204f258552191fbe613950c96d7e1e76c9` |
  | R04 | 24 | `fedd31c2ed3c5180c2704fc185f224c784b47a61f897fa18be81da354abac4df` |
  | F03-B | 25 | `09942ba3bc5148862cd5095d3d0dc3ab9f2d1d914bf17c54656750c500520bae` |
  | Fester Acht-Schritt-Vektor | – | `6adde7315ba269c4c1197375a8c1f83645815821d8a1ae603c12eb0a9cd74290` |

### Verifizierte historische Inventare

Rohartefakte wurden am vorhandenen Speicherort gegen ihre Inventare gehasht.
Historische Journale wurden dabei als Bytes gelesen. Die Inventar-Hashes
binden die lokalen Bestände; sie sind keine Signaturen oder unabhängigen
Verwahrnachweise.

| Bestand | Übereinstimmungen | SHA-256 des Inventars |
|---|---:|---|
| SBC-01 | 54/54 | `ab697765825f907d00791f5a16594664e9f176974bbc7583fb62b8f9a0764f09` |
| Historisches F05-Quellinventar | 31/31 | `d75353eb2dd625ff8d7a4f4f3044336610ee9f8b28dd495d9412045d3dcc3715` |
| R02/ORIGINAL: Quellen, Berichte, Fehlerbelege | 20/20 | `91982c591bc3efe859cb284504057691dfb939a3b9f7c51b0f13b7d6daa29d8b` |
| F01-R01: drei historische Testversuche und Exitdateien | 6/6 | `00ec4e2f378874d926f90094eefb85542d81a9f56018604f0f1272cc9e74555d` |
| F01-R02: Host | 12/12 | `cf1fdde07cc86d6a4dd9516a59b5ea73d1f52f18f2c45885fac16a49851918cb` |
| F01-R02: Launcher | 4/4 | `accab12bbe214e99f147cb14b7653ef72b22f1c01288a01e2cb5182b20e144a4` |
| R04/BEFORE | 11/11 | `31b7baf6483ae68301181f606bd3a065c5dfc5fd864b72b1d6e7805d8da5d2a2` |
| R04: nach der Korrektur | 12/12 | `74dacb29256e0b7a5572a3972ede76e7e283b079dee85022cace6a64348e3d12` |
| R04/FIXTURE: Prüfquelltext und Läufe | 8/8 | `dbfbfc735f1ee517c9c6f8537913762fb25fbc9bf7844d73679271575e03db71` |
| R05: privates Archiv | 19/19 | `8c6dc8b12f65ac5570bc292b57c153b8ad85dd74c661d00dde9372afa6433331` |
| F03-B: privates Verifikationsarchiv | 10/10 | `dd4781a182a18ec1c5bb49e989d0a308925eef0b8de73db4ab2d56f3bcedd834` |

Der gebundene R05-Rohbeleg bestätigt `request_bytes_sent=0`. Die Zeilen
20, 6, 12 und 4 bilden die 42 historischen R02-Prüfsummeneinträge.
Die Prüflogs bleiben vollständig im jeweiligen privaten Bestand, auch
der frühere Diagnostik-Fehlversuch und die unvollständigen R04-Prüfungen
unter Python 3.12. Testzahlen unterschiedlicher Revisionen werden nicht addiert.

## 2. F07-Herkunft, Architekturabgleich und Reproduktion

Nach der Erstinventur wurden lokal zwei Dateien bereitgestellt. Der Owner
hat die bei der ursprünglichen Bereitstellung ermittelten und außerhalb
des Debian-Worktrees erneut bestätigten SHA-256-Sollwerte geliefert.
`sha256sum --strict -c` bestätigte **2/2** Übereinstimmungen. Das interne
Paketinventar bindet zusätzlich die drei Nutzdateien des ZIPs.

| Eingangsdatei | Extern bestätigter SHA-256 = lokaler SHA-256 | Herkunft und Aufnahme |
|---|---|---|
| [F07-F01: konzeptionelle Chat-Rekonstruktion](ECA-01-EXP-G02-F07-F01-Unified-Session-Supervisor-Architecture-and-Target-Environment-Specification-v0.1.0-Chat-Reconstruction.md) | `17655cf8b6a09f1bc35ed59a43f401e602f6f5d5ccad4295aaee0334233ac117` | Bytegleich zur ausdrücklich vom Owner akzeptierten Rekonstruktion des Forschungsdialogs vom 24.12.2026. Der Digest bindet die Rekonstruktion; ein historisches Original, ein historischer Dateihash und eine operative Architekturqualifikation sind damit nicht belegt. |
| `ECA-01-EXP-G02-F07-F02_Executable_Session_Supervisor_Development_Package_v0.1.0.zip` | `68826cc5b5c0d03d1f9ac74cbdd8c460fc562515e121364c32b19081d0219be8` | Unverändertes Original-Entwicklungspaket; äußerer Soll-Hash und interne Dateibindungen bestätigt. |

**Archivprüfung:** exakt vier unterschiedliche reguläre, unverschlüsselte
Mitglieder, insgesamt 24.485 entpackte Bytes. Alle Pfade sind erwartete
relative Repository-Pfade; keine Pfadkonflikte, Links oder doppelten
Einträge. CRC-Prüfung beim Lesen und SHA-256-Abgleich **3/3** erfolgreich.
Das Archiv selbst bleibt außerhalb von Git. Seine vier Mitglieder werden
bytegleich im Konsolidierungsworktree übernommen. Der
[Paketbericht](ECA-01-EXP-G02-F07-F02-Executable-Session-Supervisor-Reference-Model-v0.1.0.md)
nennt die verbindliche Baseline; die beiden Python-Module binden keine
R02-Quellen oder Enforcement-Adapter ein.

**Statischer Architekturabgleich:** F07-F02 bildet die sechs Phasen,
positives Admission-Gate, Commit-vor-Update, terminales HOLD und
nachweisgebundene Completion aus der F07-F01-Rekonstruktion ab. Die sieben
Budgetgrenzen für Tasks, Adressraum pro Task und gesamt, Evidenzbytes,
Gesamtzeit, Arbeitsphase und Einzeltest stimmen mit dem F03-D-Profil
überein; hinzu kommen maximal 60 s Cleanup und kein Retry/Resume.
Das Referenzmodell setzt symbolische Zeitstempel, Ressourcenproben und
Nachweise voraus. Es misst keine echte Enforcement-Grenze und setzt
TE01–TE12 nicht um. Der Modellpfad kann die kontrollierte
Erfolgsbereinigung in der Reserve abschließen, wenn `finish-work` vor
der Arbeitsfrist lag. Was bei einer operativen Ausführung bereits zur
normalen Abschlussarbeit innerhalb der Arbeitsphase zählt und was in
die Cleanup-Reserve fällt, bleibt für ein echtes Profil separat zu binden.
Die F03-D-Grenzen werden nicht auf die integrierte R02-Sitzung übertragen.

| Prüfschritt F07-F02 | Ergebnis in SBC-02 |
|---|---|
| CPython 3.12.16: `-s -B -W error::ResourceWarning -m unittest -v` im isolierten Modellverzeichnis | **32/32 PASS**, Exit 0, 1,744 s, keine Skips oder ResourceWarnings. Der enthaltene endliche Zustandsraumtest reproduzierte 29.201 Zustände, 72.952 Kanten, Tiefe 8 und 20.234 Frontier-Zustände. Kein vollständiger Beweis. |
| CPython 3.12.16: `-s -B -W error::ResourceWarning model.py` | **PASS**, Exit 2, exakt `EXP-G03 NOT AUTHORIZED; reference model only` auf stdout, stderr leer. |
| Ausführungsrahmen | Die zwei Aufrufe liefen offline in einem privaten temporären Verzeichnis mit getrenntem Netzwerk-Namespace und je 45 s Timeout plus 5 s Kill-Karenz. Die Paket-Prüfsummen stimmten vor und nach dem Test. Rohprotokolle verbleiben außerhalb von Git. |
| Nicht Gegenstand der Reproduktion | Betriebssystem-Enforcement, integrierte R02-Sitzung, echter Persistenztest, Learner-Start und Exploration der Lernumgebung wurden nicht ausgeführt. |

Auch die frühere R02-Zwischenvariante mit acht gemeldeten Kernelaufrufen
ist ohne vollständige Quellen, Rohlogs und Regressionsergebnisse nicht
verifizierbar. Die archivierte strikte R02-Variante ist ein anderer Stand.
Der in F01-R03 analysierte Fehler ist der belegte Diagnosefehler des
späteren Einmalstarts; für den ursprünglichen integrierten Start bleibt die
konkrete Ursache offen. Eigenständige Anforderungsdokumente für R02-F04 und
R02-F05 fehlen weiterhin; F01-R04/R05 und G02-F04/F05 sind andere Stände.

## 3. Veröffentlichungsumfang und Änderungskontrolle

Die [positive Dateiliste](ECA-01-EXP-01-SBC-02-Positive-File-List-v0.1.0.txt)
umfasst 41 neue Dateien, davon 18 bytegetreue historische Python-Quellen,
14 getrennt versionierte Redaktionsfassungen, die akzeptierte F07-F01-
Rekonstruktion, vier Mitglieder aus dem F07-F02-Paket und vier
SBC-02-Ergebnisdateien. Das
[SHA-256-Inventar](ECA-01-EXP-01-SBC-02-Source-Inventory-v0.1.0.sha256)
bindet alle Pfade der Positivliste außer sich selbst. Alle historischen
Originale bleiben an ihren Eingangs- oder Archivorten.

Für die Redaktionsfassungen wurden personenbezogene Repo-/Kontokennungen,
private absolute Benutzer- und Evidenzpfade, lokale Geräte-/Mountkennungen,
konkrete Scope-Kennungen, private Ressourcenmomentaufnahmen und detaillierte
Prozess-/Namespace-Rohdaten entfernt oder verallgemeinert. Befunde, Messgrößen
mit Aussagebezug, vereinbarte Limits, Quellpins und Evidenzdigests bleiben
erhalten. Dokumentlinks verweisen auf die entsprechenden Redaktionsfassungen
und, wo nötig, auf den historischen Controller. Statische Quellkonstanten
und synthetische Fixtures wurden als solche geprüft. Der Lesedurchgang und
die Mustersuche fanden in der Positivliste keine Zugangsdaten. Die
Redaktionsfassungen übernehmen historische Ergebnisse; ihr neuer Hash gilt
nur für die veröffentlichte Fassung.

Für die drei MAIN-Berichte und vier STARTUP-Berichte bis F01-R04 ist
der Originalhash durch vorhandene Inventare verankert. Für R05 ist das
private Laufarchiv gebunden; für F03-B sind Quellen und Verifikationsarchiv
gebunden. Für die übrigen unversionierten STARTUP-Berichte sind die
Originalhashes lokale Messungen ohne unabhängige Paket- oder Signaturbindung.
F03-D v0.1.0 ist zusätzlich durch den in v0.2.0 zitierten Hash gebunden.
Diese Herkunftsgrenzen bleiben auch nach Aufnahme in die Positivliste bestehen.

Private Rohprotokolle, SQLite-Dateien und Sidecars, Journale, Receipts,
Modellzustände, Laufzeitdateien und temporäre Artefakte sind nicht in
der Positivliste. Es wurde kein privates Inventar kopiert.

## 4. Prüfung und Owner-Entscheidung

- **137/137** Git-Blobs und Dateimodi stimmen zwischen Ausgangsbaseline,
  Index, Arbeitsdateien und vorgesehenem Tree überein. Die **66/66**
  qualifizierten ECA-01-Pfade stimmen zusätzlich mit den beiden
  Referenzcommits `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` und
  `97547a09ee88794bb36c8191cddf3f94238ae2be` (Tree
  `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`) überein. Seed Freeze v2
  sowie historische Freigabe- und Sicherheitsnachweise bleiben unverändert.
- Der isolierte Git-Prüfindex mit separatem Objektspeicher zeigt **41
  Additionen**, keine Änderungen, Löschungen, Umbenennungen oder Moduswechsel
  an Altpfaden. `git diff --cached --check` meldet ausschließlich die
  zwei absichtlichen Markdown-Zeilenumbrüche in Zeilen 3 und 4 der
  extern gebundenen F07-F01-Rekonstruktion als `trailing whitespace`.
  Alle anderen Pfade bestehen die Standardprüfung; für diese eine
  Datei besteht die Prüfung mit deaktiviertem `blank-at-eol`. Die
  bestätigten Bytes bleiben erhalten. Der historische SBC-01-Befund
  bleibt als solcher dokumentiert.
- Statische Prüfungen und die beiden autorisierten F07-F02-Aufrufe
  liefen mit lokalem CPython 3.12.16 ohne Netzwerkzugriff. Der historische
  `_ctypes`-Befund aus SBC-01 bleibt bestehen. Die Repository-Regression
  wurde nicht wiederholt. Alle technischen Prüfungen wurden vor der
  Veröffentlichung abgeschlossen.

Die [Entwicklungs- und Readiness-Matrix](ECA-01-EXP-01-SBC-02-Development-and-Readiness-Matrix-v0.1.0.md)
trennt die Evidenzklassen und führt alle offenen RR-Nachweise fort. Zur
Veröffentlichung freigegeben ist ausschließlich der vorbereitete
SBC-02-Konsolidierungsbranch: Der Hashvergleich und die abschließende
additive Gesamtprüfung sind bestanden; der Owner hat die dokumentarische
Aufnahme von F07-F01 bestätigt. Die Freigabe umfasst Commit und Push
auf diesen Branch. Sie erteilt keine Merge-, Infrastruktur-, Ausführungs-
oder Pilotfreigabe.

## 5. Dateigenaue Herkunft

Die Bytebindung der Python-Dateien und die Zuordnung der Redaktionsfassungen
sind nachfolgend separat geführt.

| F07-F02-Paketdokumentation | Herkunft | SHA-256 Original = Ziel |
|---|---|---|
| [Referenzmodell-Bericht](ECA-01-EXP-G02-F07-F02-Executable-Session-Supervisor-Reference-Model-v0.1.0.md) | F07-F02-ZIP, interner Pin | `5ff155192a664e41528a3a5caad99c942309a056a579972d4e0982223528e104` |
| [Paketinventar](ECA-01-EXP-G02-F07-F02-Source-Inventory-v0.1.0.sha256) | F07-F02-ZIP, lokal aus dem Paket gemessen | `c302a7e9c472a32415408846fd4172eb4638e972346c936cb01dd49291f086b2` |

| Zielpfad relativ zu `research/` | Herkunft | SHA-256 Original = Ziel |
|---|---|---|
| [`reference_models/exp01_g02_f05_r02/adapter.py`](reference_models/exp01_g02_f05_r02/adapter.py) | STARTUP | `f3c5fcb14f1efd1f65f994671b611d0273c5cf74700086c52d75bc3afb5ddc4a` |
| [`reference_models/exp01_g02_f05_r02/adapter_f03b.py`](reference_models/exp01_g02_f05_r02/adapter_f03b.py) | STARTUP | `990a5f02a12b2cc27d6e1d0ea19dc88c9c1df0c0fdef15007581d825d822c641` |
| [`reference_models/exp01_g02_f05_r02/controller.py`](reference_models/exp01_g02_f05_r02/controller.py) | STARTUP | `9488e33a46a29e39a092c0bc5c23925885f508cab3c874f272da6706baf8cab4` |
| [`reference_models/exp01_g02_f05_r02/controller_f03b.py`](reference_models/exp01_g02_f05_r02/controller_f03b.py) | STARTUP | `7418cabf2784aa25b08f1235816934f0b7a9fa20c36186e8f1096ac5eff2ca43` |
| [`reference_models/exp01_g02_f05_r02/durability.py`](reference_models/exp01_g02_f05_r02/durability.py) | STARTUP | `ad9dfddada7008bfffb03330aaccd4b16d83f849b1b8fbe35b35cb7a6e717538` |
| [`reference_models/exp01_g02_f05_r02/protocol.py`](reference_models/exp01_g02_f05_r02/protocol.py) | STARTUP | `a4838e37fa34570ada84dbcd540f790fcf9c5c8ebd4cdcb48f6dde18e36120df` |
| [`reference_models/exp01_g02_f05_r02/test_f03b.py`](reference_models/exp01_g02_f05_r02/test_f03b.py) | STARTUP | `d266af7f6e47481439e0e904892f718eafcd9e4be56ef252694651dc1ee13c7b` |
| [`reference_models/exp01_g02_f05_r02/test_r02.py`](reference_models/exp01_g02_f05_r02/test_r02.py) | STARTUP | `f808dd4b0f00562ffde3b53c0539a523d48d407535091030b7f25a5bd346e981` |
| [`reference_models/exp01_g02_f05_r02/worker.py`](reference_models/exp01_g02_f05_r02/worker.py) | STARTUP | `9fc950e1f5b70a5ba43add4e242a04e47bfd5de6f49effe7a4cb8f01d1ebf4bc` |
| [`reference_models/exp01_g02_f05_r02_f01_r01/diagnostics.py`](reference_models/exp01_g02_f05_r02_f01_r01/diagnostics.py) | STARTUP | `d448a572fb2e247c0aa69588458e9ade646c19d65263624a653ce53ce5daf2ca` |
| [`reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py`](reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py) | STARTUP | `bc739159b7a2ff93d99b291b0ed2d6a486650916bbbc94b1afb4dea0fda7d080` |
| [`reference_models/exp01_g02_f05_r02_f01_r01/test_diagnostics.py`](reference_models/exp01_g02_f05_r02_f01_r01/test_diagnostics.py) | STARTUP | `b5d58d34fb65f02bbe620c3c8004e4b81223330dc9d4396d2164ce677397671d` |
| [`reference_models/exp01_g02_f07_f02/model.py`](reference_models/exp01_g02_f07_f02/model.py) | F07-F02-ZIP, interner Pin | `26d376d04703a39b6248f686148c96166c6f88a37883b8a53d3dcd74e7090faa` |
| [`reference_models/exp01_g02_f07_f02/test_model.py`](reference_models/exp01_g02_f07_f02/test_model.py) | F07-F02-ZIP, interner Pin | `3d1a4a140bab730f932ed380d274a2ba886105ae7ae58b278498d26690d2d30f` |
| [`reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01/diagnostics.py`](reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01/diagnostics.py) | R02/ORIGINAL | `29460f752b802a5d24ec92fe3ab555ea82891c052a301233582725cc0e31cd6e` |
| [`reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py`](reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py) | R02/ORIGINAL | `e30483f642083d2d6c38693504918e7d16536d112e96a63372f62a0e8de47863` |
| [`reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01/test_diagnostics.py`](reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01/test_diagnostics.py) | R02/ORIGINAL | `5e6519d599ad8d282ee8f28640fdaf73d5aaf720785543c08a03c8393f863835` |
| [`reference_models/history/exp01_g02_f05_r02/r04/before/research/reference_models/exp01_g02_f05_r02/controller.py`](reference_models/history/exp01_g02_f05_r02/r04/before/research/reference_models/exp01_g02_f05_r02/controller.py) | R04/BEFORE | `891a927f763925a48dedcce01eff7a132535cc7237b9009ef12f3f9be941d0b5` |
| [`reference_models/history/exp01_g02_f05_r02/r04/before/research/reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py`](reference_models/history/exp01_g02_f05_r02/r04/before/research/reference_models/exp01_g02_f05_r02_f01_r01/start_diagnostic.py) | R04/BEFORE | `af13fc5c58559041afb2a361f1ad0c70a976badb29e5a872f2ee9b000e53aa3a` |
| [`reference_models/history/exp01_g02_f05_r02/r04/test_r04.py`](reference_models/history/exp01_g02_f05_r02/r04/test_r04.py) | R04/FIXTURE | `6cf5339c5f552969533d2a06e1c64a8b76b22be6ddb1b2744b4e490d7801cf9a` |

| Historischer Bericht / Link zur Redaktionsfassung | Ursprung | SHA-256 Original | SHA-256 Redaktionsfassung |
|---|---|---|---|
| [F05-R02-Debian-Development-Handover-v0.1.0.md](ECA-01-EXP-G02-F05-R02-Debian-Development-Handover-v0.1.0-SBC-02-Redacted-v0.1.0.md) | MAIN | `20c5158d792f2f67738de540f2e0d28938fd34199d4b5273ff074463a2b62c45` | `5e6ac4dbb9820d52ce411881f3025bc1de7a070a8e8b83e4fc1d87a9ec2b6f25` |
| [F05-R02-F01-R01-Bounded-Inner-Launcher-Diagnostics-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F01-R01-Bounded-Inner-Launcher-Diagnostics-v0.1.0-SBC-02-Redacted-v0.1.0.md) | MAIN | `7a7babd2e13e7a4996b53b45da18fffc016166327b9ad67004d819e135084b8e` | `ec6c11b593bde086f77cd24cb21fc9c16344c6f38adf9668f92d6f9cdd6ae7bf` |
| [F05-R02-F01-R01-Inner-Learner-Startup-Diagnostics-Qualification-v0.2.0.md](ECA-01-EXP-G02-F05-R02-F01-R01-Inner-Learner-Startup-Diagnostics-Qualification-v0.2.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `9308a645437eea556411257f66b7d74b34fd84a1ad88951aeebfb31b6ecda9c3` | `c2b8afe4fd78b8eea24da942988974eebebf7888d2f08a4e06171c678f094a0d` |
| [F05-R02-F01-R02-Controlled-Inner-Learner-Startup-Qualification-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F01-R02-Controlled-Inner-Learner-Startup-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `703abca11b514e390c543b9cdd73aaacd28c9330bffde536d685a34decb34338` | `88d0f1dbc39fd444636347b9a848a795e1a50610069c2208af0047ade3c0b93c` |
| [F05-R02-F01-R03-Nested-Mount-Topology-and-Filesystem-Precondition-Analysis-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F01-R03-Nested-Mount-Topology-and-Filesystem-Precondition-Analysis-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `1d1ff719bf065e77e9797d5b1a0a524dd0cdd1bc8cfdab039c1bd892dac1e722` | `0e66e8a5383f5cbe21ba9789bed0bccaeaba0debb7c15e04d2bd66e5e1c190d9` |
| [F05-R02-F01-R04-Minimal-Mount-Topology-Correction-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F01-R04-Minimal-Mount-Topology-Correction-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `b61860f7c15d349d8f4bfb61bcc5793abc5a5530d467564aa137abacf02f6bbe` | `ac297955a6040fddbe600663ea48940dac8b4a77d98d61939e8a85cbef9b84c9` |
| [F05-R02-F01-R05-Corrected-Inner-Learner-Startup-Qualification-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F01-R05-Corrected-Inner-Learner-Startup-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `e7a36bf6d9ea37e7dd69803f618e7205f2c85cd621f4c5db1656d6a082151c1f` | `65cc00ed4cc1fbe5e534cd2bc582cc91847f523e10f293bf62ed4c35e83c84ad` |
| [F05-R02-F02-Whole-Session-Synthetic-Qualification-Plan-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F02-Whole-Session-Synthetic-Qualification-Plan-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `718472b804af99a8e826d040eb966bc3476b71d5859339c303c043a8b59e1db4` | `890e60ea0cc5f2d0566be1b8702837515f7e1c3bf39634e3a70ec7b1ca8c4f37` |
| [F05-R02-F03-B-Durable-Commit-Bound-Experience-Persistence-Implementation-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F03-B-Durable-Commit-Bound-Experience-Persistence-Implementation-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `8b0622d699a42a1331711c79fe279e82ba95d5c105e764a327da670e17387b74` | `0d63feff9b85a33653086d71a856ea64caeb1fe4859a6ba2cc36872c72b31bcc` |
| [F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.1.0.md](ECA-01-EXP-G02-F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `a5ef0dde9c061066a42404ce002985cdbb24798a170543bea51321ed2022529b` | `742c60c75ecf4c7ded74530fa8ab35948e0c83b31e04f7d43ee6e24eed63c345` |
| [F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.2.0.md](ECA-01-EXP-G02-F05-R02-F03-D-Local-Synthetic-Debian-Persistence-Qualification-v0.2.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `753d13dc35e7c2a49dbd1d1510939471ec134d3389e10f6faf3186f5033b0679` | `7af07c9e289be78a7e296dffe747c0dbcd87b915f474b0660c03699eb94ca3e6` |
| [F05-R02-Inner-Learner-Start-Failure-Analysis-v0.1.0.md](ECA-01-EXP-G02-F05-R02-Inner-Learner-Start-Failure-Analysis-v0.1.0-SBC-02-Redacted-v0.1.0.md) | MAIN | `0a64759605fd749262e549f35b183fb18248a6498bdb5dfdc5f190cb57b19885` | `d05d7e9fb64596f6516c6e9e90b6a282fbbf1fb82e1c6cfa38e8c158c5f9364b` |
| [F06-Consolidated-Readiness-and-Prospective-Owner-Decision-v0.1.0.md](ECA-01-EXP-G02-F06-Consolidated-Readiness-and-Prospective-Owner-Decision-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `75bdb4380ecb087b08410f4e5112076d69f0b762b743604c6098b21d2452f68c` | `d17558e3f29c3f9b0a1ace333813c52699ba7017ea85e8ab0b19dd5908183d05` |
| [F07-Unified-Resource-Enforcement-and-Session-Supervision-Feasibility-Assessment-v0.1.0.md](ECA-01-EXP-G02-F07-Unified-Resource-Enforcement-and-Session-Supervision-Feasibility-Assessment-v0.1.0-SBC-02-Redacted-v0.1.0.md) | STARTUP | `c9c9c4c39cab5dfeb12c5226fe5eb6ffcc476c074e4f8b8ba0dcbbb3549de2b0` | `dfcd819fbd0a4d30cfdc4a54ee8b524fc975373233f1c3d6a7d35d4925877576` |
