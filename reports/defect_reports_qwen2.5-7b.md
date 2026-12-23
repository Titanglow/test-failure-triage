## 결함 리포트 초안 (qwen2.5:7b)

- 대상: 정답이 결함인 케이스 5개 (분류기 결과와 무관하게 리포트 품질만 봄)
- 의심 위치 적중: 4/5 (의심 위치의 파일 이름이 실제 결함 파일과 같은지)
  - 결함 파일이 로그에 나온 케이스: 3/3 적중
  - 결함 파일이 로그에 안 나온 케이스: 0/2만 '알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)
- 근거 인용 일치: 15/15줄 (인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)
- LLM 실패(llm_error): 0건 (적중 실패로 셈)

| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |
|---|---|---|---|---|---|
| D1-r01 | 없음 | parse_ranges 함수에서 5가 누락되어 AssertionError 발생 | `sut/scenarios/parser.py:parse_ranges` | O | 3/3 |
| D2-r01 | 있음 | checksum.py: packet_checksum 함수에서 발생한 segmentation fault | `sut/checksum.py:packet_checksum` | O | 3/3 |
| D3-r01 | 없음 | test_bulk_load_respects_capacity 실패: 메모리 초과로 인한 테스트 중단 | `scenarios/tests/test_cache.py:bar` | X | 3/3 |
| D4-r01 | 있음 | Timeout 발생: transfer-a-to-b 스레드가 15초 내에 종료되지 않음 | `sut/transfer.py:26` | O | 3/3 |
| D5-r01 | 있음 | ConnectionRefusedError 발생: client.py:13에서 127.0.0.1:8081에 연결할 수 없음 | `sut/client.py:13` | O | 3/3 |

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

**원인 요약 (LLM)**: packet_checksum 함수에서 발생한 segmentation fault는 인수 처리 또는 메모리 관리 문제로 인한 것으로 추정됩니다. 함수 내부에서 잘못된 인덱스 접근이나 메모리 할당 오류가 발생할 수 있습니다.

**의심 위치 (LLM)**: `sut/checksum.py:packet_checksum`

**근거 (LLM 인용)**
- `  File "/app/sut/checksum.py", line 16 in packet_checksum`
- `  File "/app/scenarios/tests/test_checksum.py", line 5 in test_checksum_empty_payload`
- `  File "/usr/local/lib/python3.12/site-packages/_pytest/python.py", line 159 in pytest_pyfunc_call`

**재현 스텝 (하네스 기록)**
1. 저장소를 커밋 `2935042`로 받는다.
2. `docker build -t test-failure-triage-sut:latest -f harness/Dockerfile .`
3. `docker run --rm -v <결과 폴더>:/out test-failure-triage-sut:latest scenarios/tests/test_checksum.py::test_checksum_empty_payload 60`
4. 실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료) (컨테이너 종료 코드 139)

**실행 환경 (하네스 기록)**
- 재현율: 5/5회 실패
- docker 제약: 없음

### D3-r01: test_bulk_load_respects_capacity 실패: 메모리 초과로 인한 테스트 중단

**원인 요약 (LLM)**: 테스트에서 데이터를 대량으로 로드하면서 메모리 사용량이 캐시 용량을 초과하여 메모리 제한이 발생하여 테스트가 중단되었습니다.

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

### D4-r01: Timeout 발생: transfer-a-to-b 스레드가 15초 내에 종료되지 않음

**원인 요약 (LLM)**: test_settle_both_ways_keeps_total 테스트에서 transfer-a-to-b 스레드가 15초 내에 정상적으로 종료되지 않아 Timeout 예외가 발생했습니다. 이는 스레드가 예상보다 더 오래 실행되었거나, lock이 정상적으로 해제되지 않았을 가능성이 있습니다.

**의심 위치 (LLM)**: `sut/transfer.py:26`

**근거 (LLM 인용)**
- `scenarios/tests/test_transfer.py:6: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
sut/transfer.py:26: in settle_both_ways
    t1.join()`
- `Failed: Timeout >15.0s`
- `scenarios/tests/test_transfer.py:6: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
sut/transfer.py:26: in settle_both_ways
    t1.join()`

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

### 실행 정보

- 모드: ollama, 모델: qwen2.5:7b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰
- 응답 시간(성공 건): 평균 4.6초
