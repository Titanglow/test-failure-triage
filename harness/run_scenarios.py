"""시나리오를 Docker에서 실제로 실행해 실패 로그와 정답 라벨을 만든다.

시나리오마다:
  1) 기준 실행(baseline): 제약 없이 1회. docker 제약이 있는 시나리오만.
  2) 본 실행: 시나리오의 docker 제약을 걸고 N회.
  3) 라벨 검증: 실행 결과가 라벨 정의와 맞는지 확인 (docs/design.md 1절).
  4) 첫 번째 실패한 실행을 dataset/cases/<case_id>/ 로 복사하고 labels.jsonl 에 기록.

사용 예:
  python -m harness.run_scenarios --only D1,V1 --runs 5
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "test-failure-triage-sut:latest"
LABELS = ("product_defect", "environment", "flaky")


# docker run 자체가 실패했을 때의 종료 코드 (테스트 결과가 아님)
DOCKER_RUN_ERRORS = {125, 126, 127}


@dataclass
class RunResult:
    tag: str
    out_dir: Path
    exit_code: int | None  # None = 하네스 타임아웃으로 강제 종료
    failed: bool
    infra_error: str | None = None  # 테스트가 제대로 돌지 못한 경우 그 이유


@dataclass
class ScenarioOutcome:
    scenario: dict
    baseline: RunResult | None
    runs: list[RunResult] = field(default_factory=list)

    @property
    def failed_count(self) -> int:
        return sum(r.failed for r in self.runs)

    @property
    def infra_errors(self) -> list[RunResult]:
        runs = self.runs + ([self.baseline] if self.baseline else [])
        return [r for r in runs if r.infra_error]


# ---------- 순수 로직 (단위 테스트 대상) ----------

def load_registry(path: Path) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    defaults = data.get("defaults", {})
    scenarios = []
    for s in data["scenarios"]:
        merged = {**defaults, **s}
        if merged["label"] not in LABELS:
            raise ValueError(f"{merged['id']}: unknown label {merged['label']}")
        scenarios.append(merged)
    return scenarios


def check_label(label: str, has_constraint: bool, baseline_failed: bool | None,
                runs: int, failed: int) -> tuple[bool, str]:
    """실행 결과가 라벨 정의와 맞는지 확인한다."""
    if label == "product_defect":
        if failed != runs:
            return False, f"defect인데 {failed}/{runs}만 실패"
        if baseline_failed is False:
            return False, "defect인데 제약 없는 기준 실행이 통과"
        return True, f"{failed}/{runs} 실패"
    if label == "environment":
        if not has_constraint:
            return False, "environment인데 docker 제약이 없음"
        if baseline_failed is not False:
            return False, "environment인데 제약 없는 기준 실행이 통과하지 않음"
        if failed != runs:
            return False, f"environment인데 {failed}/{runs}만 실패"
        return True, f"기준 통과, 제약 시 {failed}/{runs} 실패"
    if label == "flaky":
        if not 0 < failed < runs:
            return False, f"flaky인데 {failed}/{runs} 실패 (일부만 실패해야 함)"
        return True, f"{failed}/{runs} 실패"
    raise ValueError(label)


def classify_run(exit_code: int | None, console_exists: bool) -> tuple[bool, str | None]:
    """(failed, infra_error). 인프라 문제는 테스트 실패로 세지 않는다."""
    if exit_code is None:
        return False, "하네스 타임아웃 (컨테이너가 시작되지 않았거나 멈춤)"
    if exit_code in DOCKER_RUN_ERRORS:
        return False, f"docker run 실패 (exit {exit_code})"
    if not console_exists:
        return False, f"console.log 없음 (exit {exit_code})"
    return exit_code != 0, None


def first_failed(runs: list[RunResult]) -> RunResult | None:
    return next((r for r in runs if r.failed), None)


def build_label_record(outcome: ScenarioOutcome, case: RunResult, ok: bool,
                       reason: str, git_sha: str) -> dict:
    s = outcome.scenario
    case_id = f"{s['id']}-{case.tag}"
    return {
        "case_id": case_id,
        "scenario": s["id"],
        "label": s["label"],
        "difficulty": s["difficulty"],
        "induced_by": {"docker": s.get("docker", []), "pytest_args": s.get("pytest_args", [])},
        "nodeid": s["nodeid"],
        "rerun": {
            "runs": len(outcome.runs),
            "failed": outcome.failed_count,
            "baseline_failed": None if outcome.baseline is None else outcome.baseline.failed,
        },
        "label_check": {"ok": ok, "reason": reason},
        "expected_signals": s.get("expected_signals", []),
        "rationale": s.get("rationale", ""),
        "artifacts": {
            "junit": f"cases/{case_id}/junit.xml",
            "console": f"cases/{case_id}/console.log",
            "system": f"cases/{case_id}/system.log",
        },
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_sha": git_sha,
    }


def merge_labels(existing: list[dict], new: list[dict]) -> list[dict]:
    """같은 시나리오의 기존 기록은 새 기록으로 바꾼다. 시나리오 ID 순으로 정렬."""
    replaced = {r["scenario"] for r in new}
    kept = [r for r in existing if r["scenario"] not in replaced]
    return sorted(kept + new, key=lambda r: r["scenario"])


# ---------- Docker 실행 ----------

def check_docker() -> str | None:
    """Docker를 쓸 수 없으면 이유를 돌려준다."""
    if shutil.which("docker") is None:
        return "docker 명령을 찾을 수 없습니다. Docker Desktop을 설치하고 PATH에 있는지 확인하세요."
    proc = subprocess.run(["docker", "info"], capture_output=True, text=True)
    if proc.returncode != 0:
        return "Docker 데몬에 연결할 수 없습니다. Docker Desktop이 실행 중인지 확인하세요."
    return None


def build_image() -> None:
    subprocess.run(["docker", "build", "-t", IMAGE, "-f", str(ROOT / "harness" / "Dockerfile"),
                    str(ROOT)], check=True)


def docker_run(scenario: dict, out_dir: Path, constrained: bool, tag: str) -> RunResult:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    name = f"tft-{scenario['id'].lower()}-{tag}-{uuid.uuid4().hex[:6]}"
    flags = list(scenario.get("docker", [])) if constrained else []
    if hasattr(os, "getuid"):
        # Linux/macOS 호스트: 결과 파일이 root 소유가 되지 않게 현재 사용자로 실행
        flags = ["--user", f"{os.getuid()}:{os.getgid()}", *flags]
    cmd = ["docker", "run", "--rm", "--name", name, "-v", f"{out_dir.resolve()}:/out",
           *flags, IMAGE, scenario["nodeid"], str(scenario["timeout_sec"]),
           *scenario.get("pytest_args", [])]
    # docker 자체 출력(이미지/마운트 오류 등)은 분류 입력이 아니라 하네스 진단용으로 따로 남긴다.
    with open(out_dir.parent / f"{tag}.docker.log", "w", encoding="utf-8") as dlog:
        dlog.write("$ " + " ".join(cmd) + "\n")
        dlog.flush()
        try:
            proc = subprocess.run(cmd, stdout=dlog, stderr=subprocess.STDOUT,
                                  timeout=scenario["timeout_sec"] + 60)
            exit_code: int | None = proc.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
            exit_code = None
            print(f"  ! {tag}: 컨테이너가 시간 안에 끝나지 않았습니다. "
                  f"Docker 확인 창(폴더 공유 등)이 떠 있는지 보세요. 로그: {dlog.name}")
    failed, infra = classify_run(exit_code, (out_dir / "console.log").exists())
    if infra is None:
        with open(out_dir / "system.log", "a", encoding="utf-8") as f:
            f.write(f"[container] exit_code={exit_code}\n")
    return RunResult(tag=tag, out_dir=out_dir, exit_code=exit_code, failed=failed, infra_error=infra)


def run_scenario(s: dict, runs: int, runs_root: Path) -> ScenarioOutcome:
    base_dir = runs_root / s["id"]
    baseline = None
    if s.get("docker"):
        print(f"[{s['id']}] baseline (제약 없음)")
        baseline = docker_run(s, base_dir / "baseline", constrained=False, tag="baseline")
    outcome = ScenarioOutcome(scenario=s, baseline=baseline)
    for i in range(1, runs + 1):
        tag = f"r{i:02d}"
        r = docker_run(s, base_dir / tag, constrained=True, tag=tag)
        note = f" INFRA_ERROR: {r.infra_error}" if r.infra_error else ""
        print(f"[{s['id']}] {tag}: exit={r.exit_code} failed={r.failed}{note}")
        outcome.runs.append(r)
    return outcome


def git_sha() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="쉼표로 구분한 시나리오 ID (예: D1,V1)")
    ap.add_argument("--runs", type=int, help="registry의 runs 값을 덮어씀")
    ap.add_argument("--no-build", action="store_true")
    args = ap.parse_args(argv)

    scenarios = load_registry(ROOT / "scenarios" / "registry.yaml")
    if args.only:
        wanted = {x.strip() for x in args.only.split(",")}
        scenarios = [s for s in scenarios if s["id"] in wanted]
    scenarios = [s for s in scenarios if s.get("nodeid")]
    if not scenarios:
        print("실행할 시나리오가 없습니다 (nodeid가 비어 있는지 확인).")
        return 1

    problem = check_docker()
    if problem:
        print(problem)
        return 1
    if not args.no_build:
        build_image()

    dataset = ROOT / "dataset"
    sha = git_sha()
    records, summary = [], []
    removed: set[str] = set()
    for s in scenarios:
        runs = args.runs or s["runs"]
        outcome = run_scenario(s, runs, dataset / "runs")
        # 이전 결과는 먼저 지운다. 이번에 케이스가 안 나오면 옛 케이스가 남지 않게.
        for old in (dataset / "cases").glob(f"{s['id']}-*"):
            shutil.rmtree(old)
        removed.add(s["id"])
        if outcome.infra_errors:
            first = outcome.infra_errors[0]
            summary.append(f"{s['id']:<4} {s['label']:<15} {'INVALID':<9} "
                           f"인프라 오류 {len(outcome.infra_errors)}건: {first.infra_error}")
            continue
        ok, reason = check_label(s["label"], bool(s.get("docker")),
                                 None if outcome.baseline is None else outcome.baseline.failed,
                                 runs, outcome.failed_count)
        summary.append(f"{s['id']:<4} {s['label']:<15} {'OK' if ok else 'MISMATCH':<9} {reason}")
        case = first_failed(outcome.runs)
        if case is None:
            continue
        rec = build_label_record(outcome, case, ok, reason, sha)
        shutil.copytree(case.out_dir, dataset / "cases" / rec["case_id"])
        records.append(rec)

    labels_path = dataset / "labels.jsonl"
    existing = []
    if labels_path.exists():
        existing = [json.loads(l) for l in labels_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    existing = [r for r in existing if r["scenario"] not in removed]
    merged = merge_labels(existing, records)
    labels_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in merged),
                           encoding="utf-8")

    print("\n=== 라벨 검증 ===")
    print("\n".join(summary))
    bad = [line for line in summary if "MISMATCH" in line or "INVALID" in line]
    return 0 if not bad else 2


if __name__ == "__main__":
    sys.exit(main())
