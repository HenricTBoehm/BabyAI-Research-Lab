# EXP-01-SBC-05 · B2 Acceptance and Resource Enforcement Development Checkpoint

**v0.1.0 · 25.12.2026 · Lokaler Veröffentlichungskandidat zur separaten Owner-Prüfung**

Die [lesende Delta-Gegenprüfung](ECA-01-EXP-01-MDP01-B2-F01-R01-Read-Only-Delta-Counterreview-v0.1.0.md) bestätigt den engeren synthetischen Vertrag von B2-F01-R01. Die [Ressourcendomäne](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md) verweigert im Modell die neunte Task-Geburt. Ob der tatsächliche Pfad einschließlich aller Helfer in acht Slots passt, bleibt offen. Der Abschlusslauf bleibt **BLOCKED / STOP / HOLD**.

[Readiness-Matrix](ECA-01-EXP-01-SBC-05-Development-and-Readiness-Matrix-v0.1.0.md) · [Exakte Positivliste](ECA-01-EXP-01-SBC-05-Positive-File-List-v0.1.0.txt) · [SHA-256-Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256)

## 1. Bezugsstand und Umfang

SBC-05 beginnt unmittelbar nach [SBC-04](ECA-01-EXP-01-SBC-04-MDP01-Final-Preconditions-Development-Checkpoint-v0.1.0.md). Ausgangscommit `f2f27ccdfee700eca3fef454cd82c4f4765bd0da`, Tree `339784173905eb3ef84d81aaae21b61ca1057a87`. Die lokale Remote-Tracking-Referenz bezeichnet denselben Commit. Der veröffentlichte Checkpoint wird als qualifizierte Basis übernommen. Es gab keinen Netzwerkabgleich.

Alle neuen Originale lagen im unveränderten Entwicklungsarbeitsbaum auf SBC-03. Die dort noch vorhandenen beiden Berichte und neun Paketdateien von F05-R02/R03 wurden vom Zuwachs getrennt. Ihre redigierten Fassungen gehören bereits zu SBC-04. Die 53 weiteren Dateien gliedern sich so:

| Eingangsgruppe | Anzahl | Veröffentlichung |
|---|---:|---|
| R04-Erstbefund und Nachtrag, R04-R01 bis R07, R08-A und R08-B01 | 11 | Zeitlich getrennte Befunde und Entscheidungen mit Verweisen auf die einschlägigen Lesepakete |
| Scope-Review, B2-Entscheidung, B2-F01 und R01 | 4 | Entscheidungskette einschließlich Fehlerständen und separaten Genehmigungen |
| Technische Originale, Vertragsfälle und Fixtures | 19 | 17 Python- und zwei Shell-Lesefassungen einschließlich der separat gebundenen Offline-Quelle |
| Sieben Paketübersichten, sieben Manifeste und fünf Listen | 19 | Neue Beschreibungen und überprüfbare Verzeichnisse für die tatsächlich publizierten Fassungen |

Damit ergeben sich **58 Additionen**. Die zusätzlichen fünf Dateien sind der redaktionelle Delta-Bericht, dieser Checkpoint, die Matrix, die Positivliste und das Inventar. Übernommene Fehler und negative Vorläuferstände sind in der Matrix und den verlinkten Berichten einzeln bezeichnet. Ein späterer positiver Fall ersetzt keinen älteren Fehllauf.

## 2. Wer worüber entschieden hat

| Gegenstand | Reichweite der dokumentierten Entscheidung | Ausstehend |
|---|---|---|
| Ressourcen | F05-R01 bindet das prospektive Originalprofil §§4–5. | Wirksame Einhaltung auf dem konkreten Zielsystem. |
| R04 v0.1.1 und R04-R01 | Zeitpunkt der Offline-Prüfung und eng begrenzte Vorprüfung einer reversiblen Deckelregel. | Historische FAILs erhalten. Die Regel wurde nicht geändert. |
| R04-R02 bis R07 | Zunächst nur Entwurf des beaufsichtigten Profils. Separate additive Kandidaten und synthetische Verträge. Lesende Start- und Gegenprüfungen. | Keine einmalige Zulassung. Keine laufbezogene Annahme der Risiken R1–R7. |
| R08-A | R07-Variante B zur technischen Entwicklung. Spätere Ausnahme für CPython 3.13.5 auf dem Controller. | Kein Gesamt-PASS am finalen Stand. |
| [Scope-Review](ECA-01-EXP-01-MDP01-Development-Scope-and-Acceptance-Boundary-Review-v0.1.0.md) und [Owner-Entscheidung](ECA-01-EXP-01-MDP01-B2-Owner-Profile-Acceptance-and-Implementation-Boundary-v0.1.0.md) | B2 prospektiv für eine lokal bezeugte interne Entwicklungssitzung. Der Owner akzeptiert ausschließlich die verbleibende C1-Lücke. | B1 bleibt unverändert. Keine Empfehlung für eine wissenschaftliche Wertung aus der Entscheidung. |
| B2-F01, R01 und R08-B01 | Separate Beauftragung des minimalen Vertrags, der vier Korrekturen und der inaktiven Ressourcenkomponente mit gezielten synthetischen Prüfungen. | Keine Systemkonfiguration, keine operative Zulassung und keine Pilotentscheidung. |

Die redaktionelle Prüfung hat die erhaltenen Aufträge mit den jeweiligen Entscheidungsabschnitten verglichen. Das B2-Protokoll stimmt mit der persönlich übermittelten Fassung überein. Das frühere Gespräch bleibt ohne unabhängigen Herkunftsnachweis. Aus einer eingeschränkten Autorisierung wird keine Zustimmung zu ihrem nächsten Schritt abgeleitet.

### Warum das Ergebnis auf Entwicklung begrenzt ist

Ein tatsächlich beobachteter normaler Exit 0 gehört zu genau einer Instanz. Operatorbestätigung, Konsistenz des technischen Abschlusses, vollständige Erfahrungskette, Audit, Ressourcen und Verwahrung sind zusätzliche Anforderungen. Ein Marker, eine Erfolgsmeldung, ein durch den Aufrufer übergebener Status oder ein verlorener Wait reichen nicht aus.

Der erste B2-Kandidat konnte einen geänderten Satz als neuen Bezug übernehmen. Der Nachfolger bindet die originär geprüften Bytes einschließlich ihrer Objektidentitäten. Er verwirft mehrdeutige Journale vor dem Replay, erhält eine vorgefundene Sperre und nutzt den früheren Beginn des Versuchs. Die lesende Delta-Prüfung akzeptiert genau diesen Geltungsbereich. Das lokale Modell bleibt abhängig von erhaltenen Sperrspuren und menschlicher Aufsicht. Das letzte unbeobachtete Änderungsfenster C1 bleibt bestehen. Bekannte Veränderungen, ein fehlender Erfahrungscommit oder eine unklare Verlustreihenfolge erzwingen HOLD. Eine später verlorene Referenz entzieht die Verwertbarkeit des betroffenen Belegs.

B01 modelliert acht Kernel-Tasks einschließlich Threads, 384 MiB Gruppenlast ohne Swap und eine CPU-Bandbreite von höchstens einem logischen Kern. Höchstens 2 GiB summierter virtueller Adressraum ergeben sich nur mit lückenloser Gruppen- und Einzelbegrenzung ab Geburt. Die Grenzen je Prozess betragen 256 MiB am Host und 128 MiB im Sandboxpfad. Sechs feste Rollen und zwei Helfer verbrauchen alle acht Plätze. Drei Helfer bedeuten neun, vier gleichzeitig zusätzliche Identitäten zehn. Die reale Belegung ist offen. Die Statuswerte für Zielkonfiguration und Durchsetzung bleiben unerreichbar. Administratorische Bereitstellung ist gesperrt.

Die Ressourcen- und Abschlussgrenzen bleiben verbindlich. Für den festen Kandidaten gelten acht Schritte und höchstens 16 serielle Starts, allgemein höchstens 32 Schritte. Nach 120 Sekunden endet die Arbeit. Die Reserve von 60 Sekunden dient dem Cleanup. Beim Stopp gilt der frühere Zeitpunkt aus Auslöser plus 60 und Start plus 180 Sekunden mit fünf Sekunden Eskalationsreserve. Keine automatische Wiederholung. R08-B02 bis B04 und das operative Fenster bleiben offen.

## 3. Was statisch verifiziert wurde

### Ausgangspunkt und historische Grenzen

Die geprüften Bindungen von SBC-01 bis SBC-04 werden fortgeführt. Die lokalen Git-Objekte, die ersten Eltern sowie 54, 40, 92 und 14 Inventareinträge stimmten. Die Zeilen nennen Commit, Tree, SHA-256 des historischen Inventars und Anzahl. Der historische SBC-04-Zuwachs umfasst 15 Additionen.

```text
1 f8d73886990f3ce3647ce07046fd5f5897f92c71 906b7d1364c4eed9a5bce6b21845c286f358d134 ab697765825f907d00791f5a16594664e9f176974bbc7583fb62b8f9a0764f09 54
2 a392ae13df3472d629600e30764a3b7a30107193 e714e613d84c3e300d627ab89ac7853d454641ee 40024015c56ced782ab0b4499de0c19a93b5dfdea17f4d191a291010914d1bcf 40
3 8da85aec24f23af465e12bf9c15a178a7f558289 1f54fda57abf62f0b801fa7d4100093f043ddffd bf046438ec5614711d1cc665ba30dcab3c8ce5c4304a475a69e21afb25472d7d 92
4 f2f27ccdfee700eca3fef454cd82c4f4765bd0da 339784173905eb3ef84d81aaae21b61ca1057a87 fe62c5d777598f919a8ce8ecde939931d7beabd66ff2dade5981acc6ea88a6a8 14
```

Die privaten Originale der F01–04-Pakete sind mit 35/35, 55/55, 64/64 und 34/34 manifestgebunden. Die private F03-Speicherquelle entspricht der ursprünglichen Bindung und weicht von der redigierten Fassung ab. F05-R02 bestätigt 7/7 private und getrennt 7/7 redigierte Einträge. Das veröffentlichte Paket ersetzt die privaten Ausführungsoriginale nicht. Für die früheren Paketstände, die Herkunftsgrenzen und die Entscheidungen vor R04 gilt der [SBC-04-Stand](ECA-01-EXP-01-SBC-04-MDP01-Final-Preconditions-Development-Checkpoint-v0.1.0.md).

Der historische Importabbruch bei G01-F01, die eng begrenzte akzeptierte Whitespace-Ausnahme, der strikte R02-HOLD, die nur für den Start erreichte R05-Aussage und die früheren F03-Fehlserien bleiben bestehen. Die frühere Verwaltungsqualifikation aus F07 gilt nur in ihrem jeweiligen Modell. Beim integrierten F04-Audit trat Exit 2 auf. Die Quellkorrektur ersetzt den fehlenden integrierten Nachweis nicht. Aussagen zu fehlenden historischen Fixtures bleiben offen.

### Neue Kandidaten und Beleggrenzen

Alle 53 Eingänge sind lokale, vorhandene Dateien. 52 gehören zu den Berichten und ihren sieben Paketen. Das separat in R04 v0.1.0 und R04-R04 gebundene Offline-Werkzeug vervollständigt den Satz. Keinem fehlenden Original wurde aus Logausgaben oder Erinnerung ein Ersatz zugeordnet. Die beiden R04-Versionen bleiben getrennt. Der frühere B2-F01-Kandidat bleibt als eigener Stand neben R01 erhalten.

Die vorhandenen R03-, R05- und R06-Protokolle wurden lesend mit den finalen Methodenmengen und den dokumentierten Digestbindungen verglichen. Für R06 sind die Anpassungsfehler der Vorläufer weiterhin dokumentiert. Die beiden archivierten R07-Gegenbefunde stimmen mit den gebundenen Abschlusstexten überein. Das sichert die Herkunft der Stellungnahmen. Die frühere Behauptung zum fehlerhaft angenommenen Cleanup bleibt unbelegt.

Die erhaltenen Einzelfälle belegen die Teilserie R08-A sowie 29, 55 und 44 historische synthetische Positivresultate in den jeweiligen Abschlusserien. Die erste Gegenprüfung von B2-F01 ergab FAIL. Die statische R01-Gegenprüfung bestätigt das Delta mit den im [Prüfvermerk](ECA-01-EXP-01-MDP01-B2-F01-R01-Read-Only-Delta-Counterreview-v0.1.0.md) genannten Vorbehalten. Die Vorbereitung von R08-B war konzeptionell. Der später gelieferte inaktive B01-Adapter hat keine administrativen Maßnahmen vorgenommen.

### Kandidaten und Digesttrennung

| Paket | Einträge im Original | Originalmanifest SHA-256 | Lesemanifest SHA-256 |
|---|---:|---|---|
| [B2-F01](reference_models/exp01_mdp01_b2_f01/README.md) | 6 | `94db179a425e0bd369af3e2e10580b88058778e5a6f7d0ab53996c17688c4f4b` | `ae6f9b2f2ca162553754618c6a29f95b648f7baf3baef640318c36dcbc932e78` |
| [B2-F01-R01](reference_models/exp01_mdp01_b2_f01_r01/README.md) | 5 | `fe9a408feea9dfe0e28e155a28f36fc30d5ace36b1573fa7f4d2f9c4b800c4a7` | `ce36bfb800529fa16e41297179ebd3235fdeb5fb61a3ac44842315863fc5b3d4` |
| [R04-R03](reference_models/exp01_mdp01_f05_r04_r03/README.md) | 3 | `0d6cab7b89385b051767a3e02f3ab3e8cf07a8412efbea2fcabfbe3047244efc` | `bfbff5e43bd0eecc65856702b166b161027267f72f5cda68e620ec9cf4ab609c` |
| [R04-R05](reference_models/exp01_mdp01_f05_r04_r05/README.md) | 4 | `4be2e46ac6b9b48b7c99ce614fde0b7c41335dc268e34133bc765e3c21e2a555` | `1ef7cb83a52166c659e3e170e478190c84c6e1f13d0d641360a02670461117f2` |
| [R04-R06](reference_models/exp01_mdp01_f05_r04_r06/README.md) | 5 | `a36888ccb209f5af125e513094adb3d582b389a262f608739108f509571f1595` | `9fc34a300a0b485ab9c4c9a2323948d466b4bbf7c8e3150cec471ff75e423454` |
| [R08-A](reference_models/exp01_mdp01_f05_r04_r08_a/README.md) | 5 | `d371f6587a344ef37dac08c4c9fb3a7acef76ae95fdf540169c2c55b6cb7a236` | `85d2ca968ae4d2e39a9cd309252dca0ac89df72b27ae5d07240f57e2340c9907` |
| [R08-B01](reference_models/exp01_mdp01_f05_r04_r08_b01/README.md) | 7 | `6cfd5e252267c064b8e17eb1f3383d0cbb353a91cbb5faf028035641e1167fcd` | `782afb3f9fc43f196d30fc1386a7f93c353e78970f25616379e33e99aa45120f` |

Die zweite Digestspalte gilt für die redigierten Pakete in diesem Aufnahmestand. Pakete mit Positivliste zählen diese mit und schließen das eigene Manifest aus der Paket-Hashliste aus. Vier historische Listen umfassen zusätzlich zum Paket einen Bericht. Die Liste von B2-F01 umfasst zwei externe Texte. Die vollständigen fünf Pfadmengen stimmten. Für die veröffentlichte Paketprüfung gilt die jeweilige Verzeichnisliste. Das globale Inventar erfasst auch die externen Texte.

Der Quelldigest des Entwicklungssatzes ergibt sich aus den 53 SHA-256-Zeilen der nachfolgenden Eingangsdateien. Sortierung nach Repo-Pfad, zwei Leerzeichen zwischen Hexdigest und Pfad, Abschluss durch LF. Vor und nach der Redaktion ergab sich derselbe Wert.

    d11b332f71988c2655191857ea023b328ca4beff7c01577a705f2b110b0279b6

## 4. Veröffentlichungskontrolle

Die Dokumente sind redaktionelle Verdichtungen für die Prüfung der technischen Kette. Die dokumentierte Gegenprüfung ist eine zusätzliche Sekundärfassung. Beschreibungen operativer Übergaben geben den Befund wieder. Ausgefüllte Zulassungen, Kontobezeichnungen, Befehlsfolgen für den Betrieb, individuelle Sitzungs- oder Gerätebindungen, private Belegorte, Terminalinhalte und Rohprotokolle fehlen. Alle Entwicklungsquellen liegen als gekennzeichnete Textdokumente vor. Bindungskonstanten, Testkennungen und Systemziele sind redaktionell neutralisiert. Das einzelne Hostwerkzeug hatte kein historisches Paketmanifest. Seine Lesefassung ist direkt im globalen Inventar gebunden. Die Ausgangsbytes bleiben im privaten Bestand.

Die folgende Tabelle ordnet jede eigene Eingangsdatei anhand ihres relativen Namens und ihrer SHA-256-Summe zu. Die Spalte rechts gibt die Ausgaberegel an. Die Digestwerte sind Herkunftsvergleiche und keine Startwerte.

| Original im Entwicklungsstand | SHA-256 der Eingangsbytes | Behandlung |
|---|---|---|
| [ECA-01-EXP-01-MDP01-B2-F01-Minimal-Development-Acceptance-Contract-v0.1.0.md](ECA-01-EXP-01-MDP01-B2-F01-Minimal-Development-Acceptance-Contract-v0.1.0.md) | `d55bd7385cf9a34b14e23dc46ec3f43025784ba44b91f0c5199bd83033e55ba1` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md](ECA-01-EXP-01-MDP01-B2-F01-R01-Evidence-Binding-and-Strict-Journal-Validation-Hardening-v0.1.0.md) | `4f736d2475e12a1f6b97e6dddb45c0fa71e1597a539edc62f1eda1a5c07d4271` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-B2-Owner-Profile-Acceptance-and-Implementation-Boundary-v0.1.0.md](ECA-01-EXP-01-MDP01-B2-Owner-Profile-Acceptance-and-Implementation-Boundary-v0.1.0.md) | `bea6fcd6ac72167b0903450bd64e34078d1a6a702fffaa35302b56c5bd4f2e0e` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-Development-Scope-and-Acceptance-Boundary-Review-v0.1.0.md](ECA-01-EXP-01-MDP01-Development-Scope-and-Acceptance-Boundary-Review-v0.1.0.md) | `6c8705062bacf3342ea270f53690c7161ff51245c71a6e57cca06c622b958bd3` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.0.md) | `ec7e4c82df9aa2a9386d9776feddd0625a3c4baafa6046580332cde4c2b217ad` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.1.md](ECA-01-EXP-01-MDP01-F05-R04-Final-Operational-Preconditions-Closure-v0.1.1.md) | `49f9144abffb0f34b7112f3547724548e23dbb6d503149317dfbe1d113d1ffb3` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R01-Temporary-Suspend-Policy-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R01-Temporary-Suspend-Policy-Qualification-v0.1.0.md) | `1ba763e74aae98a53f918db21b9ee60a302bbbaa51f1a05f048168a66d60cb0f` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R02-Supervised-Suspend-Operating-Profile-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R02-Supervised-Suspend-Operating-Profile-v0.1.0.md) | `27ff9ba4f8f1e8420330075376f60ed426f9a729143b7f978137c3ad980a56f8` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R03-Supervised-Admission-Contract-Implementation-and-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R03-Supervised-Admission-Contract-Implementation-and-Qualification-v0.1.0.md) | `a58df2cccfadc0b7d7a9accb23e1bb3cd4b952caa3eeaf86997876675bbb544d` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R04-Operational-Start-Path-Verification-and-One-Time-Release-Preparation-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R04-Operational-Start-Path-Verification-and-One-Time-Release-Preparation-v0.1.0.md) | `ac66c61ef09b45d3aea9b39b8ed75e3f61ecc761463a24dd91b185f17300bf22` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R05-Minimal-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R05-Minimal-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md) | `aa48fd81bc844d7b7976d30f48fbedcab303c03a383313565200023321ae91a6` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R06-Closure-Integrity-Hardening-and-Adversarial-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R06-Closure-Integrity-Hardening-and-Adversarial-Qualification-v0.1.0.md) | `ea6aeba4b50a2e7edcbd7d7a3d197e7f753c81cd6e2944159d114fa4fbf5cbed` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R07-Proportionate-Closure-Semantics-and-Residual-Risk-Review-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R07-Proportionate-Closure-Semantics-and-Residual-Risk-Review-v0.1.0.md) | `1617d0a1147de0b316c8db191b5ec4e3aad54144beb4ff1f75806ff139d93a6d` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R08-A-Proportionate-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R08-A-Proportionate-Closure-Integration-and-Synthetic-Qualification-v0.1.0.md) | `8b79ca90ee787a51b44261d72406861bd01b8c8cf0e04e86d668f373a5e22905` | Redaktionelle Fassung |
| [ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md](ECA-01-EXP-01-MDP01-F05-R04-R08-B01-Bounded-Resource-Domain-Implementation-and-Synthetic-Qualification-v0.1.0.md) | `541b8ce5c77953cd6d48cd91cab069adfe2f6eb946117908def8e3cbafcd9f65` | Redaktionelle Fassung |
| [reference_models/exp01_mdp01_b2_f01/POSITIVE-LIST.txt](reference_models/exp01_mdp01_b2_f01/POSITIVE-LIST.txt) | `84cef168ae3d4e6b17872f13279b95fa4ba49fac4680fb2ca12b2073c8bb281d` | Paketliste neu gefasst |
| [reference_models/exp01_mdp01_b2_f01/README.md](reference_models/exp01_mdp01_b2_f01/README.md) | `de588e18f3d129bffd2bba6607f59c7fc304ce01272ae8079c435ae04a725240` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_b2_f01/SHA256SUMS](reference_models/exp01_mdp01_b2_f01/SHA256SUMS) | `94db179a425e0bd369af3e2e10580b88058778e5a6f7d0ab53996c17688c4f4b` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_b2_f01/contract.py](reference_models/exp01_mdp01_b2_f01/contract.py.txt) | `ddce4d15fdbc84fdbe36972b26e10637396e899124d8223f05396fab37e2f596` | Statische Lesefassung |
| [reference_models/exp01_mdp01_b2_f01/test_b2.py](reference_models/exp01_mdp01_b2_f01/test_b2.py.txt) | `f7783ecb21987b2bea1a69d157de17c624faa33e0e9a9a38d7bd48f0f171ab9d` | Statische Lesefassung |
| [reference_models/exp01_mdp01_b2_f01_r01/POSITIVE-LIST.txt](reference_models/exp01_mdp01_b2_f01_r01/POSITIVE-LIST.txt) | `1c2c5c926a33ce7f25268439536b65caa227500f5c66bc0ecd78e7e8c2b6c11c` | Paketliste neu gefasst |
| [reference_models/exp01_mdp01_b2_f01_r01/README.md](reference_models/exp01_mdp01_b2_f01_r01/README.md) | `bcd664601b36fd57a6e4e6c28477647ca5fcaa9212a7da77de6f40e30cc7769e` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_b2_f01_r01/SHA256SUMS](reference_models/exp01_mdp01_b2_f01_r01/SHA256SUMS) | `fe9a408feea9dfe0e28e155a28f36fc30d5ace36b1573fa7f4d2f9c4b800c4a7` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_b2_f01_r01/contract.py](reference_models/exp01_mdp01_b2_f01_r01/contract.py.txt) | `64a47c988cbfdb2b0c1ff2abb13f720b103db7f10f9528898c876f98bfc16320` | Statische Lesefassung |
| [reference_models/exp01_mdp01_b2_f01_r01/test_r01.py](reference_models/exp01_mdp01_b2_f01_r01/test_r01.py.txt) | `6621dca2c7620b48d9eac33a5864f56fe0937a4fab7126373ee555686402594c` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04/check_host_offline.py](reference_models/exp01_mdp01_f05_r04/check_host_offline.py.txt) | `46b334dbf4db79a4d97a6428e9a8a074c451212a7298ff7d88f87cbe24e7beef` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r03/README.md](reference_models/exp01_mdp01_f05_r04_r03/README.md) | `3ac216bf68d30e03454b9209ef594c1356a9a81ec9de68e0ead0cb682ce11ec4` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_f05_r04_r03/SHA256SUMS](reference_models/exp01_mdp01_f05_r04_r03/SHA256SUMS) | `0d6cab7b89385b051767a3e02f3ab3e8cf07a8412efbea2fcabfbe3047244efc` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_f05_r04_r03/launcher.py](reference_models/exp01_mdp01_f05_r04_r03/launcher.py.txt) | `de8262a5f4a4480cad4d7d6d74724dab0b24a72136e4400de59f368a26d3d71a` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r03/test_contract.py](reference_models/exp01_mdp01_f05_r04_r03/test_contract.py.txt) | `2e9515eab6b2ece0b5dbeedbd5ec99e076d5a78bd56b11b7e0909f4848da4c25` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r05/README.md](reference_models/exp01_mdp01_f05_r04_r05/README.md) | `c5cfec4cb65cacf3034023d64f232561743e2648f83ba3ecbe6233f4d2f013d1` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_f05_r04_r05/SHA256SUMS](reference_models/exp01_mdp01_f05_r04_r05/SHA256SUMS) | `4be2e46ac6b9b48b7c99ce614fde0b7c41335dc268e34133bc765e3c21e2a555` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_f05_r04_r05/entry.bash](reference_models/exp01_mdp01_f05_r04_r05/entry.bash.txt) | `478cd5a399f35fe506aebc7d213d74ad480eca1a1600fa13c805d46c5b8c8787` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r05/launcher.py](reference_models/exp01_mdp01_f05_r04_r05/launcher.py.txt) | `049e83c2b03c7f0b7aa782efc404a6032ceb0185498a98026c8c6443cc53d784` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r05/test_closure.py](reference_models/exp01_mdp01_f05_r04_r05/test_closure.py.txt) | `a95b78b4b1a6d26d8b4bc3c1f1658b9adf7a9b6c742db6be44dca4932e2b6dc1` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r06/POSITIVE-LIST.txt](reference_models/exp01_mdp01_f05_r04_r06/POSITIVE-LIST.txt) | `0d03e0e9685b44f391d42ec3b9c13f19b313f458774605cdf245817a36db71d0` | Paketliste neu gefasst |
| [reference_models/exp01_mdp01_f05_r04_r06/README.md](reference_models/exp01_mdp01_f05_r04_r06/README.md) | `489af43275e9090a9767c3a7ce7cf5a923fb8b7798f6f00ea18e95ab40f4b037` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_f05_r04_r06/SHA256SUMS](reference_models/exp01_mdp01_f05_r04_r06/SHA256SUMS) | `a36888ccb209f5af125e513094adb3d582b389a262f608739108f509571f1595` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_f05_r04_r06/entry.bash](reference_models/exp01_mdp01_f05_r04_r06/entry.bash.txt) | `36ecbf3c6bf570cec177f4f423114e4b9ba45dbb03ff5ebcb5fc252d42084523` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r06/launcher.py](reference_models/exp01_mdp01_f05_r04_r06/launcher.py.txt) | `7175d4ae55598805b5e501394e10a474b4050f1e5972a125ed14496985cd5e2a` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r06/test_closure.py](reference_models/exp01_mdp01_f05_r04_r06/test_closure.py.txt) | `3e5a2176a257b3d706d15f21298a740ba8f8d362e6705e230551049bcd3d4dd5` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r08_a/POSITIVE-LIST.txt](reference_models/exp01_mdp01_f05_r04_r08_a/POSITIVE-LIST.txt) | `fdbbe7dafd3fe8597501681a6c969eff6f83d3532b7830eaf76a81263c149c9a` | Paketliste neu gefasst |
| [reference_models/exp01_mdp01_f05_r04_r08_a/README.md](reference_models/exp01_mdp01_f05_r04_r08_a/README.md) | `290d883bb15e8eaebc98f5cf8ae33d20ed3f59b52e7102bf13c4610a2b8c890c` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_f05_r04_r08_a/SHA256SUMS](reference_models/exp01_mdp01_f05_r04_r08_a/SHA256SUMS) | `d371f6587a344ef37dac08c4c9fb3a7acef76ae95fdf540169c2c55b6cb7a236` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_f05_r04_r08_a/observer.py](reference_models/exp01_mdp01_f05_r04_r08_a/observer.py.txt) | `9efed43b3f7253c945f3f75aaa75b8048084dbea7a4dbdcc92e20325deefbfdd` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r08_a/test_contract.py](reference_models/exp01_mdp01_f05_r04_r08_a/test_contract.py.txt) | `0bd13b601cc4ddf0247126d992401ed9e96482b9344b8f25b5b1a274a2bc2228` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/POSITIVE-LIST.txt](reference_models/exp01_mdp01_f05_r04_r08_b01/POSITIVE-LIST.txt) | `0b341b4d067b008f284923e9c949fc13ab484e3ff513ea7d57bd29b8dbcb3b5e` | Paketliste neu gefasst |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/README.md](reference_models/exp01_mdp01_f05_r04_r08_b01/README.md) | `1adc2194a52569bab13f038fe6895024acf81f2e687168f705fce472985aa69b` | Redigierte Paketübersicht |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/SHA256SUMS](reference_models/exp01_mdp01_f05_r04_r08_b01/SHA256SUMS) | `6cfd5e252267c064b8e17eb1f3383d0cbb353a91cbb5faf028035641e1167fcd` | Lesefassung neu inventarisiert |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/adapter.py](reference_models/exp01_mdp01_f05_r04_r08_b01/adapter.py.txt) | `4a812acc1ec43c9132e97d22019c928b644a77795d9bdb3ff6a484ba997fc6ac` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/contract.py](reference_models/exp01_mdp01_f05_r04_r08_b01/contract.py.txt) | `43d774ea8c689923d3dfa6b8676bb6a1c8dcaa1783764515513e75394ec5d8c9` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/synthetic.py](reference_models/exp01_mdp01_f05_r04_r08_b01/synthetic.py.txt) | `3f15711c88de946bc8a87d1081ecaf36360302caf7bca503431076bc04938cae` | Statische Lesefassung |
| [reference_models/exp01_mdp01_f05_r04_r08_b01/test_domain.py](reference_models/exp01_mdp01_f05_r04_r08_b01/test_domain.py.txt) | `1100c5ca1356fc6709133ab38a96e0fcc599973895e5ea1bf91598e7a5fbe993` | Statische Lesefassung |

## 5. Abnahme des Diffs

Ausgangspunkt ist der oben bezeichnete SBC-04-Commit. Im isolierten lokalen Worktree sind ausschließlich reguläre Dateien im Modus 100644 unter research vorgesehen. Die Prüfsicht umfasst jede Bestandsdatei nach Git-Objekt und Dateimodus sowie den vollständigen Abgleich der Additionen mit der Positivliste. Alle 286 ursprünglichen Pfade müssen unverändert erhalten sein. Die Referenzfassungen liegen außerhalb der Testsammlung. Die Lesefassungen tragen eine zusätzliche Textendung und keine ausführbaren Modusbits. Es gibt keine Änderung an den Baselines, der Testauswahl oder dem Workflow.

Die [Positivliste](ECA-01-EXP-01-SBC-05-Positive-File-List-v0.1.0.txt) benennt alle 58 Additionen exakt, einschließlich der Positivliste selbst und des Quellinventars. Das [Quellinventar](ECA-01-EXP-01-SBC-05-Source-Inventory-v0.1.0.sha256) hasht die 57 übrigen Dateien einschließlich Positivliste im Format SHA-256, zwei Leerzeichen, Repo-Pfad, LF. Einziger Selbstausschluss ist das Inventar. Die Pfade sind byteweise sortiert. Der äußere Inventardigest ist separat zum vorgelegten Stand zu vergleichen. Ein abweichender Pfad, ein fremder Modus oder ein nach Redaktion veränderter Blob sperrt die Prüfung.

Die statische Sicht auf SBC-04 zeigt einen vorhandenen Workflow für Push und Pull Request ohne Pfadfilter, mit lesenden Inhaltsrechten, voller Historie und Python 3.12. Die Ermittlung erfolgt unter tests. Auch ein späterer reiner Dokumentations-Push oder PR kann diesen Workflow auslösen. Der bestehende historische Export benötigt die vollständige Historie. Kein Kandidat dieses Pakets wird als neues Python-Testmodul entdeckt. Remote-Richtlinien und ein etwaiger CI-Status sind ungeprüft. Für diesen Checkpoint wurden weder Tests noch Workflows ausgeführt.

## 6. Entscheidung

**SBC-05 ist lokal für die redaktionelle Owner-Prüfung vorbereitet.** Die Positivliste bestimmt den einzigen vorgesehenen Diff. Diese Zusammenstellung lässt Commit, Push und Merge offen. Sie erteilt keine Erlaubnis für Betriebsmaßnahmen, Experimente oder eine Pilotfreigabe. EXP-G02 bleibt HOLD. EXP-G03 bleibt NOT AUTHORIZED. PRQ-10 bleibt HOLD-NOT-AUTHORIZED.
