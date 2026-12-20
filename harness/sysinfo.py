"""컨테이너 안에서 시스템 정보를 모은다. dmesg를 못 읽는 환경(WSL2 등)을 위해
cgroup v1/v2 파일, ulimit, 디스크, 네트워크 정보를 직접 읽는다."""
from __future__ import annotations

import os
import resource
import shutil

CGROUP_V2 = {
    "memory.max": "/sys/fs/cgroup/memory.max",
    "memory.peak": "/sys/fs/cgroup/memory.peak",
    "memory.events": "/sys/fs/cgroup/memory.events",
    "cpu.max": "/sys/fs/cgroup/cpu.max",
    "cpu.stat": "/sys/fs/cgroup/cpu.stat",
}
CGROUP_V1 = {
    "memory.limit_in_bytes": "/sys/fs/cgroup/memory/memory.limit_in_bytes",
    "memory.max_usage_in_bytes": "/sys/fs/cgroup/memory/memory.max_usage_in_bytes",
    "memory.failcnt": "/sys/fs/cgroup/memory/memory.failcnt",
    "memory.oom_control": "/sys/fs/cgroup/memory/memory.oom_control",
    "cpu.cfs_quota_us": "/sys/fs/cgroup/cpu/cpu.cfs_quota_us",
    "cpu.cfs_period_us": "/sys/fs/cgroup/cpu/cpu.cfs_period_us",
    "cpu.stat": "/sys/fs/cgroup/cpu/cpu.stat",
}
LIMITS = {
    "stack": resource.RLIMIT_STACK,
    "nofile": resource.RLIMIT_NOFILE,
    "as": resource.RLIMIT_AS,
    "core": resource.RLIMIT_CORE,
}


def _read(path: str) -> str | None:
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def _fmt_limit(v: int) -> str:
    return "unlimited" if v == resource.RLIM_INFINITY else str(v)


def collect(paths: list[str] | None = None) -> str:
    lines: list[str] = []
    version = "v2" if os.path.exists(CGROUP_V2["memory.max"]) else "v1"
    lines.append(f"[cgroup] version={version}")
    for key, path in (CGROUP_V2 if version == "v2" else CGROUP_V1).items():
        value = _read(path)
        if value is not None:
            lines.append(f"[cgroup] {key}: " + value.replace("\n", " | "))
    for name, res in LIMITS.items():
        soft, hard = resource.getrlimit(res)
        lines.append(f"[ulimit] {name}: soft={_fmt_limit(soft)} hard={_fmt_limit(hard)}")
    for p in paths or ["/", "/work", "/tmp"]:
        if os.path.exists(p):
            du = shutil.disk_usage(p)
            lines.append(f"[disk] {p}: total={du.total} used={du.used} free={du.free}")
    lines.append(f"[cpu] os.cpu_count={os.cpu_count()} loadavg={_read('/proc/loadavg')}")
    meminfo = _read("/proc/meminfo") or ""
    for row in meminfo.splitlines():
        if row.startswith(("MemTotal", "MemAvailable")):
            lines.append(f"[mem] {row}")
    netdev = _read("/proc/net/dev") or ""
    ifaces = [r.split(":")[0].strip() for r in netdev.splitlines()[2:] if ":" in r]
    lines.append(f"[net] interfaces={','.join(ifaces)}")
    resolv = _read("/etc/resolv.conf") or ""
    ns = [r.split()[1] for r in resolv.splitlines() if r.startswith("nameserver")]
    lines.append(f"[net] nameservers={','.join(ns) or 'none'}")
    return "\n".join(lines)
