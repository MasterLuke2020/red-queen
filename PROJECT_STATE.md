# Red Queen – Namespace Cleanup – Projektakte / Chat-Handover

**Stand:** 2026-12-30
**Arbeitsbranch:** `namespace-cleanup` (nicht produktiv, nicht veröffentlichen)
**Meilenstein:** NC2A – Quellcode-Entwurfsstand 2.0.0-dev0 lokal statisch/testqualifiziert; NC1 Host-Inventur abgeschlossen, Fremdentitätsklassifikation offen. Keine Installationsfreigabe.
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

## Nächster Schritt – NC1.1 Fremdentitätsklassifikation (read-only)

`tools/rq_namespace_foreign.py` gruppiert die Fremdentitäten nach Plattform
und Config-Entry-Domain. Prüft die hypothetischen Zielkollisionen auch
unter Einbeziehung der Fremdentitäten; meldet lexikalische Unique-ID-Treffer
in lokalen YAML-Quellen. Keine Registry-Werte oder Rohkonfiguration werden
ausgegeben. Eine lexikalische Übereinstimmung ist keine Besitzbestätigung.

Auf dem Server den **verifizierten Branch-Commit** separat auschecken:

```bash
sudo python3 -B tools/rq_namespace_foreign.py --config /pfad/zur/ha/config --summary
```

Die detaillierte Ausgabe ohne `--summary` beinhaltet relative Quellen und
kann lokal gespeichert werden. Host-Befund noch offen. Nach Eingang
entscheiden, welche fremden Unique-IDs in lokaler YAML definiert sind,
welche von einer Integration/einem Gerät geliefert werden und welche
sicher nur als Entity-ID umbenannt werden können. Nutzerziel bleibt die
vollständige Bereinigung; kein eigenmächtiges Überschreiben eines
Provider-Identifikators.

Parallel NC3: auf Basis der endgültigen Besitzzuordnung die offline
Migrationsfunktion, referenzgenaue Transformation, Recorder-Plan und
vollständige Rückfallprüfung herstellen. Nicht direkt auf Produktion
anwenden und keine in-place HA-/HACS-Installation des Entwurfs.

## Folgeschritte

| Phase | Ergebnis / Abnahmekriterien | Status |
|---|---|---|
| NC1 | Quell- und Site-Inventur, exakte Besitz-/Kollisionsanalyse, private Referenzen geprüft | Hauptinventur erfolgt; Fremdklassifikation offen |
| NC2 | Bereinigter Integrationskandidat inkl. neuer Unique-IDs, Events, Attribute, Contract-IDs, Pfade, Stores, Beispiele und aktive Doku; aktualisierte vollständige Tests | Entwurf 2.0.0-dev0; 125 Tests PASS; keine Laufzeitabnahme |
| NC3 | Drain/stop HA, verifiziertes Cold Backup inklusive Recorder, Offline-Transformation mit unveränderlichen HA-IDs; Vorschau und geprüfte Referenzzuordnung; Nexus-Änderungen in privatem Repo; kein PLC-Code verändert | offen |
| NC4 | Explizit freigegebener gemeinsamer Cutover der zusammengehörigen Kandidaten, HA-Start, Registry- und Recorder-Prüfung, sechs praktische Funktionsbereiche plus Nexus, Rückfallweg erhalten | offen |
| NC5 | Keine unerklärten aktiven Legacy-Tokens, öffentliche und private Doku angepasst, Veröffentlichung nur nach expliziter Freigabe | offen |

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

