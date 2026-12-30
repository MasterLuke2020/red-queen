"""Red Queen house domain object."""

from __future__ import annotations

from dataclasses import dataclass

from .cover import Cover
from .light import Light
from .opening import Opening
from .plant import Plant
from .room import Room


@dataclass(slots=True)
class House:
    """Platform-independent representation of a building."""

    object_id: str
    name: str
    rooms: dict[str, Room]
    lights: dict[str, Light]
    openings: dict[str, Opening]
    covers: dict[str, Cover]
    plants: dict[str, Plant]

    def room(self, room_id: str) -> Room:
        """Return a room by stable Red Queen ID."""
        try:
            return self.rooms[room_id]
        except KeyError as err:
            raise KeyError(f"Unknown Red Queen room id: {room_id}") from err

    def light(self, light_id: str) -> Light:
        """Return a light by stable Red Queen ID."""
        try:
            return self.lights[light_id]
        except KeyError as err:
            raise KeyError(f"Unknown Red Queen light id: {light_id}") from err

    def object(self, object_id: str) -> Room | Light:
        """Return any currently supported Red Queen object by stable ID."""
        if object_id in self.rooms:
            return self.rooms[object_id]
        if object_id in self.lights:
            return self.lights[object_id]
        if object_id in self.openings:
            return self.openings[object_id]
        if object_id in self.covers:
            return self.covers[object_id]
        if object_id in self.plants:
            return self.plants[object_id]
        raise KeyError(f"Unknown Red Queen object id: {object_id}")

    def list_rooms(self) -> list[dict]:
        """Return all rooms in stable order."""
        return [
            room.as_dict()
            for room in sorted(
                self.rooms.values(),
                key=lambda item: (
                    item.numeric_id if item.numeric_id is not None else 999999,
                    item.object_id,
                ),
            )
        ]

    def cover(self, cover_id: str) -> Cover:
        try:
            return self.covers[cover_id]
        except KeyError as err:
            raise KeyError(f"Unknown Red Queen cover id: {cover_id}") from err

    def list_covers(self) -> list[dict]:
        return [cover.as_dict() for cover in sorted(self.covers.values(), key=lambda item: (item.room_id, item.object_id))]

    def opening(self, opening_id: str) -> Opening:
        """Return an opening by stable Red Queen ID."""
        try:
            return self.openings[opening_id]
        except KeyError as err:
            raise KeyError(f"Unknown Red Queen opening id: {opening_id}") from err

    def list_openings(self) -> list[dict]:
        """Return all openings in stable order."""
        return [
            opening.as_dict()
            for opening in sorted(
                self.openings.values(),
                key=lambda item: (item.room_id, item.object_id),
            )
        ]

    def list_lights(self) -> list[dict]:
        """Return all lights in stable order."""
        return [
            light.as_dict()
            for light in sorted(
                self.lights.values(),
                key=lambda item: (item.room_id, item.object_id),
            )
        ]

    def plant(self, plant_id: str) -> Plant:
        """Return a plant by stable Red Queen ID."""
        try:
            return self.plants[plant_id]
        except KeyError as err:
            raise KeyError(f"Unknown Red Queen plant id: {plant_id}") from err

    def list_plants(self) -> list[dict]:
        """Return all plants in stable room/name order."""
        return [
            plant.as_dict()
            for plant in sorted(
                self.plants.values(),
                key=lambda item: (item.room_id, item.name, item.object_id),
            )
        ]

    @property
    def enabled_plants(self) -> tuple[Plant, ...]:
        return tuple(plant for plant in self.plants.values() if plant.enabled)

    @property
    def enabled_covers(self) -> tuple[Cover, ...]:
        return tuple(cover for cover in self.covers.values() if cover.enabled)

    @property
    def enabled_openings(self) -> tuple[Opening, ...]:
        """Return all enabled opening objects."""
        return tuple(
            opening for opening in self.openings.values() if opening.enabled
        )

    @property
    def enabled_lights(self) -> tuple[Light, ...]:
        """Return all enabled light objects."""
        return tuple(light for light in self.lights.values() if light.enabled)

    @property
    def controllable_lights(self) -> tuple[Light, ...]:
        """Return all safely controllable light objects."""
        return tuple(
            light for light in self.lights.values() if light.controllable
        )
