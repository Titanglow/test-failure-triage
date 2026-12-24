## LLM 분류기 (qwen2.5:7b)

- 전체 정확도: 10/19 (53%)
- 클래스별: 결함 5/7 (71%), 환경 4/7 (57%), 플래키 1/5 (20%)
- 난이도별: 쉬움 6/7 (86%), 애매함 4/12 (33%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 5 | 1 | 1 | 0 | 0 |
| 환경 | 1 | 4 | 2 | 0 | 0 |
| 플래키 | 4 | 0 | 1 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8] / At index 4 diff: ` |
| D2-r01 | easy | 결함 | 결함 O |  `  File "/app/sut/checksum.py", line 16 in packet_checksum /   File "/app/scenari` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.events: low 0 \| high 0 \| max 47 \| oom 1 \| oom_kill 1 \| oom_` |
| D4-r01 | ambiguous | 결함 | 플래키 X |  `Failed: Timeout >15.0s / self = <Thread(transfer-a-to-b, stopped daemon 13996319` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2` |
| D7-r01 | easy | 결함 | 결함 O |  `E   RecursionError: maximum recursion depth exceeded / sut/config_loader.py:14: ` |
| F1-r03 | easy | 플래키 | 결함 X |  `E       AssertionError: job not finished after fixed 0.15s sleep / E       asser` |
| F2-r01 | ambiguous | 플래키 | 플래키 O |  `threads = [threading.Thread(target=worker) for _ in range(4)] / for t in threads` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert 5 == 30 / 5 = <function get at 0x70fc72139bc0>('timeout_s` |
| F4-r01 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / At index 0 d` |
| F5-r02 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert ['dut-b:ok', 'dut-a:ok'] == ['dut-a:ok', 'dut-b:ok'] / At` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / host = 'pypi.` |
| V2-r01 | easy | 환경 | 환경 O |  `[disk] /work: total=1048576 used=1048576 free=0 / E               OSError: [Errn` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.events: low 0 \| high 0 \| max 46 \| oom 1 \| oom_kill 1 \| oom_` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `  File "/app/sut/tree.py", line 13 in config_tree_depth /   File "/app/scenarios` |
| V5-r01 | ambiguous | 환경 | 플래키 X |  `FAILED scenarios/tests/test_digest.py::test_digest_all_blocks - Failed: Timeout ` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / cgroup] memory.max: m` |
| V7-r01 | ambiguous | 환경 | 플래키 X |  `Exception in thread Thread-1 (work): Traceback (most recent call last):   File "` |

### 실행 정보

- 모드: ollama, 모델: qwen2.5:7b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1704, 최대 4499
- 응답 시간(성공 건): 평균 20.8초, 최대 109.9초
