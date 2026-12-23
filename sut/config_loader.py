"""설정 파일 include 해석."""

CONFIGS = {
    "base": {"include": ["logging"], "timeout": 30},
    "logging": {"include": ["output"], "level": "INFO"},
    "output": {"include": ["base"], "path": "/var/log/app"},
}


def resolve(name: str, configs: dict = CONFIGS) -> dict:
    conf = dict(configs[name])
    merged = {}
    for inc in conf.pop("include", []):
        merged.update(resolve(inc, configs))
    merged.update(conf)
    return merged
