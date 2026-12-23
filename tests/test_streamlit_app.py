import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from pathlib import Path

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


def test_app_renders_saved_results():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["결과 비교", "케이스 보기", "직접 실행"]
    assert len(at.dataframe) >= 3   # 정확도 표, 혼동행렬, 케이스별


def test_run_tab_rule_mock_on_dataset_case():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.button[0].click().run()     # 기본값: 규칙 기반 + mock, 첫 케이스(D1-r01)
    assert not at.exception
    assert any(m.label == "예측" and m.value == "결함" for m in at.metric)
    assert any("결함 리포트 초안" in s.value for s in at.subheader)
