# EXP-01-MDP01-F04 – Bounded Whole-Session Resource Enforcement v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

| Abschlussentscheidung | Befund |
|---|---|
| F04 IMPLEMENTATION | **PARTIAL** – additive Aufsicht, Gatter und Budgetverwaltung implementiert; harte Gesamtquoten, Ausfallrückfall und Zielnachweis des korrigierten Gesamtpfads offen. |
| SYNTHETIC QUALIFICATION | **PARTIAL** – T01–T20 plus Bindungsregression **21/21**; einmaliger integrierter Debian-Test **HOLD**. |
| TIME AND STEP ENFORCEMENT | **PARTIAL** – absolute Fristen und unabhängiger Stopp praktisch geprüft; keine Dispatchgarantie bei Suspend/Aufsichtsausfall, 32 nur am Zulassungsgatter. |
| PROCESS AND MEMORY ENFORCEMENT | **PARTIAL** – Einzelprozesslimits, serielle Learner-Starts und Stopp bei beobachteter Tasküberschreitung; keine nachgewiesene aggregierte Obergrenze. |
| EVIDENCE BUDGET ENFORCEMENT | **PARTIAL** – Vorabreservierung und Pfad-/Dateigrenzen; keine harte Quote, kein nachgewiesenes kumuliertes Schreiblimit. |
| CLEANUP QUALIFICATION | **PARTIAL** – Writer, Read-only-Audit und Publisher gereapt; 16 F02-Abschlüsse nachträglich gebunden. Keine garantierte Schließung bei Verlust der Aufsicht oder nicht unterbrechbarem Host-I/O. |
| WHOLE-SESSION RESOURCE ENFORCEMENT | **PARTIAL** |
| MDP01 READINESS REVIEW | Gesondert ausstehend |
| EXPLORATION AUTHORIZATION | **NOT AUTHORIZED** |

Der einzig gestartete F04-Acht-Schritt-Writer lieferte auf Debian acht
dauerhafte Schritte. Der Auditprozess lehnte den Abschluss wegen eines
F04-Bindungsfehlers ab. Die Ursache ist korrigiert und durch eine Regression
abgedeckt. Die Prüfung der erhaltenen Daten bestätigte anschließend lesend
die exakte F01-Übereinstimmung. Der ursprüngliche Lauf bleibt **HOLD**.

## 1. Quellen und historische Bindungen

- **SBC-01** `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree
  `906b7d1364c4eed9a5bce6b21845c286f358d134`, **54/54** Inventarblobs;
  **SBC-02** `a392ae13df3472d629600e30764a3b7a30107193`, Tree
  `e714e613d84c3e300d627ab89ac7853d454641ee`, **40/40**. F01s Prüfung
  bestätigte die Commit-Abstammung und verglich die gebundenen Laufquellen
  bytegenau mit SBC-02. Die Prüfung wurde am Ende wiederholt.
- **MDP01 Minimum Development Profile v0.1.0**, F01–F03 und ihre
  SHA-256-Manifeste: geprüft und unverändert. Offline erneut **24/24**
  F01, **16/16** F02, reale F02-Proben A/B/C und Timeout-Fall, **18/18**
  F03-Persistenzfälle und der zu dessen unveränderter Regression gehörige
  Acht-Schritt-Fall. Repo-Regression **129/129** mit CPython 3.12.16.
- **EXP-G02-F05-R01 Bounded Multi-Step Integration** und Zielbericht:
  Quellenbindung und historische Zielangaben geprüft; der dortige
  29/29-Befund bei festen Tripeln ist kein neuer F04-Test und beweist
  keine sitzungsweite Ressourcenquote.
- **F07/K3-A/TQ01**: lokale F07- und K3-A/TQ01-Manifeste einschließlich
  der vorhandenen gebundenen Artefakte verifiziert. Wiederverwendet wird
  der Boottime-Timer aus TQ01 P0-R01. F07-F02 ist ein symbolisches Modell;
  die historischen administrativen Bereitstellungs-/Rückfallbefunde in
  P1 bleiben **BLOCKED**. Die K3-A-Vier-Task-Grenze und die historischen
  F03-D-Ressourcenwerte sind keine F04-Nachweise.

Die F04-Dateien und Abhängigkeiten sind in
[`SHA256SUMS`](reference_models/exp01_mdp01_f04/SHA256SUMS) gebunden.
Die exakte ausgeführte Vor-Korrektur-Quellfassung und ihr Manifest wurden
außerhalb des Repos aufbewahrt. Ihr Manifest-Digest
`c41dd080bdf09d08a622a40e400bb748b456e6c39900924ff37b9518cb4721e0`
steht auch im unveränderten Laufbeleg.

## 2. Profil zur Owner-Entscheidung

| Ressource | Kandidat und Herleitung |
|---|---|
| Sitzungen und Aktionen | **1** frischer Writer pro Supervisor-Aufruf, **32** begonnene Schritte, **0** automatische Wiederholungen und Wiederaufnahmen, **0** externe Aktionen/Netzzugriffe. Der einzige Zieltest ist auf **8** Schritte und **16** F02-Starts festgelegt. F03 akzeptiert nur 1 oder 8, der historische F02-Sandbox-Launcher höchstens 20 Starts. Für 32 isolierte Schritte wäre ein gesondert qualifizierter Adapterpfad erforderlich. |
| Zeit | **120 s** Arbeit, **60 s** Cleanup, **180 s** Maximum. Bei frühem Stopp endet die Reserve am früheren Zeitpunkt aus `t_stop + 60 s` und `t0 + 180 s`. F02: **3 s** bis READY, höchstens **5 s** je Austausch, bis **3 s** lokales Fehler-Cleanup unter der äußeren Frist. |
| Prozesse und Threads | **1** Learner-/Launcherbaum gleichzeitig; Kandidat **8 Tasks** einschließlich Supervisor. Supervisor und Controller je ein Thread; F02 beobachtet höchstens vier Launcher-/Learner-Identitäten pro Austausch, je einen Thread. Startphase: `unshare` wechselt per Exec zu Bubblewrap, das je nach Phase Launcher-/Bootstrap-Rollen und PID-1-Learner umfasst. Staging davor: serielle `ldd`-Aufrufe auf gepinnte ELF-Dateien; Interpreter, Subshell für Kommandosubstitution und Loader sind mitzuzählen. Reserve von **2 Tasks** über der bisherigen F02-Planung mit bis zu sechs inklusive Außenrollen. Der Read-only-Nachprüfer und der Publisher ersetzen den Controller sequenziell im selben Slot. Kein eigener Logger, Timerprozess oder externer `timeout` im F04-Zieltest. |
| Adressraum / CPU | **256 MiB VA**, **120 CPU-s** pro Hostprozess, geerbt von Controller, Nachprüfung, Publisher und Staging-Helfern; Core-Dumps aus. F02 setzt vor `unshare` **128 MiB VA**, **8 CPU-s**, **64 KiB pro Datei**, keine Dumps; die Limits werden vererbt. **2 GiB** summierter VA wären bei tatsächlich durchgesetzten acht Slots à höchstens 256 MiB eine konservative Rechengrenze. Sie sind hier nicht nachgewiesen. VA ist kein Gruppen-RAM-/Swap-Limit; dafür liegt noch kein qualifizierter Kandidat auf Grundlage einer dedizierten Messdomäne vor. |
| Kommunikation | **64** serielle F02-Prozessstarts für 32 Schritte; kein zweiter ausstehender Request. Pro Start je **2.048 B** Bootstrap, Bereitschaft und Antwort, **1.024 B** Stderr-Drain, außerdem höchstens **1 B** Überlauferkennung je Ausgabepipe. Somit **458.880 B** maximal vom F02-Transport behandelte Bytes (Acht-Schritt-Test **114.720 B**). F01s logisches Hin/Rück-Budget bleibt **262.144 B** bei 32 Schritten. F04: je **4 KiB** für Writer-, Audit- und Publisher-Kontrollmessage, einschließlich Framing; separat höchstens **12 KiB** für den JSON-Konsolenbefund. Die Bytegrenzen sind Behandlungs- und Puffergrenzen; Kernel-Pipepuffer und nicht angenommene Schreibversuche zählen nicht als gelesene Frames. Die festen Host-`ldd`-Ausgaben unterliegen dem Host-Speicherlimit und der äußeren Frist, keinem separaten Stream-Bytezähler. |
| Private persistente Evidenz | **496.640 B / 50 Datei-Slots** bei 8 Schritten; rechnerisch **1.086.464 B / 170 Slots** bei 32. Fest: DB und DELETE-Journal je **128 KiB**, Binding **1 KiB**, Checkpoint-Pending **8 KiB**, fünf Dokumente je **4 KiB** (F03-Session/SQLite/Terminal, F04-Binding/Audit), F04-Abschluss **8 KiB**. Je Schritt **24 KiB**: Intent 4, Receipt 4, Checkpoint 8, zwei F02-Prozessberichte je 4 KiB. Der Rechnung liegt ein zulässiges Maximum gleichzeitig vorhandener Namen zugrunde, einschließlich Teilbelegen und Sidecar; der Pending-Hardlink ist konservativ gesondert eingerechnet. |
| Temporärer Host-Spitzenbedarf | Zusätzliche **48 MiB / 256 Stage-Dateien**, ein anonymer Filter bis **128 KiB** und der feste **31-B-Canary**. Damit **50.959.391 B / 308 Slots** bei 8 oder rechnerisch **51.549.215 B / 428 Slots** bei 32, zuzüglich des getrennt begrenzten externen Konsolenlogs. Vor Writerstart mindestens **64 MiB** frei und **1.024 Inodes**. Verzeichnis-/Metadaten und physische Dateisystemblöcke sind keine Datei-Slots dieser Rechnung; freie Inodes werden gesondert vorgeprüft, nicht reserviert. Im Learner zusätzlich private **16 MiB tmpfs**; kein Persistenz-Mount. |

Die acht Tasks sind Kandidat und Reaktionsgrenze, **keine harte** Linux-Quote.
Ein F04-Aufruf ist einmalig; gegen mehrere parallele manuelle Aufrufe gibt es
keinen hostweiten Sitzungszähler. Ein späterer Owner-Start muss daher auf
genau eine gebundene Sitzung beschränkt werden.

## 3. Durchsetzung und offene Nachweise

**Zeit und Stopp.** `t0` ist ein externer `CLOCK_BOOTTIME`-Zeitpunkt vor
Lauf-ID, Limits, Writerstart, Staging und sitzungsbezogenem I/O. Die Aufsicht
armiert absolute Linux-Timer und prüft unabhängig vom Journal. Das F04-Gatter
prüft vor Schritt, vor F02-Start und am vorhandenen F02-Sendegatter;
`CLOCK_BOOTTIME` zählt Suspend-Dauer. Die Nutzercode-Aufsicht weckt das
System nicht. Nach Resume ist eine verstrichene Frist bereits abgelaufen;
ein zeitgerechter Signaldispatch während Suspend oder unter ausbleibendem
Scheduling ist nicht nachgewiesen. Die Zeitprüfung und insbesondere
`fork`/Pipe-Write sind keine atomare Kernel-Operation. In laufende
Speichervorgänge kann SIGKILL nur so weit eingreifen, wie der Kernel den
Prozess beendet; ein bereits dauerhaftes Präfix bleibt erhalten.
Stoppanforderung, Signalsendeversuch, beobachteter Waitstatus,
EOF/Leerheit, Abschlussnachweis und Prüfstatus sind getrennte Befunde.
Eine überschrittene Abschlussfrist bleibt HOLD, auch bei späterem Exit.
Der aufrufende Prozess muss Exit 0 und die vollständige JSON-Ausgabe
zusammen prüfen. Ein blockierter oder verlorener äußerer Log-Sink kann
die Ausgabe oder den Exit verzögern; zu diesem Zeitpunkt ist kein
eigenes Arbeitskind mehr in einem erfolgreichen Abschluss offen.

**Prozessdomäne.** Die Aufsicht ist Linux-Subreaper und bindet Kinder und
beobachtete Nachfahren an pidfds. F02 startet eigene Prozessgruppen und
prüft Launcher- und Learneridentitäten, HUP/Reaping, Gruppenleerheit und
alle drei Pipeschließungen. Der äußere Stopp nutzt nur identifizierte
eigene Prozesse; er kann auch adoptierte Nachfahren aus einer separaten
Session erfassen. Der erfolgreiche äußere Nachweis verlangt Wait,
pidfd-Schließung, keine verbleibenden eigenen Kinder (`ECHILD`) und
Kontrollpipe-EOF unter derselben Aufsicht. Deadline und EOF der
Abschlusspublikation werden ebenfalls extern geprüft.

Der gepinnte Learner kann durch Seccomp weder fork/clone noch Threads
erzeugen; F02 prüft außerdem seine Namespace- und Netzgrenzen. Serielle
Aufrufe, der fehlende Nebenarbeiter und das Fehlerlatch begrenzen die
Startpfade des vertrauenswürdigen Controllers. `/proc`-Stichproben können
kurzlebige Tasks und Threads in Loader-, Toolchain- und
Bubblewrap-Teilstarts übersehen. Eine vollständige strukturelle
Taskobergrenze einschließlich aller Bootstrap- und Fehlerpfade bleibt
**OPEN**. Der kontrollierte Ziellauf nutzte einen geteilten Terminal-Scope ohne exklusive Ressourcendomäne. Es wurden weder der Scope noch andere cgroups verändert.
Eine harte sitzungsweite Task-/RAM-Grenze und ein unabhängiger Rückfallstopp
bei Verlust der Aufsicht sind **OPEN**. Controller, Supervisor, lokale
Toolchain und Eigentümer des Evidenzpfads sind vertrauenswürdig; für die
Hostrollen besteht keine zusätzliche Kernel-Netz-/IPC-Sperre.

**Schreiben und Fehlerabschluss.** Nur der Controller besitzt den
F03-Writer. F03 bleibt bei SQLite `DELETE`/`EXTRA`, `temp_store=MEMORY`,
ohne WAL/SHM/ATTACH und ohne Busy-Retry. DB-Page-Cap und RLIMIT_FSIZE
wirken neben Namens-/Größengattern. F03 reserviert Stage-Dateien vor dem
Kopieren, F04 reserviert das Budget einschließlich Abschluss vor
Verzeichnisanlage; Erfolg verlangt Readback. I/O-Fehler, fehlende
Commitbestätigung oder fehlender Checkpoint sperren weitere Updates;
ein Ereignis nach SQLite-Commit kann eine dauerhaft geschriebene Zeile
ohne akzeptierten Modellstand hinterlassen. Auf Fehler gibt es HOLD,
höchstens eine Abschlussveröffentlichung und keine Reparatur, keinen
Retry und kein Löschen von Evidenz. Wenn ein hart getöteter Writer Stage
oder Pending hinterlässt, bleiben sie als Befund erhalten. Ein fehlender
Cleanup-Nachweis oder fehlende Abschlussdatei bleibt HOLD.

Die geplante Byteobergrenze begrenzt belegbare logische Dateigrößen auf
den kontrollierten Pfaden. Sie setzt keine Dateisystemquote. Kumulative
Schreiblast kann durch wiederholte SQLite-Seiten-/Journalwrites,
Sync-/Metadatenoperationen sowie ext4 und den Blocklayer größer sein.
`/proc/self/io` dient als Messung; ein harter kumulativer Schreib- oder
physischer Spitzenbeleg ist **OPEN**.

## 4. F04-Entwicklungsprüfungen

| ID | Ergebnis und Methode |
|---|---|
| T01 | PASS – 8 Zulassungen/16 Starts im festen synthetischen Budget, realer Supervisor-Exit mit Abschluss. |
| T02 | PASS – F03-Ein-Schritt-Fixture auf ext4; Grenzversuch sperrt, akzeptiertes Präfix bleibt. |
| T03 | PASS – 32 Zulassungen/64 Slots in der Gatter-Fixture; 33. Versuch und Folge-Start verweigert. |
| T04 | PASS – abgelaufene BOOTTIME-Fixture, null Anfragen/Starts. Kein tatsächlicher Suspend. |
| T05 | PASS – realer Pipe-Request nach READY, anschließend blockiert; äußerer Stopp und Reaping. |
| T06 | PASS – eigener blockierter Controller-Testprozess wird unabhängig gestoppt. |
| T07 | PASS – kontrollierter Worker-Exit 8, unvollständiger Austausch verweigert. |
| T08 | PASS – zwei kurzlebige Testkinder, real beobachtete Überschreitung löst Stopp aus; keine Kernel-Quote behauptet. |
| T09 | PASS – reales `ENOMEM` bei nicht berührtem 96-MiB-`mmap` unter 64-MiB-RLIMIT_AS. |
| T10 | PASS – übergroßer Bootstrap vor Start verweigert, echte übergroße READY-Ausgabe abgewiesen. |
| T11 | PASS – ungenügende Reservierung verweigert; übergroßer Intent erreicht ext4 nicht. |
| T12 | PASS – injiziertes `ENOSPC` auf Receipt-Pfad; DB-Präfix und Teilbeleg bleiben, kein Update. |
| T13 | PASS – injizierter Fehler vor Checkpoint-Link; Commit bleibt, Checkpoint-Pending bleibt, kein akzeptierter Folgeschritt. |
| T14 | PASS – injizierter Commitfehler; weitere Schritte und Modellupdates bei HOLD verweigert. |
| T15 | PASS – realer Restnachfahre mit `setsid()` wird adoptiert, gestoppt und gereapt. |
| T16 | PASS – reales Wait, pidfd-Beobachtung und Kontroll-EOF. |
| T17 | PASS – fehlender EOF-Nachweis injiziert, trotz Exit 0 HOLD. |
| T18 | PASS – kurze reale Gesamtfrist bei blockierter Abschlussveröffentlichung; keine fristgerechte Annahme. |
| T19 | PASS – verbrauchter Supervisor und F03-Resume verweigert. |
| T20 | PASS – operativer Aufruf und CLI `--w0` verweigert. |
| Zusatz | PASS – F02-Prozessbericht wird an den Manifest-Digest im Request gebunden; eine UUID an dessen Stelle wird verweigert. |

## 5. Einmaliger integrierter Debian-Lauf

Debian **13.7**, Kernel **6.12.122+deb13-amd64**, Bubblewrap **0.12.0**,
CPython **3.13.5** als Host und gepinnter **3.12.16**-Learner. Zielablage:
lokales ext4 auf dem privat gebundenen Blockgerät, überprüfter F03-Parent mit Modus `0700`.

| Messung | Beobachtung |
|---|---|
| `t0`, Arbeitsende und Gesamtende (absolute BOOTTIME-ms) | Absolute Werte sind im privaten Laufbeleg gebunden. Writer-Wait/EOF nach **6.815 s**, Audit weitere **79 ms**, Publisher weitere **39 ms**; Abschlussbeobachtung insgesamt **6.933 s**. |
| Prozess- und Pipeabschluss | Writer Exit **0**, Audit Exit **2**, Publisher Exit **0**; alle drei gereapt, mit EOF und äußerem Leerheitsnachweis. Der Auditfehler benötigte kein Kill-Signal. **16/16** F02-Berichte belegen Exit 0, stdin geschlossen, beide EOFs, leere Gruppen und **32** gereapte Launcher-/Learner-Identitäten. |
| Sampling/-zeit | Spitzenstichprobe **4 Tasks** inkl. Aufsicht, **42** beobachtete Nachfahrenidentitäten über alle Phasen. Summenstichprobe VA **189.832 KiB**, RSS **141.032 KiB** (kann Shared Pages mehrfach zählen). Writer-`wait4`: max. RSS **59.656 KiB**, **6.101 ms** User-/ **859 ms** Systemzeit, einschließlich gewarteter Nachfahren nach Linux-Rechnung. Keine Garantie für Spitzen zwischen Stichproben. |
| Laufkommunikation | **15.764 B** an F02-Prozesse gesendet, **27.189 B** stdout und **0 B** stderr gelesen; längster Austausch rund **304,4 ms**. |
| Persistenz und Staging | **189** Stage-Dateien, **48.667.786 B** logische Stage-Daten, Staging nach Writer-Exit entfernt. Nach dem Abschluss **87.805 B / 47** erhaltene Dateien, darunter **2.879 B** Abschlussbeleg. Kein F04-Auditdokument veröffentlicht, F03-Terminalbeleg vorhanden. Writer-`/proc/self/io`: `wchar=49283458`, `syscw=1496`, `write_bytes=50094080`, `cancelled_write_bytes=30150656`; keine Messung der gesamten physischen Schreiblast. |
| Commit und Rekonstruktion | Nach Writer-Exit: acht Journalzeilen, acht exakt geprüfte Receipts, keine ausstehende Transaktion oder Sidecar; alle acht Intent- und Checkpoint-Dateien bytegleich zur F01-Referenzrechnung. Terminaler Checkpoint `ba125034417ae3966c625082f8eccae8ea68f1d756fe30da0da6f2df56e95a8b`, Endmodell `26bd4c851c7301dc22469e257c80e16914b2d09b0c0848c061505f045a5683ae`. Die 16 Prozessberichte wurden lesend an die gespeicherten Frames gebunden. |

Der Auditfehler war ein Vergleich der Drahtidentität (Manifest-Digest) mit
der persistenten Sitzungs-UUID. Keiner der 16 Prozessberichte war dadurch
falsch; der neue Vergleich bindet an die tatsächlich erzeugte F01-Anfrage.
Die obige Rekonstruktion nutzt ausschließlich die vorhandenen und über
Terminal- sowie Abschlussanker geprüften Belege. Sie startet keinen
zweiten Writer und macht aus Exit 2 keinen PASS. Der korrigierte
integrierte Startpfad wurde nicht erneut ausgeführt.

Rohprotokolle, ursprüngliche F04-Quellen und lesende Nachprüfung:
privates F04-Verifikationsarchiv. Persistenter F04-Beleg:
im privat gebundenen Evidenzbereich.
Beide bleiben außerhalb von Git.

## 6. Owner-Entscheidung

Der Kandidat **1 / 32 / 120 + 60 / 180** mit den zusätzlichen Grenzen aus
Abschnitt 2 kann getrennt beurteilt werden. Für eine spätere Freigabe mit
harter Gesamtdurchsetzung fehlen die exklusive Durchsetzung ab
Prozessgeburt, ein Rückfall beim Verlust der Aufsicht, ein
Suspend-/Scheduling-Nachweis sowie ein Ende-zu-Ende-Nachweis des
korrigierten Zielpfads. Die rechnerische Evidenzgrenze für 32 liegt um
**37.888 B** über dem 1-MiB-Profilvorschlag; Owner-Entscheidung: den
F03/F02-Belegpfad in dieser Größe zulassen oder ein kompakteres Profil
separat qualifizieren. Eine kleinere Festplattenquote oder ein
Gruppen-RAM-Limit kann aus den Messwerten allein nicht übernommen werden.

Eine dedizierte Kernel-Domäne bzw. ein externer Ausfallrückfall wäre eine
Änderung des bisherigen Ressourcen- und Betriebsprofils. Eine Annahme
allein unter dem vereinfachten Vertrauensmodell würde die offenen
Garantien für Gesamtprozesszahl, Aggregatspeicher, Host-Außenwirkung und
fristgebundenen Stopp ausdrücklich unbewiesen lassen. Dieser Bericht
erteilt keine dieser Freigaben.

**EXP-G02 bleibt HOLD · EXP-G03 bleibt NOT AUTHORIZED · PRQ-10 bleibt HOLD-NOT-AUTHORIZED.**
