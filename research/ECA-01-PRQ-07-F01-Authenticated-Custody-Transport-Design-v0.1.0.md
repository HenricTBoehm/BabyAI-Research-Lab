# ECA-01 – PRQ-07-F01 – Authenticated Custody Transport Design v0.1.0

**Status: konzeptioneller Entwurf für B+C.** Der
[Owner-Entscheid vom 24.12.2026](ECA-01-PRQ-07-Custody-Feasibility-Assessment-v0.1.1.md#7-owner-entscheidung-vom-24122026)
genehmigt die Ausarbeitung, keinen Dienst, Transport, Schlüssel oder
Implementierungsauftrag. Bezug: `06c6337fe3b344206cba65c53823f9234ab4954e`.
F01 behandelt den Live-Witness in B; [F02](ECA-01-PRQ-07-F02-Independent-Latest-Head-Authority-Design-v0.1.0.md)
und [F03](ECA-01-PRQ-07-F03-Independent-Archive-and-Restore-Design-v0.1.0.md)
liefern separate Nachweise. **OC01–OC12 OPEN; PRQ-07 HOLD; PRQ-10
`HOLD-NOT-AUTHORIZED`.**

## 1. Transportunabhängige Schnittstelle

Die folgenden Bezeichnungen sind fachliche Operationen und keine
Endpunkte, Datenbanktabellen oder Festlegung eines Drahtformats. Ein
späterer Adapter muss die Semantik des bestehenden
[`WitnessStore`](../src/babyai/eca01_custody.py#L49) erhalten.
Ein Zustand ist das Tupel aus Konfigurations-/Manifestdigest, Count und
Head **im Kontext eines bestimmten Stores und Streams**.

| Operation | Eingabe und Vorbedingung | Ergebnis |
|---|---|---|
| `head` | Autorisierte Leseanfrage für einen konkreten Stream im gebundenen Store. | An die Anfrage gebundener beobachteter Live-Zustand oder ausdrücklich „nicht vorhanden“. Nichterreichbarkeit ist niemals „nicht vorhanden“. Keine Fortschreibung und kein unabhängiger Latest-Head. |
| `enroll` | Schriftlich gebundener Plan, freier Stream und exakt gebundene Genesis (`count=0`, `head=config`). Die F02-Ausgangslage ist vor dem ersten Enrollment zu bestätigen. | ACK erst nach dauerhaftem Commit genau dieser Genesis; kein Überschreiben bereits vorhandener Historie. |
| `advance` | Erwarteter Vorzustand und genau ein Folgezustand: Count +1, gleicher Konfigurationsdigest, geänderter Head. Compare-and-Swap gegen den **vollständigen** tatsächlichen Vorzustand. | ACK erst nach dauerhaftem Commit von Zustand und zugehörigem Ketteneintrag. Abweichender Vorzustand erlaubt weder Überspringen noch erneutes Enrollment. |
| Befundabfrage für Reconciliation | Gesondert autorisierte, rein lesende Abfrage zu einer konkreten Transaktionsidentität; kein Ausweichpfad für Mutationen. | Authentifizierter protokollierter Commit-/Ablehnungsbefund, soweit beweisbar, sonst „ungeklärt“. Auch ein belegter Befund erlaubt keine automatische Wiederaufnahme. |

Der Prototyp hat kein separates entferntes Befundregister. Die letzte
Zeile beschreibt eine Anforderung an eine spätere Erweiterung oder
einen gleichwertigen überprüfbaren Befundweg, keinen bereits
implementierten Aufruf. Es gibt keinen Reset-, Restore- oder
Reparaturbefehl über die Witness-Schnittstelle.

## 2. Authentifizierung, Rollen und Identitäten

Beide Seiten müssen vor Verarbeitung authentisiert werden. Der Operator
prüft die zu Store und freigegebenem Kontext gehörige Witness-Identität.
Der Witness prüft die tatsächliche Identität des Anfragenden und getrennt
davon dessen Befugnis je Plan, Store, Stream und Operation. Mutationen
benötigen eine ausdrückliche Schreibbefugnis; Lese- und Reviewrollen
bekommen sie nicht. Operatoridentität, Custody-Service und
administrative Rechte dürfen nicht zusammenfallen. Kein direkter
Operatorzugriff auf Witness-Speicher, Runtime, Trust-Konfiguration,
Snapshots oder Restore. Vertrauensanker und Erstübergabe sind unabhängig
zu bestätigen; der Transport muss Integrität und Vertraulichkeit
schützen. Fehlen aktuelle Vertrauens- oder Widerrufsinformationen,
werden Anfragen beziehungsweise Antworten nicht akzeptiert.

`SO_PEERCRED` authentisiert eine lokale Kernel-Gegenstelle, nicht einen
entfernten Dienst. Eine gemeldete UID, eine Store-ID oder ein Digest
allein authentisieren keine Gegenstelle. F02- und F03-Autoritäten
erhalten durch F01 keine Witness-Schreibrechte.

| Identität | Mindestbindung und Bedeutung |
|---|---|
| Anfrage-ID | Eindeutige Referenz im authentisierten Kontext; bindet Protokollversion, Rollen-/Dienstidentität, Store, Stream, Plan, Operation und exakten semantischen Inhalt. Sie korreliert eine Antwort mit dieser Anfrage, nicht mit einer TCP-Verbindung oder allein mit einem Count. Versions- und Freshness-Kontext müssen mitgeprüft werden. |
| Transaktions-ID | Stabile, vor dem ersten Versand gebundene Referenz einer **logischen Mutation**, auch über Neustart und Verbindungswechsel hinweg. Bindet Kontext, Operation und Vor-/Folgezustand. Dieselbe ID mit abweichendem Inhalt ist ein Konflikt. Neue Anfrage-IDs dürfen dieselbe Mutation nicht zu einer neuen Mutation machen. |
| ACK-Identität | Authentifizierter Erfolgsnachweis der autorisierten Witness-Instanz; bindet Anfrage-ID, Transaktions-ID, Operation, Store, Stream, Plan, Vorzustand und dauerhaft festgeschriebenen Folgezustand samt Commit-Referenz und Vertrauenskontext. Sie ist weder F02-Bestätigung noch F03-Archiv-ACK. |

Für eine spätere Implementierung muss der Witness die Zuordnung zwischen
Mutationsidentität, Inhalt und Commit dauerhaft und atomar mit der
Fortschreibung festhalten, oder einen gleichwertig belastbaren
Transaktionsnachweis vorlegen. Ein nur im RAM aufbewahrter
Duplikatfilter reicht nach einem Neustart nicht. Wie diese Bindung ohne
Änderung historischer Witness-Belege eingeführt wird, bleibt offen.

## 3. Nachrichtenfehler und Entscheidungsregeln

- **Doppelte Mutation:** nie ein zweiter Commit. Eine bereits bekannte
  Transaktions-ID mit identischem Inhalt darf höchstens zur lesenden
  Befundauskunft über den früheren Vorgang führen. Eine alte
  Erfolgsantwort ist kein neuer ACK und öffnet keinen angehaltenen Lauf.
  Dieselbe ID mit anderem Inhalt wird abgewiesen.
- **Verspätet, vertauscht oder veraltet:** Antworten ohne aktuell offene,
  passende Anfrage bewirken keine Zustandsänderung am Client. Ein
  abweichender CAS-Vorzustand, nicht bestätigter Rollenwechsel oder
  unklarer Aktualitätsbezug führt zu Stopp und Abgleich, nicht zur
  stillschweigenden Anpassung des erwarteten Zustands.
- **Timeout, Verbindungsabbruch und verlorener ACK:** Sobald eine Mutation
  den Client möglicherweise verlassen hat, ist ihr Ausgang ohne
  belastbaren Commit- oder Nicht-Commit-Befund **ungeklärt**. Insbesondere
  **ein verlorener ACK beweist keinen Nicht-Commit**. Fehlerantwort,
  fehlender Eintrag in einer flüchtigen Liste, Ausbleiben einer Antwort
  oder ein nachträglicher `head` allein sind kein Beweis, dass diese
  Mutation nicht stattgefunden hat. Transport- und Bibliotheks-Retry für
  mutierende Aufrufe sind auszuschließen.
- **Wiederanlauf:** Nach Prozessneustart oder Wiederverbindung keine
  automatische Wiederholung, keine Fortsetzung anhand eines Cache-ACKs.
  Eine separat autorisierte Reconciliation prüft Pending, DB, Receipt,
  den dauerhaften Transaktionsbefund sowie unabhängige F02-/F03-Evidenz.
  Originale bleiben erhalten. Kann der Ausgang nicht belegt werden,
  bleibt der Stopp bestehen; ein belegter Ausgang ist noch keine
  Wiederaufnahmefreigabe.

## 4. Fail-closed-Zustandsautomat

| Zustand | Übergang und erlaubte Folge |
|---|---|
| **Gesperrt** | Start oder Neustart ohne gültige Berechtigung und Nachweise. Erst nach geprüfter Identität, freigegebenem Entwicklungsumfang und den einschlägigen F02-/F03-Haltepunkten kann ein neuer oder separat freigegebener Lauf **bereit** werden. Ein offener Pending-Vorgang wechselt direkt zu **HOLD**. |
| **Bereit** | Exakten Vorzustand prüfen, Pending und Bindung der Mutation dauerhaft erfassen. Erst dann **Pending**. Kein weiterer Schritt bei Abweichung. |
| **Pending** | Bei `advance` lokalen Schritt und Receipt gemäß bestehender Semantik schreiben, Witness-Mutation einmal übergeben und auf den passenden ACK warten. Beim Enrollment gilt die separat gebundene Genesis-Reihenfolge; die prospektive Identitätsbindung muss auch dort vor Versand dauerhaft sein. Bei Unterbrechung, Nichtübereinstimmung oder ausbleibendem Nachweis nach **HOLD**, unabhängig davon, ob der Commit tatsächlich erfolgt ist. |
| **ACK geprüft** | Nur ein passend authentifizierter Commit-ACK führt hierher. Exakt erwarteten Live-Zustand zurücklesen und lokale Evidenz prüfen. Nur im ununterbrochenen regulären Ablauf darf Pending nach der bestehenden Semantik ausgeräumt werden. Der nächste Schritt ist erst nach Prüfung des F02-Bestätigungsfensters zulässig; F03 bleibt für die entsprechenden Haltepunkte zusätzlich erforderlich. |
| **HOLD** | Keine Mutation, kein Lernen, kein Registerfortschritt oder terminaler Erfolg. Nur Evidenzsicherung und gesondert autorisierte Reconciliation. Kein Rückweg allein durch Live-Head, alte ACKs oder Verbindungsaufbau. |

Die Uhrgrenzen für Authentisierung, Transport und Commit-Beobachtung sind
noch zu genehmigen. Sie begrenzen das Warten, nicht die tatsächliche
Commit-Wirkung einer schon zugestellten Anfrage.

## 5. Kompatibilität, offene Fragen und spätere Tests

Im bestehenden [`AnchoredJournal`](../src/babyai/eca01_custody.py#L246)
folgen beim Append auf Pending die lokale DB-/Receipt-Fortschreibung,
Witness-Advance, Head-Abgleich und erst dann das Entfernen von Pending.
Beim Enrollment wird dagegen nach Pending zuerst die Genesis am
Witness verankert und erst danach das lokale Journal angelegt und
abgeglichen. Eine dabei unterbrochene Initialisierung darf nicht mit
derselben ID neu begonnen werden. F01 verlangt
zusätzliche Transport-/Transaktionsbindung für B, ohne vorhandene
Receipts, Head-Digests, Witness-Historien oder Pending-Marker umzudeuten.
Transporthülle, dauerhafte Zuordnung zu Pending und Anpassung auf Seite des
späteren Adapters sind separat zu entwerfen. Kein Rebind alter Stores und
kein Absenken der vorhandenen Fail-closed-Bedingungen.

Offen sind der konkrete Transport und sein Authentisierungsprofil,
Vertrauensanker und Widerrufskanal, Versionierung und Kodierung,
Anfrage-/Zeitgrenzen, Umfang und Aufbewahrung des dauerhaften
Transaktionsnachweises sowie Rechte, Befundweg und Reconciliation bei
Prozess- oder Dienstneustart. Keine Parameterwerte werden hier festgelegt.

| Prospektiver Prüffall – nicht ausgeführt | Akzeptanzkriterium |
|---|---|
| Unbekannte, falsche oder widerrufene Gegenstelle; valide Identität ohne Stream-/Operationsrecht | Keine Mutation und kein akzeptierter ACK; nachvollziehbarer ablehnender Befund. |
| Falscher Store/Plan/Vorzustand, ACK für anderen Count/Head oder andere Anfrage | Stopp vor Fortsetzung; kein Register-/Lernfortschritt durch unpassende Antwort. |
| Doppelte Mutation vor und nach Neustart; gleiche Transaktions-ID mit anderem Inhalt | Höchstens ein Commit für den identischen Vorgang; kein zweiter Commit und kein Erfolg bei Konflikt. |
| Ausfall vor lokalem Commit, zwischen DB und Receipt, vor Witness-Commit und nach Witness-Commit vor ACK | Vor-/Nachbestände belegbar; bei Ungewissheit Pending/Originale erhalten, kein automatisches Wiederholen. Beim letzten Fall ist der Commit im Witness nachweisbar, obwohl der Client anhält. |
| Verspäteter ACK, erneuter Verbindungsaufbau oder Neustart bei Pending | HOLD bleibt wirksam; lesender Befund führt ohne separate Reconciliation zu keiner Fortsetzung. |
| Regulärer Durchlauf und Dokumentation der Fehlerfälle | Ein Fortschritt je zulässiger Mutation, passende Receipt-/Head-/Count-Bindung und ACK vor Fortsetzung; belegte Dauerhaftigkeit und Nachvollziehbarkeit auf der später freigegebenen Entwicklungsumgebung. |
