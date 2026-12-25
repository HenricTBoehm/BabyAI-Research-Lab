# EXP-01-MDP01-F01 v0.1.0

Isolierter Entwicklungsstand im Sinne eines eigenen, ausschließlich synthetischen
Testpfads. Der feste F03-Learner läuft als logischer Byte-Endpunkt im
Testprozess. `launch()` und `resume()` verweigern den Aufruf. Es gibt keinen
W0-Import und keine operative Startkonfiguration.

## Offline prüfen

Vom Repository-Root aus, mit einer vorhandenen Python-3.12-Runtime. Auf dem
Entwicklungsrechner wurde `$HOME/.local/opt/cpython-3.12.16/bin/python3.12`
verwendet; `PYTHON` entsprechend setzen, falls `python3.12` nicht im `PATH` liegt.
`MDP01_TMP` bezeichnet ein vorhandenes lokales Verzeichnis außerhalb des Repos.
Die Tests erzeugen darin ein privates Verzeichnis und geben seinen Pfad aus.

```sh
export PYTHON="${PYTHON:-python3.12}"
export MDP01_TMP="${MDP01_TMP:-/tmp/opencode}"
sha256sum --strict -c research/reference_models/exp01_mdp01_f01/SHA256SUMS
"$PYTHON" -B -m research.reference_models.exp01_mdp01_f01.sources
"$PYTHON" -B -m unittest -v \
  research.reference_models.exp01_mdp01_f01.test_qualification.TestQualification.test_01_unmodified_arithmetic \
  research.reference_models.exp01_mdp01_f01.test_qualification.TestQualification.test_02_eight_fixed_steps
"$PYTHON" -B -m unittest -v research.reference_models.exp01_mdp01_f01.test_qualification
PYTHONPATH=src "$PYTHON" -B -m unittest discover -s tests -v
```

Jeder Versuch erhält eine frische Sitzungsidentität, `seed: null` und ein eigenes
Unterverzeichnis. Identitäten und Laufzeitwerte ändern die sitzungsgebundenen
Hashes; Beobachtungen, Outcomes, Aktionen, Vorhersagen und Zellinhalte sind
reproduzierbar. Die Testdateien bleiben auch bei HOLD außerhalb des Repos
erhalten. Einige Negativtests verändern absichtlich die Belege ihrer eigenen
Fixtures.

## Code und Belege lesen

- `controller.py`: Zustandsfolge, Aktionsgatter, terminale Sperre und
  lesender Replay ab Genesis.
- `environment.py`: feste öffentliche Beobachtungen und private Test-Outcomes.
- `communication.py`: zwei gebundene Austausche pro Schritt; ein Byte-Rahmen
  enthält genau ein kanonisches JSON-Objekt mit LF.
- `persistence.py`: F02-Journal, unabhängiges Commit-Gate und
  Checkpoint-Veröffentlichung.
- `supervision.py`: monotone Fristen und simulierte Stopp-/Cleanup-Befunde.
- `sources.py` und `SHA256SUMS`: Prüfungen der Laufquellen und beider Git-Inventare.

`binding.json` bindet Sitzung, Genesis, Profil, Fixture und Quellmanifest.
`intent-NN.json` enthält die Vorhersage vor dem Outcome; `journal/` enthält
SQLite und die getrennten Receipts. `checkpoint-NN.json` enthält die vollständige
akzeptierte Modellantwort und bindet Intent und Journal-Head. Eine vorhandene
`checkpoint.pending` oder fehlende Bestätigung ist kein gültiger neuer
Modellstand. `closure.json` ist ein Befund über die Simulation. Der lesende
Replay benötigt die erwartete Sitzungsbindung, den erwarteten Head und den
erwarteten Checkpoint-Anker. Daraus entsteht kein Wiederanlaufrecht.
