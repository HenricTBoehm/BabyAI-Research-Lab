# ECA-01 / EXP-01 – EXP-G02-F05-R01 – Debian Target Qualification v0.1.0

**24.12.2026 · Gemeldeter Zielsystem-PASS für die feste synthetische R01-Prüfung.** Quelle ist die vom Owner übermittelte Terminalevidenz. Dieser Bericht transkribiert sie; er ist kein neuer oder unabhängiger Zielsystemaudit.

| Prüfung | Gemeldeter Befund |
|---|---|
| Debian-Laufzeiten | Controller CPython 3.13.5; isolierter Learner CPython 3.12.16 |
| Offline-Tests | **29/29 PASS**, 0,807 s, keine Skips, keine gemeldete `ResourceWarning`, Exit 0 |
| Strikte Verifikation / direkter Start | Exit 0 / erwartete Verweigerung mit Exit 2 |
| Fortschritt | 8 Versuche, 8 Commits, 8 Checkpoints |
| Isolierte Austausche | 17: 8 Vorschläge, 8 Updates durch Präfix-Rekonstruktion, 1 frischer finaler Replay |
| Prozess- und Watchdog-Evidenz | 34 beobachtete Prozessidentitäten beendet; externer Watchdog meldete Abschluss |
| Retained Bytes | 35.078 vor der Supervisor-Akzeptanzdatei |

| Evidenz | Gemeldetes SHA-256 |
|---|---|
| Manifest | `52effefb4f4405a362fe46680085369313116ab7c8ea8d11cca13484ea0a10cb` |
| Journal-Head | `485fd06617fdebadf081072a16a646263b32e87afcb80b9b12d72c31d6c85c6b` |
| Letzter Checkpoint | `b727bd3727340326b6d542ee308bb952d71815f53f15017644814204c963e25b` |
| Runtime-Source-Inventar, 178 Dateien | `2e7c940dac771fad81c3959f8852a34b0ebabf239d5ca94a28aadaf66d7ff7d7` |
| Staged-Root-Inventar, 188 Dateien | `ff6183c8ff6e09206e3a0aef9a229ded512abbb13096e126610f70563e3c6a98` |
| `_json` | `b5ccd1a47fd79a144e5d1d1bb347747f86445743952fcab817c8b9d406eda32c` |
| `_opcode` | `51cc2df582ad85de91469ba75392c163eef2a14dc34ee855c381f05351473ec2` |

R01 prüft die fest vorgegebenen Tripel statisch und dispatcht den
W0-Transitionskernel nicht. Die 34 beobachteten Identitäten sind keine
allgemeine Vollständigkeitsgarantie für Prozessüberwachung. Der Bericht
ergänzt den [R01-Entwicklungsnachweis](ECA-01-EXP-G02-F05-R01-Bounded-Multi-Step-Integration-and-Session-Qualification-v0.1.0.md)
und wird nicht auf die [R02-Neuentwicklung](ECA-01-EXP-G02-F05-R02-Debian-Development-Handover-v0.1.0.md)
übertragen. **EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 `HOLD-NOT-AUTHORIZED`.**
