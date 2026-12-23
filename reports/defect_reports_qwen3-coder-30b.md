## 결함 리포트 초안 (qwen3-coder:30b)

- 대상: 정답이 결함인 케이스 5개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 3/5 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 3/3 적중
  - 결함 파일이 로그에 안 나온 케이스: 1/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 15/15줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | parse_ranges 함수가 범위 끝값을 포함하지 않음 | `scenarios/tests/test_parser.py:parse_ranges` | X | 3/3 |
| D2-r01 | 있음 | 빈 페이로드 체크섬 처리 시 segmentation fault 발생 | `sut/checksum.py:packet_checksum` | O | 3/3 |
| D3-r01 | 없음 | 캐시 용량 제한 무시, 메모리 초과로 인한 테스트 종료 | `알 수 없음` | X | 3/3 |
| D4-r01 | 있음 | 교착 상태로 인한 타임아웃 - transfer.py에서 락 경합 발생 | `sut/transfer.py:transfer` | O | 3/3 |
| D5-r01 | 있음 | 테스트 실패: status service 연결 거부, 포트 8081 대신 8080 사용 필요 | `sut/client.py:fetch_status` | O | 3/3 |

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

### D2-r01: 빈 페이로드 체크섬 처리 시 segmentation fault 발생

**원인 요약 (LLM)**: 빈 페이로드를 처리하는 test_checksum_empty_payload 테스트에서 checksum.py의 packet_checksum 함수가 segmentation fault를 일으켰다. 이는 메모리 접근 오류로 보이며, 입력 데이터가 비어있을 때 함수 내부에서 잘못된 메모리 참조가 발생한 것으로 추정된다.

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

### D3-r01: 캐시 용량 제한 무시, 메모리 초과로 인한 테스트 종료

**원인 요약 (LLM)**: 테스트는 캐시 용량을 초과하는 데이터를 삽입하면서 메모리 사용량이 증가했다. 시스템의 메모리 제한을 초과하여 프로세스가 SIGKILL 신호로 종료되었다. 캐시 구현이 용량 제한을 제대로 적용하지 못한 것으로 보인다.

**의심 위치 (LLM)**: `알 수 없음`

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

### 실행 정보

- 모드: ollama, 모델: qwen3-coder:30b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 8.9초
