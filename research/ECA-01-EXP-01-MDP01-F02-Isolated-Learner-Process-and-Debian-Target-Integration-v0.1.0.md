# EXP-01-MDP01-F02 — Isolated Learner Process and Debian Target Integration v0.1.0

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

**Stand: 25.12.2026 · Umfang: feste synthetische Entwicklungstests**

| Entscheidung | Ergebnis |
|---|---|
| F02 IMPLEMENTATION | **COMPLETE** für den synthetischen Entwicklungsumfang |
| SYNTHETIC QUALIFICATION | **PASS** — F01 erneut 24/24, F02 16/16, Debian A/B/C und separater Timeout-Fall |
| DEBIAN ISOLATION INTEGRATION | **PASS** für den flachen, fest gebundenen F02-Prüfpfad |
| TARGET PERSISTENCE QUALIFICATION | **OFFEN** — lokaler synthetischer Commit, Sync, Readback und Replay nachgewiesen; keine Qualifikation eines dauerhaften Zielmounts |
| WHOLE-SESSION RESOURCE ENFORCEMENT | **OFFEN** — Einzelprozessgrenzen und begrenzte Beobachtung belegt; keine ab Geburt gebundene sitzungsweite Kernel-Ressourcendomäne |
| EXPLORATION AUTHORIZATION | **NOT AUTHORIZED** |

## Gebundene Quellen und Wiederverwendung

Mindestprofil v0.1.0, F01-Bericht und F01-Quellmanifest wurden geprüft.
Der im Bericht dokumentierte F01-PASS wurde mit der vollständigen
unveränderten Suite auf CPython 3.12.16 wiederholt. Beide Git-Trees, ihre
Inventare gegen die jeweiligen Commit-Blobs und die Vorfahrbeziehung stimmen:

| Baseline | Commit | Tree | Inventar |
|---|---|---|---:|
| SBC-01 | `f8d73886990f3ce3647ce07046fd5f5897f92c71` | `906b7d1364c4eed9a5bce6b21845c286f358d134` | 54/54 |
| SBC-02 | `a392ae13df3472d629600e30764a3b7a30107193` | `e714e613d84c3e300d627ab89ac7853d454641ee` | 40/40 |

Das [F02-Quellmanifest](reference_models/exp01_mdp01_f02/SHA256SUMS)
bindet 55 Quellen; SHA-256 des Manifests:
`323b6177e726ce5d5ee77eabed575e8c4fd29923b9d72b06bb7dc8c8d4b865bf`.
Die historischen Debian-Berichte sind quellengeprüfte Vorbefunde. Die unten
aufgeführten Kernel- und Prozessbelege stammen aus dem neuen F02-Lauf.

| Ursprung | Tatsächliche Wiederverwendung |
|---|---|
| G01-F01-R01 und G02-F01-R01 | Unveränderter Launcherbefehl (`unshare` → Bubblewrap → CPython), Seccomp-Filter, RLIMITs, Kernelprobe, selektives Runtime-Staging und ELF-Abhängigkeitsprüfung. |
| G02-F02 | READY vor Sendefreigabe, ein Rahmen, EOF und Prozessstatus; das Staging-Inventar wird aus der historischen Implementierung aufgerufen. Der F02-Reader kombiniert diesen Ablauf mit den unveränderten MDP01-F01-Frames. |
| G01-F02/G02-F03 | Historischer SQLite-Journalwriter und unveränderte F01-Commitreihenfolge mit Receipt-Gate. Der Adapter prüft den gebundenen Intent und Receipt unmittelbar vor dem neuen Prozess nochmals lesend. |
| G01-F03 | Historischer `learner.py` bytegleich, SHA-256 `f22a4218720857819b98ece9c23b0a37eeeebcede0d3fe9211cb5d31a5a2fe99`. Modell, Aktionspolicy und Lernfortschrittslogik unverändert. |
| G02-F04-A/B | Hostseitige Prozessbaumerfassung sowie in F01 vorhandene Checkpoint-Veröffentlichung und lesender Replay. F02 prüft zusätzlich pidfd-`POLLHUP`, Exitstatus, Pipe-EOF und leere Launchergruppe. |
| G02-F05-R01 | Kurzlebiger isolierter Worker pro Austausch, geprüftes Erfahrungspräfix. F02 übergibt das exakte Modell des bereits auditierten Präfixes statt die alten Updates im Worker zu wiederholen. |
| MDP01-F01 | Unveränderter Session-Controller, fester Acht-Schritt-Vektor, Byteprotokoll, unabhängige Referenzprüfung und Sync/Readback aus der vorhandenen Persistenzimplementierung. |

System-CPython 3.13.5 startet den Controller außerhalb der Sandbox; der
Learner läuft als PID 1 der inneren PID-Namespace mit CPython 3.12.16.
Es gibt keine verschachtelte R02-Sandbox. Der einmalige Bootstrap trägt
die neun Zellen des geprüften Modellstands sowie genau einen F01-Request.
Der Worker erhält Gleichverteilungsprior und feste Aktions-/Beobachtungsalphabete
durch den Modellcode, die öffentliche Beobachtung bei der Vorhersage und
das bereits gebundene Outcome erst beim Update. Er erhält keine
Umweltimplementierung, privaten Vektoren, künftigen Outcomes oder Journal-
und Receipt-Deskriptoren. Der Worker lädt das unveränderte Learner-Modul
aus einem minimalen schreibgeschützten Staging-Baum.

Die Vorhersage und externe Aktionsprüfung erfolgen vor der Freigabe des
festen Outcomes. Erst nach Controller-Commit, Sync und Receipt-Audit erhält
ein zweiter Worker den Update-Request. Er berechnet genau ein neues Update.
Der Controller akzeptiert es nach vollständigem Prozessabschluss und
exaktem Antwortvergleich; danach veröffentlicht und prüft er den
Checkpoint. Erst dann ist der nächste feste Testschritt möglich. Der
Controller bleibt alleiniger Besitzer der persistenten Belege. Fehler
sperren weitere Requests; bestätigte und teilweise geschriebene Belege
bleiben erhalten.

## Prüfmatrix

| ID | Ergebnis und Art des Nachweises |
|---|---|
| T01 | PASS — Quellen, historische Nachweise und beide Commit-Inventare lokal verifiziert. |
| T02 | PASS — real: CPython 3.13.5 außerhalb, CPython 3.12.16 als getrennte PID-1-Instanz; Host-Beobachtung mit pidfds. |
| T03 | PASS — simulierter Launcherfehler: genau ein Aufruf, HOLD, kein Outcome, keine Wiederholung oder Ausführung ohne Sandbox. Kein absichtlich defektes Kernel-Setup ausgeführt. |
| T04 | PASS — real: Außen-Canary nicht zugreifbar; isolierter read-only Root und minimales Mount-Inventar. |
| T05 | PASS — real: separater Netzwerk-Namespace, INET- und UNIX-Socket-Erzeugung mit `EPERM` verweigert; kein Verbindungsversuch. |
| T06 | PASS — real: Fork mit `EPERM` verweigert, ein Learner-Thread; gepinnter Filter erlaubt weder `clone` noch `fork`. |
| T07 | PASS — real: kein Journal-/Receipt-Mount, keine sichtbaren privaten Pfade; einzig deklarierte Pipe-FDs, Controller-Evidenz außerhalb des Mount-Baums. |
| T08 | PASS — real: B/C über begrenzte Pipes mit READY, genau einem Request, genau einem Response, EOF und Exit 0. Separater Pipe-Test mit Prozess-Stub. |
| T09 | PASS — Vertragsfixtures für nichtkanonische oder übergroße Antworten, zusätzlich echter Pipe-Überlauf mit Stub. |
| T10 | PASS — Vertragsfixtures für falsche Sitzung, Head, Sequenz, Request-Hash und Modellidentität. |
| T11 | PASS — echte Pipes mit Stub: doppelte und verspätete Antwort beziehungsweise Start verweigert. |
| T12 | PASS — integrierter Controller mit simuliertem ausbleibendem Commit: kein Update-Aufruf. |
| T13 | PASS — lokal verändertes synthetisches Receipt nach dem ersten Commit-Gate: erneut am Prozessübergang verweigert. |
| T14 | PASS — simulierte Wiederholung: kein zweiter Prozess für das Update; Receipt bleibt erhalten, kein Checkpoint veröffentlicht. |
| T15 | PASS — Prozess-Stub: unvollständige Antwort und Exit 8 sowie vollständiger Rahmen und Exit 8 verweigert. Separater simulierter Update-Abbruch bewahrt das Commit-Receipt. |
| T16 | PASS — realer isolierter Worker, der READY absichtlich zurückhält: kein Request, Timeout, beide EOFs, Waitstatus, pidfd-Reaping und leere Launchergruppe. |
| T17 | PASS — echter Pipe-Prozess, künstlich fehlender Identitäts-/Reapingbeleg: Abschluss verweigert. |
| T18 | PASS — real: acht feste Schritte und acht bytegleiche Checkpoints zur F01-Referenz, einschließlich vollständiger Modellzustände und lesender Rekonstruktion. Auch als separater Vertragstest geprüft. |
| T19 | PASS — historischer Modellcode bytegleich zu SBC-02; Arithmetikvergleich der unveränderten F01-Suite. |
| T20 | PASS — operative Start- und Resume-Aufrufe verweigert; direkte Debian-CLI ohne synthetisches Testargument Exit 2. |

F01 und F02 liefen offline mit Exit **0** (24/24 in 1,881 s bzw. 16/16 in
2,168 s). Die allgemeine Offline-Repo-Suite bestand mit **129/129**, Exit
**0**. Der gebundene Debian-Lauf hatte Exit **0**; der erwartete innere
Timeout endete mit Launcherstatus **−9** (`SIGKILL`). Die Soll-Fehler der
Vertragstests und Pipe-Stubs sind keine Kernel-Isolationsbefunde.

## Debian-Kernel, Ressourcen und Cleanup

Debian 13.7 x86-64, Linux `6.12.122+deb13-amd64`, Bubblewrap 0.12.0,
`unshare` 2.41.5. Alle 20 R01-Proben meldeten abweichende User-, Mount-,
PID-, Netzwerk-, IPC-, UTS- und cgroup-Namespaces, UID/GID 65534, leere
vererbbare, zulässige, effektive, Bounding- und Ambient-Capability-Mengen,
`NoNewPrivs=1`, Seccomp-Modus 2 und die erlaubte Umgebung. Nur FDs 0/1/2
waren sichtbar. `/`, Runtime und `/proc` waren read-only; ausschließlich
`/scratch` war als tmpfs bis 16 MiB beschreibbar. Der Worker prüfte außerdem
die exakte Mountliste, Pipes als FD-Typ und das Fehlen privater Pfade.

Das [vorab dokumentierte Prüfprofil und die exakten Kommandos](reference_models/exp01_mdp01_f02/README.md)
begrenzten die Zahl der Starts auf 20, jeweils höchstens einen aktiven
Launcherbaum. Gemessen wurden am Launcher-/Learner-Baum je Start **zwei**
Prozesse mit je einem Thread: `bwrap` und `python3.12`. `unshare` wurde
durch `exec` zum beobachteten Launcher; keine weiteren Hilfsprozesse
wurden in diesen Stichproben gesehen. Staging löste Bibliotheken vor dem
ersten Launcher seriell über die historische `ldd`-Kette auf; deren
transiente Prozessspitze wurde nicht separat gemessen. Neben dem Baum
liefen Controller und Befehls-Watchdog. Gemessen wurde die beobachtete
Prozesstopologie, keine harte Taskzahl für sämtliche Bootstrap-Phasen.

Der Controller hatte 256 MiB VA und 45 s CPU als Einzelprozessgrenzen.
Im Sandboxpfad bestätigt: 128 MiB VA, 8 s CPU, 64 KiB pro Datei, keine
Core-Dumps. Der längste reguläre Start/Austausch samt Cleanup dauerte
334 ms (aufgerundet). Der Fault wartete rund 3,060 s einschließlich
Cleanup; nach Auslösung brauchte der Cleanup rund 58 ms. Über alle Starts:
17.697 Input-Byte (maximal 1.115 pro Bootstrap), 32.053 Output-Byte
(maximal 2.068 pro Start inklusive READY/Kernelreport), null Stderr-Byte.
Die eigentlichen F01-Frames beanspruchten in B 3.234 und in C 26.043 Byte
für die Summe beider Richtungen.

Runtime: 178 Dateien; SHA-256-Inventar
`2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7`,
identisch zum gemeldeten F05-R01-Runtime-Inventar. Stage: 189 reguläre
Dateien mit 48.667.786 Byte, Inventar
`cf19dc70a5ed702a47b8fc0cbc750a4b60a47f2feebff01ba7d02fbf372eb7ec`.
Nach Stage-Cleanup blieben 201.445 Byte reguläre Evidenzdateien (inklusive
der Referenzverzeichnisse). Das ist logischer Datenumfang ohne
Dateisystemmetadaten.

Für alle 19 regulären Starts waren stdin geschlossen, stdout und stderr
bis EOF gelesen und der Launcher mit Status 0 gewartet. Der Timeout
enthielt einen gültigen Kernelbericht, noch keinen READY-Rahmen und null
gesendete Request-Bytes. Beim Timeout wurden der Learner und der Launcher
beendet; beide pidfds meldeten Reaping, beide Output-Pipes EOF und die
Launcher-Prozessgruppe war leer. Über alle Läufe wurden 40
Prozessidentitäten beim Reaping beobachtet. `closure.json` innerhalb des
F01-Sitzungsverzeichnisses ist weiterhin der simulierte F01-Vertragsbeleg;
die Linux-Feststellungen stehen getrennt in `process-NN.json`.

## Exakte Rekonstruktion und Evidenz

In B und C wurde der F01-Referenzlauf nach isoliertem Abschluss mit
derselben Bindungszeit und Sitzungsidentität in einem separaten Verzeichnis
erzeugt. Intents und alle Checkpoints wurden bytegenau verglichen. Der
Replay mit frisch geöffnetem Journal prüfte die Receipt-Reihenfolge und
rekonstruierte den vollständigen Modellzustand ab Genesis. Die Bindung
der Prozessbelege an die kanonischen F01-Requests und -Responses wurde
für alle 18 Modellaustausche erneut anhand der gespeicherten Dateien
geprüft.

| Finaler Befund | B, ein Schritt | C, acht Schritte |
|---|---|---|
| Head | `eadd72c2429e27c79cd72ec6aef62bba6c1050960355fe7f8662f2f7b202053b` | `bd9d50dbb4f41d19fb044da36be17996a532be2ae53c2039f5813ea7d4980bcc` |
| Modell-Fingerprint | `3ca4e8c38fa83266d35f89fa1ee65da958cbd1fe7d1b8b6c9bd5faccd15c9789` | `a7f969f9f803f661b700bcea69f5ea574da87fba7acb3518f4af2eb985d5b4f9` |
| Checkpoint-SHA-256 | `12702c2fa3256092cf4102b32eb34308d161c5572f400e112a9ad314cf77ff18` | `f41112a6a93b78479275d18ec5a75563a07387490089d0a8686d89f021ca9d97` |

Maßgeblicher Lauf: privater F02-Laufbeleg, `accepted.json`
SHA-256 `379ce3a8de7e6c9c210983fab2b1e67ccb061f008c9bbd560fc44689c5a85df9`.
Die zwei vorausgehenden synthetischen Entwicklungsdurchläufe
(privater F02-Laufbeleg und privater F02-Laufbeleg)
hatten ebenfalls Exit 0 und bleiben außerhalb des Repositories erhalten.

## Offene Zielsystemnachweise und Diff

Der Nachweis gilt für die feste lokale Debian-Toolchain und das gebundene
Runtime-Inventar. Der Testpfad `/tmp/opencode` lag auf `tmpfs`.
Verbleibend sind die Qualifikation eines persistenten
Zielmounts (einschließlich Platzmangel und Fehler an den Commit-/Sync-Grenzen)
sowie eine sitzungsweite, ab Start gebundene Ressourcen- und Stoppautorität.
Insbesondere fehlen harte aggregierte Prozess-, CPU- und Speicherkontingente,
eine durchgesetzte persistente Schreibquote und ein Leerheitsnachweis einer
solchen Sitzungsgruppe bei Verlust der Aufsicht. Das vorliegende Verfahren
beobachtet den festen Launcherbaum und dessen Ende.

Die abschließende Prüfung bestätigte einen unveränderten Git-Index, keine
Änderungen an getrackten Dateien, die beiden verifizierten Baselines
und die zuvor erfassten SHA-256-Werte aller 62 bereits vorhandenen
ungetrackten Dateien. Neu sind ausschließlich die Dateien unter
`research/reference_models/exp01_mdp01_f02/` und dieser Bericht.
Keine Systemkonfiguration, keine Aktivierung von K3-A oder TQ01, keine
W0-Ausführung, keine Pilot-Seeds und kein Commit, Push oder Merge.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
