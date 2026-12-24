## 결함 리포트 초안 (qwen3-coder:30b)

- 대상: 정답이 결함인 케이스 7개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 5/7 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 5/5 적중
  - 결함 파일이 로그에 안 나온 케이스: 1/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 21/21줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | parse_ranges 함수가 범위 끝값을 포함하지 않음 | `scenarios/tests/test_parser.py:parse_ranges` | X | 3/3 |
| D2-r01 | 있음 | 체크섬 테스트에서 segmentation fault 발생 | `sut/checksum.py:packet_checksum` | O | 3/3 |
| D3-r01 | 없음 | 캐시 용량 제한 테스트에서 메모리 초과로 인한 프로세스 종료 | `알 수 없음` | X | 3/3 |
| D4-r01 | 있음 | 교착 상태로 인한 타임아웃 - transfer.py에서 락 경합 발생 | `sut/transfer.py:transfer` | O | 3/3 |
| D5-r01 | 있음 | 테스트 실패: status service 연결 거부, 포트 8081 대신 8080 사용 필요 | `sut/client.py:fetch_status` | O | 3/3 |
| D6-r01 | 있음 | export_daily 함수가 존재하지 않는 디렉터리에 파일을 생성하려고 시도함 | `sut/exporter.py:export_daily` | O | 3/3 |
| D7-r01 | 있음 | 설정 로더 재귀 호출로 인한 스택 오버플로 발생 | `sut/config_loader.py:resolve` | O | 3/3 |

### D1-r01: parse_ranges 함수가 범위 끝값을 포함하지 않음

**원인 요약 (LLM)**: parse_ranges 함수가 입력된 범위 문자열을 파싱할 때, 범위의 끝값을 포함하지 않고 있음. 예를 들어 '1-5'는 [1,2,3,4]만 반환하고 5를 포함하지 않음. 이로 인해 테스트가 실패함.

**의심 위치 (LLM)**: `scenarios/tests/test_parser.py:parse_ranges`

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

### D2-r01: 체크섬 테스트에서 segmentation fault 발생

**원인 요약 (LLM)**: 테스트 중에 checksum.py 파일의 packet_checksum 함수가 segmentation fault를 일으켰다. 이는 메모리 접근 오류로 보이며, 입력값이 잘못되었거나 함수 내부 로직에 버그가 있는 것으로 추정된다. 테스트 코드는 빈 페이로드를 전달했지만, 그 처리 방식에서 문제 발생 가능성이 있다.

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

### D3-r01: 캐시 용량 제한 테스트에서 메모리 초과로 인한 프로세스 종료

**원인 요약 (LLM)**: 테스트 중에 캐시 용량 제한을 초과하는 데이터를 대량으로 삽입하면서 메모리 사용량이 cgroup 메모리 제한을 초과함. 이로 인해 시스템에서 프로세스가 SIGKILL 신호(코드 9)로 종료됨. 메모리 이벤트 로그에 oom(Out-Of-Memory) 발생 기록 있음.

**의심 위치 (LLM)**: `알 수 없음`

**근거 (LLM 인용)**
- `[cgroup] memory.peak: 268435456`
- `[cgroup] memory.events: low 0 | high 0 | max 47 | oom 1 | oom_kill 1 | oom_group_kill 0`
- `[pytest] exit_code=-9 (killed by signal 9) elapsed_sec=0.27`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out --memory=256m --memory-swap=256m test-failure-triage-sut:latest scenarios/tests/test_cache.py::test_bulk_load_respects_capacity 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 137)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- 제약 없이 실행: 실패
- docker 제약: --memory=256m --memory-swap=256m

### D4-r01: 교착 상태로 인한 타임아웃 - transfer.py에서 락 경합 발생

**원인 요약 (LLM)**: 두 개의 스레드가 서로 다른 계좌의 락을 기다리며 교착 상태에 빠졌다. 하나의 스레드가 dst.lock을 기다리는 동안 다른 스레드가 src.lock을 기다리고 있어 무한 대기 상태가 되었다. 이로 인해 join() 호출이 타임아웃되었다.

**의심 위치 (LLM)**: `sut/transfer.py:transfer`

**근거 (LLM 인용)**
- `File "/app/sut/transfer.py", line 16, in transfer`
- `with dst.lock:`
- `Failed: Timeout >15.0s`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total 15`
4. 실제 결과: `Failed: Timeout >15.0s` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D5-r01: 테스트 실패: status service 연결 거부, 포트 8081 대신 8080 사용 필요

**원인 요약 (LLM)**: 테스트는 포트 8081에서 실행 중인 status service에 연결하려 했지만, 실제로는 포트 8080에서 서비스가 실행되고 있었다. 이로 인해 연결이 거부되어 테스트가 실패했다. 클라이언트 코드가 잘못된 포트를 사용하고 있다.

**의심 위치 (LLM)**: `sut/client.py:fetch_status`

**근거 (LLM 인용)**
- `INFO     sut.client:client.py:12 connecting to status service 127.0.0.1:8081`
- `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:8080`
- `ConnectionRefusedError: [Errno 111] Connection refused`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_client.py::test_fetch_status 60`
4. 실제 결과: `ConnectionRefusedError: [Errno 111] Connection refused` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D6-r01: export_daily 함수가 존재하지 않는 디렉터리에 파일을 생성하려고 시도함

**원인 요약 (LLM)**: export_daily 함수가 주어진 날짜에 해당하는 디렉터리를 미리 생성하지 않고 파일을 직접 생성하려 하여 FileNotFoundError가 발생했다. 특정 연도와 월의 디렉터리가 존재하지 않아 파일 생성에 실패했다.

**의심 위치 (LLM)**: `sut/exporter.py:export_daily`

**근거 (LLM 인용)**
- `stats = {'failed': 1, 'runs': 12}, day = '2026-12-24', work_dir = '/work'`
- `def export_daily(stats: dict, day: str, work_dir: str = WORK_DIR) -> str:`
- `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_exporter.py::test_export_daily_stats 60`
4. 실제 결과: `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D7-r01: 설정 로더 재귀 호출로 인한 스택 오버플로 발생

**원인 요약 (LLM)**: config_loader.py 파일의 resolve 함수가 무한 재귀적으로 호출되어 스택 오버플로가 발생했다. 특정 설정 파일이 서로를 참조하면서 순환 참조가 발생했기 때문으로 추정된다.

**의심 위치 (LLM)**: `sut/config_loader.py:resolve`

**근거 (LLM 인용)**
- `sut/config_loader.py:14: in resolve`
- `merged.update(resolve(inc, configs))`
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

- 모드: ollama, 모델: qwen3-coder:30b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 11.9초
