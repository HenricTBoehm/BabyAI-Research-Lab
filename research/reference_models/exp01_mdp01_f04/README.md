# MDP01-F04 – begrenzte synthetische Gesamtsitzung

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

Ein vertrauenswürdiger Linux-Supervisor beaufsichtigt den unveränderten
F03-Persistenzpfad und den flachen F02-Launcher. Der Einstieg nimmt genau ein
Argument an: `--verify-development-only`. Nur der fest verdrahtete
Acht-Schritt-Vektor läuft, mit einem Writer und ohne zweite Referenzsitzung.
Der Referenzvergleich nach Writer-Exit rechnet den F01-Zustand im Speicher
nach. Es gibt keinen W0-, Pilot-, Pfad-Override- oder Resume-Einstieg.

- `budget.py`: absolute Fristen, Schritt-/Startzulassung, Vorabreservierung.
- `supervisor.py`: BOOTTIME-Timer, PID-Identitäten, Subreaper und
  Stopp/Wait/EOF für den eigenen Prozessbaum. Die Stichproben sind keine
  Kernel-Taskquote.
- `run_debian.py`: F03-Writer, anschließender Read-only-Audit der Primärdaten,
  F01-Bytevergleich und einmalige Abschlussveröffentlichung.
- `test_qualification.py`: T01–T20; reale kleine Linux-Prozesse und Pipes,
  ergänzende Fehlerinjektionen. Die 32 Schritte sind ein Zulassungstest,
  kein isolierter 32-Schritt-Lauf.

## Debian, offline

Vom Repository-Root aus als unprivilegiertes Konto. Voraussetzungen sind
die unveränderte F02-Toolchain und Runtime, F03s bereits vorhandener privater
ext4-Evidenz-Parent, funktionsfähige pidfds/User-Namespaces sowie ein
einthreadiger Supervisor ohne vorbestehende Kinder. Die Repo- und
F01/F02-Regressionsprüfungen laufen mit Python 3.12.16; der
F04-Linux-Prüfpfad nutzt wie F02/F03 das Debian-System-Python 3.13.5.
Die gebundene Learner-Runtime 3.12.16 hat kein `_ctypes`.

```sh
set -eu
umask 077
p="$HOME/.local/opt/cpython-3.12.16/bin/python3.12"
export MDP01_TMP=/tmp/opencode
log="$(mktemp -d "$MDP01_TMP/mdp01-f04-verification-XXXXXXXX")"
for n in 01 02 03 04; do
  sha256sum --strict -c "research/reference_models/exp01_mdp01_f$n/SHA256SUMS"
done
"$p" -B -m research.reference_models.exp01_mdp01_f01.sources
"$p" -B -m unittest -v research.reference_models.exp01_mdp01_f01.test_qualification
"$p" -B -m unittest -v research.reference_models.exp01_mdp01_f02.test_integration
/usr/bin/timeout --signal=INT --kill-after=5s 80s /usr/bin/python3.13 -I -S -B \
  research/reference_models/exp01_mdp01_f02/run_debian.py --verify-development-only \
  > "$log/f02-debian.log" 2>&1
/usr/bin/timeout --signal=INT --kill-after=5s 55s /usr/bin/python3.13 -I -S -B \
  research/reference_models/exp01_mdp01_f03/run_debian.py --verify-development-only \
  > "$log/f03.log" 2>&1
PYTHONPATH=src "$p" -B -m unittest discover -s tests -v
/usr/bin/python3.13 -B -m unittest -v \
  research.reference_models.exp01_mdp01_f04.test_qualification
```

Nach bestandenen Vorprüfungen **einmalig**:

```sh
/usr/bin/python3.13 -I -S -B research/reference_models/exp01_mdp01_f04/run_debian.py \
  --verify-development-only > "$log/f04-debian.jsonl" 2> "$log/f04-debian.stderr"
```

Die `nonce` der JSON-Zeile bindet den privaten Evidenzpfad
im privat gebundenen Evidenzbereich.
Der Abschluss verlangt Exit 0, `status=COMPLETE`, je einen bestätigten
Writer-, Audit- und Publikationsabschluss und den passenden SHA-256-Anker
der privaten `f04-closure.json`. Deren `OBSERVED_COMPLETE` allein ist kein
Annahmebeleg: die publizierende Instanz war beim Schreiben noch nicht gereapt.
Fehlender Exit-/EOF-/Zeitbeleg, Exit 2 oder unvollständiges JSON bedeutet
HOLD; Belege erhalten, kein automatischer Folgelauf. Auch bei HOLD kann der
Writer bereits ein dauerhaftes, nicht zur Fortsetzung freigegebenes Präfix
hinterlassen haben.

**EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.**
