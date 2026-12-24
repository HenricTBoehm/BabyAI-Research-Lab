# ECA-01 – RQ01-F02 – Prospective Technical Baseline Requalification v0.1.1

## 1. Executive Summary

**Technische Requalifikation – PASS im geprüften Entwicklungsumfang.**
Der Kandidat und seine historischen Referenzen sind lokal integer.
Die vollständige Offline-Regression erreichte sowohl auf CPython 3.13.5
als auch auf dem aus verifizierter Quelle offline und benutzerlokal
gebauten CPython 3.12.16 **129/129, 0 Skips, 0 `ResourceWarning`, Exit 0**.
Der historische PRQ-10-Audit und die kontrollierten Release-Negativtests
bestanden auch unter 3.12.16. Der Merge von PR #12 in `main` hat exakt
denselben Git-Tree wie der qualifizierte Kandidat. Die Testergebnisse
bleiben an den tatsächlich ausgeführten Kandidaten und seine
Laufzeitbedingungen gebunden. Die separate Owner-Entscheidung vom
24.12.2026 gibt diese technische Entwicklungsbaseline frei (Abschnitt 8).

**PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.** Keine Pilotinteraktionen, kein
operativer Gate-Abschluss, keine Custodian-Ernennung, keine Änderungen
historischer Belege oder des Seed Freeze v2. Die dokumentierte technische
Owner-Freigabe lässt die wissenschaftliche und operative Qualifikation
unberührt.

## 2. Baseline und Prüfmethoden

Repository **BabyAI-Research-Lab**, qualifizierter Branch
`feature/eca-01-rq01-f01-sqlite-lifecycle`, geprüft am 24.12.2026.
[PR #12](https://github.com/HenricTBoehm/BabyAI-Research-Lab/pull/12)
ist laut GitHub **MERGED** (`isDraft=false`), mit Ziel `main` und
Merge-Zeit `2026-12-24T10:08:51Z`. Der veröffentlichte PR-Head
entspricht dem qualifizierten Kandidaten. Der Dokumentationsbranch
`docs/eca-01-rq01-f02-qualification` basiert auf dem aktualisierten
`origin/main`.

| Stand | Commit | Git-Tree | Blobs |
|---|---|---|---:|
| Kandidat | `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485` | `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7` | 66 |
| Merge von PR #12 / `origin/main` zum Prüfzeitpunkt | `97547a09ee88794bb36c8191cddf3f94238ae2be` | `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7` | 66 |
| Historisches REL01 | `387b534cdf12efa615c0c6b4f061178d431694ba` | `df26bb3628513c7a12f9f61a26d33ee16bbf613d` | 62 |
| Historisch gebundene PRQ-10-Basis | `d3b1fc492e27122760bbd1297a2f50b0da73570d` | `d0bb7392d504e0fa39c1912727a9aa8fb9b28018` | 55 |

Bei den Ausführungsprüfungen zeigten `HEAD` und lokaler Branch exakt auf den
Kandidaten. Arbeitsbaum und Index waren vor den Prüfungen sauber. Die
Git-Historie ist nicht flach und enthält keine Ersetzungsrefs. Die Abstammung
PRQ-10-Basis → REL01 → Kandidat und `git fsck --full --no-dangling` waren
erfolgreich. Jeder erreichbare Blob der drei bezeichneten Trees wurde aus
lokalen Git-Objekten gelesen und mit Git-Blob-ID sowie rohem SHA-256
geprüft. Alle 55 Modus-/Blob-/Hash-Einträge des PRQ-10-Inventars stimmen
mit der PRQ-10-Basis und REL01 überein. Beim Kandidaten weichen davon
genau die sieben aus F01 erwarteten Einträge ab; es gab keine unerwartete
Abweichung. Keine Löschungen und keine Dateimodusänderungen.

Für die Konsolidierung wurden die lokalen Remote-Referenzen neu abgerufen
und Commit-Typ, Eltern und Tree geprüft. Der zweite Elterncommit des
Merges ist der qualifizierte Kandidat, der erste ist
`47b358b8c48c90c3e2ab98870de07858c3d1388f`. Beide Stände haben dieselbe
vollständige Tree-ID; `git diff --exit-code <Kandidat> <Merge> --` war leer
und erfolgreich. `git fsck --full --no-dangling` meldete keine Fehler.
Das bestätigt dieselben versionierten Inhalte einschließlich Dateimodi.
Für die Konsolidierung wurde keine neue Regression ausgeführt; die
vorliegenden Ergebnisse beziehen sich auf den unveränderten Tree unter
den dokumentierten Umgebungsbedingungen. Nur dieser Bericht wird dem
Merge-Tree nachträglich als Dokumentation hinzugefügt.

Gegen REL01: **8 geändert, 4 hinzugefügt**. Gegen die gebundene PRQ-10-Basis:
**7 geändert, 11 hinzugefügt**. REL01 selbst ergänzt die PRQ-10-Basis um
sieben Dateien ohne Änderungen an den 55 bestehenden. Anhang A enthält
die vollständige Inventur; die drei paarweisen TSV-Exporte liegen im
privaten Nachweisbestand.

Prüfgrundlage: `AGENTS.md`, die drei RQ01-/F01-Berichte (insbesondere
„Prospektive Requalifikation“ im Hardening-Bericht), PRQ-05, PRQ-07, PRQ-08,
PRQ-09, PRQ-10, REL01 sowie die Vorgängerberichte zu Custody und
Seed-Namespace. Netzzugriff und Offline-Prüfungen waren getrennt:

- Für die **Quellenbeschaffung und -verifikation** von CPython 3.12.16
  waren die Release- und OpenPGP-Metadaten, das Quellarchiv, seine Signatur
  und die verlinkte bzw. separat abgefragte öffentliche Schlüsselkopie
  zugelassen. Details stehen in Abschnitt 4.
- Für diese **Dokumentationskonsolidierung** wurde GitHub ausschließlich
  zum Aktualisieren der lokalen Remote-Referenzen (`git fetch`) und zur
  lesenden Abfrage von PR #12 kontaktiert.
- Der CPython-Build und sämtliche Forschungs- und Qualifikationsprüfungen
  liefen offline. Die manuelle APT-Bereitstellung durch den Administrator
  war ein separater Vorgang.

Neue Stores, Streams und Bindungsproben waren begrenzte Fixtures, in den
Nachweisen als **DEVELOPMENT ONLY** gekennzeichnet. Die vorgeschriebenen Bestandstests
und der historische Verifier rechnen bekannte eingefrorene Metadaten
nach; kein Pilot-Seed wurde für einen Learner-Lauf eingesetzt und kein
neuer Pilot-Seed in die eingefrorene Matrix aufgenommen. Keine
Leistungsrangliste oder neue wissenschaftliche Aussage.

## 3. Ergebnismatrix

| Prüfung | Status | Akzeptanz und Befund |
|---|---|---|
| **F02-T01** Baseline Identity and Integrity | **PASS** | Commit, Tree, Branch, sauberer Startzustand, Objektintegrität, vollständige Alt-/Neu-Inventur und erwartete Abweichungen geprüft. |
| **F02-T02** Python Runtime Qualification | **PASS** | 3.13.5 mit den sechs ursprünglich geprüften Pflichtmodulen; 3.12.16 aus verifizierter Quelle benutzerlokal gebaut. Alle acht geforderten 3.12-Module und Funktionsproben bestanden. |
| **F02-T03** Offline Regression | **PASS** | 3.13.5 und 3.12.16: jeweils 129/129, keine Skips, keine `ResourceWarning`, Exit 0. |
| **F02-T04** Historical Evidence Preservation | **PASS** | Unter beiden Laufzeiten sechs historische Tests, 55/55 Basisblobs, 31 offene Verpflichtungen, HOLD; historischer Verifier und Register bytegleich. Kandidat erwartungsgemäß abgewiesen. |
| **F02-T05** Prospective Source-Binding Qualification | **PASS** | Direkte und transitive Hash-Änderungen in Entwicklungsbindungen reproduziert; unveränderte Regeln und künftige Nachweisgrenzen separat erfasst. |
| **F02-T06** Custody, Replay and Fail-Closed Invariants | **PASS** | Neun gezielte Tests, AF_UNIX/`SO_PEERCRED`, alter Plan abgewiesen, exakter Replay und Konsistenz; konservativer Stopp bei Unterbrechung und ACK-Verlust. |
| **F02-T07** Scientific Protocol Preservation | **PASS** | Vier Freeze-Artefakte, vier kanonische Digests, Namespace, 160 geplante Assignments, Regeln und Reihenfolge unverändert. |
| **F02-T08** Release Enforcement | **PASS** | Read-only-Status und drei vorhandene Negativtests bestätigen unter beiden Laufzeiten die Sperre; keine Ausführung des CLI-Unterbefehls `pilot`. |

**PASS** meint lediglich das technische Kriterium der jeweiligen Zeile.
**OPEN** bedeutet unvollständige Qualifikation, **BLOCKED** eine nicht
ausführbare Teilprüfung wegen fehlender Voraussetzung, **FAIL** ein
verfehltes ausgeführtes Akzeptanzkriterium. Ein Timeout ist kein PASS.

## 4. Laufzeit und Offline-Regression

| Merkmal | Lokal gemessen |
|---|---|
| System | Debian GNU/Linux 13.7 (trixie), x86-64, Linux `6.12.122+deb13-amd64` |
| CPU | Intel Core i5-8350U, 4 Kerne / 8 logische CPUs |
| Speichermomentaufnahme | 15,50 GiB RAM gesamt, 11,81 GiB verfügbar; 14,93 GiB Swap, unbenutzt |
| Arbeitsbaum und privater Nachweisbestand | ext4, ca. 19,35 GiB verfügbar, 14.828.343 freie Inodes |
| Test-/Replay-Scratch | tmpfs, ca. 7,73 GiB verfügbar, 1.047.909 freie Inodes; keine Dauerhaltbarkeitszusage |
| Isolierter 3.13-Interpreter | CPython 3.13.5, SQLite 3.46.1; `venv --without-pip`, keine System-Site-Packages |
| Weitere geprüfte Laufzeiten | CPython 3.11.2 mit Pflichtmodulen, aber unterhalb der Projektanforderung; eingebettetes CPython 3.12.8 ohne `sqlite3`, `unittest` und `venv`, mit `socket`, `hashlib` und `tracemalloc` |

Unter 3.13.5 waren `sqlite3`, `unittest`, `venv`, `socket`, `hashlib` und
`tracemalloc` importierbar. Der vorbereitende Aufruf mit `/usr/bin/time`
beendete sich mit Exit 127, weil das Werkzeug fehlt; dabei wurde kein Test
gestartet. Der Testlauf wurde mit dem eingebauten Bash-`time` gemessen:
**329,18 s Gesamtwandzeit**, davon **328,461 s** laut `unittest`.
Alle 129 Tests bestanden ohne Skips oder `ResourceWarning`, Exit 0.
Tracemalloc war mit einem Frame aktiviert; die vollständigen Rohprotokolle,
Zeitmessung und Exitcodes beider Aufrufe sind erhalten.

```bash
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
  PYTHONWARNINGS=always::ResourceWarning PYTHONTRACEMALLOC=1 \
  timeout --kill-after=10s 600s python -m unittest discover -s tests -v
```

Je qualifizierter Laufzeit sind 129 bestandene Tests auf Suite-Ebene,
keine Skips, keine `ResourceWarning`, Exit 0 und unveränderter Quellstand
erforderlich. Die sechs historischen Tests bilden innerhalb der
Kandidatensuite einen gekapselten Test. Der abschließende Git-Vergleich
bestätigte den unveränderten Kandidaten; nur dieser neue Bericht ist
unversioniert. Die lokale SQLite-/AF_UNIX-
Stichprobe, die historische Prüfung und die Pilotsperrtests wurden
zusätzlich als eigene Läufe protokolliert.

### Verifizierbarer Vorschlag für eine benutzerlokale 3.12-Laufzeit

1. Nach separater Zustimmung eine konkrete unterstützte `3.12.x`-Version
   und Architektur in einem Bezugsmanifest fixieren. Von einem
   vertrauenswürdigen, freigegebenen Bereitstellungsweg ein vollständiges
   CPython-Quellarchiv und nötige Build-Abhängigkeiten für Debian 13/x86-64
   offline bereitstellen. Erwartete SHA-256-Werte vorab über einen
   unabhängig authentifizierten Kanal beziehen und mit
   `sha256sum -c` prüfen; gegebenenfalls die mitgelieferte
   Upstream-Signatur mit einem zuvor authentifizierten Schlüssel prüfen.
   Ein Hash aus demselben unbestätigten Download genügt nicht.
2. In einem Benutzerverzeichnis bauen und ausschließlich in einen neuen
   benutzerlokalen Präfix installieren. Compiler und `make` sind vorhanden,
   SQLite-, OpenSSL-, zlib- und libffi-Entwicklungsheader sowie
   `pkg-config`/`pkgconf` wurden lokal nicht vorgefunden. Die benötigten
   verifizierten Header und Bibliotheken deshalb ebenfalls privat
   bereitstellen oder ein freigegebenes, ABI-kompatibles vollständiges
   Build-Artefakt aus einem kontrollierten Offline-Build verwenden. Beim
   Quellbuild die privaten Include-/Linkpfade (für SQLite gegebenenfalls
   `LIBSQLITE3_CFLAGS` und `LIBSQLITE3_LIBS`) setzen, mit
   `./configure --prefix="$PREFIX" --with-ensurepip=no`, `make -j2` und
   `make altinstall` bauen/installieren; kein `sudo`, kein Paketdownload.
   Quell-/Abhängigkeitshashes, Toolchain, Optionen und Linkziele festhalten.
3. Vor der Regression Version und Modulimporte prüfen. Mit der neuen
   Laufzeit eine frische `-m venv --without-pip` erzeugen. Darin zusätzlich
   SQLite `SELECT sqlite_version()` und eine Transaktion, einen lokalen
   AF_UNIX-`socketpair` mit `SO_PEERCRED`, `hashlib.sha256` und
   `tracemalloc.start(1)` prüfen. Erst dann den exakten Kandidaten mit
   obigem Befehl und dem isolierten 3.12-Interpreter prüfen. Fehlende
   Module, ungeklärte Linkziele oder eine nicht freigegebene Bezugsquelle
   lassen die Prüfung offen. Im ursprünglichen Vorlauf wurde nichts installiert.

### Ursprüngliche Vorprüfung vor administrativer Paketbereitstellung

Vorprüfung am 24.12.2026 auf Debian 13.7/x86-64, am unveränderten
Kandidaten `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485`. Der vorgesehene
benutzerlokale Versionspräfix war frei. `/usr/bin/python3` verwies
unverändert auf Debian-CPython 3.13.5. Verfügbar waren rund 11,79 GiB
RAM, 19,35 GiB auf ext4 mit 14.828.231 freien Inodes sowie 7,73 GiB
auf dem tmpfs-Scratch mit 1.047.831 freien Inodes. Für einen seriell
begrenzten Standardbuild wurde hier kein Kapazitätsblocker festgestellt.

| Vorprüfung | Befund |
|---|---|
| Compiler, `make`, libc-Entwicklungsdateien | Vorhanden; libc-Kompilier-/Linkprobe Exit 0. |
| SQLite, OpenSSL, zlib | Laufzeitpakete vorhanden. `libsqlite3-dev`, `libssl-dev` und `zlib1g-dev` fehlen. Die Kompilier-/Linkproben meldeten Exit 1 bereits wegen der fehlenden Header `sqlite3.h`, `openssl/ssl.h` und `zlib.h`. zlib wird auch für die ZIP-Extraktion im historischen Regressionstest benötigt. |
| Ergänzende Build-Werkzeuge | `pkg-config`/`pkgconf` und `libffi-dev` nicht vorhanden; `gpgv` und `sha256sum` verfügbar. |
| Quelle, Integrität, Build | Offizielle Quelle vorgesehen: `https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz`. Wegen **STOP** nicht bezogen; keine Signatur oder Prüfsumme geprüft. Kein Build, keine Build-Konfiguration angewandt, kein Interpreter installiert und keine 3.12.16-venv erzeugt. |
| Ausführungsprüfungen unter 3.12.16 | **BLOCKED**: Modulprüfung, 129er-Regression, historischer PRQ-10-Audit und Release-Negativtests nicht ausgeführt. Das vorliegende 3.13.5-Ergebnis bleibt unverändert. |

**Gesonderter Bereitstellungsvorschlag:** Die drei benötigten
Debian-13-amd64-Entwicklungspakete (samt Abhängigkeiten, passend zu den
lokalen Laufzeitbibliotheken) sowie `pkgconf` als Build-Hilfe über einen
separat freigegebenen Offline-Bezugsweg bereitstellen. Optional
`libffi-dev` für die `ctypes`-Unterstützung ergänzen. Paketversionen und
Prüfsummen anhand signierter Debian-Archivmetadaten verifizieren; Pakete
mit `dpkg-deb -x` ausschließlich in ein separates Benutzer-Sysroot
entpacken, nicht im System installieren. Anschließend die privaten
Header-, Linker- und `pkgconf`-Suchpfade auf dieses Sysroot richten
und die Kompilier-/Linkproben wiederholen.

Erst nach dieser gesonderten Freigabe und erfolgreicher Vorprüfung den
offiziellen, versionsgenauen CPython-Quellcode mit der auf der offiziellen
Release-Seite angebotenen Signaturinformation beziehen und diese
gegen eine unabhängig bestätigte Release-Identität prüfen. Herkunft,
tatsächliches SHA-256, Verifikationsverfahren, verwendete
Abhängigkeitsversionen und Linkziele protokollieren. Geplant ist ein
Offline-Standardbuild mit `--prefix` auf den eigenen 3.12.16-Versionspfad,
`--with-ensurepip=no`, `make -j2` und `make altinstall`. Danach alle
acht geforderten Module (`sqlite3`, `ssl`, `unittest`, `venv`, `socket`,
`hashlib`, `multiprocessing`, `tracemalloc`) und die funktionalen
Kurzproben aus §4 in einer separaten `venv --without-pip` ohne
System-Site-Packages nachweisen. Der Vorprüfungslog und seine Prüfsumme
liegen privat außerhalb des Repositorys. Es gab in dieser Vorprüfung
keinen Netzabruf und keine Paketänderung.

### Fortsetzung: administrativ bereitgestellte Build-Abhängigkeiten

Nach der manuellen APT-Bereitstellung durch den Administrator am 24.12.2026
bestanden die Kompilier-, Link- und Ausführungsproben für SQLite, OpenSSL
und zlib. Laut APT-Protokoll installierte dieser Vorgang genau die
folgenden drei Entwicklungspakete (amd64); für die Transaktion sind
keine Upgrades oder Entfernungen aufgezeichnet. Ein privates Sysroot war
nicht erforderlich. OpenCode führte keine Systeminstallation durch.

| Entwicklungspaket | Version | Vorhandene Laufzeitbibliothek, gleiche Version |
|---|---|---|
| `libsqlite3-dev` | `3.46.1-7+deb13u2` | `libsqlite3-0` |
| `libssl-dev` | `3.5.10-1~deb13u1` | `libssl3t64` |
| `zlib1g-dev` | `1:1.3.dfsg+really1.3.1-1+deb13u1` | `zlib1g` |

Toolchain: GCC 14.2.0 (Debian-Paket `4:14.2.0-1`), GNU Make
`4.4.1-2`, `libc6-dev` `2.41-12+deb13u6`. Bei der Wiederholungsprüfung
waren ca. 11,76 GiB RAM verfügbar; ext4 hatte 19,33 GiB und
14.827.983 freie Inodes, das Build-Scratch auf tmpfs 7,73 GiB und
1.047.829 freie Inodes. Der Zielpräfix war frei.

**Quellnachweis:** offizielles
[CPython-3.12.16-XZ-Archiv](https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz),
[Release-Seite](https://www.python.org/downloads/release/python-31216/)
vom 25.10.2026 und
[zugehörige OpenPGP-Signatur](https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz.asc).
Der berechnete SHA-256-Wert stimmt mit dem veröffentlichten überein:
`b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c`.
Die [Python.org-Schlüsselzuordnung](https://www.python.org/downloads/metadata/pgp/)
nennt Thomas Wouters für 3.12.x. Der dort verlinkte Schlüssel und die
separat abgefragte Schlüsselverzeichnis-Kopie lieferten denselben
vollständigen Fingerabdruck `7169605F62C751356D054A26A821E680E5FA6305`.
`gpgv` bestätigte die abgetrennte Signatur mit `VALIDSIG` für diesen
Fingerabdruck in einem separaten Schlüsselbund. In dieser
Beschaffungsphase waren die Abrufe auf `python.org` für Quelle und
Release-/Signaturmetadaten, die auf Python.org verlinkte öffentliche
Schlüsseldatei auf `github.com` sowie den Abgleich auf
`keys.openpgp.org` beschränkt.

**Build-Nachweis:** Out-of-tree-Standardbuild auf tmpfs mit sauberem
Prozess-Environment und separatem Benutzer-/Netzwerk-Namespace
(nur `lo`, keine Route zum Hostnetz). Konfiguration
`--prefix="$HOME/.local/opt/cpython-3.12.16" --with-ensurepip=no`, ohne
PGO/LTO; anschließend `make -j2` und `make -j2 altinstall`. Wandzeiten:
Konfiguration 24,57 s, Build 132,32 s, Installation 12,73 s; Exit 0.
SHA-256 von `bin/python3.12`:
`30c3a7f4775a2d075f9db7e3fce9450655558d998f7b76b02ea1550b227c7528`.
Debian-System-Python verweist weiterhin auf dieselbe, bytegleiche
3.13.5-Binärdatei.

**Laufzeitprüfung:** In der separaten `venv --without-pip` ohne
System-Site-Packages sind `sqlite3`, `ssl`, `unittest`, `venv`, `socket`,
`hashlib`, `multiprocessing` und `tracemalloc` importierbar. Bestanden:
SQLite-Transaktion (3.46.1), SSL-Kontext (OpenSSL 3.5.10),
AF_UNIX-`socketpair` mit `SO_PEERCRED`, SHA-256-Referenzwert,
`multiprocessing`-Kindprozess per `spawn` mit Pipe und sichtbarer
Tracemalloc-Allokation. Eine weitere Offline-Probe bestätigte
TLS 1.3, Zertifikatsprüfung und Nutzdatentransfer über `ssl.MemoryBIO`
ohne Netzwerk-Sockets. Die Erweiterungen `_sqlite3`, `_ssl` und
`_hashlib` lösen die erwarteten Debian-Bibliotheken ohne fehlende
Linkziele auf. `zlib` ist verfügbar. Der Build meldet optional fehlende
Erweiterungen (`_bz2`, `_ctypes`, `_ctypes_test`, `_curses`,
`_curses_panel`, `_dbm`, `_gdbm`, `_lzma`, `_tkinter`, `_uuid`, `nis`
und `readline`); die Aussage zur Vollständigkeit gilt für die acht
geforderten Module und die geprüften Pfade, nicht für alle optionalen
CPython-Erweiterungen.

Ein separater Offline-Lauf unter 3.12.16 mit zehn Tracemalloc-Frames
bestand 7/7 gezielte Tests ohne Warnungen oder Skips: SQLite-Lebenszyklus,
AF_UNIX/`SO_PEERCRED`, Rollback vor Commit und verlorener Witness-ACK.
Die Stdio-Witness-CLI lieferte in einer frischen Entwicklungsfixture
auch in den separat erfassten Kindprozessen leeres stderr: Initialisierung,
Head, Enrollment, Advance, abgewiesener veralteter Advance und Audit.

Der historische REL01-Export bestand unter 3.12.16 erneut 6/6 Tests.
Der unveränderte Verifier bestätigte dort 55 Basisblobs, 31 offene
Verpflichtungen und `HOLD-NOT-AUTHORIZED`. Am Kandidaten wies er weiterhin
den erwarteten Blobunterschied zurück. `pilot-status` meldete
`pilot_authorized=false`, `execution_enabled=false` und
`HOLD-NOT-AUTHORIZED`; 3/3 kontrollierte Release-Negativtests bestanden.
Der CLI-Unterbefehl `pilot` wurde nicht aufgerufen.

Die vollständige Regression unter 3.12.16 auf dem unveränderten Kandidaten
bestand **129/129 in 445,061 s** laut `unittest` (445,77 s Gesamtwandzeit),
ohne Skips und ohne `ResourceWarning`, **Exit 0**. Sie lief mit
`PYTHONTRACEMALLOC=1` und `PYTHONWARNINGS=always::ResourceWarning` in der
separaten venv und einem Netzwerk-Namespace ohne Hostnetz. Auch der
übergeordnete Lauf mit Laufzeitprüfung, historischem Audit und
Release-Negativtests endete mit Exit 0.

## 5. Source-Hash-Impact und Gate-Grenzen

Die Hashproben vergleichen REL01 und den Kandidaten unter demselben
Interpreter mit gleicher ausschließlich synthetischer Fixture-Identität,
ohne Enrollment für diese Proben. Der PRQ-07-Vergleich ist nur Dateiinventur,
keine Attestation. Alle neu erzeugten Plan- und Bindungsbelege gehören zu
**DEVELOPMENT ONLY**. Kein neuer PRQ-09-Pilotvertrag und kein Dossier mit
operativer Autorität wurden erstellt.

| Bereich | Direkte Änderung bzw. unveränderte Quelle | Transitive Wirkung / belegter Befund | Künftig zu erbringender Nachweis |
|---|---|---|---|
| **PRQ-07** Custody | In der Preflight-Python-Inventur ändern sich `eca01_custody.py` und `experience.py`; im Hardened-Custody-Quellset nur `eca01_custody.py`. Preflight-Code unverändert. | Quellinventar, daraus abgeleitete Attestation und gepinnter Handoff müssten neu gebunden werden. Custody-Hash ändert technische Register-/Run-Pläne, Manifest- und Konfigurationsdigests, damit Receipt-, Witness-, Head- und Archivbindung. Der alte Entwicklungsplan wurde vor Store-Kontakt abgelehnt; der neue akzeptiert. | OC01–OC12 bleiben offen: unabhängige Rollen, tatsächliche Ziel-Attestation, Rechte, Latest-Head-Kontinuität, unabhängiger Transfer, Quarantäne-Restore und Reconciliation. |
| **PRQ-08** Ressourcen | Instrumentierungscode identisch. Probe-Manifeste beziehen den geänderten Custody-Hash. | Entwicklungs-Probe-Plan und 8/8 Probe-Manifestdigests ändern sich; Assignments gleich. Plan-, Run-/Register-Head- und Archivbezug alter Messbelege nicht übertragbar. Keine Ressourcenmessung im Vollhorizont. | RQ01–RQ07 offen: endgültige Plattform, unabhängiger Mini-Nachweis, zwei genehmigte Vollhorizont-Entwicklungsproben, Kapazitäts-/Störungsnachweise und genehmigte Caps. |
| **PRQ-09** wissenschaftliches Protokoll | Analysequelle, kanonische Regeln, Roster und Reihenfolge identisch. | Ein künftiger Vertrag bindet den exakten Plan über `plan_sha256`; daher neuer Plan-/Vertragsdigest beim final gebundenen Stand und neue daran gebundene Kosten-/Analysebelege. Der Analyse-Quellhash und die Regeldigests bleiben gleich. Kein Kandidatenvertrag mit Pilot-Seeds neu erzeugt. | SQ01–SQ05 offen: unabhängige Prüfung und prospektive Bindung von exaktem Plan, Regeln, Reihenfolge und drei genehmigten Caps; separater Freeze vor erster Ausführung. |
| **REL01** Orchestrator | Orchestratorcode unverändert; in seiner Quellmappe ändert sich nur `eca01_custody.py`. | Entwicklungsrehearsal-Bindung ändert sich direkt und über Plan/Manifeste, bei gleicher Entwicklungsreihenfolge; Folgebindungen für Control-Journal, Archiv-ACK und Abschluss-/Kostenbelege sind versionsgebunden. | Operative REL01-Qualifikation nicht erbracht. Ziel- und Authority-Adapter, unabhängiger Archivtransfer, echte Störungs-/Revocation-Nachweise und separater Review bleiben notwendig. |
| **PRQ-10** Dossier | Die historischen 55 Blattidentitäten bleiben am alten Tree; sieben davon weichen im Kandidaten erwartungsgemäß ab. Verifier und Register selbst unverändert. | CI-, Test- und Dokumentationsänderungen beeinflussen Git-Tree und Dossier-Bezug, aber nicht die wissenschaftlichen Regeln oder die operative Freigabe. Alte Receipts/Anchors behalten ihre ursprüngliche Quellbindung. | Neues Dossier an exakte Revision, Runtime, Plan, Rollen, Caps, unabhängige Evidenz und Review binden. Historischen HOLD-Nachweis nicht umschreiben. REL01–REL07 bleiben offen. |
| **Standalone ECA-00 / ECA-01** | `experience.py` geändert (Cleanup); in der ECA-00-DB-Konfiguration nicht direkt gehasht. Standalone-ECA-01-Manifestquellen, Learner, Simulator und Evaluator bytegleich. | Kein aus diesen Änderungen ableitbarer Quellhash-Drift der Standalone-ECA-01-Manifeste; Laufzeitbindungen bleiben gesondert relevant. Technische Regression statt wissenschaftlichem Vergleich. | Keine Migration oder Neubindung alter Run-Daten. Historische Replays nur unter dem ursprünglich gebundenen Stand und der passenden Laufzeit. |

Konkrete Bindungsdigests, jeweils **DEVELOPMENT ONLY**:

| Bindung | Historisches REL01 | Kandidat |
|---|---|---|
| Technischer v2-Plan | `5c2e9d632df2cae035b0657750d9a02c99800d428fe8647be6b60696bb0de348` | `5e0b303f3fb1b1a96b85393010bf97693d96e1031cf30175a1e9390bda17e035` |
| PRQ-08-Probeplan, nur Metadaten mit Ziel 8 | `5130096f29d0a17fba8fa44d174a89f8f9049e8fd422d63b7b8cdc907ac19f7a` | `5499bcb178b659803a1a8dcf6155ab16e7d33ba2325954752789bb08f0f72ea5` |
| REL01-Rehearsal-Bindung, nur Metadaten | `890b1fab7b166046a578faf0f3e59cfa3854e50788bf70ac3f64c52cfdb71985` | `ed73d7e1a4057aec19f599b491e3f0b2fb560879fcbc9d89904ccf9661e187b9` |

Alle acht Run-Manifestdigests des technischen v2-Plans und alle acht des
Probeplans änderten sich. Assignments, Seed-Metadaten und technische
Ausführungsreihenfolge blieben gleich. Aus gleichen lokalen Heads wird
keine unabhängige Custody oder vollständige Historie gefolgert.

## 6. Historische Nachweiskontinuität und Fail-closed-Ergebnisse

- **T04:** Ein isolierter, unveränderter REL01-Export bestand **6/6**
  ursprüngliche PRQ-10-Tests in 1,279 s, ohne Skips oder ResourceWarnings.
  Der dort ausgeführte Verifier meldete Exit 0, **55/55** Basisblobs,
  **31 OPEN** (12 OC, 7 RQ, 5 SQ, 7 REL), fünf technische PASS, ein FROZEN,
  vier HOLD, `HOLD-NOT-AUTHORIZED` und null Pilotinteraktionen. Er
  authentifizierte keine unabhängige Evidenz. Derselbe Verifier
  auf dem Kandidaten lieferte erwartungsgemäß Exit 1:
  `Baseline content mismatch: .github/workflows/tests.yml`.
  Die weiteren sechs Abweichungen sind in Anhang A vollständig erfasst.
  Verifier und Readiness-Register stimmen bytegleich mit REL01 überein.
- **T06:** **9/9** gezielte Tests, ohne Skip oder `ResourceWarning`, prüften
  die SQLite-Setup-/Closure-Pfade, den echten AF_UNIX-Socket samt
  `SO_PEERCRED`, Fehler vor Commit und nach DB-Commit sowie verlorene
  Witness- und Archiv-ACKs. In separat aufbewahrten Fixtures lief eine
  vorab ausgewählte v2-Entwicklungszuweisung **3→8**, mit exaktem Replay
  und unveränderten DB-/Receipt-Bytes. Run-Receipt und Witness stimmten
  bei Zähler 8 überein; Register-Receipt und Witness bei Zähler 2.
  Ein `KeyboardInterrupt` nach DB-Commit hinterließ DB-Zähler 1 und
  Receipt-Zähler 0; Wiederöffnung wurde abgewiesen. Ein verlorener ACK
  nach Witness-Commit hinterließ trotz gleichem Count/Head einen
  unveränderten Pending-Marker; Wiederöffnung wurde abgewiesen. Keine
  Reparatur, keine Wiederholung fehlgeschlagener Events, keine
  produktiven oder historischen Stores. Gleiche lokale UID und lokale
  Fixtures sind kein Nachweis unabhängiger Rollen oder Archive.
- **T07:** Freeze-Entscheid und alle vier gebundenen Artefakte sind
  unverändert. Git-Blobs und rohes SHA-256 entsprechen der Freeze-
  Aufzeichnung; alle vier kanonischen Digests stimmen. Die bestehende
  Matrix umfasst **160 geplante Läufe × 2.000 Schritte**, 20 gepaarte
  Blöcke je Fixture, zwei Fixtures und vier Arme. 80 eingefrorene
  Pilotwerte, 80 Entwicklungswerte und 103 historische Ausschlusswerte
  ergeben im dokumentierten Umfang drei leere Schnittmengen. Regeln
  und alle 160 Reihenfolgepositionen sind bytegleich mit REL01.
  Regeln bleiben Kandidat, nicht genehmigt; keine wissenschaftliche
  Entscheidung oder Auswertung von Pilotdaten.
- **T08:** `pilot-status` lieferte Exit 0 mit `pilot_authorized=false`,
  `execution_enabled=false`, `release_present=false` und
  `HOLD-NOT-AUTHORIZED`. Drei vorhandene Negativtests bestanden:
  Sperre trotz behaupteter Freigabe, unveränderter Zustand bei
  Bindungs-/Seed-Manipulation und Abweisung des Starts durch das
  v2-Register. Die negative Prüfung von eingefrorenen Metadaten hat
  keinen Pilot-Learner und keine Pilotinteraktion ausgelöst.

## 7. Offene operative und wissenschaftliche Voraussetzungen

Die zuvor blockierten 3.12.16-Prüfungen sind abgeschlossen. Die
technische Owner-Freigabe ist separat in Abschnitt 8 dokumentiert.
Sie ersetzt keine unabhängige operative oder wissenschaftliche
Qualifikation.

PRQ-07, PRQ-08, PRQ-09 und operative REL01-Qualifikation bleiben offen
bzw. HOLD. Neue operative Belege dürfen erst auf einer separat
autorisierten finalen Konfiguration erhoben werden. Das spätere
PRQ-10-Dossier muss neue Belege versionsgebunden aufnehmen und die
historische HOLD-Aufzeichnung unverändert referenzieren. Keine
Gate-Zustände wurden geändert. **PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**

Vollständige Logs, Exitcodes, Zeitmessungen, Git-Inventare, reproduzierbare
Prüfskripte, Entwicklungsfixtures und `SHA256SUMS` liegen außerhalb des
Git-Arbeitsbaums im privaten Nachweisbestand für RQ01-F02. Abbilder aus
den kapselnden Bestandstests verbleiben nur so lange, wie es deren
unveränderte Fixture-Bereinigung vorsieht. Der Merge von PR #12 wurde
bei der Konsolidierung vorgefunden und verifiziert. Im Rahmen dieser
Konsolidierung wurde weder ein Commit erzeugt noch gepusht oder gemergt.
Die zulässigen lesenden Netzzugriffe sind oben getrennt aufgeführt.

## 8. Separate technische Owner-Entscheidung – 24.12.2026

**Status: für den geprüften technischen Entwicklungsumfang genehmigt.**
Der folgende Entscheid wurde von `htb` separat mitgeteilt und hier
dokumentiert:

> Ich genehmige die technische Baseline von ECA-01 im qualifizierten Entwicklungsumfang.
>
> - RQ01-F01 – SQLite Lifecycle Hardening: PASS
> - RQ01-F02 – Prospective Technical Baseline Requalification: PASS
> - Qualifizierter Kandidat: `32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485`
> - Merge-Commit: `97547a09ee88794bb36c8191cddf3f94238ae2be`
> - Verbindlicher Git-Tree: `4dec0a8cebb2a45ba044843952cdab0f1d7cefa7`
> - Qualifikationsgrundlage: RQ01-F02-Bericht v0.1.1
>
> Die Freigabe erstreckt sich ausschließlich auf die geprüfte technische Entwicklungsbaseline.
>
> Die unabhängige operative Qualifikation, die wissenschaftliche Protokollqualifikation und sämtliche offenen PRQ-10-Verpflichtungen bleiben unberührt.
>
> PRQ-05 Seed Freeze v2 bleibt unverändert.
>
> Keine Pilotfreigabe.
>
> PRQ-10 bleibt HOLD-NOT-AUTHORIZED.
>
> htb

## Anhang A – Vollständige Alt-/Neu-Inventur

Je Feld `Blob / SHA-256`, `—` bedeutet nicht vorhanden. Die Spalte
„Alt“ gilt für PRQ-10 und REL01 gleichermaßen, außer bei den mit †
markierten REL01-Ergänzungen. Dort fehlt die Datei in PRQ-10; „Alt“
zeigt den REL01-Wert. Bei REL01 → Kandidat sind von diesen sieben
Dateien nur `tests/test_eca01_prq10.py` geändert; die übrigen sechs
sind bytegleich. Die vier ohne † hinzugefügten Dateien fehlen in
beiden historischen Trees.

<details>
<summary>18 Dateipfade gegenüber der historischen PRQ-10-Basis</summary>

| Pfad | Alt | Kandidat |
|---|---|---|
| `.github/workflows/tests.yml` | `507ca9678f13118dd3571a87bfac34ac71e5490b` / `4b9b71f6a91a5af73458bdd321d71c60d1aa8261a9e829eebbb9b03decca797b` | `c2460531355e730acbdf068ac1e79fc685080dd1` / `9c4a8a645c565eeff01a99875d62bcb3462592452c036bbf10738c13b115a81f` |
| `research/ECA-01-PRQ-10-Final-Pilot-Readiness-Review-v0.1.0.md` † | `697047a37a4e5c1de606bae460be7de66306cf11` / `044535769711bc8862b815f900267668f75cf6c869cee0f5bd4394e4a6700628` | gleich REL01 |
| `research/ECA-01-PRQ-10-Readiness-Register-v0.1.0.json` † | `2409e327107c8da2c5611b7d5fc461c4a5e9e8a2` / `550c10c38681bc6b8f4cdd2df1144f4785c662b61829a3a281fa602e1eda7f7a` | gleich REL01 |
| `research/ECA-01-REL01-Pilot-Orchestrator-Design-v0.1.0.md` † | `726230a5e352804f27ae854330a0d2b9da7eb768` / `0bc21f8b12e2433705b3cab5b15b71ee2c55ce8d206b352062b0da10a9608441` | gleich REL01 |
| `research/ECA-01-RQ01-Debian-Target-Environment-Qualification-2026-12-24.md` | — | `3199dd4f06db80fd6279f7f180d4ce29589f0cb6` / `eeb1a937b5af87d30ec01b8927b59f82f033ee9e995080fd799b6e667572151e` |
| `research/ECA-01-RQ01-F01-SQLite-Connection-Lifecycle-Audit-2026-12-24.md` | — | `4316efcc3e8e1135e079538ad1f5ac93a06fcbd3` / `5e85c03fa44529967737c0be94728381b24e2128dedb91945ee9e895c9224586` |
| `research/ECA-01-RQ01-F01-SQLite-Lifecycle-Hardening-2026-12-24.md` | — | `5dece43090a28d19e2c7dde41fc1d60bbf96019f` / `b8e95f351c531550c8cbafcb2b2542137f3475f9a46da356d3702b6a2136ed99` |
| `research/qualification/eca01_prq10_verify.py` † | `f757c2d74b5a35b423d19955be3d30e1e96c0696` / `89c9fd293ece52274fbc3dccf3d1c413cdcf1e4819de2057a2bf26914c3aaa1c` | gleich REL01 |
| `src/babyai/eca01_custody.py` | `d7ff2295d3d62f3a525f3242becccae87775be0e` / `2dab4899ee70d6ac4c9d16b3ede510fff8828f2deb32d673b0c107ab5ab1b3c1` | `f30188ff0b39e82fadc84fa1bc59f1d1bc4be392` / `78c4fd544e75dc91f9cb98ce0a462a31f7b08901da15a2a6806dbfd2f7c5a94d` |
| `src/babyai/eca01_orchestrator.py` † | `78c1b3e5728563dc9e6eaf0ecf6ec27a82e8ac32` / `6370083c689ddcf0a5aa2f583524887ec5b8b8cfdee96940c612b7018fefdee0` | gleich REL01 |
| `src/babyai/experience.py` | `df3556ce61a3715c4bf8af1f50af8aa154927982` / `c511c5da8b1175d117390be8820db74cce47b06425959a19984eff7c3f5f49c8` | `326865f3c3ad8c3ccf6e90d0e05a5daa02bd1f14` / `1839a0dfb0388670bc0f8b5cea2cbe4991568505007188bd8f94b4d407bd1a39` |
| `tests/test_baseline.py` | `6b43d1c8267a8fdc9219a82513a5ab8d061e6387` / `cdcb20a5146a5f2aea88e1b098bba8abff35784b3d571f6aaf50fa96c83e7806` | `54d8848fcc0a0b5862a4b6414a412c4d50c69b4b` / `277737d8b2e7c9fd6b2be60a0515bc36992d92bca1ec5ad6935a1ca6783bd97c` |
| `tests/test_eca01.py` | `40962ae0c968455bde5143f53b30d548a7b84322` / `42c0aaff898e75a5ae2836644ff87cbf77597e96ebefbdb5d035131e887def1a` | `4f097c07c4fa89930072047ca812160c6550b673` / `9ea419ebc08ee4656d0a3740a2c5024d32ee24c9e9ddc98b0496bc38b1417536` |
| `tests/test_eca01_custody.py` | `fb647dc5db34c6f4215df743fc3b835853815846` / `46f248208a4390683bcc90e2f758409eec61e151e5989dfb27d3ccfa6b602c17` | `71e16b086e6d29a797a5b5bd6fbe54bea4830561` / `a9200c97ab9e6e35593e7d7805e93c82475252218cf15f752dee05da45911433` |
| `tests/test_eca01_orchestrator.py` † | `c50f4511b25f996db4c7b7ad6aaa16a320d41a92` / `9c5a4f460af6e0b42f51264890f4b8d5ab468c76b76f6eef809d5719c911504c` | gleich REL01 |
| `tests/test_eca01_prq10.py` † | `1a7eafb7878f463f3b06076d54d3a4e49ec4935b` / `4365fdba7a22b50283ec96704cce0f96c933a6687089e7ed9566a143d314c6cb` | `dbdd8afc07da4f30a567f0320fef2cf11e3fa1dd` / `8b972f25cc17c94eb6ec462ce009071373befb5f838dda292f43acd3930d28ca` |
| `tests/test_eca01_registry.py` | `f5d7f7e0fa026bdd1d75b15bbc62fdc7f1f5202a` / `9f3b6cd230614f888de401615ab5afec4e3082a973b824d0976387abe8c2ea65` | `8fea825830c533a4fa75d12cb326a0240975d7a0` / `15f0b1fdf90f706f8d42510cbc6c8852a78d9a126623a10ec64c5b32d907cee1` |
| `tests/test_sqlite_lifecycle.py` | — | `0fb3ff55e379f4dea499ba5bd3272a0f617e3ff2` / `bd4521bb1eebbe38ef275db52c4f216f5fb33b69660a57258f7952ab0af5595a` |

</details>
