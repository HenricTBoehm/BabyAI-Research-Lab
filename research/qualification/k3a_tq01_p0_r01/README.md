# K3-A-TQ01-P0-R01 — inaktiver Linux-/systemd-Kandidat

CPython 3.12, Linux x86-64, Standardbibliothek. `backend.py` setzt den
unveränderten P0-Treiber auf Linux- und Manager-Ports. Es gibt keinen
Launcher, keine Adapterauswahl und keinen produktiven Transport.

| Datei | Inhalt |
|---|---|
| `backend.py` | P0-Integration, strikt gebundene Manager-Operationen, Stopp-, Birth-, Reaper-, Retentions- und Closure-Prüfung |
| `linux.py` | FD-relative cgroup-v2-Prüfung, `cgroup.kill`, `cgroup.events`, `pids.max`, BOOTTIME/timerfd-ABI, pidfd-/proc-/waitid-Befunde |
| `systemd.py` | Typisierte Manager-Requests und Unit-Readback; nur injizierter Austausch |
| `store.py` | Einzelschreiber-Sperre mit dauerhafter Dateikette und P0-Evidenz-Records |
| `synthetic.py`, `test_integration.py` | Systemdoubles, fault-injizierte private Dateispeicherung, R01-Prüfungen |
| `check_static.py` | Vergleich mit den installierten systemd-Manpages, ohne Bus |
| `P1.md` | Sperr- und Abnahmevorlage für spätere Owner-Entscheidung |

Der `BoundManager`-Port ist eine Anforderung an den gebundenen
PID-1-/Executor-Build, keine vorhandene D-Bus-Schnittstelle. Insbesondere
muss `stage` die Startanforderung vor dem Clone halten, `arm` absolute
Zeitdurchsetzung unabhängig vom Client bestätigen und `release` die
dauerhafte Closure-Quittung prüfen. Linux-Dateioperationen verwenden
übergebene, vertrauenswürdig verwahrte Root-/Objekt-FDs; diese werden vom
Paket nicht gesucht oder geöffnet. Die ABI zur Timereinrichtung wird als
Bytepuffer geprüft. Der lokale CPython-3.12-Build hat kein `_ctypes`;
die Suite benötigt es nicht. Der produktive ABI-Anschluss an den
Manager-Build ist offen.

## Offline-Prüfung

Vom Repository-Root in einer Shell; `/tmp/opencode` muss existieren.
`PYTHON` kann auf ein vorhandenes CPython 3.12 zeigen. Die statische
Prüfung erwartet die Debian-Manpages unter `/usr/share/man/man5`.
`verify_sources` benötigt die lokalen historischen Sicherungen und Builds
aus dem TQ01-Quellinventar.

```sh
set -eu
PYTHON="${PYTHON:-$HOME/.local/opt/cpython-3.12.16/bin/python3.12}"
R01=research/qualification/k3a_tq01_p0_r01
"$PYTHON" --version
sha256sum --strict -c research/qualification/k3a_tq01_p0/SHA256SUMS
"$PYTHON" -B -m research.qualification.k3a_tq01_p0.verify_sources
PYTHONPATH=src "$PYTHON" -B -m research.qualification.k3a_tq01_p0.test_contract

dpkg-query -W systemd
"$PYTHON" -B -m research.qualification.k3a_tq01_p0_r01.check_static
PYTHONPATH=src "$PYTHON" -B -m research.qualification.k3a_tq01_p0_r01.test_integration
sha256sum --strict -c "$R01/SHA256SUMS"

status=0
output=$("$PYTHON" -B -m research.qualification.k3a_tq01_p0_r01.backend 2>&1) || status=$?
printf '%s\n' "$output"
test "$status" -eq 1
test "$output" = 'R01: operative Linux/systemd activation denied'
```

`FILES.txt` zählt alle R01-Lieferdateien ab Repository-Root, einschließlich
Ergebnisbericht und Manifest. Das Manifest bindet die restlichen Einträge.
Die Suites laufen seriell. Systemoperationen laufen ausschließlich gegen
Systemdoubles; POSIX-Dateioperationen des Testledgers sind auf private
Fixture-Verzeichnisse beschränkt. Keine Zieltests, keine Fixture-/Learner-
Ausführung und keine Explorationsläufe.
