# ECA-01 – PRQ-07-F05 – Executable Protocol Reference Model v0.1.0

**DEVELOPMENT ONLY – isoliertes symbolisches Referenzmodell.** Grundlage:
[F04 v0.1.1](ECA-01-PRQ-07-F04-Formal-Protocol-and-State-Transition-Qualification-v0.1.1.md)
und konzeptionelle Baseline `70dba685842dcc02b9ca8d537eb3068d5603d362`.
Keine Änderung am bestehenden Produktivcode, keine Integration in
REL01, keine Infrastruktur, keine Learner, keine Pilot-Seeds,
keine Netzverbindung aus dem Modell, keine operative Freigabe.

## 1. Umfang und Ausführung

Der Ordner [reference_models/prq07_f05](reference_models/prq07_f05/)
enthält `model.py` und `test_model.py`. Das Modell arbeitet nur
mit unveränderlichen Python-Datenklassen und einem expliziten
Übergangsgenerator. Der Suchalgorithmus ist deterministische
Breitensuche; bei einer Kanteninvariantenverletzung liefert er die
Übergangsspur vom Anfangszustand mit. Keine Drittbibliotheken, kein
Zugriff auf src/babyai, keine SQLite-Datenbank, keine Dienste, keine
Socket-Aufrufe, keine produktiven Testfixtures.

Vom Repository-Root unter dem vorgesehenen Python 3.12:

```bash
cd research/reference_models/prq07_f05
PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest -v
PYTHONDONTWRITEBYTECODE=1 python3.12 model.py
```

Nicht in die produktive Regression umdeuten. Nur symbolische Werte
werden verwendet. Ein Ereignis ist ein Modellschritt, keine
Interaktion einer KI mit ihrer Umwelt.

## 2. Abstraktionsabbildung

- Ein fest gebundener Stream mit Genesis, einer regulären Mutation
  (Count 1) und einer terminalen Mutation (Count 2). Der terminale
  Schritt ist eine Abstraktion des Registerübergangs, **kein** echtes
  mehrdimensionales Run-/Register-Schnittmodell. Genesis und ihre
  autorisierte frische Ausgangslage sind ein idealisierter Schritt.
- Getrennt: lokale DB/Receipt-Werte, Pending-Identität, live Witness,
  dauerhaft atomarer Journalbefund, historische (ghost) Commitmaske,
  Zustellungsqueue mit maximal zwei Kopien, sichtbarer ACK und lokale
  Kenntnis, HOLD und getrennte explizite Abschlussfreigabe.
- F02 ist eine idealisierte monotone unabhängige Bestätigung und
  explizite frische Abfrage; ein fest lineares Präfix ersetzt reale
  Hash-/Ketten- und Identitätsbeweise. Verlust der Kontinuität
  sperrt. Die Restore-Transition modelliert eine **erkannte**
  Rücksetzung und sperrt die Witness-Autorität; keine Erkennung
  beliebiger Restore-Ereignisse oder Lösung der Recovery-Attestation.
- Eine lokale künstliche Altersgrenze von zwei Ticks (kein
  realer Timeout, keine Millisekunden/Schritt-Cap); eine serverseitige
  Fence-Operation wird als idealer dauerhafter atomarer Guard gegenüber
  genau der alten Mutation modelliert. Sie löscht keine in-flight
  Nachrichten. Finaler Nicht-Commit benötigt autoritativen Befund plus
  Fence. Ein Client-Timeout blockiert nur Clientfortschritt.
- F03 trennt Staging, reguläre Annahme, sichtbaren ACK, aktuelle
  Wiederauffindbarkeit, Replay und Vorfallannahme; je Schnitt eine
  symbolische unverwechselbare Version. Nach Verlust keine Neuerzeugung
  derselben Version. Replay ist eine idealisierte zulässige Prüfaussage,
  **kein** realer Replay, kein Daten- oder Archivkonsistenzbeweis.
- Ein positiver Reconciliation-Pfad zeigt eine getrennte symbolische
  Reviewer-Disposition und Autorisierung nach passenden Befunden.
  Die ursprüngliche Vorbereitung bleibt in einer Ghost-Maske erhalten.
  Dieser Weg prüft keine tatsächlich sichere Fortsetzungsumgebung:
  deren Existenz wird für diesen abstrakten Fall vorausgesetzt.
  Nicht-Commit bleibt ohne Wiederholung disponierbar. Ein fehlender
  Archiv-ACK kann auch nach lesendem Annahmebefund HOLD bleiben.
- Trusted flags und symbolische Guards sind **Modellannahmen**:
  keine Rollenprüfung, Schlüsselrotation, Authentisierung, echte
  Vertraulichkeit, Freshness-Protokolle, atomare Speicherimplementierung
  oder verbindliche Ressourcenmessung. Mehrstrom-Interleavings,
  konkurrierende Autoren, Zeit-/Fortschrittsbindung, unbemerkte
  gemeinsame Rücksetzung und tatsächliche Revocation-/Recovery-Protokolle
  brauchen weitere Modelle und spätere Tests. Die explizite
  Rollback-Beobachtungsfunktion zeigt nur die Erkenntnisgrenze des
  bereits bestätigten Präfixes.

## 3. Prüfumfang und Ergebnisse

Ausgeführt in der isolierten Arbeitsumgebung unter CPython 3.12.16;
nicht auf dem Debian-Notebook des Owners. Kein bestehender ECA-Test
ausgeführt. Keine Netzoperation und keine echten Store-Operationen.

| Prüfung | Beobachtung |
|---|---|
| Unittest | 19/19 PASS, keine Skips, Exit 0 |
| Breitensuche | Tiefe ≤30, maximal 200.000 Zustände |
| Erreichte verschiedene Zustände | 38.749 |
| Geprüfte Übergangskanten | 144.856 |
| Zustände am Tiefenrand (nicht expandiert) | 6.984 |
| Zustandslimit erreicht | nein |
| Historisch freigegebene Modellzustände innerhalb des Bounds | 1 |

Die Kantenprüfungen kontrollieren monotone Ghost-Historien,
Commit nur mit vorbereitetem Vorgang, keinen zweiten historischen
Commit, Archivversionsschutz, HOLD ohne neue Submission/Freigabe
und Release nur nach passender terminaler und Archiv-/Head-Evidenz.
Der Tiefenrand ist nicht expandiert. Kein vollständiger Beweis für
unbeschränkte Spuren, keine Fairness-/Liveness-Verifikation, keine
Messung von Utility oder Proportionality.

| F04-Kriterium | Symbolische Teilabdeckung (nicht operative Erfüllung) |
|---|---|
| A1 | Normale Genesis/Run/Terminalspur, Vor-/Folgearchiv, einmaliges Release; mehrdimensionale Schnitte und tatsächliche Persistenz fehlen. |
| A2 | Lokale DB/Receipt-Teilschritte, verlorene/verspätete ACKs, doppelte Zustellung, Neustart und falscher ACK; Bindungen sind abstrahiert, keine reale Nachrichten- oder Identitätsprüfung. |
| A3 | Timeout ohne Fence erlaubt alte wirksame Zustellung; endgültiger Nicht-Commit erst nach idealer serverseitiger Sperre; erkannte Restore-Kopie nicht promotbar. |
| A4 | Bestätigtes Präfix und nicht erkennbarer Suffix, Verlust der F02-Kontinuität sperrt; keine reale Epochen-/Restore-Kontinuität. |
| A5 | Teilpaket, ACK-Verlust, Verlust nach Annahme, keine Wiederverwendung einer Archivversion; symbolischer Replay, keine SQLite-Sicherung. |
| A6 | Explizite reguläre Fortschrittsspur und HOLD-Kontraste, künstliche Zeitgrenze; reale Rechtzeitigkeit, Fairness, Ressourcen fehlen. |
| A7 | Beispiel separater autorisierter positiver Wiederaufnahme, abgewiesene/ungeklärte Fälle, append-only Disposition; keine reale Wiederaufnahmegenehmigung. |

Für die nächste Revision sind eine echte mehrstromige formale
Verfeinerung, modellierte Bindungs-/Epochenkonflikte, Recovery-Fences,
Zeit-/Ressourcengrenzen und eine Liveness-Analyse vorzuschlagen.
Keine Erweiterung in die qualifizierte Lernarchitektur ohne gesonderte
Entscheidung.

## 4. Disposition

F04 v0.1.0 wurde bytegleich erhalten; F04 v0.1.1 präzisiert Release,
Reconciliation und die zwei Wirkungsgrenzen. F05: **PASS in den 19
definierten Entwicklungstests und der angegebenen beschränkten Suche**.
F04-A1–A7 bleiben als vollständige spätere Kriterien offen.
Keine Behauptung von HSRT-Konformität oder wissenschaftlichem Lernerfolg.
OC01–OC12 OPEN. PRQ-07 HOLD. PRQ-10 HOLD-NOT-AUTHORIZED.
Kein Pilot.
