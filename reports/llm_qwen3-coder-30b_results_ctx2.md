## LLM 분류기 (qwen3-coder:30b) [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 15/19 (79%)
- 클래스별: 결함 6/7 (86%), 환경 6/7 (86%), 플래키 3/5 (60%)
- 난이도별: 쉬움 7/7 (100%), 애매함 8/12 (67%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 6 | 1 | 0 | 0 | 0 |
| 환경 | 1 | 6 | 0 | 0 | 0 |
| 플래키 | 2 | 0 | 3 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `assert parse_ranges("1-5,8") == [1, 2, 3, 4, 5, 8] / AssertionError: assert [1, ` |
| D2-r01 | easy | 결함 | 결함 O |  `Fatal Python error: Segmentation fault / exit_code=-11 (killed by signal 11) / p` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.max: 268435456 / [pytest] exit_code=-9 (killed by signal 9) / co` |
| D4-r01 | ambiguous | 결함 | 결함 O |  `Failed: Timeout >15.0s / self._target(*self._args, **self._kwargs) File "/app/su` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2` |
| D7-r01 | easy | 결함 | 결함 O |  `E   RecursionError: maximum recursion depth exceeded / !!! Recursion detected (s` |
| F1-r03 | easy | 플래키 | 플래키 O |  `assert False / job not finished after fixed 0.15s sleep / same conditions, re-ru` |
| F2-r01 | ambiguous | 플래키 | 결함 X |  `assert 1500 == 2000 / test_parallel_hits_are_counted FAILED / same conditions, s` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert 5 == 30 / test_default_timeout FAILED / same conditions, ` |
| F4-r01 | ambiguous | 플래키 | 플래키 O |  `AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / same conditi` |
| F5-r02 | ambiguous | 플래키 | 플래키 O |  `assert ['dut-b:ok', 'dut-a:ok'] == ['dut-a:ok', 'dut-b:ok'] / same conditions, r` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / net] nameserv` |
| V2-r01 | easy | 환경 | 환경 O |  `[disk] /work: total=1048576 used=0 free=1048576 / [disk] /work: total=1048576 us` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.max: 67108864 / [cgroup] memory.events: low 0 \| high 0 \| max 4` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `Fatal Python error: Segmentation fault / pytest] exit_code=-11 (killed by signal` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `FAILED scenarios/tests/test_digest.py::test_digest_all_blocks - Failed: Timeo...` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / /work: total=10811011` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `RuntimeError: can't start new thread / [ulimit] nofile: soft=1048576 hard=104857` |

### 실행 정보

- 모드: ollama, 모델: qwen3-coder:30b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1837, 최대 4632
- 응답 시간(성공 건): 평균 21.4초, 최대 22.3초
