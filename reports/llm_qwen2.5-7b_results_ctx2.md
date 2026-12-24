## LLM 분류기 (qwen2.5:7b) [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 13/19 (68%)
- 클래스별: 결함 5/7 (71%), 환경 6/7 (86%), 플래키 2/5 (40%)
- 난이도별: 쉬움 7/7 (100%), 애매함 6/12 (50%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 5 | 2 | 0 | 0 | 0 |
| 환경 | 1 | 6 | 0 | 0 | 0 |
| 플래키 | 3 | 0 | 2 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8] / At index 4 diff: ` |
| D2-r01 | easy | 결함 | 결함 O |  `File "/app/sut/checksum.py", line 16 in packet_checksum / File "/app/scenarios/t` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.events: low 0 \| high 0 \| max 47 \| oom 1 \| oom_kill 1 \| oom_` |
| D4-r01 | ambiguous | 결함 | 환경 X |  `Failed: Timeout >15.0s / self = <Thread(transfer-a-to-b, stopped daemon 13996319` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `FileNotFoundError: [Errno 2] No such file or directory: '/work/exports/2026/12/2` |
| D7-r01 | easy | 결함 | 결함 O |  `RecursionError: maximum recursion depth exceeded / sut/config_loader.py:14: in r` |
| F1-r03 | easy | 플래키 | 플래키 O |  `AssertionError: job not finished after fixed 0.15s sleep / assert job.done, "job` |
| F2-r01 | ambiguous | 플래키 | 플래키 O |  `assert 1500 == 2000 / E       assert 1500 == 2000 / E        +  where 1500 = <su` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert 5 == 30 / 5 = <function get at 0x70fc72139bc0>('timeout_s` |
| F4-r01 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / At index 0 d` |
| F5-r02 | ambiguous | 플래키 | 결함 X |  `AssertionError: assert ['dut-b:ok', 'dut-a:ok'] == ['dut-a:ok', 'dut-b:ok'] / At` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / cgroup] memor` |
| V2-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 28] No space left on device / === after === [disk] /work: total=` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.events: low 0 \| high 0 \| max 46 \| oom 1 \| oom_kill 1 \| oom_` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `File "/app/sut/tree.py", line 13 in config_tree_depth / File "/app/scenarios/tes` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `Failed: Timeout >20.0s / pytest] exit_code=1 elapsed_sec=22.00 / [container] exi` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / cgroup] memory.max: m` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `cgroup] memory.peak: 35807232 / [mem] MemTotal:       15902592 kB / [mem] MemAva` |

### 실행 정보

- 모드: ollama, 모델: qwen2.5:7b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1837, 최대 4632
- 응답 시간(성공 건): 평균 12.5초, 최대 35.8초
