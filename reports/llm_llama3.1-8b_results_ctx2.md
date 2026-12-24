## LLM 분류기 (llama3.1:8b) [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 11/19 (58%)
- 클래스별: 결함 5/7 (71%), 환경 5/7 (71%), 플래키 1/5 (20%)
- 난이도별: 쉬움 7/7 (100%), 애매함 4/12 (33%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 5 | 1 | 1 | 0 | 0 |
| 환경 | 2 | 5 | 0 | 0 | 0 |
| 플래키 | 4 | 0 | 1 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `E       AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8] / E        ` |
| D2-r01 | easy | 결함 | 결함 O |  `  File "/app/sut/checksum.py", line 16 in packet_checksum /   File "/app/scenari` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.events: low 0 \| high 0 \| max 47 \| oom 1 \| oom_kill 1 \| oom_` |
| D4-r01 | ambiguous | 결함 | 플래키 X |  `Timeout >15.0s / self._tstate_lock.acquire(block, timeout): / Failed: Timeout >1` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `INFO     sut.client:client.py:12 connecting to status service 127.0.0.1:8081 / E` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `E       FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2` |
| D7-r01 | easy | 결함 | 결함 O |  `E   RecursionError: maximum recursion depth exceeded / !!! Recursion detected (s` |
| F1-r03 | easy | 플래키 | 플래키 O |  `E       AssertionError: job not finished after fixed 0.15s sleep / E       asser` |
| F2-r01 | ambiguous | 플래키 | 결함 X |  `E       assert 1500 == 2000 / E        +  where 1500 = <sut.counter.HitCounter o` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert 5 == 30 / where 5 = <function get at 0x70fc72139bc0>('tim` |
| F4-r01 | ambiguous | 플래키 | 결함 X |  `E       AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / E   ` |
| F5-r02 | ambiguous | 플래키 | 결함 X |  `E       AssertionError: assert ['dut-b:ok', 'dut-a:ok'] == ['dut-a:ok', 'dut-b:o` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / for res in _s` |
| V2-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 28] No space left on device / cgroup] memory.max: max / cgroup] ` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.events: low 0 \| high 0 \| max 46 \| oom 1 \| oom_kill 1 \| oom_` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `Fatal Python error: Segmentation fault /   File "/app/sut/tree.py", line 13 in c` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `cgroup] memory.max: max / cgroup] memory.peak: 31715328 / FAILED scenarios/tests` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / os.makedirs(os.path.j` |
| V7-r01 | ambiguous | 환경 | 결함 X |  `RuntimeError: can't start new thread / self._target(*self._args, **self._kwargs)` |

### 실행 정보

- 모드: ollama, 모델: llama3.1:8b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1499, 최대 4129
- 응답 시간(성공 건): 평균 3.7초, 최대 7.9초
