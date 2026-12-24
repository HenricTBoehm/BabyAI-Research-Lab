# ECA-01 – PRQ-07-F03 – Independent Archive and Restore Design v0.1.0

**Status: konzeptioneller Entwurf für B+C.** Grundlage sind die Baseline
`06c6337fe3b344206cba65c53823f9234ab4954e` und der
[Owner-Entscheid vom 24.12.2026](ECA-01-PRQ-07-Custody-Feasibility-Assessment-v0.1.1.md#7-owner-entscheidung-vom-24122026).
**OC01–OC12 OPEN; PRQ-07 HOLD; PRQ-10 `HOLD-NOT-AUTHORIZED`.**

## 1. Verwahrungsgrenze und Evidenzpaket

Die Archivautorität in C verfügt unabhängig von Operator und
Witness-Verwaltung über Annahme, Versionierung, Speicherverwaltung und
Recovery. Einlieferer dürfen keine bestätigte Version, Bestätigung oder
Retention überschreiben. Lesende Reviewer und separat für die Quarantäne
autorisierte Restore-Rollen erhalten dadurch keine Rechte auf Originale,
Live-Witness oder Archivverwaltung. Unabhängigkeit umfasst Konten,
Dienstidentität, Schlüssel, physische und administrative Kontrolle,
Backups und Recovery. Eine gemeinsame Verwaltungsdomäne mit F02 bleibt
eine gesonderte Entscheidung; auch dort bleiben Befugnisse und Belege
getrennt.

| Gruppe | Für den jeweiligen Erfassungspunkt zu erfassen |
|---|---|
| Paketmanifest | Typ (regulär oder Vorfall), Paket-ID und unverwechselbare Version; Vorgängerbezug; Einlieferer, Erfassungszeitpunkt und Verfahren; für jedes Objekt Rolle, relativer eindeutiger Name, Länge und Inhaltsdigest; erwartete, fehlende und nicht anwendbare Objekte ausdrücklich unterscheiden. |
| Originale und Sicherungen | Run- und Register-DB, zugehörige Receipts und Pending-Marker oder dokumentierter Abwesenheitsbefund; relevante SQLite-Sidecars, konsistente Sicherungen und Erfassungsprotokoll. Originale, Sicherungen und Diagnoseausgaben getrennt kennzeichnen. |
| Witness und externe Belege | Autorisiert exportierter, auf den Prüfpunkt bezogener Witness-Zustand und erforderliche Ketten-/Transaktionsbelege einschließlich [F01](ECA-01-PRQ-07-F01-Authenticated-Custody-Transport-Design-v0.1.0.md)-ACKs, soweit vorhanden; genaue Store-/Stream-/Config-/Count-/Head-Bindung und einschlägige [F02](ECA-01-PRQ-07-F02-Independent-Latest-Head-Authority-Design-v0.1.0.md)-Bestätigungen. Das Archiv erhält dadurch keinen Zugriff auf den schreibenden Witness-Dienst. |
| Protokoll und Laufzeit | Baseline und Runtime-Inventar, autorisierter Plan, Register- und Run-Manifeste, Zuordnung und Seed-Namensraum, Quellen-/Konfigurationsbelege sowie Vertrags- und Reihenfolgebindung des jeweiligen genehmigten Umfangs. |
| Verlauf und Verwahrung | Startreihenfolge, Status, Zeit-, Kosten-, Fehler-, Transfer- und Reviewprotokolle, bekannte Vor-/Nachzustände, Übergabekette, Rechte-/Retentionsbezug und Disposition für alle betroffenen Versuche. Fehlende Evidenz nicht rekonstruieren. |

Ein **Vorfallpaket** sichert vorhandene Evidenz auch bei fehlenden F01-
oder F02-Belegen oder unvollständigen Originalen. Es enthält die Lücken
und Unsicherheiten und kann eine eigene Verwahrungsbestätigung für die
tatsächlich angenommenen Bytes erhalten. Diese darf nie als regulärer
Vollständigkeits-, Replay- oder Abschlussnachweis gelten.

## 2. SQLite-Konsistenz und Prüfung

Für reguläre Evidenz wird pro Datenbank ein konsistenter SQLite-Stand
mit genehmigter Snapshot-/Backup-Methode nachgewiesen. Das Verfahren
muss Journalmodus und relevante Sidecars berücksichtigen. Keine
Dateikopie einer aktiv beschriebenen DB als Beleg ohne nachgewiesene
Konsistenz; kein erzwungener Checkpoint oder Reparaturschritt am Original
zur Herstellung eines bequemen Exports. Ein Datenbank-Backup allein
synchronisiert weder ein Receipt noch eine zweite DB oder einen
entfernten Witness. Daher sind ein gebundener Erfassungspunkt, die
genauen beobachteten Zustände aller betroffenen Streams sowie der
Abgleich von DB, Receipt, Pending und Witness pro Objekt erforderlich.
Ein unstimmiger Schnitt bleibt als Vorfall erhalten; er wird nicht
nachträglich als atomarer systemübergreifender Snapshot ausgegeben.

Die Archivautorität prüft Einliefererbefugnis, Manifest und
Paketversion, Inventar gegen erwartete Objekte, eindeutige Objektzuordnung,
Größen und Digests der **empfangenen** Bytes sowie Prüfpunkt und
authentifizierte Witness-/F02-Bezüge. Ein passender Digest bei fehlendem
Pflichtobjekt oder inkonsistentem Prüfpunkt genügt nicht. Annahmeprüfung
und späterer exakter Replay sind unterschiedliche Nachweise.

## 3. Annahme, ACK, Versionierung und Verlust

1. Authentifizierte Übergabe bindet Einlieferer, vorgesehene
   Archivautorität, Paket-ID, Version, Typ und Manifest. Staging steht
   außerhalb des bestätigten Bestands. Teilübertragungen und
   Prüfungsfehler protokollieren; Originale und erforderliche
   Vorfallevidenz erhalten.
2. Erst nach geprüfter und dauerhaft verwahrter Paketversion gibt die
   Archivautorität einen authentifizierten **Archiv-ACK** aus. Dieser
   bindet Autorität und Vertrauensstand, Einlieferungsreferenz, Typ,
   Paket-ID/Version, Manifestdigest, die betreffenden Zustands- und
   F02-Referenzen, soweit vorhanden, und die bestätigte
   Retentionszuordnung. Ein F01-ACK oder lokaler Kopierbeleg ersetzt ihn
   nicht. Ohne passenden regulären Archiv-ACK kann kein davon abhängiger
   Haltepunkt freigegeben werden.
3. Fehlender ACK lässt die Annahme ungeklärt, auch bei sichtbarer
   Übertragung. Nur ein autorisierter, lesender Abgleich mit dem
   unabhängigen Archivbestand für genau diese Einlieferung kann
   den Befund klären; kein automatischer Neuversand oder Replay
   des Arbeitslaufs. Doppelungen dürfen keine bestätigte Version
   überschreiben; identische Versions-ID mit anderen Bytes ist ein
   Konflikt. Neue Versionen sind explizit verknüpft und erhalten die
   Belegkette.
4. Bei Speicherverlust, fehlender Auffindbarkeit, Prüfsummenfehlern
   oder unklarer Recovery bleibt der betroffene Abschnitt HOLD. Ein
   historischer ACK belegt keine heutige Wiederauffindbarkeit. Befund
   und verbliebene Belege erhalten; nur unabhängig verantwortete,
   nachweislich passende Kopien für einen getrennt autorisierten
   Quarantäne-Restore in Betracht ziehen. Kein Rückgriff auf eine alte
   Kopie als aktuelle Autorität und keine neue Bestätigung für
   nicht nachweisbar verwahrte Daten.

Aufbewahrungsfristen, Unveränderbarkeit und Löschbefugnisse,
Vertraulichkeit, Verfügbarkeits- und Wiederauffindbarkeitsprüfungen,
Schutz vor gemeinsamem Speicher-/Recovery-Verlust und der Umgang mit
Staging bleiben gesondert zu genehmigen. Keine Infrastruktur, kein
Speichermedium und keine Werte sind festgelegt.

## 4. Quarantäne-Restore und exakter Replay

- Die gesondert autorisierte Restore-Rolle bezieht eine benannte
  Version aus dem unabhängigen Bestand. Sie prüft Archiv-ACK,
  Übergabekette, Manifest, Vollständigkeit und Digests erneut. Der
  Prüfprozess hat keine Schreibrechte an Originalen, Archiv oder
  Live-Witness. Wiederherstellung nur auf isolierten Arbeitskopien.
- Der Reviewer bezieht den neuesten F02-Stand separat. Eine alte
  Version kann für forensischen Replay geeignet sein, ohne dem aktuellen
  Stand zu entsprechen. Bei fehlender unabhängiger Auskunft darf eine
  genehmigte lesende Befundaufnahme stattfinden; daraus folgen weder
  erfolgreicher aktueller Restore noch Wiederaufnahme.
- Exakter Replay mit gebundenem Plan, Code, Laufzeit, Manifest und
  Seed-Zuordnung; Ergebnisse gegen Receipt, Run-/Register-Historie und
  die einschlägigen Witness-/F02-Belege prüfen. `diagnose`, Hashprüfung
  oder auch gleiche Heads allein ersetzen den exakten Replay nicht.
  Bei Pending oder Abweichung keine Reparatur und kein Erzeugen
  fehlender Belege. Ein erfolgreicher Quarantäne-Replay schaltet keinen
  Lauf frei und stuft keine Replik zum aktuellen Witness hoch.

## 5. Prospektive Prüf- und Akzeptanzkriterien

| Späterer Prüffall – nicht ausgeführt | Akzeptanzkriterium |
|---|---|
| Vollständiger regulärer Transfer und Quarantäne-Restore | Unabhängig verwahrte, exakt gebundene Version; passender ACK und nachweislich wiederauffindbare Bytes; exakter Replay bei unveränderten Originalen. |
| Fehlender Sidecar, inkonsistenter Sicherungsschnitt oder falscher Receipt | Kein regulärer Nachweis; Vorfall mit genauer Objekt- und Zustandslücke erhalten. |
| Teilübertragung, geänderte Bytes, fremde Paketversion, falsche Autorität | Kein regulärer Archiv-ACK; keine versehentliche Annahme aus Staging oder aus Caches. |
| Annahme festgeschrieben, ACK verloren | Ohne autoritativen Befund HOLD; keine Ersatzversion und kein terminaler Fortschritt durch Annahme eines Nicht-Commits. |
| Fehlender F02-Beleg oder ungeklärtes Pending | Vorfallevidenz verwahrbar; keine Aufwertung zu regulärer Annahme, Replay-Erfolg oder Wiederaufnahme. |
| Speicherverlust, ältere Rücksicherung oder überschreibende Wiederholungsanfrage | Verlust protokolliert, gültige Versionen erhalten; keine veraltete Kopie als aktueller Stand, kein Wiederanlauf. |

Relevanz: OC03, OC07, OC09, OC11 und Ressourceneingaben für OC12/RQ07.
Alle Tests bedürfen gesonderter Autorisierung. Der
[übergreifende Konsistenzreview](ECA-01-PRQ-07-BC-Custody-Architecture-Consistency-Review-v0.1.0.md)
beschreibt die Übergabereihenfolge und die Grenzen gegenüber REL01.
