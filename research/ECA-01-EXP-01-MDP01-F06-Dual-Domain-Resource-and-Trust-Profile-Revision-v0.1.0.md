# EXP-01-MDP01-F06 – Dual-Domain Resource and Trust Profile Revision

> **SBC-07 · Nur zur Prüfung.** Historische Lesefassung. Befunde, Fristen und Sperren gelten für den beschriebenen Stand. Hashes im Text binden die damaligen Originale. Die Links führen zu den geprüften Lesefassungen oder den Originalverzeichnissen. [Zuordnung und Grenzen](ECA-01-EXP-01-SBC-07-Dual-Domain-Integration-Development-Checkpoint-v0.1.0.md).

v0.1.0 · **PROSPECTIVE – OWNER DECISION REQUIRED** · Eine beaufsichtigte interne W0-Sitzung auf dem Debian-Notebook

**Entwurfsempfehlung C mit elf Tasks bei festen Blättern.** Fünf Verwaltungsrollen müssen gleichzeitig mit dem Writer bestehen können. Vier weitere Plätze decken den von F05 benannten F02-Überlappungsfall. Ein sechster A-Platz deckt den seriellen Nachaudit und Publisher. Dafür genügt rechnerisch der bisherige Speicher-, VA-, CPU-, Zeit- und Schreibrahmen. Die Passung am Ziel und die unabhängige Schließung sind offen. Die Empfehlung setzt eine neue Taskentscheidung voraus. Fehlt bereits die kontrollierte Erstgeburt oder die externe Abschlussinstanz, bleibt auch C gesperrt.

**P1 PASS · SCP01 BLOCKED · P2 BLOCKED · EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED.** Reine Profilstudie ohne Ausführungsrecht.

## 1. Quellenstand und Aussagegrenze

Verbindliches Soll laut Auftrag für SBC-06 Resource Domain and SCP01 Development Checkpoint:

- Commit `418fe2c064857e6dff796af8427300c5512d5b50`
- Tree `1ac8a72911bb819d8667ac1a860c2068f5482f60`

**Checkpoint-Bindung offen.** Lokaler HEAD ist SBC-03 (Präfix 8da85ae). Der angeforderte Commit und Tree waren lokal nicht auflösbar, der SBC-06-Bericht im verfügbaren Bestand nicht auffindbar. Die nachfolgenden lokalen Entwicklungstexte sind teilweise unversioniert. Weder Veröffentlichung noch Bytegleichheit des Gesamtstands mit SBC-06 sind verifiziert. Vor Übernahme ist der Bericht gegen das vollständige gebundene Paket einschließlich Positivliste, Ausschlüssen und historischen Fassungen zu prüfen. Bei Abweichung erneute Bewertung. Keine Ersetzung historischer Quellen durch lokale Fassungen.

Lesebasis unter research/, jeweils v0.1.0. Die Kürzel in den Tabellen beziehen sich auf diese Berichte.

- MDP01 Minimum Development Profile §§3–5 für den ursprünglichen Vorschlag, F05 Final Readiness Review §§1–5 und F05-R01 Owner Profile Acceptance für das gewählte Profil und die Grenze des synthetischen Acht-Schritt-Pfads.
- Development Scope and Acceptance Boundary Review §§5–7, B2 Owner Profile Acceptance und B2-F01-R01 Evidence Binding and Strict Journal Validation Hardening F1–F3 für Rollen, Außenstatus, Verbrauch und C1.
- R08-B01 Bounded Resource Domain Implementation and Synthetic Qualification §§2–7, R02 Bounded Process Topology Target Probe Plan, P1 Debian Target Qualification und P2 Bounded Process Topology Target Probe Plan für Topologie, Kernelvertrag und Zielreichweite.
- P2-R01 Birth-Time Resource Enforcement and Independent Stop Binding §§3–5, P2-R02 Proportionate Bootstrap and Failure Closure Boundary Review, SCP01 Minimal Systemd Component Probe Plan und SCP01-R01 Minimal Start Path and Target Preflight Preparation für Erstgeburt, Rückfall und Abnahme.

Lokaler SHA-256-Abgleich durch Lesen der Dateien: zwölf MDP01-Manifeste mit 230/230 Dateizeilen, B01 §7 42/42, B2-F01-R01 34/34 Einzelpfade und 7/7 Sammeldigests über die binären SHA-256-Werte in Pfadreihenfolge. B2 bindet den Scope Review, alle fünf SCP01-Quelltabelleneinträge passen. SCP01-R01 bindet P1 und SCP01 sowie beide wiederhergestellten P2-Texte mit den dort ausgewiesenen Digests (R01 83256f56…, R02 cb5bdc46…). Historische Namensabweichungen der Wiederherstellungen nach Digest aufgelöst. Lokales B01 beginnt mit 541b8ce5, die historische SBC-05-Lesefassung laut P2-R01 mit 19b8a693. Frühere Ziel-, Binär-, Archiv- und Git-Befunde bleiben Berichtsangaben. Keine neue Zielmessung oder Testausführung.

## 2. Wo die gemeinsame Grenze wirkt

Das ursprüngliche Minimum skizzierte fünf Tasks, 640 MiB VA und 1 MiB Evidenz. Vergleichsbasis ist das später angenommene F05-Entwicklungsprofil. Der statische Learner hält neun Beobachtungs-Aktions-Kontexte mit je drei Zählern und begrenzten Verlustangaben. Der Zustand wächst innerhalb dieses Modells kaum. Interpreter, dynamischer Loader, Isolation, Transport, persistente Transaktionen und Überwachung bestimmen die Auslegung. F05 dokumentiert für acht Schritte 6,933 s bis Publisher-Cleanup, vier gleichzeitig beobachtete Tasks bei 42 Identitäten, 189.832 KiB summierten VA und 141.032 KiB Summen-RSS. Der Audit endete mit 2. Die Stichproben verfehlen kurze Geburten und enthalten geteilte Seiten. Sie liefern weder Gruppenladung noch eine 32-Schritt-Garantie.

P2 zählt drei äußere Rollen plus R06-run, F04 und Writer. Sechs plus ldd und Loader ergeben acht. Eine weitere Subshell, ein Messclient oder Launcher mit gleichzeitigem Bootstrap und Namespace-Init würde neun benötigen. Vier gleichzeitige F02-Identitäten ergäben zehn. Die reale Überlappung bleibt Messfrage. Ein systemd-Stub, der per exec eine Basisrolle wird, belegt deren Platz durchgehend. Zusätzliche Executor, Threads, Teilstarts und noch belastete Exit-Slots zählen separat. Die Ablehnung eines Forks schützt das Limit und kann zugleich den einzigen vorgesehenen Stopphilfeprozess verhindern.

Das ist ein echter Verfügbarkeitskonflikt. Gemeinsame Speicherladung durch Stage-Cache, Pipes und Scratch kann die Aufsicht verdrängen, verbrauchte CPU-Quote die Reaktion verzögern. Für eine tatsächlich eingetretene Speicherknappheit fehlt der Zielbeleg. Überproportional wäre es, jede mögliche Loader-Spitze vor einer inert begrenzten Messung exakt vorherzusagen, zwingend eine neunte Geburt zu provozieren oder den gesamten P2-Fehlerkatalog an sleep zu prüfen. Unverzichtbar bleiben die harte Grenze vorab und die vollständige Bilanz des beobachteten Pfades. Die letzte interne Rolle kann ihr eigenes Ende nicht bezeugen.

## 3. Rollen und Vertrauen

Zuordnung nach Funktion und tatsächlichem Prozessbild. A bezeichnet Administration, W den geschützten Arbeitsbereich. Jede Zeile benennt den alleinigen Kostenträger. Ein integrierter Funktionsanteil teilt dessen Slot nur bei tatsächlicher Ausführung im selben Thread.

| Domäne | Rolle | Befugnis und Grenze |
|---|---|---|
| A | Vorbestehender Hostmanager PID 1, allgemeiner Bus und tatsächlicher Host-Reaper | Allgemeine Hostbasis für Objektanlage, Lebenszyklus und Reaping. Bestehende Dienste als gemeinsame Abhängigkeit ausweisen. Jede zusätzliche sitzungsbedingte Geburt kostet A-Kapazität. |
| A | Sitzungsbeobachter R08-A, B2-R01-Prüfinstanz, Messung und Cleanup | Ein bereits wartender Prozess erfasst echten Wait und prüft Evidenz. Kein neuer B2-Worker. Nur gebundene Lesezugriffe und eigene Abschlussbelege. |
| A | Separater Stoppkanal | Vorab lebender, vom Writer und F04 unabhängiger Zugriff auf das gebundene Objekt. Keine Journalarbeit. |
| A | Bash → R06-Entry, R06-run, F04-Aufsicht | Drei Plätze einschließlich Zulassung, Verbrauch, Kanalgrenzen und serieller Phasensteuerung. F04 erhält ausschließlich gebundene Start-/Abbruchrechte. |
| A | Administrativer Startstub, systemd-executor, gegebenenfalls Auftrags-, Mess- und Rückbauhelfer | Nur feste Einrichtung und zulässiger Bildwechsel. Ersetzen einen A-Slot oder benötigen einen freien A-Platz. Keine parallel vorausgesetzte CLI. |
| A | F04-Nachaudit und Publisher | Je ein eigener serieller Prozess nach Writer-Ende, prospektiv im sechsten A-Platz. Audit liest Primärdaten und schreibt nur sein Auditdokument, Publisher nur Abschlussdokument. Kein Lernupdate. |
| W | R02-Writer bzw. persistenter F03-Einzelwriter mit Session-Controller, W0-Dispatch und Commitprüfung | Ein Hostprozess. Exklusiver Zugriff auf Erfahrungsdaten. Kein zusätzlicher DB-Dienst. Schrittprüfung im Writer bleibt W. Kein Recht auf Zulassung, Friständerung oder Managersteuerung. |
| W | Originalstaging, ldd, Shells, Subshells, ELF-Loader, Filtererzeugung | Arbeitsabhängige Vorbereitung mit W-Ladung. Keine privilegierte Vorverlagerung. |
| W | F02-unshare → Bubblewrap, Bootstrap, Namespace-PID 1, Learner bzw. inerter Stellvertreter | Jede lebende Identität zählt. Nur isolierter Protokollzugang für den Learner. Namespace-PID 1 ist ein eigener Task. |
| W | Dienstkind für den Writer einschließlich seines etwaigen Executors | Schon der erste Stub dieses Pfads unter W. Ein A-Executor darf per exec ausschließlich A fortsetzen. |

Der Owner bezeugt und stoppt über den gebundenen A-Kanal. Jedes dafür eigens gestartete Werkzeug fällt unter A. Die allgemeine Hostfunktion darf keine sitzungsspezifische Aufsicht verdecken. R02 begründet die Einbettung des Writers, F05 die serielle Folge Writer, Audit und Publisher. B2-R01 bindet die äußere Prüfung an R08-A. Die Verlagerung der nachgelagerten F04-Kinder nach A erfordert neue Eltern-, FD- und Wait-Belege. Insbesondere darf ein noch wartender R06-Parent nicht vorzeitig abgezogen werden.

## 4. Drei verbindlich zu prüfende Hüllen

Alle Zahlen sind Obergrenzen. Reihenfolge A/W/Summe, Speicher und VA in MiB, CPU in µs je 100.000 µs ohne Burst. Variante A erlaubt beiden Seiten den gesamten Rest des gemeinsamen Topfs. Die Maxima sind dort nicht addierbar.

| Variante | Tasks | memory.max | VA pro Hostprozess A/W | VA je Domäne und gesamt | cpu.max |
|---|---|---|---|---|---|
| A gemeinsames F05-Blatt | 8/8/8 | 384/384/384 | 256/256 | 2048/2048/2048 | 100000/100000/100000 |
| B feste Teilbudgets | 5/3/8 | 128/256/384 | 256/256 | 1280/768/2048 | 25000/75000/100000 |
| C Geschwister mit eigener A-Grenze | 6/5/11 | 128/256/384 | 128/256 | 768/1280/2048 | 25000/75000/100000 |

Jeweils pids.max einschließlich TIDs, null Swap in jeder Gruppe und gesamt, keine Vorlast oder zswap-Ausweichladung, Core 0. VA weich und hart ab Geburt für jede in §3 genannte Sitzungsrolle gemäß Hostspalte einschließlich Staging und Stub. Für alle F02-Rollen bereits vor erster Geburt höchstens 128 MiB. CPU je Hostprozess 120 CPU-s, F02 8 CPU-s. Die konservative Rechnung zählt auch W-Helfer zum Hostwert. C benötigt gerade deshalb eine niedrigere A-Grenze. Anfangsmappings, Vererbung und Verbot des Anhebens sind Voraussetzungen. Ein unbeschränkt geerbtes PID-1-Abbild widerlegt diese Rechnung auch bei sofortigem exec.

**A.** Im gemeinsamen Blatt passen sechs Grundrollen und zwei Helfer. Auch der serielle Nachaudit passt. Für Stopp und Beobachtung müssen zwei der acht Plätze schon leben. Für sie sind null MiB, null CPU-Quote und null zusätzliche Geburten exklusiv geschützt. Ein gemeinsamer OOM kann beide treffen. Die Fehlerreserve besteht aus Zeit und gesperrten Abschlussbytes.

**B.** Fünf A-Plätze schützen die Grundrollen, drei W-Plätze erlauben Writer plus zwei Helfer. Der sechste administrative Platz für die seriellen Abschlusskinder fehlt. 6/2 ließe nur einen Helfer neben dem Writer zu. Für sechs A- und drei W-Plätze wären selbst bei sicher zwei Helfern neun nötig. Ein dynamischer Austausch nach sicherer Leerheit kostete eine neue Berechtigungs- und Übergabeprüfung und hilft bei vier F02-Tasks während der Arbeit nicht. B scheidet für die feste Originalfolge aus.

**C.** Fünf plus fünf genügt für die Arbeit, sechs plus null für den Nachlauf. Zehn wäre das momentane Minimum bei vier F02-Tasks und perfekter Serialisierung. Ein gemeinsamer Eltern-Cap von zehn über 6/5 würde aber bei fünf W und sechs A einen Platz überbuchen. Wegen Teilstart und Fehlerabschluss empfiehlt F06 den kleinsten statischen Schnitt ohne Umschaltung und ohne Entzug eines Stoppplatzes. **Elf ist die Summe der harten Blattgrenzen, zehn die geplante Arbeitsspitze.** Der sechste A-Platz darf während der Arbeit höchstens einen vorab gebundenen temporären Helfer aufnehmen. Vor Audit oder Publisher ist dessen Freigabe nachzuweisen. Eine sechste W-Geburt bleibt ausgeschlossen. Belegt der Originalpfad später höchstens drei gleichzeitige Helfer, ist vor Annahme 6/4 mit zehn erneut vorzuziehen. Die vier Identitäten sind ein konservativer Entwurfsfall. Mehrbedarf führt zur Sperre.

128 MiB A entsprechen zwei SCP01-Kontrollrahmen für kleine Stopp-/Beobachtungsfunktionen und die übrige Steuerung zusammen. Als zu prüfende interne Aufteilung in B und C gelten 32 MiB und 10000 µs für den bereits lebenden Rückfall, 96 MiB und 15000 µs für den Rest, bei C also ein Stoppblatt mit einem und ein Steuerblatt mit fünf Tasks. B hat vier Steuerplätze. Der Rückfall muss ohne Fork, Python-Neustart, Dateizugriff oder spätes Nachladen auskommen. CPU-Quoten begrenzen Verbrauch. Die Wahl eines Viertelkerns orientiert sich an der ruhenden Kontrollarbeit und bedarf eines Latenzbelegs. 256 MiB W übernehmen die P2-Speichergröße für Stage, Controller und isolierten Teilbaum. Bei 48 MiB voll geladenem Stage und 16 MiB Scratch verbleiben rechnerisch 192 MiB für übrige Ladungen. Die Verteilung ist eine Passungshypothese. Kein Nachborgen. Vorab insbesondere Python-Audit unter 128 MiB VA und A-Cache beim Replay prüfen.

### Gemeinsame Nebenbudgets für A, B und C

| Größe | A-Anteil je Variante | W-Anteil je Variante | Gemeinsame Sperre |
|---|---|---|---|
| Kumulative kontrollierte Hostwrites | 1 MiB einschließlich Messung, Audit, Veröffentlichung und Außenbelegen | 121 MiB aus 48 Stage, 8 Filter, 64 SQLite und 1 sonstigen Belegen einschließlich Canary | 122 MiB zugeteilt von 128 MiB. 6 MiB gesperrt. Innerhalb des A-MiB bleiben 24 KiB für vier äußere Dateien, davon 4 KiB unverfügbar bis Schluss oder Vorfall. |
| Persistente Evidenz | Außen 24 KiB/4 und aus dem privaten Bestand die gebundenen Audit-/Veröffentlichungsslots | Rest des privaten Bestands einschließlich Journal, Pending und Sidecar | Ein gemeinsames privates Inventar 1.086.464 B/170 plus außen 24.576 B/4 = 1.111.040 B/174. Prospektiv A und W je höchstens 1 MiB sonstige Writes wie oben. Keine doppelte Nutzung eines Namens. |
| Temporäre Spitze | Außen 4/12/4/4 KiB für Eintritt, stdout, stderr, Schluss | Stage 48 MiB/256, ein Filter 128 KiB, Canary 31 B | Mit privatem Bestand 51.573.791 B/432. Separat W-tmpfs 16 MiB, 64 KiB je Datei, wirksames Inodelimit. A-Scratch 0. |
| Fehlerreserve | Bereits aktive Beobachtung und Stopp, Schlussdatei, letzte 60 s unter absolutem Ende | Keine neue Hilfsgeburt erforderlich, kein Update, angebrochene Belege erhalten | A gemeinsam gefährdet, B und C mit obigem Rückfallblatt. Reservierte 4 KiB auch bei Abbruch verfügbar halten. |

Die privaten F04-Slots f04-audit.json und f04-closure.json beanspruchen in A 4 + 8 KiB. Damit ergeben sich einschließlich Außenbelegen für A 36.864 B/6 und für W 1.074.176 B/168. Die Aufteilung der 2 MiB sonstiger Writes ist neu zu prüfen. Für jeden Zielnamen vor Zulassung Eigentümer und F05-Einzelcap binden. DB und DELETE-Sidecar je 128 KiB. Schreibanforderungen einschließlich Teilversuch, Wachstum und Wiederholung vorab ohne Erstattung unterhalb SQL buchen, Metadaten-, Sync- und Löschoperationen begrenzen. Keine freien Logs oder Dumps. Mindestens 64 MiB und 1.024 freie Inodes vorab, gesonderter Platz bei getrenntem Mount. Voller Datenträger kann die Schlussannahme verhindern. Der Stopp darf davon nicht abhängen. F01 2.048 B je Frame inklusive LF, F02 7.170 B je Start, insgesamt 458.880 B, 4 KiB Kontrollpipe je Phase. Überlauf sperrt. Die logischen Caps ersetzen keine physische Quote.

**Zeit für alle drei Varianten.** Externes CLOCK_BOOTTIME-t0 vor erster sitzungsspezifischer Einrichtung, Bindung und I/O. A und W teilen 120 s Arbeit inklusive Start und Nachaudit, 60 s allein für Schluss, 180 s absolut. F02-READY 3 s, Austausch 5 s unter Arbeitsrest, lokaler Fehlerabbau 3 s unter Außengrenze. Bei frühestem Auslöser a einschließlich Arbeitsende gilt D = min(a + 60 s, t0 + 180 s). Sofort sperren und stoppen, zusätzlich prospektiv spätestens D minus 5 s bei Resttasks gruppenweit eskalieren. Die Reserve ist keine Wartefrist.

**Gesonderte Kandidaten.** P2 hat acht gemeinsame Tasks, 256 MiB, 50000/100000, null Swap, 2 GiB VA, 20 s Arbeit und D = min(a + 10 s, t0 + 30 s, a + 60 s, t0 + 180 s) mit fünf Sekunden Eskalationsreserve. Auch für eine spätere abgeleitete Kurzprobe bleiben diese Zeitgrenzen verbindlich. B und C ändern die P2-Verteilung und überschreiten dessen RAM- und CPU-Werte, C auch die Taskzahl. Eine solche Probe braucht einen eigenen Vertrag. SCP01 kalkuliert separat eine bestehende Kontrolle und einen Task für Stub → sleep, 64 + 32 MiB Gruppenlimits, 128 + 64 MiB VA nach exec, einen halben plus einen Viertelkern und 64 KiB technische Belege mit 8 KiB Abschlussreserve. Dort gilt ab erstem Stoppanlass D = min(a + 8 s, t0 + 13 s) mit direkter Eskalation spätestens a + 2 s bei Resten. Diese Werte qualifizieren keine W0-Rolle.

## 5. Durchsetzung und Übergabe

**Objektwahl.** Ein gemeinsamer leerer cgroup-v2-Elternknoten mit festen Kindern vereinfacht die Gesamtgrenze. Ein Elternlimit unter der Summe, fremde Mitglieder, hierarchisches Throttling oder ein gemeinsamer OOM-Kill können beide treffen. Empfohlen sind für C zwei exklusiv begrenzte Geschwister unter einem ausreichend ausgestatteten Vorfahren, A mit getrenntem Rückfallblatt. Die Summen folgen aus disjunkten Grenzen. Bei eigener Sitzungsslice mindestens 11 Slots, 384 MiB und ein Kernäquivalent effektiv verfügbar, keine fremden Lasten, kein gemeinsames OOM-Gruppenziel. Bei getrennten Zweigen jeden gemeinsamen Vorfahren bis zur Wurzel auf konkurrierende Limits und reale Restkapazität prüfen. Nicht delegieren. Kein Schreibzugriff von W auf cgroupfs, Bus, Manager, A-Signale, pidfds oder fremde Deskriptoren. Getrennte Rechte auch bei gleicher ursprünglicher UID nachweisen.

**Zulassung in vier Schritten.**

1. Vor t0 müssen allgemeine Infrastruktur und unabhängige Fristübernahme verfügbar sein. Ab t0 zählen auch administrative Auftragsarbeit, Fehlstart und Verbrauch. Vorbestehende sitzungsspezifische Prozesse vollständig in A einrechnen, ihre eigene begrenzte Herkunft nachweisen. Seriennummer, Boot-ID, Host, Binär- und Quellpins, InvocationID, Inode, Vorfahren und gehaltene Objekt-FDs festlegen. Versuch exklusiv und dauerhaft einmalig verbrauchen. Keine Netz- oder fremden IPC-Wege. Beaufsichtigtes Suspendprofil und wirksame Sperren beibehalten.
2. Administrative Einrichtung nur aus vorab gebundener Quelle unter A. P2-R01 und SCP01-R01 beschreiben nach fehlgeschlagenem direkten Spawn und threaded-Prüfung einen zweiten pidfd_spawn mit 0x8 statt 0x108. Dabei entfällt die garantierte Zielplatzierung. Type=exec, spätere Migration und korrekte Rücklesung nach exec lassen eine Lücke. Alle erreichbaren Zweige müssen vorab entweder direkt begrenzt gebären oder vor Geburt abbrechen. Ein ungebundener PID-1-Fork sperrt auch A. Keine Shell vor der Hülle.
3. Vor W-Geburt beide Blätter und Vorfahren rücklesen, leeres W halten, Rechte und unveränderliche Grenzwerte prüfen, Frist und Stopprechte unabhängig quittieren. Zulassung an exakt einen Digest, Versuch, Objektgeneration, Restzeit und erlaubte FDs binden. Nur ein festes minimales Setup-Bild unter bereits wirksamer äußerer Isolation zulassen. Vor jedem Arbeitsbild alle rollenspezifischen Filter, Mounts, Identitäten, Offline- und Kanalgrenzen wirksam prüfen. Bei F02 keine Learner-Instruktion vor vollständiger Leaf-Isolation. Kein W-Code im A-Stub, keine nachträgliche Migration zum Reparieren eines Fehlstarts.
4. Eine einmalige Freigabe nur bei fortbestehendem Gatter und ohne Stoppereignis. Sperre muss gegen konkurrierenden Start, Dispatch und Update wirksam sein. Eine vorherige Uhrabfrage allein lässt ein Rennen. Fehlende Bindung, Rechteänderung oder Teilstart verbraucht den Versuch, schließt das Gatter und löst den Fehlerabschluss aus. Keine neue Uhr.

**Geburtsregel.** Empfohlen bleibt die harte Gesamtwirkung ab erster zurechenbarer Geburt einschließlich Mappings und Einzelgrenzen. Neu zur Entscheidung steht die begrenzte administrative Quelle für reine A-Bilder. Eine Erlaubnis für einen zunächst außerhalb aller Limits geborenen Stub, eine spätere VA-Absenkung oder eine Zeitlücke wäre jeweils eine eigene materielle Lockerung. Keine davon ist eingerechnet. Insbesondere löst die Vertrauensstellung von PID 1 keine Begrenzung seines Kindes aus.

**Ausfallabschluss.** Beobachter und Rückfall halten vorab gebundene Zugriffe auf dasselbe W-Objekt. Bei voller W-Gruppe ohne neue Geburt Eintritt schließen und über verfügbares cgroup.kill oder gleichwertig gebundenen Managerzugriff den ganzen Teilbaum treffen. Keine Abhängigkeit von Writer-Lock, Konsole, Journal, neuem Busclient oder erfolgreichem Antwortverkehr. Bei F04-Verlust handelt der Rückfall, bei Verlust des Beobachters schützt die vorab zuständige Außeninstanz auch die übrigen A-Rollen. Sie muss den frühesten Owner-Stopp, Aufsichtsverlust und ausbleibenden Fortschritt eigenständig zeitlich binden. RuntimeMaxSec ab Dienststart, Timer mit neu zu startendem Helfer und bloßes KillMode reichen dafür nicht.

W bis zur bestätigten Leerheit halten. Signalresultat, tatsächliches Ende, Wait des zuständigen Reapers, EOF aller Kanäle, letzte Zähler, populated=0 und Identität vor Entfernung getrennt sichern. Normal erst danach serielle Nachprüfung und Publikation. Für A muss eine bereits vorhandene allgemeine Instanz jenseits der beiden Blätter Exit des letzten Beobachters, Leerheit, Rückbau und Rücklesung bestätigen. Ein zusätzliches sitzungsspezifisches Schlussprogramm zählt wiederum zu A und verschiebt das Problem. Fehlt diese allgemeine Funktion, bleibt die technische Kette offen. Physischer Sicherheitsrückbau darf nach einem Fehler weitergehen. Ein später Stoppauftrag, Signalempfang oder späteres leeres Blatt heilt weder Fristbruch noch fehlende Evidenz.

## 6. Wissenschaftliche Annahme und Restrisiken

Eine frische, vorab verbrauchte Zulassung, höchstens 32 begonnene Versuche einschließlich Fehlversuchen, je höchstens 32 Dispatches, Commits und Updates, höchstens 64 serielle Starts, ein ausstehender Request. Kein Netz, keine Außenaktion, keine Pilot-Seeds. Learner ohne Hostpfade, Journal, Evaluationswahrheit, verborgenen Zustand oder Übergangstabellen. Nur deklarierte Priors, freigegebene Beobachtungen und Aktionen, autonome Wahl, echte W0-Rückmeldung nach fixierter Vorhersage. Keine A-Telemetrie im Modell.

Intent und Head binden, Commit, Sync einschließlich Verzeichnis, Receipt, Readback und Präfixaudit vor genau einem Update. Fehler stoppt auch bei sichtbarer Zeile. Nach Writer-Wait frische lesende Bindung, strikte kanonische Rohbytes vor Replay einschließlich Ablehnung doppelter Schlüssel, Genesis-Rekonstruktion aller Schritte und exakter Vergleich von Modell, Heads, Checkpoints, Frames und Prozessberichten. Manifest-Digest und persistente UUID getrennt prüfen. Kein Pending, unerwartetes Sidecar oder Ersatzjournal beim Erfolg.

B2-R01 verlangt den tatsächlichen äußeren Rückgabewert 0 aus dem wartenden Beobachter, gebunden an Wait, vollständige Konsole, Exitdatei, Audit, Verbrauch und Ergebnis. Einmalidentität auch bei entferntem HOLD gesperrt halten. Vollständigen identischen Bestand vor und nach Operatorantwort bis Entscheidung prüfen. C1 betrifft ausschließlich unentdeckte Änderung im letzten Übergang zur Annahme. Keine Erweiterung auf bekannte Lücken, Commitintegrität oder wissenschaftliche Verwendung. Späteren Verlust dokumentieren und Weiterverwendung sperren. Jede Abweichung einschließlich Belegverlust, Restprozess, unerlaubtem Schreiben oder Fristfehler führt zu terminalem HOLD. Präfixe und Vorfälle erhalten, keine Reparatur, Wiederaufnahme oder automatische Wiederholung.

Mindestens ein vollständig gebundener echter Schritt ist für den internen Machbarkeitsbefund erforderlich. Die 32er-Hülle erweitert weder die vorhandenen 8/16-Formate noch das historische 20-Start-Limit von F02 automatisch. Bis zur passenden Bindung gilt die engere ausführbare Grenze. Keine Policywertung, Pilotqualifikation oder Änderung der ECA-01-Anforderungen.

| Restrisiko | Wirkung und Abnahmeschwelle |
|---|---|
| Gemeinsamer Kernel, Host-OOM, Vorfahrenquote, suspendierter oder nicht disponierbarer Host | Maxima reservieren keine Laufzeit. Vorlast, Druck, Ereignisdeltas und BOOTTIME prüfen. Unbelegte Fristwirkung sperrt. |
| A-interner OOM oder gemeinsame Manager-/Busstörung | Separater Stopp mit vorgehaltenem Speicher und direktem Objektzugriff. Gemeinsame Abhängigkeit beider Stoppwege offenlegen und Ausfall prüfen. |
| Ununterbrechbare I/O, verlorener Reaper, voreilige Unit-GC | Signal kann wirkungslos bleiben. Objekt bis zum vollständigen Befund halten, fehlenden Schluss als offenen Vorfall erhalten. |
| Privilegierter Fehlstart, FD-Leck oder wiederverwendeter Name | Feste Bilder und Rechte, Identität über die gesamte Lebensdauer, bei Drift sofort sperren. |
| VA-Anfangsbild, unerwartete Helfer oder geteilte Cache-Ladung | Vollständige Geburtsfolge, Erstbelastung und Kernelzähler beider Blätter prüfen. Kein spontanes Erhöhen. |
| Evidenzmedium voll oder verändert | Reserve vorab schützen, Verbrauch und Inventar rücklesen, kein Ersatz-PASS durch Operatorzeugnis. |

## 7. Qualifikationsdelta

Historische PASS-, PARTIAL-, FAIL- und HOLD-Befunde gelten jeweils für ihre damaligen Objekte und Umfänge. Auch ein später erfolgreicher Teilpfad ändert sie nicht.

| Bestand | Direkt nutzbar bei bestätigter Identität | Neu oder weiter offen |
|---|---|---|
| F01, F02, F03 | Modellrechnung, Protokoll, bereits qualifizierte identische Leaf- und lokale Persistenzmechanismen | Vererbung, neue Eltern, FD-Grenzen, W-Ladung, Dauerhaftigkeit und Replay im gebundenen Pfad |
| F04/F05 | Serielle Phasen und historische Messpunkte, Audit-Exit 2 bleibt HOLD | Korrigierter Manifestvergleich im Gesamtpfad, sechster A-Platz, Subreaping und Außenabschluss |
| R06, R08-A, B2-F01-R01 | Verbrauchs-, Wait- und Journalregeln, historische synthetische 55/55 | Tatsächlicher Außenstatus bei Domänenwechsel, Kanalverlust, Einmaligkeit, C1-Inventar und Rückbau |
| B01 | 44 synthetische Fälle als Vertragsreferenz | Zwei Blätter, Vorfahren, Charge, getrennte Limits und Stopprechte neu binden. Acht-Slot-Modell deckt elf nicht ab. |
| P1 PASS | Leere administrative Slice auf Debian 13.7 mit systemd 257.13, damalige Anlage und Entfernung | Neue Identitäten, abgeschnittene Rückbauzeile, Bindung des Zielcheckouts, effektive Geschwisterlimits und reale Geburten |
| P2-R01/R02 BLOCKED | Spawn-Analyse und zeitlicher Fehlervertrag | C nimmt W den Zugriff auf Stoppslots und erlaubt mehr Überlappung. Ausweichzweig, Anfangsmappings, unabhängige Auslösung, Reaping und letzter Außenbeleg bleiben offen. |
| SCP01 und R01 BLOCKED | Getrennte Kontrolle als Planmuster, feste Ein-Task-Probe | Schon dort besteht Trennung. Fehlende vorbestehende Kontrolle, Quellgrenze, direkter Zugriff, Frist und Retention bleiben eigene Gatter. Ein beobachteter Zweig belegt keinen anderen. |

## 8. Kürzester weiterer Weg nach separater Entscheidung

1. SBC-06 vollständig binden. Am gepinnten Debian-Stand nur die zwei entscheidenden Vorfragen klären. Kann der vorhandene systemd-Pfad jeden ersten Stub einschließlich Ausweichzweig begrenzen und kann eine vorhandene Instanz vor t0 unabhängig stoppen und nach letztem Exit bezeugen? Bei negativem Befund hier enden. Kein allgemeiner Supervisor als Ersatzprojekt.
2. Nur bei geschlossenen Vorbedingungen und neuer Einzelgenehmigung SCP01 im eigenen engen Vertrag als inerten Start-, Frist- und Rückbaubeleg nutzen. Ist ein gleichwertiger gebundener Beleg bereits vorhanden, die identische Komponente übernehmen. Kein Vorgriff auf P2.
3. Danach separat entschiedene inerte Topologieprüfung mit B01-Zählern, R08-A-Beobachtung, Originalstaging und genau einem isolierten Platzhalter. Geburt bis Slotfreigabe einschließlich aller Fehlstarts, RAM-Spitzen, VA, Quoten und Cleanup erfassen. Bei READY unabhängige Stoppwirkung eindeutig zuordnen. Nur den beobachteten Pfad bewerten. Bei geringerer belegbarer Spitze den festen Schnitt verkleinern.
4. Nur die geänderten Grenzen gezielt absichern. Teilstart, volle W-Belegung bei blockiertem Writer und Verlust der primären Aufsicht, Ausfall der äußeren Beobachtung sowie verspäteter Abschluss mit zwingendem HOLD. Nachaudit und Publisher seriell unter A einschließlich echtem Exit, Negativfall für Evidenzverlust und Rücknahme beider Blätter prüfen. Keine Vermischung mit dem einzelnen historischen P2-Versuch. Danach neue Entscheidung über die verbleibenden unveränderten Zulassungsgatter.

## 9. Separate Owner-Vorlage · keine Autorisierung

**Stand aller Felder offen.** Eine Profilwahl erlaubt weder Bereitstellung noch Probe oder Sitzung.

| Einzeln zu entscheiden | Vorlage |
|---|---|
| Quellenbasis | SBC-06-Commit, Tree, Inventar und Differenzen bestätigt durch ___ am ___ |
| Profil | A / B / C / zurückstellen ___ · bei A oder B offene Kapazitätskonflikte ausdrücklich dokumentieren |
| Erhöhung | C gesondert 8 → 11 gleichzeitige Tasks (+3) für feste 6/5-Blätter ___ · keine Erhöhung der übrigen F05-Summen |
| Bindende Untergrenzen des Schutzes | 128 MiB A-VA je Prozess, RAM 128/256, CPU 25/75, Rückfall 1 Task innerhalb A, Schreibteilung und gemeinsame Uhr gemäß §4 ___ |
| Vertrauensumfang | A-Einrichtung, Startbilder, zulässige Managerrechte und nachgelagerte Prüfung gemäß §3 einzeln binden ___ |
| Erstgeburt | Durchgehende Grenzen beibehalten ___ · jede Ausnahme erfordert eine eigene neue Vorlage mit Zeitfenster, Quellgruppe, Anfangslast und Restrisiko |
| Qualifikationsgrenze | Abweichungen von P2 und SCP01 separat entscheiden ___ · unabhängiger Schlussbeleg und B2 einschließlich unverändertem C1 zwingend |
| Verantwortliche Person, Datum, gebundene Fassung, Entscheidung | ___ |

**PROSPECTIVE – OWNER DECISION REQUIRED.** Keine Entscheidung eingetragen.
