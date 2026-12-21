"""컨테이너 엔트리포인트. pytest를 자식 프로세스로 돌리고 로그를 /out 에 남긴다.

/out/console.log : pytest stdout+stderr (segfault 시 faulthandler 출력 포함)
/out/junit.xml   : pytest --junitxml (프로세스가 죽으면 없을 수 있음)
/out/system.log  : 실행 전/후 시스템 정보 + pytest 종료 코드
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness.sysinfo import collect  # noqa: E402

OUT = os.environ.get("OUT_DIR", "/out")


def main() -> int:
    nodeid = sys.argv[1]
    timeout_sec = sys.argv[2] if len(sys.argv) > 2 else "60"
    extra = sys.argv[3:]
    os.makedirs(OUT, exist_ok=True)
    sys_log = os.path.join(OUT, "system.log")
    with open(sys_log, "w") as f:
        f.write("=== before ===\n" + collect() + "\n")

    cmd = [
        sys.executable, "-m", "pytest", nodeid, "-v", "-p", "no:cacheprovider",
        f"--junitxml={os.path.join(OUT, 'junit.xml')}",
        f"--timeout={timeout_sec}",
        # -s: 프로세스가 강제 종료(OOM 등)돼도 그때까지의 출력이 남도록 캡처를 끈다.
        "-s", "-o", "log_level=INFO",
        # 실행 순서는 매번 무작위, random 모듈 시드는 건드리지 않는다.
        "--randomly-dont-reset-seed",
        *extra,
    ]
    started = time.monotonic()
    with open(os.path.join(OUT, "console.log"), "wb") as con:
        con.write(("$ " + " ".join(cmd) + "\n").encode())
        con.flush()
        proc = subprocess.run(cmd, stdout=con, stderr=subprocess.STDOUT)
    elapsed = time.monotonic() - started

    rc = proc.returncode
    signal_note = f" (killed by signal {-rc})" if rc < 0 else ""
    with open(sys_log, "a") as f:
        f.write("=== after ===\n" + collect() + "\n")
        f.write(f"[pytest] exit_code={rc}{signal_note} elapsed_sec={elapsed:.2f}\n")
    # 시그널로 죽었으면 셸 관례대로 128+시그널(예: SIGSEGV -> 139)을 컨테이너 종료 코드로 쓴다.
    if rc < 0:
        return 128 + (-rc)
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
