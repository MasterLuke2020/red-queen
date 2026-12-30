#!/usr/bin/env bash
# Red Queen 2.0.0-dev0: GitHub CI-only isolated Home Assistant smoke.
# Completely synthetic empty registries; no PLC, Sonos, tokens or production data.
set -Eeuo pipefail
umask 077

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="ghcr.io/home-assistant/home-assistant:2026.9.2"
NAME="rq11-ci-smoke-$$"
WORKDIR="$(mktemp -d /tmp/redqueen11-ci.XXXXXXXX)"
STAGE_STARTED=0

cleanup() {
  if [[ "$STAGE_STARTED" == 1 ]]; then
    docker rm -f "$NAME" >/dev/null 2>&1 || true
  fi
  if [[ -n "$WORKDIR" && "$WORKDIR" == /tmp/redqueen11-ci.* ]]; then
    sudo rm -rf -- "$WORKDIR" || true
  fi
}
trap cleanup EXIT

mkdir -p "$WORKDIR/config/custom_components" "$WORKDIR/config/red_queen/house/registry"
cp -a "$ROOT/custom_components/red_queen" "$WORKDIR/config/custom_components/red_queen"
# Execute native Configurator step definitions against the real HA selector APIs.
cp "$ROOT/tools/rq12_ci_editor_flow.py" "$WORKDIR/config/rq12_ci_editor_flow.py"
cp "$ROOT/tools/rq12_ci_scheduler_flow.py" "$WORKDIR/config/rq12_ci_scheduler_flow.py"
cp "$ROOT/tools/rq12_ci_semantic_lights.py" "$WORKDIR/config/rq12_ci_semantic_lights.py"
cat > "$WORKDIR/config/configuration.yaml" <<'YAML'
homeassistant:
  name: Red Queen CI Smoke
  time_zone: Europe/Vienna
http: {}
frontend: {}
lovelace: {}
red_queen: {}
logger:
  default: warning
  logs:
    custom_components.red_queen: info
YAML
cat > "$WORKDIR/config/red_queen/house/registry/rooms.yaml" <<'YAML'
building:
  id: house
  name: CI Test House
rooms: []
YAML
printf 'lights: []\n' > "$WORKDIR/config/red_queen/house/registry/lights.yaml"
printf 'covers: []\n' > "$WORKDIR/config/red_queen/house/registry/covers.yaml"
printf 'openings: []\n' > "$WORKDIR/config/red_queen/house/registry/openings.yaml"
printf 'plants: []\n' > "$WORKDIR/config/red_queen/house/registry/plants.yaml"

sudo chown -R 0:0 "$WORKDIR/config"
sudo chmod 0700 "$WORKDIR/config"
echo "Starting Home Assistant 2026.9.2 with synthetic registry; network NONE"
docker run -d --name "$NAME" --pull always \
  --user 0:0 --network none --restart no \
  --memory 1536m --cpus 2 \
  --security-opt no-new-privileges --cap-drop ALL \
  --volume "$WORKDIR/config:/config:rw" \
  "$IMAGE" >/dev/null
STAGE_STARTED=1
STARTED=0
for _attempt in $(seq 1 100); do
  LOGS="$(docker logs "$NAME" 2>&1 || true)"
  if grep -Fq 'Red Queen 2.0.0-dev0 started via config entry' <<< "$LOGS"; then
    STARTED=1
    break
  fi
  if [[ -f "$WORKDIR/config/home-assistant.log" ]] &&
     sudo grep -Fq 'Red Queen 2.0.0-dev0 started via config entry' \
       "$WORKDIR/config/home-assistant.log"; then
    STARTED=1
    break
  fi
  if [[ "$(docker inspect -f '{{.State.Running}}' "$NAME")" != "true" ]]; then
    break
  fi
  sleep 2
done
if [[ "$STARTED" != 1 ]]; then
  echo "Red Queen 1.2 did not initialize" >&2
  docker logs "$NAME" 2>&1 | tail -n 120 >&2 || true
  if [[ -f "$WORKDIR/config/home-assistant.log" ]]; then
    sudo tail -n 120 "$WORKDIR/config/home-assistant.log" >&2 || true
  fi
  exit 1
fi
echo "Exercising Smart Lighting GUI dialogs with installed HA selector types"
docker exec -e PYTHONPATH=/config "$NAME" \
  python3 /config/rq12_ci_editor_flow.py
echo "Exercising synthetic Red Queen sunset/time/state events and safety policies"
docker exec -e PYTHONPATH=/config "$NAME" \
  python3 /config/rq12_ci_scheduler_flow.py
echo "Checking canonical Red Queen on/off source mapping and dispatch"
docker exec -e PYTHONPATH=/config "$NAME" \
  python3 /config/rq12_ci_semantic_lights.py
sleep 8
docker stop -t 20 "$NAME" >/dev/null
docker rm "$NAME" >/dev/null
STAGE_STARTED=0
sudo chown -R "$(id -u):$(id -g)" "$WORKDIR/config"
python3 - "$WORKDIR/config" <<'PY'
import json
from pathlib import Path
import sys

config = Path(sys.argv[1])
manifest = json.loads(
    (config / "custom_components/red_queen/manifest.json").read_text(encoding="utf-8")
)
assert manifest["version"] == "2.0.0-dev0", manifest["version"]
registry_path = config / ".storage/core.entity_registry"
assert registry_path.is_file(), "CI entity registry was not persisted"
registered = json.loads(registry_path.read_text(encoding="utf-8"))
entities = registered["data"]["entities"]
unique = {
    entity.get("unique_id") for entity in entities
    if entity.get("platform") == "red_queen"
}
required = {
    "red_queen_smart_living_house_mode",
    "red_queen_smart_message_text",
    "red_queen_smart_message_profile",
    "red_queen_smart_message_priority",
    "red_queen_smart_message_send",
}
missing = sorted(required - unique)
dupes = [
    e.get("entity_id") for e in entities
    if e.get("platform") == "red_queen"
    and str(e.get("unique_id", "")).startswith("red_queen_rgbw_")
]
assert not missing, f"Missing Smart Living entities: {missing}"
assert not dupes, f"Duplicate native RGBW entities: {dupes}"
print("PASS: isolated synthetic HA 2026.9.2 started Red Queen 2.0.0-dev0")
print("PASS: all 5 Smart Living entities were registered")
print("PASS: zero duplicate RGBW proxies")
print("PASS: no network, live data or hardware available")
PY

echo "Verifying read-only exterior lighting inventory against isolated HA registry"
python3 "$ROOT/tools/rq12_readonly_light_inventory.py" \
  --config "$WORKDIR/config" > "$WORKDIR/rq12_inventory_result.txt"
grep -Fq 'RED QUEEN 1.2' "$WORKDIR/rq12_inventory_result.txt"
echo "PASS: read-only live-registry inventory parsing"
