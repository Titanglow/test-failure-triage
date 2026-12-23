from sut.config_loader import resolve


def test_resolve_base_config():
    conf = resolve("base")
    assert conf["timeout"] == 30
    assert conf["level"] == "INFO"
