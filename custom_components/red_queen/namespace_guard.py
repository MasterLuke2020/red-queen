"""Fail closed before creating runtime state if existing registry identity is incompatible."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from .const import DOMAIN


def namespace_ready(entries: Iterable[Any], entry_id: str) -> bool:
    """An existing Red Queen registry must already use the new unique-ID contract.

    A fresh install has no existing rows. The migration itself is intentionally
    not performed on startup: doing so would split persistent data ownership.
    """
    for row in entries:
        platform = getattr(row, "platform", None)
        owner = getattr(row, "config_entry_id", None)
        if platform != DOMAIN and owner != entry_id:
            continue
        if platform != DOMAIN or owner != entry_id:
            return False
        uid = getattr(row, "unique_id", None)
        if not isinstance(uid, str) or not uid.startswith(DOMAIN + "_"):
            return False
    return True
