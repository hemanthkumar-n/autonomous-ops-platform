"""Resolve Linux targets as data. No command text is ever executed."""
from __future__ import annotations

import re
import shlex
from pathlib import PurePosixPath

from .models import InvestigationCase


def validate_path(path: str) -> str:
    if (not path.startswith("/") or ".." in PurePosixPath(path).parts
            or not path.isprintable()):
        raise ValueError("Expected an absolute Linux path without parent traversal")
    return path


def validate_iface(iface: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.:-]{0,14}", iface):
        raise ValueError("Invalid Linux interface name")
    return iface


def _selector(args: list[str], option: str) -> str | None:
    if not args:
        return None
    if len(args) == 2 and args[0] == option:
        return args[1]
    if len(args) == 1 and args[0].startswith(option + "="):
        return args[0].split("=", 1)[1]
    raise ValueError(f"Expected one optional {option} selector")


def linux_target(case: InvestigationCase, collector: str, check: str) -> dict[str, str]:
    """Refuse ambiguous targets and unsupported options instead of widening scope."""
    hosts = {r.node for r in case.affected_resources if r.node}
    hosts.update(r.name for r in case.affected_resources if r.kind.lower() in {"host", "node"})
    if len(hosts) > 1 or "" in hosts:
        raise ValueError("Select a single Linux host")

    words = shlex.split(check)
    if words[:1] == ["aop"]:
        words = words[1:]
    if words[:1] == ["investigate"]:
        words = words[1:]
    if collector == "linux_cpu":
        if words != ["linux", "cpu"]:
            raise ValueError("Expected a Linux CPU check without selectors")
        return {}
    if collector == "linux_memory":
        processes = {
            r.labels.get("pid", r.name) for r in case.affected_resources if r.kind.lower() == "process"
        }
        if len(processes) > 1:
            raise ValueError("Select a single PID")
        if words[:2] != ["linux", "memory"]:
            raise ValueError("Expected a Linux memory command")
        pid = _selector(words[2:], "--pid")
        if pid is None:
            if not processes:
                return {}
            pid = next(iter(processes))
        if not pid or not pid.isdecimal() or int(pid) <= 0 or processes - {pid}:
            raise ValueError("Invalid or conflicting PID")
        return {"pid": pid}

    disk = collector == "linux_disk"
    key = "path" if disk else "iface"
    kinds = {"path", "filesystem", "mount", "mountpoint"} if disk else {"nic", "interface"}
    targets = {r.name for r in case.affected_resources if r.kind.lower() in kinds}

    commands = {"disk", "space"} if disk else {"network", "nic"}
    if len(words) < 2 or words[0] != "linux" or words[1] not in commands:
        raise ValueError("Use a recognized Linux investigation command")
    option = "--" + key
    args = words[2:]
    selected = _selector(args, option)
    if selected is not None:
        targets.add(selected)
    if len(targets) > 1:
        raise ValueError(f"Conflicting {key} targets")
    if not targets:
        if disk or words[1] == "nic":
            raise ValueError(f"Select an explicit {key} target")
        return {}  # A host-wide network request can check routes and DNS.
    target = targets.pop()
    return {key: validate_path(target) if disk else validate_iface(target)}
