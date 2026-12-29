"""Exercise the actual planner, workflow, Linux agents and evidence loop offline."""
from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from app.investigation import (
    AffectedResource, AutonomousInvestigationLoop, EvidenceGap, EvidencePlanner,
    Hypothesis, InvestigationCase, InvestigationLoopPolicy,
)
from app.investigation.collectors import build_default_linux_collectors, build_linux_memory_collector
from app.schemas.linux import LinuxMemoryFinding, LinuxMemoryInvestigation
from app.tools.linux.operations import CommandResult


def resource(kind, name):
    return AffectedResource(domain="linux", kind=kind, name=name)


def investigation(*checks):
    case = InvestigationCase(
        id="local", title="Linux incident", source="fixture",
        affected_resources=[resource("host", "worker")],
    )
    for index, (command, required) in enumerate(checks):
        gap = f"gap-{index}"
        case.evidence_gaps.append(EvidenceGap(
            id=gap, description="Collect missing signal", blocks_rca=True,
            recommended_checks=[command],
        ))
        case.hypotheses.append(Hypothesis(
            id=f"h-{index}", statement="Check the signal",
            required_evidence_ids=[required], missing_evidence_ids=[gap],
        ))
    return case


DISK = ("aop investigate linux disk --path /var", "linux.disk.finding.filesystem_capacity_exhaustion")
NIC = ("aop investigate linux network --iface eth0", "linux.network.finding.no_carrier")


class LinuxLoopTests(unittest.TestCase):
    def setUp(self):
        self.outputs = {
            "filesystem": "/dev/a ext4 100G 96G 4G 96% /var",
            "inodes": "/dev/a 100 5 95 5% /var",
            "mount": "/dev/a ext4 rw,relatime /var",
            "addresses": "eth0 UP 10.0.0.2/24",
            "routes": "default via 10.0.0.1 dev eth0",
            "resolvers": "nameserver 10.0.0.3",
            "eth0.operstate": "up", "eth0.carrier": "0",
            "eth0.speed": "1000", "eth0.duplex": "full",
        }
        self.enterContext(patch("app.tools.linux.operations.platform.system", return_value="Linux"))
        self.enterContext(patch("app.tools.linux.operations.socket.gethostname", return_value="worker"))
        self.enterContext(patch("app.tools.linux.operations._sysfs_interfaces", return_value=[]))
        self.runner = self.enterContext(patch("app.tools.linux.operations.run_command", side_effect=self.run_fixture))
        self.stores = [
            self.enterContext(patch(f"app.orchestration.linux_{kind}_workflow.store_linux_{kind}_incident"))
            for kind in ("disk", "network")
        ]
        self.registry = build_default_linux_collectors()
        self.loop = AutonomousInvestigationLoop(collectors=self.registry)

    def run_fixture(self, spec):
        return CommandResult(
            key=spec.key, label=spec.label, command=" ".join(spec.argv), status="ok",
            exit_code=0, output=self.outputs.get(spec.key, ""),
        )

    def test_two_targets_through_real_workflows(self):
        case = investigation(DISK, NIC)
        result = self.loop.run(case)
        self.assertEqual(result.stop_reason, "rca_candidate")
        self.assertEqual(result.total_requests_executed, 2)
        self.assertFalse(case.evidence_gaps)
        self.assertIsNone(case.root_cause)
        self.assertIsNotNone(case.rca_candidate)
        evidence = case.evidence_by_id()
        self.assertEqual(evidence["linux.disk.filesystem"].command, "df -hT -- /var")
        self.assertEqual(evidence["linux.network.carrier"].command, "cat /sys/class/net/eth0/carrier")
        self.assertEqual(evidence["linux.network.routes"].structured["scope"], "host")
        self.assertEqual(case.hypotheses[0].supporting_evidence_ids, [DISK[1]])
        self.assertEqual(case.hypotheses[1].supporting_evidence_ids, [NIC[1]])
        for store in self.stores:
            store.assert_not_called()

    def test_budget_does_not_clear_the_unvisited_gap(self):
        case = investigation(DISK, NIC)
        result = AutonomousInvestigationLoop(
            collectors=self.registry, policy=InvestigationLoopPolicy(max_total_requests=1)
        ).run(case)
        self.assertEqual(result.stop_reason, "request_budget_exhausted")
        self.assertEqual([g.id for g in case.evidence_gaps], ["gap-1"])
        self.assertIsNone(case.rca_candidate)

    def test_resource_targets_and_inline_selectors(self):
        for check, kind, key, value in (
            ("aop linux disk", "filesystem", "path", "/var"),
            ("aop linux space --path=/var", "mount", "path", "/var"),
            ("aop linux nic", "interface", "iface", "eth0"),
            ("aop investigate linux network --iface=eth0", "nic", "iface", "eth0"),
        ):
            with self.subTest(check=check):
                case = investigation((check, "example"))
                case.affected_resources.append(resource(kind, value))
                request = EvidencePlanner().plan(case).requests[0]
                self.assertEqual(request.metadata[key], value)

    def test_ambiguous_missing_and_unsafe_targets_never_collect(self):
        for check, resources in (
            (DISK[0], [resource("mount", "/tmp")]),
            (NIC[0], [resource("nic", "eth1")]),
            (NIC[0], [resource("host", "worker2")]),
            ("aop linux disk", []),
            ("aop linux memory --pid 21", [resource("process", "20")]),
            ("aop linux memory", [resource("process", "20"), resource("process", "21")]),
            ("aop linux disk --path /var/../etc", []),
            ("aop linux network --iface", []),
            ("aop linux network --iface 'eth0", []),
            ("aop linux nic --iface eth0 --iface eth1", []),
            ("aop linux network --iface ../eth0", []),
            ("aop linux network --iface eth0 && echo hello", []),
            ("aop linux disk --path /var --unknown", []),
            ("aop linux network", [resource("nic", "eth0"), resource("nic", "eth1")]),
        ):
            with self.subTest(check=check):
                case = investigation((check, "example"))
                case.affected_resources.extend(resources)
                result = self.loop.run(case)
                self.assertEqual(result.total_requests_attempted, 0)
                self.assertTrue(case.evidence_gaps)
                self.assertIn("review_reason", result.steps[0].plan.requests[0].metadata)
        self.runner.assert_not_called()

    def test_kernel_message_does_not_prove_this_mount_is_read_only(self):
        self.outputs["kernel_storage_errors"] = "another device remounted read-only"
        case = investigation((DISK[0], "linux.disk.finding.read_only_filesystem"))
        self.loop.run(case)
        self.assertIn("linux.disk.finding.read_only_filesystem", case.evidence_by_id())
        self.assertTrue(case.evidence_gaps)
        self.assertIsNone(case.rca_candidate)

    def test_read_only_mount_and_inode_evidence(self):
        for key, output, finding in (
            ("mount", "/dev/a ext4 ro,relatime /var", "read_only_filesystem"),
            ("inodes", "/dev/a 100 99 1 99% /var", "inode_exhaustion"),
        ):
            with self.subTest(key=key), patch.dict(self.outputs, {key: output}):
                case = investigation((DISK[0], f"linux.disk.finding.{finding}"))
                self.assertEqual(self.loop.run(case).stop_reason, "rca_candidate")

    def test_unknown_interface_state_does_not_prove_down(self):
        self.outputs["eth0.operstate"] = "unknown"
        self.outputs["eth0.carrier"] = "1"
        case = investigation((NIC[0], "linux.network.finding.interface_down"))
        self.loop.run(case)
        self.assertTrue(case.evidence_gaps)
        self.assertIsNone(case.rca_candidate)

    def test_host_dns_does_not_resolve_interface_gap(self):
        self.outputs["eth0.carrier"] = "1"
        self.outputs["resolvers"] = "# empty"
        for check, accepted in (("aop linux network", True), (NIC[0], False)):
            with self.subTest(check=check):
                case = investigation((check, "linux.network.finding.missing_dns_resolver"))
                self.loop.run(case)
                self.assertEqual(case.rca_candidate is not None, accepted)
                self.assertEqual(bool(case.evidence_gaps), not accepted)

    def test_requested_pid_is_forwarded_and_mismatched_result_rejected(self):
        case = investigation(("aop investigate linux memory --pid 42", "linux.memory.finding.1.kernel_oom_kill"))
        result = LinuxMemoryInvestigation(
            status="diagnosed", hostname="worker", platform="Linux", pid=43,
            primary_diagnosis="kernel_oom_kill", severity="critical", confidence=98, summary="OOM",
        )
        workflow = Mock(return_value=(result, None))
        loop = AutonomousInvestigationLoop(collectors={"linux_memory": build_linux_memory_collector(workflow)})
        loop.run(case)
        workflow.assert_called_once_with(pid=42, persist=False)
        self.assertFalse(case.evidence)
        self.assertTrue(case.evidence_gaps)
        self.assertTrue(any(event.action == "collector_error" for event in case.audit_timeline))

    def test_memory_requires_matching_host_confidence_and_finding(self):
        finding = LinuxMemoryFinding(
            code="kernel_oom_kill", severity="critical", confidence=98,
            summary="OOM", evidence=["killed"], next="Inspect",
        )
        diagnosis = LinuxMemoryInvestigation(
            status="diagnosed", hostname="worker", platform="Linux",
            primary_diagnosis=finding.code, severity="critical", confidence=98,
            summary="OOM", findings=[finding], oom_events=["killed"],
        )
        for changes, required in (
            ({"hostname": "other"}, "kernel_oom_kill"),
            ({"confidence": 79}, "kernel_oom_kill"),
            ({"findings": [finding.model_copy(update={"confidence": 79})]}, "kernel_oom_kill"),
            ({"oom_events": []}, "kernel_oom_kill"),
            ({}, "low_available_memory"),
        ):
            with self.subTest(changes=changes, required=required):
                case = investigation(("aop investigate linux memory", f"linux.memory.finding.1.{required}"))
                workflow = Mock(return_value=(diagnosis.model_copy(update=changes), None))
                loop = AutonomousInvestigationLoop(collectors={"linux_memory": build_linux_memory_collector(workflow)})
                loop.run(case)
                self.assertTrue(case.evidence_gaps)
                self.assertFalse(case.hypotheses[0].supporting_evidence_ids)
                self.assertIsNone(case.rca_candidate)
                workflow.assert_called_once_with(pid=None, persist=False)
