from sut import settings


def test_short_timeout_profile():
    settings.override(timeout_sec=5)
    assert settings.get("timeout_sec") == 5


def test_default_timeout():
    assert settings.get("timeout_sec") == 30
