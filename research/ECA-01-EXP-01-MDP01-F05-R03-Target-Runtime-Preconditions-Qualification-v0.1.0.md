# EXP-01-MDP01-F05-R03 — Target Runtime Preconditions Qualification v0.1.0

> **SBC-04-Veröffentlichungsfassung (redaktionell gekürzt).** Historischer Befund; private Ziel-, Speicher- und Evidenzangaben sowie ausführbare Anleitungen sind ausgelassen. Die Fassung bindet kein Ziel und erteilt keine Freigabe.

**25.12.2026 · Abschlusslauf: BLOCKED — STOP / HOLD.** Der gebundene R02-Code hat einen echten `sleep:block`-Inhibitor nichtinteraktiv erworben, gehalten und freigegeben. Ein harmloser Testprozess ging bei der gezielten Freigabe auf HOLD und wurde vollständig geschlossen. Die physische Suspend-Unterdrückung für alle vorgesehenen Schlafpfade ist nicht nachgewiesen. Das historische Host-Offline-Gate hat verweigert. Vor einer separaten Owner-Entscheidung sind Offline-Bereitschaft und beaufsichtigter Suspend-Schutz zu klären. Die Profilannahme aus R01 bleibt unverändert.

[R01 Owner-Profil](ECA-01-EXP-01-MDP01-F05-R01-Owner-Profile-Acceptance-and-Synthetic-Run-Preflight-v0.1.0.md) · [R02 Bericht (redigiert)](ECA-01-EXP-01-MDP01-F05-R02-Synthetic-Final-Run-Preconditions-Implementation-and-Qualification-v0.1.0.md) · [R02 Manifest der veröffentlichten Lesefassungen](reference_models/exp01_mdp01_f05_r02/SHA256SUMS)

## 1. Herkunft und Eingangsvoraussetzungen

Inventare wurden jeweils als Git-Blob des angegebenen Commits gelesen, gegen dessen Dateiblobs nachgerechnet und vollständig geprüft. HEAD dieses Arbeitsbaums ist SBC-03; die jeweils ersten Parents von SBC-03 und SBC-02 sind SBC-02 und SBC-01.

| Baseline | Commit | Tree | Inventar (SHA-256 der Inventardatei) |
|---|---|---|---|
| SBC-01 | `f8d73886990f3ce3647ce07046fd5f5897f92c71` | `906b7d1364c4eed9a5bce6b21845c286f358d134` | 54/54 · `ab697765825f907d00791f5a16594664e9f176974bbc7583fb62b8f9a0764f09` |
| SBC-02 | `a392ae13df3472d629600e30764a3b7a30107193` | `e714e613d84c3e300d627ab89ac7853d454641ee` | 40/40 · `40024015c56ced782ab0b4499de0c19a93b5dfdea17f4d191a291010914d1bcf` |
| SBC-03 | `8da85aec24f23af465e12bf9c15a178a7f558289` | `1f54fda57abf62f0b801fa7d4100093f043ddffd` | 92/92 · `bf046438ec5614711d1cc665ba30dcab3c8ce5c4304a475a69e21afb25472d7d` |

Historisch wurden Original-Arbeitsbaum auf SBC-02 und Veröffentlichungsbytes aus SBC-03 getrennt gegen ihre jeweiligen F01–F04-Manifeste geprüft: je 35/35, 55/55, 64/64 und 34/34. Der ältere integrierte F04-HOLD bleibt historisch separat.

| SHA-256-Bindung | Privates Original | SBC-03-Veröffentlichung |
|---|---|---|
| F04 `SHA256SUMS` | `053edefe375cab3d55807bf75ee1d191357d4c030852f441021cf8aa11e01243` | `717fff7eacaee2e4339af7198146a0760933e9367843a1880b0f33433e042659` |
| F04 `run_debian.py` | `eb337eede7e55c6208106ce5cac6f989148d082e8192a986e07a9da9254f7aac` | Bytegleich |
| F03 `SHA256SUMS` | `ac3efd44090b428673dfef04765c08d40e28b39b89be5113a42fe8aa5bc69ff5` | `be33d91e7f2e1862bab057dad9783f3b99d30d2a54631c8dd56dcf28d382ce8b` |
| F03 `storage.py` | `048c58239023f044afdbdec667a0fce3a6c884fd33cc99b2276d1862285c02e7` | `7e20af5452daa98b92b97b80b7afdec3f28c46232be7c94f4fb789b82b8eec2f` |

Die ursprüngliche private F03-Speicherbindung wurde lesend bestätigt. Die konkreten Zielwerte fehlen in SBC-03. Bytegleichheit des F04-Einstiegs macht SBC-03 daher nicht zum Originalkandidaten. Es gab keinen Schreib- oder Replay-Test, keine Neubindung und keine Manifeständerung.

Die historische Vorprüfung bestätigte die festen Umgebungs- und Auditquellen, das Runtime-Inventar (178 Dateien), die Zielwerkzeuge und den lokalen Sitzungszustand. Das Stage-Inventar bleibt eine Vorbedingung des späteren Originalaufrufs; das F05-Audit wurde nicht ausgeführt.

Die historische Herkunftsprüfung des R02-Kandidaten auf SBC-03 war **PASS**. Das Originalmanifest verifizierte 7/7 Dateien. Historische Originaldigests und Digests der Veröffentlichungsbytes sind im SBC-04-Checkpoint getrennt gebunden. Die 20 dort als PASS dokumentierten Fälle wurden in R03 gegen Testquellen und vorhandene Belege abgeglichen:

| R02-Fälle | R03-Abgleich |
|---|---|
| T01–T07 | Vorhandene Ergebnisdateien, Rohpräfixe und Größen geprüft: Normalfall, exakte stdout-/stderr-Grenzen, jeweiliger Ein-Byte-Überlauf, getrennte gleichzeitige Streams, KILL-Eskalation und Exit 7. |
| T08–T14 | Gehashte Testquellen und vorhandene private Fixture-Spuren: Pfad-/Rechteprüfung, Kollisionsschutz, fehlende/falsche Zulassung, exklusiver Verbrauch, unveränderter Erstbeleg, keine Ersatzkennung und leerer sperrender Marker nach simulierter Unterbrechung. Negative Assertions stützen sich auf R02. |
| T15–T16 | R02-Assertions zu Startverweigerung, Verlust, Zeitsprung und abgelaufener Frist geprüft; T15-HOLD-Beleg vorhanden. R03 ergänzte den echten FD-Erwerb und -Verlust sowie den Uhrvergleich (Abschnitt 2). |
| T17–T18 | R02-Ergebnisdateien für externen Stopp und adoptierten Restprozess bestätigt. Negativfälle für fehlendes EOF und zu späten Schluss sind R02-Assertions. |
| T19–T20 | T19: R02-Assertions am CLI-Einstieg zur Verweigerung ohne gültige Owner-Argumente, ohne F04-Spawn und ohne logind-Aufruf. T20: positive Quellbindungen in R03 unabhängig erneut geprüft; die ursprüngliche Negativ-Assertion verweigert Veröffentlichungsbytes als Original. |

Damit sind die **20 dokumentierten** Vertragsfälle nachvollzogen (R02: 8/8 Bindung unter 3.12.16; 12/12 Prozess/Zeit unter System-CPython 3.13.5). Es wurde kein neuer 20/20-Suitenlauf behauptet: Wo kein separater Rohbeleg für eine Assertion existiert, tragen R02-Bericht und geprüfte Testquelle den historischen Befund.

## 2. Suspend Protection Qualification

**Erwerb und Lebensdauer: PASS.** Die [statische Lesefassung der FD-Probe](reference_models/exp01_mdp01_f05_r03/check_inhibitor.py.txt) dokumentiert den historischen Aufruf desselben logind-Mechanismus wie im R02-Launcher, lokal und ohne Dienstaktivierung oder dialoggestützte Autorisierung. Der duplizierte FD war gültig. Ein passender `sleep:block`-Eintrag bestand bei gehaltenem FD und verschwand nach dessen Schließen. Während der Prüfung wurde kein laufender Schlafübergang gemeldet. Die beobachtete Haltezeit betrug 262,1 ms.

**Startverweigerung und Verlust: PASS.** Ein einzelner Testprozess schrieb `ready` und wartete mit eigener kurzer Endzeit. Nach Empfang des Markers gab die Probe den tatsächlich gehaltenen FD frei und meldete den absichtlich herbeigeführten Verlust an die unveränderte R02-Live-Erfassung. Ergebnis: HOLD (`suspend protection lost`), TERM, Wait mit Exit `−15`, beide EOFs und leere Subreaper-Domäne; Schluss rund 2,0 ms nach Auslöser, innerhalb der synthetischen 800-ms-Cleanup-Frist. Nach verifiziertem Wegfall des Eintrags lieferte ein weiterer Startversuch am R02-Erfassungsgate `missing or lost sleep inhibitor`, mit null `Popen`-Aufrufen (Mock ausschließlich als Spawn-Zähler). Die Probe simulierte keinen logind-Neustart und erzeugte weder eine Zulassungsdatei noch einen Verbrauch.

**Monotone Fristen und Erkennung: PASS im geprüften Umfang.** Live-Zeitreihenfolge und BOOTTIME/MONOTONIC-Konsistenz wurden beobachtet. Zusätzlich blieb ein injizierter relativer Schritt von 49 ms im Toleranzbereich; 51 ms lösten HOLD aus. R02-T16 belegt bereits den großen injizierten Zeitsprung und die Spawn-Verweigerung bei Fristablauf. Der äußere Vertrag verwendet BOOTTIME, ein 30-s-Annahmefenster, ab äußerem `t0` maximal 120 s Arbeit und 180 s insgesamt; Cleanup endet spätestens bei `min(Auslöser + 60 s, t0 + 180 s)`. R02 prüft inhibitorgebundene Identität, FD, Eintrag und Schlafstatus vor Verbrauch, vor Spawn, regulär alle 250 ms bei laufender Arbeit und an den Abschlussgates bis nach Logs und Audit. Das Clock-Gate erkennt eine relative Abweichung ab 50 ms zur Initialmessung. Es wirkt nach Rückkehr in den Userspace und kann weder während eines Suspend stoppen noch sehr kurze Unterbrechungen unter der Schwelle sicher erkennen. Ein Schlafzustand vor der Initialmessung ist nicht durch diesen Vergleich nachweisbar.

**Physische Suspend-Unterdrückung: PARTIAL.** Kein Schlafvorgang, Deckelschließen, Neustart oder Konfigurationswechsel wurde ausgelöst. Die Dokumentation stützt die Inhibitorprüfung des regulären logind-Schlafpfads. Der tatsächliche Desktop-Menü-/Tastenpfad wurde nicht ausgelöst. Bei Übernahme des Deckelpfads durch logind kann eine dafür relevante Policy den High-Level-Sleep-Block ignorieren. Vorhandene Desktop-Delegation belegt weder die durchgängige Wirkung noch den Fortbestand der Delegation.

Der genehmigte Betreiber-/Admin-Vertrauensrahmen schließt privilegierte Overrides, direkte Kernel-Schlafpfade und Eingriffe in logind oder Power-Policy während des Fensters aus. Ein vertrauenswürdiger Operator muss den tatsächlichen Idle-, Deckel- und manuellen Pfad und stabile Stromversorgung für die gebundene Sitzung vorab belegen; offene bzw. ignorierende Pfade sperren die Freigabe. Ein offener Deckel, unveränderte Stromversorgung und das Unterlassen manueller Schlafaktionen sind betriebliche Kontrollen und kein Nachweis physischer Unterdrückung. Verlust der Aufsicht, der Sperre oder des zugesicherten Zustands ⇒ STOP / HOLD. Die Probe ändert weder den Maschinenzustand dauerhaft noch das genehmigte Laufprofil.

## 3. Offline Target Readiness

**Historischer Hostzustand: FAIL.** Nicht-Loopback-Schnittstellen waren administrativ aktiv; mindestens eine war verbunden. Externe Routen und Nicht-Loopback-Verbindungen wurden beobachtet. Das Host-Offline-Gate hat den vorgefundenen Zustand verweigert. Diese Beobachtung war auf den lokalen Netz-Namespace beschränkt. Es gab keine aktive Probe, Adressauflösung, neue externe Verbindung oder Netzkonfigurationsänderung.

**Learner-Pfad: PASS aus gebundener Bestandsevidenz.** [F02 T05, T07 und Kernelbefund](ECA-01-EXP-01-MDP01-F02-Isolated-Learner-Process-and-Debian-Target-Integration-v0.1.0.md#prüfmatrix) belegen einen eigenen Netz-Namespace, abgelehnte INET- und UNIX-Socket-Erzeugung (`EPERM`) und nur Pipe-FDs. Der Original-F02-Pfad `linux.Sandbox.run()` benutzt die durch die Originalmanifeste gebundene Outer-`unshare --net`/Bubblewrap-/seccomp-Kette ohne schwächeren Fallback; `close_fds` lässt außer den Pipes zunächst nur den von Bubblewrap konsumierten Filter-FD zu. Die F04/F03-Einbindung verweist auf diesen F02-Pfad. F02 `linux.py`: `b729bcc18ab529e1c743d25c5cd693e154bc60184383fb33d48f5f90454a127e`; G01-R01 `isolate.py`: `bcbb868f12831bb1e093f4ae724c1df1242d1a44966e77bef24701712856e1b6`. Die R03-Quell- und Runtime-Prüfung startete keinen Learner.

**Host-Controller: keine Kernel-Netzisolation zugesichert.** Äußerer Launcher und F04-Controller laufen im aufrufenden Host-Namespace. Normale IP-Sockets stünden ihnen dort prinzipiell zur Verfügung; die F02-Sandbox gilt nur für den Learner-Pfad. Am gebundenen Ablauf sind die lokale Unix-Systembus-Verbindung, der Same-UID-Unix-Stoppsocket und Pipes vorgesehen. `require_offline()` ist eine einmalige, lesende `IFF_UP`-Prüfung vor Inhibitor und Verbrauch; sie kontrolliert weder Routen und Sockets noch spätere Wiederverbindungen. Der Operator muss den Zustand für das ganze Fenster halten.

**Vorbedingung bleibt offen:** Host-Offline muss vor einem separat genehmigten Lauf im gebundenen Namespace bestätigt und für das gesamte Fenster gehalten werden. Das lesende Link-Gate belegt keine fortdauernde Trennung. Bei nicht bestätigter oder verlorener Trennung bleibt die Entscheidung STOP / HOLD.

## 4. External Stop, Logs und Einmalzulassung

- **Externer Stopp / Wait / EOF: PASS für den gebundenen R02-Vertrag bei lebender Aufsicht.** R02-T17 belegt den getrennten Same-UID-Stopp über einen lokalen abstrakten Unix-Socket, unabhängig von der simuliert fehlgeschlagenen Kapazitätsabfrage. Gebundene Reihenfolge: Auslöser ≤ Empfang ≤ TERM ≤ Wait ≤ Schluss. Bestätigt sind Exit `−15`, beide EOFs und leere Subreaper-Domäne, Schluss 0,897 ms nach Auslöser im 600-ms-Fixture-Fenster. T18 belegt HOLD und Reaping trotz `setsid`-Restprozess. `stop_approved()` bindet Verbrauch, Boot, Konto und Endpunkt; ein erfolgreicher Versand allein ist kein Schlussbeleg. Der R02-Aufrufpfad führt ausschließlich zum unveränderten Original-F04-Einstieg als direktes pidfd-Ziel. Dessen Supervisor (`ad6418ffc772f0bc4ee89d35e06ac23a371d3c3ce265ff6dea6220dd8856a68f`) installiert INT/TERM-Cancel und besitzt die innere Wait-/Cleanup-Aufsicht. R02 hält die äußere Aufsicht auch um Wait, beide EOFs und Leerheit; der Parent-Death-Pfad adressiert den direkten Supervisor. Diese Quellbindung überträgt den R02-Vertrag auf den Kandidatenaufruf. Ein integrierter Stopp mit diesem F04-Prozess wurde nicht ausgeführt; ein abgestürzter oder hängender Host/Launcher, blockiertes Kernel-I/O oder fehlende Schlussbelege bleiben HOLD.
- **Konsolengrenzen: PASS.** T02/T04/T06 zeigen gespeicherte Präfixe von exakt **12.288 B stdout** bzw. **4.096 B stderr**. T03/T05 belegen, dass das erste zusätzliche Byte nicht gespeichert wird und Überlauf mit TERM und bestätigtem Wait/EOF auf HOLD führt. Zwei getrennte 4-KiB-Kernelpipes speisen einen begrenzten RAM-Präfix je Kanal; der Live-Drain hängt nicht von einem schreibfähigen Sink ab. `finish()` übergibt die F04-Ausgabe ab Spawn an diese Erfassung; die gepinnten Logslots setzen dieselben Bytegrenzen nochmals durch. Die Grenzen betreffen akzeptierte und gespeicherte Präfixbytes, nicht die Zahl versuchter Writes. Ohne vollständiges Log, erfolgreichen Sync und lesenden Nachaudit keine Laufannahme.
- **Privater Log-Parent: PASS zum historischen Prüfzeitpunkt.** Der vom Evidenz-Parent getrennte Logbereich erfüllte die gebundenen Prüfungen und Startminima. Es gab keine Schreibprobe und keinen operativen Einmalverbrauch.
- **Einmalzulassungsvertrag: PASS; konkrete Owner-Freigabe BLOCKED.** Das getrennt übermittelte Owner-Dokument muss kanonisch, privat und digestgebunden sein und den exakten `inspect`-Befund, den einzigen Originalaufruf, Profil, Boot/Konto/Sitzung und die Pfade bestätigen. Der Digest bindet die Bytes; die Owner-Identität kommt aus dem getrennten Freigabekanal im bestehenden Vertrauensprofil. Exklusive Parent-Sperre, Inventur, exklusive Verzeichnisanlage, Parent-`fsync` und synchronisierter Verbrauchsbeleg gehen dem Spawn voraus. Ein vorhandener `f05-`-Eintrag, auch ein leerer Marker, sperrt eine Wiederholung und eine Ersatzkennung. R02-T10–T14 und T19 belegen die Negativfälle; R03 las vorhandene Testbelege. Es wurde keine echte Kennung erzeugt, freigegeben oder verbraucht.

## 5. R02-Verfahrensabweichung

R02 §3 dokumentiert den versehentlichen Start der **allgemeinen Repo-Regression**. Der Aufruf war breiter als die zwei R02-Vertragsmodule und erreichte ältere technische ECA01-Learner-/Experiment-Fixtures. Nach Erkennen dieser Überschreitung wurde er per SIGTERM abgebrochen (berichteter Exit **143**). R02 verneint eine MDP01-Learner-Sitzung, W0-Umgebung, W0-Dispatch und einen F04-Abschlussstart. Diese Aussagen werden hier als berichteter Befund geführt. Kein R02-Rohtranskript der abgebrochenen Regression lag in den zugeordneten Prüfbelegen vor; ältere F01-/F02-Regressionslogs gehören zu anderen Aufrufen. Exakter Aufruftext, letzte Test-ID, Anzahl tatsächlich beendeter Fixtures, vollständiger Kindprozessabschluss und alle etwaigen temporären Datei-/Fixture-Schreibwirkungen lassen sich daher nicht belegen. Aus dem Exitcode allein folgt weder vollständiges Cleanup noch Nebenwirkungsfreiheit.

Der gesamte versehentliche Aufruf ist aus der Qualifikationswertung ausgeschlossen. Gegenmaßnahme: auftragsbezogene Befehlsliste vor Ausführung prüfen; nur benannte lesende Prüfpfade und die R03-Einzelprobe aufrufen. Bei künftigen gezielten Vertragsprüfungen nur explizite R02-Testmodule bzw. Test-IDs nach Quellenprüfung verwenden, keine Discovery unter `tests/`, keinen unspezifizierten Test-Runner und keinen automatischen Fallback. Tritt dennoch unerwartete Ausführung auf: abbrechen, beobachtete Prozess-/Dateieffekte und Unsicherheiten dokumentieren, vorhandene Belege erhalten und keine automatische Wiederholung. R02-Bericht und Originalbelege blieben unverändert.

## 6. Konsolidierte Qualifikationsmatrix und Owner-Entscheidung

PASS = im benannten Umfang belegt; PARTIAL = Teilnachweis mit offener Wirksamkeit; FAIL = aktuelle Anforderung beobachtbar verletzt; BLOCKED = erforderlicher weiterer Nachweis/Entscheid fehlt. Technische Vertragsnachweise gelten für exakt die geprüften Bytes und den geprüften Zielaufbau. Dynamische Zustände sind beim späteren Aufruf neu zu prüfen.

| Vorbedingung | Status | Gültigkeit und erneute Prüfung |
|---|---|---|
| SBC-01/02/03 und R02-Quellen; dokumentierte Vertragsfälle | **PASS** | Dauerhaft für die geprüften Bytes. Unveränderten Stand für die spätere Bindung erneut verifizieren. |
| F04-Originalmanifest 34/34 und Trennung von SBC-03 | **PASS** | Dauerhaft für diese Bytes. Originalaufruf und Runtime erneut binden; Stage erst im genehmigten Lauf prüfen. |
| Ursprüngliche private F03-Speicherbindung | **PASS** | Historischer Pin bestätigt; FD, Mount, Pfad, Rechte und Platz vor Verbrauch und bei Nutzung erneut prüfen. |
| Logind verfügbar, berechtigt, realer Inhibitor mit FD-Lebensdauer | **PASS** | Nachgewiesene Schnittstellenfunktion. In der späteren lokalen Sitzung vor Verbrauch tatsächlich erwerben und bis nach Abschluss halten/überwachen. |
| Fehlender/verlorener Inhibitor und monotone Fristen | **PASS** | Startverweigerung, Live-HOLD und Zeitprüfung technisch belegt. Frist, Schleifenprüfungen und Abschlussgates im Aufruf wirksam halten. |
| Physische Suspend-Unterdrückung für Idle, Deckel und manuelle Pfade | **PARTIAL** | Reale Sperre erworben, Schlafwirkung nicht ausgelöst; Deckel-Fallback und Desktoppfad offen. Lokale Aufsicht, reguläre Pfade und stabile Stromversorgung vorab belegen und Zustand halten. |
| Netzwerkisolation des gebundenen Learner-Pfads | **PASS** | Qualifizierte F02-Komponente; gültig bei unveränderter Kette und später verifiziertem Stage-Inventar. |
| Host-Offline einschließlich Controller | **FAIL** | Historisch aktive Nicht-Loopback-Links, externe Routen und Verbindungen; Offline-Bereitschaft nicht belegt. |
| Externer Stopp, Wait, EOF, Prozessabschluss | **PASS** | Für die exakt gebundene äußere Aufsicht mit den genannten Grenzen. Vorab Operator und Stopprecht binden; tatsächlichen Schluss im Lauf belegen. |
| Private Logs und 12/4-KiB-Präfixgrenzen | **PASS** | Bytegrenzen für gebundenen Code; Parent-Identität/Kapazität erneut prüfen, vollständige Abschlusslogs im Lauf nachweisen. |
| Einmalzulassungsvertrag | **PASS** | Für gebundenen Code. Vor Start frische separate Entscheidung und leerer Verbrauchsstatus; exklusiv genau einmal verbrauchen. |
| Konkrete Owner-Entscheidung und Gesamtbereitschaft | **BLOCKED** | Keine Freigabevorlage zur Ausführung ausgestellt. Offline-FAIL und offener Suspend-Betriebsnachweis sperren die Entscheidung. |

**Späterer Entscheidungsgegenstand:** Erst nach dokumentierter Erfüllung der offenen Bedingungen kommt eine getrennte Owner-Entscheidung zum einmaligen synthetischen Abschlusslauf im unveränderten R01/R02-Profil in Betracht. Der historische Bericht bestätigt keine solche Entscheidung.

## 7. Beleggrenzen

Private Belegorte, Rohinventare, Geräte-/Sitzungsdaten und Prüfkommandos sind aus dieser Lesefassung entfernt. Der Bericht hält nur die historischen Befunde und ihre fachlichen Grenzen fest.

**Keine F04-Abschlussausführung, kein Learner, keine Erfahrung oder Modellaktualisierung, keine allgemeine Regression, kein Suspend/Neustart, keine Netz- oder Systemkonfigurationsänderung und kein Commit, Push oder Merge. EXP-G02 bleibt HOLD. EXP-G03 bleibt NOT AUTHORIZED. PRQ-10 bleibt HOLD-NOT-AUTHORIZED. MDP01 bleibt NOT AUTHORIZED FOR EXPLORATION. Keine Pilotfreigabe.**
