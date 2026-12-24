# ECA-01 – PRQ-07-F02 – Independent Latest-Head Authority Design v0.1.0

**Status: konzeptioneller Entwurf für B+C.** Grundlage ist der
[Owner-Entscheid vom 24.12.2026](ECA-01-PRQ-07-Custody-Feasibility-Assessment-v0.1.1.md#7-owner-entscheidung-vom-24122026)
und die Baseline `06c6337fe3b344206cba65c53823f9234ab4954e`. Kein
System, Schlüssel oder Rolleninhaber wird ausgewählt. **OC01–OC12 OPEN;
PRQ-07 HOLD; PRQ-10 `HOLD-NOT-AUTHORIZED`.**

## 1. Administrative und epistemische Unabhängigkeit

Die Latest-Head-Autorität ist eine für die spätere Prüfung vorgesehene
Rolle in C. Operator und Witness-Administration dürfen ihre Bestätigungen,
Speicher/Versionen, Schlüssel, Konten, Zeit-/Vertrauensgrundlagen und
Recovery-Pfade weder ändern noch durch ein Backup zurücksetzen. Zwei
Konten, Geräte oder Datenträger mit gemeinsamem Wiederherstellungszugriff
genügen nicht. Ob F02 und [F03](ECA-01-PRQ-07-F03-Independent-Archive-and-Restore-Design-v0.1.0.md)
dieselbe ansonsten unabhängige Verwaltungsdomäne nutzen können, ist
offen. Auch dann sind Bestätigungsbefugnisse und Belegtypen getrennt zu
prüfen.

**Epistemische Grenze:** Die Autorität bewahrt eine eigene, überprüfbare
Historie akzeptierter Beobachtungen. Sie benutzt die Daten des
Live-Witness als Eingabe, nicht dessen Auskunft darüber, was sie selbst
zuletzt bestätigt hat. Sie prüft authentifizierten Ursprung, exakte
Bindung und Anschluss an ihre eigene Historie. Operator und Reviewer
beziehen die neueste Bestätigung über eine unabhängige, authentifizierte
Auskunft der Autorität, nicht ausschließlich aus Dateien des Operators,
des Witness oder einem Archivpaket. Ein alter gültiger Beleg bleibt
historische Evidenz und ist kein Nachweis gegen einen neueren Rollback.
Bei ungewisser Aktualität wird nicht fortgesetzt.

F02 bestätigt einen beobachteten und gebundenen Zustand. Es bestätigt
weder die Ereignissemantik noch die vollständige Verwahrung der
Originaldaten und ersetzt weder den synchronen [F01-ACK](ECA-01-PRQ-07-F01-Authenticated-Custody-Transport-Design-v0.1.0.md)
noch das Archiv-ACK von F03. Gemeinsame Rücksetzung innerhalb eines
noch nicht unabhängig bestätigten Abschnitts ist ein Restfall. Auch
Kollusion oder eine Kompromittierung der unabhängigen Autorität sind
nicht durch die Existenz einer Bestätigung ausgeschlossen.

## 2. Bestätigung und unabhängige Auskunft

Die genauen Serialisierungs- und Authentifizierungsprofile sind offen.
Ein späterer Beleg muss mindestens die folgenden fachlichen Felder
authentifiziert binden:

| Gruppe | Inhalt |
|---|---|
| Autorität und Nachweis | Belegtyp und Version, bestätigende Autorität und Vertrauens-/Schlüsselepoche, eindeutige Bestätigungsreferenz, unabhängig geführte Reihenfolge und Beobachtungs-/Bestätigungszeit, Referenz auf die zuvor akzeptierte Bestätigung. |
| Identitätsbereich | Qualifizierte Quell-/Laufzeitbindung für den Einsatz, Plan-/Manifest- oder Konfigurationsdigest, Studien-/Run- oder Registerbezug, gepinnte Dienst-/Store-Identität und Stream. Ein Wechsel einer dieser Bindungen ist keine Fortsetzung allein wegen gleicher Counts. |
| Beobachteter Zustand | Exakter Count und Head sowie Verweis auf die authentifizierte Live-Quelle und den geprüften Kettenanschluss. Mehrere betroffene Streams werden ausdrücklich aufgelistet; eine Run-Bestätigung deckt das Register nicht implizit ab. Ein gemeinsamer Beleg benennt den konsistenten Prüfpunkt, keine angenommene verteilte Transaktion. |

Die Autorität legt den bestätigten Satz dauerhaft und nachvollziehbar ab,
bevor sie ihn als neuesten ausgibt. Die Auskunft an den Prüfer bindet die
konkrete Anfrage und den bezeichneten Identitätsbereich an die neueste
Position unter dem aktuell gültigen Vertrauensstand. Frische und
Vollständigkeit der Auskunft müssen belegbar sein; eine bloß
weitergereichte Bestätigung oder der Inhalt einer lokalen Cache-Datei
genügt nicht. Das genaue Freshness-Verfahren, seine Zeitbasis und der
zulässige Aufbau eines authentifizierten Offline-Handoffs sind offen.

## 3. Kontinuität und gemeinsamer Rollback

1. **Vor erstem Enrollment:** Eine autorisierte frische Ausgangslage für
   genau den vorgesehenen Store-/Stream-/Planbereich bestätigen. Ein
   Nichtvorhandensein am Live-Witness allein genügt nicht. Dieser
   Vorbefund ist noch kein Genesis-Head. Nach F01-Enrollment wird die
   tatsächlich bestätigte Genesis unabhängig gebunden, bevor das
   erste Ereignis fortschreitet.
2. **Fortschreibung:** Einen höheren Live-Count nur als Fortsetzung
   anerkennen, wenn der Anschluss an die letzte eigene Bestätigung
   derselben Bindung belegt ist. Ein identischer Zustand kann nochmals
   beobachtet werden, ist aber keine neue Mutation; die Beobachtung
   darf keine vorhandene Historie ersetzen. Ein niedrigerer Count,
   anderer Head beim selben Count, ein widersprüchlicher Kettenanschluss
   oder unbegründeter Identitätswechsel führt zu HOLD.
3. **Gemeinsamer Rollback:** Auch wenn DB, Receipt und Live-Witness
   denselben intern gültigen alten Zustand zeigen, ist dieser gegenüber
   einer jüngeren unabhängigen Bestätigung veraltet. Kein Resume und
   kein terminaler Abschluss. Falls der zurückgesetzte Teil erst
   nach der letzten unabhängigen Beobachtung entstand, lässt sich
   dieser Verlust nicht allein aus F02 erkennen. Das unbestätigte
   Intervall ist deshalb vorab zu begrenzen. Ein zurückgesetztes
   unabhängiges Register darf keinen älteren Stand als neuesten
   ausgeben; unbewiesene Kontinuität der Autorität ist selbst ein
   Haltgrund.

## 4. Bestätigungstakt und Stopppunkte

Genehmigungspflichtige Parameter sind **Bestätigungstakt**, **maximal
zulässiges unbestätigtes Intervall**, Messbeginn, vertrauenswürdige
Zeit- beziehungsweise Fortschrittsreferenz, Toleranz bei Zeitabweichung
und die erfassten Streams. Ob zusätzlich ein Ereignislimit innerhalb
des Intervalls nötig ist, bleibt zu entscheiden. Kein Wert ist vorgegeben.
Die Lücke misst den noch nicht unabhängig bestätigten Fortschritt
bezogen auf die zuletzt gültige Position; erneutes Lesen derselben
Bestätigung, eine Verbindungserneuerung oder ein F01-ACK setzen sie
nicht zurück. Kann ihre Einhaltung nicht belegt werden, ist die
Freigabebedingung nicht erfüllt.

| Prüfpunkt | Bedingung für Fortgang |
|---|---|
| Vor Enrollment / vor dem ersten Ereignis | Bestätigte frische Ausgangslage / unabhängig gebundene Genesis. |
| Laufende Ereignis- und Registerübergänge | Passende F01-Nachweise und nachweislich innerhalb der später genehmigten F02-Grenze; nach Grenzverletzung oder unklarer Zeitbasis kein weiterer Übergang. |
| Neustart, Wiederaufnahme, Übernahme nach Restore | Neueste Bestätigung unabhängig beziehen und mit Live-Zustand und lokaler Evidenz abgleichen. Bei Live-Vorsprung Anschluss belegen und neu bestätigen lassen. Offener F01-Pending-Zustand oder fehlende erforderliche Archivbestätigung bleibt separat blockierend. Reines Quarantäne-Lesen zu Prüfzwecken ist keine Übernahme. |
| Terminale Einstufung | Aktuelle, gebundene Zustände der betroffenen Streams und erforderliche F03-Archiv-ACKs. Ein nach der Entscheidung entstehender terminaler Registereintrag wird als eigener Folgezustand gesichert und bestätigt; er kann nicht Bestandteil seines eigenen Vorabnachweises sein. |

Fehlender Zugriff, Widerspruch, unklare Gültigkeit oder unbekannte
Kontinuität bedeutet HOLD mit Erhalt der Belege. Ein alter Archivstand
oder ein erreichbarer Witness ersetzt keine der fehlenden Bestätigungen.

## 5. Schlüsselwechsel, Widerruf und Kontinuität

Ein späterer Schlüsselwechsel benötigt eine getrennt autorisierte,
nachvollziehbare Identitätsübergabe. Der letzte unabhängig bestätigte
Zustand vor dem Wechsel, Umfang und Gültigkeitsgrenze des Wechsels sowie
die erste neue Bestätigung müssen überprüfbar aneinander anschließen.
Ein Schlüsselwechsel startet weder Count noch Bestätigungshistorie neu
und erteilt kein Recht zur Übernahme eines anderen Stores. Der Wechsel
einer Witness-Identität erfordert zusätzlich deren separat genehmigte
Kontinuitätsbindung. Die Möglichkeit, einen Wechsel eigenmächtig durch
Operator oder Witness zu veranlassen, ist auszuschließen.

Bei Widerruf, Verlust oder Verdacht auf Kompromittierung keine neue
Bestätigung unter ungeklärter Vertrauenslage akzeptieren. Feststellen,
bis zu welcher Vertrauensgrenze historische Belege nachweisbar bleiben;
unsichere Folgen markieren und Originale erhalten. Keine Nachsignatur
als Ersatz für eine nicht nachweisbare Vergangenheit. Fortsetzung nur
auf Basis separat genehmigter Reconciliation und nachgewiesener
Kontinuität. Schlüsselhalter, Übergabeweg, Widerrufsquelle,
Gültigkeits-/Zeitregeln, Sequenz- und Retentionsmechanismus sowie
Recovery der Autorität selbst bleiben offen.

## 6. Prospektive Prüf- und Akzeptanzkriterien

| Späterer Prüffall – nicht ausgeführt | Akzeptanzkriterium |
|---|---|
| Frische Ausgangslage, gebundene Genesis und regulärer Anschluss | Unabhängig beobachtbare Historie; Plan-/Store-/Stream-/Config-Bindung und Count/Head stimmen bei allen betroffenen Streams überein. |
| Gemeinsamer Rollback von DB, Receipt und Witness | Interne Kohärenz des alten Stands hebt die jüngere unabhängige Bestätigung nicht auf; Weiterbetrieb wird abgewiesen. |
| Authentische alte Bestätigung statt neuester Auskunft, fehlende Auskunft oder gleicher Count mit anderem Head | HOLD vor Fortsetzung oder terminaler Einstufung; keine Ersetzung der bestätigten Historie. |
| Falscher Plan oder falscher Stream, vorgezogener Head ohne Anschlussbeleg | Kein Übertrag von Bestätigungen zwischen Bereichen und keine Anerkennung nicht belegter Fortsetzung. |
| Bestätigung verspätet oder fehlend, Zeitbasis nach Neustart unklar oder Intervall erreicht | Nach den später genehmigten Grenzen rechtzeitiger Stopp; keine Freigabe durch Cache, F01-ACK oder Archivkopie. |
| Genehmigter Schlüsselwechsel, Widerruf, Restore der Autorität | Nur der nachweislich autorisierte Übergang behält Kontinuität; unklare oder widerrufene Vertrauenslage und Rücksetzen der Autorität bleiben blockierend. |

Relevanz: OC05, OC07, OC08; Eingaben für OC09 und OC11. Tatsächliche
Organisation, Infrastruktur, Intervalle und Belegformate sind nicht
genehmigt. Keine Implementierung oder operative Prüfung in diesem Entwurf.
