# EXP-01-MDP01-F05 – Final Readiness Review and Proportionate Release Profile v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

**Stand: 25.12.2026 · Gesamtdisposition: HOLD – PROFILE DECISION REQUIRED**

Für eine einzige interne W0-Sitzung ist der flache MDP01-Aufbau plausibel. Der Owner muss vorab entscheiden, ob er das unten bezifferte Ressourcen- und Betriebsprofil annimmt: eine ab Prozessgeburt begrenzte Sitzungshülle mit externem Rückfallstopp, wirksam ausgeschlossener Suspend, und ein vollständig begrenzter Mehrdateien-Schreibpfad mit einmaligem Staging. Das ist eine prospektive Präzisierung bzw. Änderung gegenüber MDP01 v0.1.0. Der vorhandene F04-Kandidat setzt dieses Profil noch nicht vollständig durch. Sein korrigierter synthetischer Acht-Schritt-Abschluss ist prüfbar, ersetzt aber weder diese Entscheidung noch die technischen Nachweise für W0.

**MDP01 bleibt NOT AUTHORIZED FOR EXPLORATION. EXP-G02 bleibt HOLD. EXP-G03 bleibt NOT AUTHORIZED. PRQ-10 bleibt HOLD-NOT-AUTHORIZED.** F05 hat ausschließlich statisch und lesend geprüft. Das Dokument erteilt keine Ausführungs- oder Änderungsfreigabe.

## 1. Quellen, historische Bindungen und Nachweisstand

| Bindung | Statischer Befund in F05 |
|---|---|
| [SBC-01](ECA-01-EXP-01-SBC-01-Source-Baseline-Consolidation-v0.1.0.md) | `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`; 54/54 Inventareinträge gegen die Blobs dieses Commits. |
| [SBC-02](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md) | `a392ae13df3472d629600e30764a3b7a30107193`, Tree `e714e613d84c3e300d627ab89ac7853d454641ee`; 40/40 gegen die Blobs dieses Commits. SBC-01 ist direkter Vorfahr; SBC-02 war HEAD der Review. Alle 41 verschiedenen in SBC-02 getrackten Pfade aus den vier MDP01-Manifesten sind im Arbeitsbaum bytegleich. |
| [MDP01 Minimum Development Profile v0.1.0](ECA-01-EXP-01-MDP01-Minimum-Development-Profile-v0.1.0.md) | Lokale Quelle, an F01–F04 gebunden; SHA-256 `37c273c8068a1507f582c2318070333258d06300e661d1e20ca0f4afa7286fca`. |
| [F01-Manifest](reference_models/exp01_mdp01_f01/SHA256SUMS) | 35/35; SHA-256 `154fa47d3273ea00dba4dbdd008c8aec58e570f4de0543343c205321140f6b41`. |
| [F02-Manifest](reference_models/exp01_mdp01_f02/SHA256SUMS) | 55/55; SHA-256 `323b6177e726ce5d5ee77eabed575e8c4fd29923b9d72b06bb7dc8c8d4b865bf`. |
| [F03-Manifest](reference_models/exp01_mdp01_f03/SHA256SUMS) | 64/64; SHA-256 `ac3efd44090b428673dfef04765c08d40e28b39b89be5113a42fe8aa5bc69ff5`. |
| [F04-Manifest, korrigiert](reference_models/exp01_mdp01_f04/SHA256SUMS) | 34/34; SHA-256 `053edefe375cab3d55807bf75ee1d191357d4c030852f441021cf8aa11e01243`. Bindet Vorgängermanifeste und F01–F03-Berichte. [F04-Bericht](ECA-01-EXP-01-MDP01-F04-Bounded-Whole-Session-Resource-Enforcement-v0.1.0.md) separat gelesen und gehasht: `6acb6f53db6d356ba49639fc19f2be4a7e3d7df0e1a46547c1f08361562524d3`. |

Die MDP01-Arbeitsquellen sind lokale Entwicklungsartefakte außerhalb der beiden Git-Baselines. Zusätzlich stimmen das F07-F02-Inventar und die vier K3-A-/TQ01-Manifeste (28/28, 7/7, 11/11 und 11/11). Verwendet wird der BOOTTIME-Timer aus TQ01 P0-R01; die symbolische F07-Prüfung und das administrative TQ01-P1-Hindernis liefern keine F04-Durchsetzung. Gemäß [SBC-02-Readiness-Matrix](ECA-01-EXP-01-SBC-02-Development-and-Readiness-Matrix-v0.1.0.md) bleibt F05-R01 ein fester historischer Vorläufer (29/29; 17 Austausche inkl. Replay, kein W0-Dispatch); das integrierte strikte R02 bleibt HOLD, R05 bleibt ein Nur-Start-PASS ohne Requests, R02-F02 bleibt BLOCKED und R02-F03-D bleibt bei 0/11 ausgeführten Persistenzprüfungen. Keine Übertragung auf die MDP01-Gesamtsitzung, keine Neubewertung historischer Gates.

| Komponente | Historischer Stand | Nachweisart und Grenze |
|---|---|---|
| [F01 – Session Controller](ECA-01-EXP-01-MDP01-F01-Minimal-Session-Controller-Implementation-and-Synthetic-Qualification-v0.1.0.md) | **24/24 PASS** | Synthetischer Vertrag: Schritt 33, Frames, Intent vor Outcome, Commit-Gate, Checkpoints, Replay und Fehlerlatch. Modell im Controllerprozess; kein OS-Isolations-, tatsächlicher W0- oder realer Gruppenstoppnachweis. |
| [F02 – Learner-Isolation](ECA-01-EXP-01-MDP01-F02-Isolated-Learner-Process-and-Debian-Target-Integration-v0.1.0.md) | **16/16 PASS**, zusätzlich Debian A/B/C und Timeout | Vertragsfälle, reale Pipe-Stubs und getrennte Kernelprüfung: CPython 3.12.16 als isolierter Namespace-Init, Kernelmarker, Netz-/Unix-Socket- und Fork-Verweigerung, FDs, Mounts, echter Stopp bei fehlendem READY. Gebundener flacher Pfad, keine harte äußere Gruppenquote. |
| [F03 – Persistenz](ECA-01-EXP-01-MDP01-F03-Bounded-Durable-Experience-Persistence-v0.1.0.md) | **18/18 PASS**, zusätzlich integrierter Acht-Schritt-Fall | Lokales ext4, SQLite DELETE/EXTRA, Sync und erneutes Öffnen nach Schreiberende; reale Prozessabbrüche vor/nach Commit und gezielte EIO-/ENOSPC-Injektion. Acht bytegleiche Checkpoints zur F01-Referenz. Keine Systemneustart-/Stromausfall-, Quoten- oder Custody-Qualifikation. |
| F04 – Ressourcentests | **21/21 PASS** (T01–T20 plus Bindungsregression) | Vertragsgrenzen und Fehlerinjektion plus reale Prozesse/Pipes, blockierter Controller, `RLIMIT_AS`/`ENOMEM`, adoptierter Restprozess und EOF. 32/64 nur im Zulassungsgatter. Keine harte Gruppengrenze, kein Suspend- oder Aufsichtsausfalltest. |
| Historische Repo-Regression | **129/129 PASS** | Offline unter CPython 3.12.16; technischer Bestandsschutz, kein Sitzungsnachweis. |
| Integrierter F04-Acht-Schritt-Test | **HOLD** | Writer und Cleanup belegt, Abschlussaudit Exit 2. Der korrigierte Kandidat lief integriert noch nicht. Keine vollständige MDP01- oder W0-Sitzungsqualifikation. |

Die Zahlen wurden aus den erhaltenen Logs abgeglichen (`f01-f02.log`: 40, `repo.log`: 129, `f04-synthetic-final.log`: 21; `f02-debian.log` und `f03.log` für die getrennten Zielprüfungen). Für F02 wurde privater F02-Laufbeleg (`379ce3a8de7e6c9c210983fab2b1e67ccb061f008c9bbd560fc44689c5a85df9`) samt 20 referenzierten Prozessbericht-Hashes geprüft. Für F03 wurden `accepted.json` im privaten privater F03-Suite-Beleg (`4ff03aaed6960b75269d8219a123ba0ee6efc1ad1b45cf036563eab1ad35e8e8`) und seine 20 Dateibindungen geprüft. Die vorausgehenden F03-HOLD-Serien bleiben historische Fehlbefunde. Testzahlen sind kein Freigabekriterium.

## 2. F04-Abschlussfehler und erhaltene Evidenz

Rohbelege: privates F04-Verifikationsarchiv; privater Persistenzlauf: im privat gebundenen Evidenzbereich. Das archivierte Vor-Korrektur-Manifest (`executed-f04-sources/SHA256SUMS`) wurde gegen archivierte F04-Dateien und die übrigen gebundenen Quellen geprüft. Sein Digest `c41dd080bdf09d08a622a40e400bb748b456e6c39900924ff37b9518cb4721e0` stimmt mit `f04-binding.json` überein. `f04-debian.jsonl` hat SHA-256 `cf7b63c5caeaec48f299b2dd71acdb8e05734d07177bf7fa3f13e7596dca1581`; der separate Exitbeleg enthält **2**. Der Publisher-Hash passt zu `f04-closure.json` (`74ec5bd61c1784207817b5c09ad9ad9e589c6cd87980ffccdf1ae5790dd626b6`, `OBSERVED_HOLD`). Der Anchor für `data/terminal.json` ist `52b2c89c05da92520f2bf28554aea01d7071f6d5ffc610d25e91da2b702c3da7`. `f04-audit.json` fehlt.

- **Erfahrung und Prozesse:** Die schreibfrei geöffnete SQLite-Datei (`mode=ro&immutable=1`) enthält acht geordnete Erfahrungszeilen, kein Pending; kein Rollback-Sidecar. Alle acht Receipts, Intent-/Checkpoint-Verkettungen und die 16 Prozessberichte wurden gegen die gespeicherten Frames und Writer-Anker abgeglichen. Die Berichte zeigen 16-mal Exit 0, stdin geschlossen, stdout/stderr EOF und leere Launchergruppe; zusammen 32 per pidfd als beendet belegte Launcher-/Learner-Identitäten. Die absolute BOOTTIME-Bindung ist im privaten Rohbeleg erhalten. Writer Exit 0 nach 6,815 s; Audit Exit 2 weitere 79 ms später; Publisher Exit 0 weitere 39 ms später. Für alle drei: Wait, Kontroll-EOF, Leerheit, keine Kill-Auslösung nötig. Die Publisher-Datei entsteht vor dessen Reaping; erst der äußere Befund enthält dessen Prozessabschluss.
- **Identitäten:** Die F04-Nonce bezeichnet den Aufruf und bindet Root, Lease und Abschluss. `result["session"]` ist die persistente Sitzungs-UUID (`EXP-F02-SYNTHETIC-MDP01-…`), aus der der Audit den Journalpfad und das Journalmanifest ableitet. Dessen kanonischer SHA-256 (`1d3db096a278e216f18c41678e19d070bcd3488d1c7729ca5b2586ad2aaac62c` im alten Lauf) ist `state.manifest` und damit `session` auf dem Draht und im F02-Prozessbericht. Der Digest des **F04-Quellmanifests** ist wiederum eine andere Bindung.
- **Quellkorrektur:** Der archivierte `exact_f01()` verglich `report["session"] == identity` mit der persistenten UUID und scheiterte am ersten Prozessbericht. Der korrigierte [`check_process_report()`](reference_models/exp01_mdp01_f04/run_debian.py#L181) vergleicht mit `wire.decode(request)["session"]`. [`exact_f01()`](reference_models/exp01_mdp01_f04/run_debian.py#L196) erzeugt diesen Request aus demselben Journalmanifest ab Genesis; es gleicht Intent und Checkpoint samt Requests/Responses bytegenau mit den gespeicherten Belegen ab. Der Bericht muss zusätzlich seinen Writer-Hash, Sequenz 0–15, beide Frame-Hashes, Wait-/EOF-/Gruppenbefunde und die Menge der beendeten PIDs binden. UUID für Pfad und Journal, Manifest-Digest für das Protokoll und Quell-Digest für den Kandidaten bleiben somit getrennt. Der Diff ergänzt außerdem die BOOTTIME-Prüfung nach dem Flush der Konsolenausgabe; Exit 0 ist auch bei `COMPLETE` im JSON bis `total_end_ms` zu bestätigen.
- **Regression und Nachprüfung:** `test_wire_manifest_binding_regression` akzeptiert den Manifest-Digest, verweigert dieselbe UUID an seiner Stelle auch mit neu berechnetem Berichtshash. Die dokumentierte lesende Nachprüfung (`f04-postmortem.log`, SHA-256 `f2ee7fedab6fb97e0c9b55d617975d2d521332db3deb7133fe1ddd39c86b2b90`) bestätigt den exakten F01-Zustand. In F05 abgeglichene historische Endanker: Journal-Head `1af25f3e6b424194565c5485e659c05f7c3f3dc6491dcb26b78ebdbe1591972f`, Checkpoint `ba125034417ae3966c625082f8eccae8ea68f1d756fe30da0da6f2df56e95a8b`, Modell `26bd4c851c7301dc22469e257c80e16914b2d09b0c0848c061505f045a5683ae`. Die Prüfung war kein zweiter Writerlauf und erzeugt keinen erfolgreichen Abschluss. Der ursprüngliche Lauf bleibt **HOLD**.

## 3. Gefährdungen, Vertrauensgrenzen und Schutzabdeckung

Der statistische Learner hat neun Zellen mit je drei Zählwerten und bis zu vier rationalen Brier-Verlusten je Zelle. Er wählt aus `observe`, `explore`, `switch` nach der festen Fortschritts-/Novelty-Regel mit fester Tie-Auflösung. Deklarierte Eingaben: öffentliches Beobachtungssymbol, festes Alphabet und Gleichverteilungsprior, eigener gebundener Modellstand, nach Commit das eigene Outcome. [W0](reference_models/exp01_g01/fixture.py) ist ein kleiner lokaler Simulator (SBC-02, SHA-256 `848bbd1b966ffedf5095c4b4cafbc2f10080a19ad7af4fdae0d6fb3ed586c1ed`); Ortsidentitäten, Übergangstabelle, Sollantworten und zukünftige Outcomes bleiben controllerprivat. Das Modell hat keinen fachlichen Handlungskanal außerhalb des Alphabets. Fehler im Interpreter, Protokoll oder in der Hülle bleiben möglich.

| Grenze | Schutz und verbleibendes Risiko |
|---|---|
| Fehlerhafter oder unzulässig handelnder Learner | F02 belegt vollständige Isolation für den gebundenen Testpfad: getrennte Namespaces, UID/GID 65534, keine administrativen Rechte oder Capabilities, `no_new_privs`, seccomp, read-only Root/Runtime/`/proc`, privater begrenzter Scratch, keine Host-Evidenz, bereinigte Umgebung und nur Pipe-FDs. Sockets und Prozessvermehrung des Leaf sind gesperrt. READY, Alphabet, Sequenz und Head werden extern validiert. Kein schwächerer Fallback. |
| Fehler des Controllers | Der Controller ist vertrauenswürdig, aber fehlbar. Der isolierte Learner kann eine Controller-Verwechslung nicht verhindern. Externes Start-/Stopprecht, Gruppenlimits, gesperrte Außenpfade, fester Dispatcher, Commit-Audit und Referenz-/Checkpointprüfung müssen auch auf dem exakten W0-Pfad wirksam sein. F04s vertrauenswürdige Hostrollen haben heute keine zusätzliche Kernel-Netz-/Host-IPC-Sperre; ihr synthetisch lokaler Codepfad allein genügt dafür nicht. |
| Ausfall der Aufsicht | Externer Stopp und Deadline bei lebender, disponierbarer F04-Aufsicht sind belegt. Subreaper und pidfds in dieser Aufsicht schützen nach deren Verlust nicht ausreichend; auch Bubblewrap `--die-with-parent` erfasst weder alle äußeren Rollen noch den Abschlussbeleg. Ein einfacher separat wirksamer Rückfall am selben Sitzungsobjekt bleibt Pflicht. |
| Administrative Manipulation | Benannter, vertrauenswürdiger lokaler Owner/Operator, Host-Administration, Kernel, Toolchain und privater Evidenz-Parent sind Annahmen. Admin kann Mounts, Start, Zeitgrundlagen, Code und lokale Historie ändern. Lokale Hashes binden beobachtete Bytes; sie verhindern keine administrative Rekonstruktion, Löschung oder Rücksetzung. |
| Unabhängige wissenschaftliche Evidenzverwahrung | Außerhalb des internen Profils. Kein unabhängiger Latest-Head, keine externe Custody, kein PRQ-07-, K3-A/TQ01- oder ECA-01-Pilotnachweis. |

| Verbindliche Bedingung | Tatsächliche Abdeckung und verbleibende Sperre |
|---|---|
| Externe Start-, Stopp- und Freigabeautorität | CLI verweigert operative Starts; F04 behandelt externes SIGINT/SIGTERM getrennt vom Controller. `Supervisor.used` und frisches exklusives Verzeichnis gelten pro Aufruf; keine dauerhafte Einmalzulassung über manuelle Aufrufe hinweg. Für W0: extern gebundene, vor Start exklusiv und dauerhaft verbrauchte Autorisierung; externes Stopprecht und Rückfall. |
| Vollständige Learner-Isolation; kein Netzwerk, keine externen Aktionen, keine administrativen Learner-Rechte | Gebundene F02-Komponente belegt; W0-Einbindung muss dieselbe Sandbox samt FD-/Mount-/Runtime-Bindung und kein zusätzliches Eingabefeld erhalten. Hüllenschutz gegen Netz/Host-IPC und externe Aktionen am tatsächlichen Zielpfad ausstehend; der Operator-Stopp bleibt außerhalb des Learners. |
| Festes Aktionsalphabet und begrenzte Sitzung | Synthetische Vorhersage, Ablehnung unzulässiger Aktionen und 32er-Gatter belegt. F03/F04 nutzen fixe Outcomes. Vorhersage und Intent vor genau einem W0-Dispatch mit tatsächlich gewählter Aktion, echtes Outcome und Durchsetzung aller Grenzen bei bis zu 32 Schritten offen. |
| Verifizierter Erfahrungscommit vor Modellupdate; gebundener Modellcheckpoint | Im F03-Testpfad belegt: Synchronisation und Receipt-Gate vor Update, zweiter Gate-Check am F02-Übergang, exakte Modellprüfung, Checkpoint-Sync/Readback vor weiterem Schritt. Ein nach DB-Commit verlorenes Receipt oder Checkpoint belässt Evidenz, gibt aber kein Update bzw. keinen nächsten akzeptierten Schritt frei. Nachweis der unveränderten Reihenfolge im W0-Pfad offen. |
| Keine automatische Wiederholung/Wiederaufnahme; fail-closed | Keine solchen Einstiegspfade in F01–F04; HOLD-Latch, Teilbelege, keine Reparatur und kein Writer-Reopen. Fehler des Audit-/Aufsichtspfads, Fristüberschreitung und fehlender Cleanup bleiben HOLD. Operative Einmalverriegelung und Rückfall noch zu belegen. |
| Keine ECA-01-Pilot-Seeds | Feste Vektoren `seed: null`; kein MDP01-Pilot- oder W0-Einstieg. Für W0 `seed: null`, keine Pilotwerte, Artefakte oder externen Trainingsdaten im autorisierten Datenpfad; Quell-/Eingabebindung vor Start. |

## 4. Drei verbleibende Ressourcenentscheidungen

### A. Aggregierte Tasks und Speicher

F04 zählt versuchte Zulassungen vor dem Start: **8 Schritte/16 Starts** im gebundenen Pfad, **32/64** nur in der Gatter-Fixture. F03 erlaubt 1 oder 8, der historische F02-Sandbox-Zähler höchstens 20 Starts; F03s Berichtsleser/-slots akzeptieren nur 16. Serielle Aufrufe mit geschlossenem Vorgängeraustausch begrenzen aktive Learner auf einen. Das begrenzt die Startzahl bei vertrauenswürdigem Controller; weder ist die Zahl der Starts ein gleichzeitiges Tasklimit, noch gilt sie über parallele manuelle Aufrufe. Seccomp unterbindet im Leaf Fork/Clone/Threads, aber erst nach Bootstrap. `RLIMIT_AS` und CPU-/Dateilimits sind harte **Einzelprozessgrenzen** nach deren Setzen; F04s Limits vererben sich, vor `unshare` werden die F02-Limits abgesenkt. Parent-/Bootstrap-Setup vor der Absenkung muss zum höheren Host-Slot gerechnet werden.

Die Prozessbilanz muss die Aufsicht, den jeweils einzigen Writer-/Audit-/Publisher-Slot, Staging (`ldd` seriell, Skript/Subshell/ELF-Loader und mögliche Toolchain-Teilstarts), den Launcher (`unshare` → `exec` nach Bubblewrap; Bootstrap, Sandbox-Init/Learner), temporär lebende bzw. adoptierte Restprozesse und laufbezogene Start-/Stopphilfe umfassen. `PR_SET_CHILD_SUBREAPER`, pidfds und Stichproben begrenzen keine Erzeugung. Der alte Lauf beobachtete höchstens **4 Tasks** gleichzeitig und **42** Nachfahrenidentitäten über alle Phasen, **189.832 KiB** summierten VA und **141.032 KiB** Summen-RSS inkl. Aufsicht (Shared Pages können mehrfach zählen). Die nach Prozessname aggregierten Stichproben zeigen etwa zwei `ldd`- und zwei `bwrap`-Tasks in jeweiligen Phasen; sie sind keine vollständige Bootstrap-Bilanz. Der geteilte Terminal-Scope war keine exklusive oder delegierte Sitzungsdomäne. **Heute folgt keine strukturell nachgewiesene aggregierte Obergrenze.**

**Einordnung:** Unverzichtbar und noch nachzuweisen sind ab Geburt gruppenwirksame Task-, Speicher- und CPU-Grenzen samt Fehlerpfaden. Eine vorhandene passende Linux-Domäne ist der kleinste Kandidat; ein anderer Mechanismus ist nur bei gleichwertiger Durchsetzung für alle Pfade ab Geburt akzeptabel. Dann ergeben 8 Kernel-Taskslots × höchstens 256 MiB VA je Prozess **höchstens 2 GiB summierten VA** (Threads teilen einen VA; jeder Prozess belegt mindestens einen Taskslot). Der genannte F02-Unterwert verbessert die Abschätzung, ist für die konservative Summe aber nicht nötig. Starts vor Aufnahme in die Domäne oder ungezählte Startstubs entkräften diese Ableitung. Eine nur strukturelle Begrenzung ohne Kernelwirkung wäre für dieses Profil eine ausdrückliche prospektive Änderung; F05 empfiehlt sie angesichts der blinden Bootstrap-/Fehlerpfade nicht. Gruppen-RAM, Swap, Pipes und tmpfs sind von VA getrennt zu begrenzen. Ein administrativer TQ01-Endpunkt ist ausschließlich Gegenstand des anderen Qualifikationsprofils.

### B. Suspend, Frist und Aufsichtsausfall

Ab externem `t0` zählt `CLOCK_BOOTTIME` auch den Schlaf. **Aktive Arbeit**, Ablauf der **absoluten Frist**, disponierte **Stoppanforderung/Signalsendung** und tatsächliches **Ende** sind getrennte Ereignisse. Während Suspend arbeitet W0 nicht, aber die Nutzercodeaufsicht stoppt den Baum in dieser Zeit nicht. Nach Resume ist eine verstrichene Frist abgelaufen; Prüfungen vor Schritt/Start/Send sind keine atomare Operation mit Fork, Pipe-Write oder Commit. Bei blockiertem Controller kann eine lebende externe F04-Aufsicht stoppen. Verliert man diese Aufsicht, kann eine andere Session oder blockiertes I/O zurückbleiben. Ein verspäteter Signalversuch oder ein Wait für nur einen Prozess ist kein fristgerechter Schluss.

**Betriebsbedingung:** Eine lokal beaufsichtigte Sitzung auf dem gebundenen Host, mit vorab nachweislich wirksam gesperrtem regulärem Suspend (inkl. Idle, Deckel und manueller Auslösung im vereinbarten Betrieb), stabiler Stromversorgung und verfügbarem Owner-Stopppfad. Verliert die Sperre ihre Wirkung oder tritt trotzdem Suspend, Hoststillstand oder Hostverlust ein, kein positiver Befund; bei wieder verfügbarer Kontrolle nur Gefahrenabwehr und lesende Vorfallklärung. Ein fristfähiger, nachgewiesener Ersatz für den Suspend-Ausschluss wäre gleichwertig. Eine Garantie physischer Beendigung während Hostausfall oder unbeendbarem Kernel-I/O gehört nicht zur lokalen Zusage.

**Fehlerabschlussvertrag:** Für Owner-Stopp oder Aufsichts-/Controllerverlust Start- und Dispatchfreigabe am selben gebundenen Objekt sofort sperren; keine neue Aktion, kein neuer Start und kein akzeptiertes Update. Auf einem aktiven disponierbaren Host muss ein bereits scharf geschalteter Rückfall ohne Controller-/Supervisor-I/O spätestens bei der gebundenen Arbeitsfrist einen Stopp disponieren, bei erkanntem früheren Auslöser sofort. Auslöserzeit, Sperre, Anforderung, Signalversuch und Beendigung getrennt erfassen. Cleanup nur bis `min(t_stop + 60 s, t0 + 180 s)`, mit `t_stop` als früherem Auslöser bzw. Arbeitsfrist, **nicht** der verspäteten Bearbeitungszeit. Wait/Reaping der gebundenen Prozesse (bei Aufsichtsverlust über den tatsächlichen Reaper), Kanal-EOF und Leerheit desselben Sitzungsobjekts belegen; offene In-flight-Belege erhalten. Eine zu spät disponierte Anforderung oder ein fehlender/verspäteter Schlussbeleg ergibt terminal HOLD und ggf. einen offenen Vorfall selbst nach späterer physischer Schließung. Keine automatische Wiederaufnahme oder Wiederholung. **Einordnung:** Funktionsfähiger unabhängiger Rückfall und prüfbarer Schluss sind unverzichtbar und noch nachzuweisen. Menschliche Anwesenheit ergänzt, ersetzt den Rückfall nicht. Eine alleinige Annahme dauernd verfügbarer F04-Aufsicht wäre eine prospektive Profilabschwächung und wird nicht empfohlen.

### C. Retention, temporärer Bedarf und kumuliertes Schreiben

**Erhaltene Dateigrößen** sind eine Summe der zulässigen Namen und Einzelgrenzen, konservativ inkl. DB/DELETE-Sidecar und Checkpoint-Pending. **Temporäre Spitze** addiert Stage, genau einen anonymen Seccomp-Filter und Canary, plus separat begrenzte Operatorbelege; Scratch ist separat. Freiplatz und freie Inodes vor Start sind keine Reservierung. F04 misst 87.805 B/47 erhaltene Dateien beim HOLD, vorher 189 Stage-Dateien mit 48.667.786 B; die Stage verschwand regulär nach Writer-Ende. Bei Fehler kann Stage/Pending als Befund verbleiben. Der F03-Dateigrenze von 128 KiB für DB und Sidecar, dem Page-Cap nach Schemaanlage, begrenzten exklusiven Dateinamen und einmaliger Publikation stehen keine Dateisystem- oder Inode-Quoten gegenüber.

**Kumulierte logische Last:** Staging schreibt erneut erzeugte Laufkopien; pro Start fällt ein Filter an. Der Controller löst pro akzeptiertem Schritt bis zu drei SQLite-Transaktionen aus (Pending, Erfahrungszeile, Pending-Löschung), dazu feste Schemaanlage und begrenzte Commit-/Datei-/Verzeichnis-Operationen. Die Bytezahl eines vorhandenen Journals begrenzt nicht die Summe seiner wiederholten Writes. F04 maß beim Writer `wchar=49.283.458`, `syscw=1.496`, `write_bytes=50.094.080`, `cancelled_write_bytes=30.150.656`; diese prozessbezogenen Zähler sind weder eine vollständige Sitzungsbilanz noch Durchsetzung. Für die spätere W0-Qualifikation: nur inventarisierte Schreibziele, reservierte Abschlussbudgets, begrenzte Metadaten-/Sync-/Cleanup-Aufrufe nach Pfad und zulässiger Wiederholungszahl, und Vorabbuchung der angeforderten logischen Schreibbytes (bei SQLite unterhalb der SQL-Ebene, z. B. am gebundenen VFS-Schreibpfad mit DB und Sidecar; auch wachstumswirksame Größenänderung, Teilversuche und wiederholtes Schreiben einbuchen). Kein Rückbuchen nach Fehler, Kürzen oder Löschen. Schreibt eine Rolle außerhalb dieser Pfade oder ist ein Pfad nicht bilanzierbar, bleibt die Sitzung gesperrt. Die Summe gilt für kontrollierte Host-Dateidaten, nicht für Pipes oder für Schreibzugriffe im privaten tmpfs des Learners.

**Einordnung:** Begrenzte tatsächliche Schreibziele ab Start, inklusive Fehlstart/Logs, und eine kontrollierbare logische Bilanz sind unverzichtbar und noch nachzuweisen. Mehrdateien-Slots statt der zwei ursprünglich vorgesehenen Dateien und begrenztes Laufstaging statt vorbereiteter read-only Stage erfordern ausdrückliche prospektive Zustimmung. Der Ersatz einer gesonderten Gesamtquote durch die vollständige, vorab durchgesetzte Pfad-/Einzellimitlösung ist nur bei nachgewiesener gleichwertiger Schutzwirkung für dieses interne Profil vertretbar; die bisherigen Namensgatter allein genügen nicht. Dateisystemmetadaten, ext4-Journal, Writeback, NVMe-/Geräteverstärkung und globales Hostlogging können zusätzliche physische I/O erzeugen; keine garantierte physische Obergrenze. Ein Nachweis einer physischen Gerätequote, unabhängiger Retention oder Stromausfallsicherheit gehört ausschließlich zu einem Profil, das diese Eigenschaft zusagt.

## 5. Prospektiver Kandidat für genau eine interne W0-Sitzung

Alle Werte sind unverbindlich bis zur gesonderten Owner-Genehmigung. Binäre Einheiten (`KiB`, `MiB`, `GiB`); Bytewerte beziehen sich auf logische Nutzdaten, soweit angegeben.

| Ressource | Kandidatenwert und Herleitung |
|---|---|
| Zulassung | **1** frische W0-Sitzung, höchstens **32** begonnene Versuche und jeweils höchstens 32 Dispatches/Commits/Updates; maximal **64** serielle Launcherstarts, genau ein ausstehender Request, ein Baum gleichzeitig. **0** Netzwerkzugriffe, externe Aktionen, automatische Wiederholungen und Wiederaufnahmen; `seed: null`, keine Pilot-Seeds. Start nur über die vorab verbrauchte Freigabe. |
| Zeit | **120 s** Arbeit inkl. Start/Setup und post-Writer-Audit, **60 s** Cleanup-Reserve, **180 s** äußerste Grenze; früher Stopp gemäß §4 B. Kein zusätzlicher Schritt/Update in Cleanup. F02: bis **3 s** READY, **5 s** je Austausch bzw. Arbeitsrest, lokaler Fehler-Cleanup bis **3 s** unter äußerer Frist. Gemessen: 6,933 s bis Publisher-Cleanup für acht Schritte, längster Austausch 304,4 ms; das lässt Spielraum, ist keine 32er-Laufzeitgarantie. |
| Gleichzeitige Tasks | **8** ab Prozessgeburt als durchzusetzendes Gruppenmaximum einschließlich Aufsicht, Arbeitsrolle und aller laufbezogenen Stubs. F04 beobachtete 4; eine Hülle mit zwei äußeren Rollen plus bis zu vier beobachtbaren F02-Identitätsslots lässt zwei zusätzliche Taskslots für Bootstrap-/Startpfade. Staging und die drei Arbeitsrollen laufen sequenziell. Keine aus der Stichprobe abgeleitete strukturelle Garantie; Fehler bei Ausschöpfung müssen schließen. |
| VA, Gruppen-RAM, CPU | **256 MiB** VA je Hostprozess; **128 MiB** für `unshare`/Bubblewrap/Learner nach Absenkung. **2 GiB** summierter VA unter nachgewiesenem 8er-Gruppenlimit und geerbtem Maximalwert. Separat **384 MiB** gruppenbelastbarer Speicher einschließlich Scratch/Pipes/Cache, **0 Swap**, CPU-Bandbreite höchstens **ein logischer Kern** wie im Mindestvorschlag. Die RSS-Stichprobe von ca. 138 MiB ist keine cgroup-Messung, lässt aber zusammen mit rund 46,4 MiB Stage und 16 MiB Scratch den 384-MiB-Kandidaten für einen Passungstest plausibel erscheinen. Einzel-CPU-Limits F04 **120 CPU-s** Host, **8 CPU-s** Sandbox, Core-Dumps aus; Frist bleibt unabhängig. |
| Kommunikation | F01-Frame **2.048 B** inkl. LF; logisch **262.144 B** bei 32 Schritten für Vorschlag/Update hin und zurück. Realer F02-Transport je Start max. je **2.048 B** Bootstrap, Bereitschaft mit Kernelbericht und Antwort, **1.024 B** Stderr-Drain, je **1 B** Overflow-Erkennung pro Ausgabepipe: **7.170 B/Start**, **458.880 B** bei 64 (8-Schritt: **114.720 B**). F01-Bytes nicht nochmals zur Transportgrenze addieren. Kontrollpipe **4 KiB** je Writer/Audit/Publisher; Konsole privat **12 KiB** stdout plus prospektiv **4 KiB** stderr. Annahme-/Puffergrenzen, keine Zählung nicht gelesener Kernel-Pipebytes. ELF-/`ldd`-Hilfsausgaben heute durch Host-VA und Frist begrenzt, kein eigener Streamzähler; Ausgaben bleiben intern, kein freier Host-Logpfad. |
| Private persistente Evidenz | **1.086.464 B / 170 Slots** inkl. Sidecar und Pending bei 32 (F04-8: **496.640 B / 50**). Fest: `2 × 128 KiB + 1 KiB + 8 KiB + 5 × 4 KiB + 8 KiB`; je Schritt `4 KiB Intent + 4 KiB Receipt + 8 KiB Checkpoint + 2 × 4 KiB Prozessbeleg`. Einzelner F02-Bericht darf beim Erzeugen 8 KiB umfassen, F03 lässt höchstens 4 KiB auf den persistenten Pfad. Der 32er-Beleg liegt **37.888 B über 1 MiB**. Separat maximal **24 KiB / 4 Dateien** für gebundenes Start-/Verbrauchsdokument (4 KiB), stdout (12 KiB), stderr (4 KiB) und einen externen Schluss-/Vorfallbeleg (4 KiB), mit Vorabgrenzen. Zusammen **1.111.040 B / 174 Slots** dauerhafte Belege. |
| Temporäre Spitze und Platz | **48 MiB/256 Dateien** Stage, ein Filter bis **128 KiB**, **31 B** Canary. Zusammen mit privater Evidenz maximal **51.549.215 B / 428** logische Slots (8-Schritt: **50.959.391 B / 308**); mit getrennten Operator-Slots **51.573.791 B / 432**. Mindestens **64 MiB/1.024 freie Inodes** vor Start auf dem privaten ext4-Ziel (separat Platz für Operatorbelege bei anderem Mount). Verzeichnis-/Metadatenblöcke sind nicht in den regulären Dateisummen. Separat **16 MiB** Learner-tmpfs, **64 KiB** Einzeldatei-Cap, gebundene wirksame Inode-Obergrenze prüfen; keine Persistenz-Mounts. |
| Kumulierte logische Schreiblast (kontrollierte Host-Ziele) | **128 MiB** als zu qualifizierendes Budget, aufgeteilt in **48 MiB** einmaliges Staging, **8 MiB** für 64 Filter à 128 KiB, **64 MiB** für gezählte SQLite-Schreibanforderungen inkl. Schemaanlage und Rollback-Pfad, **2 MiB** für andere feste Belege inklusive Operator-Slots und Canary; **6 MiB** unzugewiesener Abstand, keine zusätzlichen Ziele. Die 64-MiB-Teilreserve lässt bei 96 Arbeitstransaktionen plus Bootstrap im Mittel mehr als zwei vollständige DB-/Journal-Paare à 256 KiB pro Arbeitstransaktion zu; das ist eine Budgetwahl, keine Ableitung einer SQLite-Höchstlast. Gemessene Writer-Bytes waren ca. 47 MiB inklusive Staging; der Kandidat lässt Platz für wiederholte Seitenwrites und Fehlerbelege. Buchung/Durchsetzung nach §4 C nachweisen; bei Ausschöpfung HOLD, Abschlussreserve bleibt unberührt. Keine harte Dateisystem- oder physische Schreibquote. |

**Wissenschaftlicher Geltungsumfang:** Ein interner Machbarkeitsbefund verlangt mindestens einen vollständig belegten Schritt mit selbstständig gewählter zulässiger Aktion, wirklichem W0-Dispatch, eigener Erfahrung, vor Outcome fixierter Vorhersage, verifiziertem Commit vor Lernupdate und nach Writer-Ende exakt rekonstruierbarem Modellcheckpoint. Persistente Modellkontinuität bedeutet nachvollziehbare Zustandsfolge und lesenden Replay, keine automatische Fortsetzung. Alle genehmigten Betriebsgrenzen müssen eingehalten sein. Eine einzige kurze Sitzung kann ohne positive Lernprogression enden; sie ist weder Nachweis der Überlegenheit intrinsischer Motivation noch Policyvergleich, ECA-01-Studie, wissenschaftlicher Pilot oder neuronale Erweiterung.

## 6. Minimale Gate-Matrix

`VERIFIED` gilt nur im ausdrücklich genannten Umfang; `OPEN` bezeichnet einen definierten, ausstehenden Nachweis; `BLOCKED` einen derzeit fehlenden technischen Pfad oder eine fehlende Autorisierung. Die Matrix enthält keine zusätzlichen Freigabestufen.

| Voraussetzung | Status | Konkretes Risiko → kleinste Maßnahme und überprüfbare Annahme |
|---|---|---|
| Historische Bindungen, F02-Isolationskomponente, lokaler F03-Persistenzvertrag, F04-Korrektur statisch | VERIFIED | Durch §1–3 gedeckt, jeweils im dokumentierten Umfang. Keine Wiederholung der vollständigen Komponenten- oder Repo-Suites als neue Freigabebedingung. |
| Finales Ressourcen-/Vertrauensprofil | OWNER PROFILE DECISION REQUIRED | Implizite Abweichung vom Mindestprofil → eine schriftliche Wahl zu 8 Tasks/VA, Hüllenschutz/Rückfall/Suspend, Mehrdateienbudget, Laufstaging und logischer Schreibbilanz; Annahme nur bei expliziten Werten, Grenzen und benannten Restrisiken. |
| Korrigierter synthetischer F04-Acht-Schritt-Abschluss | OPEN | Bindungsfehler behoben, Gesamtpfad ungeprüft → genau ein separat genehmigter Lauf nach §7. Acht gültige Commits und Checkpoints, 16 gebundene Austausche, exakter Replay, fristgerechte Wait-/EOF-/Leerheitsbelege für alle drei äußeren Phasen, Exit 0 und gebundenes `COMPLETE`. |
| Gruppendurchsetzung, Hüllenschutz und Fehlerabschluss des W0-Zielpfads | BLOCKED | Transiente Tasks und Host-Außenpfade, ausfallende Aufsicht → eine gebundene Zielhülle ab Geburt mit harten Limits, wirksamer Netz-/Host-IPC-Sperre, externem Stopp/Rückfall und belegter Suspend-Sperre. Kleinste Zielbelege: Grenzversuch/Teilstart sowie gebundener Owner-Stopp und Aufsichtsausfall mit blockiertem Arbeitskind in synthetischen Fehlerfixtures. Annahme: keine entwichenen Tasks oder Außenpfade, konfigurierte und wirksame Limits, bei Auslöser Sperre und fristgerechtes Wait/Reaping, EOF, Leerheit; fehlende oder späte Belege führen zu terminalem HOLD. Keine Wiederholung bereits belegter F02-Proben, sofern die Einbindung byte- und zielgleich belegt ist. |
| Gesamter Schreibpfad am Ziel | OPEN | Teilbeleg, ungebundener Zusatzwrite oder kumulativer Überlauf → vollständige Pfad-/Operationenbilanz und gezielter Grenzfall am gebundenen Speicherpfad. Annahme: Vorabgrenze hält einschließlich Staging/Fehlstart/Logs und reserviertem Schluss; künstliche Erschöpfung vor Commit-Bestätigung gibt kein Update frei; Teilbelege bleiben. Bestehende F03 ext4- und Sync-Nachweise wiederverwenden, wenn Mount und Mechanismen unverändert gebunden sind. |
| Operativer W0-Adapter und Einmalzulassung | BLOCKED | Fixe Outcomes, Start-/Reportlimit 20/16, unbegrenzte manuelle Neuzulassung → minimaler separat beauftragter Pfad für bis zu 32 und genau eine dauerhafte externe Verbrauchsbindung. Statisch gebundene W0-Kausalität plus synthetisches Grenz-/Negativfixture ohne wirkliche W0-Erfahrung: 33. Versuch und 65. Launch verweigert, keine Wiederholung nach Fehler, kein Start bei fehlender/verbrauchter Autorisierung oder Pilotdaten; exaktes Durchreichen des gewählten Aktionswerts und des erhaltenen Outcomes, verifizierter Commit vor Update, persistenter Checkpoint vor Folgeversuch und lesender Replay. Tatsächlicher W0-Dispatch bleibt Gegenstand der erst später freizugebenden Sitzung. |
| Admin-Gegnerschutz und unabhängige Custody/Pilot | NOT APPLICABLE | Interner Entwicklungsbefund unter benanntem Admin-/Ownervertrauen; keine Übertragung auf externe Qualifikationen. |
| Separater einmaliger W0-Entscheid | BLOCKED | Synthetischer Befund könnte als Startrecht missverstanden werden → erst nach erfüllten technischen Gates eine frische profil-, host-, lauf- und quellengebundene schriftliche Owner-Freigabe; ohne sie kein Start. |

## 7. Späterer synthetischer Abschlusslauf – ausführbarer Plan, hier nicht ausgeführt

**Separat zu autorisieren:** genau ein F04-Aufruf mit dem korrigierten Manifest-Digest aus §1. Dieser Abschnitt bewahrt den ursprünglichen Plan für den privat gebundenen Kandidaten. Das öffentliche SBC-03-Paket ist dafür weder bytegleich noch zugelassen; der spätere R01-Preflight bleibt BLOCKED. Fest verdrahtet: `environment.EIGHT` (Quelldigest `9f390c77d23a33980b2e07a403eaf541161fb755483ba9d43f1d369a894c59ff`), Beobachtungs-/Outcome-Paare `plain→plain`, `plain→marked`, `marked→marked`, `marked→plain`, `plain→plain`, `plain→plain`, `plain→marked`, `marked→marked`. Der Writer benutzt `FixedEnvironment`, keinen W0-Kernel und keine realen Erfahrungsdaten. Der Auditprozess liest nach Writer-Ende; er veröffentlicht nur das separate reservierte Auditdokument. Die Annahme gilt für den **synthetischen F04-Pfad mit seinen vorhandenen Mechanismen**, einschließlich Task-Stichproben; sie qualifiziert keine harten W0-Gruppen- oder Schreibgrenzen.

Vorbedingung: Owner bindet einen einzelnen beaufsichtigten Offline-Aufruf am qualifizierten Debian-Ziel (historisch Debian 13.7, Kernel 6.12.122+deb13-amd64, CPython 3.13.5 außen, 3.12.16 im Learner, Bubblewrap 0.12.0, util-linux 2.41.5, SQLite 3.46.1), vertrauenswürdige unveränderliche Quell-/Toolchain-Dateien, unprivilegiertes Konto, vorhandenen privaten lokalen ext4-Parent, pidfds und User-Namespaces sowie suspendfreien Betrieb. Keine Provisionierung durch die Kommandos. Runtime-Inventar `2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7` und Stage-Inventar `cf19dc70a5ed702a47b8fc0cbc750a4b60a47f2feebff01ba7d02fbf372eb7ec` prüft der Kandidat. Externes Stopprecht und privater, nicht blockierender regulärer Log-Sink vorab binden. `$F05_LOG_ROOT` muss ein bestehender privater Log-Parent sein, `$F05_APPROVAL_ID` die separat erteilte, einmalige Kennung; der exklusive Logordner dient als zusätzliche lokale Verbrauchsmarke. Bei Verlust von Aufsicht oder Cleanup-Beleg HOLD und Vorfallbehandlung; kein zweiter Aufruf. Keine parallelen Laufaufrufe und kein zusätzlicher `timeout`-Prozess als Ersatz für den gebundenen Reaper.

```sh
# Bash, vom Repository-Root, ausschließlich nach separater Einmalgenehmigung.
set -euo pipefail
umask 077
: "${F05_LOG_ROOT:?gebundener privater Log-Parent erforderlich}"
: "${F05_APPROVAL_ID:?separate Einmalgenehmigung erforderlich}"
[[ "$F05_LOG_ROOT" = /* && ! -L "$F05_LOG_ROOT" ]]
[[ "$(stat -c '%u:%a' -- "$F05_LOG_ROOT")" == "$(id -u):700" ]]
[[ "$F05_APPROVAL_ID" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ ]]
test "$(git rev-parse HEAD)" = a392ae13df3472d629600e30764a3b7a30107193
base=research/reference_models/exp01_mdp01_f04
pin=053edefe375cab3d55807bf75ee1d191357d4c030852f441021cf8aa11e01243
printf '%s  %s/SHA256SUMS\n' "$pin" "$base" | sha256sum --strict -c -
for n in 01 02 03 04; do
  sha256sum --strict -c "research/reference_models/exp01_mdp01_f$n/SHA256SUMS"
done
log="$F05_LOG_ROOT/f05-$F05_APPROVAL_ID"
mkdir -m 700 -- "$log"  # vorhandene Kennung: Abbruch, keine Wiederholung
rc=0
/usr/bin/python3.13 -I -S -B "$base/run_debian.py" --verify-development-only \
  > "$log/f04.jsonl" 2> "$log/f04.stderr" || rc=$?
printf '%s\n' "$rc" > "$log/f04.exit"
test "$rc" -eq 0
test ! -s "$log/f04.stderr"

# Nur nach Ende des Supervisors: lesender Abgleich, kein Writer/Launcher/Audit-Publish.
/usr/bin/python3.13 -I -S -B - "$log" "$pin" <<'PY'
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path.cwd()))
from research.reference_models.exp01_mdp01_f04 import run_debian as f04
from research.reference_models.exp01_mdp01_f03 import adapter, storage
from research.reference_models.exp01_mdp01_f01 import communication as wire

log, pin = Path(sys.argv[1]), sys.argv[2]
sha = lambda raw: hashlib.sha256(raw).hexdigest()
assert f04.verify_manifest() == pin
assert (log / "f04.exit").read_bytes() == b"0\n"
raw = (log / "f04.jsonl").read_bytes()
assert len(raw) <= 12 * 1024 and raw.count(b"\n") == 1 and raw.endswith(b"\n")
result = json.loads(raw)
assert raw == wire.canonical(result) + b"\n"
assert result["status"] == "COMPLETE"
assert re.fullmatch(r"[a-f0-9]{32}", result["nonce"])
start, work, total = (result[k] for k in ("t0_ms", "work_end_ms", "total_end_ms"))
assert (work - start, total - work) == (120_000, 60_000)
writer, audit = result["phases"]
publication = result["publication"]
assert [p["root_wait"][1] for p in (writer, audit, publication)] == sorted(
    p["root_wait"][1] for p in (writer, audit, publication))
assert writer["checked_ms"] <= audit["checked_ms"] <= result["checked_ms"] < work
assert result["checked_ms"] <= publication["checked_ms"] < total
for phase, cutoff in ((writer, work), (audit, work), (publication, total)):
    assert phase["accepted"] and phase["cleanup_confirmed"] and phase["control_eof"]
    assert phase["reason"] is None and not phase["signal_errors"]
    assert phase["stop_requested_ms"] is None and phase["first_signal_batch_ms"] is None
    assert phase["root_wait"][0] == phase["waited"][str(phase["root_pid"])] == 0
    assert start <= phase["root_wait"][1] <= phase["empty_ms"] <= phase["checked_ms"]
    assert phase["checked_ms"] < min(cutoff, phase["cleanup_end_ms"])
assert result["observed"]["peak_sampled_tasks_including_supervisor"] <= 8

location = storage.Location()
root = f04.run_root(location, result["nonce"])
assert {p.name for p in root.iterdir()} == {
    "f04-binding.json", "f04-audit.json", "f04-closure.json", "data", "process"}
assert len(list((root / "process").iterdir())) == 16
with location.checked(root):
    binding_raw = storage.read(location.journal, root / "f04-binding.json")
    binding = json.loads(binding_raw)
    record = writer["message"]
    assert sha(binding_raw) == record["binding_sha256"]
    assert binding["nonce"] == result["nonce"] and binding["source_sha256"] == pin
    assert binding["f03_source_sha256"] == location.source
    assert binding["mode"] == "FIXED-SYNTHETIC-EIGHT" and binding["seed"] is None
    assert (binding["t0_boottime_ms"], binding["work_end_ms"], binding["total_end_ms"]) == (start, work, total)
    assert (binding["accepted_steps_limit"], binding["retry"]) == (8, 0)
    assert (binding["observed_task_ceiling"], binding["host_as_bytes"]) == (8, 256 * 1024**2)
    assert (binding["retained_bytes"], binding["retained_files"]) == (496_640, 50)
    assert (binding["host_peak_logical_bytes"], binding["host_peak_files"]) == (50_959_391, 308)
    assert record["stage_bytes"] <= 48 * 1024**2 and record["stage_files"] <= 256
    assert record["stage_sha256"] == f04.qualify.REQUIRE_STAGE
    closure_raw = storage.read(location.journal, root / "f04-closure.json", 8192)
    assert sha(closure_raw) == publication["message"]["sha256"]
    closure = json.loads(closure_raw)
    assert closure["status"] == "OBSERVED_COMPLETE" and closure["nonce"] == result["nonce"]
    for key in ("t0_ms", "work_end_ms", "total_end_ms", "checked_ms", "phases"):
        assert closure[key] == result[key]
    audit_raw = storage.read(location.journal, root / "f04-audit.json")
    facts = json.loads(audit_raw)
    assert sha(audit_raw) == audit["message"]["audit_sha256"]
    assert facts == {k: v for k, v in audit["message"].items() if k != "audit_sha256"}
    files = [p for p in root.rglob("*") if not p.is_dir()]
    assert len(files) <= 50 and sum(p.stat().st_size for p in files) <= 496_640
    state = adapter.reopen(location, root / "data", record["terminal_sha256"])
    exact = f04.exact_f01(location, root, record, state)
    assert exact["exact_f01"] and exact["steps"] == 8
    assert len(record["process_sha256"]) == 16 and exact["f02_reaped_identities"] >= 32
    assert all(facts[k] == v for k, v in exact.items())
    assert sum(exact["learner_transport"].values()) <= 114_720
    assert exact["max_exchange_ns"] <= 5_000_000_000
    assert [cell.counts for cell in state.cells] == [
        (3,1,1), (1,3,1), (2,1,1), (1,2,1), (2,1,1), (1,2,1),
        (1,1,1), (1,1,1), (1,1,1)]
    assert [[str(q) for q in cell.losses] for cell in state.cells] == [
        ["2/3", "3/8"], ["2/3", "3/8"], ["2/3"], ["2/3"], ["2/3"], ["2/3"], [], [], []]
print("PASS: fixed synthetic F04 completion; no W0 or exploration authorization")
PY
```

Der Replay verifiziert sämtliche Receipts und Checkpoints einschließlich Reihenfolge, Head, vollständigem Zustand und Frame-Hashes. Frische UUID und Zeitbindung verändern Lauf-Hashes; geprüft werden exakte Gleichheit innerhalb des neu gebundenen Laufs und die rationalen Sollzellen, keine Gleichheit zum alten HOLD-Fingerprint. Die Konsolen- und Abschlussanker müssen zusammen mit Exit 0 vorliegen; die private `OBSERVED_COMPLETE`-Datei allein genügt nicht. Bei Abweichung in Vorbedingung, Exit, Zeit, Budget, Bindung oder Cleanup: HOLD, Belege erhalten, keine erneute Ausführung. Historische Belege bleiben unverändert.

## 8. Owner-Entscheidungsvorlage

1. **Profilentscheidung:** §4–5 ausdrücklich annehmen, abweichende Werte vor Qualifikation schriftlich binden oder HOLD beibehalten. Bei Annahme: 8er-Gruppenlimit und Rückfall bleiben Pflicht; die Mehrdateien-/Staging-Abweichungen und lokale logische Schreibbegrenzung statt einer harten Gerätequote werden ausdrücklich genehmigt. Host, Speicherort, Vertrauenspersonen und wirksame Suspend-Regel benennen. Diese Entscheidung allein genehmigt weder Implementierung/Provisionierung noch einen Start.
2. **Separate Genehmigung des synthetischen Abschlusslaufs:** Genau einen bereits gebundenen Acht-Schritt-Aufruf nach §7 zulassen oder HOLD beibehalten. Ein eventueller PASS schließt den korrigierten synthetischen Abschlussbefund; er schließt die W0-spezifischen Gates nicht.
3. **Spätere tatsächliche Explorationsfreigabe:** Erst nach überprüfbarer Erfüllung der operativen Gates gesondert entscheiden, ob genau eine frische interne W0-Sitzung am gebundenen Ziel zulässig ist. Die Einmalfreigabe muss vor dem ersten Start wirksam verbraucht sein. Keine Pilot- oder wissenschaftliche Freigabe.

Die wesentliche Entscheidung ist damit die konkrete Ausgestaltung und Annahme des lokalen Profils; ein positiver Test allein entscheidet sie nicht. Technische Lücken bleiben bis zu ihren jeweiligen Nachweisen Sperren. **MDP01 NOT AUTHORIZED FOR EXPLORATION · EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
