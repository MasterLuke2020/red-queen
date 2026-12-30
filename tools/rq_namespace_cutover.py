#!/usr/bin/env python3
"""Operator-approved, recoverable Red Queen namespace cutover.

This is the only production-writing entry point. It refuses to run without
explicit approval, a clean pinned checkout, matching live plan and Docker
context. The old config directory and independent cold backup are retained.
No new containers, no Compose/PLC changes, no automatic release publication.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
import re
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

try:
    from .rq_namespace_audit import audit, registry
    from .rq_namespace_plan import prepare, identity_plan, PlanError
    from .rq_namespace_stage import (stage_copy, tree_manifest, manifest_digest,
                                      checked_cp, validate_package, separate, VERSION)
except ImportError:
    from rq_namespace_audit import audit, registry
    from rq_namespace_plan import prepare, identity_plan, PlanError
    from rq_namespace_stage import (stage_copy, tree_manifest, manifest_digest,
                                     checked_cp, validate_package, separate, VERSION)

OLD_CORE = "2026.12.0"
START_MARKER = f"Red Queen {VERSION} started via config entry"
SETUP_REFUSAL = "Red Queen namespace migration required; refusing setup"


def command(args, *, timeout=60, capture=True):
    try:
        p = subprocess.run(args,capture_output=capture,text=True,timeout=timeout,check=False)
    except (OSError,subprocess.TimeoutExpired) as exc:
        raise PlanError("Local command failed or timed out") from exc
    if p.returncode:
        raise PlanError("Local command returned nonzero: "+str(args[0]))
    return p.stdout if capture else ""


def docker_context(name: str, config: Path) -> dict:
    obj=json.loads(command(["docker","inspect",name]))
    if len(obj)!=1 or obj[0].get("Name")!="/"+name:
        raise PlanError("Unexpected Docker container identity")
    c=obj[0]
    mounts=[x for x in c.get("Mounts",[]) if x.get("Destination")=="/config"]
    if len(mounts)!=1 or mounts[0].get("Type")!="bind" or Path(mounts[0].get("Source","")).resolve()!=config.resolve() or not mounts[0].get("RW"):
        raise PlanError("Docker /config bind-mount does not match the approved config directory")
    if c.get("HostConfig",{}).get("NetworkMode")!="host":
        raise PlanError("Expected known host-network HA deployment")
    if not c.get("Image") or not c.get("Id"):
        raise PlanError("Missing Docker runtime identity")
    return {"id":c["Id"],"image_id":c["Image"],"running":bool(c["State"]["Running"]),
            "restart_policy":c.get("HostConfig",{}).get("RestartPolicy"),
            "network_mode":c["HostConfig"]["NetworkMode"]}


def unchanged_context(a: dict,b: dict) -> bool:
    return all(a[k]==b[k] for k in ("id","image_id","restart_policy","network_mode"))


def other_container_mount_guard(name: str, config: Path) -> None:
    ids=command(["docker","ps","-q"]).split()
    if not ids:
        return
    for c in json.loads(command(["docker","inspect",*ids])):
        if c.get("Name")=="/"+name:
            continue
        for m in c.get("Mounts",[]):
            if m.get("Type")!="bind" or not m.get("Source"):
                continue
            if not separate(Path(m["Source"]),config):
                raise PlanError("Another running container mounts overlapping HA configuration")


def api_available(url: str) -> bool:
    # User's approved local HA endpoint; no credential and no command calls.
    try:
        with urllib.request.urlopen(url,timeout=3) as response:
            return response.status==200
    except urllib.error.HTTPError as error:
        return error.code in {401,403}
    except (OSError,ValueError):
        return False


def check_checkout(repo: Path, expected_commit: str) -> None:
    git=["git","-c","safe.directory="+str(repo),"-C",str(repo)]
    if command([*git,"rev-parse","HEAD"]).strip()!=expected_commit:
        raise PlanError("Checkout commit differs from approved commit")
    if command([*git,"status","--porcelain","--untracked-files=all"]).strip():
        raise PlanError("Checkout is not clean")


def persist_state(workspace: Path, state: dict) -> None:
    path=workspace/"transaction-state.json"
    fd,tmp=tempfile.mkstemp(prefix=".state-",dir=workspace)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as file:
            json.dump(state,file,ensure_ascii=False,indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.replace(tmp,path)
        dirfd=os.open(workspace,os.O_RDONLY)
        try:os.fsync(dirfd)
        finally:os.close(dirfd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)


def runtime_registry_check(backup: Path, config: Path) -> dict:
    old_storage,new_storage=backup/".storage",config/".storage"
    old_entries,old_entities,old_devices=[registry(old_storage,n) for n in
           ("core.config_entries","core.entity_registry","core.device_registry")]
    plan=identity_plan(old_entries,old_entities,old_devices)
    new_entities=registry(new_storage,"core.entity_registry")
    new_entries=registry(new_storage,"core.config_entries")
    new_devices=registry(new_storage,"core.device_registry")
    by_entity={row.get("entity_id"):row for row in new_entities}
    by_device={row.get("id"):row for row in new_devices}
    rq=0
    affected=0
    for old in old_entities:
        eid,uid,platform=old.get("entity_id"),old.get("unique_id"),old.get("platform")
        if not isinstance(eid,str):
            raise PlanError("Invalid old registry row")
        key=(eid.split(".",1)[0],platform,uid)
        owned=platform=="red_queen" and old.get("config_entry_id")==plan.owner
        if not (owned or eid in plan.entity_map or key in plan.unique_map):
            continue
        rq+=owned
        affected+=1
        target=plan.entity_map.get(eid,eid)
        row=by_entity.get(target)
        if row is None or row.get("unique_id")!=plan.unique_map.get(key,uid):
            raise PlanError("Runtime registry target missing or unique ID changed")
        for field in ("id","platform","config_entry_id","device_id","area_id","disabled_by"):
            if row.get(field)!=old.get(field):
                raise PlanError("Runtime registry identity/ownership altered")
    if any(old in by_entity for old in plan.entity_map):
        raise PlanError("Legacy entity IDs reappeared after startup")
    if sum(row.get("platform")=="red_queen" and row.get("config_entry_id")==plan.owner for row in new_entities)!=rq:
        raise PlanError("Red Queen entity count differs after startup")
    if sum(row.get("domain")=="red_queen" and row.get("entry_id")==plan.owner for row in new_entries)!=1:
        raise PlanError("Red Queen config entry missing after startup")
    device_count=0
    for old in old_devices:
        expected=[x for x in old.get("identifiers",[]) if len(x)==2 and x[0]=="red_queen"]
        if not expected:continue
        device_count+=1
        current=by_device.get(old.get("id"))
        if current is None or any(x not in current.get("identifiers",[]) for x in expected):
            raise PlanError("Red Queen device identity missing after startup")
    return {"red_queen_entities":rq,"red_queen_devices":device_count,
            "affected_rows_preserved":affected,"legacy_entity_ids_recreated":0}


def wait_for_ha(name: str, config: Path, api_url: str, original_context: dict, timeout: int) -> None:
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        c=docker_context(name,config)
        if not unchanged_context(original_context,c) or not c["running"]:
            raise PlanError("HA container stopped or runtime deployment changed")
        if api_available(api_url):
            return
        time.sleep(3)
    raise PlanError("HA API did not recover within the startup timeout")


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--container",default="homeassistant")
    p.add_argument("--workspace-parent",type=Path,required=True)
    p.add_argument("--expected-commit",required=True)
    p.add_argument("--expect-rq",type=int,required=True)
    p.add_argument("--expect-local",type=int,required=True)
    p.add_argument("--expect-entity-ids",type=int,required=True)
    p.add_argument("--expect-unique-ids",type=int,required=True)
    p.add_argument("--expect-files",type=int,required=True)
    p.add_argument("--expect-recorder-states",type=int,required=True)
    p.add_argument("--acknowledge-stale",action="append",default=[])
    p.add_argument("--approve-production-cutover",action="store_true")
    p.add_argument("--api-url",default="http://127.0.0.1:8123/api/")
    p.add_argument("--startup-timeout",type=int,default=300)
    a=p.parse_args()
    if not a.approve_production_cutover:
        p.error("Explicit production-cutover approval required")
    if os.geteuid()!=0:
        p.error("Run as root only after reviewing the pinned executable")
    os.umask(0o077)
    config=a.config.absolute()
    parent=a.workspace_parent.absolute()
    repo=Path(__file__).resolve().parents[1]
    package=repo/"custom_components"/"red_queen"
    workspace=None
    stopped=False
    stop_requested=False
    moved_original=False
    switched=False
    initial_context=None
    state={}
    backup=stage=original=None

    def interrupt(_signum,_frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,interrupt)

    try:
        # Everything through preflight is read-only except a later private workspace.
        if not config.is_dir() or config.is_symlink() or os.path.ismount(config):
            raise PlanError("HA configuration must be a regular non-mountpoint directory")
        if not parent.is_dir() or parent.is_symlink() or not separate(parent,config) or not separate(repo,config):
            raise PlanError("Workspace and checkout must be outside HA configuration")
        check_checkout(repo,a.expected_commit)
        validate_package(package)
        try:import yaml  # noqa:F401
        except ImportError as exc:raise PlanError("PyYAML missing on host; no outage started") from exc
        initial_context=docker_context(a.container,config)
        if not initial_context["running"] or not api_available(a.api_url):
            raise PlanError("Initial HA container/API is not available")
        if (config/".HA_VERSION").read_text().strip()!=OLD_CORE:
            raise PlanError("Unexpected HA Core version")
        other_container_mount_guard(a.container,config)
        approved=frozenset(a.acknowledge_stale)
        print("=== RED QUEEN NAMESPACE CUTOVER PREFLIGHT ===",flush=True)
        pre=prepare(config,expected_rq=a.expect_rq,expected_local=a.expect_local,
                    recorder=config/"home-assistant_v2.db",approved_stale=approved)
        if pre["status"]!="PLAN_ONLY":
            print(json.dumps({"preflight_status":pre["status"],"blockers":pre["blockers"]},ensure_ascii=False),flush=True)
            raise PlanError("Live migration plan blocked")
        if (pre["identity"]["entity_ids_total"]!=a.expect_entity_ids
                or pre["identity"]["unique_ids_total"]!=a.expect_unique_ids
                or pre["file_count"]!=a.expect_files
                or pre["recorder"]["states_metadata_to_rename"]!=a.expect_recorder_states):
            raise PlanError("Live plan counts differ from approved scope")
        # Conservatively check bytes before stopping HA. No live DB hash.
        source_bytes=0
        for base,dirs,files in os.walk(config,followlinks=False):
            for name in files:
                f=Path(base)/name
                if f.is_file() and not f.is_symlink():source_bytes+=f.stat().st_size
        reserve=1024**3
        same_fs=parent.stat().st_dev==config.parent.stat().st_dev
        if shutil.disk_usage(config.parent).free<source_bytes*(2 if same_fs else 1)+reserve:
            raise PlanError("Insufficient free space on HA configuration filesystem")
        if not same_fs and shutil.disk_usage(parent).free<source_bytes+reserve:
            raise PlanError("Insufficient free space on backup filesystem")
        workspace=Path(tempfile.mkdtemp(prefix="rq-namespace-cutover-",dir=parent))
        timestamp=workspace.name.removeprefix("rq-namespace-cutover-")
        backup=workspace/"config-backup"
        stage=config.parent/(".rq-nc-stage-"+timestamp)
        original=config.parent/(".rq-nc-original-"+timestamp)
        if stage.exists() or original.exists():
            raise PlanError("Stage/original path collision")
        state={"status":"PREFLIGHT_PASS","config":str(config),"backup":str(backup),
               "stage":str(stage),"original":str(original),"container":a.container,
               "expected_commit":a.expected_commit,"initial_context":initial_context}
        persist_state(workspace,state)
        print("PASS: live identity, Recorder metadata, approved file scope, package and Docker deployment",flush=True)
        print("Workspace:",workspace,flush=True)
        print("=== CONTROLLED HA STOP ===",flush=True)
        stop_requested=True
        command(["docker","stop","--time","60",a.container],timeout=90)
        stopped=True
        if docker_context(a.container,config)["running"]:
            raise PlanError("HA did not stop")
        state["status"]="HA_STOPPED"
        persist_state(workspace,state)
        print("=== INDEPENDENT COLD BACKUP ===",flush=True)
        original_manifest=tree_manifest(config)
        checked_cp(config,backup)
        if tree_manifest(backup)!=original_manifest or tree_manifest(config)!=original_manifest:
            raise PlanError("Cold-backup manifest mismatch")
        state["backup_manifest_sha256"]=manifest_digest(original_manifest)
        state["status"]="COLD_BACKUP_VERIFIED"
        persist_state(workspace,state)
        print("PASS: cold backup entries",len(original_manifest),flush=True)
        print("=== OFFLINE MIGRATION ON INDEPENDENT COPY ===",flush=True)
        result=stage_copy(backup,stage,package,workspace/"private-mapping.json",
             expected_rq=a.expect_rq,expected_local=a.expect_local,
             expected_entity_ids=a.expect_entity_ids,expected_unique_ids=a.expect_unique_ids,
             expected_files=a.expect_files,approved_stale=approved)
        if (result["recorder"]["states_metadata_renamed"]!=a.expect_recorder_states
                or result["recorder"]["statistics_metadata_renamed"]!=pre["recorder"]["statistics_metadata_to_rename"]):
            raise PlanError("Cold Recorder rename counts differ from reviewed preflight")
        if tree_manifest(config)!=original_manifest or tree_manifest(backup)!=original_manifest:
            raise PlanError("Original or backup changed before activation")
        state["status"]="STAGE_VERIFIED"
        state["stage_result"]=result
        persist_state(workspace,state)
        print(json.dumps(result,ensure_ascii=False),flush=True)
        print("=== ACTIVATE VERIFIED CONFIGURATION ===",flush=True)
        context=docker_context(a.container,config)
        if context["running"] or not unchanged_context(initial_context,context):
            raise PlanError("Unexpected container state before directory activation")
        other_container_mount_guard(a.container,config)
        config.rename(original)
        moved_original=True
        state["status"]="ORIGINAL_RENAMED"
        persist_state(workspace,state)
        stage.rename(config)
        switched=True
        state["status"]="NEW_CONFIG_ACTIVATED"
        persist_state(workspace,state)
        started_at=datetime.now(timezone.utc).isoformat()
        command(["docker","start",a.container])
        stopped=False
        wait_for_ha(a.container,config,a.api_url,initial_context,a.startup_timeout)
        # Registry files can be flushed after the first HTTP response.
        time.sleep(15)
        # Logs are optional and Docker may deliver HA logs on stderr.
        # A known fail-closed refusal is fatal, a missing INFO marker is REVIEW.
        try:
            log_result=subprocess.run(["docker","logs","--since",started_at,a.container],
                                      capture_output=True,text=True,timeout=20,check=False)
            logs=log_result.stdout+"\n"+log_result.stderr if log_result.returncode==0 else ""
        except (OSError,subprocess.TimeoutExpired):
            logs=""
        if re.search(r"(?im)(?:error setting up entry [^\n]* for red_queen\b|setup failed for custom integration ['\"]red_queen['\"])",logs):
            raise PlanError("Red Queen setup failure reported by current startup log")
        log_file=config/"home-assistant.log"
        if log_file.is_file():
            with log_file.open("rb") as stream:
                stream.seek(max(0,log_file.stat().st_size-2*1024*1024))
                logs+="\n"+stream.read().decode("utf-8","replace")
        if SETUP_REFUSAL in logs:
            raise PlanError("Red Queen explicitly refused setup")
        runtime=runtime_registry_check(backup,config)
        state["status"]="PRODUCTION_REVIEW"
        state["runtime_registry"]=runtime
        state["red_queen_start_marker"]=START_MARKER in logs
        state["functional_acceptance"]="PENDING"
        persist_state(workspace,state)
        print("=== FINAL RESULT ===",flush=True)
        print(json.dumps({"status":"PRODUCTION_REVIEW","api":"PASS","registry":runtime,
                          "red_queen_start_marker":state["red_queen_start_marker"],
                          "functional_acceptance":"PENDING",
                          "cold_backup":str(backup),"original_config":str(original),
                          "workspace":str(workspace),"ha_image_unchanged":True,
                          "production_version":VERSION,
                          "new_test_containers":0,"public_release":"NOT_PUBLISHED"},indent=2),flush=True)
        return 0
    except (Exception,KeyboardInterrupt) as exc:
        # Never destroy the failed stage or original. Restore by directory
        # rename only if the active directory was switched.
        reason=str(exc) if isinstance(exc,PlanError) else "Interrupted or local I/O/validation failure"
        print("BLOCKED:",reason,flush=True)
        failure={"status":"CUTOVER_BLOCKED","reason":reason,"workspace":str(workspace) if workspace else None}
        try:
            original_present=original is not None and original.is_dir()
            activated=original_present and config.is_dir() and stage is not None and not stage.exists()
            if initial_context is not None and (stop_requested or stopped or moved_original or switched or original_present):
                if switched or activated:
                    if docker_context(a.container,config)["running"]:
                        command(["docker","stop","--time","60",a.container],timeout=90)
                    failed=config.parent/(".rq-nc-failed-"+workspace.name.removeprefix("rq-namespace-cutover-"))
                    if failed.exists():raise PlanError("Failed-config retention path already exists")
                    config.rename(failed)
                    failure["failed_config"]=str(failed)
                if moved_original or original_present:
                    if config.exists() or not original.is_dir():raise PlanError("Original configuration restore path ambiguous")
                    original.rename(config)
                if not docker_context(a.container,config)["running"]:
                    command(["docker","start",a.container])
                wait_for_ha(a.container,config,a.api_url,initial_context,a.startup_timeout)
                failure["rollback"]="API_RESTORED"
            else:
                failure["rollback"]="NOT_NEEDED"
        except Exception:
            failure["rollback"]="MANUAL_RECOVERY_REQUIRED"
        if workspace is not None:
            state.update(failure)
            persist_state(workspace,state)
        print(json.dumps(failure,indent=2),flush=True)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
