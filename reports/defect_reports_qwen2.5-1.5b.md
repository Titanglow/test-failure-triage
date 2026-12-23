## 결함 리포트 초안 (qwen2.5:1.5b)

- 대상: 정답이 결함인 케이스 5개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 3/5 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 3/3 적중
  - 결함 파일이 로그에 안 나온 케이스: 1/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 5/14줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | AssertionError: parse_ranges('1-5,8') failed | `scenarios/tests/test_parser.py:5` | X | 2/3 |
| D2-r01 | 있음 | Checksum 패키지에서 비어있는 헤더를 처리하는 과정에서 오류 발생 | `checksum.py:packet_checksum` | O | 0/3 |
| D3-r01 | 없음 | Bulk Load 성능 문제 | `bulk_load()` | X | 0/3 |
| D4-r01 | 있음 | Timeout Error in Transfer Function | `sut/transfer.py:26` | O | 1/2 |
| D5-r01 | 있음 | Connection Refused Error in Client Status Service | `sut/client.py:12` | O | 2/3 |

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

### D2-r01: Checksum 패키지에서 비어있는 헤더를 처리하는 과정에서 오류 발생

**원인 요약 (LLM)**: 이 프로젝트에서 헤더가 비어있는 경우에 대해 처리하는 로직이 잘못되어おり, 이로 인해 프로그램이 오류를 발생시킵니다.

**의심 위치 (LLM)**: `checksum.py:packet_checksum`

**근거 (LLM 인용)**
- `packet_checksum() 함수에서 비어있는 헤더를 처리하는 로직이 잘못되어おり, 이로 인해 프로그램이 오류를 발생시킵니다.`
- `예를 들어, 비어있는 헤더를 처리하는 로직이 다음과 같이 작성되어 있습니다:`
- `if not header_data:  # 비어있는 헤더를 처리하는 로직`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_checksum.py::test_checksum_empty_payload 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 139)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D3-r01: Bulk Load 성능 문제

**원인 요약 (LLM)**: bulk_load() 함수에서 capacity 제한이 설정되어 있지 않아, 요청된 크기를 초과하는 데이터를 처리하는 경우에 성능 문제 발생.

**의심 위치 (LLM)**: `bulk_load()`

**근거 (LLM 인용)**
- `bulk_load() 함수에서 capacity 제한이 설정되어 있지 않아, 요청된 크기를 초과하는 데이터를 처리하는 경우에 성능 문제 발생.`
- `bulk_load() 함수에서 capacity 제한이 설정되어 있지 않아, 요청된 크기를 초과하는 데이터를 처리하는 경우에 성능 문제 발생.`
- `bulk_load() 함수에서 capacity 제한이 설정되어 있지 않아, 요청된 크기를 초과하는 데이터를 처리하는 경우에 성능 문제 발생.`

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

**원인 요약 (LLM)**: The test encountered a timeout error while executing the `settle_both_ways` function. The function attempted to join a thread lock, but the timeout was set to 15 seconds, causing the test to fail.

**의심 위치 (LLM)**: `sut/transfer.py:26`

**근거 (LLM 인용)**
- `def settle_both_ways(a, b, 10):`
- `    t1.join()`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total 15`
4. 실제 결과: `Failed: Timeout >15.0s` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D5-r01: Connection Refused Error in Client Status Service

**원인 요약 (LLM)**: The client's attempt to connect to the status service failed due to a connection refused error.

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

### 실행 정보

- 모드: ollama, 모델: qwen2.5:1.5b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 3.2초
