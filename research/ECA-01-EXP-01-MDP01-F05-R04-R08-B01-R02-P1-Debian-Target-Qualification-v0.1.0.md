# R08-B01-R02-P1 – Debian Target Qualification

Version 0.1.0 · 26.12.2026 · SBC-05

**P1 PASS – ADMINISTRATIVE PROVISIONING AND EMPTY DOMAIN CONFIGURATION**

Grundlage ist die vom Owner übermittelte Terminalevidenz für genau eine
leere, flüchtige Slice. Der Bericht übernimmt die Rücklesungen und
Abschlussmeldungen aus dieser Übermittlung. Eine unabhängige Beobachtung
am Ziel oder ein vollständiges Rohtranskript liegt diesem Bericht nicht vor.

## Genehmigung und Verlauf

Der erste unprivilegierte Versuch endete mit `Interactive authentication required`.
Die anschließende lesende Kontrolle ergab keine zurückgebliebene Slice.
Erst nach ausdrücklicher Owner-Genehmigung erfolgte die administrative
Bereitstellung per sudo genau einmal. Der Umfang umfasste Einrichtung,
Rücklesen der leeren Domäne und Rücknahme. Der Wechsel der Autorisierung
nach der Ablehnung ist gesondert vom erfolgreichen Managerauftrag
[redigiert] zu werten. Die Genehmigung galt
ausschließlich für P1 ohne Prozessstart im Blatt.

## Ziel und Rücklesung

Debian 13.7 trixie, Kernel `6.12.122+deb13-amd64`, systemd
`257.13-1~deb13u1` als Systemmanager PID 1, cgroup v2.
[redigiert]

| Managermerkmal | Owner-Rücklesung |
|---|---|
| Unit | `[Slice]` |
| ActiveState | active |
| Transient | yes |
| StopWhenUnneeded | no |
| DropInPaths | leer |
| ControlGroup | `[Slice-Pfad]` |
| InvocationID | [redigiert]|
| Gerät/Inode | [redigiert] |

| Kernelmerkmal | Rücklesung |
|---|---|
| cgroup.type | domain |
| pids.max | 8 |
| pids.current | 0 |
| memory.max | 268435456 B |
| memory.current | 0 B |
| memory.swap.max | 0 B |
| memory.swap.current | 0 B |
| cpu.max | `50000 100000` µs |
| cgroup.events | `populated 0` und `frozen 0` |
| cgroup.procs | leer |
| cgroup.threads | leer |
| Untergruppen | keine |

## Rückbau und Beleggrenze

Der Owner übermittelte in dieser Reihenfolge [PASS-Meldung]
und [PASS-Meldung]. Die Nachkontrolle ergab null geladene
Units und null Unit-Dateien für den Namen, keine ausstehenden Manageraufträge,
dieselbe Boot-ID und unveränderte Root-Controller samt Weitergabe.
Der Abschluss lautete [PASS-Meldung].

**Evidenzlücke.** Eine Kommandozeile im Rückbauprotokoll ist abgeschnitten.
Ihr vollständiger Wortlaut und die genaue Ausführung dieser Zeile lassen
sich aus dem Ausschnitt nicht prüfen. Die Anleitung beschreibt das Sollverfahren.
Die Abschlussmeldungen belegen im Rahmen der Owner-Übermittlung das Ergebnis.
Der fehlende Text bleibt offen.

Der Befund gilt für die Konfiguration im leeren Zustand. Durchsetzung
unter Last, exklusive Geburt, vererbte Prozesslimits, unabhängiger Stopp
und Reaping bleiben offen. Die entfernte Slice liefert keine fortbestehende
Ressourcendomäne. Eine spätere Dienstuntergruppe hätte eine eigene Identität.
R08-B bleibt unvollständig.

## Lesender Quellenabgleich

Die [P1-Anleitung](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P1-Minimal-Administrative-Target-Provisioning-Preparation-v0.1.0.md)
hat die vorgegebene SHA-256-Summe
`a4ee550e7353e05105d116e436e3933dda21a259bf224714ffbc080e371fab9d`.
Für SBC-05 ergibt Commit `9d22b756c3895c5a05970ce473585062a2f15b7a`
den Tree `00ec2353b6536509f673d21712f1e23e39a4dbf4`.
Die B01-Lesefassung darin hat SHA-256
`19b8a693f2900e9cf43034fd6453d74758cd18b67213adda534c7c6aac0da79e`.
Der lokale HEAD ist SBC-03 `8da85aec24f23af465e12bf9c15a178a7f558289`.
Die lokale B01-Fassung ist separat im B01-Manifest gebunden
(`541b8ce5c77953cd6d48cd91cab069adfe2f6eb946117908def8e3cbafcd9f65`).
Die Git-Prüfung belegt die Referenz. Ein eigener HEAD-Auszug des Debian-Ziels
fehlt in der übermittelten Evidenz.

Für [B01 §7](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md)
stimmen die vier historischen Commit/Tree-Paare und 42 Pfadprüfsummen,
für [B2-F01-R01](ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md)
34 Pfadprüfsummen. Die zwölf lokalen MDP01-Manifeste wurden gegen ihre
Dateien abgeglichen. Der [R02-Plan](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-Bounded-Process-Topology-Target-Probe-Plan-v0.1.0.md)
hat lokal SHA-256 `c4007d78201fa10e619178c46199715dd248962cac0d3c569926411aaf362979`.
Die Annahmegrenzen des [Scope Review §§5–7](ECA-01-EXP-01-MDP01-Development-Scope-and-Acceptance-Boundary-Review-v0.1.0.md)
gelten weiter. EXP-G02 bleibt HOLD, EXP-G03 NOT AUTHORIZED und PRQ-10
HOLD-NOT-AUTHORIZED. P2 bleibt BLOCKED.
