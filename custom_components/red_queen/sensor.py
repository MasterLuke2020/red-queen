"""Native sensors for Red Queen."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    DATA_ENGINE,
    DOMAIN,
    EXECUTION_AUDIT_LIMIT,
    RELEASE_CHANNEL,
    RELEASE_PHASE,
    VERSION,
)
from .device import room_device_info
from .domain.cover import Cover
from .engine import RedQueenEngine
from .localization import localized
from .entity import (
    RedQueenDiagnosticEntity,
    RedQueenLightingEntity,
    RedQueenOpeningEntity,
    RedQueenSecurityEntity,
    RedQueenValidationEntity,
    RedQueenHouseEntity,
    RedQueenCapabilityEntity,
    RedQueenRuleEntity,
    RedQueenContextEntity,
    RedQueenPolicyEntity,
    RedQueenDecisionEntity,
    RedQueenExecutionEntity,
    RedQueenPlantEntity,
)


async def _async_setup_entities(
    hass: HomeAssistant,
    config: dict,
    async_add_entities: AddEntitiesCallback,
    discovery_info: dict | None = None,
) -> None:
    """Set up native Red Queen sensors."""
    engine: RedQueenEngine = hass.data[DOMAIN][DATA_ENGINE]
    async_add_entities(
        [
            RedQueenNativeLightingCountOn(hass, engine),
            RedQueenNativeLightingStatus(hass, engine),
            RedQueenNativeLightingMessage(hass, engine),
            RedQueenFrameworkVersion(hass, engine),
            RedQueenRuntimeStatus(hass, engine),
            RedQueenHealthScore(hass, engine),
            RedQueenRegistryStatus(hass, engine),
            RedQueenModuleStatus(hass, engine),
            RedQueenCapabilities(hass, engine),
            RedQueenRegistryLoadTime(hass, engine),
            RedQueenLastAction(hass, engine),
            RedQueenLastActionTime(hass, engine),
            RedQueenPerformanceSummary(hass, engine),
            RedQueenNativeOpeningsCountOpen(hass, engine),
            RedQueenNativeOpeningsStatus(hass, engine),
            RedQueenNativeOpeningsMessage(hass, engine),
            RedQueenNativeSecurityLevel(hass, engine),
            RedQueenNativeSecurityMessage(hass, engine),
            RedQueenNativeSecurityOpenings(hass, engine),
            RedQueenRegistryValidationStatus(hass, engine),
            RedQueenRegistryValidationIssues(hass, engine),
            RedQueenQualityScore(hass, engine),
            RedQueenHouseStatus(hass, engine),
            RedQueenHouseMessage(hass, engine),
            RedQueenHouseActivity(hass, engine),
            RedQueenCapabilitiesStatus(hass, engine),
            RedQueenCapabilitiesSupported(hass, engine),
            RedQueenRuleEngineStatus(hass, engine),
            RedQueenRulesLoaded(hass, engine),
            RedQueenRulesMatched(hass, engine),
            RedQueenContext(hass, engine),
            RedQueenContextMessage(hass, engine),
            RedQueenContextConfidence(hass, engine),
            RedQueenActivityScore(hass, engine),
            RedQueenAttentionScore(hass, engine),
            RedQueenPolicyMode(hass, engine),
            RedQueenPoliciesLoaded(hass, engine),
            RedQueenPolicyLastDecision(hass, engine),
            RedQueenDecisionsLoaded(hass, engine),
            RedQueenDecisionLastStatus(hass, engine),
            RedQueenDecisionLastAction(hass, engine),
            RedQueenRegistryRecoveryStatus(hass, engine),
            RedQueenExecutionLastStatus(hass, engine),
            RedQueenExecutionLastSteps(hass, engine),
            RedQueenExecutionLastTransaction(hass, engine),
            RedQueenExecutionAuditCount(hass, engine),
            RedQueenPublicExecutionLastStatus(hass, engine),
            RedQueenMultiStepPlanLastStatus(hass, engine),
            RedQueenMultiStepSimulationLastStatus(hass, engine),
            RedQueenGenericTransactionLastState(hass, engine),
            RedQueenRealStepLastState(hass, engine),
            RedQueenSequentialRoomLastState(hass, engine),
            RedQueenHouseExecutionLastState(hass, engine),
            RedQueenTransactionLockState(hass, engine),
            RedQueenTransactionQueueState(hass, engine),
            RedQueenSystemReadiness(hass, engine),
            RedQueenReleaseScope(hass, engine),
            RedQueenReleasePhase(hass, engine),
            *(
                RedQueenCoverPositionSensor(hass, engine, cover)
                for cover in sorted(
                    engine._require_house().enabled_covers,
                    key=lambda item: (item.room_id, item.name, item.object_id),
                )
                if cover.closed_percent_feedback_entity_id
            ),
            *(
                RedQueenPlantCareStatus(hass, engine, plant.object_id)
                for plant in sorted(
                    engine._require_house().enabled_plants,
                    key=lambda item: (item.room_id, item.name, item.object_id),
                )
            ),
        ],
        update_before_add=False,
    )


class RedQueenCoverPositionSensor(SensorEntity):
    """Read-only Home Assistant position sensor for one semantic cover."""

    _attr_should_poll = False
    _attr_has_entity_name = False
    _attr_icon = "mdi:blinds-horizontal"
    _attr_native_unit_of_measurement = "%"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        hass: HomeAssistant,
        engine: RedQueenEngine,
        cover: Cover,
    ) -> None:
        self.hass = hass
        self.engine = engine
        self.cover_object = cover
        slug = cover.object_id.removeprefix("cover.").replace(".", "_")
        self._attr_name = f"Red Queen {cover.name} – Position"
        self._attr_unique_id = f"red_queen_cover_position_{slug}"
        self._attr_suggested_object_id = f"red_queen_cover_position_{slug}"
        self._attr_device_info = room_device_info(engine, cover.room_id)

    async def async_added_to_hass(self) -> None:
        """Refresh whenever objective cover feedback changes."""
        await super().async_added_to_hass()

        @callback
        def async_feedback_changed(event: Event) -> None:
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_state_change_event(
                self.hass,
                set(self.cover_object.feedback_entity_ids),
                async_feedback_changed,
            )
        )

    @property
    def available(self) -> bool:
        """Expose availability only while the configured position source is usable."""
        entity_id = self.cover_object.closed_percent_feedback_entity_id
        if not self.cover_object.enabled or not entity_id:
            return False
        state = self.hass.states.get(entity_id)
        return (
            state is not None
            and state.state not in {"unknown", "unavailable"}
            and self.engine.cover_snapshot(self.cover_object.object_id).position_available
        )

    @property
    def native_value(self) -> int | None:
        """Return HA-standard position: 0 = closed, 100 = open."""
        return self.engine.cover_snapshot(self.cover_object.object_id).current_position

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose the raw PLC scale without claiming set-position support."""
        snapshot = self.engine.cover_snapshot(self.cover_object.object_id)
        return {
            "red_queen_id": self.cover_object.object_id,
            "room_id": self.cover_object.room_id,
            "source_entity_id": self.cover_object.closed_percent_feedback_entity_id,
            "closed_percent": snapshot.closed_percent,
            "position_scale": "0_closed_100_open",
            "source_scale": "0_open_100_closed",
            "read_only": True,
            "set_position_supported": False,
            "framework_version": VERSION,
        }


class RedQueenPlantCareStatus(RedQueenPlantEntity, SensorEntity):
    """Dashboard-ready care status for one semantic plant."""

    _attr_icon = "mdi:sprout"

    def __init__(
        self,
        hass: HomeAssistant,
        engine: RedQueenEngine,
        plant_id: str,
    ) -> None:
        self.plant_id = plant_id
        plant = engine._require_house().plant(plant_id)
        slug = plant_id.removeprefix("plant.").replace(".", "_")
        super().__init__(
            hass,
            engine,
            f"Red Queen {plant.name} – "
            + localized(
                hass,
                de="Pflanzenpflege",
                en="Plant care",
            ),
            f"red_queen_plant_care_{slug}",
            f"red_queen_plant_care_{slug}",
            plant.room_id,
        )

    @property
    def native_value(self) -> str:
        return self.engine.plant_care_snapshot(self.plant_id).status

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.plant_care_snapshot(self.plant_id).as_dict())
        return attrs


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Red Queen entities from a config entry."""
    await _async_setup_entities(
        hass,
        {},
        async_add_entities,
        None,
    )


async def async_setup_platform(
    hass: HomeAssistant,
    config: dict,
    async_add_entities: AddEntitiesCallback,
    discovery_info: dict | None = None,
) -> None:
    """Retain compatibility with the legacy platform loader."""
    await _async_setup_entities(
        hass,
        config,
        async_add_entities,
        discovery_info,
    )


class RedQueenNativeLightingCountOn(RedQueenLightingEntity, SensorEntity):
    """Number of enabled Red Queen light objects currently reporting on."""

    _attr_icon = "mdi:counter"
    _attr_native_unit_of_measurement = "lights"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Lighting Count On",
            "red_queen_lighting_count_on",
            "red_queen_lighting_count_on",
        )

    @property
    def native_value(self) -> int:
        return self.engine.lighting_count_on()


class RedQueenNativeLightingStatus(RedQueenLightingEntity, SensorEntity):
    """Compact native Red Queen lighting status."""

    _attr_icon = "mdi:home-lightbulb"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Lighting Status",
            "red_queen_lighting_status",
            "red_queen_lighting_status",
        )

    @property
    def native_value(self) -> str:
        return (
            "all_off"
            if self.engine.lighting_count_on() == 0
            else "lights_on"
        )


class RedQueenNativeLightingMessage(RedQueenLightingEntity, SensorEntity):
    """Human-readable native lighting status."""

    _attr_icon = "mdi:message-text"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Lighting Message",
            "red_queen_lighting_message",
            "red_queen_lighting_message",
        )

    @property
    def native_value(self) -> str:
        count = self.engine.lighting_count_on()
        if count == 0:
            return "Alle Lichter sind ausgeschaltet."
        if count == 1:
            return "1 Licht ist eingeschaltet."
        return f"{count} Lichter sind eingeschaltet."

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "lights_on": self.engine.lighting_names_on(),
                "light_ids_on": self.engine.lighting_ids_on(),
            }
        )
        return attrs


class RedQueenFrameworkVersion(RedQueenDiagnosticEntity, SensorEntity):
    """Expose the active Red Queen framework version."""

    _attr_icon = "mdi:package-variant-closed"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Framework Version",
            "red_queen_framework_version",
            "red_queen_framework_version",
        )

    @property
    def native_value(self) -> str:
        return self.engine.diagnostics_snapshot().framework_version


class RedQueenRuntimeStatus(RedQueenDiagnosticEntity, SensorEntity):
    """Expose the Red Queen runtime status."""

    _attr_icon = "mdi:engine"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Runtime Status",
            "red_queen_runtime_status",
            "red_queen_runtime_status",
        )

    @property
    def native_value(self) -> str:
        return self.engine.diagnostics_snapshot().runtime_status

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.diagnostics_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "house_id": snapshot.house_id,
                "house_name": snapshot.house_name,
                "registry_loaded_at": (
                    snapshot.registry_loaded_at.isoformat()
                    if snapshot.registry_loaded_at is not None
                    else None
                ),
            }
        )
        return attrs


class RedQueenHealthScore(RedQueenDiagnosticEntity, SensorEntity):
    """Expose the calculated framework health score."""

    _attr_icon = "mdi:heart-flash"
    _attr_native_unit_of_measurement = "%"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Health Score",
            "red_queen_health_score",
            "red_queen_health_score",
        )

    @property
    def native_value(self) -> int:
        return self.engine.diagnostics_snapshot().health_score

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.diagnostics_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "health_status": snapshot.health_status,
                "warning_count": snapshot.warning_count,
                "warnings": list(snapshot.warnings),
                "calculation": "100 minus 2 points per registry warning",
            }
        )
        return attrs


class RedQueenRegistryStatus(RedQueenDiagnosticEntity, SensorEntity):
    """Expose registry health and object counts."""

    _attr_icon = "mdi:database-check"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Registry Status",
            "red_queen_registry_status",
            "red_queen_registry_status",
        )

    @property
    def native_value(self) -> str:
        return self.engine.diagnostics_snapshot().registry_status

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.diagnostics_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "house_id": snapshot.house_id,
                "house_name": snapshot.house_name,
                "rooms": snapshot.room_count,
                "lights": snapshot.light_count,
                "openings": snapshot.opening_count,
                "covers": snapshot.cover_count,
                "cover_states": self.engine.cover_state_summary(),
                "cover_errors": [
                    item.as_dict()
                    for item in self.engine.covers_error()
                ],
                "enabled_lights": snapshot.enabled_light_count,
                "controllable_lights": snapshot.controllable_light_count,
                "warnings": list(snapshot.warnings),
                "registry_load_ms": snapshot.registry_load_ms,
                "registry_loaded_at": (
                    snapshot.registry_loaded_at.isoformat()
                    if snapshot.registry_loaded_at is not None
                    else None
                ),
            }
        )
        return attrs


class RedQueenModuleStatus(RedQueenDiagnosticEntity, SensorEntity):
    """Expose installed and running Red Queen modules."""

    _attr_icon = "mdi:view-module"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Module Status",
            "red_queen_module_status",
            "red_queen_module_status",
        )

    @property
    def native_value(self) -> int:
        snapshot = self.engine.diagnostics_snapshot()
        return sum(
            1 for module in snapshot.modules.values()
            if module.status == "running"
        )

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.diagnostics_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "module_count": len(snapshot.modules),
                "modules": snapshot.module_attributes(),
            }
        )
        return attrs


class RedQueenCapabilities(RedQueenDiagnosticEntity, SensorEntity):
    """Expose active Red Queen framework capabilities."""

    _attr_icon = "mdi:format-list-checks"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Capabilities",
            "red_queen_capabilities",
            "red_queen_capabilities",
        )

    @property
    def native_value(self) -> int:
        snapshot = self.engine.diagnostics_snapshot()
        return sum(1 for active in snapshot.capabilities.values() if active)

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.diagnostics_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "capabilities": snapshot.capabilities,
                "active": [
                    capability
                    for capability, active in snapshot.capabilities.items()
                    if active
                ],
            }
        )
        return attrs


class RedQueenRegistryLoadTime(RedQueenDiagnosticEntity, SensorEntity):
    """Expose the latest registry loading duration."""

    _attr_icon = "mdi:timer-sand"
    _attr_native_unit_of_measurement = "ms"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Registry Load Time",
            "red_queen_registry_load_time",
            "red_queen_registry_load_time",
        )

    @property
    def native_value(self) -> float | None:
        return self.engine.registry_load_ms


class RedQueenLastAction(RedQueenDiagnosticEntity, SensorEntity):
    """Expose the last measured Red Queen action."""

    _attr_icon = "mdi:play-speed"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Last Action",
            "red_queen_last_action",
            "red_queen_last_action",
        )

    @property
    def native_value(self) -> str:
        metric = self.engine.performance.last_action
        return metric.action_id if metric is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        metric = self.engine.performance.last_action
        if metric is not None:
            attrs.update(metric.as_dict())
        return attrs


class RedQueenLastActionTime(RedQueenDiagnosticEntity, SensorEntity):
    """Expose the runtime of the latest Red Queen action."""

    _attr_icon = "mdi:timer-outline"
    _attr_native_unit_of_measurement = "ms"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Last Action Time",
            "red_queen_last_action_time",
            "red_queen_last_action_time",
        )

    @property
    def native_value(self) -> float | None:
        metric = self.engine.performance.last_action
        return metric.last_ms if metric is not None else None


class RedQueenPerformanceSummary(RedQueenDiagnosticEntity, SensorEntity):
    """Expose performance metrics for all measured Red Queen actions."""

    _attr_icon = "mdi:speedometer"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Performance Summary",
            "red_queen_performance_summary",
            "red_queen_performance_summary",
        )

    @property
    def native_value(self) -> int:
        return sum(
            metric.calls
            for metric in self.engine.performance.actions.values()
        )

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "actions": self.engine.performance.as_dict(),
                "measured_action_count": len(
                    self.engine.performance.actions
                ),
            }
        )
        return attrs


class RedQueenNativeOpeningsCountOpen(RedQueenOpeningEntity, SensorEntity):
    """Expose the number of open Red Queen openings."""

    _attr_icon = "mdi:counter"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Openings Count Open",
            "red_queen_openings_count_open",
            "red_queen_openings_count_open",
        )

    @property
    def native_value(self) -> int:
        return self.engine.opening_count_open()


class RedQueenNativeOpeningsStatus(RedQueenOpeningEntity, SensorEntity):
    """Expose a compact openings status."""

    _attr_icon = "mdi:door"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Openings Status",
            "red_queen_openings_status",
            "red_queen_openings_status",
        )

    @property
    def native_value(self) -> str:
        return (
            "all_closed"
            if self.engine.opening_count_open() == 0
            else "openings_open"
        )


class RedQueenNativeOpeningsMessage(RedQueenOpeningEntity, SensorEntity):
    """Expose a human-readable openings summary."""

    _attr_icon = "mdi:message-alert-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Openings Message",
            "red_queen_openings_message",
            "red_queen_openings_message",
        )

    @property
    def native_value(self) -> str:
        """Return a short, stable HA-safe state."""
        return "closed" if self.engine.opening_count_open() == 0 else "open"

    @property
    def extra_state_attributes(self) -> dict:
        count = self.engine.opening_count_open()
        names = self.engine.opening_names_open()
        attrs = super().extra_state_attributes

        if count == 0:
            full_message = "Alle Öffnungen sind geschlossen."
        elif count == 1:
            full_message = f"1 Öffnung ist offen: {names[0]}."
        else:
            full_message = (
                f"{count} Öffnungen sind offen: {', '.join(names)}."
            )

        attrs.update(
            {
                "open_count": count,
                "openings_open": names,
                "opening_ids_open": self.engine.opening_ids_open(),
                "full_message": full_message,
            }
        )
        return attrs


class RedQueenNativeSecurityLevel(RedQueenSecurityEntity, SensorEntity):
    """Expose the objective Red Queen security level."""

    _attr_icon = "mdi:shield-home"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Security Level",
            "red_queen_security_level",
            "red_queen_security_level",
        )

    @property
    def native_value(self) -> str:
        return self.engine.security_snapshot().level

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.security_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "supported_levels": ["secure", "info", "warning", "critical"],
                "open_count": snapshot.open_count,
            }
        )
        return attrs


class RedQueenNativeSecurityMessage(RedQueenSecurityEntity, SensorEntity):
    """Expose the human-readable security summary."""

    _attr_icon = "mdi:message-alert-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Security Message",
            "red_queen_security_message",
            "red_queen_security_message",
        )

    @property
    def native_value(self) -> str:
        """Return a short, stable HA-safe security state."""
        snapshot = self.engine.security_snapshot()

        if snapshot.unavailable_count:
            return "unavailable"
        if snapshot.attention_count:
            return "attention"
        if snapshot.secure:
            return "secure"
        return "insecure"

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.security_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "level": snapshot.level,
                "secure": snapshot.secure,
                "all_access_available": snapshot.all_access_available,
                "access_attention_required": (
                    snapshot.access_attention_required
                ),
                "open_count": snapshot.open_count,
                "insecure_count": snapshot.insecure_count,
                "unavailable_count": snapshot.unavailable_count,
                "attention_count": snapshot.attention_count,
                "opening_ids": list(snapshot.opening_ids),
                "opening_names": list(snapshot.opening_names),
                "insecure_ids": list(snapshot.insecure_ids),
                "insecure_names": list(snapshot.insecure_names),
                "unavailable_ids": list(snapshot.unavailable_ids),
                "unavailable_names": list(snapshot.unavailable_names),
                "attention_ids": list(snapshot.attention_ids),
                "attention_names": list(snapshot.attention_names),
                "full_message": snapshot.message,
            }
        )
        return attrs


class RedQueenNativeSecurityOpenings(RedQueenSecurityEntity, SensorEntity):
    """Expose the number and stable IDs of security-relevant open objects."""

    _attr_icon = "mdi:format-list-bulleted"
    _attr_native_unit_of_measurement = "openings"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Security Openings",
            "red_queen_security_openings",
            "red_queen_security_openings",
        )

    @property
    def native_value(self) -> int:
        return self.engine.security_snapshot().open_count

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.security_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "opening_ids": list(snapshot.opening_ids),
                "opening_names": list(snapshot.opening_names),
            }
        )
        return attrs


class RedQueenRegistryValidationStatus(RedQueenValidationEntity, SensorEntity):
    """Expose healthy, warning, error or pending."""

    _attr_icon = "mdi:clipboard-check-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Registry Validation Status",
            "red_queen_registry_validation_status",
            "red_queen_registry_validation_status",
        )

    @property
    def native_value(self) -> str:
        report = self.engine.validation_snapshot()
        return report.status if report is not None else "pending"

    @property
    def extra_state_attributes(self) -> dict:
        """Expose a recorder-safe summary instead of the complete report."""
        attrs = super().extra_state_attributes
        report = self.engine.validation_snapshot()
        if report is not None:
            attrs.update(
                {
                    "valid": report.valid,
                    "quality_score": report.quality_score,
                    "error_count": len(report.errors),
                    "warning_count": len(report.warnings),
                    "info_count": len(report.info),
                    "duration_ms": report.duration_ms,
                    "generated_at": report.generated_at.isoformat(),
                }
            )
        return attrs


class RedQueenRegistryValidationIssues(RedQueenValidationEntity, SensorEntity):
    """Expose the number of errors and warnings."""

    _attr_icon = "mdi:alert-circle-check-outline"
    _attr_native_unit_of_measurement = "issues"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Registry Validation Issues",
            "red_queen_registry_validation_issues",
            "red_queen_registry_validation_issues",
        )

    @property
    def native_value(self) -> int:
        report = self.engine.validation_snapshot()
        if report is None:
            return 0
        return len(report.errors) + len(report.warnings)

    @property
    def extra_state_attributes(self) -> dict:
        """Expose bounded issue metadata that remains recorder-safe."""
        attrs = super().extra_state_attributes
        report = self.engine.validation_snapshot()
        if report is not None:
            sample = tuple(report.errors[:5]) + tuple(report.warnings[:5])
            attrs.update(
                {
                    "error_count": len(report.errors),
                    "warning_count": len(report.warnings),
                    "info_count": len(report.info),
                    "sample_issue_codes": [item.code for item in sample],
                    "sample_object_ids": [
                        item.object_id for item in sample if item.object_id
                    ],
                    "generated_at": report.generated_at.isoformat(),
                }
            )
        return attrs


class RedQueenQualityScore(RedQueenValidationEntity, SensorEntity):
    """Expose the validator quality score."""

    _attr_icon = "mdi:quality-high"
    _attr_native_unit_of_measurement = "%"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Quality Score",
            "red_queen_quality_score",
            "red_queen_quality_score",
        )

    @property
    def native_value(self) -> int:
        report = self.engine.validation_snapshot()
        return report.quality_score if report is not None else 0

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        report = self.engine.validation_snapshot()
        if report is not None:
            attrs.update(
                {
                    "status": report.status,
                    "error_count": len(report.errors),
                    "warning_count": len(report.warnings),
                    "calculation": (
                        "100 minus 15 points per error and "
                        "2 points per warning"
                    ),
                }
            )
        return attrs


class RedQueenHouseStatus(RedQueenHouseEntity, SensorEntity):
    """Expose the normalized overall house state."""

    _attr_icon = "mdi:home-analytics"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen House Status",
            "red_queen_house_status",
            "red_queen_house_status",
        )

    @property
    def native_value(self) -> str:
        return self.engine.house_snapshot().state.value

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.house_snapshot().as_dict())
        return attrs


class RedQueenHouseMessage(RedQueenHouseEntity, SensorEntity):
    """Expose one prioritized human-readable building message."""

    _attr_icon = "mdi:home-alert-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen House Message",
            "red_queen_house_message",
            "red_queen_house_message",
        )

    @property
    def native_value(self) -> str:
        """Return the bounded semantic house state as HA state."""
        return self.engine.house_snapshot().state.value

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.engine.house_snapshot()
        attrs = super().extra_state_attributes
        attrs.update(snapshot.as_dict())
        attrs["full_message"] = snapshot.message
        return attrs


class RedQueenHouseActivity(RedQueenHouseEntity, SensorEntity):
    """Expose the number of active visible building objects."""

    _attr_icon = "mdi:home-lightning-bolt-outline"
    _attr_native_unit_of_measurement = "objects"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen House Activity",
            "red_queen_house_activity",
            "red_queen_house_activity",
        )

    @property
    def native_value(self) -> int:
        snapshot = self.engine.house_snapshot()
        return snapshot.lights_on_count + snapshot.covers_moving_count

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.house_snapshot().as_dict())
        return attrs


class RedQueenCapabilitiesStatus(RedQueenCapabilityEntity, SensorEntity):
    """Expose the worst state across all registered capabilities."""

    _attr_icon = "mdi:puzzle-check-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Capabilities Status",
            "red_queen_capabilities_status",
            "red_queen_capabilities_status",
        )

    @property
    def native_value(self) -> str:
        snapshots = self.engine.providers.snapshots().values()
        states = {item.state.value for item in snapshots}
        for state in ("unavailable", "degraded", "healthy"):
            if state in states:
                return state
        return "unsupported"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "capabilities": self.engine.capabilities_snapshot(),
                "providers": list(self.engine.providers.provider_ids()),
            }
        )
        return attrs


class RedQueenCapabilitiesSupported(RedQueenCapabilityEntity, SensorEntity):
    """Expose the number of supported registered capabilities."""

    _attr_icon = "mdi:puzzle-outline"
    _attr_native_unit_of_measurement = "capabilities"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Capabilities Supported",
            "red_queen_capabilities_supported",
            "red_queen_capabilities_supported",
        )

    @property
    def native_value(self) -> int:
        return sum(
            1
            for item in self.engine.providers.snapshots().values()
            if item.supported
        )

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshots = self.engine.providers.snapshots()
        attrs.update(
            {
                "supported": [
                    key for key, item in snapshots.items() if item.supported
                ],
                "available": [
                    key for key, item in snapshots.items() if item.available
                ],
                "healthy": [
                    key for key, item in snapshots.items() if item.healthy
                ],
                "unsupported": [
                    key for key, item in snapshots.items()
                    if not item.supported
                ],
            }
        )
        return attrs


class RedQueenRuleEngineStatus(RedQueenRuleEntity, SensorEntity):
    """Expose the current rule-engine status."""

    _attr_icon = "mdi:state-machine"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Rule Engine Status",
            "red_queen_rule_engine_status",
            "red_queen_rule_engine_status",
        )

    @property
    def native_value(self) -> str:
        return self.engine.evaluate_rules().status

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.evaluate_rules().as_dict())
        return attrs


class RedQueenRulesLoaded(RedQueenRuleEntity, SensorEntity):
    """Expose the number of loaded declarative rules."""

    _attr_icon = "mdi:file-tree-outline"
    _attr_native_unit_of_measurement = "rules"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Rules Loaded",
            "red_queen_rules_loaded",
            "red_queen_rules_loaded",
        )

    @property
    def native_value(self) -> int:
        return len(self.engine.rule_registry.rules)

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.rule_registry.as_dict())
        return attrs


class RedQueenRulesMatched(RedQueenRuleEntity, SensorEntity):
    """Expose the number of rules matching the current facts."""

    _attr_icon = "mdi:check-decagram-outline"
    _attr_native_unit_of_measurement = "rules"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Rules Matched",
            "red_queen_rules_matched",
            "red_queen_rules_matched",
        )

    @property
    def native_value(self) -> int:
        return self.engine.evaluate_rules().matched_count

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshot = self.engine.evaluate_rules()
        attrs.update(
            {
                "status": snapshot.status,
                "winner": (
                    snapshot.winner.as_dict()
                    if snapshot.winner is not None
                    else None
                ),
                "winner_state": snapshot.winner_state,
                "matches": [item.as_dict() for item in snapshot.matches],
            }
        )
        return attrs


class RedQueenContext(RedQueenContextEntity, SensorEntity):
    """Expose the selected semantic context."""

    _attr_icon = "mdi:brain"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Context",
            "red_queen_context",
            "red_queen_context",
        )

    @property
    def native_value(self) -> str:
        return self.engine.context_snapshot().state

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshot = self.engine.context_snapshot()
        # The full context snapshot intentionally remains available through
        # red_queen.context_snapshot. A Home Assistant entity must keep recorder
        # attributes bounded; rule facts and full match payloads can exceed
        # Home Assistant's 16 KiB state-attribute limit.
        attrs.update(
            {
                "generated_at": snapshot.generated_at.isoformat(),
                "state": snapshot.state,
                "message": snapshot.message,
                "confidence": snapshot.confidence,
                "confidence_percent": snapshot.confidence_percent,
                "priority": snapshot.priority,
                "rule_id": snapshot.rule_id,
                "rule_name": snapshot.rule_name,
                "source": snapshot.source,
                "scores": snapshot.scores.as_dict(),
                "reasons": list(snapshot.reasons),
                "matched_count": snapshot.rule_snapshot.matched_count,
                "registry_warnings": list(
                    snapshot.rule_snapshot.registry_warnings
                ),
                "full_snapshot_service": "red_queen.context_snapshot",
            }
        )
        return attrs


class RedQueenContextMessage(RedQueenContextEntity, SensorEntity):
    """Expose the selected context message."""

    _attr_icon = "mdi:message-processing-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Context Message",
            "red_queen_context_message",
            "red_queen_context_message",
        )

    @property
    def native_value(self) -> str:
        """Return a bounded machine-readable HA state."""
        snapshot = self.engine.context_snapshot()
        if snapshot.state in {
            "ready",
            "activity",
            "attention",
            "error",
            "unknown",
        }:
            return snapshot.state
        return "custom"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshot = self.engine.context_snapshot()
        attrs.update(
            {
                "state": snapshot.state,
                "full_message": snapshot.message,
                "reasons": list(snapshot.reasons),
                "rule_id": snapshot.rule_id,
                "confidence_percent": snapshot.confidence_percent,
            }
        )
        return attrs


class RedQueenContextConfidence(RedQueenContextEntity, SensorEntity):
    """Expose confidence of the winning context rule."""

    _attr_icon = "mdi:percent-circle-outline"
    _attr_native_unit_of_measurement = "%"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Context Confidence",
            "red_queen_context_confidence",
            "red_queen_context_confidence",
        )

    @property
    def native_value(self) -> int:
        return self.engine.context_snapshot().confidence_percent

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshot = self.engine.context_snapshot()
        attrs.update(
            {
                "context": snapshot.state,
                "rule_id": snapshot.rule_id,
                "rule_name": snapshot.rule_name,
                "priority": snapshot.priority,
                "source": snapshot.source,
            }
        )
        return attrs


class RedQueenActivityScore(RedQueenContextEntity, SensorEntity):
    """Expose deterministic visible-activity score."""

    _attr_icon = "mdi:run-fast"
    _attr_native_unit_of_measurement = "points"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Activity Score",
            "red_queen_activity_score",
            "red_queen_activity_score",
        )

    @property
    def native_value(self) -> int:
        return self.engine.context_scores().activity

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshot = self.engine.house_snapshot()
        attrs.update(
            {
                "formula": "lights_on + covers_moving * 2",
                "lights_on": snapshot.lights_on_count,
                "covers_moving": snapshot.covers_moving_count,
            }
        )
        return attrs


class RedQueenAttentionScore(RedQueenContextEntity, SensorEntity):
    """Expose deterministic attention score."""

    _attr_icon = "mdi:alert-decagram-outline"
    _attr_native_unit_of_measurement = "points"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Attention Score",
            "red_queen_attention_score",
            "red_queen_attention_score",
        )

    @property
    def native_value(self) -> int:
        return self.engine.context_scores().attention

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        snapshot = self.engine.house_snapshot()
        attrs.update(
            {
                "formula": "openings_open * 3 + cover_errors * 5",
                "openings_open": snapshot.openings_open_count,
                "cover_errors": snapshot.covers_error_count,
            }
        )
        return attrs


class RedQueenPolicyMode(RedQueenPolicyEntity, SensorEntity):
    """Expose off, monitor or enforce."""

    _attr_icon = "mdi:shield-cog-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Policy Mode",
            "red_queen_policy_mode",
            "red_queen_policy_mode",
        )

    @property
    def native_value(self) -> str:
        return self.engine.policy_registry.mode.value

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "meaning": {
                    "off": "No policy blocks anything.",
                    "monitor": "Decisions are calculated but never block.",
                    "enforce": "Calculated decisions are effective.",
                },
                "recommended_initial_mode": "monitor",
            }
        )
        return attrs


class RedQueenPoliciesLoaded(RedQueenPolicyEntity, SensorEntity):
    """Expose number of configured policies."""

    _attr_icon = "mdi:file-document-multiple-outline"
    _attr_native_unit_of_measurement = "policies"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Policies Loaded",
            "red_queen_policies_loaded",
            "red_queen_policies_loaded",
        )

    @property
    def native_value(self) -> int:
        return len(self.engine.policy_registry.policies)

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.policy_registry.as_dict())
        return attrs


class RedQueenPolicyLastDecision(RedQueenPolicyEntity, SensorEntity):
    """Expose the effective result of the last explicit policy check."""

    _attr_icon = "mdi:shield-check-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Policy Last Decision",
            "red_queen_policy_last_decision",
            "red_queen_policy_last_decision",
        )

    @property
    def native_value(self) -> str:
        decision = self.engine.last_policy_decision
        return decision.effective.value if decision is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        decision = self.engine.last_policy_decision
        if decision is not None:
            attrs.update(decision.as_dict())
        return attrs


class RedQueenDecisionsLoaded(RedQueenDecisionEntity, SensorEntity):
    """Expose number of configured decisions."""

    _attr_icon = "mdi:source-branch"
    _attr_native_unit_of_measurement = "decisions"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Decisions Loaded",
            "red_queen_decisions_loaded",
            "red_queen_decisions_loaded",
        )

    @property
    def native_value(self) -> int:
        return len(self.engine.decision_registry.decisions)

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.decision_registry.as_dict())
        return attrs


class RedQueenDecisionLastStatus(RedQueenDecisionEntity, SensorEntity):
    """Expose last explicitly evaluated decision status."""

    _attr_icon = "mdi:account-question-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Decision Last Status",
            "red_queen_decision_last_status",
            "red_queen_decision_last_status",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_decision_result
        return result.status.value if result is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        result = self.engine.last_decision_result
        if result is not None:
            attrs.update(result.as_dict())
        return attrs


class RedQueenDecisionLastAction(RedQueenDecisionEntity, SensorEntity):
    """Expose semantic action of the last evaluated decision."""

    _attr_icon = "mdi:gesture-tap-button"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Decision Last Action",
            "red_queen_decision_last_action",
            "red_queen_decision_last_action",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_decision_result
        if result is None or result.action is None:
            return "none"
        return result.action

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        result = self.engine.last_decision_result
        if result is not None:
            attrs.update(
                {
                    "decision_id": result.decision_id,
                    "status": result.status.value,
                    "target": result.target,
                    "recommended": result.recommended,
                    "policy_allowed": result.policy_allowed,
                    "executable": result.executable,
                    "reason": result.reason,
                }
            )
        return attrs


class RedQueenRegistryRecoveryStatus(RedQueenDiagnosticEntity, SensorEntity):
    """Expose registry recovery and safe-mode status."""

    _attr_icon = "mdi:lifebuoy"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Registry Recovery Status",
            "red_queen_registry_recovery_status",
            "red_queen_registry_recovery_status",
        )

    @property
    def native_value(self) -> str:
        return self.engine.registry_recovery_report()["status"]

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(self.engine.registry_recovery_report())
        return attrs


class RedQueenExecutionLastStatus(RedQueenExecutionEntity, SensorEntity):
    """Expose status of the latest dry-run plan."""

    _attr_icon = "mdi:clipboard-play-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Execution Last Status",
            "red_queen_execution_last_status",
            "red_queen_execution_last_status",
        )

    @property
    def native_value(self) -> str:
        plan = self.engine.last_execution_plan
        return plan.status.value if plan is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        plan = self.engine.last_execution_plan
        if plan is not None:
            attrs.update(plan.as_dict())
        return attrs


class RedQueenExecutionLastSteps(RedQueenExecutionEntity, SensorEntity):
    """Expose number of steps in the latest dry-run plan."""

    _attr_icon = "mdi:format-list-numbered"
    _attr_native_unit_of_measurement = "steps"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Execution Last Steps",
            "red_queen_execution_last_steps",
            "red_queen_execution_last_steps",
        )

    @property
    def native_value(self) -> int:
        plan = self.engine.last_execution_plan
        return len(plan.steps) if plan is not None else 0

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        plan = self.engine.last_execution_plan
        if plan is not None:
            attrs.update(
                {
                    "decision_id": plan.decision_id,
                    "status": plan.status.value,
                    "active_step_count": sum(
                        1 for item in plan.steps
                        if item.valid and item.currently_active
                    ),
                    "summary": {
                        "total_objects": plan.total_object_count,
                        "active_objects": plan.active_object_count,
                        "planned_steps": len(plan.steps),
                        "skipped_objects": plan.skipped_object_count,
                        "invalid_objects": plan.invalid_object_count,
                    },
                    "optimization": {
                        "removed_steps": plan.skipped_object_count,
                        "ratio_percent": plan.optimization_ratio,
                        "optimizer_version": plan.optimizer_version,
                    },
                    "steps": [item.as_dict() for item in plan.steps],
                }
            )
        return attrs



class RedQueenExecutionLastTransaction(RedQueenExecutionEntity, SensorEntity):
    """Expose the latest active execution transaction."""

    _attr_icon = "mdi:transit-connection-variant"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Execution Last Transaction",
            "red_queen_execution_last_transaction",
            "red_queen_execution_last_transaction",
        )

    @property
    def native_value(self) -> str:
        transaction = self.engine.last_execution_transaction
        return transaction.status.value if transaction is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        transaction = self.engine.last_execution_transaction
        if transaction is not None:
            attrs.update(transaction.as_dict())
        return attrs


class RedQueenExecutionAuditCount(RedQueenExecutionEntity, SensorEntity):
    """Expose the number of in-memory audit records."""

    _attr_icon = "mdi:history"
    _attr_native_unit_of_measurement = "records"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Execution Audit Count",
            "red_queen_execution_audit_count",
            "red_queen_execution_audit_count",
        )

    @property
    def native_value(self) -> int:
        return len(self.engine.execution_audit)

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update(
            {
                "limit": EXECUTION_AUDIT_LIMIT,
                "latest": (
                    self.engine.last_execution_transaction.as_dict()
                    if self.engine.last_execution_transaction is not None
                    else None
                ),
            }
        )
        return attrs


class RedQueenPublicExecutionLastStatus(RedQueenExecutionEntity, SensorEntity):
    """Latest result from the canonical public execution entry."""

    _attr_icon = "mdi:api"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Canonical Execution Last Status",
            # Preserve the historical unique ID to reuse the existing entity.
            "red_queen_public_execution_last_status",
            "red_queen_canonical_execution_last_status",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_canonical_execution
        return str(result.get("state")) if result is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        result = self.engine.last_canonical_execution
        attrs = {
            "module": "Canonical Execution",
            "version": VERSION,
            "entry": "red_queen.execution_execute",
        }
        if result is not None:
            attrs.update(result)
        return attrs



class RedQueenMultiStepPlanLastStatus(RedQueenExecutionEntity, SensorEntity):
    """Expose the latest Stage-2.1 multi-step blueprint."""

    _attr_icon = "mdi:format-list-numbered"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Multi Step Plan Last Status",
            "red_queen_multi_step_plan_last_status",
            "red_queen_multi_step_plan_last_status",
        )

    @property
    def native_value(self) -> str:
        blueprint = self.engine.last_multi_step_blueprint
        return blueprint.status if blueprint is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        blueprint = self.engine.last_multi_step_blueprint
        if blueprint is not None:
            attrs.update(blueprint.as_dict())
        return attrs



class RedQueenMultiStepSimulationLastStatus(
    RedQueenExecutionEntity,
    SensorEntity,
):
    """Expose the latest Stage-2.2 transaction simulation."""

    _attr_icon = "mdi:timeline-check-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Multi Step Simulation Last Status",
            "red_queen_multi_step_simulation_last_status",
            "red_queen_multi_step_simulation_last_status",
        )

    @property
    def native_value(self) -> str:
        simulation = self.engine.last_multi_step_simulation
        return simulation.status.value if simulation is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        simulation = self.engine.last_multi_step_simulation
        if simulation is not None:
            attrs.update(simulation.as_dict())
        return attrs


class RedQueenGenericTransactionLastState(RedQueenExecutionEntity, SensorEntity):
    _attr_icon="mdi:state-machine"
    def __init__(self,hass:HomeAssistant,engine:RedQueenEngine)->None:
        super().__init__(hass,engine,"Red Queen Generic Transaction Last State","red_queen_generic_transaction_last_state","red_queen_generic_transaction_last_state")
    @property
    def native_value(self)->str:
        result=self.engine.last_generic_transaction
        return result.state.value if result is not None else "none"
    @property
    def extra_state_attributes(self)->dict:
        attrs=super().extra_state_attributes
        result=self.engine.last_generic_transaction
        if result is not None: attrs.update(result.as_dict())
        return attrs



class RedQueenRealStepLastState(RedQueenExecutionEntity, SensorEntity):
    """Expose the latest Stage-3.2 real-step state."""

    _attr_icon = "mdi:play-circle-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Real Step Last State",
            "red_queen_real_step_last_state",
            "red_queen_real_step_last_state",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_real_step_result
        return result.state.value if result is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        result = self.engine.last_real_step_result
        if result is not None:
            attrs.update(result.as_dict())
        return attrs



class RedQueenSequentialRoomLastState(RedQueenExecutionEntity, SensorEntity):
    """Expose the latest Stage-3.3 sequential room state."""

    _attr_icon = "mdi:format-list-checks"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Sequential Room Last State",
            "red_queen_sequential_room_last_state",
            "red_queen_sequential_room_last_state",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_sequential_room_result
        return result.state.value if result is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        result = self.engine.last_sequential_room_result
        if result is not None:
            attrs.update(result.as_dict())
        return attrs



class RedQueenHouseExecutionLastState(RedQueenExecutionEntity, SensorEntity):
    """Expose the latest Stage-3.4 house execution state."""

    _attr_icon = "mdi:home-lightbulb-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen House Execution Last State",
            "red_queen_house_execution_last_state",
            "red_queen_house_execution_last_state",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_house_execution_result
        return result.state.value if result is not None else "none"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        result = self.engine.last_house_execution_result
        if result is not None:
            attrs.update(result.as_dict())
        return attrs



class RedQueenTransactionLockState(RedQueenExecutionEntity, SensorEntity):
    """Expose the central Transaction Lock Manager state."""

    _attr_icon = "mdi:lock-check-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Transaction Lock State",
            "red_queen_transaction_lock_state",
            "red_queen_transaction_lock_state",
        )

    @property
    def native_value(self) -> str:
        manager = self.engine.transaction_lock_manager
        return "locked" if manager._locks else "unlocked"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update({
            "active_lock_count": len(
                self.engine.transaction_lock_manager._locks
            ),
            "last_lock_decision": (
                self.engine.last_lock_decision.as_dict()
                if self.engine.last_lock_decision is not None
                else None
            ),
        })
        return attrs



class RedQueenTransactionQueueState(RedQueenExecutionEntity, SensorEntity):
    """Expose current scheduler queue length."""

    _attr_icon = "mdi:format-list-numbered"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Transaction Queue State",
            "red_queen_transaction_queue_state",
            "red_queen_transaction_queue_state",
        )

    @property
    def native_value(self) -> int:
        return len(self.engine.transaction_lock_manager._queue)

    @property
    def extra_state_attributes(self) -> dict:
        attrs = super().extra_state_attributes
        attrs.update({
            "queue_count": len(
                self.engine.transaction_lock_manager._queue
            ),
            "active_lock_count": len(
                self.engine.transaction_lock_manager._locks
            ),
            "last_lock_decision": (
                self.engine.last_lock_decision.as_dict()
                if self.engine.last_lock_decision is not None
                else None
            ),
        })
        return attrs



class RedQueenSystemReadiness(RedQueenExecutionEntity, SensorEntity):
    """Expose the latest aggregated runtime-readiness result."""

    _attr_icon = "mdi:check-decagram-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen System Readiness",
            # Keep the historical unique ID so existing entity-registry entries
            # migrate without creating a duplicate entity.
            "red_queen_system_alpha_readiness",
            "red_queen_system_readiness",
        )

    @property
    def native_value(self) -> str:
        result = self.engine.last_system_status
        if result is None:
            return "unknown"
        return "ready" if result.runtime_ready else "not_ready"

    @property
    def extra_state_attributes(self) -> dict:
        attrs = {"module": "Release Diagnostics", "version": VERSION}
        result = self.engine.last_system_status
        if result is not None:
            attrs.update(result.as_dict())
        return attrs



class RedQueenReleaseScope(RedQueenExecutionEntity, SensorEntity):
    """Expose the active framework release channel."""

    _attr_icon = "mdi:package-variant-closed-check"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Release Scope",
            "red_queen_release_scope",
            "red_queen_release_scope",
        )

    @property
    def native_value(self) -> str:
        return RELEASE_CHANNEL

    @property
    def extra_state_attributes(self) -> dict:
        attrs = {"module": "Release Diagnostics", "version": VERSION}
        result = (
            self.engine.last_release_scope
            or self.engine.release_scope_snapshot()
        )
        attrs.update(result)
        return attrs



class RedQueenReleasePhase(RedQueenExecutionEntity, SensorEntity):
    """Expose the current framework release-preparation phase."""

    _attr_icon = "mdi:rocket-launch-outline"

    def __init__(self, hass: HomeAssistant, engine: RedQueenEngine) -> None:
        super().__init__(
            hass,
            engine,
            "Red Queen Release Phase",
            # Keep the historical unique ID so existing entity-registry entries
            # are reused while the user-facing entity is renamed.
            "red_queen_alpha_release_candidate",
            "red_queen_release_phase",
        )

    @property
    def native_value(self) -> str:
        return RELEASE_PHASE

    @property
    def extra_state_attributes(self) -> dict:
        attrs = {"module": "Release Diagnostics", "version": VERSION}
        result = (
            self.engine.last_release_info
            or self.engine.release_info_snapshot()
        )
        attrs.update(result)
        return attrs
