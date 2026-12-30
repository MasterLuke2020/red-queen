# Red Queen – Namespace Cleanup – Projektakte / Chat-Handover

**Stand:** 2026-12-30
**Arbeitsbranch:** `namespace-cleanup` (nicht produktiv, nicht veröffentlichen)
**Meilenstein:** NC1 – lesende Namespace-Inventur bereit; tatsächliche Site-Inventur ausständig.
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

Die nächste Versionsnummer ist nicht festgelegt. Eine fertige Version muss
einen unterscheidbaren Release-Stand erhalten; keine Änderung des bereits
veröffentlichten 1.2.0-Tags. Ein bloßes Upgrade der Integrationsdateien ohne
gleichzeitige persistente Datenmigration ist für diese Änderung nicht zulässig.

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
- Bestehende 1.2.0-Integration und veröffentlichter Stand zurzeit unverändert;
  noch keine bereinigte Laufzeitversion erstellt.
- NC1-Tool: `tools/rq_namespace_audit.py`, ausschließlich lesend; 11 neue
  synthetische Tests, insgesamt 119 Unit-Tests lokal erfolgreich.
- NC1-Scanner: meldet Anzahl und relative Pfade, keine Registry-Werte oder
  Entity-ID-Mappings. Prüft Besitz, Zielkollisionen bei Entity-/Unique-IDs,
  Device-Identifier, alte/neue Datenpfade und Stores. Unterscheidet HA/YAML,
  .storage, Frontend, Integration und optional Nexus-Checkout.
  DB wird nicht geöffnet. Live-Lesen ist kein transaktionaler Snapshot;
  Symlinks, sensible Dateien, große oder dynamische Quellen können nicht
  vollständig inventarisiert werden. Externe Verbraucher benötigen Review.

## Nächster Schritt – NC1 Host-Inventur

Ein Checkout **des verifizierten Branch-Commits** außerhalb des produktiven
HA-Verzeichnisses; danach:

```bash
sudo python3 -B tools/rq_namespace_audit.py \
  --config /pfad/zur/ha/config \
  --nexus /pfad/zum/lokalen/nexus-checkout \
  --summary
```

Der explizite Nexus-Pfad ist optional. Bei Bedarf separat eine ausführliche
Dateiliste lokal speichern (ohne `--summary`); keine rohe Konfiguration
einchecken. `INVENTORY_ONLY` heißt Bestandsaufnahme abgeschlossen, keine
Installationsfreigabe. Bei `BLOCKED` Besitz/Kollisionen prüfen und auflösen.
Unlesbare Dateien und ausstehende externe Referenzen separat verifizieren.
Host-Ausgabe ist offen, keine produktiven Schreibvorgänge nachgewiesen oder
durch dieses Entwicklungswerkzeug beabsichtigt.

## Folgeschritte

| Phase | Ergebnis / Abnahmekriterien | Status |
|---|---|---|
| NC1 | Quell- und Site-Inventur, exakte Besitz-/Kollisionsanalyse, private Referenzen geprüft | Tool bereit; Host-Ausgabe offen |
| NC2 | Bereinigter Integrationskandidat inkl. neuer Unique-IDs, Events, Attribute, Contract-IDs, Pfade, Stores, Beispiele und aktive Doku; aktualisierte vollständige Tests | offen |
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

