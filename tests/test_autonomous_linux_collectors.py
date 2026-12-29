"""Integration coverage for the multi-collector branch and the scoped adapters."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

from app.investigation import EvidencePlanner, EvidenceRequest
from app.investigation.collectors import (
    build_linux_cpu_collector,
    build_linux_disk_collector,
    build_linux_network_collector,
)
from app.investigation.demo_multi_collector_loop import (
    _case,
    _cpu_workflow,
    _disk_workflow,
    _network_workflow,
    run_demo,
)
from app.investigation.models import AffectedResource


class AutonomousLinuxCollectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.case = _case()
        self.requests = {
            request.collector: request for request in EvidencePlanner().plan(self.case).requests
        }

    def test_planner_selects_cpu_disk_and_network_collectors(self) -> None:
        self.assertEqual(set(self.requests), {"linux_cpu", "linux_disk", "linux_network"})
        self.assertEqual(self.requests["linux_disk"].metadata["path"], "/var")
        self.assertEqual(self.requests["linux_network"].metadata["iface"], "eth0")
        for request in self.requests.values():
            self.assertTrue(request.read_only)
            self.assertEqual(request.metadata["host"], "worker-07")

    def test_cpu_collector_normalizes_findings_and_disables_persistence(self) -> None:
        workflow = Mock(wraps=_cpu_workflow)
        result = build_linux_cpu_collector(workflow)(self.requests["linux_cpu"], self.case)
        workflow.assert_called_once_with(persist=False)
        self.assertEqual(result.resolved_gap_ids, ["gap-cpu"])
        self.assertEqual(result.supporting_evidence, {
            "multi-domain-host-pressure": ["linux.cpu.finding.cpu_saturation"],
        })
        summary = next(item for item in result.evidence if item.id == "linux.cpu.summary")
        self.assertEqual(summary.structured["cpu_count"], 4)

    def test_disk_collector_forwards_path_and_normalizes_storage_evidence(self) -> None:
        workflow = Mock(wraps=_disk_workflow)
        result = build_linux_disk_collector(workflow)(self.requests["linux_disk"], self.case)
        workflow.assert_called_once_with(scan_path="/var", persist=False)
        self.assertEqual(result.resolved_gap_ids, ["gap-disk"])
        summary = next(item for item in result.evidence if item.id == "linux.disk.summary")
        self.assertEqual(summary.structured["path"], "/var")
        self.assertEqual(summary.structured["filesystem_use_percent"], 96.0)

    def test_network_collector_forwards_interface_and_normalizes_signals(self) -> None:
        workflow = Mock(wraps=_network_workflow)
        result = build_linux_network_collector(workflow)(self.requests["linux_network"], self.case)
        workflow.assert_called_once_with(iface="eth0", persist=False)
        self.assertEqual(result.resolved_gap_ids, ["gap-network"])
        summary = next(item for item in result.evidence if item.id == "linux.network.summary")
        self.assertEqual(summary.structured["nic_signals"]["carrier"], "0")

    def test_summary_alone_cannot_support_a_hypothesis(self) -> None:
        diagnosis, _ = _cpu_workflow(persist=False)
        diagnosis.findings = []
        self.case.hypotheses[0].required_evidence_ids = ["linux.cpu.summary"]
        collector = build_linux_cpu_collector(Mock(return_value=(diagnosis, None)))
        result = collector(self.requests["linux_cpu"], self.case)
        self.assertIn("linux.cpu.summary", [item.id for item in result.evidence])
        self.assertFalse(result.supporting_evidence)
        self.assertFalse(result.resolved_gap_ids)

    def test_multi_collector_demo_is_offline_and_leaves_root_cause_unconfirmed(self) -> None:
        with patch("app.tools.linux.operations.run_command") as run:
            result = run_demo()
        run.assert_not_called()
        self.assertEqual(result.total_requests_executed, 3)
        self.assertFalse(result.case.evidence_gaps)
        self.assertEqual(result.stop_reason, "rca_candidate")
        self.assertIsNone(result.case.root_cause)
        self.assertEqual(result.case.rca_candidate.confidence, 0.85)
        self.assertCountEqual(result.case.rca_candidate.supporting_evidence_ids, [
            "linux.cpu.finding.cpu_saturation",
            "linux.disk.finding.filesystem_capacity_exhaustion",
            "linux.network.finding.no_carrier",
        ])

    def test_path_contents_cannot_change_collector(self) -> None:
        request = self._plan('aop linux disk --path "/var/linux cpu"')
        self.assertEqual(request.collector, "linux_disk")
        self.assertEqual(request.metadata["path"], "/var/linux cpu")

    def test_json_demo_stdout_is_parseable_in_a_fresh_process(self) -> None:
        # A fresh process also exercises import-time settings and logger setup.
        run = subprocess.run(
            [sys.executable, "-m", "app.investigation.demo_multi_collector_loop", "--format", "json"],
            check=True, capture_output=True, text=True, timeout=30,
        )
        data = json.loads(run.stdout)
        self.assertEqual(data["total_requests_executed"], 3)
        self.assertEqual(data["stop_reason"], "rca_candidate")
        self.assertIsNone(data["case"]["root_cause"])

    def test_unknown_selectors_and_conflicting_nodes_require_review(self) -> None:
        for check in ("aop linux cpu --host other", "aop linux memory --other 42"):
            with self.subTest(check=check):
                self.assertEqual(self._plan(check).collector, "manual_review")
        self.case.affected_resources.append(
            AffectedResource(domain="kubernetes", kind="node", name="other")
        )
        self.assertEqual(self._plan("aop linux cpu").collector, "manual_review")

    def _plan(self, check: str) -> EvidenceRequest:
        self.case.evidence_gaps[0].recommended_checks = [check]
        return EvidencePlanner().plan(self.case).requests[0]


if __name__ == "__main__":
    unittest.main()
