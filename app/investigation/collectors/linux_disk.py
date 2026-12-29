from __future__ import annotations

from collections.abc import Callable

from app.agents.linux.disk_agent import _parse_mount, _parse_percent
from app.investigation.autonomous_loop import EvidenceCollectionResult, EvidenceCollector
from app.investigation.evidence_planner import EvidenceRequest
from app.investigation.linux_scope import validate_path
from app.investigation.models import InvestigationCase
from app.orchestration.linux_disk_workflow import run_linux_disk_workflow
from app.schemas.linux import LinuxDiskInvestigation

from ._linux_result import (
    derived_findings, measurement, normalize_result, observations, validate_host, validate_request,
)

DiskWorkflow = Callable[..., tuple[LinuxDiskInvestigation, str | None]]


def build_linux_disk_collector(workflow: DiskWorkflow = run_linux_disk_workflow) -> EvidenceCollector:
    """Collect a single explicit filesystem target without persisting incidents."""
    def collect(request: EvidenceRequest, case: InvestigationCase) -> EvidenceCollectionResult:
        validate_request(request, "linux_disk")
        path = validate_path(request.metadata.get("path", ""))
        result, _ = workflow(scan_path=path, persist=False)
        validate_host(request, result)
        raw = result.raw_evidence
        if result.path != path or raw.get("path", path) != path:
            raise ValueError("Disk evidence came from a different path")

        scope = {"host": result.hostname, "path": path}
        records = observations(raw)
        items = []
        supported = set()
        # Reuse the disk agent's parsers and require the target in the recorded command.
        for key, flag, value, diagnosis in (
            ("filesystem", "-hT", result.filesystem_use_percent, "filesystem_capacity_exhaustion"),
            ("inodes", "-i", result.inode_use_percent, "inode_exhaustion"),
        ):
            record = records.get(key)
            if not record or record["command"] != f"df {flag} -- {path}":
                continue
            if value is None or _parse_percent(record.get("output", "")) != value:
                continue
            items.append(measurement("disk", key, record["command"], scope, {"use_percent": value}))
            if value >= 85:
                supported.add(diagnosis)

        mount = records.get("mount")
        if mount and mount["command"] == f"findmnt -T {path} -o SOURCE,FSTYPE,OPTIONS,TARGET":
            source, fs_type, options, mount_point = _parse_mount(mount.get("output", ""))
            if source and options == result.mount_options:
                items.append(measurement("disk", "mount", mount["command"], scope, {
                    "source": source, "type": fs_type, "options": options, "mount_point": mount_point,
                }))
                if "ro" in options and "rw" not in options:
                    supported.add("read_only_filesystem")

        # Device and kernel information is host context, never proof about this path.
        host = {"host": result.hostname, "scope": "host"}
        for key, value in (
            ("io_stats", result.io_sample),
            ("block_devices", result.block_devices),
            ("lvm_pvs", result.lvm_physical_volumes),
            ("lvm_vgs", result.lvm_volume_groups),
            ("lvm_lvs", result.lvm_logical_volumes),
            ("multipath", result.multipath_devices),
            ("nfs_mountstats", result.nfs_mounts),
            ("kernel_storage_errors", result.kernel_storage_errors),
            ("deleted_open_files", result.deleted_open_files),
            ("directory_usage", result.largest_paths),
            ("large_recent_files", result.recent_large_files),
        ):
            if key in records and value:
                target = scope if key in {"directory_usage", "large_recent_files"} else host
                items.append(measurement("disk", key, records[key]["command"], target, {key: value}))

        items.extend(derived_findings(result, "disk", {"host": result.hostname, "requested_path": path}))
        return normalize_result(
            request, case, result, items,
            corroborated=result.primary_diagnosis in supported,
        )

    return collect
