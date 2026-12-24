# ECA-01 – PRQ-07 – Konsistenzprüfung der Custody-Architektur B+C v0.1.0

**Ergebnis: Die drei Entwürfe sind als konzeptionelle Verträge vereinbar,
wenn die folgende Reihenfolge und die getrennten Nachweistypen gelten.**
Das ist eine dokumentarische Prüfung gegen die Baseline
`06c6337fe3b344206cba65c53823f9234ab4954e`, keine Prüfung der Realisierbarkeit
der offenen Mechanismen oder der tatsächlichen Rechte.

## 1. Schnittstellen und Abhängigkeiten

| Nachweis | Aussteller und Aussage | Darf nicht als Ersatz gelten für |
|---|---|---|
| [F01: Commit-ACK](ECA-01-PRQ-07-F01-Authenticated-Custody-Transport-Design-v0.1.0.md) | Live-Witness in B; Commit genau der gebundenen Mutation. Ein Live-Head ist nur eine Zustandsauskunft. | Unabhängig neueste Position, Datenübernahme, Replay, Aussage über wissenschaftliche Gültigkeit. |
| [F02: Latest-Head](ECA-01-PRQ-07-F02-Independent-Latest-Head-Authority-Design-v0.1.0.md) | Unabhängige Autorität in C; authentifizierte Beobachtung und Anschluss an ihre eigene Historie. Aktuellste Position separat beziehen. | Synchroner Commit-ACK, Verwahrung der Bytes, Vollständigkeit des Runs. |
| [F03: Archiv-ACK](ECA-01-PRQ-07-F03-Independent-Archive-and-Restore-Design-v0.1.0.md) | Unabhängige Archivautorität in C; tatsächliche Übernahme der benannten Manifest-/Paketversion und ihres Typs. | Live-Commit, aktuelle Latest-Head-Auskunft, exakter Replay oder Wiederaufnahmegenehmigung. |

Alle drei binden den jeweils betroffenen Plan, Store, Stream und Zustand
über direkte Angaben oder eindeutige authentifizierte Referenzen.
Archivversion, F02-Bestätigungsreferenz und F01-Transaktions-ID sind
verschiedene Identitäten. Gleiche Digests, Counter oder ein gemeinsamer
Speicher begründen keinen Übergang von Vertrauensrechten. Weder Operator
noch Witness-Verwaltung dürfen über Infrastruktur, Recovery oder
Schlüssel die unabhängige Historie oder das Archiv zurücksetzen. Selbst
wenn F02 und F03 dieselbe unabhängige Verwaltung teilen dürften, bleiben
ihre Aussagen getrennt und ein gemeinsamer Ausfall ist mitzubeurteilen.
Bei Verlust dieser unabhängigen Vertrauensdomäne gibt es keine
Rollback-Zusage auf Basis der übrigen, möglicherweise gemeinsam
zurückgesetzten Systeme.

1. **Bootstrap:** F02 bestätigt zulässige frische Ausgangslage und
   Plan-/Quellbindung ohne bereits vorhandenen Genesis-Commit. Danach
   F01-Enrollment, anschließend F02-Bindung der tatsächlichen Genesis
   vor dem ersten Ereignis. So verlangt F01 keinen Nachweis eines noch
   nicht möglichen Commits.
2. **Lauf:** Lokales Pending/DB/Receipt, F01-Commit-ACK und exakter
   Live-Abgleich vor weiterem Lern- oder Registerfortschritt.
   Periodische F02-Bestätigung baut auf beobachteten Live-Zuständen und
   eigener Historie auf; sie wartet nicht auf F03. F03 übernimmt
   reguläre Pakete mit den für den betreffenden Prüfpunkt erforderlichen
   F02-Referenzen. Ein fehlender Nachweis verhindert keine gesondert
   autorisierte Verwahrung vorhandener Vorfallevidenz.
3. **Terminaler Übergang:** Zuerst Vorzustand der betroffenen Streams
   mit F02 binden, erforderlichen regulären F03-ACK für dieses
   Vorzustandspaket prüfen und exakten Replay belegen. Erst dann darf
   ein später autorisierter Ablauf die terminale Registermutation
   über F01 vornehmen. Den daraus entstandenen Folgezustand separat über
   F02 bestätigen und über F03 sichern. Der Folgezustand ist keine
   Vorbedingung seines eigenen Commits. Fehlt danach ein Nachweis, den
   eventuell bereits festgeschriebenen Registereintrag erhalten, den
   Vorgang operativ als ungeklärt behandeln und keinen bestätigten
   Abschluss veröffentlichen. Die Abbildung dieser Unterscheidung im
   späteren Orchestrator und die beiden Paketgrenzen sind offen.
4. **Restart/Restore:** F02 unabhängig beziehen und gegebenenfalls
   nachgewiesenen Live-Vorsprung neu bestätigen. F03-Prüfung und
   Quarantäne-Replay nutzen diese Evidenz, erzeugen sie aber nicht.
   Pending und unklare Transaktionsbefunde bleiben auch bei passenden
   Heads separat blockierend. Reconciliation und eine mögliche
   Wiederaufnahme bedürfen getrennter Genehmigung.

## 2. Gemeinsame Fehlerzustände

| Lage | Architekturweite Disposition |
|---|---|
| Witness oder Archiv möglicherweise festgeschrieben, ACK verloren | Keine Vermutung eines Nicht-Commits; Stopp an der betroffenen Grenze. Befund nur zur konkreten Identität aus der jeweiligen autoritativen Quelle; keinerlei automatische Mutation, Wiederholung oder Freigabe. |
| Live-Stand, Receipt oder Archiv älter als unabhängig bestätigter Head | Kein Resume und keine terminale Einstufung; gegebenenfalls Quarantäne-Replay als historische Befundaufnahme. |
| F02 nicht erreichbar, widersprüchlich oder nicht nachweislich aktuell | Am verbindlichen Haltepunkt HOLD, im Lauf spätestens vor dem nächsten Schritt außerhalb des genehmigten Fensters; unklare Einhaltung blockiert. Keine Freigabe per Cache, Live-ACK oder Archivversion. |
| Wechsel des Vertrauensankers oder Recovery unklar | Neue Nachweise nicht akzeptieren; historische Evidenz und ihre bisherige Gültigkeitsgrenze dokumentieren. Unabhängige Kontinuität muss vor weiterer Verwendung belegt sein. |
| Fehlende Paketteile, Kapazitäts-/Speicherverlust oder inkonsistenter Schnitt | Keine Aufwertung zu vollständiger Evidenz. Vorhandenes erhalten, Kosten und Unsicherheit dem ursprünglichen Versuch zuordnen. Kein Ersatzlauf, Überschreiben oder Rekonstruieren. |

## 3. Auswirkungen auf die bestehenden Verträge

| Verpflichtung | Beitrag und weiterhin fehlender Nachweis |
|---|---|
| OC01–OC03 | F01–F03 liefern Rollen-, Rechte- und Recovery-Grenzen. Tatsächliche Rollenübernahme, unabhängige Übergabe und Nachweis der effektiven Rechte am Ziel fehlen. |
| OC04–OC06 | F01 beschreibt frische Genesis, ACK-vor-Fortschritt und Fehlerfenster; F02 bindet Genesis und erkennt beobachtbaren Rollback. Keine Zieltests durchgeführt. |
| OC07–OC09 | Ausfall und unabhängige Bestätigung in F01/F02, Transfer, Quarantäne und Replay in F03. Kein Nachweis aus tatsächlichen getrennten Rollen, Zielsystemen oder Speichergrenzen. |
| OC10–OC11 | Fail-closed und Evidenzerhalt fachlich beschrieben. Speicherspezifischer Störfallnachweis an isolierter Testevidenz und unabhängige Reconciliation-/Retentionsprüfung ausstehend. |
| OC12 / [PRQ-08](ECA-01-PRQ-08-Resource-Qualification-v0.1.0.md) | Eine serielle Ausführungsspur; monotone Wandzeit einschließlich synchroner ACKs. Materielle Beiträge weiterer Hosts separat erfassen und die gemeinsame Messgrenze für Witness, F02, Transfer und Archiv vor Festlegung der Caps entscheiden. Staging, Sidecars, temporäre Sicherungen, Restore und Fehlversuche einbeziehen. RQ02 braucht RQ01 und OC01–OC11, **nicht OC12**; OC12 erst nach RQ07 und unabhängiger Bestätigung. Keine Cap-Werte oder Qualifikation aus Entwürfen oder lokalen Untergrenzen. |
| [PRQ-09](ECA-01-PRQ-09-Prospective-Analysis-and-Decision-Rules-v0.1.0.md) | Vorgesehene Reihenfolge, Zuordnung, Status-, Kosten- und Fehlerbelege bleiben exakt gebunden. Keine Neuordnung, Ersatzzuordnung, Selektion oder stillen Retries bei Custody-Ausfall; ursprüngliche Disposition und Unsicherheit erhalten. Kandidatenvertrag, wissenschaftliche Regeln und Freigabe bleiben unverändert. |
| [REL01](ECA-01-REL01-Pilot-Orchestrator-Design-v0.1.0.md) | Der heutige Rehearsal-ACK für lokale Kopien bleibt Entwicklungsbeleg. Spätere Integration müsste echte F01/F02/F03-Nachweise und die Vor-/Folgezustandsgrenze durchsetzen und gesondert geprüft werden; keine Änderung an REL01, keine Vorwegnahme von REL02. |

Custody ergänzt den Nachweis um Zustands- und Übergabebindungen; sie
ändert keine Ereignissemantik, Lern-/Bewertungslogik, wissenschaftlichen
Manifeste, Versuchszuordnung oder [Seed Freeze v2](ECA-01-PRQ-05-Seed-Freeze-v2.md).
Spätere Entwicklungsprüfungen benötigen getrennt genehmigte
Entwicklungs-IDs und Seeds im vorgesehenen Namensraum, keine Pilot-Seeds,
und behalten alle Versuche. Kein Adapter darf historische Nachweise
umschreiben oder eine neue Vertrauensidentität rückwirkend einsetzen.

## 4. Offene Designentscheidungen

- Tatsächliche Rollen, Rechte, Infrastruktur- und Recovery-Grenzen;
  getrennte oder gemeinsame unabhängige Verwaltung von F02 und F03.
- Transport und Authentisierungsprofil, Identitätsübergabe und Widerruf,
  F01-Timeouts, dauerhafte Commit-Zuordnung und lesender Befundweg;
  Kompatibilität der späteren Erweiterung ohne Umschreiben alter Formate.
- F02-Kettenanschlussnachweis, unabhängige aktuelle Auskunft,
  Zeitbasis, Takt, maximal unbestätigtes Intervall und Kontinuität bei
  Restore oder Schlüsselwechsel der Autorität selbst.
- F03-Sicherungsmethode, Erfassungspunkte, Nachweiskatalog für Vor- und
  Folgezustand, Retention, Zugriff, Ausfallgrenzen, ACK-Befundweg und
  Quarantäne-Regeln; spätere Abbildung ungeklärter Terminalzustände.
- Messgrenzen, spätere Akzeptanzwerte und Disposition bei Überschreitung;
  Genehmigung von Testumgebung, Testmitteln und Testausführung getrennt.

Die Prüfung hat keine Implementierung, keine operative Evidenz und
keine Rollen- oder Infrastrukturfreigabe zur Folge. **OC01–OC12 bleiben
OPEN, PRQ-07 bleibt HOLD und PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.**
