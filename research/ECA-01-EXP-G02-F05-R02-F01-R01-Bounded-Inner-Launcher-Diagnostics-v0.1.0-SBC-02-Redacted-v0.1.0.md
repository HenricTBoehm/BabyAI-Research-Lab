# ECA-01 / EXP-01 – F05-R02-F01-R01 – Bounded Inner Launcher Diagnostics v0.1.0

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

**Disposition: synthetische Diagnosequalifikation PASS; isolierter Startdiagnosetest vorbereitet und nicht ausgeführt.** Genehmigt waren ausschließlich die additive Instrumentierung und feste synthetische Fehlerfälle. EXP-G02 bleibt HOLD, EXP-G03 bleibt NOT AUTHORIZED, PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.

## 1. Umfang und Quellbindung

Der [historische R02-Kandidat und seine Fehlerbelege](ECA-01-EXP-G02-F05-R02-Debian-Development-Handover-v0.1.0-SBC-02-Redacted-v0.1.0.md)
blieben unverändert. Alle fünf R02-Quelldateien und alle neun
erhaltenen Fehlerdateien wurden gegen ihre bereits dokumentierten
SHA-256-Werte abgeglichen. Der versionierte Arbeitsstand
`51f6ad2dcc3c86d94f0d5a94a0ba084987e41ff9` und die qualifizierte
ECA-01-Baseline blieben unverändert. Die in der
[Fehleranalyse](ECA-01-EXP-G02-F05-R02-Inner-Learner-Start-Failure-Analysis-v0.1.0-SBC-02-Redacted-v0.1.0.md)
offen gebliebene Ursache wurde durch diesen Auftrag nicht ermittelt.

Die drei neuen Dateien liegen ausschließlich unter
[`research/reference_models/exp01_g02_f05_r02_f01_r01`](reference_models/history/exp01_g02_f05_r02/f01-r01-v0.1.0/research/reference_models/exp01_g02_f05_r02_f01_r01).
Der vorbereitete Starter bindet den historischen R02-Controller auf
SHA-256 `891a927f763925a48dedcce01eff7a132535cc7237b9009ef12f3f9be941d0b5`
und nutzt dessen bestehende Pin-Kette für R01 und transitive
Abhängigkeiten. Die Diagnose wird separat gepinnt.

| Neue Quelle | SHA-256 |
|---|---|
| `diagnostics.py` | `29460f752b802a5d24ec92fe3ab555ea82891c052a301233582725cc0e31cd6e` |
| `start_diagnostic.py` | `e30483f642083d2d6c38693504918e7d16536d112e96a63372f62a0e8de47863` |
| `test_diagnostics.py` | `5e6519d599ad8d282ee8f28640fdaf73d5aaf720785543c08a03c8393f863835` |

## 2. Diagnosevertrag

| Phase | Befund und Evidenz |
|---|---|
| Start | Fehler vor erfolgreicher Launcher-Übergabe, einschließlich Ausnahmeart und vorhandenem `errno`. Eine bereits abgelaufene Frist startet keinen Prozess. |
| Beobachtung | Begrenzter PPid-Snapshot und pidfds. Pro Kandidat werden, soweit lesbar, PID, PPid, `NSpid`, Namespace-Links, Ergebnis des Kommandozeilenabgleichs und pidfd-Status gespeichert. Verschwundene und nicht lesbare Einträge, unpassende Kommandozeile, fehlende oder falsche `NSpid`-Bindung und beendete pidfds bleiben unterscheidbar. Nicht lesbare Daten bleiben unbekannt. |
| Readiness oder Timeout | Getrennte Beobachtungs- und Readiness-Fristen (3 s bzw. bis zu 20 s innerhalb der äußeren 120-s-Frist), Ausgabegrenze, unerwartetes stderr und ungültiger Kernelbericht. Für beobachtete Bereitschaft sind ein lebender, korrekt zugeordneter Leaf, vollständige R01-Kernelmarker und abschließendes `READY` erforderlich. Keine Learner-Anfrage wird geschrieben. |
| Beendigung / Cleanup | Der Launcher-Befund vor Cleanup unterscheidet Exitcode, Signal und noch nicht beobachtete Beendigung. Danach getrennt: angeforderte Prozessgruppen-/pidfd-Signale, Launcher-Status, beobachtete Exits und Cleanup-Fehler. Ein Cleanup-Signal wird nicht als ursprüngliche Abbruchursache gewertet. |

Stdout und stderr laufen über getrennte, nicht blockierend gelesene
Pipes. Je Strom werden höchstens **4.096 Bytes** aufbewahrt und
höchstens ein zusätzliches Byte zur Erkennung von Kappung gelesen.
Gespeichert werden die exakten verfügbaren Präfixbytes als Base64
mit Länge, Kappungs- und EOF-Kennzeichen. Der Prozessbeobachter
speichert höchstens 16 Kandidaten. Der Abschluss schließt die Pipes
nach beschränktem Lesen und kontrolliertem Cleanup. Wird nur ein
Teil beobachtet, bleibt die Evidenz entsprechend unvollständig;
Cleanup-Fehler ersetzen den primären Fehler nicht. Die private
Diagnosedatei wird exklusiv unter `/tmp/opencode` im jeweiligen
neuen Evidenzverzeichnis abgelegt und zählt gegen das vorhandene
Evidenzbudget.

## 3. Synthetische Qualifikation und Regression

Offline mit Debian-System-CPython **3.13.5**, jeweils
`/usr/bin/python3 -B -W error::ResourceWarning -m unittest -v`:

| Suite | Ergebnis | Umfang |
|---|---|---|
| Neue Diagnose-Vertragstests | **16/16 PASS**, 1,355 s, Exit 0 | Startfehler, abgelaufene Startfrist, natürliche Exit-/Signalbeendigung, PID-/Namespace-Abweichung, procfs-Fehler, Beobachtungsrace, separate Timeouts, Kappung beider Pipes, hängender Nachfahre, Readiness, Cleanup-Fehler und CLI-Sperren. |
| Unveränderte R02-Vertragstests | **15/15 PASS**, 0,459 s, Exit 0 | Synthetische Regression mit gemocktem W0-Kernel. Keine Acht-Schritt-Sitzung, keine echte Namespace-/Learner-Ausführung. |

Keine Skips oder gemeldete `ResourceWarning`. Die neuen Tests
verwenden feste lokale Hilfsprozesse oder gemockte procfs-/pidfd-
Befunde. Die Readiness-Tests mit synthetischem Leaf prüfen den
Pipe-Vertrag und null gesendete Request-Bytes; sie qualifizieren
keine echte PID-Namespace-Zuordnung.

## 4. Vorbereiteter Starttest und offene Nachweise

Der separate Einstieg `start_diagnostic.py --verify-start-diagnostic-only`
ist **vorbereitet, nicht freigegeben und nicht ausgeführt**. Er
übernimmt den R02-Host-Preflight, den privaten Staging-Snapshot,
das äußere Namespace-/seccomp-/Limit-Profil, die Host-Identitätsprüfung
und den Handshake. Für den einzelnen inneren Start verwendet er
unverändert den R01-Kommandobau, seccomp, Prozessgrenzen, Mounts,
Runtime und Worker. Der Diagnosepfad ändert den äußeren Einstieg,
nicht die Sandbox-Optionen; dieser Unterschied wird im Vertragstest
geprüft. Er erstellt kein Journal, dispatcht keine W0-Aktion und
sendet dem Learner auch nach `READY` keinen Request. Der kontrollierte
Abbruch nach beobachteter Bereitschaft ist ein Diagnoseende; er
erzeugt weder eine Supervisor-Akzeptanzdatei noch einen R02-PASS.

Offen sind der genaue historische Startfehler, die tatsächliche
innere Namespace- und procfs-Sicht auf dem Ziel sowie der erfolgreiche
Start und die Cleanup-Evidenz unter den realen verschachtelten
Isolationsbedingungen. pidfds belegen nur beobachtete Identitäten.
Ein äußerer harter Abbruch, fehlende procfs-Rechte oder ausgeschöpfter
Ausgabepuffer können die Diagnose unvollständig lassen. Die
Diagnostik liefert weder eine harte aggregierte Ressourcenquote
noch unabhängige Retention.

Keine Wiederholung der Acht-Schritt-Sitzung, keine realen W0-Übergänge,
keine Learner-Modellupdates, keine Netzwerkverbindung und keine
Pilotfreigabe. Kein Commit, Push oder Merge. SBC-01 bleibt separat.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 `HOLD-NOT-AUTHORIZED`.**
