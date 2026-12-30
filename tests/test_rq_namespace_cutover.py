"""Mocked Docker lifecycle orchestration; no real Docker invocation."""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import rq_namespace_cutover as cutover
from tools.rq_namespace_plan import PlanError


class OrchestrationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.config=self.root/"ha"/"config"
        self.config.mkdir(parents=True)
        self.parent=self.root/"workspace"
        self.parent.mkdir()
        (self.config/".HA_VERSION").write_text("2026.12.0\n")
        (self.config/"sentinel").write_text("OLD")
        self.running=True
        self.commands=[]
        self.original_signal=signal.getsignal(signal.SIGTERM)
        self.original_umask=os.umask(0o022)
        self.addCleanup(signal.signal,signal.SIGTERM,self.original_signal)
        self.addCleanup(os.umask,self.original_umask)

    def context(self,*args):
        return {"id":"fixed","image_id":"image","restart_policy":{"Name":"unless-stopped"},
                "network_mode":"host","running":self.running}

    def command(self,args,**kwargs):
        self.commands.append(args)
        if args[:2]==["docker","stop"]:self.running=False
        if args[:2]==["docker","start"]:self.running=True
        return ""

    def fake_stage(self,backup,stage,package,receipt,**kwargs):
        shutil.copytree(backup,stage)
        (stage/"sentinel").write_text("NEW")
        receipt.write_text("{}")
        return {"status":"STAGE_READY_NOT_INSTALLED",
                "recorder":{"states_metadata_renamed":170,"statistics_metadata_renamed":0}}

    def invoke(self,*,fail_runtime=False,fail_stop=False,approve=True):
        args=["cutover","--config",str(self.config),"--workspace-parent",str(self.parent),
              "--expected-commit","test","--expect-rq","245","--expect-local","50",
              "--expect-entity-ids","170","--expect-unique-ids","295","--expect-files","45",
              "--expect-recorder-states","170"]
        if approve:args.append("--approve-production-cutover")
        plan={"status":"PLAN_ONLY","identity":{"entity_ids_total":170,"unique_ids_total":295},
              "file_count":45,"recorder":{"states_metadata_to_rename":170,"statistics_metadata_to_rename":0}}
        def invoke_command(args,**kwargs):
            result=self.command(args,**kwargs)
            if fail_stop and args[:2]==["docker","stop"]:
                raise PlanError("Injected stop command failure after stop")
            return result
        with contextlib.ExitStack() as stack:
            for name,value in {
                "docker_context":self.context,"command":invoke_command,
                "other_container_mount_guard":lambda *a:None,"api_available":lambda *a:True,
                "check_checkout":lambda *a:None,"validate_package":lambda *a:None,
                "prepare":lambda *a,**k:plan,"stage_copy":self.fake_stage,
                "wait_for_ha":lambda *a:None
            }.items():
                stack.enter_context(patch.object(cutover,name,value))
            stack.enter_context(patch.object(cutover,"runtime_registry_check",
                side_effect=PlanError("Injected runtime registry failure") if fail_runtime else None,
                return_value={"red_queen_entities":245,"red_queen_devices":36}))
            real_run=cutover.subprocess.run
            def run_local_or_mock_logs(args,**kwargs):
                if args[:2]==["docker","logs"]:
                    return type("Result",(),{"returncode":0,"stdout":"","stderr":cutover.START_MARKER})()
                return real_run(args,**kwargs)
            stack.enter_context(patch.object(cutover.subprocess,"run",side_effect=run_local_or_mock_logs))
            stack.enter_context(patch.object(cutover.time,"sleep",return_value=None))
            stack.enter_context(patch.object(cutover.os,"geteuid",return_value=0))
            stack.enter_context(patch.object(sys,"argv",args))
            buffer=io.StringIO()
            stack.enter_context(contextlib.redirect_stdout(buffer))
            stack.enter_context(contextlib.redirect_stderr(buffer))
            rc=cutover.main()
        return rc,buffer.getvalue()

    def test_success_keeps_both_recovery_sources(self):
        rc,output=self.invoke()
        self.assertEqual(rc,0,output)
        self.assertTrue(self.running)
        self.assertEqual((self.config/"sentinel").read_text(),"NEW")
        self.assertEqual(next(self.parent.glob("*/config-backup/sentinel")).read_text(),"OLD")
        self.assertEqual(next(self.config.parent.glob(".rq-nc-original-*/sentinel")).read_text(),"OLD")
        self.assertIn("PRODUCTION_REVIEW",output)

    def test_failed_runtime_restores_original(self):
        rc,output=self.invoke(fail_runtime=True)
        self.assertEqual(rc,2,output)
        self.assertTrue(self.running)
        self.assertEqual((self.config/"sentinel").read_text(),"OLD")
        self.assertEqual(next(self.config.parent.glob(".rq-nc-failed-*/sentinel")).read_text(),"NEW")
        self.assertIn("API_RESTORED",output)

    def test_stop_error_still_restores_running_container(self):
        rc,output=self.invoke(fail_stop=True)
        self.assertEqual(rc,2,output)
        self.assertTrue(self.running)
        self.assertEqual((self.config/"sentinel").read_text(),"OLD")
        self.assertIn("API_RESTORED",output)

    def test_no_approval_no_commands(self):
        with self.assertRaises(SystemExit):
            self.invoke(approve=False)
        self.assertEqual(self.commands,[])


if __name__=="__main__":
    unittest.main()
