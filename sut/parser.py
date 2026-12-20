"""범위 문자열 파서. "1-5,8" -> [1, 2, 3, 4, 5, 8]"""


def parse_ranges(spec: str) -> list[int]:
    result: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = (int(x) for x in part.split("-", 1))
            # 버그(D1): 끝 값을 포함해야 하는데 range가 end를 제외한다.
            result.extend(range(start, end))
        else:
            result.append(int(part))
    return result
