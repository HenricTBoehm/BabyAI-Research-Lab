# K3-A-TQ01-P0: inaktiver Backend-Kandidat

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

Einzelne synthetische Laufdomäne mit deterministischer Uhr und persistentem
Einmalgatter. Benötigt CPython 3.12 und die Standardbibliothek auf Linux.
Es gibt keinen operativen Launcher und keinen Standard-Backend-Fallback.

| Datei | Schnittstelle |
|---|---|
| `contract.py` | Administrativer Vertrag, injizierbare Uhr und Plattform, Identitäts- und Evidenztypen |
| `backend.py` / `state.py` | Orchestrierung bzw. reine Lebenszyklus- und Nachweisregeln |
| `ledger.py` | Exklusive, begrenzte synthetische Dateikette; Wiederöffnung nur lesend |
| `synthetic.py` | `SyntheticClock`, `SyntheticKernel` und `SyntheticPlatform`; letztere zusammen mit `Backend` ist das synthetische Backend |
| `linux_draft.py` | Inaktiver Linux-/systemd-Adapterentwurf; jede Operation wird verweigert |

Für den synthetischen Pfad wird ein `Ledger` in einem **neuen** Verzeichnis
unter einem privaten temporären Testverzeichnis initialisiert. `Backend`
benötigt beide Ports explizit. `begin` konsumiert die gebundene Einmalzulassung;
`poll` übernimmt Plattformbefunde und prüft Fristen; `fail` fordert einen
Notstopp an; `finish` versucht einmal die unabhängige Abschlussprobe.
Zeitfortschritt löst im Plattformmodell den vorbewaffneten Rückfall aus,
auch wenn `Backend.poll()` ausbleibt. Ein späterer expliziter `finish` am
gehaltenen Original kann physische Schließung nachweisen; FAIL bleibt FAIL.
Wiederöffnung prüft nur die Kette und liefert HOLD. Ein frischer Owner-Entscheid
ist kein Argument, das diese P0-Instanz entsperrt.

## Offline-Prüfung

Aus dem Repository-Root; `/tmp/opencode` muss existieren. In der
Entwicklungsumgebung liegt CPython 3.12 unter dem unten angegebenen Pfad;
alternativ `PYTHON` auf ein bereits vorhandenes `python3.12` setzen.
`-B` verhindert ungetrackte Bytecode-Dateien.

```sh
PYTHON="${PYTHON:-$HOME/.local/opt/cpython-3.12.16/bin/python3.12}"
"$PYTHON" --version
sha256sum --strict -c research/qualification/k3a_tq01_p0/SHA256SUMS
"$PYTHON" -B -m research.qualification.k3a_tq01_p0.verify_sources
PYTHONPATH=src "$PYTHON" -B -m research.qualification.k3a_tq01_p0.test_contract

# Ablehnung mit Exit 1 und exakter Diagnose ist der erwartete Befund.
status=0
output=$("$PYTHON" -B -m research.qualification.k3a_tq01_p0.linux_draft 2>&1) || status=$?
printf '%s\n' "$output"
test "$status" -eq 1 && test "$output" = 'P0: operative Linux/systemd activation denied'
```

`verify_sources` benötigt die bereits vorhandenen lokalen historischen
Manifeste, Sicherungen und Builds (Pfade siehe TQ01-Quellinventar und
Prüfskript). Es liest Commit-Blobs und Dateien und startet keine historischen
Programme. `FILES.txt` zählt alle P0-Dateien ab Repo-Root auf.
`SHA256SUMS` bindet alle Einträge außer sich selbst.

Die historische lokale Provenienzprüfung `verify_sources.py` benötigt den privat gebundenen Originalbestand. Im SBC-03-Paket sind stattdessen die veröffentlichten Bytes über die Paketmanifeste und das SBC-03-Inventar prüfbar.
