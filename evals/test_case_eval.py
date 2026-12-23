"""케이스별 분류 결과를 테스트 하나씩으로 펼쳐 Allure 보고서로 보기 위한 평가 묶음.

- 단위 테스트(tests/)와 다르다. 여기서 "실패"는 분류기가 틀린 케이스다. CI를 깨지 않도록 따로 돌린다.
- 규칙 기반은 지금 코드로 다시 분류한다. LLM은 GPU가 필요해 reports/ 에 저장된 결과를 그대로 읽는다.
  (테스트 이름에 "저장된 결과"라고 표시)
- 각 테스트에 입력 로그, 예측, 정답 근거, 결함이면 리포트 초안을 첨부한다.

    pytest evals --alluredir allure-results
"""
import json

import allure
import pytest

from triage import rule_classifier
from triage.loader import DATASET, ROOT, load_case, load_labels

NAMES = {"product_defect": "결함", "environment": "환경", "flaky": "플래키",
         "unknown": "판정 불가", "llm_error": "LLM 실패"}
LABELS = load_labels(DATASET)


def _saved_llm() -> dict[str, dict[str, dict]]:
    out = {}
    for p in sorted((ROOT / "reports").glob("llm_*_results.json")):
        if p.stem == "llm_mock_results":
            continue
        rows = json.loads(p.read_text(encoding="utf-8"))["rows"]
        model = next((r.get("model") for r in rows if r.get("model")), p.stem)
        out[model] = {r["case_id"]: r for r in rows}
    return out


def _saved_reports() -> dict[str, dict[str, dict]]:
    out = {}
    for p in sorted((ROOT / "reports").glob("defect_reports_*.json")):
        if p.stem.endswith("_mock"):
            continue
        reps = json.loads(p.read_text(encoding="utf-8"))["reports"]
        if reps:
            out[reps[0]["model"]] = {r["case_id"]: r for r in reps}
    return out


LLM = _saved_llm()
REPORTS = _saved_reports()
PARAMS = [("rule", cid) for cid in sorted(LABELS)] + \
         [(m, cid) for m in LLM for cid in sorted(LABELS) if cid in LLM[m]]


def _attach_inputs(cid: str) -> None:
    case_dir = DATASET / "cases" / cid
    for name in ("console.log", "system.log", "junit.xml"):
        f = case_dir / name
        if f.exists():
            allure.attach.file(str(f), name=f"입력 {name}", attachment_type=allure.attachment_type.TEXT)
    lab = LABELS[cid]
    allure.attach(json.dumps({k: lab[k] for k in ("label", "difficulty", "induced_by", "rerun", "rationale")},
                             ensure_ascii=False, indent=2),
                  name="정답 라벨과 만든 방법 (분류기 입력 아님)", attachment_type=allure.attachment_type.JSON)


@pytest.mark.parametrize("classifier,cid", PARAMS, ids=[f"{c}-{i}" for c, i in PARAMS])
def test_classification(classifier, cid):
    lab = LABELS[cid]
    name = "규칙 기반" if classifier == "rule" else f"LLM {classifier} (저장된 결과)"
    allure.dynamic.parent_suite("분류 정확도")
    allure.dynamic.suite(name)
    allure.dynamic.sub_suite("쉬움" if lab["difficulty"] == "easy" else "애매함")
    allure.dynamic.title(f"{cid}: 정답 {NAMES[lab['label']]}")
    allure.dynamic.tag(lab["difficulty"], lab["label"])
    _attach_inputs(cid)

    if classifier == "rule":
        p = rule_classifier.classify(load_case(DATASET / "cases" / cid))
        pred = {"label": p.label, "rule_id": p.rule_id, "evidence": p.evidence}
    else:
        r = LLM[classifier][cid]
        pred = {k: r.get(k) for k in ("pred", "reason", "evidence", "error", "attempts", "latency_sec",
                                      "prompt_tokens")}
        pred["label"] = r["pred"]
    allure.attach(json.dumps(pred, ensure_ascii=False, indent=2), name="예측",
                  attachment_type=allure.attachment_type.JSON)

    rep = REPORTS.get(classifier, {}).get(cid)
    if rep:
        allure.attach(json.dumps(rep, ensure_ascii=False, indent=2), name="결함 리포트 초안 (저장된 결과)",
                      attachment_type=allure.attachment_type.JSON)

    if pred["label"] == "llm_error":
        pytest.fail(f"LLM 실패: {pred.get('error')}")
    assert pred["label"] == lab["label"], f"예측 {NAMES.get(pred['label'], pred['label'])} ≠ 정답 {NAMES[lab['label']]}"
