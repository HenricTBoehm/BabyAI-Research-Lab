> SBC-06 · BLOCKED. Alle Bash-Anleitungen sind prospektiv. Jede Ausführung erfordert eine separate Owner-Freigabe. Frühere Genehmigungen sind verbraucht.

# R08-B01-SCP01-R01 – Minimal Start Path and Target Preflight Preparation

v0.1.0 · 26.12.2026 · **BLOCKED · NOT AUTHORIZED FOR EXECUTION**

## Quellenbindung

Bytegetreue historische Chat-Wiederherstellungen, jeweils
vor Übernahme gegen den Owner-Sollwert geprüft. Zielnamen unter research/
mit Präfix ECA-01-EXP-01-MDP01-F05-R04-R08-B01-R02-P2- und Suffix -v0.1.0.md.

- Chatbericht → R01-Birth-Time-Resource-Enforcement-and-Independent-Stop-Binding-v0.1.0.md
  SHA-256 `83256f5652673e505982fac3a44b74ea6e25dc34291ce2100c3bfbf8a45099af`
- Chatbericht → R02-Proportionate-Bootstrap-and-Failure-Closure-Boundary-Review-v0.1.0.md
  SHA-256 `cb5bdc460690b841bf2edfd2a327358c44893bf8bcef9f944dd13189c683b0b6`

Keine Wiederholung. Quellenlücken und damalige lokale Binärbefunde gelten
im jeweiligen historischen Kontext. Der Fehlbestand im SCP01-Plan ist
damit für die beiden Berichtstexte geschlossen. Lokale Referenzen v0.1.0
(SHA-256):

- SCP01 Minimal Systemd Component Probe Plan
  `d9e3015bea080aba100b459a53d11ed941609ec6286ff56403e28a80a5ce7fbf`
- R02-P1 Debian Target Qualification
  `b6fb2ae888bde7a1acfbd9afc1d3f3a183ec027b18d0101b27527d2c4790ee6d`

P1 PASS umfasst administrative Bereitstellung, leere Konfiguration und
Rückbau auf Debian 13.7, 6.12.122+deb13-amd64, systemd 257.13-1~deb13u1.
Abgeschnittene Rückbauzeile und Zielcheckout bleiben offen. Boot,
InvocationID und Inode neu ermitteln. Die damaligen acht Slots helfen
bei der heutigen Ein-Task-Frage nicht.

## Entscheidung und Grenzen

Kandidat ist StartTransientUnit im Modus fail für eine Root-Slice,
danach genau ein Type=exec-Dienst darin mit direktem /usr/bin/sleep 15.
Der feste Dezimalwert begrenzt das Warten intrinsisch. Schedulerverzug
bleibt möglich. Kein scope mit vorab gestarteter Nutzlast. PID 1 muss
vor Spawn das Blatt mit wirksamen Grenzen realisieren und bei jedem
Einrichtungsfehler abbrechen. Type=exec bestätigt nur den Bildwechsel.

P2-R01 §3 beschreibt im posix_spawn_wrapper nach Fehler und
threaded-Prüfung einen zweiten pidfd_spawn mit Flags 0x8 statt 0x108.
Die geplante domain-Slice allein beweist weder das Ergebnis dieser Prüfung
für jeden Fehler noch die Bindung des tatsächlichen Blatt-FD. cg_attach
nach Geburt könnte die spätere Sicht korrigieren. Selbst wenn der Executor
die Aufnahme vor sleep erzwingt, bleibt der erste administrative Task
abrechnungspflichtig. Nur derselbe Task darf über systemd-executor zu
sleep werden. Separater Launcher oder ExecStartPre verbraucht eine Geburt.

Minimal erforderlich ist ein am gebundenen Manager belegter obligatorischer
clone3(CLONE_INTO_CGROUP) mit geprüftem Blatt-FD, bei jedem Fehler Ende
ohne Ersatzspawn, danach zwingende Mitgliedschaft bis exec. Falls die
vorhandenen Zweige dies nicht garantieren, braucht es genau diese
Eintrittssperre am Erzeuger vor der ersten Geburt. Ein Wrapper im Kind
kommt zu spät. Die im Plan beschriebene Außenvariante (eigene Quelle,
ein freier Slot, 64 MiB RAM und VA ab Geburt, null Swap, 0,5 Kern,
Eintritt binnen 2 s und früher Zugriff) fehlt bei PID 1 und bräuchte
gesonderte Owner-Bewertung. P2 verlangt weiterhin Schutz aller Geburten
einschließlich vererbter Limits und Mappings gemäß R01 §3.

### Kandidaten aus dem SCP01-Plan

- Slice und Blatt jeweils ein Slot, 32 MiB einschließlich Cache und
  Kernelkosten, null Swap und zswap, Viertelkern ohne Burst für kurzen
  Loaderstart und ruhendes Warten. Verschachtelte Last einmal zählen.
  Vorab belegte Passung für Executor, Isolation, Vorfahren und freie
  Hostreserve einschließlich Überschwingern erforderlich.
- Vor Nutz-exec weich und hart 64 MiB AS, 2 CPU-s, Core 0.
  PID-1-Mappings und Limits bis Absenkung separat erfassen.
  Lokales nobody/nogroup nur bei exklusiv gesicherter unprivilegierter
  Identität ohne weitere Gruppen oder fremde Signalgeber. Nur C-Locale,
  fester PATH und gebundene technische Variablen zulässig. Keine
  Loaderzusätze, weiteren FDs, IPC, Netzverbindungen oder Schreibziele.
  Namespace-Setup samt möglicher Helfer und automatischer Managerumgebung
  vorab prüfen. Die Optionen unten garantieren diese Gesamtheit allein
  nicht.
- Bestehende einthreadige lokale Administration außerhalb, ein Slot,
  128 MiB VA, 64 MiB RAM, null Swap, halber Kern ohne Burst.
  Zusammen zwei Tasks, nach exec 192 MiB VA und 96 MiB Gruppenrahmen.
  Bestehende allgemeine PID-1-, Bus- und Reapingdienste vertraut.
  Keine neu erzeugten Helfer. Bereits Bash plus ein busctl, systemctl,
  systemd-run oder Messclient überschreitet das Budget. Auch sequenzielle
  Clients kosten Geburten. Kein zusätzlicher Polkit-Agent, Pager,
  Namespace-Helfer oder Timerprozess zulässig.
- Vor t0 unabhängige besetzte lokale Eingriffsstelle auch bei Clientverlust
  und Managerstörung belegen. Vor S2 offenen Schreib-FD für cgroup.kill
  der frischen Slice dort sichern. Der FD in Bash allein geht bei
  Shellverlust verloren. Ein zweiter Bedienprozess erfordert eine
  ausdrückliche Profilentscheidung. Kein vorhandener Nachweis für eine
  einzige budgetkonforme Instanz mit Bus, pidfd, unabhängiger Frist und
  Ersatzgriff. Weder frühere SIGTERM-Wirkung noch Lasttest erforderlich.

## Gesperrte Bash-Phasen

Nur kopierbare Befehlsentwürfe für spätere manuelle Prüfung in derselben
bereits berechtigten lokalen Bash. Jeder Block scheitert absichtlich an
false. Keine Freigabe durch Entfernen der Sperre. Externe Programme zeigen
die gewünschten Operationen außerhalb der zulässigen Helferbilanz.
Bash allein liefert weder pidfd noch atomare Jobbindung oder Fristaufsicht.
Vor späterer Verwendung muss jede Sperre durch belegte Phasenprüfung
einschließlich einmaliger Zustandsfolge ersetzt sein. Jede Zeile mit
Fehler beendet die jeweilige &&-Kette. Keine nächste Normalphase nach
Fehler, auch bei unklarem Auftragsausgang. S5 ist ein eigener Notzweig.

### S0 – Read-only Preflight · gesperrt

```bash
false &&
export LC_ALL=C SYSTEMD_PAGER=cat &&
sl=scp01r01.slice &&
sv=scp01r01.service &&
root=/sys/fs/cgroup &&
anchor=$root/$sl &&
leaf=$anchor/$sv &&
IFS= read -r boot < /proc/sys/kernel/random/boot_id &&
printf '%s\n' "$boot" &&
uname -r &&
cat /etc/os-release /proc/1/comm /proc/1/limits /proc/1/cgroup &&
findmnt -T "$root" -o ID,TARGET,FSTYPE,OPTIONS &&
cat "$root"/cgroup.{controllers,subtree_control} &&
dpkg-query -W systemd libc6 coreutils &&
readlink -e /proc/1/exe /usr/bin/sleep &&
stat -Lc '%n %u %g %a %d:%i' /usr/bin/sleep /proc/1/exe &&
sha256sum /proc/1/exe /usr/bin/sleep /usr/lib/systemd/systemd-executor &&
systemctl --no-pager list-jobs &&
systemctl --no-pager list-units --all "$sl" "$sv" &&
systemctl --no-pager list-unit-files "$sl" "$sv" &&
[[ ! -e $anchor && ! -L $anchor ]]
```

Höchstens 30 s. Ausgaben manuell gegen vorab unabhängig gebundene
Sollbytes und Zielstand prüfen. Fehlen Sollwerte, STOP. ELF-Interpreter,
transitive Bibliotheken, geladene Managerobjekte, Paketzuordnung,
Pfadrechte, Preload-Dateien und feste Wirkung aus lokalen Unterlagen
prüfen. Offline, Aufsicht, Suspend-Schutz, Controller cpu/memory/pids,
zswap-Ausschluss, Reserven, freie Namen einschließlich Aliase, Templates,
generischer Drop-ins und sämtlicher Unit-Suchpfade sowie exklusive
Änderungssperre bis S7 verlangen. Keine ausstehenden Konflikte.
Durchgehend Boot, Lauf-ID, Sequenz und CLOCK_BOOTTIME samt Unsicherheit
binden. Vorab Signalabsender- und exec-Evidenz sowie Abschlusszugriff
sichern. Maximal 4 KiB je Eintrag, 64 KiB kumulativ vor jedem Schreiben
prüfen, davon 8 KiB Abschlussreserve. Ausgaben vor Übernahme begrenzen,
Journal separat bilanzieren. Keine fachlichen Daten.

### S1 – Administrative Provisioning · ÄNDERND · gesperrt

```bash
false &&
limits=(TasksMax=1 MemoryMax=33554432 MemorySwapMax=0 CPUQuota=25% CPUQuotaPeriodSec=100ms) &&
busctl --system --allow-interactive-authorization=no call org.freedesktop.systemd1 /org/freedesktop/systemd1 org.freedesktop.systemd1.Manager StartTransientUnit 'ssa(sv)a(sa(sv))' "$sl" fail 6 StopWhenUnneeded b false TasksMax t 1 MemoryMax t 33554432 MemorySwapMax t 0 CPUQuotaPerSecUSec t 250000 CPUQuotaPeriodUSec t 100000 0 &&
systemctl show "$sl" -p InvocationID -p ControlGroup -p ActiveState -p Transient -p DropInPaths -p Job &&
exec {dir}<"$anchor" &&
base=/proc/self/fd/$dir &&
exec {killfd}>"$base/cgroup.kill" &&
stat -Lc '%d:%i' "$base" "$anchor" &&
for key in cgroup.type cgroup.events cgroup.procs cgroup.threads pids.current pids.max memory.current memory.max memory.swap.max memory.swap.current cpu.max cpu.max.burst; do
  printf '%s\n' "$key" && cat "$base/$key" || break
done
```

t0 direkt vor Busauftrag. Binnen 2 s Jobabschluss, neue InvocationID,
active transient ohne Overrides, Mount-ID/Gerät/Inode und FD-Gleichheit
verlangen. Jede unvollständige Schleife sperrt. Domain ohne Kinder,
populated/frozen 0, leere PID/TID-Listen, Tasks und Speicherverbrauch
null, Grenzen wie unten. Schreib-FD ohne Testsignal unabhängig sichern.
Keine Weitergabe an fremde Clients. Bei Teilbereitstellung nur gebunden
schließen.

### S2 – Inert Component Start · ÄNDERND · gesperrt

```bash
false &&
systemd-run --system --no-ask-password --unit="$sv" --slice="$sl" \
  -p "${limits[0]}" -p "${limits[1]}" -p "${limits[2]}" -p "${limits[3]}" -p "${limits[4]}" \
  -p Type=exec -p Restart=no -p Delegate=no -p KillMode=control-group \
  -p KillSignal=SIGTERM -p TimeoutStopSec=20s -p RuntimeMaxSec=20s \
  -p LimitAS=67108864 -p LimitCPU=2 -p LimitCORE=0 \
  -p User=nobody -p Group=nogroup -p NoNewPrivileges=yes -p CapabilityBoundingSet= \
  -p ProtectSystem=strict -p ProtectHome=yes -p PrivateDevices=yes \
  -p PrivateNetwork=yes -p 'RestrictAddressFamilies=~AF_INET AF_INET6' -p 'SystemCallFilter=~@network-io' \
  -p StandardInput=null -p StandardOutput=null -p StandardError=null \
  -p 'Environment=LANG=C LC_ALL=C PATH=/usr/bin' /usr/bin/sleep 15
```

Nur bei vorab geschlossenem Spawn- und Helfernachweis. Konfliktmodus fail
und keine Ersetzung verbindlich prüfen, sonst systemd-run sperren.
Keine Hooks, Trigger oder Folgejobs. Manager-Timeout außerhalb des
Messfensters. Blockierender Client darf den Zugriff nie verzögern.

### S3 – Identity and Resource Readback · lesend · gesperrt

```bash
false &&
systemctl show "$sv" -p MainPID -p InvocationID -p ControlGroup -p ExecMainStartTimestampMonotonic -p Job -p Slice -p Restart -p KillMode &&
[[ ${pid-} =~ ^[1-9][0-9]*$ ]] &&
exec {child}<"$leaf" &&
stat -Lc '%d:%i' "$leaf" "/proc/self/fd/$child" &&
cat "/proc/$pid"/{stat,status,limits,cgroup} &&
sha256sum "/proc/$pid/exe" &&
od -An -tx1 "/proc/$pid/cmdline" &&
for group in "$leaf" "$anchor" "$root"; do
  for key in cgroup.type cgroup.events cgroup.procs cgroup.threads pids.current pids.max pids.events memory.current memory.peak memory.max memory.events memory.swap.current memory.swap.max cpu.max cpu.max.burst cpu.stat; do
    [[ $group == "$root" && $key == cgroup.* ]] && continue
    if [[ -e $group/$key ]]; then
      printf '%s/%s\n' "$group" "$key" && cat "$group/$key" || break 2
    fi
  done
done
```

pid ausschließlich aus gebundener Job-/Invocation-Rücklesung mit lebendem
pidfd übernehmen. Vor und nach Messung gleiche Startticks, Host-PID=TID,
UID/GID, ein Thread, exe, argv mit NUL-Trennung, Umgebung, FDs, Rechte,
VA und Limits prüfen. Exec-Zeit separat binden. Blatt und Slice jeweils
domain, nur diese PID/TID im Blatt, Slice direkt leer, jeweils populated 1,
pids.current/max 1, memory.max 33554432, Swap aktuell/max 0, cpu.max
25000 100000, Burst 0. Pflichtdatei fehlt oder Zählerverletzung gegenüber
Startstand ergibt Abbruch. Root nur aggregiert lesen, fremde Listen
auslassen. Schlafzustand allein identifiziert keinen ersten Warteaufruf.

### S4 – Primary Stop · ÄNDERND · gesperrt

```bash
false &&
systemctl --no-ask-password --no-block --job-mode=fail stop "$sv"
```

Nur unter fortbestehender exklusiver Namenssperre, unmittelbar erneut
gleicher InvocationID, Blatt-FD, pidfd und lebendem wartendem Ziel.
Ohne diese externe Absicherung besitzt StopUnit keine entsprechende
Identitätsbedingung. Sofort nach S3 bis t0+5 s. Ersten Stoppanlass a
festhalten. Job-ID und Verlauf separat am Bus erfassen. Binnen 2 s
Manager-SIGTERM mit Absender, pidfd-Ende, ExecMainCode=2 (CLD_KILLED),
ExecMainStatus=15, Reaping und Jobende vor frühestem natürlichem Ende
verbinden. Status vor Unit-Verlust sichern.

### S5 – Independent Fallback Stop · ÄNDERND · nur im Fehlerfall gesperrter Entwurf

```bash
false &&
[[ ${killfd-} =~ ^[0-9]+$ ]] &&
printf '1\n' >&"$killfd"
```

Nur am weiterhin eindeutig gehaltenen ursprünglichen Slice-Kill-FD,
ohne Bus, Pfadneuöffnung oder PID-Signal. Offene Starts sofort stornieren,
Nachstart ausschließen, bei unsicherem Manager sofort eskalieren, bei
Resten spätestens a+2 s. Schreiben verhindert keine spätere Geburt.
Bei verlorener Bindung oder blockiertem Zugriff sofort administrative
Übergabe mit letztem sicheren Stand. Kein zweiter Versuch.

### S6 – Closure and Rollback · ÄNDERND · gesperrt

```bash
false &&
cat "$base"/{cgroup.events,pids.current,cgroup.procs,cgroup.threads} &&
[[ ! -e $leaf ]] &&
exec {child}<&- &&
exec {killfd}>&- &&
systemctl --no-ask-password --job-mode=fail stop "$sl" &&
exec {dir}<&-
```

Vor Freigabe pidfd-Ende und Reaping bestätigen, gegebenenfalls zuerst
vorhandenes Blatt prüfen und leeren Dienst durch Manager entladen lassen.
Am gehaltenen Slice-FD keine Kinder, populated 0, pids.current 0 und
beide Listen leer verlangen. Keine offenen Starts. Slice-Stopp nur unter
derselben exklusiven Identitätsprüfung wie S4. Bei Teilstart nur tatsächlich
erworbene FDs schließen. Jobende, Referenzfreigabe, pidfd-, Bus- und
Rechterückgabe sichern. Keine belegte Gruppe abbauen.

### S7 – Final Read-only Verification · gesperrt

```bash
false &&
IFS= read -r finalboot < /proc/sys/kernel/random/boot_id &&
[[ $boot == "$finalboot" && ! -e $anchor && ! -L $anchor ]] &&
systemctl list-jobs --no-pager &&
systemctl list-units --all --no-pager "$sl" "$sv" &&
systemctl list-unit-files --no-pager "$sl" "$sv" &&
cat "$root"/cgroup.{controllers,subtree_control}
```

S0-Abgleich einschließlich PID 1, Dateien, Drop-ins und Rechte, keine
eigenen Reste. Für S6 und S7 zusammen gilt Abschluss bis min(a+8 s,
t0+13 s). Jede Abweichung einschließlich Kontroll-, Persistenz- oder
Replayverlust sperrt weitere Starts und verlangt gesicherten Fehlerabschluss
ab erstem Anlass. Ungeklärte Reste sofort übergeben. Alle Ausgänge samt
Originalbytes und Digests nach Reaping und bei Bestätigung erneut abgleichen.

## Annahme und separate Owner-Vorlage

- **BLOCKED** vor Eintritt bei jeder fehlenden Voraussetzung.
- **FAIL/HOLD** ab Änderung vorrangig bei Vertragsbruch, Außenstart,
  erforderlichem Ersatzstopp, Fristverlust, unsicherem Abschluss oder
  beschädigten Belegen, auch nach Bereinigung.
- **INCONCLUSIVE** bei sicherem fristgerechtem Abschluss und offener
  Kausalität, etwa natürlichem Exit oder unklarer Signalquelle.
- **PASS – COMPONENT PATH OBSERVED** nur bei sämtlichen Pflichtbelegen
  einschließlich zugeordnetem vorzeitigem Manager-Signalende und Rückbau.
  Ohne direkte Geburtsmessung bleibt die Geburtsart messtechnisch offen.

Owner ___ Datum ___ Ziel/Boot und Digests ___ Eintritt ohne Ausweichzweig ___
Helfer und Reserven ___ unabhängiger Zugriff bei Clientverlust ___
Fristen und Signalquelle ___ Evidenz und Rückbau ___ Restrisiken ___
fachliches Urteil ___ . Diese Vorlage erteilt keine Befugnis.

MDP01 und B2 unverändert. P1 PASS im leeren administrativen Umfang.
P2 BLOCKED. EXP-G02 HOLD. EXP-G03 NOT AUTHORIZED. PRQ-10 HOLD-NOT-AUTHORIZED.
Kein Übergang zu W0 oder Pilot. SCP01 bleibt **BLOCKED – NOT AUTHORIZED
FOR EXECUTION** wegen fehlender zwingender Zielgeburt und fehlendem
helferfreien Kontroll- und Ersatzweg.
