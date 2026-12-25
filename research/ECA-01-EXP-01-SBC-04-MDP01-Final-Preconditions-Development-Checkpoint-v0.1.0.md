# EXP-01-SBC-04 – MDP01 Final Preconditions Development Checkpoint v0.1.0

**25.12.2026 · Prospektive Entwicklungskonsolidierung · Veröffentlichung zur separaten Owner-Entscheidung vorbereitet.** Der Checkpoint enthält eine statische Veröffentlichungsfassung der seit SBC-03 entstandenen MDP01-F05-R02-/R03-Entwicklungsquellen. Die historischen Befunde bleiben unverändert. Es gab keine neue technische oder operative Qualifikation.

**Synthetischer Abschlusslauf: BLOCKED · MDP01 NOT AUTHORIZED FOR EXPLORATION · EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**

## 1. Verifizierter Ausgangsstand

| Referenz | Commit | Tree | Historisches Quellinventar |
|---|---|---|---:|
| SBC-01 | `f8d73886990f3ce3647ce07046fd5f5897f92c71` | `906b7d1364c4eed9a5bce6b21845c286f358d134` | 54/54 |
| SBC-02 | `a392ae13df3472d629600e30764a3b7a30107193` | `e714e613d84c3e300d627ab89ac7853d454641ee` | 40/40 |
| SBC-03 | `8da85aec24f23af465e12bf9c15a178a7f558289` | `1f54fda57abf62f0b801fa7d4100093f043ddffd` | 92/92 |

Jeweils erster Parent: SBC-03 → SBC-02 → SBC-01. Inventare wurden gegen die Git-Blobs ihres jeweiligen Bezugscommits geprüft. In SBC-03 stimmen außerdem das historische F05-Quellinventar (31/31) und das F07-F02-Inventar (3/3).

| Paketmanifest | Historischer Originalstand | SBC-03-Veröffentlichungsstand |
|---|---:|---:|
| K3-A | 28/28 | 17/17 |
| TQ01 | 7/7 | 7/7 |
| TQ01-P0 | 11/11 | 11/11 |
| TQ01-P0-R01 | 11/11 | 11/11 |
| MDP01-F01 | 35/35 | 35/35 |
| MDP01-F02 | 55/55 | 55/55 |
| MDP01-F03 | 64/64 | 64/64 |
| MDP01-F04, korrigierter Stand | 34/34 | 34/34 |

Die Originalmanifeste wurden gegen die lokalen gebundenen Originaldateien geprüft, die Veröffentlichungsmanifeste gegen den SBC-03-Tree. Manifestdigests beider historischen Fassungen sind im [SBC-03-Bericht](ECA-01-EXP-01-SBC-03-Prospective-MDP01-Development-Checkpoint-v0.1.0.md) getrennt belegt. Der R02-Eingangsworktree stimmte für alle 271 Bestandsblobs und Git-Dateimodi mit SBC-03 überein. Das R02-Originalmanifest bindet 7/7 Dateien; sein Digest, der Digest des R02-Originalberichts und der Digest der R03-Quellprobe stimmen mit den Angaben im R03-Originalbericht.

## 2. Veröffentlichungsumfang und Grenzen

Die [Positivliste](ECA-01-EXP-01-SBC-04-Positive-File-List-v0.1.0.txt) enthält repository-relative Pfade. Das [SHA-256-Quellinventar](ECA-01-EXP-01-SBC-04-Source-Inventory-v0.1.0.sha256) bindet jede Addition einschließlich Positivliste und [Readiness-Matrix](ECA-01-EXP-01-SBC-04-Development-and-Readiness-Matrix-v0.1.0.md), mit Ausnahme seiner selbst. Das R02-Paketmanifest bindet ausschließlich die R02-Veröffentlichungsbytes. Die Originalmanifeste und die Originallogik wurden nicht umgebunden.

Die beiden Berichte sind redaktionell gekürzt. Das R02-README wurde als Paketübersicht neu gefasst. Die Python-Quellen liegen als gekennzeichnete `.py.txt`-Lesefassungen vor; die konkreten Logpfad- und Sitzplatzwerte sind aus den betreffenden Quellen entfernt. Generische System- und Programmschnittstellen, synthetische Fixtures und historische Quellpins dokumentieren den damaligen Stand. Es gibt keinen neuen Ausführungspfad, keine übertragene private Zielbindung und keine Einmalzulassung.

Private Originalfassungen, Rohprotokolle, Belegorte, Benutzer-/Geräte-/Laufkennungen, Netzwerkadressen, Zugangsdaten, Datenbanken, Receipts und Laufzeitartefakte gehören nicht zur Veröffentlichung. **Fehlende Quellen:** Für R03 wurden kein eigenständiges README, kein ursprüngliches Paketmanifest und keine eigenen automatisierten Testmodule gefunden; vorhanden sind Bericht und Prüfprobe. Das Rohtranskript der irrtümlich begonnenen R02-Repo-Regression ist laut R03 in den zugeordneten Belegen nicht verfügbar. Exakter Umfang, vollständiger Kindprozessabschluss und mögliche Fixture-Schreibwirkungen sind dadurch unbelegt. Fehlende Originale wurden nicht rekonstruiert.

## 3. Statische Abnahme und Owner-Entscheidung

Im isolierten Git-Prüfindex auf SBC-03 wurden 271/271 Bestandsblobs und Git-Dateimodi gegen den Basistree abgeglichen. Der Prüf-Diff besteht ausschließlich aus Additionen und entspricht exakt der Positivliste. Das Inventar bindet die Veröffentlichungsbytes und Prüfindex-Blobs vollständig bis auf die dokumentierte Selbstausnahme; auch die Inventardatei wurde byteweise mit dem Index verglichen. Die Git-Whitespace-Prüfung war ohne Befund. Redaktionelle Sichtprüfung und statische Prüfung der Additionen ergaben keine privaten Evidenzdaten. Die historischen Status und Freigabegrenzen blieben unverändert.

Zur separaten Owner-Entscheidung steht ausschließlich dieser geprüfte additive Stand für `feature/exp01-sbc04-mdp01-final-preconditions`. Der Owner bestätigt Positivliste, Digests und Zielref vor einem späteren Commit; vor einem Push ist der erwartete Remote-Stand separat abzugleichen. Der Remote-Stand wurde offline nicht abgefragt. Bei einem abweichenden Stand gilt STOP / HOLD. Diese Übergabe ist keine Genehmigung für Commit, Push, Merge, Lauf, Exploration oder Pilot.

## 4. Herkunft und Bytebindungen der Entwicklungsquellen

Die Originaldigests binden lokale Eingangsdateien. Die Veröffentlichungsdigests binden die jeweiligen redaktionellen Kopien. SHA-256 weist Bytegleichheit nach; daraus folgt keine unabhängige Verwahr- oder Autorisierungsaussage.

### Historische Originalbytes

| Herkunft: relativer Pfad im R02-Eingangsworktree | Bytes | SHA-256 des Originals | Veröffentlichungseignung |
|---|---:|---|---|
| `research/ECA-01-EXP-01-MDP01-F05-R02-Synthetic-Final-Run-Preconditions-Implementation-and-Qualification-v0.1.0.md` | 15429 | `a3f51e5ce120dad2fbeb342dce39c1c1b21d99d3ca765728ad46b0ca830e9573` | Redigierter historischer Bericht |
| `research/ECA-01-EXP-01-MDP01-F05-R03-Target-Runtime-Preconditions-Qualification-v0.1.0.md` | 27318 | `8e4ad8996a38ebca1f3b9225e3a20956a9a20a9e5422b1816b576ea848f87a1a` | Redigierter historischer Bericht |
| `research/reference_models/exp01_mdp01_f05_r02/README.md` | 8664 | `dff682f5ae3587075ef0850dd1a4d33f324b3b6c6eeda0bd15a141bdcd111eec` | Redigierte Paketübersicht ohne Kommandos |
| `research/reference_models/exp01_mdp01_f05_r02/SHA256SUMS` | 883 | `10a118d92087dd41e51afd0968deb79a6ed1285c7dd469f3a95a8e58e6bbaf6e` | Manifest ausschließlich für die veröffentlichten R02-Bytes |
| `research/reference_models/exp01_mdp01_f05_r02/bindings.py` | 13799 | `dcc1609e656dd1bc3e51722fc60e6dc0f00bcee0d525b1e48cbcf5b21774121e` | Lesefassung; privater Logpfad entfernt |
| `research/reference_models/exp01_mdp01_f05_r02/inhibitor.py` | 6904 | `8a6415fbd7231cdb5a39cab4d110e6bf1d6b7a110b3bf1545604cb31a98d3199` | Quelltext unter Lesefassungshinweis unverändert |
| `research/reference_models/exp01_mdp01_f05_r02/launcher.py` | 14886 | `f74c1b9c730f937a6b3933bc4a05bb067ba8bc0c7f7ee782500f34b3f0263db3` | Lesefassung; konkrete Sitzplatzbindung entfernt |
| `research/reference_models/exp01_mdp01_f05_r02/supervision.py` | 12103 | `38b41402a8f0d9020787d8dc7273353fd24ce78497b2ef53ebc8852ce838858e` | Quelltext unter Lesefassungshinweis unverändert |
| `research/reference_models/exp01_mdp01_f05_r02/test_bindings.py` | 7263 | `b7b427f1e57cac8a98c6bfb4a6401f6d60a418f8612ef5a30a17266af3ac0d47` | Quelltext unter Lesefassungshinweis unverändert |
| `research/reference_models/exp01_mdp01_f05_r02/test_supervision.py` | 10236 | `fbff8ffefd8ebe8da2852027fbcfc960223ff987253d7ff078781e91373ab14a` | Quelltext unter Lesefassungshinweis unverändert |
| `research/reference_models/exp01_mdp01_f05_r03/check_inhibitor.py` | 3849 | `0cc0fd930bcd4a934a205ca9816197d24726a19de589f6a63383bc247a03f54a` | Quelltext unter Lesefassungshinweis unverändert |

### Veröffentlichungsbytes der Entwicklungsquellen

| Veröffentlichungsdatei | Bytes | SHA-256 der Veröffentlichungsfassung |
|---|---:|---|
| [`research/ECA-01-EXP-01-MDP01-F05-R02-Synthetic-Final-Run-Preconditions-Implementation-and-Qualification-v0.1.0.md`](ECA-01-EXP-01-MDP01-F05-R02-Synthetic-Final-Run-Preconditions-Implementation-and-Qualification-v0.1.0.md) | 15113 | `66cabde77221df2224efe26349c3fcbfd9f4c7323f9dd762fe5e99d4961161dd` |
| [`research/ECA-01-EXP-01-MDP01-F05-R03-Target-Runtime-Preconditions-Qualification-v0.1.0.md`](ECA-01-EXP-01-MDP01-F05-R03-Target-Runtime-Preconditions-Qualification-v0.1.0.md) | 19883 | `a86ced3aa932c755f1ef90808194f42953ee1c234e7628fc07fbb4e5a10b9d49` |
| [`research/reference_models/exp01_mdp01_f05_r02/README.md`](reference_models/exp01_mdp01_f05_r02/README.md) | 1479 | `2ceda678d1338e564be6c4a6e320bc221d1b1a8d0afab0fe9ad429f81dd6863c` |
| [`research/reference_models/exp01_mdp01_f05_r02/SHA256SUMS`](reference_models/exp01_mdp01_f05_r02/SHA256SUMS) | 907 | `91a5a461f0e39032fd59c8283353073fb98416cc0f150d712f7407d0e9e8622e` |
| [`research/reference_models/exp01_mdp01_f05_r02/bindings.py.txt`](reference_models/exp01_mdp01_f05_r02/bindings.py.txt) | 13871 | `617cb6d2aa605169e6e7e700e6a062080708723052438dac3219578e48dab32e` |
| [`research/reference_models/exp01_mdp01_f05_r02/inhibitor.py.txt`](reference_models/exp01_mdp01_f05_r02/inhibitor.py.txt) | 7012 | `6005fcdd362f3bb9e4a7c7e4f3c361416d994705533cd5fe0ac080763a7a8488` |
| [`research/reference_models/exp01_mdp01_f05_r02/launcher.py.txt`](reference_models/exp01_mdp01_f05_r02/launcher.py.txt) | 15022 | `9677bd1c502a14d856c7461b8bb7c22ee18b917590fdf4f761dd9c93cd784c3f` |
| [`research/reference_models/exp01_mdp01_f05_r02/supervision.py.txt`](reference_models/exp01_mdp01_f05_r02/supervision.py.txt) | 12211 | `38433d61ee7ce635559559267cc1b0fdbc5f30d000d48ca5c2242b81d273c02d` |
| [`research/reference_models/exp01_mdp01_f05_r02/test_bindings.py.txt`](reference_models/exp01_mdp01_f05_r02/test_bindings.py.txt) | 7371 | `964409dc9beead66a533d78fead1ac73966cbbd375f95a7b3a7129a8a09d2f2c` |
| [`research/reference_models/exp01_mdp01_f05_r02/test_supervision.py.txt`](reference_models/exp01_mdp01_f05_r02/test_supervision.py.txt) | 10344 | `a65f79c5c7dc9572cbcc241dbefb956b2248860ed0243543b0e6d50e8410166d` |
| [`research/reference_models/exp01_mdp01_f05_r03/check_inhibitor.py.txt`](reference_models/exp01_mdp01_f05_r03/check_inhibitor.py.txt) | 3957 | `0eb54f35a8a1081a0e369b5616ddd613bec96b391e9323f21c27d54c54d4ff5f` |

Die Positivliste umfasst **15 Additionen** (11 Entwicklungsdateien und 4 Checkpointdateien).
