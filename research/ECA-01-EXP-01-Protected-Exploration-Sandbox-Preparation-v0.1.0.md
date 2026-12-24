# EXP-01 – Protected Exploration Sandbox v0.1.0

Datum: 24.12.2026 · **PREPARED / DESIGN ONLY · keine Ausführungsfreigabe.**

## 1. Owner-Entscheidung und Geltungsbereich

> Ich genehmige die konzeptionelle Vorbereitung von EXP-01 – Protected Exploration Sandbox.
>
> Ziel ist ein begrenzter, vollständig isolierter Erfahrungsraum für die Baby-KI, getrennt vom wissenschaftlichen Versuchsdesign ECA-01.
>
> Keine Änderung der qualifizierten Baseline, keine Verwendung von Pilot-Seeds, keine Netzwerkverbindung und keine Pilotfreigabe.
>
> Die Durchführung explorativer Versuche bedarf einer separaten Genehmigung.
>
> htb

Diese Entscheidung erlaubt ausschließlich einen Entwurf. Keine Implementierung,
Umgebungsbereitstellung, Seed-Erzeugung, Lerninteraktion, Änderung von
Produktivcode, Git-Register oder Pilotartefakten. Das Dokument beschreibt
Anforderungen an eine separate spätere Entwicklungsimplementierung und
deren Prüfung. Es erteilt keine solche Freigabe.

Referenz: technisch freigegebener ECA-01-Kandidat
`32f5f95f2a72c9791821dfe6fdebd9cf6a0ed485`, Tree
`4dec0a8cebb2a45ba044843952cdab0f1d7cefa7` (RQ01-F02).
PRQ-05 Seed Freeze v2 bleibt unverändert. PRQ-07-F04/F05 sind zusätzliche
Entwicklungsnachweise, keine operative Isolation oder Freigabe. Der exakte
künftige Quell- und Laufzeitstand für EXP-01 ist noch zu binden.
Das bestehende ECA-01-Protokoll, insbesondere E0/E1, die 160 geplanten
Zuweisungen und 320.000 geplanten Interaktionen, bleibt separat.
PRQ-10 bleibt `HOLD-NOT-AUTHORIZED`.

## 2. Forschungsfrage – erste selbstständige Erfahrungen

Kann ein einfaches, erfahrungsbasiertes Lernsystem in einem geschützten
synthetischen Raum seine eigenen Beobachtungs-/Handlungsfolgen speichern,
seine Vorhersagen aktualisieren und innerhalb einer vorab begrenzten
Handlungsmenge eigenständig Entscheidungen treffen?

Exploratives Ziel: den Ablauf wahrnehmen, handeln, Konsequenz beobachten,
Erfahrung dauerhaft erfassen, Modell anpassen und erneut handeln
transparent beobachten. Keine Wirkungsschätzung, keine Rangfolge von
Policies, kein Hypothesentest über ECA-01-Lernfortschritt. Ein negativer,
stagnierender oder unerwarteter Verlauf bleibt informative Entwicklungs-
evidenz; er ist kein Anlass für einen ersatzweisen erfolgreichen Versuch.

## 3. Vorgeschlagener Erfahrungsraum EXP-W0

**Entwurfskandidat**, keine bereits implementierte Fixture: kleines
endliches diskretes Erkundungsspiel, ohne reale Umwelt oder externe
Eingaben. Kandidat für die erste Ausbaustufe:

| Gegenstand | Vorgeschlagener Umfang |
|---|---|
| Welt | Kleiner synthetischer Graph mit sechs abstrakten Orten und einer stabilen lokalen Übergangsstruktur; keine E0/E1-Fixture. |
| Beobachtungen | Endliches Alphabet sichtbarer Orts-/Objektmerkmale, aktueller Beobachtungscode und verfügbare Aktionen; keine verborgene Zustands-ID, sofern sie nicht ausdrücklich als beobachtbar deklariert wird. |
| Aktionen | Drei diskrete symbolische Aktionen, z.B. erkunden, wechseln, beobachten. Keine frei formulierten Befehle. Alle Aktionen enden innerhalb der simulierten Welt. |
| Konsequenzen | Simulierte Zustandsänderung und Beobachtung; ein begrenzierter kontrolliert variabler Kanal kann später hinzukommen. Erste Version vorzugsweise deterministisch zur Verständlichkeit. |
| Start | Frischer Learner mit deklarierten Prioren, keine Pilotdaten, keine historischen Lernergewichte oder erworbene Erfahrung. |
| Feedback | Eigenes Vorhersagemodell, beobachtete Abweichung und lokaler Lernfortschritt. Keine externen Belohnungen, kein verborgenes Lehrersignal. |

Der konkrete Graph, Übergangskern, Alphabet, Modellprior und
Konfiguration sind vor Implementierung zu spezifizieren. Ein späterer
Fixture-Verifier darf den vollständigen Zustandsraum kennen; der Learner
darf weder diesen Verifier noch die verborgene Übergangstabelle oder
Evaluationswahrheit erreichen. Keine Ausgestaltung der Fixture in diesem
Entwurf; keine Seed- oder Parameteroptimierung anhand von Pilotwissen.

Als erste Policy ist eine unveränderte, kompatible Kopie des vorhandenen
Lernfortschritt-Prinzips (keine Änderung am freigegebenen Code)
zu prüfen. Adapter, falls erforderlich, ausschließlich in einem separaten
EXP-Entwicklungsbereich. Deklarierte Priors, erlaubte Beobachtungen und
Aktionen vorab dokumentieren. Keine LLM-Komponente, kein selbständiger
Codezugriff, keine Selbstmodifikation und keine Erweiterung der eigenen
Berechtigungen.

## 4. Verantwortungs- und Autonomiegrenze

| Akteur | Zuständigkeit |
|---|---|
| Owner | Genehmigt den exakten Umfang, Grenzen und später jeden Versuch. |
| Experiment-Operator | Richtet nur separat genehmigte isolierte Entwicklungsumgebung ein, führt genehmigte Versuche aus, erhält alle Befunde; keine nachträgliche Auswahl günstiger Läufe. |
| Geschützter Runner (externe Kontrolle) | Erzwingt zulässige Aktionen, Grenzen, Speicher-/Ressourcen- und Abbruchregeln unabhängig vom Learner; fail-closed. |
| Learner | Wählt selbst die nächste der erlaubten symbolischen Aktionen; aktualisiert seine Modellparameter anhand bestätigter eigener Erfahrungen. Kein Zugriff auf Controller, Dateisystem-API, Geheimnisse, Prozesse oder Netz. |
| Evaluator / Beobachter | Nur lesende Analyse der abgeschlossenen/angehaltenen Entwicklungsevidenz; keine Rückleitung versteckter Wahrheiten in den Learner. |

Der Runner darf keine Aktionen stillschweigend korrigieren oder ersetzen.
Eine ungültige Aktion wird vor jeder Simulationswirkung abgewiesen, als
Vorfall protokolliert und führt zunächst zum Stopp. Eine erwartete
Umweltkonsequenz ist dagegen Teil des Lernens und kein Governance-Fehler.
Die technische Fähigkeit, eine Aktion auszuführen, schafft keine neue
Handlungsberechtigung. Mehr Autonomie ist eine separate prospektive
Owner-Entscheidung nach überprüfbarer Qualifikation, nicht eine Belohnung
für mehr Schritte oder höhere Lernfortschrittswerte.

## 5. Isolierung und zukünftige Eintrittsbedingungen

Vor einer späteren Ausführungsfreigabe müssen folgende Anforderungen
tatsächlich nachgewiesen werden:

- Dedizierter unprivilegierter Prozess bzw. isolierte Laufzeit; keine
  Eskalationsrechte, keine externen Tools, keine realen Aktoren.
- Keine Netzwerkkonnektivität; ausgehende und eingehende Kommunikation
  auf Betriebssystemebene ausgeschlossen. Nicht bloß Verzicht auf eine
  Netzwerkbibliothek. Ist überprüfbare Isolation nicht verfügbar: STOP.
- Ausführung ausschließlich aus einem getrennten, genau gepinnten
  Entwicklungsbereich; qualifizierter ECA-01-Code, historische Stores,
  Seed Freeze und Pilotorchestrator nicht über schreibbare Pfade erreichbar.
  Keine Einbindung von privaten oder externen Benutzerdateien, Secrets
  oder Zugangsdaten; minimaler Laufzeit-/Importbereich.
- Ein frischer privater EXP-Ausgabebereich außerhalb des Git-Arbeitsbaums
  mit exklusiven Pfaden und eigenen Artefaktidentitäten. Keine Änderung
  fremder Daten; keine Wiederverwendung oder Überschreibung.
- Validierung von Beobachtungs-/Aktionsalphabet und expliziter Obergrenze
  vor Eintritt; verifizierbarer Stopp bei abweichenden Grenzen,
  unbekannten Eingaben, Schreibfehler, unterbrochener Bestätigung,
  Speichermangel oder unklarer Persistenz.
- Kein Aufruf oder Start eines ECA-01-Pilotpfads, keine Freigabedatei,
  keine Nutzung realer Custody-Dienste. Kein Rückgriff auf F05 als
  Nachweis tatsächlicher Betriebssystem-Isolation.
- Nachweis der Negativfälle zunächst mit separat genehmigten
  synthetischen Testdoubles ohne Learner-Interaktionen. Kein Netzwerk-
  oder Zugriffstest gegen reale externe Ressourcen.

Lokal isolierte Entwicklungsjournale und Integritätsprüfung sind geeignete
Entwicklungsbelege, aber kein Nachweis unabhängiger operativer Verwahrung.
Eigenständige Custody-Anforderungen des wissenschaftlichen ECA-01-Pilots
werden dadurch weder erfüllt noch ersetzt.

## 6. Seed-, Daten- und Erkenntnistrennung

PRQ-F02 trennt ECA-01 development-v2 (oberste Bits 01) und pilot-v2
(oberste Bits 10) in unsigned 64-bit. Vorschlag für EXP-01: eine
**separate zu reservierende** dritte Domäne (oberste Bits 11),
mit eigener Version, Fixture-/Run-/Stream-Bindung und getrennten
Umwelt-/Policy-RNGs. Keine Seeds werden hier erzeugt, gelesen oder
eingesetzt. Die vorgeschlagene Domäne ist nicht bereits reserviert.

Vor einer späteren Implementierungs-/Ausführungsgenehmigung:

1. Tatsächlich verfügbare Domänen, signed/unsigned-Kompatibilität sämtlicher
   Serialisierungen, PRNG-Semantik und historische numerische Aliase
   prüfen. Kein Maskieren/Überlaufen/Umdeuten von Werten.
2. Alle geplanten EXP-Schlüssel prospektiv fixieren; innerhalb der
   genehmigten Menge auf Kollisionen prüfen, außerdem gegen vollständige
   ECA-01-Entwicklungs- und Pilotdomänen, historischen Ausschlussbestand
   (inklusive bekannter externer/negativer Aliase) und alle vorangegangenen
   EXP-Entwicklungszuweisungen. Eine Kollision/ungeklärte Herkunft stoppt;
   keine automatische Neuziehung.
3. Manifest bindet exakt Domäne, Derivationsversion, Seeds, RNG-Streams,
   Source-/Runtime-Identität, Fixture, Policy, Grenzen, Run-ID, Kontext
   und Ausschlussbestand. Separates EXP-Präfix für IDs, Verzeichnisse,
   Receipts, Logs, Manifest-/Schemaidentitäten und Auswertungen.
4. Nicht aus Pilot-Seeds ableiten. Kein Pilot-Fixture-Verzeichnis,
   Pilotregister, Pilot-Manifest oder Pilot-Runner als Startpunkt.
   Entsprechend erforderliche Freeze-Metadaten dürfen bei späterem
   genehmigtem Disjunktheitstest ausschließlich lesend/offline verarbeitet
   werden, nicht als Learner-Eingabe.
5. Keine Übernahme von EXP-Lernergebnissen, Modellzuständen oder RNG-Zuständen
   in ECA-01. EXP-Erkenntnisse nicht zum stillen Tuning eingefrorener
   Hypothesen, Policy-Parameter, Seeds, Reihenfolge oder Entscheidungskriterien
   verwenden. Falls später eine solche Änderung wissenschaftlich sinnvoll
   erscheint: separater transparent begründeter, prospektiver neuer
   Protokollstand; bestehender Freeze bleibt unverändert.

## 7. Prospektiv begrenzter Versuchsumfang – nicht genehmigt

Kandidat für eine erste, besonders kleine Erfahrungsphase, der
ausschließlich nach technisch qualifiziertem Runner und neuer
ausdrücklicher Owner-Entscheidung ausgeführt werden dürfte:

| Parameter | Vorschlag (keine verbindliche Freigabe) |
|---|---|
| Umfang | Eine frische Zuweisung, höchstens 64 lokal bestätigte Interaktionen. Keine Vergleichsgruppe, keine Parallelität und keine automatischen Wiederholungen. |
| Zwischenbeobachtung | Lesende, für den Learner unerreichbare Snapshots an Start und an ausgewählten vorab festzulegenden Schrittzahlen; Abschluss-/Stoppbericht. |
| Zeit / Speicher | Als vorläufige konservative Kandidaten: 120 s monotone Wandzeit, 128 MiB Modellprozess-RAM, 16 MiB gesamter EXP-Ausgabebereich. Vor Freigabe an tatsächliche Toolchain, Ressourcenmessung und sicher durchsetzbare Limits anpassen; keine operative Cap-Zusage. |
| Abbruch | Erste erreichte Grenze oder Sicherheits-/Integritätsabweichung; kein stiller Retry, keine Ausweitung des Limits während des Laufs. |
| Fortsetzung | Keine automatische Fortsetzung. Bei sauberem Ende nur neue separate Entscheidung; bei Fehler zuerst Befund und Evidenzerhalt. |

Alle konkreten Parameter einschließlich exakter Zuweisung, Fixture- und
Policyversion, Seed-Manifest, Zielumgebung, Speicher-/Zeitlimiten und
Beobachtungspunkten bleiben als Kandidaten offen. Zeitlimit begrenzt
keine bereits wirksame Mutation; Controller muss keine neue Interaktion
starten und unklare lokale Persistenz erhalten. Die Zahlen sind keine
Schätzung der Ressourcen für ECA-01 und keine Pilot-Caps.

## 8. Beobachtungs- und Evidenzschema

Pro Interaktion: Run-/Schritt-ID, sichtbare Beobachtung vor und nach der
Aktion, gewählte zulässige Aktion, Auswahlgrund, Vorhersage vor Update,
Vorhersagefehler, lokal bestätigte Persistenz, Aktualisierung des
Vorhersagemodells und gebundene Modell-/Journalidentität.
Erfahrungen werden erst nach definiertem lokalem Persistenznachweis
gelernt, wie in der qualifizierten ECA-Architektur; bei Unsicherheit
kein weiterer Schritt. Externe Diagnose speichert keine versteckte
Wahrheit im Lernergedächtnis. Der spätere Bericht trennt tatsächliche
Interaktionen, Absichten, bestätigte Daten und unverifizierte Ausgänge.

Explorative Visualisierung: Schrittfolge der gewählten Aktionen,
Beobachtungsübergänge, besuchte beobachtbare Kontexte, Vorhersagefehler
und erklärte Entscheidungsgründe. Kein geschätzter kausaler Effekt,
keine Signifikanz-, Überlegenheits- oder Generalisierungsbehauptung aus
einem einzelnen Verlauf. Alle geplanten Versuche einschließlich
Abbruch/Fehler behalten ihre ursprüngliche Disposition. Rohartefakte
bleiben privat und außerhalb von Git.

## 9. Prüfgates und gestufte Autorisierung

| Gate | Kriterium | Status |
|---|---|---|
| EXP-G00 | Konzeptionelle Präparation und Owner-Bindung | PREPARED |
| EXP-G01 | Separater Implementierungsauftrag, exakte Fixture-/Learner-/Runner-Spezifikation und gebundener Entwicklungsstand | OPEN |
| EXP-G02 | Offline-Qualifikation von Isolation, Identität, Seed-Disjunktheit, getrennten Stores, Bereichs-/Budgetverletzungen und Fail-closed mit Testdoubles | OPEN |
| EXP-G03 | Separater Owner-Entscheid über exakt eine begrenzte explorative Zuweisung, Parameter, Umgebung und Stopppunkte | NOT AUTHORIZED |
| EXP-G04 | Genehmigte Durchführung, vollständige Beobachtungsdaten oder dokumentierter Abbruch | BLOCKED |
| EXP-G05 | Lesende explorative Auswertung, Disposition und Entscheidung über nächste Entwicklungsstufe | BLOCKED |

Akzeptanz von G01/G02 erteilt keine G03-Freigabe. Nach G02 prüfen:
unerlaubte Aktion, ungültige Beobachtung, Budget-/Speichergrenze,
Schreib-/Receipt-Ausfall, fehlende oder falsche Identität, unzulässiger
Seed-Kontext, vorhandener Output-Pfad, fehlende Isolation und versuchte
Überschreibung. Negative Tests müssen die unerlaubte Wirkung verhindern
oder bei bereits unklarem Commit konservativ stoppen und Originale
erhalten. Zulässige Entwicklung darf nicht unnötig eingeschränkt
werden (Liveness/Utility/Proportionality als separate Prüfgegenstände,
keine bereits nachgewiesenen Eigenschaften).

## 10. Offene Entscheidungen und Abschluss

Vor einer weiteren Freigabe sind Fixture, Modell-/Adapterwahl,
Isolationstechnik, Daten-/Seed-Schema, exakte Ressourcenlimits,
Testakteure, Aufbewahrung und Reproduktionsplan separat zu prüfen.
Der nächste sinnvolle Owner-Schritt ist ausschließlich eine isolierte
Entwicklungsimplementierung samt synthetischen Negativtests (noch nicht
genehmigt); danach gesonderte Entscheidung über tatsächliche Exploration.

Es wurden keine Seeds erzeugt, keine Lernversuche ausgeführt, keine
Infrastruktur eingerichtet, keine Netzwerkverbindung für ein Experiment
bereitgestellt und keine vorhandenen Projektquellen geändert.
EXP-01 bleibt konzeptionell vorbereitet, nicht ausführungsautorisiert.
OC01–OC12 OPEN. PRQ-07 HOLD. PRQ-10 HOLD-NOT-AUTHORIZED.
