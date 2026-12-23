"""재실행 정보 기록 (추가 실험, docs/decisions.md D-033).

시나리오마다 두 번 더 실제로 돌려 결과(실패/통과)만 dataset/retries.jsonl 에 남긴다.
- retry: 원래와 같은 조건(시나리오의 docker 제약 그대로)에서 1회. CI의 "다시 돌려 보기"에 해당.
- unconstrained: docker 제약을 모두 푼 조건에서 1회. "더 큰 러너에서 돌려 보기"에 해당.
  제약이 없는 시나리오는 retry와 같은 조건이지만, 별도로 한 번 더 돌린 실제 결과를 쓴다.

기존 dataset/cases (분류기 입력 로그)는 건드리지 않는다. 로그도 커밋하지 않는다(dataset/runs/).

    python -m harness.record_retries
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from harness.run_scenarios import ROOT, build_image, check_docker, docker_run, git_sha, load_registry


def _result(r) -> dict:
    return {"failed": r.failed, "exit_code": r.exit_code, "infra_error": r.infra_error}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="재실행 결과 기록 (분류기 추가 정보 실험용)")
    ap.add_argument("--only", help="쉼표로 구분한 시나리오 ID")
    ap.add_argument("--no-build", action="store_true")
    args = ap.parse_args(argv)

    scenarios = [s for s in load_registry(ROOT / "scenarios" / "registry.yaml") if s.get("nodeid")]
    if args.only:
        wanted = {x.strip() for x in args.only.split(",")}
        scenarios = [s for s in scenarios if s["id"] in wanted]
    problem = check_docker()
    if problem:
        print(problem)
        return 1
    if not args.no_build:
        build_image()

    out = ROOT / "dataset" / "retries.jsonl"
    existing = {}
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                existing[rec["scenario"]] = rec
    sha = git_sha()
    bad = 0
    for s in scenarios:
        root = ROOT / "dataset" / "runs" / s["id"]
        retry = docker_run(s, root / "retry", constrained=True, tag="retry")
        free = docker_run(s, root / "unconstrained", constrained=False, tag="unconstrained")
        rec = {"scenario": s["id"], "has_constraint": bool(s.get("docker")),
               "retry": _result(retry), "unconstrained": _result(free),
               "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "git_sha": sha}
        existing[s["id"]] = rec
        bad += bool(retry.infra_error or free.infra_error)
        show = lambda r: "INFRA" if r.infra_error else ("실패" if r.failed else "통과")  # noqa: E731
        print(f"[{s['id']}] 같은 조건 재실행: {show(retry)} / 제약 없이: {show(free)}")
    out.write_text("".join(json.dumps(existing[k], ensure_ascii=False) + "\n" for k in sorted(existing)),
                   encoding="utf-8")
    print(f"기록: {out.relative_to(ROOT)} ({len(existing)}개 시나리오)")
    return 0 if not bad else 2


if __name__ == "__main__":
    raise SystemExit(main())
