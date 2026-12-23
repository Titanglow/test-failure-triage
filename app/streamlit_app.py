"""Streamlit 화면 (2단계).

    streamlit run app/streamlit_app.py

- 결과 비교: reports/ 에 저장된 결과(규칙 기반 + LLM 모델별)를 나란히 본다. 저장된 값만 보여 준다.
- 케이스 보기: 데이터셋 케이스의 로그, 정답, 저장된 예측과 결함 리포트를 한 화면에서 본다.
- 직접 실행: 케이스를 고르거나 로그 파일을 올려 분류 → (결함이면) 리포트 흐름을 돌린다.
  GPU가 없으면 규칙 기반 + Mock으로 흐름만 확인할 수 있다. Mock 결과는 의미 있는 값이 아니다.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from triage.loader import DATASET, load_case, load_labels  # noqa: E402

REPORTS = ROOT / "reports"
NAMES = {"product_defect": "결함", "environment": "환경", "flaky": "플래키",
         "unknown": "판정 불가", "llm_error": "LLM 실패"}
CLASSES = ["product_defect", "environment", "flaky"]


def _frac(pair) -> str:
    c, n = pair
    return f"{c}/{n} ({round(100 * c / n) if n else 0}%)"


@st.cache_data
def load_results() -> dict[str, dict]:
    """{표시 이름: 결과 JSON}. 규칙 기반이 먼저, 그다음 LLM 모델 이름순. Mock은 뺀다."""
    out = {}
    rule = REPORTS / "rule_results.json"
    if rule.exists():
        out["규칙 기반"] = json.loads(rule.read_text(encoding="utf-8"))
    for p in sorted(REPORTS.glob("llm_*_results.json")):
        if p.stem == "llm_mock_results":
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        model = next((r.get("model") for r in data["rows"] if r.get("model")), p.stem)
        out[f"LLM {model}"] = data
    return out


@st.cache_data
def load_defect_reports() -> dict[str, dict]:
    out = {}
    for p in sorted(REPORTS.glob("defect_reports_*.json")):
        if p.stem.endswith("_mock"):
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        model = data["reports"][0]["model"] if data["reports"] else p.stem
        out[model] = data
    return out


def show_report(rep: dict) -> None:
    if rep.get("error"):
        st.error(f"LLM 실패: {rep['error']}")
    else:
        st.markdown(f"**{rep['title']}**")
        st.markdown(f"원인 요약 (LLM): {rep['cause_summary']}")
        hit = rep.get("location_hit")
        mark = "" if hit is None else (" ✅ 실제 결함 파일" if hit else " ❌ 실제 결함 파일 아님")
        st.markdown(f"의심 위치 (LLM): `{rep['suspected_location']}`{mark}")
        if rep.get("cause_in_log") is False:
            st.caption("이 케이스는 결함 파일 이름이 로그에 나오지 않습니다. '알 수 없음'이 정직한 답입니다.")
        st.markdown("근거 (LLM 인용, 로그에 실제로 있는 줄 수: "
                    f"{rep.get('evidence_grounded', 0)}/{len(rep['evidence'])})")
        for e in rep["evidence"]:
            st.code(e, language="text")
    st.markdown("재현 스텝 (하네스 기록)")
    st.markdown("\n".join(f"{i}. {x}" for i, x in enumerate(rep["repro_steps"], 1)))
    if rep.get("environment"):
        st.markdown("\n".join(f"- {x}" for x in rep["environment"]))


# ---- 탭 1: 결과 비교 ----

def tab_results() -> None:
    results = load_results()
    if not results:
        st.info("reports/ 에 결과가 없습니다. `python -m triage.evaluate --classifier rule` 부터 실행하세요.")
        return
    st.subheader("분류 정확도")
    st.caption("같은 13개 케이스, 입력은 실패 1회분 로그. 표본이 13개라 1개 차이가 약 8%p입니다.")
    rows = []
    for name, d in results.items():
        s = d["summary"]
        errors = sum(1 for r in d["rows"] if r["pred"] == "llm_error")
        rows.append({"분류기": name, "전체": _frac(s["overall"]),
                     "쉬움": _frac(s["per_difficulty"]["easy"]),
                     "애매함": _frac(s["per_difficulty"]["ambiguous"]),
                     **{NAMES[c]: _frac(s["per_class"][c]) for c in CLASSES},
                     "LLM 실패": str(errors) if name != "규칙 기반" else "-"})
    st.dataframe(rows, hide_index=True, use_container_width=True)

    pick = st.selectbox("혼동행렬과 케이스별 결과", list(results))
    d = results[pick]
    conf = d["summary"]["confusion"]
    cols = [c for c in ["product_defect", "environment", "flaky", "unknown", "llm_error"]
            if any(conf[t].get(c, 0) for t in CLASSES) or c in CLASSES]
    st.markdown("행: 정답, 열: 예측")
    st.dataframe([{"정답": NAMES[t], **{NAMES[c]: conf[t].get(c, 0) for c in cols}} for t in CLASSES],
                 hide_index=True)
    st.dataframe([{"케이스": r["case_id"], "난이도": r["difficulty"], "정답": NAMES[r["truth"]],
                   "예측": NAMES.get(r["pred"], r["pred"]), "맞음": "O" if r["pred"] == r["truth"] else "X",
                   "근거": r.get("reason") or r.get("rule_id") or "",
                   "오류": r.get("error") or ""} for r in d["rows"]],
                 hide_index=True, use_container_width=True)

    reports = load_defect_reports()
    if reports:
        st.subheader("결함 리포트 초안")
        st.caption("정답이 결함인 5개 케이스. 재현 스텝은 하네스 기록에서, 나머지는 LLM이 씁니다.")
        st.dataframe([{"모델": m, "의심 위치 적중": f"{s['location_hit']}/{s['location_total']}",
                       "로그에 안 나온 케이스에서 '알 수 없음'": f"{s.get('hidden_unknown', '-')}/{s.get('hidden_total', '-')}",
                       "근거 인용 일치": f"{s['evidence_grounded']}/{s['evidence_total']}줄",
                       "LLM 실패": s["llm_error"]}
                      for m, s in ((m, d["summary"]) for m, d in reports.items())],
                     hide_index=True, use_container_width=True)


# ---- 탭 2: 케이스 보기 ----

def tab_case() -> None:
    labels = load_labels(DATASET)
    if not labels:
        st.info("dataset/labels.jsonl 이 없습니다.")
        return
    cid = st.selectbox("케이스", sorted(labels))
    lab = labels[cid]
    case = load_case(DATASET / "cases" / cid)
    c1, c2, c3 = st.columns(3)
    c1.metric("정답", NAMES[lab["label"]])
    c2.metric("난이도", "쉬움" if lab["difficulty"] == "easy" else "애매함")
    rr = lab["rerun"]
    c3.metric("재실행", f"{rr['failed']}/{rr['runs']} 실패")
    st.caption(f"만든 방법: {lab['rationale']} · docker 제약: {' '.join(lab['induced_by']['docker']) or '없음'}"
               " · 이 정보는 분류기에 주지 않습니다.")

    results = load_results()
    preds = []
    for name, d in results.items():
        r = next((x for x in d["rows"] if x["case_id"] == cid), None)
        if r:
            preds.append({"분류기": name, "예측": NAMES.get(r["pred"], r["pred"]),
                          "맞음": "O" if r["pred"] == r["truth"] else "X",
                          "근거": r.get("reason") or r.get("rule_id") or r.get("error") or ""})
    if preds:
        st.markdown("저장된 예측")
        st.dataframe(preds, hide_index=True, use_container_width=True)

    reports = load_defect_reports()
    have = {m: next((r for r in d["reports"] if r["case_id"] == cid), None) for m, d in reports.items()}
    have = {m: r for m, r in have.items() if r}
    if have:
        m = st.selectbox("결함 리포트 (모델)", list(have))
        show_report(have[m])

    with st.expander("console.log"):
        st.code(case.console or "(없음)", language="text")
    with st.expander("system.log"):
        st.code(case.system or "(없음)", language="text")
    with st.expander("junit 요약"):
        if case.junit_present:
            st.write([f"{f.test} [{f.kind}] {f.type}: {f.message[:200]}" for f in case.failures] or "실패 항목 없음")
        else:
            st.write("junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료)")


# ---- 탭 3: 직접 실행 ----

def tab_run() -> None:
    from triage.llm_classifier import LLMConfig
    from triage.pipeline import build_graph, run_case

    c1, c2, c3 = st.columns(3)
    classifier = c1.radio("분류기", ["rule", "llm"], format_func=lambda x: "규칙 기반" if x == "rule" else "LLM")
    mode = c2.radio("LLM 모드", ["mock", "ollama"], help="리포트와 LLM 분류에 쓰입니다. mock은 흐름 확인용입니다.")
    cfg = LLMConfig.load(mode=mode)
    model = c3.text_input("모델", value=cfg.model, disabled=mode == "mock")
    cfg.model = model
    if mode == "mock":
        st.warning("Mock 모드: LLM 응답은 고정된 가짜 값입니다. 흐름 확인용이며 결과로 쓰지 않습니다.")

    source = st.radio("입력", ["데이터셋 케이스", "로그 파일 올리기"], horizontal=True)
    case_dir = None
    if source == "데이터셋 케이스":
        cid = st.selectbox("케이스 ", sorted(load_labels(DATASET)))
        case_dir = DATASET / "cases" / cid
    else:
        st.caption("console.log는 필수, system.log와 junit.xml은 있으면 올립니다. 하네스 기록이 없으므로 재현 스텝은 만들지 않습니다.")
        console = st.file_uploader("console.log", key="console")
        system = st.file_uploader("system.log", key="system")
        junit = st.file_uploader("junit.xml", key="junit")
        if console:
            tmp = Path(tempfile.mkdtemp(prefix="tft-")) / "cases" / "uploaded"
            tmp.mkdir(parents=True)
            for f, name in [(console, "console.log"), (system, "system.log"), (junit, "junit.xml")]:
                if f:
                    (tmp / name).write_bytes(f.getvalue())
            case_dir = tmp

    if st.button("실행", type="primary", disabled=case_dir is None):
        if mode == "ollama":
            from triage.llm_classifier import check_ollama, model_capabilities
            problem = check_ollama(cfg)
            if problem:
                st.error(problem)
                return
            cfg.supports_thinking = "thinking" in model_capabilities(cfg)
        with st.spinner("분류 중 (결함이면 리포트까지)"):
            r = run_case(build_graph(cfg), case_dir, classifier)
        pred = r["prediction"]
        label = NAMES.get(pred["label"], pred["label"])
        if r["truth"]:
            ok = pred["label"] == r["truth"]
            st.metric("예측", label, delta=f"정답 {NAMES[r['truth']]}" + (" (맞음)" if ok else " (틀림)"),
                      delta_color="normal" if ok else "inverse")
        else:
            st.metric("예측", label)
        if pred.get("error"):
            st.error(f"LLM 실패: {pred['error']} (다른 값으로 채우지 않았습니다)")
        st.markdown(f"근거: {pred.get('reason') or '-'}")
        for e in pred.get("evidence") or []:
            st.code(e, language="text")
        if r["report"]:
            st.subheader("결함 리포트 초안")
            show_report(r["report"])
        elif pred["label"] != "llm_error":
            st.caption("결함으로 분류되지 않아 리포트는 만들지 않았습니다.")


def main() -> None:
    st.set_page_config(page_title="테스트 실패 트리아지", layout="wide")
    st.title("테스트 실패 트리아지")
    st.caption("Linux 테스트 실패 로그 → 결함 / 환경 / 플래키 분류, 결함이면 리포트 초안. "
               "로그는 모두 Docker로 실제 실패를 일으켜 만든 것입니다.")
    t1, t2, t3 = st.tabs(["결과 비교", "케이스 보기", "직접 실행"])
    with t1:
        tab_results()
    with t2:
        tab_case()
    with t3:
        tab_run()


main()
