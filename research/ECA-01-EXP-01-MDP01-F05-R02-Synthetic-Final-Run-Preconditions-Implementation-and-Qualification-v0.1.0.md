# EXP-01-MDP01-F05-R02 — Synthetic Final Run Preconditions v0.1.0

> **SBC-04-Veröffentlichungsfassung (redaktionell gekürzt).** Historischer Befund; private Ziel-, Speicher- und Evidenzangaben sowie ausführbare Anleitungen sind ausgelassen. Die Fassung bindet kein Ziel und erteilt keine Freigabe.

**Stand: 25.12.2026 · Abschlusslauf: BLOCKED.** Die vier Vorbedingungen wurden implementiert und die 20 R02-Vertragsfälle bestanden. Der korrigierte synthetische F04-Abschlusslauf wurde nicht gestartet. Für eine spätere separate Freigabe fehlen der Wirksamkeitsnachweis der temporären Suspend-Sperre im vereinbarten Betrieb und die Offline-Bereitschaft des Hosts. Eine echte Einmalgenehmigung wurde weder ausgestellt noch verbraucht. Ihr Fehlen ist eine erwartete Autorisierungsbedingung.

[Statische Paketübersicht](reference_models/exp01_mdp01_f05_r02/README.md) · [Manifest der Veröffentlichungsfassung](reference_models/exp01_mdp01_f05_r02/SHA256SUMS)

## 1. Historische Bindung und Konflikt

| Referenz | Lesend verifiziert |
|---|---|
| SBC-01 `f8d73886990f3ce3647ce07046fd5f5897f92c71` | Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`; 54/54 Inventarblobs. |
| SBC-02 `a392ae13df3472d629600e30764a3b7a30107193` | Tree `e714e613d84c3e300d627ab89ac7853d454641ee`; 40/40 Inventarblobs; erster Parent SBC-01. |
| SBC-03 `8da85aec24f23af465e12bf9c15a178a7f558289` | Tree `1f54fda57abf62f0b801fa7d4100093f043ddffd`; 92/92 Inventarblobs; erster Parent SBC-02 und unverändertes HEAD der R02-Arbeitskopie. |

Der private Original-Arbeitsbaum auf SBC-02 war lokal verfügbar. Gegen seine Dateien wurden die Originalmanifeste F01–F04 mit **35/35, 55/55, 64/64 und 34/34** Einträgen geprüft. Separat stimmen dieselben Anzahlen in SBC-03 gegen dessen **Veröffentlichungsmanifeste**. F01 ist auf beiden Seiten gleich; F02 und F03 unterscheiden sich. Der konkrete Ausführungskonflikt:

| Prüfbefund | Privater Originalstand | SBC-03-Veröffentlichungsstand |
|---|---|---|
| F04 `SHA256SUMS` | `053edefe375cab3d55807bf75ee1d191357d4c030852f441021cf8aa11e01243` | `717fff7eacaee2e4339af7198146a0760933e9367843a1880b0f33433e042659` |
| F04 `run_debian.py` | `eb337eede7e55c6208106ce5cac6f989148d082e8192a986e07a9da9254f7aac` | Bytegleich. |
| F03 `storage.py` | Historisch gebundener privater Parent und konkretes Gerät. | Private Bindungswerte fehlen; `Location` verweigert ohne sie. |

Das F04-Originalmanifest bindet den korrigierten Einstieg: `check_process_report()` prüft die Sitzung gegen `wire.decode(request)["session"]`; die persistente UUID bleibt Pfad- und Journalidentität. `environment.py` stimmt mit `9f390c77d23a33980b2e07a403eaf541161fb755483ba9d43f1d369a894c59ff` überein. Das Original von F05 hat den in R01 referenzierten Digest `7e82073e810e3c35c2f290a90f6ce44d5cf789f4d20ca6cb09cf34f4261c82ae`; sein lesendes §7-Audit-Heredoc wurde statisch extrahiert und kompiliert (Digest `dbb0745ace2fb01924b3f6dc48d9a77224ebca1d24b3ead4d882896f881cf76c`), ohne es auszuführen. Der Launcher prüft den vollständigen Originalbericht, bevor er später genau dieses unveränderte Heredoc nach F04-Ende nutzen kann.

SBC-03 dient im historischen Launcher nur als Referenz. T11/T20 verweigerten den Austausch des Originalpins gegen den Veröffentlichungsdigest. Die lesende Vorprüfung bestätigte Originalquellen, Systemtools, 178 Runtime-Dateien und die gebundenen Deskriptoren. Das Stage-Inventar bleibt eine Vorbedingung des späteren Originalaufrufs. Der ursprüngliche F04-HOLD (Audit-Exit 2 laut F05) bleibt unverändert. R02 hat den Lauf nicht erneut ausgeführt und seine privaten Rohbelege nicht neu qualifiziert.

## 2. Implementierung und lokale Vorprüfung

**Begrenzte Konsolenausgabe.** Ein einthreadiger Launcher liest beide separaten Pipes gleichzeitig. Der jeweilige noch verfügbare RAM-Präfix wird vor jedem Append geprüft. Das erste zusätzliche Byte setzt HOLD, wird nie gespeichert und löst den gebundenen Stopp aus. Beim Schließen werden überzählige Daten in kleinen Blöcken verworfen. Der Live-Drain hängt nicht von einem schreibfähigen Dateisink ab. Zugelassene Präfixe werden nach Wait/EOF oder nach erschöpfter Cleanup-Frist in exklusiv bezeichneten, synchronisierten Dateien erhalten. Ein defekter Datenträger kann die Persistenz verhindern; der Verlust des Launchers vor dem Schreiben kann den RAM-Präfix vernichten. In beiden Fällen fehlt die Annahmeevidenz.

**Privater Log-Parent.** Historisch auf einem lokalen, nicht entfernbaren ext4-Datenträger vorbereitet und geprüft, getrennt vom Evidenz-Parent. Die Startminima von 64 MiB/1.024 freien Inodes waren erfüllt. Die Implementierung prüft Pfadkette und Deskriptorbindung; Arbeitsdateien entstehen exklusiv am gebundenen Deskriptor. Vorhandene Belege wurden erhalten.

**Einmalzulassung.** Die separate Owner-Entscheidung muss zur geprüften Datei, zum SBC-03-Referenzbaum, zum originalen F04-Quellstand, zur Zielumgebung, zum Fixaufruf und zum synthetischen Profil passen. Die Owner-Identität stammt aus dem separaten Freigabekanal. Exklusiver und synchronisierter Verbrauch geht dem ersten F04-Start voraus. Ein vorhandener Verbrauch sperrt auch Ersatzkennungen; Unterbrechung nach Anlage macht den Verbrauch nicht rückgängig. Geprüft wurde ausschließlich mit synthetischen Kennungen.

**Suspend und externer Stopp.** Debian 13.7 stellt ein aktives lokales logind und `freeze mem` bereit. `PreparingForSleep` war `false`. `pkcheck` für `org.freedesktop.login1.inhibit-block-sleep` lieferte auf der aktiven lokalen Sitzung Exit 0; das zeigt die Berechtigung zum Anfordern. Die gelisteten `sleep`-Einträge waren `delay`; die vorhandenen Desktop-Blocker für Deckel/Tasten belegen keinen `sleep:block`. Die Schnittstelle wurde ausschließlich lesend geprüft. R02 hat keinen Inhibitor erworben, keinen Schlaf ausgelöst und keine Energie-/systemd-Konfiguration verändert.

Der spätere Launcher muss vor Verbrauch ein temporäres `sleep:block`-FD nichtinteraktiv am lokalen Systembus erwerben. Der Vertrag bindet den FD-Besitz, dieselbe logind-Instanz, den eigenen Eintrag und den Schlafzustand. Die Prüfung wiederholt sich im Live-Loop; BOOTTIME/MONOTONIC-Abweichung ab 50 ms sperrt zusätzlich. Der FD bleibt auch über Erfassung, Schließung und Abschlussaudit offen. Die tatsächliche Wirksamkeit für Idle, Deckel und manuelle Schlafpfade einschließlich der vereinbarten Ausschlüsse privilegierter Umgehungen ist eine **Laufzeitvorbedingung**. BOOTTIME misst Suspend mit; Userspace kann währenddessen nicht stoppen. Die lokale Offline-Prüfung würde aktuell wegen aktiver Nicht-Loopback-Schnittstellen verweigern; die Schnittstellen wurden ausschließlich lesend geprüft.

Ein unabhängiges Stoppsignal wurde aus einem getrennten Prozess über den an eigenen Verbrauch, Boot und Konto gebundenen Unix-Endpunkt gesendet. Es benötigt keine schreibfähige Ablage. Das pidfd adressiert den eigenen Prozess; die äußere Aufsicht wartet und prüft beide EOFs sowie die Leerheit ihrer Subreaper-Domäne. Das Parent-Death-Signal adressiert den direkten Supervisor bei Launcher-Verlust. Der Stoppnachweis auf lebendem Host erfordert bestätigten Schluss; ein hängender oder ausgefallener Launcher/Host ist kein qualifizierter erfolgreicher Abschluss. Der operative W0-Vertrag zum von der Aufsicht unabhängigen Rückfall bleibt unberührt.

## 3. Synthetische Prüfungen

Finaler Quellstand: **8/8 Bindungsfälle** unter CPython 3.12.16 (0,892 s) und **12/12 Prozess- und Zeitfälle** unter System-CPython 3.13.5 (1,557 s), jeweils Exit 0. Der installierten Learner-Runtime 3.12.16 fehlt `_ctypes`; sie wurde nicht erweitert. Die Prüfung der neuen Prozessmechanismen erfolgte mit dem Systeminterpreter des späteren F04-Aufrufs. Die privaten Prüfbelege der Zwischenstände und der abschließenden Serien wurden erhalten. Es gab keine automatische Wiederholung.

| ID | Ergebnis | Geprüfter Befund |
|---|---|---|
| R02-T01 | PASS | Reguläre stdout-Zeile, getrenntes leeres stderr, Wait/EOF. |
| R02-T02 | PASS | Exakt 12.288 B stdout. |
| R02-T03 | PASS | 12.289. Byte verworfen; Präfix 12.288 B, TERM/HOLD, beide EOFs und Wait. |
| R02-T04 | PASS | Exakt 4.096 B stderr. |
| R02-T05 | PASS | 4.097. Byte verworfen; Präfix 4.096 B, TERM/HOLD, beide EOFs und Wait. |
| R02-T06 | PASS | Gleichzeitige Schreiber: beide exakten Präfixe vollständig getrennt. |
| R02-T07 | PASS | Blockierter Testprozess ignorierte TERM, wurde nach Frist per KILL beendet; 7 B Präfix erhalten. Separat Exit 7 als Fehler gewertet. |
| R02-T08 | PASS | Fehlend, falscher Typ oder zu offene Rechte verweigert; private Kontrolle akzeptiert. |
| R02-T09 | PASS | Symlink/umgeleiteter Pfad und vorhandene Datei verweigert; vorhandene Bytes erhalten. |
| R02-T10 | PASS | Fehlende synthetische Zulassung ohne neue Belege verweigert. |
| R02-T11 | PASS | Falscher Manifest-, Sitzungs- oder Freigabedigest sowie fremder Namensraum verweigert. |
| R02-T12 | PASS | Paralleler Verbraucher scheiterte an der exklusiven Sperre. |
| R02-T13 | PASS | Wiederverwendung und Ersatzkennung verweigert; Erstbeleg unverändert. |
| R02-T14 | PASS | Unterbrechung unmittelbar nach Anlage hinterließ einen leeren, endgültig sperrenden Verbrauchspfad. |
| R02-T15 | PASS | Fehlender Schutz verweigerte Spawn; simulierter Verlust nach Start setzte HOLD und stoppte den Prozess. |
| R02-T16 | PASS | BOOTTIME-/MONOTONIC-Zeitsprung und bereits verstrichene Arbeits-/Gesamtfrist per Fixture; kein Kind bei verspätetem Start. |
| R02-T17 | PASS | Externe Same-UID-Anfrage bei simulierter fehlender Kapazitätsabfrage; TERM, Wait, EOF/Leerheit. Zeitreihenfolge und auslösergebundenes Cleanup-Ende geprüft. |
| R02-T18 | PASS | Adoptierter `setsid`-Restprozess führte zu HOLD und wurde gereapt; fehlendes EOF und verspätete Schließung separat nicht akzeptiert. |
| R02-T19 | PASS | Echter Launcher-Einstieg verweigerte fehlende Owner-Argumente und die Testkennung; kein Spawn und kein logind-Aufruf. |
| R02-T20 | PASS | SBC-Inventare und Original-/Veröffentlichungsmanifeste unverändert geprüft; Veröffentlichungsbytes als Original abgelehnt. |

Die allgemeine Repo-Regression wurde irrtümlich begonnen und bei Erkennen älterer ECA01-Learner-/Experiment-Fixtures mit SIGTERM (Exit 143) abgebrochen. Deren bis dahin ausgeführte technische Alt-Fixtures zählen nicht zur R02-Qualifikation. Es gab keine MDP01-Learner-Sitzung, keine W0-Umgebung, keinen W0-Dispatch und keinen F04-Abschlussstart.

## 4. Ressourcenbilanz des späteren synthetischen Profils

| Ressource | F04 und zusätzlicher R02-Anteil |
|---|---|
| Aufgaben und Zeit | Acht feste Schritte, 16 serielle Learner-Starts, null Retry/Resume. F04 bis zu **8 beobachtete Tasks** inkl. seines Supervisors; R02 **1 zusätzlicher Prozess/Task, 0 zusätzliche Threads**, plus bei externem Stopp **1 kurzlebiger Stoppprozess**. Vor dem Verbrauch höchstens ein serieller Git-/Tool-/Session-Prüfprozess gleichzeitig zusätzlich zum Launcher. Der unveränderte lesende Audit läuft nach Reaping im Launcher selbst; kein weiterer Worker, kein Inhibitor-Hilfsprozess, kein `timeout`-Prozess. Der vorhandene Systembus/logind erhält lokale Anfragen ohne Start eines Dienstes durch R02. |
| VA und CPU | R02 und Stoppprozess je 256 MiB VA und 120 s CPU per Prozesslimit. Mit gehaltenem F04-Stichprobenwert ergibt das als Planungsgröße 9 bzw. 10 Tasks und bis zu 2,25 bzw. 2,5 GiB summierten VA; im F04-Learner gelten die geerbten 128 MiB VA. Keine harte aggregierte CPU-/RAM-/Taskgrenze. |
| Pipes, Puffer, IPC | Zwei zusätzliche Kernelpipes à 4 KiB; dauerhaft maximal 16 KiB Präfixinhalt, pro Read höchstens 4 KiB temporäre Daten plus bis zu 4 KiB Slice, kein Datei-Spool. Python-Objekt-/Allocator-, Hash-, JSON-, Audit- und libsystemd-Speicher fallen unter den Launcher-VA-Rahmen. Ein Selector, ein F04-pidfd, Log-/Run-Deskriptoren, ein temporärer Inhibitor-FD, eine lokale Busverbindung und ein abstrakter Stoppsocket. Konfigurierte Bus-Socketpuffer je Richtung 32 KiB, Stoppsockets je relevanter Richtung 8 KiB; bei AF_UNIX bestimmt der Kernel mit Sender-/Queue-Limits die tatsächliche Empfangsbelegung. Der einzige geplante Stoppauslöser sendet 8 B plus Kernel-Credentials. Keine zusätzliche feste Kernel-/Systembus-Gesamtquote. |
| Oberer Lograhmen | `f04.jsonl` **12.288 B**, `f04.stderr` **4.096 B**, `f04.exit` **16 B**, `consumed.json` **8.192 B**, `r02-result.json` **4.096 B**: maximal **28.688 B / 5 Dateien** plus ein exklusives Verbrauchsverzeichnis. Mit separat bereitgestellter Owner-Datei: **36.880 B / 6 Dateien**. Jede Datei wird exklusiv angelegt, begrenzt geschrieben und synchronisiert; keine Zwischenlogdatei. Pro Aufruf ein Parent-Sync für Verbrauch und pro R02-Logslot ein Datei- und ein Verzeichnis-Sync. Der einmalig vorbereitete private Log-Parent fällt außerhalb der Aufrufzeit an. |
| F04-Evidenz und kombinierter Rahmen | Unverändert **50.959.391 B / 308 Slots** synthetische logische Spitzensumme inkl. Stage, **496.640 B / 50 Slots** Retention. Mit separater Owner-Datei und R02-Logs: **50.996.271 B / 314 Dateislots** Spitze, **533.520 B / 56 Dateislots** erhalten; zusätzlich das R02-Verbrauchsverzeichnis. Das sind logische Slotrahmen, keine Reservierung, keine physische Quote und keine kumulierte Byteobergrenze der F04-Schreibvorgänge. |
| Fristen | Vorprüfung: 30 s Annahmefenster vor Verbrauch. Äußerer BOOTTIME-Start vor Verbrauch; äußerer Arbeitsschluss bei +120 s ist konservativ, da der innere F04-Start später liegt. Log-Sync und lesender Abschlussaudit müssen vor +180 s schließen. Bei Stopp `min(Auslöser + 60 s, t0 + 180 s)`; letzte 5 s für äußere Eskalation/Wait/EOF. Pollintervall regulär 20 ms, Logind-Prüfintervall 250 ms, zwei serielle Busabfragen mit jeweils 150 ms Timeout. Blockiertes Kernel-I/O, fehlende Leerheit oder verspätete Schließung sind HOLD. |

Die Bilanz gilt für dieses **synthetische** Profil mit F04-Task-Stichproben. Sie qualifiziert keine harten W0-Gruppenlimits, keinen W0-Schreibpfad und keinen operativen Aufsichtsausfall.

## 5. Entscheidung

| Gate | Entscheidung |
|---|---|
| BOUNDED OUTPUT | **PASS** — Echtzeitgrenzen, Überlauf-HOLD, erhaltenes Präfix, Wait/EOF in den begrenzten Prozessfixtures. |
| PRIVATE LOG ROOT | **PASS** — Vorbereitet und auf dem lokalen Ziel geprüft. |
| ONE-TIME APPROVAL CONTRACT | **PASS** — Dauerhafter Exklusivverbrauch und verweigerte Negativfälle im synthetischen Vertrag. Separate Owner-Freigabe bleibt erforderlich. |
| SUSPEND CONDITION | **Laufzeitvorbedingung** — Schnittstelle und Berechtigung lesend belegt, tatsächliche Schutzwirkung offen. |
| EXTERNAL STOP | **PASS** — Für die gebundene harmlose Prozessdomäne mit lebender äußerer Aufsicht; Stopp, Wartebeleg, Leerheit und EOF beobachtet. |
| SYNTHETIC FINAL RUN READINESS | **BLOCKED** — Laufzeitwirksamkeit der Suspend-Sperre sowie Offline-Bereitschaft des gebundenen Hosts offen. |

**MDP01 bleibt NOT AUTHORIZED FOR EXPLORATION. EXP-G02 bleibt HOLD. EXP-G03 bleibt NOT AUTHORIZED. PRQ-10 bleibt HOLD-NOT-AUTHORIZED.**
