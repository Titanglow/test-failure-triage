## 결함 리포트 초안 (llama3.1:8b)

- 대상: 정답이 결함인 케이스 7개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 5/7 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 5/5 적중
  - 결함 파일이 로그에 안 나온 케이스: 1/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 19/21줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | test_parse_ranges_inclusive 함수에서 parse_ranges 함수가 잘못된 결과를 반환하는 오류 | `scenarios/tests/test_parser.py:test_parse_ranges_inclusive` | X | 3/3 |
| D2-r01 | 있음 | Segmentation fault during packet_checksum in test_checksum_empty_payload | `sut/checksum.py:packet_checksum` | O | 3/3 |
| D3-r01 | 없음 | pytest 프로세스가 결과를 쓰기 전에 종료됨: signal 9 | `알 수 없음` | X | 3/3 |
| D4-r01 | 있음 | Timeout 발생: settle_both_ways 함수 내의 lock.acquire() 호출이 15초 이상 소요됨 | `sut/transfer.py:transfer` | O | 2/3 |
| D5-r01 | 있음 | ConnectionRefusedError: Connection refused when connecting to status service | `sut/client.py:fetch_status` | O | 3/3 |
| D6-r01 | 있음 | FileNotFoundError: '/work/exports/2026/12/2026-12-24.json' not found during test_export_daily_stats | `sut/exporter.py:export_daily` | O | 2/3 |
| D7-r01 | 있음 | RecursionError: maximum recursion depth exceeded in test_resolve_base_config | `sut/config_loader.py:14: in resolve` | O | 3/3 |

### D1-r01: test_parse_ranges_inclusive 함수에서 parse_ranges 함수가 잘못된 결과를 반환하는 오류

**원인 요약 (LLM)**: parse_ranges 함수가 잘못된 결과를 반환하는 오류가 발생했습니다. 함수는

**의심 위치 (LLM)**: `scenarios/tests/test_parser.py:test_parse_ranges_inclusive`

**근거 (LLM 인용)**
- `E       AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8]`
- `E         At index 4 diff: 8 != 5`
- `E         Right contains one more item: 8`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_parser.py::test_parse_ranges_inclusive 60`
4. 실제 결과: `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8]` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D2-r01: Segmentation fault during packet_checksum in test_checksum_empty_payload

**원인 요약 (LLM)**: packet_checksum 함수에서 segmentation fault가 발생하여 테스트가 실패했다. 정확한 원인은 알 수 없지만, packet_checksum 함수에서 메모리 오류가 발생한 것으로 추정된다.

**의심 위치 (LLM)**: `sut/checksum.py:packet_checksum`

**근거 (LLM 인용)**
- `Current thread 0x0000748daaf2f340 (most recent call first):`
- `  File "/app/sut/checksum.py", line 16 in packet_checksum`
- `  File "/app/scenarios/tests/test_checksum.py", line 5 in test_checksum_empty_payload`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_checksum.py::test_checksum_empty_payload 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 139)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D3-r01: pytest 프로세스가 결과를 쓰기 전에 종료됨: signal 9

**원인 요약 (LLM)**: pytest 프로세스가 결과를 쓰기 전에 종료되었습니다. 시스템 리소스 부족으로 인해 signal 9이 발생했습니다.

**의심 위치 (LLM)**: `알 수 없음`

**근거 (LLM 인용)**
- `============================= test session starts ==============================`
- `[pytest] exit_code=-9 (killed by signal 9) elapsed_sec=0.27`
- `[container] exit_code=137`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out --memory=256m --memory-swap=256m test-failure-triage-sut:latest scenarios/tests/test_cache.py::test_bulk_load_respects_capacity 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 137)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- 제약 없이 실행: 실패
- docker 제약: --memory=256m --memory-swap=256m

### D4-r01: Timeout 발생: settle_both_ways 함수 내의 lock.acquire() 호출이 15초 이상 소요됨

**원인 요약 (LLM)**: settle_both_ways 함수 내의 lock.acquire() 호출이 15초 이상 소요되면서 Timeout 오류가 발생함. 이 오류는 lock.acquire() 함수의 timeout 옵션을 15초로 설정한 것과 관련이 있음.

**의심 위치 (LLM)**: `sut/transfer.py:transfer`

**근거 (LLM 인용)**
- `File "/usr/local/lib/python3.12/threading.py", line 1169, in _wait_for_tstate_lock
    if lock.acquire(block, timeout):`
- `E           Failed: Timeout >15.0s`
- `self = <Thread(transfer-a-to-b, stopped daemon 139963194635968)>, block = True`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total 15`
4. 실제 결과: `Failed: Timeout >15.0s` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D5-r01: ConnectionRefusedError: Connection refused when connecting to status service

**원인 요약 (LLM)**: ConnectionRefusedError 발생은 status service와 client가 연결을 시도할 때 발생합니다. client는 status service에 연결을 시도하지만 status service는 연결을 거부합니다.

**의심 위치 (LLM)**: `sut/client.py:fetch_status`

**근거 (LLM 인용)**
- `INFO     sut.client:client.py:12 connecting to status service 127.0.0.1:8081`
- `E       ConnectionRefusedError: [Errno 111] Connection refused`
- `=========================== short test summary info ============================
FAILED scenarios/tests/test_client.py::test_fetch_status - ConnectionRefusedE...`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_client.py::test_fetch_status 60`
4. 실제 결과: `ConnectionRefusedError: [Errno 111] Connection refused` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D6-r01: FileNotFoundError: '/work/exports/2026/12/2026-12-24.json' not found during test_export_daily_stats

**원인 요약 (LLM)**: export_daily 함수에서 '/work/exports/2026/12/2026-12-24.json' 파일을 생성하려고 할 때 FileNotFoundError가 발생했다. 이 파일은 export_daily 함수에서 year, month, day을 분리하여 path를 생성할 때 잘못된 경로를 사용한 것 같다.

**의심 위치 (LLM)**: `sut/exporter.py:export_daily`

**근거 (LLM 인용)**
- `E       FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'`
- `    def export_daily(stats: dict, day: str, work_dir: str = WORK_DIR) -> str:`
- `        year, month, _ = day.split('-')
        path = os.path.join(work_dir, "exports", year, month, f"{day}.json")`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_exporter.py::test_export_daily_stats 60`
4. 실제 결과: `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D7-r01: RecursionError: maximum recursion depth exceeded in test_resolve_base_config

**원인 요약 (LLM)**: resolve 함수 내부에서 recursion이 발생하여 maximum recursion depth를 초과하는 오류가 발생했습니다. resolve 함수는 자기 자신을 호출하는 코드가 있기 때문입니다.

**의심 위치 (LLM)**: `sut/config_loader.py:14: in resolve`

**근거 (LLM 인용)**
- `E   RecursionError: maximum recursion depth exceeded`
- `!!! Recursion detected (same locals & position)`
- `sut/config_loader.py:14: in resolve`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_config_loader.py::test_resolve_base_config 60`
4. 실제 결과: `RecursionError: maximum recursion depth exceeded` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### 실행 정보

- 모드: ollama, 모델: llama3.1:8b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 3.9초
