# BabyAI — HYB-01: Prospective Hybrid Cognitive Architecture

**Version:** 0.1.0 · **Datum:** 25. Dezember 2026  
**Status:** Konzeptioneller Architekturvorschlag zur späteren Owner-Prüfung — keine Implementierung oder Freigabe. HYB-01 ist eine vorgeschlagene Kennung, kein bestehendes Register-Gate.

**Referenz:** HenricTBoehm/BabyAI-Research-Lab, Merge PR #18 vom 24.12.2026, Commit `f8d73886990f3ce3647ce07046fd5f5897f92c71`, Tree `906b7d1364c4eed9a5bce6b21845c286f358d134`.  
**Bedingung:** Umsetzung erst nach erfolgreicher Qualifikation des gegenwärtigen Ansatzes und separater Genehmigung. EXP-G02 HOLD · EXP-G03 NOT AUTHORIZED · PRQ-10 HOLD-NOT-AUTHORIZED. Keine Veränderung der ECA-01-Baseline, des Seed Freeze v2, der EXP-Quellen, der Readiness-Gates oder historischer Evidenz.

## 1. Leitidee und wissenschaftlicher Geltungsumfang

Die BabyAI soll keine vortrainierte Sprachmaschine werden, die anschließend an eine Umwelt angepasst wird. Ziel ist eine Architektur, deren angelegte Lernmechanismen vorhanden sind, deren Kompetenzen aber aus eigenen, verifizierten Interaktionen hervorgehen. Die kontrollierte Umwelt, der Erfahrungsverlauf und die Entwicklung der Lernfähigkeit bleiben unterscheidbar.

Drei Ebenen sind zu trennen: (a) statisch spezifizierte Vertrauensgrenzen, Lernregeln und Bewertungsmethoden; (b) adaptive statistische Parameter; (c) adaptive neuronale Repräsentationen, Gewichte und später gegebenenfalls temporäre Gedächtniszustände. Die statistische Komponente ist also nicht statisch im Sinne unveränderlicher Überzeugungen. Auch die Architektur des NN bleibt zunächst fest. Erst die Erfahrung verändert seinen Zustand.

**Leithypothese:** Die Kombination aus exakter statistischer Referenz und erfahrungsbasiertem neuronalen Weltmodell kann bei partieller Beobachtbarkeit und zunehmend strukturierten Eingaben mehr Generalisierung ermöglichen, ohne die Nachweisbarkeit von Erfahrung oder die externe Verantwortung preiszugeben. Das ist eine prüfbare Hypothese, kein empirisch gesicherter Vorteil.

## 2. Quellengebundene Ausgangslage

Die angegebenen Git-Objekte und ausgewählte Quelldateien wurden lesend am exakt gepinnten Commit abgerufen; es erfolgte keine Ausführung, kein Test, kein neuer Zielsystemaudit. Der Merge akzeptiert die technische Quellenkonsolidierung bis F05-R01; die historische Reproduzierbarkeit bleibt PARTIAL (_ctypes fehlt für die ursprüngliche F01-Suite). R02 war ausgeschlossen. Die dort dokumentierten 468 EXP-Tests und zweimal 129 ECA-01-Tests belegen den akzeptierten technischen Entwicklungsumfang, nicht autonomes Lernen.

### 2.1 Statistischer Learner EXP-G01-F03

`research/reference_models/exp01_g01_f03/learner.py` (Blob `f43fc4840983906ccf9e70ba73fa1da337aa31b3`) enthält 3 Beobachtungssymbole plain, marked, textured und 3 Aktionen observe, explore, switch. Neun Zellen c=(o,a) speichern jeweils drei positive Dirichlet-Zählwerte N(c,k), initial (1,1,1), und höchstens vier exakte rationale Verluste. Damit sind es 27 Zählwerte und höchstens 36 Verlustwerte, keine trainierbaren neuronalen Schichten.

Für v(c)=sum_k N(c,k)-3 gilt:

- Prädiktion: p_S(k|c)=N(c,k)/(v(c)+3).
- Verlust vor dem Update: L_t=sum_k (p_S(k|c)-1[k=o_next])², im Intervall [0,2].
- Update: genau den Zählwert der beobachteten Folgebeobachtung um eins erhöhen.
- Bei vier lokalen Verlusten: LP(c)=(L_1+L_2-L_3-L_4)/2, sonst 0.
- Aktionsscore: max(0,LP(c))+1/(v(c)+1); deterministisches Maximum mit fester Tie-Reihenfolge.

Der symmetrische Dirichlet(1,1,1)-Prior ist explizit: uniforme Anfangsvorhersage, keine erlernte Umweltinformation. Anfangsberuhende Präferenzen durch Tie-Regel und Novelty sind ebenfalls angelegte Struktur. Dies ist ein Modell für beobachtete Übergänge unter der tatsächlichen Stichprobe, keine Rekonstruktion des verborgenen Weltzustands; eine stationäre kategoriale Interpretation ist nur unter entsprechenden Modellannahmen gerechtfertigt.

Grenzen des konkreten Referenzmodells: MAX_STEPS=64, MAX_FRAME=2048, reine kanonische Byteschnittstelle, Hash des unveränderlichen Zustandsobjekts einschließlich Manifest, Journal-Head und Schrittzahl. Es gibt keine freie Start-API. Ein formal korrekter Commit-Frame beweist noch keine Persistenz; der Controller prüft Journal und Receipt außerhalb des Learners.

### 2.2 W0 und Aussagegrenzen von F05-R01

Die W0-Fixture ist ein deterministischer Graph mit sechs privaten Positionen, aber nur drei öffentlichen Symbolen. Mehrere Positionen haben dieselbe Beobachtung. Die aktuelle Zelle c=(o,a) kann solche Positionen nicht unterscheiden. Unterschiedliche Nachfolgebeobachtungen können deshalb aus verborgener Zustandsstruktur statt aus Zufall entstehen. Eine aus zulässiger Beobachtungs- und Aktionshistorie gelernte Repräsentation bietet hier einen motivierten Erweiterungspunkt. Ob eine konkrete Historie die Zustände hinreichend identifiziert, ist nicht allgemein garantiert.

F05-R01 prüft acht vorab festgelegte, policy-konsistente synthetische Tripel. Laut Zielsystembericht wurden acht Commits, acht Checkpoints, 17 isolierte Austausche und 34 beobachtete Prozessidentitäten mit Exit dokumentiert. Es gab keinen W0-Kernel-Dispatch in R01. In den acht Tripeln werden maximal zwei Exemplare eines Kontexts besucht; der LP-Indikator bleibt daher für alle neun Kontexte null. Diese Sitzung prüft also Integrität/Rekonstruktion, nicht den empirischen Nutzen intrinsischer Motivation. Das ist kein Fehler der technischen Qualifikation.

Weiterer wichtiger Unterschied: Der R01-Worker rekonstruiert den festen, ihm bekannten Testvektor über protocol.py. Das ist in der eng deklarierten synthetischen Testqualifikation zulässig; in einer zukünftigen echten Lernumgebung dürfen weder zukünftige Testvektoren, Fixture/Transitionstabellen noch Bewertungswahrheit in den Learner gelangen.

ECA-01 ist eine eigene Studie. Deren Learner arbeitet mit Laplace-Glättung, -log-Wahrscheinlichkeit, anderen Fenster-/Explorationsregeln und den vier registrierten Policies. Der Brier-basierte EXP-Learner ist nicht mit der eingefrorenen ECA-01-Studie gleichzusetzen; eine Hybridstudie benötigt eigenes Design und eigene Seeds.

## 3. Zielarchitektur: statischer Regelkern, adaptiver statistischer Anker, plastische neuronale Module

```text
             EXTERNE VERANTWORTUNG / SESSION SUPERVISOR
   Identität · Autorisierung · Ressourcen · Isolation · STOP/HOLD
                         │                 │
                         ▼                 ▼
 Umwelt → validierter Sensor-Frame → kognitiver Learner (isoliert)
   ▲                              ┌─────────────────────────────┐
   │                              │ S: statistisches Modell    │
   │                              │ N: neuronales Weltmodell   │
   │                              │ M: begrenzte Historie      │
   │                              │ P: Vorschlag / Neugier      │
   │                              └──────────────┬──────────────┘
   └── Controller / Action Guard ◀───────────────┘
                    │
                    ▼
      Ergebnis / Intent / Journal-Commit / Receipt
                    │
              verifizierte Erfahrung
                    ▼
       S-Update + N-Update + gebundener Checkpoint
                    │
       externer Replay / unabhängige Lernbewertung
```

Der Controller ist Besitzer der Umwelt und der gültigen Aktionsschnittstelle. Er behandelt das NN genauso wie jeden anderen Learner als nicht zur Autorisierung befugten Vorschlagsgeber. Die technische Aufsicht liegt außerhalb des Lernprozesses. Komponentengrenzen sind Vertrauensgrenzen, keine Aussagen über neuronale Bewusstseinszustände. Das Diagramm ist eine logische Architektur; konkrete Prozesse, IPC und Speicherorte bedürfen späterer Qualifikation.

| Komponente | Langfristige Disposition | Begründung |
|---|---|---|
| Sensor-/Motor-Vertrag und Handlungsalphabet | Statisch/versioniert pro Profil | Definiert, was die KI überhaupt sieht und tun darf; neue Sensorik/Aktionen separat freigeben. |
| Supervisor, Ressourcen- und Veröffentlichungsgrenzen, Isolation | Statisch, extern durchgesetzt | Keine Kopplung der Berechtigung an die Selbsteinschätzung des Learners. Keine automatische Rechteerweiterung. |
| Journal, Intent, Receipt, Commit-Gate, Head, Identität | Statisches Protokoll; Erfahrungen wachsen append-only | Nachweis der Herkunft, Reihenfolge und Kontinuität; kein NN überschreibt Geschichte. |
| Bewertungsmethodik / prequential Brier-Loss | Statisch je Studienversion, extern nachvollziehbar | Messe Vorhersage vor Kenntnis des Outcomes. Nicht nur Trainingsfehler bewerten. |
| Dirichlet-Weltmodell | Feste Statistik/Lernregel; Zählwerte adaptiv | Transparentes Cold-start-Verhalten, Kontrollmodell, kalibrierbare Referenz. |
| Neuronales Weltmodell | Feste Topologie/Trainingsregel zunächst, Gewichte adaptiv | Geteilte Repräsentation, Verallgemeinerung über ähnliche Kontexte, Sequenzen und Sensoren. |
| Neuronales Wahrnehmungsmodul | Später, optional | Für strukturierte Rohsensorik; auf der historischen Symbolwelt kein notwendiger Mehrwert. |
| Historie, Arbeits- und episodisches Gedächtnis | Begrenzter Zustand adaptiv; Format/Retention extern | Kontext über mehrere Schritte, ohne Zugriff auf beliebige Dateien oder private Simulatorzustände. |
| Neugier / Aufmerksamkeitsverteilung | Feste Score- und Bewertungsregeln, adaptive Schätzungen | Lernfortschritt und Exploration aus Erfahrungen; Unsicherheit nicht als Freibrief. |
| Vorschlag und Modellmischung | Zunächst unveränderliche Auswahlregel, später begrenzt adaptive Gewichtung | Ein N-Vorschlag kann vom Controller akzeptiert oder verworfen werden; keine autonome Änderung der Bewertungs-/Freigaberegeln. |
| Modellwachstum und Modulmigration | Extern versionierte Entwicklungsübergänge | Erst nach Nachweis von Lernnutzen, Reproduzierbarkeit und Ressourcenverträglichkeit. |
| Wissenschaftlicher Evaluator | Unabhängig, nicht lernend während Prüfung | Keine Selbstevaluation als Freigabe; getrennte Trainings-/Bewertungsverteilungen. |

## 4. Erste neuronale Ergänzung: probabilistisches Weltmodell im Schattenbetrieb

Für einen zukünftigen, separat genehmigten Entwicklungskandidaten ist ein kleiner prädiktiver Learner vorzuziehen, kein LLM und zunächst keine erlernte Aktionspolicy. Eingabe: erlaubte Beobachtung o_t, Kandidatenaktion a_t, optional ein begrenztes Fenster H_t aus historisch erlaubten und verifizierten Beobachtungen und Aktionen. Ausgabe: drei Wahrscheinlichkeiten für o_(t+1) auf demselben Alphabetsraum wie S. Kein Zugang zu privatem Zustand, Simulatorcode, zukünftigen Outcomes, Seeds/Fixtures mit Bewertungswahrheit oder Dateisystem des Controllers.

Illustrative Architektur, keine Festlegung: zwei One-hot-Vektoren mit je 3 Komponenten, versteckte Schicht mit 16 Einheiten, drei Softmax-Outputs. Voll verbunden inkl. Bias: (6×16+16)+(16×3+3)=163 Parameter. Ohne vortrainierte Gewichte; Initialisierungsalgorithmus, Seed, Architektur, Ausgabeprior und Optimierer werden dokumentiert. Beispielsweise gleichverteilte Ausgaben am Anfang bei nichttrivialer interner Initialisierung; keine symmetrische Nullinitialisierung sämtlicher Gewichte als Voraussetzung. Die Kategorien sind nominal: ihr One-hot-Code enthält keine semantische Ähnlichkeitsannahme. Ein MLP ohne Historie kann die Mehrdeutigkeit in W0 nicht grundsätzlich auflösen. Sein Nutzen dort ist offen; es besitzt sogar mehr freie Parameter als die tabellarische Referenz.

Ein zweiter, davon abgrenzbarer Kandidat erhält ein fixes Fenster vorangegangener Beobachtungs-/Aktionspaare (padding und Maskierung als explizite Semantik). Bei L historischen Paaren zusätzlich zum aktuellen Paar hätte ein einfaches MLP mit derselben Breite 163+96L Parameter ohne zusätzliche Masken. Eine kompakte rekurrente Architektur kann später dieselbe Frage mit einem begrenzten internen Zustand untersuchen. Initialisierung, Episodengrenzen und Zustandsrekonstruktion sind dann Teil des Nachweises. Keine implizite Erinnerung über Sitzungswechsel.

S und N geben parallel Vorhersagen für dieselbe tatsächlich gewählte Aktion ab. Der realisierte Ausgang wird unmittelbar vor jeder Aktualisierung gegen beide Prognosen geprüft. Das NN lernt ausschließlich aus verifizierten Daten des eigenen Lebenslaufs, zunächst ein spezifizierter, begrenzter Update-Schritt pro neuem Erfahrungseintrag. Später zulässiger Replay-Puffer: verifizierte alte eigene Erfahrungen; Lernwiederholungen sind ausdrücklich als Rechenarbeit, nicht als neue Umweltbegegnung zu zählen. Keine vortrainierten Daten oder unmarkierten simulierten Erlebnisse. Ein trainierbarer Perzeptionsencoder kann aus solchen Erfahrungen gelernt werden, muss jedoch eigene Beobachtungssemantik und Versionsbindungen besitzen.

## 5. Kooperation der beiden Modelle

### 5.1 Vertrauensaufbau

Zunächst bestimmt S weiterhin die Vorschläge; N darf vorhersagen und lernen, aber keine Handlung auswählen. Die Lerndifferenz ist damit isolierbar. Ein späterer Kandidat könnte für dieselbe Zielvariable eine konvexe Mischung verwenden:

p_H(k|c,H)=(1-lambda)p_S(k|c)+lambda p_N(k|c,H), 0<=lambda<=1.

In der Schattenphase gilt lambda=0 für die handlungsrelevante Architektur. Ein vorab festgelegtes kleines lambda in einer separaten Integrationsphase wird erst nach positiver unabhängiger Evaluation geprüft. Langfristig könnte eine kontext- und evidenzabhängige Gewichtung sinnvoll sein, z. B. anhand vergangener, vor dem Update protokollierter Prognosegüte, Stichprobenabdeckung und Kalibration, begrenzt durch eine externe Regel. Bei ungenügender Evidenz erhält S Vorrang. Abweichung ist Unsicherheitssignal und möglicher Forschungsanlass, kein automatisches Sicherheitsrisiko oder Wahrheitsbeweis. Ein einfaches Mischmodell garantiert nicht bessere Lernfähigkeit.

Ein Übergang zu S-only bei sauber spezifiziertem epistemischem Mangel kann ein später genehmigter Policy-Fall sein. Bei technischer Ausnahme, inkonsistentem Head, nicht verifiziertem Commit, Ressourcenverletzung oder unbekanntem Zustand bleibt HOLD; keine stillschweigende Weiterfahrt unter S.

### 5.2 Intrinsische Motivation

Den zentralen Begriff Lernfortschritt beibehalten, nicht „hohe Überraschung“ mit Lernerfolg verwechseln. Je Modell und auf derselben tatsächlich beobachteten Zielvariable den Brier-Verlauf erfassen; bei S pro diskretem Kontext, bei N zunächst dieselben Kategorien, später prospectiv fest definierte Merkmalsgruppen. Die Bildung neuronaler Kontexte darf nicht durch beliebige Umdefinition der Bewertung künstlichen Fortschritt erzeugen. Separate Protokollierung von positiver und negativer Progression, Neuheit, Besuchszahl, Kalibration und Modell-Disagreement. Zufällige/irreduzibel unvorhersagbare Outcomes sollten nicht durch bloßen Prediction Error dauernd bevorzugt werden. Der tatsächliche Effekt ist empirisch zu prüfen.

Für den ersten Hybridkandidaten bleibt die statistische LP-Regel handlungsbestimmend. In einer späteren Stufe kann ein extern festgelegter, begrenzter Score eine Kombination aus positivem Lernfortschritt von S und N und Exploration für wenig besuchte Kontexte enthalten. Gewichte, Fenster, Stichprobenminimum und Tie-Regel sind vor Studienbeginn zu binden; keine automatische Anpassung des Lernziels an die Bewertung. Der Action Guard filtert danach ausschließlich bereits autorisierte Aktionen. Keine Selbstfreigabe nach Score.

### 5.3 Nichttriviale Integrationsgrenze im historischen Code

Der historische handle()-Pfad prüft action==propose(s,before)["action"]. Daher kann er nicht unverändert als statistischer Schattenlearner einer anders wählenden hybriden Policy eingesetzt werden. Auch der R01-Oracle erwartet die genaue bisherige Aktion und den exakten Modellhash. Eine anders gewählte, gültige Aktion ist dort notwendigerweise eine Abweichung.

Ein späterer **separater Kandidat** muss Prognose/Aktualisierung aus tatsächlich verifizierten Aktionen von der Auswahlregel trennen. Die Originalreferenz bleibt bytegleich und weiterhin eigenständig geprüft. Der statistische Schattenzustand im Hybridlauf wäre nicht mit dem historischen autonomen S-Lauf zu verwechseln: dessen Aktionsverteilung und damit Erfahrungsfolge können sich unterscheiden. Der getrennte Referenzarm nutzt weiterhin die Originalpolicy.

## 6. Erfahrung, Modellzustand, Reproduzierbarkeit

Erfahrung ist das autoritative Primärartefakt; NN-Gewichte, Zählwerte und rekurrenter Zustand sind ableitbare Modellzustände. Das Journal ist nicht das Weltmodell. Ein prospektiver Schritt besteht logisch aus:

1. Vorhersage beider Modelle aus dem gültigen Modell- und Erfahrungsprefix; externalisierte Bindung an Head, Ordinal, Eingabe, Modellversion. Keine aktualisierten Gewichte aufgrund desselben noch unbekannten Outcomes.
2. Aktionsvorschlag, externe Autorisierungs- und Ressourcenprüfung, Intent; Controller führt nur zulässige Umweltaktion aus.
3. Ergebnis, persistent verifizierter Commit und Receipt; bei Unsicherheit kein Modellupdate.
4. Prequential-Verluste werden aus den vorher festgehaltenen Prognosen berechnet. Dann werden beide Modellzustände anhand der nachgewiesenen Erfahrung aktualisiert.
5. Zusammengehöriges neues S/N/Optimierer-/Historien-Checkpoint-Manifest wird gebunden veröffentlicht, erst danach nächster Schritt. Wenn ein Update oder die Veröffentlichung fehlschlägt, keine Veröffentlichung eines Teilzustands; bewahre existierenden Erfahrungscommit, markiere Modellzustand als unveröffentlicht/unklar, HOLD; kein automatischer Retry oder Resume.
6. Rekonstruktion, Integritätsprüfung und Weiterführung bleiben getrennte Entscheidungen. Ein legitimer neuer Entwicklungspfad benötigt externe Autorität und seine eigene gebundene Version.

Neue Checkpoints müssten exakt Identität, Journal-Head, Modell-/Architekturversion, numerisches Format (Shape, Dtype, Byteordnung), Gewichte, Optimiererzustand, begrenzten internen Gedächtniszustand und alle RNG-/Replay-Zustände binden. Unveränderliche Checkpoints, Digest/Receipt, definierte atomare Veröffentlichung eines gemeinsamen Zustands; Hash ist Integritätsnachweis für Bytes, nicht Beleg für richtige Vorhersage oder nichtflüchtige Speicherung bei unqualifiziertem Medium. Tensorserialisierung ohne unkontrollierte ausführbare Deserialisierung. Quelldigests, Interpreter, Bibliotheken, numerischer Backend, Threading und Plattform werden inventarisiert. Herkunfts- und Rückrollanforderungen bleiben bestehen.

Reproduzierbarkeit auf drei Ebenen:

- R1: byteidentische erhaltene Belegartefakte relativ zu ihren gebundenen Hashes und logisch-exakte, kanonische Rekonstruktion des Ereignisstroms derselben Session; keine unautorisierte Mutation, exakte Ordnung. Keine Behauptung, dass ein neu erzeugtes SQLite-Datenbankimage bitidentisch sein muss. Identitäten verschiedener Sessions unterscheiden sich absichtlich.
- R2: bitidentischer numerischer Replay innerhalb einer vorab qualifizierten, deterministischen Laufzeit, soweit tatsächlich nachgewiesen. CPU, geordnete Operationen, festes Update/Seed/Threading als Ausgangspunkt; Seed allein garantiert keine Gleichheit.
- R3: numerisch/statistisch äquivalente Ergebnisse über Plattformen innerhalb prospektiv festgelegter Toleranzen und Akzeptanzregeln. Insbesondere Aktionsentscheidungen nahe Score-Gleichstand benötigen stabile Tie-Regeln; Toleranz ist kein Ersatz für Integrität. Wenn auf einer Plattform R2 nicht gefordert bzw. demonstrierbar ist, R3 als eigenes, transparentes Kriterium qualifizieren, nicht als exakten Replay bezeichnen.

Für neuronale Komponenten kann der unabhängige rational-exakte Oracle von F05-R01 nicht jede korrekte Antwort vorab identisch festlegen. Künftig getrennt: exakte Protokoll- und Invariantenprüfung, kleine arithmetisch nachvollziehbare Referenz-/Gradientenfälle, numerische Reproduktionsprüfung, externer empirischer Lernnachweis. Wiederholung desselben fehlerhaften Codes allein ist keine unabhängige Validierung.

## 7. Skalierbarkeit und Aufwand

Seien O beobachtbare Kategorien, A Aktionen, K Ausgänge, w Verlustfensterlänge, P trainierbare NN-Parameter, T Erfahrungen. Heute O=3, A=3, K=3, w=4. Der tabellarische Learner benötigt Θ(O·A·(K+w)) Einträge bei voll gefüllten Fenstern (dichte Darstellung; alternativ nur besuchte Kontexte). Bei K=O sind die Zählwerte quadratisch in O. Für eine Aktion benötigt die Prognose O(K), die Score-Auswertung O(w); eine Auswahl über A Aktionen O(A·(K+w)). Update O(K+w), unter Einheitskostenarithmetik. Die exakten Fraction-Zahlen haben mit zunehmender Historienlänge wachsende Bitkosten; die konkrete Baseline ist fest begrenzt. Modellfingerprint und vollständiger Zustandsscan können alle Zellen betreffen. Journalgröße wächst mit T und ist von der Modellgröße getrennt.

Bei einem kleinen dichten NN mit festem Ein-/Ausgang sind Forward-/Backward-Aufwand proportional zur Zahl der gewichteten Verbindungen (ggf. mit zusätzlichen Aktivierungs-, Historien- und Batchkosten), Speicher O(P) für Gewichte und zusätzlich Gradienten, Optimierer, Aktivierungen und Datenpuffer. Für alle A Kandidaten ggf. A Forward-Aufrufe bzw. gebündelte Berechnung. Parameter-Sharing kann ähnliche Kontexte verbinden, aber keine beobachteten Übergänge garantieren. Ein FP32-Modell mit 10.000 Parametern hat 40.000 Byte reine Gewichte; Gradienten und zwei Adam-Momentpuffer erhöhen das auf etwa 160.000 Byte für diese vier Arrays, noch ohne Laufzeit, weitere Zustände und Speicherverwaltung. Das ist eine Größenordnung, kein Host-RAM-Nachweis.

R01 verwendet einen neuen isolierten Worker, der für jeden Proposal- oder Verify-Aufruf den gesamten bisherigen Prefix rekonstruiert. Für n Schritte summieren sich n Proposal-Prefixe 0..n-1 und n Verify-Prefixe 1..n plus final n auf n²+n Rekonstruktionen einzelner Modellupdates (=72 bei n=8; 17 Prozessaufrufe). Auch der Controller rekonstruiert Referenzen und auditiert wiederholt; n²+n ist deshalb nicht die gesamte Laufzeit, sondern nur die angegebene Worker-Arbeit (unter Generalisierung des fest auf 8 beschränkten Verfahrens). Ein NN würde vollständigen Replay bei jedem Schritt wesentlich teurer machen.

Ein später qualifizierbares inkrementelles Modell mit verifiziertem Vorgängercheckpoint und Delta kann reguläre Arbeit je Schritt näher an lineare Gesamtkosten in T bringen, bei festem Modell und begrenzten Audit-/Speicherkosten. Periodische unabhängige vollständige oder prospektiv festgelegte segmentierte Audits und Recovery sind extra zu bilanzieren. Häufige vollständige Replays, O(T)-Scans und Checkpoint-Wachstum können den Vorteil wieder aufheben. Das bestehende Sicherheitsniveau darf dabei nicht durch ungeprüftes Caching ersetzt werden.

| Kriterium | Statistisch (heute) | Neuronal allein (hypothetischer Vergleich) | Hybrid (empfohlen, perspektivisch) |
|---|---|---|---|
| Kleine diskrete W0-Welt | Sehr passend, wenig Daten/Parameter, transparent | Overhead, Mehrwert nicht gesichert | Zusätzlicher Forschungsnutzen erst bei besserer Historien-/Transferleistung |
| Viele Kontexte / Rohsensoren | Dichte Tabellen wachsen, Sparse mindert Speicher nicht fehlenden Transfer | Geteilte Merkmale, hohe Modell-/Datenanforderung | S als aggregierte/grob diskrete Referenz; NN lernt feinere Struktur |
| Partiell beobachtbare Welt | Aktueller Ein-Schritt-Kontext unzureichend; auch nichtneuronale Historienmodelle möglich | Historienencoder/rekurrenter Zustand als Hypothese | Systematischer Kontrast S, S+Historie, S+NN(+Historie) |
| Sample-Effizienz | Direkte Zählupdate-Regel; keine Generalisierung zwischen Zellen | Kann über Kontexte übertragen oder mit wenig Daten überfitten | Beide Nutzen messbar, keine Garantie |
| Stabilität beim lebenslangen Lernen | Akkumulierte Counts können auf Änderung der Welt langsam reagieren | Vergessen, Drift, fehlerhafte Konfidenz möglich | Statistik als Referenz, begrenztes Replay, unabhängige Drift-/Retentionmessung |
| Reproduzierbarkeit | Exakt-rationale Rechnung, fester Tie-Break, vorhandener Replay | Float-/Backend-/RNG-Abhängigkeiten; zusätzlich Optimiererzustand | Exakter Evidenzpfad weiterhin; numerischer NN-Nachweis separat |
| Entwicklungs-/Qualifikationsaufwand | Niedrigste Lernermodell-Komplexität; Zielbetrieb weiterhin offen | Hoch: numerische Laufzeit, Training, Checkpoints, Fehlerfälle | Kurzfristig höchster Gesamtaufwand wegen zweier Modelle, langfristig erhaltene Trennung und Vergleichbarkeit |
| Wirtschaftlichkeit | CPU, wenige Parameter; heutiger Engpass vor allem Betriebsqualifikation | Kleine CPU-NN zunächst plausibel, Ressourcenprofil neu zu messen | Skaliert nach Messung; keine GPU-Pflicht oder Infrastrukturentscheidung |

Für das Dell-Notebook ist ein kleines CPU-NN mathematisch plausibel. Das bestehende 128-MiB-AS-Limit einer historischen Learner-Probe ist jedoch kein freigegebener NN-Rahmen. Eine neue Bibliothek kann erheblichen Runtime-, Thread-, Dateisystem- und Speicherbedarf verursachen. Staging, Imports, numerische Bibliotheken, temporäre Artefakte, Checkpoints, gesamte Prozessgruppe und Cleanup wären neu zu qualifizieren. Keine Parameterzahl ersetzt eine Messung harter Grenzen. Kein Hardware-/Frameworkauswahlzwang im Konzept.

## 8. Entwicklungsetappen und wissenschaftliche Entscheidungsregeln

Die Bezeichnungen H0–H5 sind vorgeschlagene Forschungsstufen, keine Freigabecodes. Erst nach H0 und einer eigenen Entscheidung mit weiteren Schritten beginnen.

| Stufe | Forschungsgegenstand | Eintritt/Weiterentwicklung |
|---|---|---|
| H0 | Gegenwärtiger S-Learner, geschützte Erfahrungsumwelt | Aktuelle technische, operative und wissenschaftliche Qualifikation abschließen; Exploration separat genehmigen. Lernfähigkeit nicht aus synthetischen Tests ableiten. |
| H1 | Kleine N-Ergänzung in getrenntem Schattenmodell | Eigene Versions-/Seed-Namespace; neue Laufzeit/Modelljournal-Integration, Reproduzierbarkeit und Fehler-Cleanup qualifizieren; keine Aktionswirkung. |
| H2 | Historie und Generalisierung | Vergleich ohne/mit Historie, einschließlich nichtneuronaler Historienbaseline; held-out Kontexte, zulässige verifizierte Erfahrungen, Transfer und Retention. |
| H3 | Begrenzte hybride Aktionsauswahl | Nur bei positivem unabhängigen Nachweis und neuer Freigabe. Feste Mischgewichte und verantwortbare Auswahlregeln; kein Rechtserwerb aus Prognosequalität. |
| H4 | Reichere Wahrnehmung, modulare NN, begrenzte Weltmodellprognosen | Sensor-/Aktionserweiterung separat; latente Features versionieren; Vorhersagen und hypothetische Rollouts niemals als beobachtete Tatsachen buchen. |
| H5 | Strukturelle Entwicklung, hierarchische Kompetenzen, längere Lebensläufe | Extern versionierte Modellmigration und nachgewiesene Kompetenz, Retention, Ressourcenbudget und neue Autorisierung; keine autonome Rechte- oder Codeänderung. |

Aufwand: H1 relativ klein für Rechenmodell, mittel bis hoch für qualifizierte Integration; H2 mittel bis hoch aufgrund Vergleichsdesign und Gedächtniszustand; H3 hoch wegen Entscheidungslogik, Interaktionsvergleich und Evidenz; H4/H5 offen und forschungsintensiv. Keine belastbare Termin- oder Skalierungsvorhersage ohne H0 und Messungen. Priorität bleibt H0, keine parallele Erweiterung der produktiven Baseline.

### Prospektives Vergleichsdesign (keine Studie genehmigt)

Zwei Ebenen trennen:
- Gleiche, verifizierte chronologische Datenfolge: S, S+nichtneuronale Historie, N ohne/mit Historie, Hybrid in Schattenmodus. Prequential vor Outcome; nur eigene, verifizierte Interaktionen als Trainingsmaterial des jeweiligen Lernverlaufs. Ein Vergleich auf identischem aufgezeichneten Strom ist ein offline Prognose-/Replay-Vergleich, nicht der Nachweis unabhängiger eigener Exploration jedes Arms. Bei kollektiver Datennutzung wäre diese Änderung der Lernbiografie gesondert offenzulegen.
- Spätere interaktive getrennte Arme: S-Original, S+N ohne Aktionswirkung (Kontrolle), lernende N-only-Policy als ablativer Test unter identischer externer Kontrolle, Hybrid mit vorausbestimmter Gewichtung; gleiche zulässige Welt-/Startverteilungen, vergleichbare Beobachtungs- und Handlungsrechte, identisches Erfahrungsbudget und zusätzlich separat gleiches Rechenbudget oder transparent berichtete Budgetunterschiede. Eine identische Trajektorie ist bei verschiedenen Policies nicht zu erwarten. Alle Versuche und Abbrüche zählen; keine selektive Auswahl.

Messgrößen: mittlerer prequential Brier über gemeinsame Zielvariable, zeitlicher Lernverlauf (AUC, Zeit bis vorab definierte Kompetenzschwelle), Kalibration bei hinreichender Stichprobe, Transfer auf unabhängig bewertete neue Kontexte und Aufgaben, Retention auf älteren Kontexten nach neuem Lernen, Exploration/Coverage und Zahl verifizierter Erfahrungen bis Schwelle, getrennte Abbruchrate und Sicherheits-/Integritätsverletzungen, CPU-Zeit, maximale RAM/AS- und Prozessnutzung, persistente Evidenzbytes, Wiederherstellbarkeit und Replay-Kosten. Kein Training auf Bewertungswahrheit. Für Cold-start, Transfer (Zero-/Few-shot getrennt), Drift und Generalisierung vorab Verteilungen und Hold-outs spezifizieren. Ein Modelltausch oder Migrationsschritt ist nicht mit einer unveränderten Lebensgeschichte gleichzusetzen.

Erfolgskriterien vor Datenzugriff präregistrieren: praktisch relevante Verbesserungsmarge und Unsicherheitsintervall auf unabhängiger Evaluation; Nichtunterlegenheit bei Retention und Kalibration; Ressourcen innerhalb neu qualifizierter Budgets; exakte Herkunft und verbindliches Protokoll ohne unaufgeklärte Abweichungen. Ein ausbleibender Lernvorteil ist ein legitimes Ergebnis und spricht gegen Einführung des NN in dieser Aufgabe. Kein Multiplikitäts-/Seed-/Metrik-Tuning nach Sichtung von Pilotdaten; eigener Namensraum, keine Nutzung von ECA-01 Pilot-Seeds. Kein RR- oder PRQ-Gate wird durch diesen Entwurf geschlossen.

## 9. Konsequenz für die Forschungsstrategie

Das langfristige hybride System verbindet (i) nachvollziehbare statistische Erwartungen, (ii) neuronale Plastizität und verallgemeinernde Repräsentation, (iii) überprüfbare episodische Erfahrung, (iv) extern begrenzte Verantwortung. Strategisch wichtiger als ein großes NN ist die Fähigkeit, einen kleinen Lernfortschritt kausal und chronologisch an tatsächlich erlebte Interaktion zu binden. Die Verbindung zur HSRT/PADC-Forschung ist ein konzeptioneller Bezug: Fähigkeit, Evidenz, legitime Handlung und Verantwortungsübergang sind unterschiedliche Kategorien; eine formale HSRT-/PADC-Konformität ist damit nicht bewiesen.

**Empfehlung:** Den statistischen Ansatz nicht austauschen. Nach H0 das bestehende Referenzmodell als unveränderte Kontrolllinie und als Ausgangspunkt für eine separat spezifizierte statistische Hybridkomponente behalten. Als erste neuronale Ergänzung ein sehr kleines, nicht vortrainiertes probabilistisches Weltmodell in der abgeschirmten Schattenrolle untersuchen. Neuronale Handlungswahl, Perzeption, Modellwachstum und erweiterte Verantwortung erst nach jeweils getrennten positiven Nachweisen.

**Status:** Dokumentarisch-konzeptionelle Prüfung der Schnittstellen am gepinnten Quellstand; keine Implementierung, keine Baselineänderung, keine Infrastrukturentscheidung, keine Netzbereitstellung, keine Lern-/Pilotausführung, keine Freigabe. Keine Tests ausgeführt; die Skalierungsargumente sind analytische Abschätzungen und die Architekturentscheidungen Vorschläge.

## Quellen am verbindlichen Commit (read-only)

- [Git commit f8d7388, PR #18](https://github.com/HenricTBoehm/BabyAI-Research-Lab/commit/f8d73886990f3ce3647ce07046fd5f5897f92c71)
- [SBC-01 Technical Source Baseline Acceptance Addendum](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/ECA-01-EXP-01-SBC-01-Technical-Source-Baseline-Acceptance-Addendum-v0.1.0.md)
- [F03 Learner](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g01_f03/learner.py)
- [F03 Controller](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g01_f03/controller.py)
- [W0 Fixture](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g01/fixture.py)
- [G01 Guard](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g01/guard.py)
- [F02 Journal](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g01_f02/journal.py)
- [F04 Checkpoint](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g02_f04/checkpoint.py)
- [F05-R01 Protocol, unabhängige Referenz und Skript](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g02_f05_r01/protocol.py)
- [F05-R01 Worker](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g02_f05_r01/worker.py)
- [F05-R01 Controller](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/reference_models/exp01_g02_f05_r01/controller.py)
- [R01 Target and R02 Handover](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/research/ECA-01-EXP-G02-F05-R01-Target-and-R02-Development-Handover-v0.1.0.md)
- [ECA-01 Learner (separater Studienstrang)](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/src/babyai/eca01/learner.py)
- [pyproject](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/pyproject.toml)
- [Research boundaries](https://github.com/HenricTBoehm/BabyAI-Research-Lab/blob/f8d73886990f3ce3647ce07046fd5f5897f92c71/AGENTS.md)

Keine externe Literaturrecherche; das Dokument ist eine quellbezogene Architekturableitung, keine Originalitäts- oder biologische Validitätsprüfung.
