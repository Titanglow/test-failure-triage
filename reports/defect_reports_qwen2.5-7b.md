## 결함 리포트 초안 (qwen2.5:7b)

- 대상: 정답이 결함인 케이스 7개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 6/7 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 5/5 적중
  - 결함 파일이 로그에 안 나온 케이스: 0/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 16/19줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | parse_ranges 함수에서 5가 누락되어 AssertionError 발생 | `sut/scenarios/parser.py:parse_ranges` | O | 3/3 |
| D2-r01 | 있음 | checksum.py: packet_checksum 함수에서 발생한 segmentation fault | `sut/checksum.py:packet_checksum` | O | 2/2 |
| D3-r01 | 없음 | test_bulk_load_respects_capacity 실패: 메모리 초과로 인한 테스트 중단 | `scenarios/tests/test_cache.py:bar` | X | 3/3 |
| D4-r01 | 있음 | Timeout 발생: transfer-a-to-b 스레드가 15초 내에 종료되지 않음 (transfer.py:16) | `sut/transfer.py:16` | O | 2/3 |
| D5-r01 | 있음 | ConnectionRefusedError 발생: client.py:13에서 127.0.0.1:8081에 연결할 수 없음 | `sut/client.py:13` | O | 3/3 |
| D6-r01 | 있음 | export_daily_stats 실패: '/work/exports/2026/12/2026-12-24.json' 파일 없음 | `sut/exporter.py:export_daily` | O | 1/3 |
| D7-r01 | 있음 | RecursionError 발생: config_loader.py의 resolve 함수에서 최대 재귀 깊이 초과 | `sut/config_loader.py:resolve` | O | 2/2 |

### D1-r01: parse_ranges 함수에서 5가 누락되어 AssertionError 발생

**원인 요약 (LLM)**: parse_ranges 함수가 입력 문자열 '1-5,8'을 처리할 때, 범위 '1-5'를 포함하는 정수 리스트를 생성하지만, 범위의 끝 값 5가 누락되어 결과가 예상과 다름으로 AssertionError가 발생.

**의심 위치 (LLM)**: `sut/scenarios/parser.py:parse_ranges`

**근거 (LLM 인용)**
- `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8]`
- `At index 4 diff: 8 != 5`
- `Right contains one more item: 8`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_parser.py::test_parse_ranges_inclusive 60`
4. 실제 결과: `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8]` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D2-r01: checksum.py: packet_checksum 함수에서 발생한 segmentation fault

**원인 요약 (LLM)**: packet_checksum 함수에서 발생한 segmentation fault는 likely 인덱스 오버플로우 또는 배열 범위 초과로 인한 것으로 추정됩니다. 함수 내에서 배열이나 문자열을 처리하는 과정에서 잘못된 인덱스가 사용되었을 가능성이 있습니다.

**의심 위치 (LLM)**: `sut/checksum.py:packet_checksum`

**근거 (LLM 인용)**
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

### D3-r01: test_bulk_load_respects_capacity 실패: 메모리 초과로 인한 테스트 중단

**원인 요약 (LLM)**: 테스트에서 데이터를 대량으로 로드하면서 메모리 사용량이 캐시 용량을 초과하여 메모리 제한이 발생했으며, 이로 인해 테스트가 중단되었습니다.

**의심 위치 (LLM)**: `scenarios/tests/test_cache.py:bar`

**근거 (LLM 인용)**
- `[cache] inserted=1000 size=1000 capacity=1000 rss_mb=95`
- `[cache] inserted=2000 size=2000 capacity=1000 rss_mb=157`
- `[cache] inserted=3000 size=3000 capacity=1000 rss_mb=220`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out --memory=256m --memory-swap=256m test-failure-triage-sut:latest scenarios/tests/test_cache.py::test_bulk_load_respects_capacity 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 137)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- 제약 없이 실행: 실패
- docker 제약: --memory=256m --memory-swap=256m

### D4-r01: Timeout 발생: transfer-a-to-b 스레드가 15초 내에 종료되지 않음 (transfer.py:16)

**원인 요약 (LLM)**: 스레드 transfer-a-to-b가 15초 내에 정상적으로 종료되지 않아 Timeout 예외가 발생했습니다. 이는 transfer.py 파일의 16행에서 lock을 획득하지 못한 것으로 추정됩니다.

**의심 위치 (LLM)**: `sut/transfer.py:16`

**근거 (LLM 인용)**
- `  File "/app/sut/transfer.py", line 16, in transfer
    with dst.lock:`
- `  File "/usr/local/lib/python3.12/threading.py", line 1149, in join
    self._wait_for_tstate_lock()`
- `E           Failed: Timeout >15.0s`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total 15`
4. 실제 결과: `Failed: Timeout >15.0s` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D5-r01: ConnectionRefusedError 발생: client.py:13에서 127.0.0.1:8081에 연결할 수 없음

**원인 요약 (LLM)**: client.py:13에서 socket.create_connection 함수를 호출하여 127.0.0.1:8081에 연결하려 했으나, ConnectionRefusedError가 발생하여 연결이 실패했습니다. 이는 status_service가 정상적으로 실행되지 않거나, 서비스가 8081 포트에서 실행되지 않아 발생한 것으로 추정됩니다.

**의심 위치 (LLM)**: `sut/client.py:13`

**근거 (LLM 인용)**
- `INFO     sut.client:client.py:12 connecting to status service 127.0.0.1:8081`
- `E               ConnectionRefusedError: [Errno 111] Connection refused`
- `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:8080`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_client.py::test_fetch_status 60`
4. 실제 결과: `ConnectionRefusedError: [Errno 111] Connection refused` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D6-r01: export_daily_stats 실패: '/work/exports/2026/12/2026-12-24.json' 파일 없음

**원인 요약 (LLM)**: export_daily 함수에서 지정된 경로에 파일이 존재하지 않아 FileNotFoundError가 발생했습니다. 함수는 '2026-12-24' 날짜에 대한 통계를 export_daily_stats 함수에서 처리하려고 시도했으나, 해당 경로에 파일이 없어 예외가 발생했습니다.

**의심 위치 (LLM)**: `sut/exporter.py:export_daily`

**근거 (LLM 인용)**
- `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'`
- `path = os.path.join(work_dir, 'exports', year, month, f'{day}.json')`
- `with open(path, 'w', encoding='utf-8') as f:`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_exporter.py::test_export_daily_stats 60`
4. 실제 결과: `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D7-r01: RecursionError 발생: config_loader.py의 resolve 함수에서 최대 재귀 깊이 초과

**원인 요약 (LLM)**: resolve 함수가 재귀적으로 호출되면서 최대 재귀 깊이를 초과하여 RecursionError가 발생했습니다. 이는 resolve 함수 내에서 재귀 호출이 무한히 반복되는 구조가 있는 것으로 추정됩니다.

**의심 위치 (LLM)**: `sut/config_loader.py:resolve`

**근거 (LLM 인용)**
- `sut/config_loader.py:14: in resolve
    merged.update(resolve(inc, configs))`
- `E   RecursionError: maximum recursion depth exceeded`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_config_loader.py::test_resolve_base_config 60`
4. 실제 결과: `RecursionError: maximum recursion depth exceeded` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### 실행 정보

- 모드: ollama, 모델: qwen2.5:7b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 15.1초
