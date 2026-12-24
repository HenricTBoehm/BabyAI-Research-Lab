# ECA-01 – RQ01 – Debian Target Environment Qualification

**Ergebnis: Technische Entwicklungsprüfung auf Debian bestanden.**
Die Reproduktion mit der in `AGENTS.md` vorgegebenen Python-3.12-Laufzeit
bleibt offen. RQ01 bleibt als operative Anforderung **OPEN**; PRQ-10 bleibt
**HOLD-NOT-AUTHORIZED**.

Die hier dokumentierten SQLite-Warnungen gehören zum geprüften Ausgangsstand.
Ursachen und Nachprüfung sind im [Lifecycle-Audit](ECA-01-RQ01-F01-SQLite-Connection-Lifecycle-Audit-2026-12-24.md)
und im [Hardening-Bericht](ECA-01-RQ01-F01-SQLite-Lifecycle-Hardening-2026-12-24.md)
separat dokumentiert.

## Prüfgegenstand und Umgebung

Geprüft am 24.12.2026 auf einem lokalen Debian-Entwicklungssystem.
`HEAD` war vor und nach den Tests auf
`387b534cdf12efa615c0c6b4f061178d431694ba` (detached HEAD) mit Git-Tree
`df26bb3628513c7a12f9f61a26d33ee16bbf613d`. Git erkannte das Objekt als
Commit; `git fsck --full --no-dangling` meldete keine Fehler. Arbeitsbaum und
Index waren während der Prüfung sauber. Der Commit ist unsigniert; geprüft
wurden die lokale Objektidentität und Integrität.

| Merkmal | Befund |
|---|---|
| Betriebssystem | Debian GNU/Linux 13.7 (trixie), x86_64 |
| Kernel | Linux `6.12.122+deb13-amd64` |
| CPU | Intel Core i5-8350U, 1 Sockel, 4 physische Kerne, 8 logische CPUs |
| RAM und Swap | 15,50 GiB RAM gesamt, 12,26 GiB verfügbar; 14,93 GiB Swap, unbenutzt |
| Arbeitsbaum | ext4, 19,35 GiB verfügbar, 92 % belegt, 14.829.162 freie Inodes |
| Test- und Replay-Scratch | `/tmp` auf tmpfs, 7,73 GiB verfügbar, 1.048.509 freie Inodes |
| Python | Debian-CPython 3.13.5 (`/usr/bin/python3`, Paket `3.13.5-2+deb13u5`) |
| SQLite | Laufzeit 3.46.1 im Python-Modul `sqlite3`; Debian-Paket `libsqlite3-0:amd64` `3.46.1-7+deb13u2`; keine `sqlite3`-CLI installiert |

Kapazitäten sind Momentaufnahmen. Die Regression lief seriell in einer
`venv --without-pip` außerhalb des Arbeitsbaums, ohne System-Site-Packages,
Netzzugriff oder Paketinstallation. Das Projekt wurde über `PYTHONPATH=src`
ausgeführt; es hat keine Laufzeitabhängigkeiten außerhalb der Standardbibliothek.
CPython 3.13.5 erfüllt `requires-python = ">=3.12"`. Die verfügbare
eingebettete Python-3.12.8-Distribution enthielt weder
`sqlite3`/`_sqlite3` noch `unittest` oder `venv` und war für die
vorgeschriebene 3.12-Reproduktion ungeeignet.

## Messergebnisse

| Prüfung | Ist-Ergebnis auf Python 3.13.5 |
|---|---|
| Vollständige Offline-Regression | **PASS**: 130/130 bestanden, 0 übersprungen, 107,931 s, Exit 0. Das Log enthält 15 `ResourceWarning`-Meldungen zu nicht explizit geschlossenen SQLite-Verbindungen. |
| AF_UNIX / `SO_PEERCRED` | **PASS** in der Gesamtsuite und separat (1/1, 0,006 s, Exit 0). Ein echter lokaler Socket mit passender UID beantwortete die lesende `head`-Anfrage; eine abweichend erwartete UID wurde abgewiesen. Der historische Sandbox-Skip trat auf diesem Host nicht auf. Der Testnutzer stellt dabei beide Seiten der Fixture. |
| PRQ-10 Read-only-Audit | **PASS** der dokumentarischen Prüfung, Exit 0. Exakter historischer HOLD-Snapshot mit 55 Basisblobs, fünf technischen PASS, einem FROZEN und vier HOLD. Alle 31 Verpflichtungen bleiben offen: 12 OC, 7 RQ, 5 SQ und 7 REL. `pilot_authorized=false`, null Pilotinteraktionen, keine unabhängige Evidenz authentifiziert. |
| Pilot-Ausführungssperre | **PASS**: `pilot-status` lieferte Exit 0 mit `HOLD-NOT-AUTHORIZED`, `execution_enabled=false`, `pilot_authorized=false`, `release_present=false`. Der Ablehnungsbefehl `pilot` lieferte dieselbe Meldung auf stderr, leeres stdout und Exit 2. Die Tests zur Ablehnung trotz fingierter Freigabe und zur Sperre im gehärteten Register bestanden. |

Ausgeführt vom Repository-Root mit der temporären Umgebung im `PATH`,
`PYTHONDONTWRITEBYTECODE=1`, `PYTHONNOUSERSITE=1` und einem frischen
`TMPDIR`:

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m unittest discover -s tests -p test_eca01_custody.py -k test_unix_socket_peer_credentials_when_supported -v
PYTHONPATH=src python research/qualification/eca01_prq10_verify.py
PYTHONPATH=src python -m babyai.eca01_orchestrator pilot-status
PYTHONPATH=src python -m babyai.eca01_orchestrator pilot  # erwarteter Exit 2
```

Rohprotokolle, Exitcodes und Prüfsummen verbleiben im privaten lokalen
Nachweisbestand. Die versionierte Fassung enthält keine Hostkennung,
Gerätekennungen, privaten Ablagepfade oder Rohprotokolle.
Es gab keine Pilotläufe, Custodian-Ernennung, Seed- oder Quelländerungen,
systemweiten Installationen oder GitHub-Aktionen während der Prüfung.

## Offene Voraussetzungen

- Vollständiges CPython 3.12 mit Standardbibliothek und SQLite offline
  bereitstellen und die Prüfungen unter dieser Laufzeit reproduzieren.
  Die SQLite-Ressourcenwarnungen bleiben ein Entwicklungsbefund.
- Für operatives RQ01 fehlen die Bestätigung der finalen Host- und
  Speicherkonfiguration, der seriellen Messgrenze und der ausreichenden
  Reserven für RAM, Datenträger und Inodes unter dieser Konfiguration
  sowie die unabhängige Prüfung. Die beobachteten Kapazitäten und der
  tmpfs-Test belegen keine dauerhafte Archivierung oder Spitzenauslastung.
- Unabhängige Custody und qualifizierter Archivpfad, Vollhorizont-Proben,
  Ressourcenmessung und genehmigte Caps (RQ02–RQ07), der finale
  wissenschaftliche Vertrag (SQ01–SQ05) sowie die operativen Nachweise und
  die separate Freigabe (REL01–REL07) bleiben offen. PRQ-05 Seed Freeze v2
  bleibt unverändert.
