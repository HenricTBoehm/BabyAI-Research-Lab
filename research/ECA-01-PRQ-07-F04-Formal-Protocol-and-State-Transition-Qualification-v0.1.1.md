# ECA-01 – PRQ-07-F04 – Formal Protocol and State-Transition Qualification v0.1.1

**Basis:** `70dba685842dcc02b9ca8d537eb3068d5603d362` · **Status:** konzeptionelle, mathematische Untersuchung.

**Revision:** Präzisiert die Übergänge Release und Reconciliation, die Behandlung verspäteter ACKs sowie die Trennung von lokalem Stopp und wirksamer serverseitiger Sperre. Der [historische Entwurf v0.1.0](ECA-01-PRQ-07-F04-Formal-Protocol-and-State-Transition-Qualification-v0.1.0.md) bleibt unverändert.

**Ergebnis:** Die reguläre Nachweisfolge von F01–F03 ist azyklisch. Im unten definierten Modell bleiben Commit, Kenntnis des Commits und Abschluss getrennt. Fortschritt ist nur bedingt möglich. Zwei für eine spätere Implementierung wesentliche Lücken sind ein belastbarer Nicht-Commit-Befund bei noch zustellbaren Anfragen und der Nachweis, dass eine nach Restore ausgegebene F02-Position tatsächlich die neueste ist. Ein lokaler Timeout und eine authentische alte Bestätigung lösen diese Probleme nicht.

Untersucht werden [F01: Witness-Transport](ECA-01-PRQ-07-F01-Authenticated-Custody-Transport-Design-v0.1.0.md), [F02: Latest-Head](ECA-01-PRQ-07-F02-Independent-Latest-Head-Authority-Design-v0.1.0.md), [F03: Archiv/Restore](ECA-01-PRQ-07-F03-Independent-Archive-and-Restore-Design-v0.1.0.md) und ihr [Konsistenzreview](ECA-01-PRQ-07-BC-Custody-Architecture-Consistency-Review-v0.1.0.md). F04 präzisiert die Bedingungen eines abstrakten Modells. Beweise betreffen dieses Modell, nicht den Python-Prototyp, die tatsächlichen Rollen oder eine konkrete Transportsicherung. **OC01–OC12 bleiben OPEN. PRQ-07 bleibt HOLD. PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**

## 1. Zustandsraum und Vertrauensannahmen

Sei \(k=(b,p,w,s,g)\) der Kontext aus Quell-/Laufzeitbindung \(b\), Plan \(p\), Witness-Dienst/Store \(w\), Stream \(s\) und Konfigurationsbindung \(g\). Die Menge der relevanten Kontexte eines Prüfpunkts ist endlich und festgelegt. Ein Stream-Zustand ist \(x=(k,n,h)\), mit Count \(n\in\mathbb N_0\) und Head \(h\); \(\bot\) bedeutet „kein Zustand“. Genesis hat \(n=0,\ h=g\). \(x\preceq y\) bedeutet Gleichheit oder **nachgewiesenen** Kettenanschluss im selben Kontext, nicht nur \(n_x\le n_y\). Ein Schnitt \(X\) ist ein Vektor solcher Zustände über die erforderlichen Run- und Register-Streams. \(X\preceq Y\) gilt komponentenweise auf derselben Domäne. Ein Schnitt verlangt zusätzlich die fachliche Verträglichkeit seiner Komponenten, insbesondere die Plan-, Zuordnungs- und Registerbezüge. Er impliziert keine verteilte atomare Transaktion.

Eine Mutation \(t=(i,k,op,x,y)\) bindet dauerhaft die logische Transaktions-ID \(i\) an Operation und Zustände. Die Anfrage-ID \(r\) bezeichnet einen konkreten Aufruf, einschließlich Vertrauenskontext und Sitzungsgeneration. Fachliche Epochen für Vertrauenswechsel und lokale Sitzungsgenerationen sind verschiedene Größen. Eine neue Anfrage-ID macht keine neue Mutation aus \(t\).

$$
S=(D,P,W,J,H,A,U,Q,E,M,T,B;\ \mathcal L).
$$

| Variable | Bedeutung |
|---|---|
| \(D,P\) | Lokale DB- und Receipt-Zustände getrennt; dauerhafte Pending-Bindung je betroffenem Kontext mit Transaktions-ID, Phase und beobachteten Artefakten. Bei Enrollment sind lokale DB und Receipt bis nach dem Witness-Commit möglicherweise abwesend. |
| \(W,J\) | Tatsächliche Live-Witness-Heads und Transaktionsbefunde. Ein erfolgreicher F01-Commit schreibt \(W\) und den zugehörigen \(J\)-Nachweis atomar. |
| \(H\) | Unabhängige, sequenzierte F02-Historie mit Vorgängerbezug; frischer Vorbefund ist ein anderer Typ als die Bestätigung eines festgeschriebenen Zustands. |
| \(A,U\) | F03-Bestand dauerhaft angenommener, unveränderlich identifizierter Versionen und getrenntes Staging. Bestandseintrag, aktuelle Wiederauffindbarkeit und Kenntnis des Archiv-ACKs sind getrennte Aussagen. |
| \(Q,E\) | Betriebsmodus je Vorgang sowie die vom Entscheider überprüften, typisierten Belege und offenen Befunde. Eine lokale Sicht umfasst nur erreichbare und geprüfte Informationen, nicht den gesamten Zustand \(S\). |
| \(M,T,B\) | Nachrichten als Multimenge in Zustellung; Vertrauensstand mit Epochen, erlaubten Rollen, Frische und Sitzungsgeneration; verfügbare Ressourcen und Nachweis der F02-Zeit-/Fortschrittsgrenze. |
| \(\mathcal L\) | Mathematische Spur tatsächlich geschehener Übergänge. Keine für Teilnehmer lesbare Datenbank. Die Spur unterscheidet „war festgeschrieben“ von „ist heute abrufbar“, auch wenn eine Kopie zurückgesetzt wurde. |

Der Anfangszustand \(S_0\) für einen neu genehmigten Entwicklungskontext ist gesperrt: kein Enrollment oder Abschluss in diesem Kontext, keine offene Mutation und kein übernommener Beleg aus einem fremden Kontext. Historische Kontexte sind Eingaben mit unveränderter Bindung, keine frischen Initialisierungen. Die Umwelt darf verzögern, verlieren, duplizieren, umordnen, Prozesse beenden, Speicher unzugänglich machen oder die zulässigen Systeme auf ältere Präfixe zurücksetzen. Zeitfortschritt und Leerschritte sind möglich.

**Annahmen über die Vertrauensgrenze:**

- **A1 – typisierte, gebundene Nachweise:** Ein zur Entscheidung akzeptierter Beleg stammt von der dafür berechtigten Rolle, bindet exakten Kontext, Operation bzw. Prüfpunkt und erforderliche Referenzen und ist unter dem maßgeblichen Vertrauensstand gültig. Für eine Live-Auskunft gehört überprüfbare Aktualität dazu. Diese Eigenschaften sind abstrakte Voraussetzungen, keine Wahl eines Authentisierungsverfahrens. Die Übergangsgarantien gelten für Instanzen, die nach den Regeln entscheiden; ein Operator mit Kontrolle über die Lernumgebung kann außerhalb dieses Protokolls handeln.
- **A2 – atomarer Witness innerhalb einer gültigen Kontinuitätslinie:** CAS, Kettenfortschreibung und dauerhafte Zuordnung zu \(i\) sind am autoritativen Witness unteilbar. Für eine **über Restore hinweg** geltende At-most-once-Zusage muss vor erneutem Öffnen für Mutationen auch die Kontinuität dieses Befunds belegt sein oder die alte Mutationsautorität wirksam gesperrt bleiben. Frische Sitzung allein genügt nicht. Das Modell nimmt diese globale Zusage nicht für beliebige zurückgesetzte Witness-Kopien an.
- **A3 – Unabhängigkeit und Erkenntnisgrenze von F02:** Operator und Witness können F02-Historie, Vertrauensanker, Rechte und Recovery weder gemeinsam zurücksetzen noch ersetzen. Eine Instanz mit ungeklärter eigener Kontinuität darf keine aktuelle Auskunft liefern. Sie kann nur bereits beobachtete Zustände bestätigen; sie hat keine Kenntnis unbestätigter Zwischenstände. Unbemerkte Rücksetzung auch der bestätigenden Autorität oder deren Kollusion liegt außerhalb der Rollback-Garantie.
- **A4 – unabhängige Archivannahme und Replay:** F03 prüft den vollständigen erwarteten Schnitt und die empfangenen Bytes vor dauerhafter Annahme. Der exakte Replay prüft unter gebundener Laufzeit, Plan, Manifest und Seed-Zuordnung auf isolierten Kopien. Archiv- und Replay-Befund haben eigene Rollen und Gültigkeitsbedingungen. Speicherverlust nach einer Annahme bleibt möglich.

## 2. Zustandsprädikate statt einer linearen Statusliste

Für \(t\), einen Schnitt \(X\) oder ein Paket \(v\) sind folgende Aussagen getrennt:

| Prädikat | Definition |
|---|---|
| \(\mathrm{NotCommitted}(t)\) | In der bisherigen Spur liegt kein F01-Commit von \(t\). Das impliziert weder, dass der Entscheider dies weiß, noch dass eine verspätete Zustellung nicht noch zum Commit führen kann. |
| \(\mathrm{Committed}(t)\) | Ein F01-Commit liegt in \(\mathcal L\). \(\mathrm{AckOK}(t)\) bedeutet zusätzlich, dass der Entscheider den Erfolg für die aktuell offene, exakt passende Anfrage geprüft hat. Ein lesender späterer Befund \(J\) ist separat und wird nicht zum synchronen ACK umgedeutet. |
| \(\mathrm{Independent}(X)\) | Eine zulässige F02-Bestätigung bindet \(X\). \(\mathrm{Current}(X)\) verlangt zusätzlich eine am Haltepunkt unabhängig bezogene aktuelle Auskunft mit exaktem Bezug auf \(X\); ein älterer gültiger Beleg kann historisch bleiben. |
| \(\mathrm{Archived}(v,X)\) | Reguläre Annahme der eindeutig gebundenen Paketversion für \(X\) ist in der Spur festgeschrieben. Für einen Haltepunkt verlangt \(\mathrm{ArchiveOK}(v,X)\) den passenden akzeptierten Archiv-ACK bzw. einen gleichwertig gebundenen autoritativen Annahmebefund und, soweit am Haltepunkt erforderlich, nachgewiesene aktuelle Wiederauffindbarkeit. |
| \(\mathrm{Unclear}(t\text{ oder }v)\) | Der verantwortliche Entscheider hat keinen belastbaren Ausgangsbeleg. Sowohl Nicht-Commit als auch Commit sind mit seiner Sicht vereinbar, solange beide Spuren die sichtbaren Belege erklären. Ein verspäteter ACK kann historische Evidenz sein, ohne diese Sicht operativ freizugeben. |
| \(\mathrm{Blocked}(Q)\) | Keine neue Mutation, kein weiterer Lern-/Registerschritt und keine Abschlussfreigabe. Initiale Sperre, HOLD wegen Ungewissheit und Sperre nach Widerruf sind Betriebszustände; sie sagen nichts über die Persistenz einer schon eingereichten Mutation. |
| \(\mathrm{Qualified}(a)\) | Für Zuordnung \(a\) liegen zulässige und am Freigabepunkt gültige Vor-/Folgenachweise aus Abschnitt 3, exakter Replay und Freigabe für diesen Umfang vor. Das Prädikat bezeichnet einen **modellinternen** Custody-Abschluss, keine operative Gate-Schließung oder wissenschaftliche Qualifikation. |

Beispiel: \(\mathrm{Committed}(t)\land\neg\mathrm{AckOK}(t)\land\mathrm{Unclear}(t)\land\mathrm{Blocked}(Q)\) ist nach ACK-Verlust konsistent. Ein F02-bestätigter Schnitt kann ohne F03 existieren. Ein reguläres Paket kann dauerhaft angenommen sein, während sein ACK fehlt. Ein Vorfallpaket darf dauerhaft archiviert werden, erfüllt jedoch nie \(\mathrm{ArchiveOK}\) für einen regulären Haltepunkt.

## 3. Übergangsrelation

\(S\xrightarrow{\ell}S'\) gilt genau dann, wenn eine der folgenden Regeln mit erfüllter Vorbedingung ihren angegebenen Effekt hat. Nicht genannte Komponenten bleiben unverändert; \(\mathcal L\) wird um den Schritt ergänzt. Der Modus unterscheidet `gesperrt`, `bereit`, `pending`, `ACK geprüft`, `HOLD` und `Abschluss freigegeben`. Ein im Modus `pending` zugelassener lokaler Schritt derselben Mutation ist kein neuer Lern- oder Registerfortschritt.

| Regel \(\ell\) | Vorbedingung → Wirkung |
|---|---|
| **Vorbefund / Initialfreigabe** | Autorisierter Umfang, frischer Kontext, unabhängig gebundener Vorbefund ohne Genesis und gültiger Vertrauensstand → Enrollment zulässig. Keine erfolgreiche Initialfreigabe aus einem `head`-Timeout. |
| **Prepare / lokale Persistenz / Submit** | Berechtigter Schritt an zulässigem Vorzustand, einschlägige Haltepunkte, Budget und keine offene Mutation → Pending und \(i\) dauerhaft binden. Bei `advance` DB, dann Receipt, dann einmalige Übergabe an \(M\); bei `enroll` Übergabe nach Pending und lokale Initialisierung erst nach verankertem Enrollment. Die Teilschritte bleiben getrennt, sodass insbesondere DB ohne neues Receipt erreichbar ist. Nach Stopp keine erneute Submission. |
| **WitnessCommit** | Zustellung einer bereits autorisierten, noch gültigen Mutation; \(i\) nicht abgeschlossen, CAS auf dem vollständigen \(x\); für `enroll` \(x=\bot\), sonst \(y\) genau ein zulässiger Nachfolger von \(x\) → \(W[k]:=y\), \(J[i]:=\mathrm{commit}(t)\) atomar. Gleiche ID/gleicher Inhalt nur Befund; Konflikt oder falscher Vorzustand ohne Mutation. Ein clientseitiger Timeout allein nimmt eine schon eingereichte Anfrage nicht aus \(M\). |
| **ACK / lokale Freigabe** | Nur im Modus `pending` mit aktuell offener Anfrage, gültiger Sitzung und authentifiziertem F01-ACK für \(i,r,k,x,y\) → `ACK geprüft`. Im Modus `HOLD` wird auch ein passender verspäteter ACK höchstens als historischer Befund angehängt; weder Modus noch Pending noch Freigabe ändern sich. Nur im ununterbrochenen regulären Ablauf, nach exaktem Live-Abgleich und passender lokaler DB-/Receipt-Evidenz, aktiven Pending-Zustand regulär beenden. Der nächste Schritt verlangt aktuelle Haltepunktbedingungen. Nach Enrollment ist vor dem ersten Ereignis die F02-Genesis-Bestätigung zwingend. |
| **F02-Beobachtung / Auskunft** | Authentifizierter Live-Befund mit geprüftem Anschluss an eigene Historie und verträglichem Schnitt → Bestätigung mit Vorgängerreferenz anhängen. Auskunft liefert nur die nachweislich neueste Position des angefragten Bereichs. Eine erneute Beobachtung desselben Stands ersetzt keine frühere Position und bestätigt keinen neuen Fortschritt. |
| **Staging / Archivannahme** | Staging kann unvollständig sein. Nur vollständiges inventarisiertes, konsistentes Paket mit zutreffenden F02-Bezügen und dauerhafter Annahme → reguläre Version in \(A\), danach Ausgabe des gebundenen ACKs. Vorfallannahme hat eigenen Typ und benötigt keine vorgetäuschten F02-/F01-Belege. Gleichnamige abweichende Bytes sind ein Konflikt, keine neue Fassung derselben Version. |
| **Quarantäne-Replay / Befund** | Gesonderte Lese-/Restore-Befugnis → genau gebundene Kopien und Befunde prüfen, neue Befunde anfügen. Kein Rebind, keine Mutation an Originalen, \(W\), \(H\) oder \(A\) durch Restore oder Replay. Historischer Replay ist auch ohne Nachweis des aktuellen Heads als entsprechend gekennzeichnete Befundaufnahme möglich. |
| **Stopp / Restart / Verlust** | Timeout, widersprüchlicher Beleg, Grenzverletzung, ungeklärte Frische, Restart oder Vertrauens-/Speicherverlust → Sperre des betroffenen Umfangs, offene Befunde erhalten. Restart wechselt die lokale Sitzungsgeneration. Externer Verlust kann Artefakte vernichten; die autorisierte Stoppbehandlung löscht oder ersetzt sie nicht und behauptet nicht, sie seien noch vorhanden. Ein bereits zugestellter Commit kann auch nach lokalem HOLD wirksam werden. |
| **Epochenübergang / Reconciliation** | Separate Befugnis und eindeutige Bindung des letzten vertrauenswürdigen Stands, Gültigkeitsgrenze und geprüftem Nachfolger → neuer Vertrauensstand mit erhaltener Historie. Unklarer Wechsel oder Widerruf blockiert neue Nutzung; historische Gültigkeit gesondert bewerten. Befund und Entscheidung anhängen; siehe Abschnitt 6 für Wiederaufnahme. |

Eine Berechtigungsprüfung gilt am jeweiligen Übergang. Ist ein geprüfter
Live-Schnitt in der Zwischenzeit fortgeschritten, wird eine dazu erteilte
Freigabe nicht auf den neuen Schnitt übertragen. Für die F02-Grenze
verwendet das Modell das Prädikat $\mathrm{WithinWindow}(k,S)$: Der
noch unbestätigte Fortschritt liegt nachweislich innerhalb der für $k$
genehmigten Grenze. Fehlender Nachweis macht das Prädikat falsch.
Zeitfortschritt kann es ohne jede neue Nachricht falsch machen. Lesen
aus einem Cache, Sessionwechsel oder ein F01-ACK ändern den zuletzt
unabhängig bestätigten Fortschritt nicht.

**Terminaler Übergang in zwei Teilen.** Sei $X^-$ der gebundene Run-/Register-Vorschnitt, $X^+$ der dem terminalen F01-Commit entsprechende Folgeschnitt und $v^-,v^+$ die jeweiligen regulären Archivversionen. Die Modellregeln lauten:

$$
\begin{aligned}
\mathrm{PermitTerminal}(a,X^-)&=\mathrm{Authorized}(a)\land
\mathrm{Current}(X^-)\land\mathrm{ArchiveOK}(v^-,X^-)
\land\mathrm{ExactReplay}(a,X^-)\land\mathrm{LocalClean}(X^-),\\
\mathrm{Release}(a)&\Rightarrow
\mathrm{RecordedPermitTerminal}(a,X^-)\land\mathrm{TerminalCommit}(a,X^-,X^+)\\
&\quad{}\land\mathrm{F01Settled}(a,X^+)\land\mathrm{Current}(X^+)
\land\mathrm{ArchiveOK}(v^+,X^+)\land\mathrm{ConsistentSuccessor}(X^-,X^+).
\end{aligned}
$$

\(\mathrm{LocalClean}\) prüft den gebundenen Vorschnitt und das Fehlen eines ungeklärten Pending; die terminale Mutation selbst legt danach wieder Pending an. \(\mathrm{F01Settled}\) verlangt den regulär geprüften ACK und Live-/Lokalabgleich oder, nach HOLD, den separat autorisierten, gleichwertig belastbaren positiven Commit-Befund samt Disposition gemäß Abschnitt 6. Ob ein späterer Orchestrator diese zweite Route unterstützen darf, ist offen; ohne sie bleibt der betroffene Abschluss HOLD. \(\mathrm{ConsistentSuccessor}\) bindet exakt die präautorisierte Registermutation und die weiterhin dazugehörige Run-/Replay-Evidenz; sie erlaubt keinen Austausch des Runs zwischen den Schnitten. Der Vorbefund und der CAS müssen auf denselben Vorschnitt bezogen bleiben. Die konkrete Durchsetzung eines stabilen Prüfpunkts ohne verteilte Atomizität bleibt nachzuweisen. Die Freigabe ist eine belegte Entscheidung außerhalb des sie begründenden Register-Commits; sie darf keinen weiteren Registereintrag verlangen, der erst nach Archivierung seiner selbst möglich wäre.


### 3.1 Explizite Übergänge und Zeitgrenzen (Revision v0.1.1)

**Release-Regel.** Ist die Freigabeentscheidung noch nicht erfasst,
sind alle in der Implikation für \(\mathrm{Release}(a)\) genannten
Prädikate gleichzeitig für denselben autorisierten Schnitt nachgewiesen,
ist kein ungeklärter Vorgang vorhanden und ist die Nutzbarkeit der
Nachweise am Entscheidungszeitpunkt gültig, dann darf genau eine
gebundene Freigabeentscheidung angehängt werden. Der Modus geht in
`Abschluss freigegeben` über. Keine Änderung von W, J, H, A oder
historischer Evidenz durch diese Entscheidung; keine Mutation und keine
Aussage über ein operatives Gate. Eine Wiederholung ist keine weitere
Freigabe. Bei jeder fehlenden Voraussetzung keine Freigabe. Die
gleichzeitige Gültigkeit ist eine Modellvorbedingung, deren konkrete
Durchsetzung noch zu qualifizieren ist.

**Reconciliation-Regel.** In HOLD darf eine autorisierte Befundaufnahme
lediglich neue Evidenz anhängen. Ein verspäteter ACK, auch in derselben
Sitzung, ist ausschließlich historische Evidenz und keine lokale
Freigabe. Ein Wechsel HOLD → bereit ist nur durch eine eigene
Reviewer-Disposition und eine separat autorisierte Fortsetzungsentscheidung
mit sämtlichen Bedingungen aus Abschnitt 6 zulässig. Keine Änderung
historischer Evidenz; die sicher benutzbare Fortsetzungsbasis muss
nachgewiesen werden. Ein endgültiger Nicht-Commit-Befund berechtigt
insbesondere nicht zur Wiederholung der ursprünglichen Mutation. Ohne
belastbare Fortsetzungsbasis bleibt HOLD oder der Versuch erhält eine
dokumentierte Disposition unter derselben Zuordnung. Für einen bereits
festgeschriebenen Terminalzustand ist die separat zulässige positive
Befundroute ggf. eine Voraussetzung der Release-Regel, keine neue
Terminalmutation.

**Zwei Zeit-/Wirkungsgrenzen.** Eine lokale Grenze verhindert weitere
Submission, Lern-/Registerfortsetzung und Freigabe durch den Client.
Sie garantiert nicht, dass eine vor der Grenze eingereichte Mutation
danach nicht mehr am Witness wirksam wird. Eine zweite, separat
nachzuweisende serverseitige Wirksamkeitsgrenze schließt alte wirksame
Anfragen verbindlich aus. Diese Grenze erfordert eine dauerhaft
gebundene, atomar mit der Mutation geprüfte Sperre (oder gleichwertigen
Nachweis) und geklärte Kontinuität der autoritativen Linie. Geht die
Sperre bei Restore verloren, ist kein endgültiger Nicht-Commit-Befund
zulässig. Ohne eine solche nachgewiesene Grenze darf ein in-flight
Commit auch nach lokalem HOLD modelliert werden; er berechtigt nicht
zu weiterem lokalen Fortschritt. Der maximale unbestätigte Bereich
muss unterscheiden zwischen lokal zugelassenem Fortschritt und
möglichen noch wirksamen Anfragen. Ein Zeitlimit allein garantiert
keine harte Grenze der Zahl festgeschriebener Ereignisse.

**Qualifikationsgrenze.** S1–S6 bleiben Aussagen über das abstrakte
Modell und seine Vertrauensannahmen. Ein endlicher Referenzautomat
(F05) soll durch gezielte Gegenbeispielsuche und beschränkte
Zustandsraumprüfung die Regeln veranschaulichen; er beweist weder
Implementierungsverfeinerung noch operative Sicherheit, unbeschränkte
Liveness oder Proportionalität. Kein numerischer Timeout, Takt,
Fortschrittslimit für reale Ausführung ist autorisiert.

## 4. Safety: Aussagen und Begründungen

Für die Regeln aus Abschnitt 3 und die jeweils genannten Annahmen gelten die folgenden Aussagen per Induktion über endliche Spuren. In \(S_0\) sind Commit-, Annahme- und Abschlussaussagen für den neuen Kontext leer. Die Begründung nennt die Regeln, die die jeweilige Aussage verändern können.

| Invariante | Induktionsschritt und Grenze |
|---|---|
| **S1 – Nachweistypen und Bindungen.** Akzeptierter F01-ACK impliziert passenden historischen Commit; regulärer F03-Haltepunkt impliziert passende reguläre Annahme. Kein Belegtyp erfüllt allein die Bedingung eines anderen. | Nur die jeweilige Prüfregel akzeptiert den Nachweis, mit A1/A2/A4. Nachrichtenduplikation, Übertragung eines F02-Head oder lokaler Cache erzeugen keinen passenden Beleg. Historischer Commit bzw. Annahme impliziert keine heutige Abrufbarkeit. |
| **S2 – monotone autoritative Fortschreibung.** Innerhalb einer ununterbrochenen autoritativen Witness-Linie gibt es für \(i\) höchstens einen Commit und keinen zweiten Nachfolger desselben CAS-Vorzustands. | Nur `WitnessCommit` ändert \(W,J\) in dieser Linie; atomarer CAS und \(J[i]\) schließen die zweite Mutation aus. Für eine neue Recoverysitzung ist die Aussage nur unter der zusätzlichen Kontinuitätsbedingung aus A2 übertragbar. |
| **S3 – Fail-closed.** Offener ungeklärter Vorgang oder fehlende Haltepunktbedingung verhindert neue Submission, Lern-/Registerfortsetzung und Freigabe im betroffenen Umfang. | Nur autorisierte Regeln öffnen die Sperre. Weder ein Timeout noch ein unpassender oder verspäteter ACK entfernt sie. Eine alte, bereits zugestellte Mutation kann historisch committen; daraus folgt kein neuer vom Client erlaubter Schritt. |
| **S4 – F02-Präfix und Rollback-Grenze.** Für akzeptierte Bestätigungspaare desselben Bereichs gilt \(H_j.X\preceq H_{j+1}.X\). Am Haltepunkt fällt ein Live-Schnitt unterhalb oder außerhalb des nachweislich aktuellen Präfixes durch. | Nur die F02-Regel hängt monotone, gebundene Bestätigungen an. Unter A3 muss ein veralteter/konfligierender Live-Schnitt den Abgleich verfehlen. Ein höherer Count ohne Anschluss reicht ebenfalls nicht. Kein Schluss auf einen verschwundenen Suffix nach der letzten F02-Bestätigung. |
| **S5 – Evidenzerhalt.** Recovery und Review ändern keine Originalbelege, Zuordnungen oder abgeschlossenen Paketversionen. F01s reguläres Beenden von Pending ist kein Recovery-Schritt. | Quarantäne und Reconciliation schreiben nur neue Befunde; Staging und Annahme überschreiben keine bestätigte Version. Speicherverlust ist ein Umweltübergang und wird als Verlust modelliert, nicht als berechtigte Änderung. |
| **S6 – Freigabe erst nach vollständiger Kette.** Ein terminaler Commit allein ist kein qualifizierter Abschluss. | Nur `Release` kann die Freigabe erzeugen und prüft beide Schnitte, Replay und die aktuelle Nutzbarkeit der Nachweise. Späterer Widerruf oder Verlust ändert die historische Freigabeentscheidung nicht; er kann die aktuelle Verwendbarkeit blockieren. |

## 5. Bedingte Liveness, Zyklen und Gegenbeispiele

**Normalfortschritt (bedingt).** Für einen endlich langen, genehmigten Entwicklungsablauf gilt: Ist ab einem noch regulär fortsetzbaren Prüfpunkt jede benötigte Instanz erreichbar und vertrauenswürdig, werden benötigte Aktionen fair ausgeführt, bleiben Zeitfenster und Berechtigungen bei der Verarbeitung nachweislich gültig, sind lokale und unabhängige Belege konsistent und reichen Speicher, Zeit und Personal für den restlichen Ablauf, dann führt die endliche Folge der erlaubten Schritte schließlich zu `Release`. Die Annahme erfordert Zustellung **innerhalb** der einschlägigen Grenzen; bloße spätere Zustellung oder Fairness genügt nicht. An regelgerecht eingerichteten Haltepunkten muss F02 die erforderliche Beobachtung liefern können, ohne einen weiteren unzulässigen Lernschritt vorauszusetzen.

Die Abhängigkeiten eines regulären Durchlaufs lassen sich nach der festen Versuchs-/Schrittreihenfolge und innerhalb eines Prüfpunkts nach folgender Ordnung sortieren:

> Frischer Vorbefund → F01-Enrollment → F02-Genesis → reguläre Schritte mit F02-Bestätigungen → F02 des Vorschnitts → erforderliches F03-Vorpaket und Replay → terminaler F01-Commit → F02 des Folgeschnitts → F03-Folgepaket → Freigabe.

F03 darf kein Vorpaket verlangen, das seinen eigenen Annahmebeleg enthält. F02 darf nicht auf F03 für denselben Schnitt warten, während F03 die F02-Referenz benötigt. Terminaler F01-Commit darf nicht F03 für seinen Folgeschnitt voraussetzen. Bei diesen Regeln ist der Nachweisgraph azyklisch; mit den Liveness-Annahmen kann man seine endlichen noch offenen Knoten in topologischer Reihenfolge abarbeiten. Der Graph allein beweist weder, dass sich ein konsistenter Schnitt gewinnen lässt, noch dass die jeweils nächste Aktion rechtzeitig aktiviert wird.

**Fortschritt nach Störung (bedingt).** Erneute Erreichbarkeit garantiert höchstens die Möglichkeit einer Befundabfrage. Wenn ferner die in Abschnitt 6 verlangten Fakten auflösbar sind, ein unabhängiger Reviewer die Disposition rechtzeitig prüft und die Wiederaufnahme gesondert autorisiert und technisch vollziehbar ist, kann der nächste bisher nicht eingereichte Schritt zugelassen werden. Andernfalls sind dauerhafter HOLD oder endgültige dokumentierte Disposition zulässige Ergebnisse. Keine Zusage, dass jeder angefangene Lauf abgeschlossen wird.

| Spur oder Gegenbeispiel | Folgerung |
|---|---|
| A: Anfrage fällt vor Commit aus. B: Witness committet, ACK geht verloren. Client sieht in beiden Spuren Pending, denselben lokalen Stand und Timeout. | Die Clientsicht entscheidet nicht über \(\mathrm{Committed}\). Ein erneutes Senden oder eine Freigabe aus Timeout allein ist unbegründet. Der gleiche Einwand gilt für verlorene F03-ACKs nach Annahme. |
| Ein lesender Befund sieht „kein Eintrag“, danach erreicht die alte Anfrage den Witness. | Abwesenheit zum Abfragezeitpunkt schließt späteren Commit nicht aus. Ein endgültiger Nicht-Commit-Ausgang muss auch alte noch wirksame Anfragen ausschließen. |
| Witness fällt nach Commit aus, \(W\) und \(J\) werden auf einen Stand davor zurückgesetzt; die alte Anfrage erreicht das System erneut. | CAS und lokale Deduplikation allein verhindern einen zweiten historischen Commit nicht. Die zurückgesetzte Kopie darf ohne A2-Kontinuität nicht autoritativ fortschreiben. |
| Ein alter ACK trifft nach Neustart ein; alternativ trifft dieselbe Mutation mehrfach im laufenden Witness ein. | Sitzung und offene Anfrage verhindern lokale Freigabe durch den alten ACK; die atomare Bindung von \(J\) verhindert zusätzliche Commits in der intakten Witness-Linie. |
| DB, Receipt und Witness werden gemeinsam von \(n+1\) nach \(n\) zurückgesetzt. F02 hat entweder schon \(n+1\) bestätigt oder zuletzt nur \(n\). | Im ersten Fall weist S4 den älteren Stand ab. Im zweiten können die Belege dieselben sein wie in einer Spur ohne \(n+1\). F02 allein kann den unbestätigten Suffix dann nicht erkennen. Ist auch F02 unbemerkt zurückgesetzt worden, ist selbst die erste Garantie nicht anwendbar. |
| Eine neue Schlüsselepoche ist erreichbar, ihre Bindung an den letzten autorisierten Stand fehlt. | Erreichbarkeit und formal gültige neue Belege reichen nicht für Kontinuität. Bei ungeklärtem Widerrufszeitpunkt bleiben die betroffenen historischen Belege eingegrenzt bzw. ungeklärt; keine rückwirkende Aufwertung. |
| Ein Archivtransfer enthält nur ein Teilinventar oder die reguläre F02-Referenz fehlt. | Kein regulärer Archiv-ACK. Ein als solcher gekennzeichneter Vorfall kann dennoch gesichert werden. Wartet auch die Vorfallsicherung auf einen regulären Beleg, kann ein vermeidbarer Stillstand der Evidenzsicherung entstehen. |
| F02-Fenster abgelaufen; einzige angebotene Erneuerung verlangt einen weiteren Lernschritt. Oder Autorität/Reviewer/Ressourcen fallen dauerhaft aus. | Im ersten Fall entsteht ein Wartezyklus in der konkreten Ausgestaltung; Bestätigung des bestehenden zulässigen Schnitts bzw. eine unabhängige Reconciliation muss möglich sein, sonst bleibt HOLD. Im zweiten Fall ist HOLD auch ohne Zyklus möglich. |

## 6. Zulässige Wiederaufnahme und Korrigierbarkeit

Nur ein neuer, an den ursprünglichen Vorgang angehängter Befund und eine separat genehmigte Entscheidung dürfen eine Sperre aufheben. Formal ist der Übergang `HOLD → bereit` im Modell nur dann zulässig, wenn **alle** folgenden Bedingungen für genau den betroffenen Kontext erfüllt sind:

1. **Ausgang aufgelöst.** Für jede offene Mutation liegt entweder ein verlässlicher positiver Commit-Befund mit exaktem Vor-/Folgezustand vor oder ein endgültiger Nicht-Commit-Befund. Letzterer verlangt, dass weder vorher festgeschrieben wurde noch eine alte wirksame Anfrage nach der Entscheidung committen kann, etwa durch eine nachweislich wirksame Abgrenzung alter Anfragen oder einen endgültig gebundenen Ablehnungsbefund. Ein konkretes Verfahren ist nicht festgelegt. Für F03 ist unabhängig geklärt, welche Paketversion angenommen wurde und ob der erforderliche Bestand noch nutzbar ist.
2. **Autoritative Kontinuität.** Gültiger Vertrauensstand, unabhängig bezogene aktuelle F02-Position und Gleichstand oder belegter, inzwischen unabhängig bestätigter Anschluss. Kein Rollback oder Wiedereinstieg aus einer alten Archivkopie. F01-Transaktionsbefund, DB, Receipt und Pending sind widerspruchsfrei disponiert; Gleichheit von Heads allein reicht nicht.
3. **Vollständigkeit und Replay.** Die einschlägigen F03-Belege und der exakte Quarantäne-Replay sind für den betreffenden Schnitt verfügbar und gültig. Ein alter, korrekt replaybarer Stand bleibt historische Evidenz. Wenn der Ausgang nur durch Erzeugen fehlender Originalbelege oder Ändern der Zuordnung herstellbar wäre, ist diese Route unzulässig.
4. **Unabhängige Disposition und Freigabe.** Reviewer dokumentiert betroffene IDs, Befunde, Restunsicherheit und die gewählte Behandlung. Eine separate Autorisierung erlaubt erst danach den nächsten zulässigen, noch nicht eingereichten Schritt auf einer sicher benutzbaren Fortsetzungsbasis. Der Nicht-Commit-Befund ist insbesondere keine automatische Autorisierung zum erneuten Enrollment oder zum Wiederholen der unterbrochenen Mutation. Ist Fortsetzung nicht ohne Eingriff in Originale möglich, bleibt HOLD oder der Versuch erhält eine dokumentierte Disposition unter derselben Zuordnung.

Die Fortsetzungsbasis ist eine prospektive Anforderung: etwa eine getrennte, eindeutig gebundene Fortsetzungsumgebung mit erhaltener Historie und append-only Disposition, falls deren Gleichwertigkeit später nachgewiesen und freigegeben wird. Es gibt hier weder einen Übergang „Pending löschen“ für Recovery noch eine bereits verfügbare sichere Fortsetzungstechnik.

## 7. Bewertung und offene Fragen

| Dimension | Bewertung |
|---|---|
| **Safety** | Das Modell verhindert die Freigabe ohne passende Nachweise. Schutz endet unter anderem am nicht unabhängig beobachteten Suffix und bei verletzter administrativer bzw. epistemischer Unabhängigkeit. |
| **Liveness** | Regulärer Fortschritt hat eine azyklische Reihenfolge; Dauer-HOLD bleibt bei Ungewissheit zulässig. F02, Archiv und Review sind zusätzliche Verfügbarkeitsgrenzen. |
| **Utility** | Unterscheidbare Commit-, Zustands-, Archiv- und Replay-Belege verbessern die Rekonstruktion des Ablaufs, ohne wissenschaftliche Güte zu bescheinigen. Vorfallpakete haben Nutzen auch ohne gültigen Abschluss. |
| **Proportionality** | F01 je Mutation, F02 am genehmigten Takt und an Haltepunkten, F03 als vollständiges Paket an definierten Schnitten. Häufigere Bestätigung verringert den unbestätigten Bereich, beansprucht aber Zeit, Speicher und unabhängige Arbeit. Die Bewertung ist ohne gemessenen Aufwand, phasenbezogene Fehlerfälle und genehmigte Grenzen qualitativ. |
| **Korrigierbarkeit** | Befunde, Vertrauenswechsel und Disposition werden nachvollziehbar ergänzt; fehlerhafte Einstufungen können als solche kenntlich gemacht werden. Ein historischer Commit, fehlender Beleg oder bereits geschehener Verlust wird dadurch nicht rückgängig gemacht. |

**Offen:** Wie der endgültige Nicht-Commit-Befund und die Wiederanlaufsperre über Witness-Restore realisiert werden; wie F02 seinen eigenen aktuellsten Stand nach Recovery nachweist; wie bei Schlüsselwechsel offene Anfragen und historische Gültigkeit abgegrenzt werden; wie Vor- und Folgeschnitte einschließlich Sidecars, Registerbezug und Replay stabil erfasst werden; welche Fortsetzungsbasis und Abschlussabbildung zulässig sind. Bestätigungstakt, maximales Intervall, Zeit-/Fortschrittsreferenz, Timeout, Retention und Ressourcen-Caps sind nicht festgelegt. Zeit allein begrenzt ohne zusätzliche Annahme zur Fortschrittsrate nicht die Zahl verlorener Schritte. Eine gemeinsame Verwaltung für die beiden C-Funktionen ist weder vorausgesetzt noch genehmigt.

## 8. Prospektive Akzeptanzkriterien

| ID | Später nachzuweisendes Kriterium |
|---|---|
| F04-A1 | Zuordnung jedes konkreten Zustands und Persistenzpunkts zu diesem Modell; erwartete und beobachtete Spuren für Enrollment, regulären Fortschritt, Terminal-Vorprüfung und Folgearchiv. Kein Abschluss ohne den eigenen Folgenachweis, keine Vorbedingung aus der Zukunft. |
| F04-A2 | Unterbrechungen vor lokalem Commit, zwischen DB und Receipt, vor Witness-Commit, nach Commit vor ACK und nach ACK vor lokalem Abgleich getrennt belegen. Duplikate, verspätete ACKs, Restart und unterschiedliche Inhalte mit derselben ID erzeugen keinen zusätzlichen autoritativen Commit oder unzulässigen Fortschritt. |
| F04-A3 | Nicht-Commit-Befund mit noch zustellbarer Altanfrage prüfen: keine zulässige Wiederaufnahme, solange alter Commit noch möglich oder der Ausgang unbewiesen ist. Eine Recovery-Linie muss verlorene Transaktionsbefunde zuverlässig erkennen oder gesperrt bleiben. |
| F04-A4 | Gemeinsamen Rollback vor und hinter der unabhängigen Bestätigungsgrenze, alte authentische F02-Auskunft, Restore der Autorität und Epochenwechsel mit/ohne Kontinuität unterscheiden. Innerhalb des unbestätigten Abschnitts keine unbegründete Erkennungszusage. |
| F04-A5 | Teilinventar, falscher Schnitt, verlorener Archiv-ACK, Speicherverlust nach Annahme und historische Quarantäne-Kopie korrekt unterscheiden. Vorfallannahme darf keine reguläre Freigabe auslösen; Originale und historische Belege bleiben bei autorisierten Recovery-Handlungen unverändert. |
| F04-A6 | Einen rechtzeitig erreichbaren Durchlauf und Fälle mit nicht mehr erfüllbaren Bedingungen getrennt belegen: rechtzeitiger Fortschritt nur unter ausgewiesenen Annahmen, andernfalls HOLD ohne stillen Retry. Alle Zeiten, Speicherstände, Fehlerkosten und unabhängigen Aufwände dem ursprünglichen Versuch zurechnen. |
| F04-A7 | Belegter, separat genehmigter Wiederaufnahmefall und abgewiesene Fälle mit fehlender F02-/F03-Evidenz, Pending oder Widerruf. Keine Änderung von Zuordnung, wissenschaftlichem Protokoll, historischem Register oder Seed-Bindung. |

Kriterien sind keine Prüfergebnisse. Eine spätere Qualifikation bleibt an die tatsächlichen Rollen, Freigaben und Nachweise aus dem [PRQ-07-Plan](ECA-01-PRQ-07-Independent-Operational-Custody-Qualification-Plan-v0.1.0.md) gebunden. Die [PRQ-08-Ressourcengrenze](ECA-01-PRQ-08-Resource-Qualification-v0.1.0.md) muss unabhängige Beiträge und Fehlerkosten erfassen; RQ02 setzt RQ01 und OC01–OC11 voraus, OC12 folgt erst auf RQ07. Keine Aussage dieses Modells ändert F01–F03, die qualifizierte Baseline, historische Register oder [Seed Freeze v2](ECA-01-PRQ-05-Seed-Freeze-v2.md).
