# Red Queen – Namespace Cleanup – Projektakte / Chat-Handover

**Stand:** 2026-12-31
**Arbeitsbranch:** `namespace-cleanup` (privat abgenommener dev0-Kandidat; öffentliches Stable-Release separat auf tag v2.0.0)
**Meilenstein:** NC4B – produktiver Namespace-Cutover erfolgreich aktiviert (`PRODUCTION_REVIEW`), HA-API und Registry PASS, 2.0.0-dev0 installiert. Betreiber meldet erfolgreiche praktische Abnahme einschließlich Nexus-Raffstores (Screenshot); INFO-Startmarker im Runner nicht nachgewiesen. Live-Registry-/Namespace-Audit und Restreferenzklassifikation PASS: keine aktiven Legacy-Referenzen im geprüften Scope. Nexus-Baseline verifiziert, alle vier Kataloge und remappte Öffnungs-Laufzeitreview auf dem Host bestätigt. Privates WeidnerHome-Wiki auf GitHub aktualisiert; Host-Wiki-Synchronisation erfolgreich bestätigt. Öffentliche 2.0-Dokumentation und RC1-Qualifikation abgeschlossen (NC8). Finaler 2.0.0-Quellstand in separatem Branch eingefroren und vollständig statisch/synthetisch/CI-geprüft (NC9); v2.0.0 als stabile öffentliche GitHub-Version veröffentlicht und verifiziert (NC10). Cold Backup und unveränderte Alt-Konfiguration erhalten. Keine erneute produktive Installation.
**Veröffentlichter Ausgangsstand:** Red Queen 1.2.0, Git-Commit
`bac67c3f2d8650e04236cb0ee596eedd870059e3` (main zum Startzeitpunkt).
Der für den produktiven Cutover qualifizierte Integrationsinhalt stammt aus
`9556bf2229a7d09819dc6499f0c790f25b0513d1`.
Diese Projektakte enthält keine vollständige HA-Konfiguration, keine Secrets
und keine produktiven Registry-Rohdaten.

## Wiederaufnahme in einem neuen Chat

1. Repository `MasterLuke2020/red-queen`, Branch `namespace-cleanup`,
   tatsächlichen Branch-HEAD und diese Datei lesen. Keine automatische Annahme,
   dass der veröffentlichte main-Branch aktualisiert wurde.
2. Verifizierten Status, Entscheidungen, Tests, offene Host-Ausgaben und
   Freigaben aus dieser Datei übernehmen. Bei widersprüchlichen Behauptungen
   tatsächliche Git-Daten und Host-Belege prüfen.
3. Meilenstein und Projektakte zusammen mit relevanten Änderungen committen.
   Keine sensiblen Site-Daten in das öffentliche Repository aufnehmen.
4. Bei Arbeiten an lokalen HA/Nexus-Referenzen auch die Projektregeln und
   Projektakte des privaten WeidnerHome-Repositorys lesen; keine pauschale
   Synchronisierung des produktiven Konfigurationsverzeichnisses.
5. Keine produktive Ausführung, kein Container-Neustart und keine öffentliche
   Veröffentlichung ohne konkrete Installations- bzw. Veröffentlichungsfreigabe.

**Startprompt:**
> Wir setzen Red Queen Namespace Cleanup fort. Lies im Repository
> MasterLuke2020/red-queen auf Branch namespace-cleanup die aktuelle
> PROJECT_STATE.md, prüfe den tatsächlichen Branch-HEAD und setze beim nächsten
> dokumentierten Schritt fort. Behandle produktiven HA/PLC als unverändert,
> bis ein konkreter Host-Beleg etwas anderes zeigt.

## Verbindliches Ziel und Entscheidung

Die technische HA-Integrationsdomain `red_queen` und die Service-Domain sind
bereits seit 1.2.0 umgestellt. Die frühere 1.2-Migration behielt absichtlich
Entity-IDs, Unique-IDs und Datenpfade unverändert.

Der Betreiber möchte nun eine einmalige **vollständige** Namensbereinigung:
kein aktiver WNHF-Namensraum mehr in Red Queen oder den zugehörigen lokalen
HA-Konfigurationen. Auch Unique-IDs sind ausdrücklich Teil des Scopes.
Keine neue Dauer-Kompatibilitätsschicht. Keine neue parallele HA-Testumgebung
vorgesehen; lokale synthetische Tests und kontrollierte Offline-Arbeit mit
Sicherung und Rückfallprüfung bleiben notwendig.

| Bereich | Ziel |
|---|---|
| Produkt-/Anzeigenamen | Red Queen |
| Entity-ID-Objektteil und Unique-IDs mit altem Token | `red_queen` statt `wnhf` |
| HA Integrations-/Service-Domain | unverändert `red_queen` |
| Konfiguration | `/config/red_queen/` statt `/config/wnhf/` |
| HA Stores | `red_queen.dashboard`, `red_queen.smart_living`, `red_queen.smart_lighting_editor` |
| Attribute, Events, Signals, Contract-IDs, interne Pfade/Typnamen | konsistent Red Queen / `red_queen` / `RedQueen` |
| Lokale Skripte, YAML, Dashboards, Szenen, Automationen und Nexus | eindeutige Referenzmigration |
| Recorder/Statistik | Verlauf und Statistikzuordnung nachweislich erhalten |
| HA interne opaque Registry-IDs, config_entry_id, Geräte-IDs | unverändert |
| Semantische Objekt-IDs, Hardware-/PLC-Bindings | unverändert, sofern nicht explizit geprüft und abgenommen |

Kein blindes globales Replace in der HA-Konfiguration, der Datenbank oder
fremden Integrationen. Identische Zeichenfolgen können unterschiedliche
Begriffe sein; Fremdentitäten mit WNHF im Namen werden gesondert beurteilt.
Bestehende Entity-IDs ohne alten Token sind nicht automatisch umzubenennen.
Historische Git-Commits, archivierte Release-Dokumente, unveränderte Backups
und das einmalige Migrationswerkzeug sind ausdrücklich aus der Forderung
nach null aktiven Legacy-Namensräumen ausgenommen.

Für die brechende Änderung wird der unveröffentlichte Arbeitsstand
`2.0.0-dev0` verwendet. Das ist eine interne Entwicklungskennzeichnung,
keine Freigabe zur Veröffentlichung von 2.0.0. Endgültige Versionsfreigabe später.
Der veröffentlichte 1.2.0-Tag bleibt unverändert. Ein bloßes Upgrade der
Integrationsdateien ohne gleichzeitige persistente Datenmigration ist nicht zulässig.

## Ausgangslage / Quellinventur NC1

- Veröffentlichter Git-Tree: 376 Dateien, davon 195 im Integrationspaket.
- 201 relevante textuelle Dateien des Ausgangscommits (ausführbarer
  Integrationscode, JSON/YAML, Beispiele, Tests, Tools, Workflows und wichtige
  Root-Dateien) wurden zur lokalen Analyse materialisiert und mit den
  jeweiligen Git-Blob-SHAs verglichen. Historische Markdown-Dateien und
  Binärbilder außerhalb dieses Scopes wurden nicht materialisiert.
- 94 Nicht-Markdown-Dateien im Integrationspaket mit insgesamt 1.120
  case-insensitiven Vorkommen des alten Tokens (lexikalische Inventur, keine
  Aussage zur Anzahl unabhängiger Schnittstellen).
- Bestätigte Implementierungsstellen: `light.py`, `cover.py`, `lock.py`,
  `sensor.py`, `binary_sensor.py`, `button.py`, `select.py`, `text.py`,
  `smart_lighting_semantic.py`, `smart_living_runtime.py`,
  `smart_living_editor.py`, `dashboard_adapter.py`, `const.py`,
  `engine.py`, `release_candidate.py`, Provider- und Capability-Contracts.
  Mehrere bestehende Tests und Upgrade-Tools setzen die alte Identität
  ausdrücklich voraus. Diese historischen Tests dürfen nicht durch pauschales
  Umschreiben scheinbar bestanden werden: v1.2-Baseline und neue Migration
  getrennt qualifizieren.
- 1.2.0-Integration auf dem Host und veröffentlichter Stand unverändert.
  Der Branch enthält inzwischen einen ausdrücklich unveröffentlichten Laufzeitentwurf.
- NC1-Tool: `tools/rq_namespace_audit.py`, ausschließlich lesend; 11 neue
  synthetische Tests, insgesamt 119 Unit-Tests lokal erfolgreich.
- NC1-Scanner: meldet Anzahl und relative Pfade, keine Registry-Werte oder
  Entity-ID-Mappings. Prüft Besitz, Zielkollisionen bei Entity-/Unique-IDs,
  Device-Identifier, alte/neue Datenpfade und Stores. Unterscheidet HA/YAML,
  .storage, Frontend, Integration und optional Nexus-Checkout.
  DB wird nicht geöffnet. Live-Lesen ist kein transaktionaler Snapshot;
  Symlinks, sensible Dateien, große oder dynamische Quellen können nicht
  vollständig inventarisiert werden. Externe Verbraucher benötigen Review.

## NC1 – bestätigte Host-Inventur (2026-12-30)

Vom Betreiber vorgelegte Ausgabe des commit-gepinnten NC1-Tools
(`9372497bd13cf8b1ebfdf87798b293cf95b78d23`):

| Befund | Ergebnis |
|---|---:|
| Status | INVENTORY_ONLY |
| Red-Queen-Config-Entries / alte Entries | 1 / 0 |
| Red-Queen-Entitäten / Geräte | 245 / 36 |
| Eigene Unique-IDs mit altem Token | 245 |
| Eigene Entity-IDs mit altem Token | 124 |
| Eigene Entity-IDs bereits ohne alten Token | 121 |
| Entity-ID-/Unique-ID-/Device-ID-Kollisionen | 0 / 0 / 0 |
| Fremde Entity-IDs mit altem Token | 46 |
| Fremde Unique-IDs mit altem Token | 50 |
| HA-Dateien gescannt / mit Legacy-Token | 535 / 182 |
| Legacy-Token in HA-Konfiguration / Storage / semantischer Konfiguration / RQ-Komponente | 346 / 3003 / 28 / 1251 |
| Lokaler Nexus-Checkout: Dateien gescannt / mit Legacy-Token | 132 / 0 |
| Produktions-Writes / Service-Aufrufe / Container-Starts | 0 / 0 / 0 |

Altes Konfigurationsverzeichnis existiert, neues nicht. Vorhandene alte
Stores: dashboard und smart_living. Editor-Store derzeit nicht vorhanden;
keinen leeren neuen Store erzeugen. Keine alten Integrationspakete oder
Config-Entries vorhanden, keine Koexistenz alter/neuer Stores. Keine
Lesefehler/Trunkierung, keine Blocker; 3 DB-Dateien und 6 sensible Dateien
bewusst nicht geöffnet. Fremde Einträge sind kein Beweis für eine
zweite Red-Queen-Integration. Die 46 und 50 sind überlappende Mengen,
nicht 96 unabhängige Entitäten. Externe Systeme und Recorder noch ungeprüft.
Die Nexus-Aussage bezieht sich auf den tatsächlich gescannten lokalen Checkout,
nicht pauschal auf alle remote Branches/versionierten oder späteren Dateien.

## NC2A – Quellcodeentwurf

- `2.0.0-dev0`: neue Unique-ID-Generatoren, vorgeschlagene Entity-IDs,
  Dashboard-Bindings, Attribute, Events, Signale, Typnamen, Pfad-/Store-Schlüssel,
  maschinenlesbare Verträge und Konfigurationsbeispiele.
- 146 aktive Python-/JSON-/YAML-Dateien des Integrationsentwurfs geprüft:
  keine Vorkommen des alten Tokens in diesem Scope. Historische Markdown-
  Dokumente sind weiterhin historisches Material; aktive Anwenderdoku und
  Wiki am Abschluss aktualisieren. Keine neue Integration oder Hardwarefunktion.
- Startup-Guard verweigert Setup vorhandener Red-Queen-Registry-Zeilen, wenn
  die Unique-IDs nicht mit `red_queen_` beginnen oder die Ownership
  widersprüchlich ist. Er erzeugt keine Ersatz-Entitäten und migratiert
  nichts automatisch. Der Guard ist keine vollständige Prüfung aller Store-
  oder Recorder-Daten; das bleibt Aufgabe der koordinierten Cutover-Transaktion.
- Alte 1.2-Domain-Staging-Tools weisen neuere Paketversionen ab. Historische
  Upgrade-Tests bleiben gegen ihre synthetischen Alt-Fixtures erhalten.
  Historische 1.2-HA-Domain-Upgrade-CI darf nicht mit dem neuen Kandidaten
  verwechselt werden; eine aktualisierte Cutover-Prüfung gehört zu NC3.
- Verifiziert: 125 lokale Unit-Tests, statischer Source-Verifier PASS,
  Shell-Syntax des angepassten Smoke-Harness PASS. Keine HA-Laufzeit-/Hardware-
  Qualifikation und kein Testcontainer im Haus gestartet. Noch kein neues
  Installationspaket, keine Veröffentlichung oder Produktionsmigration.

## NC1.1 – Fremdentitätsklassifikation (Host-Ausgabe erhalten)

Commit des ausführbaren Klassifikators: `4b31655594cea004ae2fd538017f1bc9a1b2662c`.
Status CLASSIFICATION_ONLY, keine Produktions-Schreibvorgänge.
50 fremde Registry-Zeilen, sämtlich lokale HA-Plattformen ohne zugehörigen
fremden Config-Entry: 5 Automation, 1 Input Boolean, 4 Input Datetime,
1 Input Select, 2 Script, 37 Template. 46 alte Entity-IDs und 50 alte
Unique-IDs, null Zielkollisionen (inkl. Fremdentitäten). 48 der 50 Unique-IDs
lexikalisch in lokalen YAML-Dateien gefunden; ein Input Datetime und ein
Script benötigen noch Quellnachweis, ggf. aus lokalem Helper-Store oder
verwaister historischer Registry-Definition. Kein Hinweis auf externe
Hardwareprovider. 49 nicht-Komponenten-Quelldateien mit Legacy-Token;
keine Lesefehler. Lokale Paketdateien insbesondere unter dem früheren
semantischen Paketbaum sowie eine Präsenzsimulation. Exakte private
Dateiinhalte wurden nicht in Git übernommen.

**Gesamtziel der Identity-Migration:** 295 Unique-IDs (245 + 50),
170 Entity-IDs (124 + 46), 36 Red-Queen-Geräte, bestehende Opaque IDs
und Hardwarezuordnung bleiben erhalten. Die übrigen 121 Red-Queen-Entity-IDs
werden nicht allein wegen ihrer Zugehörigkeit umbenannt.

## NC3A – lesender Migrationsplan und Recorder-Vertrag

- `tools/rq_namespace_plan.py`: gemeinsame Besitz-/Zielkollisionsprüfung
  der fremden und eigenen IDs, vorgeschlagene Datei- und Verzeichnisänderungen,
  syntaktisch strukturiertes JSON/Store-Transformationsmodell (nur in
  Speicher), Erhalt der Registry-/Config-Entry-/Device-Identitäten,
  Schutz gegen sensible Schlüssel und ungeklärte Fremdprovider.
  Template/YAML-Fundstellen sind lexikalische Nachweise, keine automatische
  Freigabe. Dateiübersicht muss vor der eigentlichen Migration geprüft werden.
  Die zwei noch offenen lokalen Definitionen werden zusätzlich in nativen
  Helper-Stores gesucht. Eventuell verbleibende nicht auflösbare Zeilen
  werden lokal mit Entity-ID (ohne Unique-ID-Wert) gemeldet.
- Recorder-Metadatenvertrag überprüft anhand des öffentlich zugänglichen
  HA-Core-Quelltexts am Tag `2026.12.0`: `states_meta.metadata_id`
  und `statistics_meta.id` sind Primärschlüssel; HA ändert die Textschlüssel
  `entity_id` bzw. `statistic_id`, sofern die Ziel-ID nicht existiert.
  Der neue Plan kann die reale SQLite-Datenbank optional mit `mode=ro`
  und `PRAGMA query_only=ON` auf genau diese Metadaten prüfen. Ein WAL ohne
  bereits vorhandene SHM-Datei blockiert die Live-Prüfung, damit keine neue
  Neben-Datei angelegt werden muss. Keine Messwertzeilen werden umgeschrieben.
- `tools/rq_namespace_recorder.py`: getesteter Offline-Helfer zum
  kontrollierten Umbenennen der beiden Metadata-Schlüssel in einer
  unabhängigen, SHA-verifizierten Cold-Backup-Kopie. Transaktion, Kollision,
  Source-Prüfung, Quick-Check und unveränderte Metadata-PKs. Kein produktives
  CLI und noch nicht in ein Ausführungswerkzeug integriert. Nicht zugeordnetes
  historisches State-Material blockiert. Historische Traces und Ereignisse
  bleiben historische Belege, keine aktiven Referenzen.
- Tests: 137 Unit-Tests lokal erfolgreich, einschließlich synthetischer
  Datenbank-Kopie, Transaktions-/Identitäts- und Quellzuordnungsprüfungen.

## NC3A – reale Migrationsvorschau (Host-Ausgabe 2026-12-30)

Vorgelegter Plan von Commit `c9a63cbc3998075f2a820b8e4ca761d0506d1b8a`:

| Befund | Ergebnis |
|---|---:|
| Status | BLOCKED |
| Eigene + lokale fremde Unique-IDs | 245 + 50 = 295 |
| Entity-IDs | 124 + 46 = 170 |
| Red-Queen-Geräte / Device-Identifier-Wertänderungen | 36 / 0 |
| Lokale Quelldefinitionskandidaten | 49 / 50 |
| Ungeklärte lokale Zeilen | 1 Script |
| Geplante Dateien (ursprünglicher Plan) | 48 |
| Verzeichniswechsel | 2 |
| Recorder-Zustandsmetadaten umzubenennen | 170 |
| Statistikmetadaten umzubenennen | 0 |
| Recorder-Ziel-/Doppelkollisionen | 0 |
| Produktions-Writes, Service-Aufrufe, Containerstarts | 0 |

Keine weiteren Planblocker gemeldet. Die zuvor fehlende Input-Datetime-
Definition wurde über den lokalen Helper-Store nachgewiesen. Ein lokales
historisches All-Off-Script hat weiterhin keine Definitionsfundstelle.
Exakte Entity-ID ist im privaten Host-Plan sichtbar; nicht in öffentliche
Konfiguration übernehmen. Der vom Betreiber am 2026-12-30 vorgelegte
Screenshot aus HA-Entwicklerwerkzeuge → Zustände bestätigt `unavailable`
und `restored: true`, ohne Gerätezuordnung. Zusammen mit fehlender
Definitionsfundstelle ist der historische Eintrag als stale klassifiziert.
Vorhandene Registry-Zeile **umbenennen und beibehalten** (kein Löschen,
kein neu erzeugtes Script). Nur genau die im privaten Plan/Screenshot
bestätigte Entity-ID mit `--acknowledge-stale ENTITY_ID` angeben. Keine
generelle Ausnahme für unbekannte Unique-IDs. Keine produktive Freigabe
oder Ausführung aus dem Screenshot ableiten.

Die Vorschau enthielt fälschlich drei historische .storage-Sicherungsdateien
(core.device_registry mit datiertem migration_backup-Suffix, entity_registry
und restore_state mit backup_security_cleanup-Suffix) als Änderungsziele.
Diese werden nun zusätzlich zu trace.saved_traces als historische
unveränderliche Dateien behandelt. Erwarteter aktiver Scope: **45 Dateien**,
2 Verzeichniswechsel; alle vier historischen Dateien byte-identisch erhalten.
Keine neue Produktionsausgabe hierzu vorliegend; der Cutover-Preflight
prüft die konkrete Anzahl erneut.

Recorder live query-only erfolgreich, 170 Zustands-Metadata-Schlüssel
haben vorhandene Zuordnungen; keine Statistik-Schlüssel zu ändern und
keine Kollisionen. Das ist noch kein Beleg für erfolgreiche Datenmigration.
Cold-Copy-Prüfung erneut unmittelbar vor der Migration.

### Nexus – koordinierte Fortsetzung erforderlich

Der Quellcheckout-Inventurscan hatte null Legacy-Tokens. Der tatsächliche
Produktivplan zeigt jedoch **39** Legacy-Tokens in der generierten
`nexus/nexus-control.yaml`. Sie liegen in einem lokalen Deployment-Artefakt
mit privaten Entity-Bindings, nicht im Git-Quelltemplate. Dieses Artefakt
wird im gemeinsamen Cutover mitmigriert. Die geprüften Nexus-Installer
verwenden lokal gespeicherte private Kataloge und feste Release-/Catalog-SHAs.
Eine direkte Dashboardänderung kann daher deren bisherige
Status-/Install-/Rollback-Verträge absichtlich fail-closed machen.
Keine automatische Wiederinstallation eines alten Nexus-Stands nach
dem Namespace-Cutover. Die produktive Abnahme muss Nexus mit einbeziehen.
Anschließend koordinierte Rebaselining-Fortsetzung im privaten Nexus-Projekt:
neuen lokalen Registry-Katalog erzeugen, alte private Bindings anhand des
privaten Mapping-Belegs auf neue IDs abgleichen, SHA-Baseline/Abnahme
aktualisieren. Keine produktiven Entity-IDs in Git und keine pauschale
Synchronisierung. Keine Änderung des privaten Nexus-Repositorys erfolgt
in diesem Red-Queen-Meilenstein.

## NC3B – Offline-Staging und Cutover-Runner

- `tools/rq_namespace_stage.py`: ausschließlich Copy-Staging aus einer
  bestätigten unabhängigen Cold-Backup-Kopie. Vollständiges
  Datei-/Ownership-/Mode-/SHA-Manifest, geprüfte Candidate-Package-Dateien
  (196), JSON/Store- und YAML-Parsing/Struktursignatur, gezielte Pfad-/
  Verzeichnisumbenennung, Recorder-Metadata-Transaktion, Invarianten,
  Post-Scan auf aktive Legacy-Tokens, unveränderte historische Dateien und
  Backup. Keine produktive Aktivierung durch dieses Tool.
- `tools/rq_namespace_cutover.py`: explizit freigabepflichtige lokale
  Docker-Transaktion. Prüft sauber gepinnten Git-Checkout, lokale
  PyYAML-Verfügbarkeit, HA 2026.12.0, bestehenden bind mount, Host-Netzwerk,
  keine fremden überlappenden Mounts, Live-Plan-/Recorder-Zahlen und
  Speicherplatz. Stoppt ausschließlich den vorhandenen HA-Container.
  Vollständiges Cold Backup, Kopie-Staging, prüft Original und Sicherung,
  aktiviert durch Verzeichniswechsel bei gestopptem Container.
  Behält unabhängiges Cold Backup **und** ursprüngliches HA-Verzeichnis.
  Startet denselben Container; verifiziert API, Registry-Identitäten und
  beobachtbare Setup-Fehler, Info-Startmarker ggf. REVIEW. Bei Fehler
  automatische Restore-Verzeichnisrename und Start des bisherigen HA;
  bei unvollständiger Rückkehr MANUAL_RECOVERY_REQUIRED, Original/Backup
  werden nicht gelöscht. Private Mapping-/Transaktionsbelege unter
  dem neuen Workspace, mode 0600/0700. Keine neue Docker-Instanz,
  keine PLC-/Compose-/Core-Image-Änderung.
- Lokal synthetisch getestet: 145 Unit-Tests, inklusive vollständiger
  Copy-Staging-Transaktion mit Recorder, historischen Backup-Dateien,
  doppelten YAML-Schlüsseln, expliziter Stale-Entity-Bestätigung sowie
  gemocktem erfolgreichem/fehlgeschlagenem Docker-Cutover und Rückfall.
  Keine echte HA-Laufzeit-/Hardwareabnahme. Git-Quellcode-Entwurf
  2.0.0-dev0 unverändert, kein neuer Release publiziert.

## NC4A – erster produktiver Versuch / WAL-Regression (2026-12-30)

- Host-Ausgabe für Commit `3ca4f883250499d9b2a41afd34a5fc751cee970c`:
  Live-Preflight PASS, HA kontrolliert gestoppt, Cold Backup mit 2750
  Einträgen verifiziert. Staging vor Aktivierung abgebrochen mit
  `Cold backup/copy manifest mismatch`, `CUTOVER_BLOCKED`,
  `rollback: API_RESTORED`. Keine produktive Namespace-Aktivierung.
- Ursache synthetisch exakt reproduziert: SQLite `mode=ro` auf einer
  geschlossenen WAL-Datenbank ohne Sidecars erzeugt dennoch eine leere
  WAL- und eine SHM-Datei. Der bisherige Staging-Plan öffnete die
  verifizierte Backup-Datenbank. Die tatsächliche Host-Prüfung bestätigte
  ausschließlich neu angelegte SQLite-WAL-/SHM-Sidecars; der ursprüngliche
  Manifest-Digest stimmt nach deren rein rechnerischem Ausschluss überein.
- Reparatur: keine SQLite-Verbindung zum Cold Backup mehr; Recorder-
  Integritätsprüfung, Kollisionsschutz und Migration nur auf der
  byte-verifizierten Arbeitskopie. Unveränderte strikte Manifest-
  Prüfungen und Live-/Cold-Recorder-Zählabgleich im Cutover-Runner.
- Regression vor Fix mit derselben Fehlermeldung fehlgeschlagen,
  danach 147 lokale Tests und Draft-Quellcode-Verification PASS.
- Reale Offline-Wiederholungsprüfung für Commit
  `8f32fa7ba2c4e2e1ffe8fd94bcf8d455bc5b6fed`:
  `RQ_NC4A_OFFLINE_RECHECK=PASS`, `STAGE_READY_NOT_INSTALLED`,
  2752 Backup-Einträge (2750 ursprünglich plus zwei SQLite-Sidecars),
  2403 Registry-Zeilen, 170 Entity-IDs und 295 Unique-IDs umbenannt,
  45 Dateien und zwei Verzeichnisse migriert, vier historische Dateien
  erhalten, null aktive Legacy-Referenzen im geprüften Scope,
  opaque Registry-Identitäten erhalten; Recorder: 170 Zustandsmetadaten,
  null Statistikmetadaten, Primärschlüssel erhalten, null historische
  Messzeilen geändert, quick_check PASS; Nexus-Dashboard angepasst.
  Erhaltenes Backup unverändert, temporäre Stage entfernt, null
  produktive Schreibzugriffe/Neustarts. Noch keine Produktivinstallation.
- Nächste Aktion: erneuter Cutover im bereits freigegebenen und
  unveränderten Scope mit frischem verifiziertem Cold Backup.
  Bei abweichendem Live-Preflight blockieren; keine Veröffentlichung.

## NC4B – produktive Aktivierung erfolgreich (2026-12-30)

- Ausgeführter und gepinnter Commit:
  `b9180f87e5865417805586b560e921d6f9cae65b`; systemd-Runner Exit 0,
  Status `PRODUCTION_REVIEW`. Installierter Kandidat 2.0.0-dev0,
  HA-Core-Image unverändert, HA-API PASS, keine neuen Testcontainer.
- Frisches unabhängiges Cold Backup: 2750 Einträge; Manifest SHA256
  `c50f01191685051c88bdca8bed0eaec660e4c093e24f35f0fa979496e53f85a3`.
  Erhaltene Rückfallpunkte im produktiven Workspace
  `rq-namespace-cutover-e_848v4s/config-backup` und das originale
  Konfigurationsverzeichnis `.rq-nc-original-e_848v4s` neben dem
  aktiven HA-Konfigurationsordner. Nicht löschen oder überschreiben.
- Reale Offline-Migration im zweiten Cutover: 45 Dateien, 2 Ordner,
  4 historische Dateien erhalten, 0 aktive Legacy-Referenzen im
  geprüften Scope, 2403 Registry-Zeilen, 170 Entity-IDs und 295 Unique-IDs
  umbenannt; Recorder 170 Zustandsmetadaten, 0 Statistikmetadaten,
  Primärschlüssel erhalten, 0 Messzeilen geändert, quick_check PASS.
- Nach Aktivierung: 245 Red-Queen-Entitäten, 36 Geräte, 295 betroffene
  Registry-Zeilen erhalten, 0 wiedererzeugte Legacy-Entity-IDs. Nexus-
  Dashboard mitmigriert. Das ist noch kein Beleg für alle Live-Zustände.
- `red_queen_start_marker: false`, `functional_acceptance: PENDING`,
  `public_release: NOT_PUBLISHED`. INFO-Marker nicht nachgewiesen:
  HA-Integrationseintrag und aktuelle Zustände, Betriebsfunktionen,
  Recorder-Historienanzeige und Nexus praktisch prüfen; nicht allein aus
  der Registry auf funktionsfähige Integration schließen.
- Keine erneute Installation oder alte Nexus-Installer ausführen;
  private Nexus-Rebaseline und Wiki erst nach praktischer Abnahme.
  Öffentliche Version/Freigabe bleiben separate Entscheidungen.

## NC4C – Betreiberabnahme (2026-12-30)

- Nach der Aufforderung zur praktischen Prüfung meldet der Betreiber
  „Schaut alles gut aus“ und bestätigt zusätzlich die korrekte Darstellung
  der Raffstores in der Nexus-3D-Ansicht (Screenshot mit sichtbarem
  beschattetem Fenster und Live-Lichtkennzeichnung).
- Die praktische Abnahme ist damit **betreiberberichteter Erfolg**;
  keine unabhängige Einzelprüfung aller Geräte, Historien oder
  automationsseitigen Schutzfunktionen behauptet. Der fehlende INFO-Marker
  aus NC4B bleibt als technischer Hinweis dokumentiert, nicht als
  nachgewiesener Setup-Fehler. Keine öffentliche Freigabe erteilt.
- Nächste Aktion NC5A: rein lesender Scan der laufenden produktiven
  Installation, erneute Prüfung aller alten Entity-/Unique-IDs, Stores,
  Pfade und aktiven Referenzen; Vergleich Nexus-YAML mit privatem Mapping-
  Beleg. Kein HA-Neustart, keine Servicecalls, kein DB-Open.
- Nexus: privates Repository `MasterLuke2020/weidnerhome-ha` geprüft.
  N2.7A.1-Revision `d86fa7bb2ea7748bb3b143fedfb002246b1bd89a`
  enthält in `deployment/nexus_opening_runtime.py` explizite historische
  WNHF-Anzeigenamen und einen Vor-Migration-Kataloghash. Das ist eine
  gezielte alte Review-Bindung, keine Ursache für den funktionierenden
  produktiven Nexus-Renderer. N2.7A.1-Laufzeitreview und alte Installer
  bis zur privaten Rebaseline nicht ausführen. Neue Inventur, Mapping-
  Abgleich (alte Aliase nicht blind wiederverwenden), aktive Dashboard-
  SHA-Baseline und zugehörige Installations-/Rollback-Verträge prüfen.
  Keine privaten Kataloge oder Roh-IDs in Git. Aktuelle Nexus-Projektakte
  im privaten Repository und deren Projektregeln vor Entwicklung lesen;
  Nexus-main wurde hierfür noch nicht verändert.

## NC5A – Live-Inventur nach praktischer Abnahme (2026-12-30)

- Tatsächlicher read-only Host-Bericht: `INVENTORY_ONLY`, null
  Produktionswrites, Servicecalls oder Containerstarts, keine Blocker,
  keine Review-Hinweise. 1 Red-Queen-Config-Entry, 0 Legacy-Entries.
  Alle 245 Integrationseinträge ohne Legacy-Token in Unique-ID und
  Entity-ID; 0 betroffene lokale/fremde IDs, 36 Geräte erhalten;
  keine doppelten Entity-IDs oder Registry-Keys, keine Zielkollisionen.
- Alte Integration und alter semantischer Konfigurationsordner nicht
  vorhanden; neuer Ordner und neue Integration vorhanden.
  Dashboard und Smart-Living-Stores unter `red_queen.*` vorhanden;
  alte Store-Keys nicht vorhanden. Smart-Lighting-Editor-Store auf
  beiden Seiten nicht vorhanden (war auch vor Migration nicht vorhanden).
- 536 Dateien gescannt, 0 Lesefehler, nicht trunkiert, 43 Dateien mit
  lexikalischen Legacy-Treffern (782 Vorkommen in HA-Storage, 131 im
  Red-Queen-Paket). Aus der Summenausgabe allein noch kein Nachweis,
  dass alle Treffer ausschließlich historische Dateien/Dokumente sind.
  Keine Treffer in den übrigen gescannten Dateigruppen.
- Nächste Aktion: Dateipfade datensparsam klassifizieren, historische
  Storage-Backups/Traces und Paket-Markdown-Dokumentation separat
  ausweisen, übrige Treffer prüfen; Nexus-Dashboard vor/nach Cutover,
  aktuelles Asset und installierten N2.6B-Marker gegen private Belege
  vergleichen. Nur lesend, keine Datenbank öffnen. Alte Installer
  weiterhin gesperrt bis zur Rebaseline.

## NC5B – abschließende Restreferenzen und Nexus-Baseline (2026-12-30)

- Realer Host-Beleg: 4 historische HA-Storage-Dateien (3 frühere
  Registry-/Restore-Sicherungen und trace.saved_traces), 39 Markdown-
  Dokumente im Integrationspaket (README, Entwicklungshistorie, Release-
  Notes und versionierte API-Verträge). `remaining_review_required: []`,
  Lesefehler 0, Blocker 0. **Keine unerklärten aktiven WNHF-Referenzen
  im geprüften Scope**; Registry- und Namespace-Migration abgeschlossen.
  Historische Dokumente/Sicherungen nicht rückwirkend umbenennen;
  aktive Anwender-/API-Dokumentation vor Veröffentlichung redaktionell
  prüfen. Kein DB-Zugriff im Live-Audit; Recorder-Migration durch
  erfolgreiches Cold-Staging und Betreiberabnahme belegt.
- Nexus-YAML vor Migration SHA256
  `66d70ea29aa71abf99c203685e0d6e855a6753ca2cd8c269df2d62bed601a24a`,
  aktuell SHA256
  `c3421b97151c78a0ba7c3cf6d68949b9073ab315f2f46af1277b6e867c32eff5`.
  Beide stimmen mit dem privaten Migrationsbeleg überein. Vorheriger
  Dashboardhash entspricht N2.6B. Asset SHA256
  `de14cd9db26168478c121b11cb01c897ff7c6a22b685f7ab460f5cd13346d0d5`
  unverändert zum Cold Backup und passend zum N2.6B-Marker.
  Markerphase N2.6B, `marker_rebaseline_required: true`, null
  produktive Schreibzugriffe/Neustarts. Der unveränderte historische
  Marker ist erwartungsgemäß für das neue Dashboard nicht mehr gültig.
- Nexus-Rebaseline vorzubereiten: alte Kataloge/Marker als historische
  Belege erhalten, neue private Kataloge aus aktueller Registry,
  explizite Identitätszuordnung per privatem Mapping-Beleg, neuen
  verbindlichen Installations-/Rollback-Baseline-Vertrag qualifizieren.
  Kein einfaches Überschreiben des alten Markerhashes oder Rückfall auf
  das alte Dashboard; laufendes Dashboard/Asset müssen für reine
  Kataloginventur nicht erneut installiert werden.
- Private Nexus-Projektakte auf main aktualisiert: Commit
  `a5473d40732c005c685112d1c6f968fba76089c0` (ausschließlich PROJECT_STATE.md;
  135 Pfade/Blob-Hashes aus vollständiger Kandidatenkopie verifiziert,
  229 Python-Tests inkl. Jinja und 52 Node-Tests PASS). Bestehende
  Nexus-Quellen/Installer unverändert. Nächste Aktion neue private
  Licht-/Cover-/Klima-/Öffnungskataloge lesen/erzeugen; anschließend
  Zuordnung mit lokalem Mapping-Beleg prüfen, keine Rohdaten exportieren.
- Weiterführend Wiki (Einrichtung, neue Funktionen, grafischer
  Szeneneditor, manuelle YAML-Szenenanlage), öffentliche Release-
  Qualifikation und ausdrückliche Versions-/Veröffentlichungsfreigabe
  separat. Produktiver Kandidat weiterhin 2.0.0-dev0.

## NC6A – neue private Nexus-Kataloge (2026-12-30)

- Host Checkout `a5473d40732c005c685112d1c6f968fba76089c0` vollständig:
  135 Pfade, 0 fehlende/unerwartete Dateien. 229 Python-Tests
  (223 durchgeführt PASS; 6 optionale Skips auf dem Host).
  Assistenten-Wrapper scheiterte zunächst an einer Abschlusszeile nach
  dem JSON des Beleuchtungskatalogs; Katalog-Erstellung selbst erfolgreich.
  Korrigierter Parser `JSONDecoder.raw_decode`, erneute Ausführung PASS.
- Neue private Kataloge, alle Registry-Status OK:
  - Licht, 57 Kandidaten: `53aa8a3c555bc559f02b9c11c903ddc9440355a7a3abc4b2f9cfe565eb3e070a` (nach Erstlauf wiederverwendet)
  - Cover, 19 Kandidaten/20 Modellöffnungen: `118e8b115b5b681ea038d39041dae22164a65c9702f37438e6ec2fa122766267`
  - Klima, 20 aktivierte/30 deaktivierte Kandidaten: `fff20c95644c8560c73d07a630bc284cb22b49858656fbadafc677f161467468`
  - Öffnungskontakte, 121 aktivierte/12 deaktivierte Kandidaten: `792836b692c967f45b68257b5ef0fb4387c7a6f49f94b4b879270f320f71cc60`
  - Modell-SHA unverändert `e458cfbd3d07de091cce2628345a5f363c85068fa28a189a8eee2be7be74cc0c`.
- `NEXUS_NAMESPACE_INVENTORY=PASS`, vier Kataloge READY, null
  Produktivschreibzugriffe/Servicecalls/HA-Neustarts. Neue Kataloge bleiben
  privat auf dem Host. Nächste Aktion NC6B: alte/neue Kandidaten anhand
  exakter gemappter Entity-ID und Registry-Identität (inkl. Unique-ID-
  Migration) vergleichen, Aliasverschiebungen/Metadatendrift als
  datensparsamen Beleg erfassen. Nicht anhand des Namens zuordnen und
  alte Aliase nicht blind weiterverwenden. Noch keine neuen Installer
  und keine Veränderung des aktuellen, funktionierenden Dashboards.

## NC6B – vollständiger Identitätsabgleich der Nexus-Kataloge (2026-12-30)

- Realer Host-Beleg `NEXUS_IDENTITY_REBASELINE=PASS`.
  Alle 217 Kandidaten exakt über die migrierte Entity-ID und Registry-
  Identität/Unique-ID zugeordnet: Licht 57/57 (38 Entity-IDs umbenannt),
  Cover 19/19 (17 umbenannt), Klima 20/20 (0 umbenannt), Öffnungen
  121/121 (28 umbenannt). Keine fehlenden oder zusätzlichen Aliase,
  keine Identitätsfehler, keine geprüfte Metadatendrift.
- Licht-/Cover-/Klima-Aliase und Anzeigenamen unverändert. Öffnungen:
  30 Aliasnummern geändert (alte O074–O080 → neue O097–O103,
  alte O081–O103 → neue O074–O096), 27 Anzeigenamen geändert
  (alte O081–O103 und O118–O121). Andere Aliase unverändert.
  Aliasänderungen sind reine sortierungsbedingte Katalogverschiebungen;
  keine physische Zuordnungsänderung. Keine rohen IDs exportiert,
  keine Produktivwrites oder HA-Neustarts.
- Konsequenz: private Nexus-Baseline als verifizierten neuen
  Entwicklungsvertrag festhalten. Öffnungslaufzeitreview auf neuen
  akzeptierten Katalog und remappte Alias-/Duplikat-Auswahl anpassen,
  alte Installer/Marker/Kataloge nicht umschreiben. Alter Rückfall
  bleibt gesicherter kompletter HA-Rückfall, keine alte Nexus-YAML
  gegen neue Registry aktivieren. Künftiger neuer Nexus-Installer
  muss den verifizierten neuen N2.6B-Dashboard-/Asset-Stand als
  Ausgangspunkt verwenden und separat qualifiziert/freigegeben werden.
  Keine Änderung der laufenden Visualisierung erforderlich.
- Private Nexus-main aktualisiert: `216d0a6b53dec7eb4b2dea2d1e1620eba6e5237c`,
  vollständige frische Remote-Kopie 136 Pfade/Blob-Hashes geprüft,
  230 Python-Tests inkl. Jinja und 52 Node-Tests PASS. Neuer
  `deployment/namespace_rebaseline.json` enthält nur verifizierte
  SHA-/Katalog-/Alias-Verträge, keine privaten Entity-IDs. Öffnungs-
  laufzeitreview für dieselben 61 Kandidaten remappt, 28 Aliaswechsel,
  23 erwartete neue Anzeigenamen, Duplikatvergleich angepasst.
  Neue erwartete Anzeigenamen aus bestätigtem Aliasabgleich und
  tatsächlicher Red-Queen-Display-Token-Regel abgeleitet; noch auf Host
  strikt gegen neuen Katalog zu validieren. Historische Installer nicht
  geändert, neuer N2.7-Installer noch nicht implementiert.
  Host-Bestätigung für Commit `216d0a6b53dec7eb4b2dea2d1e1620eba6e5237c`:
  vollständiger 136-Pfade-Checkout, 0 fehlend/unerwartet, 230 Tests
  (224 durchgeführt PASS, 6 optionale Skips),
  `NEXUS_OPENING_NAMESPACE_VALIDATION=PASS`. Exakte neue Auswahl/Labels
  durch lesenden Generator bestätigt; keine echte Hauszustandsvorlage
  ausgewertet, keine IDs an Chat, keine Geräteaktion/Installation.
  Eigentliche N2.7-Funktionsentwicklung im Nexus-Projekt auf neuer Baseline.
  Red-Queen-Migration selbst abgeschlossen; private Wiki-Dokumentation siehe NC7, öffentliche Release-Qualifikation und Versionsfreigabe offen.

## NC7 – Abschluss der privaten Dokumentation und Nexus-Handover (2026-12-30)

- Private Nexus-Projektakte auf main aktualisiert, Commit
  `75a7fc9535fd88d0625d382e8bb17c961e0a4ae7`, nur Dokumentation,
  vollständige frische Git-Kopie (136 Pfade/Blob-Hashes) geprüft;
  230 Python-Tests inklusive Jinja und 52 Node-Tests PASS. Host-Abnahme
  des vorherigen funktional identischen Kandidaten dokumentiert.
- Privates WeidnerHome-DokuWiki auf GitHub main aktualisiert, Commit
  `3aa9b1143d1fb954cc43b5d8fdba19f7a6dc60a6`: neun Seiten einschließlich
  Übersichtsseiten, aktuellem Namespace-Migrations-/Rückfallnachweis,
  Einrichtung, Smart Living, Beleuchtungsautomatik und ausführlicher
  Szenenpflege über grafischen Editor oder Textdateien (YAML und
  kontrollierte JSON-Store-Bearbeitung). Historische 1.2-Abnahme erhalten.
  Pfade/Funktionsverträge gegen tatsächlich installierten Commit geprüft,
  12 YAML-, 2 JSON- und 6 Bash-Beispiele syntaktisch validiert,
  keine Beispielbefehle auf Produktion ausgeführt. Alle neun Remote-
  Dateien exakt verifiziert. Lokale DokuWiki-Synchronisation am 2026-12-30 durch Betreiber-Log
  bestätigt: `[wiki-sync] Erfolgreich: 3aa9b11`, Suchindex aktualisiert,
  `main...origin/main` ohne Abweichungsanzeige, Dienst erfolgreich beendet.
  Damit ist der private Wiki-Handover abgeschlossen.
- Keine weiteren Produktivänderungen, keine HA-Neustarts, keine
  Geräteaktionen, kein neuer Testcontainer und keine öffentliche
  Veröffentlichung durch NC7. Aktuelle private Installation 2.0.0-dev0
  funktional betreiberseitig bestätigt; öffentliche Version weiterhin
  1.2.0. Öffentliche Dokumentation und allgemeine Upgrade-/Release-
  Qualifikation, endgültige Zielversion und ausdrückliche
  Veröffentlichungsfreigabe bleiben getrennte nächste Schritte.
  Nexus N2.7 ist ein eigenständiges Folgeprojekt auf der neuen Baseline.

## NC8 – öffentliche Release-Vorbereitung (2026-12-30)

- Freigabe zur Vorbereitung, keine Freigabe zur Veröffentlichung oder erneuten
  produktiven Installation. Versionsziel 2.0.0 wegen Breaking Namespace;
  präzise Kandidatenmarkierung `2.0.0-rc1` (channel release_candidate,
  phase rc, candidate rc1, candidate_status not_qualified). Produktiver
  HA bleibt 2.0.0-dev0. Public stable bleibt 1.2.0.
- Basis `a04deeb43f1f5d4e9697906cad5b8c314da2ce97`: vollständige
  GitHub-Pfad-/Blobprüfung (391 Dateien, 196 Integration), 147 Tests PASS.
  RC1 Runtime-Änderungen ausschließlich Versions-/Release-Metadaten und
  Upgrade-Diagnose-Hinweise; keine Änderung an physischer Dispatch-Logik.
- Öffentliche 2.0-Installation, Migration/Rollback, GUI-/YAML-/JSON-Szenen,
  Release Notes, aktueller Doku-Index und historische Warnhinweise erstellt.
  Generische Beispiel-IDs und keine fremden Site-Parameter; eingeschränkter
  Scope des bisherigen Docker-/SQLite-Cutovers ausdrücklich dokumentiert.
  Historische 1.2-Domain-CI nicht gegen den neuen Namespace ausführen.
- 148 synthetische Tests PASS einschließlich neuem Vollpaket-Staging des
  tatsächlichen RC-Integrationsinhalts (196 Dateien) an einer künstlichen
  Cold-Backup-/SQLite-Konfiguration. Der Test startet keinen HA-Container
  und schreibt nie produktive Daten. Alte 1.2-Tools bleiben versionsgebunden.
- `tools/build_2_0_rc.py` erstellt reproduzierbares Git-Archiv, prüft alle
  Paketpfade/Bytes gegen den Git-Commit, erzeugt SHA-256 und Receipt.
  `.github/workflows/rc-2.0.0.yml` baut nur Artefakte (kein Tag/Release,
  keine HA-Testcontainer); exakten Remote-Commit und CI-Ergebnis prüfen.
- Nächste Schritte: `docs/RED_QUEEN_2_0_RELEASE_GATE.md`. Nach exakter
  Kandidatenprüfung Entscheidung zur finalen 2.0.0-Metadaten-/Paketfreeze;
  keine neue Live-/Marketplace-Qualifikation behaupten. Vor main/Tag
  öffentlichen Baum auf private Site-Details prüfen, finale Version,
  Prüfsummen, Doku und Freigabe separat festhalten.
  Für den historischen produktiven NC4B-Cutover weiterhin ausschließlich
  den dafür freigegebenen dev0-Commit verwenden; nicht erneut auftreten
  lassen durch einen Lauf des aktualisierten RC1-Stagingtools.

## NC9 – finale 2.0.0-Release-Qualifikation (2026-12-31)

- RC1 eingefroren bei `1415bf2f234b93fb9c734fa56860ce922e3000a1`,
  397 Git-Pfade/Blobs, 196 Integrationsdateien, 148 Tests PASS;
  GitHub Static Checks, Hassfest und RC1-Paketworkflow PASS.
  Exaktes RC1-Archiv: 494416 Bytes,
  SHA-256 `cf84bb419864358b68bece58b13abeff29b6c490ac3aa104395cdb3768996c31`.
- Finale Stable-Quelldateien im getrennten Branch
  `release/2.0.0-prepared`, exakter Commit
  `649a7c76395852d5d0da507db7efa93311b7c242`, Tree
  `e4f970756a94c8c2b149a7d405ed16d12b74f3f7`.
  Alle 397 Git-Pfade, Modi und Blob-Hashes gegen lokale Kopie abgeglichen.
  Finaler Git-Commit-Objekthash unabhängig rekonstruiert und überprüft.
  Integration: 196 Dateien, VERSION = 2.0.0, channel = stable,
  phase = stable, kein RC, 74 HA-Services, technischer Namespace red_queen.
  Gegenüber produktiv abgenommenem dev0 unterscheidet sich die Integration
  nur in fünf Dateien (README, Manifest, RELEASE.json, const.py,
  release_candidate.py: Versions-/Release-Metadaten und Upgrade-Hinweise),
  keine neue physische Steuerlogik. Öffentliches PROJECT_STATE im Stable-
  Branch generisch; detaillierter Handover bleibt im Entwicklungsbranch.
- Lokale statische Prüfung und 148 synthetische Tests PASS einschließlich
  Vollpaket-Staging mit synthetischer SQLite-/Cold-Backup-Konfiguration.
  Dokumentationsbeispiele 2 YAML, 1 JSON, 2 Bash geprüft, lokale Links PASS.
  GitHub Static repository checks Run 52942548936 PASS, Hassfest
  52942549009 PASS, Stable-source qualification 52942549149 PASS.
  GitHub-Log mit 148 Tests und zwei identischen Archiv-Bauten verifiziert.
- Finales Installationsarchiv `red_queen_2.0.0.zip`: 494385 Bytes,
  SHA-256 `2685d5ff6895040e8fa9d421fe8c41356b31af89b98ddbec05b5c30f4c5ac007`.
  Zwei lokale exakte-Commit-Bauten und beide GitHub-Bauten bytegleich.
  GitHub-Workflow-Artefakt ID 18321055093 (Ablauf 2027-01-14);
  enthält ZIP, SHA256 und JSON-Receipt, aus exaktem Source reproduzierbar.
  Workflow https://github.com/MasterLuke2020/red-queen/actions/runs/52942549149.
- Release noch NICHT veröffentlicht: main unverändert
  `bac67c3f2d8650e04236cb0ee596eedd870059e3`, latest v1.2.0, kein v2.0.0-Tag.
  Kein Produktivschreiben, HA-Neustart, neue HA-Testcontainer oder
  Veröffentlichung durch NC9. Private Produktivversion bleibt 2.0.0-dev0.
  Keine neue reale HA-Laufzeitabnahme des finalen 2.0.0-Pakets/RC1 und keine
  native Marketplace-Installationsqualifikation. Praktische Abnahme
  bezieht sich auf den vorherigen dev0-Stand.
- Nächste Aktion erst nach ausdrücklicher **FREIGABE VERÖFFENTLICHUNG
  RED QUEEN 2.0.0** für den obigen exakten Commit: main auf den geprüften
  öffentlichen Baum überführen; v2.0.0 exakt auf den eingefrorenen Source-
  Commit taggen; stabile GitHub Release Notes und exakt das geprüfte
  ZIP + SHA-256 + Receipt zuordnen. Keine automatische neue Installation
  am HA-Host. Tag/Release vorher und nachher prüfen, 1.2.0 unverändert lassen.
  Da kein direktes GitHub-Release-Write-Tool vorhanden ist, bei Bedarf
  eine einmalige ausdrücklich freigegebene Veröffentlichung per eng
  auf Source-Commit, erwarteten main-Vorgänger und SHA-256 begrenztem
  GitHub-Actions-Workflow (analog v1.2.0), oder durch den Betreiber
  autorisiert. Nicht vor Freigabe erstellen/auslösen. Der Publish-Workflow
  darf keine Integrationsdateien verändern; das Tag muss auf den
  eingefrorenen Source-Commit zeigen, nicht auf den Workflow-Record-Commit.
  Anschließend Release-Nachweis in dieser Projektakte speichern.

## NC10 – Veröffentlichungsfreigabe (2026-12-31)

Betreiber hat ausdrücklich `FREIGABE VERÖFFENTLICHUNG RED QUEEN 2.0.0`
erteilt. Freigabe gilt für den eingefrorenen Stable-Source-Commit
`649a7c76395852d5d0da507db7efa93311b7c242` und das geprüfte Archiv
SHA-256 `2685d5ff6895040e8fa9d421fe8c41356b31af89b98ddbec05b5c30f4c5ac007`.
Preflight: main noch `bac67c3f2d8650e04236cb0ee596eedd870059e3`,
latest v1.2.0, kein v2.0.0-Tag. Die drei exakten Stable-CI-Runs erfolgreich.
Freigegeben ist die GitHub-Veröffentlichung, keine HA-Installation. Ein
eng begrenzter einmaliger Veröffentlichungsworkflow wird vorbereitet.
Ergebnis/Release-Nachweis: **PUBLIC_RELEASE=PASS**.

### NC10 – öffentliches Release abgeschlossen

- Veröffentlicht 2026-12-31, GitHub Release ID 505181650:
  https://github.com/MasterLuke2020/red-queen/releases/tag/v2.0.0.
  Titel Red Queen 2.0.0 – Unified Namespace, latest v2.0.0,
  draft=false, prerelease=false. Tag zeigt exakt auf
  `649a7c76395852d5d0da507db7efa93311b7c242`.
  Main `2f662854a3acc6b70f3a4ae19b645f7cd6ed578a`
  enthält zusätzlich ausschließlich den einmaligen Publish-Workflow;
  Integrationsinhalt gegen eingefrorenen Source unverändert.
  v1.2.0 bleibt als öffentliches historisches Release erhalten.
- Erster Workflow Run 52943132033 scheiterte bei der GitHub-Workflow-
  Validierung vor Jobstart (Runner-Pfade im Job-Env); kein Tag/Release
  angelegt. Korrigierter Workflow setzt temporäre Pfade im laufenden
  Job und beschränkt Retry auf den überprüften Vorgängercommit
  `fea6f190359b03dfd9b9052f5d4c33bc273c6a08`.
  Erfolgreicher Run 52943292230, alle Steps PASS, PUBLIC_RELEASE=PASS.
  Auch main-Nachlauf Static repository checks 52943292290 und Hassfest
  52943292234 erfolgreich.
  https://github.com/MasterLuke2020/red-queen/actions/runs/52943292230
- Alle drei veröffentlichten Dateien anhand GitHub-Release-API-Digests
  und Dateigrößen mit unabhängig gebauten lokalen Originalen abgeglichen:
  `red_queen_2.0.0.zip` 494385 Bytes, SHA-256
  `2685d5ff6895040e8fa9d421fe8c41356b31af89b98ddbec05b5c30f4c5ac007`;
  `red_queen_2.0.0.zip.sha256` 86 Bytes, SHA-256
  `4fde115a85ac090aff8571dbd87aa52db1df0f5ad6779cbbf3637f2811c9cba3`;
  `red_queen_2.0.0.json` 248 Bytes, SHA-256
  `aa39d4d9098de21a3e7962880001a2b79277febd8aa13b3aea102e2764e4e58d`.
  Die 2.0.0-Release-Qualifikation und Veröffentlichung sind abgeschlossen.
- Private Wiki-Statusseiten (sechs) nach Veröffentlichung aktualisiert und
  remote verifiziert: MasterLuke2020/weidnerhome-wiki main Commit
  `415bebdd6956b5a2529fa1ee0be3783eea71ed1a`. Produktiver dev0 und
  veröffentlichtes v2.0.0 klar getrennt. Lokale automatische Wiki-Synchronisation
  dieses letzten Commits noch nicht bestätigt.
- Keine Änderung am produktiven HA/PLC/Nexus durch die Veröffentlichung.
  Produktiver HA bleibt 2.0.0-dev0; separate Installation des finalen
  Stable-Pakets erfordert eigene Freigabe und ist nicht Teil dieser
  Veröffentlichung. Exakte finale Version nicht live gebootet;
  funktionale Abnahme betraf dev0. Keine neue HA-Testumgebung.
- Folgeprojekt Nexus N2.7: private Projektakte in
  MasterLuke2020/weidnerhome-ha main lesen. Neue Visualisierung von
  Öffnungskontakten auf nachweislich remappter Namespace-Baseline;
  kein erneuter Namespace-Cutover.

## Bereits ausgeführtes Cutover-Gate / historische Abnahme

1. Script-Status geprüft: Betreiber-Screenshot bestätigt `unavailable` und
   `restored: true`. Nur genau den gemeldeten Registry-Eintrag als stale
   anerkennen; Identität und Verlauf bleiben erhalten. Keine Löschung.
2. **Freigabe erteilt (2026-12-30):** Der Betreiber hat die konkrete
   Freigabeanforderung für die produktive Namespace-Migration bestätigt.
   Sie gilt ausschließlich für diesen geplanten Cutover mit den unten
   genannten Scope-Grenzen, nicht für eine öffentliche Veröffentlichung.
   Erster Versuch vor Aktivierung abgebrochen; API wiederhergestellt.
   Offline-Wiederholungsprüfung auf erhaltenem Backup PASS; erneuter
   Cutover mit WAL-korrigiertem Staging im unveränderten Umfang erfolgreich
   ausgeführt. Die Freigabe ist keine Freigabe zur Veröffentlichung.
3. Verifizierten aktuellen Branch-Commit in separatem sauberem Checkout
   materialisieren. Review vor sudo-Ausführung. Bei bestätigtem Stale
   den konkreten Entity-ID-Parameter ergänzen. Runner beabsichtigte
   Scope-Argumente: 245 RQ, 50 lokale fremde, 170 Entity-IDs, 295 Unique-IDs,
   45 Dateiänderungen, 170 Recorder-Zustandsmetadaten. Bei Abweichung
   **vor** produktivem Schreiben blockieren und prüfen.
4. `--approve-production-cutover` nur nach konkreter Freigabe.
   Transaktion per systemd-run erfolgreich ausgeführt; Exit 0,
   produktiver Review offen. Keine weitere Ausführung ohne neue Notwendigkeit.
5. API-/Registry-Review PASS; Betreiber meldet funktionalen Erfolg inkl.
   Nexus-Raffstores. Abschließenden lesenden Live-Audit und Nexus-Rebaseline
   durchführen, private Nexus-Projektakte und Wiki aktualisieren. Endgültige
   Version und Veröffentlichung bleiben separate Entscheidungen.

## Folgeschritte

| Phase | Ergebnis / Abnahmekriterien | Status |
|---|---|---|
| NC1 | Quell- und Site-Inventur, exakte Besitz-/Kollisionsanalyse, private Referenzen geprüft | Host-Inventur und lokale Fremdklassifikation erfolgt |
| NC2 | Bereinigter Integrationskandidat inkl. neuer Unique-IDs, Events, Attribute, Contract-IDs, Pfade, Stores, Beispiele und aktive Doku; aktualisierte vollständige Tests | Entwurf 2.0.0-dev0; 125 Tests PASS; keine Laufzeitabnahme |
| NC3 | Drain/stop HA, verifiziertes Cold Backup inklusive Recorder, Offline-Transformation mit unveränderlichen HA-IDs; Vorschau und geprüfte Referenzzuordnung; Nexus nur bei Bedarf; kein PLC-Code verändert | NC3B Runner bereit; NC4A WAL-Fix, 147 lokale Tests; Offline-Host-Requalifikation PASS |
| NC4 | Explizit freigegebener gemeinsamer Cutover der zusammengehörigen Kandidaten, HA-Start, Registry- und Recorder-Prüfung, sechs praktische Funktionsbereiche plus Nexus, Rückfallweg erhalten | Betreiberfreigabe erteilt; erster Cutover vor Aktivierung blockiert/API wiederhergestellt; Offline-Review PASS; erneuter Cutover Exit 0, PRODUCTION_REVIEW; praktische Abnahme betreiberberichtet erfolgreich |
| NC5 | Keine unerklärten aktiven Legacy-Tokens, öffentliche und private Doku angepasst, Veröffentlichung nur nach expliziter Freigabe | NC5A/B Registry-/Namespace-/Resttreffer-Audit PASS; Nexus-Baseline und neue Kataloge/Öffnungsreview auf Host PASS; privates Wiki auf GitHub aktualisiert und Host-Sync PASS (NC7); öffentl. Doku und finaler 2.0.0-Paketfreeze statisch/CI PASS (NC8/NC9), öffentliche Stable-Release-Veröffentlichung PASS (NC10) |

### Migrationsvertrag

- Inventarisiere vor einer Dateiänderung jede zu migrierende Identität und
  Zielkollision. Bei unklarer Zuordnung abbrechen, nicht raten.
- Quellcode, HA-Registries und Referenzen müssen als zusammengehörige
  Transaktion migriert werden. Opaque Identitäten und Registry-Zugehörigkeit
  bleiben gleich; **keine neu erzeugten Ersatz-Entitäten**.
- Die konkrete Home-Assistant-Recorder-Version und Schemas vor einem
  Offline-Verfahren prüfen. Historie nicht als erhalten melden, bevor
  Zustands-/Statistikreferenzen und die UI belegt sind. Kein blindes SQL-Replace.
- Schutzverriegelungen (Smart Living, Ruhemodus, Pause und PLC-Fallback)
  und Hardwarebindungen müssen unabhängig vom Namenswechsel erhalten bleiben.
- Migrationsdateien lokal atomar vor HA-Neustart bereitstellen, neue Pfade
  und Stores samt eingebettetem Store-Key konsistent umstellen. Mixed-State
  oder Zielkollision sind Abbruchgründe.
- Vollständige Cold-Backup-Prüfung, rollback-fähige Altversion und
  Restore-Prozedur vor Ausführung. Beim Fehler keine teilweise Migration
  im laufenden HA belassen.

