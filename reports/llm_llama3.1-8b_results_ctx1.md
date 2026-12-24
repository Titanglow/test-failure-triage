## LLM 분류기 (llama3.1:8b) [+ 같은 조건 재실행 1회]

- 전체 정확도: 11/19 (58%)
- 클래스별: 결함 4/7 (57%), 환경 6/7 (86%), 플래키 1/5 (20%)
- 난이도별: 쉬움 6/7 (86%), 애매함 5/12 (42%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 4 | 3 | 0 | 0 | 0 |
| 환경 | 1 | 6 | 0 | 0 | 0 |
| 플래키 | 4 | 0 | 1 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `E       AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8] / E        ` |
| D2-r01 | easy | 결함 | 환경 X |  `Current thread 0x0000748daaf2f340 (most recent call first): / [cgroup] memory.pe` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.peak: 7897088 / [cgroup] memory.events: low 0 \| high 0 \| max 0` |
| D4-r01 | ambiguous | 결함 | 환경 X |  `Timeout >15.0s / self._wait_for_tstate_lock(self, block=True, timeout=-1): / if ` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `E               ConnectionRefusedError: [Errno 111] Connection refused / sock.co` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `E       FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2` |
| D7-r01 | easy | 결함 | 결함 O |  `E   RecursionError: maximum recursion depth exceeded / !!! Recursion detected (s` |
| F1-r03 | easy | 플래키 | 플래키 O |  `E       AssertionError: job not finished after fixed 0.15s sleep / E       asser` |
| F2-r01 | ambiguous | 플래키 | 결함 X |  `E       assert 1500 == 2000 / E        +  where 1500 = <sut.counter.HitCounter o` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `E       AssertionError: assert 5 == 30 / E        +  where 5 = <function get at ` |
| F4-r01 | ambiguous | 플래키 | 결함 X |  `E       AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / E   ` |
| F5-r02 | ambiguous | 플래키 | 결함 X |  `E       AssertionError: assert ['dut-b:ok', 'dut-a:ok'] == ['dut-a:ok', 'dut-b:o` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / for res in _s` |
| V2-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 28] No space left on device / path = write_report("report.bin", ` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.max: 67108864 / [cgroup] memory.peak: 67108864 / [pytest] exit_c` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `Fatal Python error: Segmentation fault / Current thread 0x000071c6eed26340 (most` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `FAILED scenarios/tests/test_digest.py::test_digest_all_blocks - Failed: Timeo...` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / os.makedirs(os.path.j` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `cgroup] memory.peak: 35807232 / cgroup] memory.events: low 0 \| high 0 \| max 0 ` |

### 실행 정보

- 모드: ollama, 모델: llama3.1:8b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1466, 최대 4096
- 응답 시간(성공 건): 평균 10.6초, 최대 65.3초
