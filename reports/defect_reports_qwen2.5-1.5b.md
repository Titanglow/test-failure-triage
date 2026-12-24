## 결함 리포트 초안 (qwen2.5:1.5b)

- 대상: 정답이 결함인 케이스 7개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 5/7 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 5/5 적중
  - 결함 파일이 로그에 안 나온 케이스: 0/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 12/21줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | AssertionError: parse_ranges('1-5,8') failed | `scenarios/tests/test_parser.py:5` | X | 2/3 |
| D2-r01 | 있음 | Checksum 패키지 오류 | `sut/checksum.py:16` | O | 3/3 |
| D3-r01 | 없음 | Bulk Load with Capacity Constraint Fails to Respect Capacity | `scenarios/tests/test_cache.py:10` | X | 1/3 |
| D4-r01 | 있음 | Timeout Error in Transfer Function | `sut/transfer.py:26` | O | 0/3 |
| D5-r01 | 있음 | Connection Refused Error in Status Service Test | `sut/client.py:12` | O | 2/3 |
| D6-r01 | 있음 | 无法找到文件 '2026-12-24.json' | `sut/exporter.py:11` | O | 2/3 |
| D7-r01 | 있음 | RecursionError: maximum recursion depth exceeded | `sut/config_loader.py:14` | O | 2/3 |

### D1-r01: AssertionError: parse_ranges('1-5,8') failed

**원인 요약 (LLM)**: The test expected the list [1, 2, 3, 4, 5, 8] but received [1, 2, 3, 4, 8, 5]. The value 8 was not included in the expected result.

**의심 위치 (LLM)**: `scenarios/tests/test_parser.py:5`

**근거 (LLM 인용)**
- `def test_parse_ranges_inclusive():`
- `    assert parse_ranges('1-5,8') == [1, 2, 3, 4, 5, 8]`
- `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8]`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_parser.py::test_parse_ranges_inclusive 60`
4. 실제 결과: `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8]` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D2-r01: Checksum 패키지 오류

**원인 요약 (LLM)**: 결과적으로 패키지의 `packet_checksum` 함수에서 `Segmentation fault` 오류가 발생했습니다. 이는 프로그램이 메모리에 대한 잘못된 접근을 시도한 결과 발생했습니다.

**의심 위치 (LLM)**: `sut/checksum.py:16`

**근거 (LLM 인용)**
- `File "/app/sut/checksum.py", line 16 in packet_checksum`
- `File "/app/scenarios/tests/test_checksum.py", line 5 in test_checksum_empty_payload`
- `File "/usr/local/lib/python3.12/site-packages/_pytest/python.py", line 159 in pytest_pyfunc_call`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_checksum.py::test_checksum_empty_payload 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 139)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D3-r01: Bulk Load with Capacity Constraint Fails to Respect Capacity

**원인 요약 (LLM)**: The test failed because the bulk load operation did not respect the capacity constraint specified in the test case.

**의심 위치 (LLM)**: `scenarios/tests/test_cache.py:10`

**근거 (LLM 인용)**
- `scenarios/tests/test_cache.py::test_bulk_load_respects_capacity [cache] inserted=1000 size=1000 capacity=1000 rss_mb=95`
- `scenarios/tests/test_cache.py::test_bulk_load_respects_capacity [cache] inserted=2000 size=2000 capacity=1000 rss_mb=157`
- `scenarios/tests/test_cache.py::test_bulk_load_respects_capacity [cache] inserted=3000 size=3000 capacity=1000 rss_mb=220`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out --memory=256m --memory-swap=256m test-failure-triage-sut:latest scenarios/tests/test_cache.py::test_bulk_load_respects_capacity 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 137)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- 제약 없이 실행: 실패
- docker 제약: --memory=256m --memory-swap=256m

### D4-r01: Timeout Error in Transfer Function

**원인 요약 (LLM)**: The test encountered a timeout while executing the `settle_both_ways` function. The `transfer` function was called twice, but the second call did not complete within the specified timeout of 15 seconds.

**의심 위치 (LLM)**: `sut/transfer.py:26`

**근거 (LLM 인용)**
- `def settle_both_ways(a, b, 10):`
- `    t1 = Thread(target=transfer_a_to_b, args=(a, b, 10))`
- `    t1.start()`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total 15`
4. 실제 결과: `Failed: Timeout >15.0s` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D5-r01: Connection Refused Error in Status Service Test

**원인 요약 (LLM)**: The test encountered a ConnectionRefusedError when attempting to connect to the status service at 127.0.0.1:8081. This indicates that the service is not listening on the expected port or the connection is being refused.

**의심 위치 (LLM)**: `sut/client.py:12`

**근거 (LLM 인용)**
- `INFO     sut.client:client.py:12 connecting to status service 127.0.0.1:8081`
- `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:8080`
- `INFO     status_service:test_client.py:36 status service listening on 127.0.0.1:8081`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_client.py::test_fetch_status 60`
4. 실제 결과: `ConnectionRefusedError: [Errno 111] Connection refused` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D6-r01: 无法找到文件 '2026-12-24.json'

**원인 요약 (LLM)**: 测试脚本尝试在 '/work/exports/2026/12/' 目录下查找 '2026-12-24.json' 文件，但该文件不存在。

**의심 위치 (LLM)**: `sut/exporter.py:11`

**근거 (LLM 인용)**
- `def export_daily(stats: dict, day: str, work_dir: str = WORK_DIR) -> str:`
- `    year, month, _ = day.split('-')`
- `    path = os.path.join(work_dir, "exports", year, month, f"{day}.json")`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_exporter.py::test_export_daily_stats 60`
4. 실제 결과: `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D7-r01: RecursionError: maximum recursion depth exceeded

**원인 요약 (LLM)**: The test encountered a RecursionError due to an infinite recursion in the `resolve` function.

**의심 위치 (LLM)**: `sut/config_loader.py:14`

**근거 (LLM 인용)**
- `def test_resolve_base_config():
>       conf = resolve("base")
`
- `sut/config_loader.py:5: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
`
- `sut/config_loader.py:14: in resolve
    merged.update(resolve(inc, configs))
`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_config_loader.py::test_resolve_base_config 60`
4. 실제 결과: `RecursionError: maximum recursion depth exceeded` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### 실행 정보

- 모드: ollama, 모델: qwen2.5:1.5b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 3.8초
