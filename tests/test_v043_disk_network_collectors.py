from __future__ import annotations

import unittest
from unittest.mock import Mock

from app.investigation.collectors import (
    build_default_linux_collectors, build_linux_disk_collector, build_linux_network_collector,
)
from app.investigation.evidence_planner import EvidenceRequest
from app.investigation.models import EvidenceGap, Hypothesis, InvestigationCase
from app.schemas.linux import (
    LinuxDiskFinding, LinuxDiskInvestigation, LinuxNetworkFinding, LinuxNetworkInvestigation,
)


def request(domain, **metadata):
    return EvidenceRequest(id="request-1", gap_id="gap-1", domain="linux",
                           collector=f"linux_{domain}", instruction="read-only check",
                           purpose="test", metadata={"host": "node-a", **metadata})


def case(domain, diagnosis):
    return InvestigationCase(id="test-case", title="test", source="fixture",
        evidence_gaps=[EvidenceGap(id="gap-1", description="Missing evidence", blocks_rca=True)],
        hypotheses=[
        Hypothesis(id="target", statement="Possible cause",
                   required_evidence_ids=[f"linux.{domain}.finding.{diagnosis}"],
                   missing_evidence_ids=["gap-1"]),
        Hypothesis(id="unrelated", statement="Unrelated cause"),
    ])


def disk(**updates):
    values = dict(status="diagnosed", hostname="node-a", path="/var", platform="linux",
                  primary_diagnosis="filesystem_capacity_exhaustion", severity="critical",
                  confidence=95, summary="Filesystem full", filesystem_use_percent=99,
                  findings=[LinuxDiskFinding(code="filesystem_capacity_exhaustion", severity="critical",
                                             confidence=95, summary="Filesystem full", evidence=["99%"], next="Review usage")],
                  raw_evidence={"host": "node-a", "path": "/var", "results": [
                      {"key": "filesystem", "status": "ok", "command": "df -hT -- /var", "output": "/dev/x ext4 100G 99G 1G 99% /var"}]})
    values.update(updates)
    return LinuxDiskInvestigation(**values)


def network(**updates):
    values = dict(status="diagnosed", hostname="node-a", iface="eth0", platform="linux",
                  primary_diagnosis="no_carrier", severity="critical", confidence=95,
                  summary="No carrier", nic_signals={"carrier": "0"},
                  findings=[LinuxNetworkFinding(code="no_carrier", severity="critical", confidence=95,
                                               summary="No carrier", evidence=["carrier=0"], next="Review link")],
                  raw_evidence={"host": "node-a", "iface": "eth0", "nic": {"host": "node-a", "iface": "eth0",
                      "results": [{"key": "eth0.carrier", "status": "ok", "command": "cat /sys/class/net/eth0/carrier", "output": "0"}]}})
    values.update(updates)
    return LinuxNetworkInvestigation(**values)


class DiskNetworkCollectorTests(unittest.TestCase):
    def test_disk_provenance_and_exact_hypothesis(self):
        wf = Mock(return_value=(disk(), None))
        result = build_linux_disk_collector(wf)(request("disk", path="/var"), case("disk", "filesystem_capacity_exhaustion"))
        wf.assert_called_once_with(scan_path="/var", persist=False)
        self.assertEqual(result.evidence[0].command, "df -hT -- /var")
        self.assertEqual(result.evidence[0].structured["use_percent"], 99)
        self.assertEqual(result.resolved_gap_ids, ["gap-1"])
        self.assertEqual(set(result.supporting_evidence), {"target"})

    def test_disk_weak_or_missing_provenance_does_not_resolve(self):
        for investigation in (disk(confidence=79), disk(raw_evidence={}), disk(findings=[])):
            with self.subTest(investigation=investigation):
                result = build_linux_disk_collector(Mock(return_value=(investigation, None)))(
                    request("disk", path="/var"), case("disk", "filesystem_capacity_exhaustion"))
                self.assertFalse(result.resolved_gap_ids)
                self.assertFalse(result.supporting_evidence)

    def test_disk_wrong_host_or_path(self):
        for investigation in (disk(hostname="other"), disk(path="/tmp")):
            with self.assertRaises(ValueError):
                build_linux_disk_collector(Mock(return_value=(investigation, None)))(request("disk", path="/var"), case("disk", "filesystem_capacity_exhaustion"))

    def test_disk_rejects_non_read_only(self):
        wf = Mock()
        req = request("disk", path="/var")
        req.read_only = False
        with self.assertRaises(ValueError):
            build_linux_disk_collector(wf)(req, case("disk", "filesystem_capacity_exhaustion"))
        wf.assert_not_called()

    def test_network_provenance(self):
        wf = Mock(return_value=(network(), None))
        result = build_linux_network_collector(wf)(request("network", iface="eth0"), case("network", "no_carrier"))
        wf.assert_called_once_with(iface="eth0", persist=False)
        self.assertEqual(result.evidence[0].structured["interface"], "eth0")
        self.assertEqual(result.evidence[0].command, "cat /sys/class/net/eth0/carrier")
        self.assertEqual(result.resolved_gap_ids, ["gap-1"])

    def test_network_unscoped_or_weak_does_not_resolve(self):
        for investigation, req in ((network(confidence=79), request("network", iface="eth0")),
                                   (network(iface=None, raw_evidence={}), request("network"))):
            result = build_linux_network_collector(Mock(return_value=(investigation, None)))(req, case("network", "no_carrier"))
            self.assertFalse(result.resolved_gap_ids)
            self.assertFalse(result.supporting_evidence)

    def test_network_wrong_interface(self):
        with self.assertRaises(ValueError):
            build_linux_network_collector(Mock(return_value=(network(iface="eth1"), None)))(
                request("network", iface="eth0"), case("network", "no_carrier"))

    def test_unrelated_gap_stays_open(self):
        current = case("disk", "filesystem_capacity_exhaustion")
        current.hypotheses[0].missing_evidence_ids = ["different-gap"]
        result = build_linux_disk_collector(Mock(return_value=(disk(), None)))(
            request("disk", path="/var"), current)
        self.assertFalse(result.resolved_gap_ids)
        self.assertFalse(result.supporting_evidence)

    def test_evidence_collision_rejected(self):
        current = case("disk", "filesystem_capacity_exhaustion")
        collector = build_linux_disk_collector(Mock(return_value=(disk(), None)))
        req = request("disk", path="/var")
        first = collector(req, current)
        current.evidence = first.evidence
        current.evidence[0].command = "different command"
        with self.assertRaisesRegex(ValueError, "Evidence ID collision"):
            collector(req, current)

    def test_failed_command_not_provenance(self):
        investigation = disk(raw_evidence={"host": "node-a", "path": "/var", "results": [
            {"key": "filesystem", "status": "error", "command": "df -hT -- /var", "output": "/dev/x ext4 100G 99G 1G 99% /var"}]})
        result = build_linux_disk_collector(Mock(return_value=(investigation, None)))(
            request("disk", path="/var"), case("disk", "filesystem_capacity_exhaustion"))
        self.assertFalse(result.resolved_gap_ids)
        self.assertFalse(any(item.command for item in result.evidence))

    def test_contradictory_or_ambiguous_carrier_records_keep_gap_open(self):
        for variant in ("signal", "output", "command", "duplicate", "exit_code"):
            with self.subTest(variant=variant):
                result = network()
                records = result.raw_evidence["nic"]["results"]
                if variant == "signal":
                    result.nic_signals["carrier"] = "1"
                elif variant == "output":
                    records[0]["output"] = "1"
                elif variant == "command":
                    records[0]["command"] = "cat /sys/class/net/eth1/carrier"
                elif variant == "duplicate":
                    records.append(dict(records[0], status="error"))
                else:
                    records[0]["exit_code"] = 1
                collected = build_linux_network_collector(Mock(return_value=(result, None)))(
                    request("network", iface="eth0"), case("network", "no_carrier"))
                self.assertFalse(collected.resolved_gap_ids)
                self.assertFalse(collected.supporting_evidence)

    def test_disk_low_usage_does_not_support_full_filesystem(self):
        result = disk(filesystem_use_percent=10)
        result.raw_evidence["results"][0]["output"] = "/dev/x ext4 100G 10G 90G 10% /var"
        collected = build_linux_disk_collector(Mock(return_value=(result, None)))(
            request("disk", path="/var"), case("disk", "filesystem_capacity_exhaustion"))
        self.assertFalse(collected.resolved_gap_ids)
        self.assertFalse(collected.supporting_evidence)

    def test_registry(self):
        self.assertEqual(set(build_default_linux_collectors()), {"linux_memory", "linux_cpu", "linux_disk", "linux_network"})


if __name__ == "__main__":
    unittest.main()
