# Red Queen – Dokumentation 2.0

**Red Queen 2.0.0** erst nach Veröffentlichung des passenden GitHub-Releases
verwenden. Bis dahin bleibt 1.2.0 die veröffentlichte stabile Version. Bei 2.0 werden auch Entity-IDs, Unique-IDs,
Konfigurationspfade und Speicher-Schlüssel auf den einheitlichen
Namensraum `red_queen` umgestellt. Die HA-Integrationsdomain selbst ist
bereits seit 1.2 unverändert.

- [Einrichtung und Installation](INSTALLATION.md)
- [Migration von 1.2.0 auf 2.0, Sicherung und Rückfall](RED_QUEEN_2_0_UPGRADE.md)
- [Smart Lighting: Szenen im grafischen Editor, YAML oder JSON](RED_QUEEN_2_0_SMART_LIGHTING.md)
- [Release Notes](RELEASE_NOTES_2.0.0.md)

**Wichtig:** Bestehende Installationen nicht einfach über HACS/Marketplace
aktualisieren. Eine vollständige Offline-Migration und geprüfte
Rückfallsicherung sind erforderlich; die eigenen Referenzen und
Fremdsysteme müssen geprüft werden. Historische Anleitungen sind nur für
ihren jeweiligen Versionsstand gültig.

Für Szenen im HA-Menü **Einstellungen → Geräte & Dienste → Red Queen →
Konfigurieren → Smart Lighting → Lichtszenen verwalten** wählen. Die
YAML-Datei liegt unter `/config/red_queen/smart_living.yaml`. Sobald der
Editor erstmals gespeichert hat, haben dessen Szenen und Automatikregeln
im Store Vorrang. Die YAML bleibt unverändert. Den Store niemals bei
laufendem HA direkt editieren. Die verlinkte ausführliche Anleitung
enthält vollständige Beispiele und die Schutzbedingungen.
