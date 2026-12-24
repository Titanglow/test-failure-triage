## 결함 리포트 초안 (gemma4:12b)

- 대상: 정답이 결함인 케이스 7개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 5/7 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 5/5 적중
  - 결함 파일이 로그에 안 나온 케이스: 1/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 21/21줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | parse_ranges 함수에서 '1-5' 범위 처리 시 5가 누락되는 결함 | `알 수 없음` | X | 3/3 |
| D2-r01 | 있음 | test_checksum_empty_payload 실행 중 Segmentation fault 발생 (sut/checksum.py:16) | `sut/checksum.py:packet_checksum` | O | 3/3 |
| D3-r01 | 없음 | Bulk load 테스트 중 메모리 제한 초과로 인한 OOM Kill 발생 (test_cache.py) | `scenarios/tests/test_cache.py:test_bulk_load_respects_capacity` | X | 3/3 |
| D4-r01 | 있음 | Deadlock during settle_both_ways: Timeout at dst.lock in transfer | `sut/transfer.py:16` | O | 3/3 |
| D5-r01 | 있음 | ConnectionRefusedError 발생: 클라이언트가 8081 포트로 연결 시도 중 실패 | `sut/client.py:13` | O | 3/3 |
| D6-r01 | 있음 | FileNotFoundError: /work/exports/2026/12/ 경로 부재로 인한 파일 생성 실패 | `sut/exporter.py:11` | O | 3/3 |
| D7-r01 | 있음 | RecursionError: resolve 함수 내 재귀 호출로 인한 최대 깊이 초과 (sut/config_loader.py:14) | `sut/config_loader.py:14` | O | 3/3 |

### D1-r01: parse_ranges 함수에서 '1-5' 범위 처리 시 5가 누락되는 결함

**원인 요약 (LLM)**: parse_ranges("1-5,8") 호출 시 기대값은 [1, 2, 3, 4, 5, 8]이나 실제 결과는 [1, 2, 3, 4, 8]로 반환됨. '1-5' 범위의 끝값인 5가 결과 리스트에 포함되지 않는 것으로 보아 범위 처리 로직의 경계값 오류가 추정됨.

**의심 위치 (LLM)**: `알 수 없음`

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

### D2-r01: test_checksum_empty_payload 실행 중 Segmentation fault 발생 (sut/checksum.py:16)

**원인 요약 (LLM)**: test_checksum_empty_payload 테스트 케이스 실행 중 packet_checksum 함수에서 Segmentation fault(Signal 11)가 발생하여 프로세스가 종료되었습니다. 빈 페이로드(empty payload) 처리 과정에서 잘못된 메모리 접근이 발생한 것으로 추정됩니다.

**의심 위치 (LLM)**: `sut/checksum.py:packet_checksum`

**근거 (LLM 인용)**
- `scenarios/tests/test_checksum.py::test_checksum_empty_payload Fatal Python error: Segmentation fault`
- `File "/app/sut/checksum.py", line 16 in packet_checksum`
- `[pytest] exit_code=-11 (killed by signal 11) elapsed_sec=0.32`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_checksum.py::test_checksum_empty_payload 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 139)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D3-r01: Bulk load 테스트 중 메모리 제한 초과로 인한 OOM Kill 발생 (test_cache.py)

**원인 요약 (LLM)**: 캐시 데이터 삽입 시 설정된 capacity(1000)를 초과하여 데이터가 계속 삽입됨(inserted=3000). 이로 인해 메모리 사용량이 증가하여 cgroup의 memory.max 제한에 도달했고, 시스템에 의해 프로세스가 OOM Kill(signal 9) 당함.

**의심 위치 (LLM)**: `scenarios/tests/test_cache.py:test_bulk_load_respects_capacity`

**근거 (LLM 인용)**
- `[cache] inserted=3000 size=3000 capacity=1000 rss_mb=220`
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

### D4-r01: Deadlock during settle_both_ways: Timeout at dst.lock in transfer

**원인 요약 (LLM)**: Two threads (transfer-b-to-a and transfer-a-to-b) are both attempting to acquire a lock on the destination account (dst.lock) simultaneously. This suggests a classic deadlock situation where each thread holds one lock and waits for the other, causing the test to exceed the 15s timeout.

**의심 위치 (LLM)**: `sut/transfer.py:16`

**근거 (LLM 인용)**
- `File "/app/sut/transfer.py", line 16, in transfer
    with dst.lock:`
- `scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total +++++++++++++++++++++++++++++++++++ Timeout ++++++++++++++++++++++++++++++++++++`
- `E Failed: Timeout >15.0s`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_transfer.py::test_settle_both_ways_keeps_total 15`
4. 실제 결과: `Failed: Timeout >15.0s` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D5-r01: ConnectionRefusedError 발생: 클라이언트가 8081 포트로 연결 시도 중 실패

**원인 요약 (LLM)**: status_service는 8080 포트에서 리스닝 중이나, sut.client는 8081 포트로 연결을 시도하고 있습니다. 포트 불일치로 인해 ConnectionRefusedError가 발생한 것으로 추정됩니다.

**의심 위치 (LLM)**: `sut/client.py:13`

**근거 (LLM 인용)**
- `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:8080`
- `INFO     sut.client:client.py:12 connecting to status service 127.0.0.1:8081`
- `E               ConnectionRefusedError: [Errno 111] Connection refused`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_client.py::test_fetch_status 60`
4. 실제 결과: `ConnectionRefusedError: [Errno 111] Connection refused` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D6-r01: FileNotFoundError: /work/exports/2026/12/ 경로 부재로 인한 파일 생성 실패

**원인 요약 (LLM)**: export_daily 함수가 지정된 경로에 파일을 쓰려고 시도했으나, 상위 디렉토리 구조가 존재하지 않아 FileNotFoundError가 발생했습니다. 시스템 로그상 /work 디렉토리는 존재하지만, 하위의 exports/2026/12 경로가 자동으로 생성되지 않은 것으로 추정됩니다.

**의심 위치 (LLM)**: `sut/exporter.py:11`

**근거 (LLM 인용)**
- `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'`
- `path = os.path.join(work_dir, "exports", year, month, f"{day}.json")`
- `with open(path, "w", encoding="utf-8") as f:`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `d636429`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_exporter.py::test_export_daily_stats 60`
4. 실제 결과: `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2026-12-24.json'` (컨테이너 종료 코드 1)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D7-r01: RecursionError: resolve 함수 내 재귀 호출로 인한 최대 깊이 초과 (sut/config_loader.py:14)

**원인 요약 (LLM)**: resolve 함수가 자기 자신을 재귀적으로 호출하는 과정에서 종료 조건이 충족되지 않거나 순환 참조가 발생하여 RecursionError가 발생했습니다. 스택 트레이스상 동일한 위치에서 반복적인 호출이 발생하고 있습니다.

**의심 위치 (LLM)**: `sut/config_loader.py:14`

**근거 (LLM 인용)**
- `sut/config_loader.py:14: in resolve`
- `    merged.update(resolve(inc, configs))`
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

- 모드: ollama, 모델: gemma4:12b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 5.0초
