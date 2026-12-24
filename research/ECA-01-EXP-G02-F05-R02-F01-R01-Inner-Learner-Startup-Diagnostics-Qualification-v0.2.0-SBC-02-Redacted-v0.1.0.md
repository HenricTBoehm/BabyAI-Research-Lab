# EXP-G02-F05-R02-F01-R01 — Inner Learner Startup Diagnostics

**SBC-02-Redaktionsfassung v0.1.0.** Historischer Bericht; [Originalbindung und Änderungen](ECA-01-EXP-01-SBC-02-Prospective-Development-Consolidation-v0.1.0.md).

Implementierungs- und Qualifikationsbericht v0.2.0.
**Synthetische Diagnosequalifikation: PASS. Realer innerer Start: OPEN.**
Der historische Startfehler bleibt ungeklärt; es gibt keinen R02-Zielsystem-PASS.

## 1. Baseline und Herkunft

Entwicklungsworktree `BabyAI-Research-Lab-R02-Startup`, Branch
`feature/exp-g02-f05-r02-inner-startup-diagnostics`, Repository
`BabyAI-Research-Lab`. Die lokal vorhandene Historie im Bundle
bestätigt die Bindung an Commit `f8d73886990f3ce3647ce07046fd5f5897f92c71`
und Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`. Alle 54 Einträge des
[SBC-01-Quellinventars](ECA-01-EXP-01-SBC-01-Source-Inventory-v0.1.0.sha256)
wurden gegen die gebundenen Git-Blobs und die Arbeitsdateien geprüft.
Der im R02-Controller gepinnte F05-R01-Controller stimmt ebenfalls exakt.

Der lokale Ursprung ist der bisherige Arbeitsbaum von
`BabyAI-Research-Lab` auf `51f6ad2dcc3c86d94f0d5a94a0ba084987e41ff9`.
Ein privater, SHA-256-inventarisierter Snapshot enthält die acht
Kandidatendateien, die drei ursprünglichen Berichte und neun historische
Teilbelege (21.389 Bytes). Alle acht Python-Quellen und die neun
Teilbelege stimmten mit den bereits in den lokalen Berichten
dokumentierten Hashes überein. Für die drei Berichte selbst wurden
Snapshot-Hashes erfasst. Der alte Journalbeleg wurde nur als Datei
verglichen; ein Journal wurde nicht geöffnet. Alte Berichte und
Rohbelege bleiben außerhalb des Entwicklungsworktrees.

| Unverändert übernommene Datei in `exp01_g02_f05_r02/` | SHA-256 |
|---|---|
| `adapter.py` | `f3c5fcb14f1efd1f65f994671b611d0273c5cf74700086c52d75bc3afb5ddc4a` |
| `controller.py` | `891a927f763925a48dedcce01eff7a132535cc7237b9009ef12f3f9be941d0b5` |
| `protocol.py` | `a4838e37fa34570ada84dbcd540f790fcf9c5c8ebd4cdcb48f6dde18e36120df` |
| `test_r02.py` | `f808dd4b0f00562ffde3b53c0539a523d48d407535091030b7f25a5bd346e981` |
| `worker.py` | `9fc950e1f5b70a5ba43add4e242a04e47bfd5de6f49effe7a4cb8f01d1ebf4bc` |

| Datei in `exp01_g02_f05_r02_f01_r01/` | Historischer SHA-256 | Qualifizierter SHA-256 |
|---|---|---|
| `diagnostics.py` | `29460f752b802a5d24ec92fe3ab555ea82891c052a301233582725cc0e31cd6e` | `d448a572fb2e247c0aa69588458e9ade646c19d65263624a653ce53ce5daf2ca` |
| `start_diagnostic.py` | `e30483f642083d2d6c38693504918e7d16536d112e96a63372f62a0e8de47863` | `af13fc5c58559041afb2a361f1ad0c70a976badb29e5a872f2ee9b000e53aa3a` |
| `test_diagnostics.py` | `5e6519d599ad8d282ee8f28640fdaf73d5aaf720785543c08a03c8393f863835` | `b5d58d34fb65f02bbe620c3c8004e4b81223330dc9d4396d2164ce677397671d` |

## 2. Implementierung

Der separate Diagnosepfad erhält den bestehenden Launcher-Aufruf, die
Namespace-, seccomp-, Mount- und Ressourcenprofile sowie den Host-Handshake
unverändert. Er versucht höchstens einen Start und sendet null Request-Bytes.
Ein Startfehler vor der Launcher-Übergabe, ein natürlicher Launcher-Exit
oder ein Signal und ein erst durch Cleanup erzwungener Exit erscheinen
getrennt. Ereignisse erhalten eine Sequenznummer und Nanosekunden relativ
zum Start der monotonen Uhr. Race-Evidenz wird separat vom primären Befund
festgehalten und belegt für sich keine Ursache.

Die Diagnose speichert für stdout und stderr je bis zu 4.096 Präfixbytes
als Base64 mit Kappungs- und EOF-Kennzeichen. Der Zustand vor Cleanup und
der endgültige Zustand sind getrennt. Beobachtung (bis zu 3 s) und
Readiness (danach bis zu 20 s) liegen innerhalb der äußeren Startfrist;
der lokale Cleanup wartet bis zu 3 s. Ein `Popen`-Aufruf, der nicht
zurückkehrt, benötigt weiterhin den äußeren Watchdog. Für höchstens
16 Prozesskandidaten werden verfügbare PID/PPid-, Startzeit-, NSpid-,
Namespace- und pidfd-Befunde festgehalten. Ein Leaf benötigt die erwartete
Kommandozeile, eine stabile PID-Bindung und PID 1 in einer vom Beobachter
verschiedenen PID-Namespace. Fehlender Zugriff, verschwundene Kandidaten
oder widersprüchliche Zuordnungen werden nicht als Readiness gewertet.

`waitid` erfasst die ursprüngliche Launcher-Beendigung ohne Reaping.
Dadurch kann der Cleanup auch nach vorzeitigem Launcher-Exit die noch
gebundene Prozessgruppe signalisieren. Er signalisiert beobachtete
Restprozesse über pidfd, reapt den Launcher und prüft, soweit
nachweisbar, deren Exit und das Ende der Pipes. Der vorbereitete
Host-Pfad prüft den beobachteten äußeren Namespace-Init auch dann, wenn
der äußere Launcher schon beendet ist. Fehler und unvollständige Evidenz
bleiben sichtbar; es gibt keinen automatischen Neustart oder Fallback
außerhalb der Isolation.

## 3. Synthetische Qualifikation

CPython 3.13.5, offline im separaten Netzwerk-Namespace, im Verzeichnis
`research/reference_models/exp01_g02_f05_r02_f01_r01`:

```sh
PYTHONNOUSERSITE=1 unshare --user --map-current-user --net \
  timeout --kill-after=5s 45s /usr/bin/python3 -B \
  -W error::ResourceWarning -m unittest -v
```

| Lauf | Ergebnis | Befund |
|---|---|---|
| 1 | 20/21, Exit 1 | Der Test für einen offenen Pipe-Schreibdeskriptor nach Launcher-Exit zeigte, dass der Cleanup nach dem Reaping zu früh abschloss. |
| 2 | 21/21, Exit 0 | Der Cleanup wartet innerhalb seiner Frist zusätzlich auf Abschluss der aktiven Pipes. |
| 3 | **23/23, Exit 0**, 2,007 s | Finale Fassung, zusätzlich erfolgreiche simulierte Namespace-/pidfd-Bindung und Cleanup eines äußeren Init trotz beendetem Launcher. Keine Skips oder gemeldete `ResourceWarning`. |

Die Suite prüft feste lokale Hilfsprozesse und kontrolliert injizierte
Befunde: `Popen`-Fehler, abgelaufene Startfrist, Exit und Signal,
getrennte Pipe-Kappung, fehlerhafte Readiness, PID-Race, fehlenden
procfs-Zugriff, abweichende PID-Namespace, Beobachtungs- und
Readiness-Timeouts, Cleanup- und Capture-Fehler sowie hängende
Nachfahren. Ein erfolgreicher simulierter Start sendet keinen Request.
Die Vertragsprüfung bestätigt, dass der vorbereitete äußere Aufruf
nur Einstieg und Modus wechselt. Alle drei Laufprotokolle und Exitcodes
bleiben privat erhalten.

## 4. Offene Nachweise und prospektive Akzeptanz

Der vorbereitete echte Nur-Start-Pfad wurde nicht ausgeführt. Er erfordert
separate Freigabe und muss den unveränderten Host-Preflight bestehen.
Ein späterer Akzeptanznachweis erfordert:

1. Identitätsbindung an den lebenden inneren Namespace-Init, alle
   bestehenden R01-Kernelmarker und abschließendes `READY` innerhalb
   der Fristen; während des gesamten Starts null Request-Bytes.
2. Begrenzt erhaltene stdout-/stderr-Evidenz vor Cleanup mit eindeutigem
   Befund oder ausdrücklich fehlender Evidenz. Ein Signal aus Cleanup
   darf keine historische Startursache begründen.
3. Beendeten und gereapten Launcher, nachgewiesene Exits der beobachteten
   inneren Prozesse und des äußeren Namespace-Inits, saubere Pipe-EOFs
   und keine Cleanup-Fehler. pidfds belegen beobachtete Identitäten;
   einzelne procfs-Snapshots beweisen keine lückenlose Prozesssicht.
4. Unveränderte Quell- und Staging-Inventare, unveränderte Grenzen und
   ausschließlich den vorgesehenen privaten Diagnosebeleg. Bei
   fehlender Evidenz, Timeout oder Regelabweichung bleibt der Lauf HOLD.

Es gab keinen integrierten R02-Lauf, keine realen Umgebungsschritte,
Erfahrungscommits oder Modellaktualisierungen, keine Pilot-Seeds,
Netzwerkverbindung, Exploration oder Pilotfreigabe. Die qualifizierte
ECA-01-Baseline und alle vorhandenen SBC-01-Dateien bleiben unverändert.
Alle 137 Baseline-Pfade (einschließlich der 66 qualifizierten
ECA-01-Pfade) wurden nach den Tests in Inhalt und Git-Dateimodus
abgeglichen. Der Prüfdiff im separaten Index enthielt genau neun
additive Dateien; `git diff --cached --check` ergab Exit 0. Der
reguläre Index blieb unverändert. Kein Commit, Push oder Merge.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
