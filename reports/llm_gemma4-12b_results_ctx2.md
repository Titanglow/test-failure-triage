## LLM 분류기 (gemma4:12b) [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 17/19 (89%)
- 클래스별: 결함 7/7 (100%), 환경 7/7 (100%), 플래키 3/5 (60%)
- 난이도별: 쉬움 7/7 (100%), 애매함 10/12 (83%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 7 | 0 | 0 | 0 | 0 |
| 환경 | 0 | 7 | 0 | 0 | 0 |
| 플래키 | 0 | 2 | 3 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `AssertionError: assert [1, 2, 3, 4, 8] == [1, 2, 3, 4, 5, 8] / At index 4 diff: ` |
| D2-r01 | easy | 결함 | 결함 O |  `scenarios/tests/test_checksum.py::test_checksum_empty_payload Fatal Python error` |
| D3-r01 | ambiguous | 결함 | 결함 O |  `[cache] inserted=1000 size=1000 capacity=1000 rss_mb=95 / [cache] inserted=2000 ` |
| D4-r01 | ambiguous | 결함 | 결함 O |  `File "/app/sut/transfer.py", line 16, in transfer     with dst.lock: / scenarios` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `path = os.path.join(work_dir, "exports", year, month, f"{day}.json") / with open` |
| D7-r01 | easy | 결함 | 결함 O |  `sut/config_loader.py:14: in resolve / merged.update(resolve(inc, configs)) / E  ` |
| F1-r03 | easy | 플래키 | 플래키 O |  `AssertionError: job not finished after fixed 0.15s sleep / same condition re-run` |
| F2-r01 | ambiguous | 플래키 | 환경 X |  `assert 1500 == 2000 / where 1500 = <sut.counter.HitCounter object at 0x712d0b2e9` |
| F3-r01 | ambiguous | 플래키 | 환경 X |  `AssertionError: assert 5 == 30 / where 5 = <function get at 0x70fc72139bc0>('tim` |
| F4-r01 | ambiguous | 플래키 | 플래키 O |  `AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / At index 0 d` |
| F5-r02 | ambiguous | 플래키 | 플래키 O |  `AssertionError: assert ['dut-b:ok', 'dut-a:ok'] == ['dut-a:ok', 'dut-b:ok'] / At` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / [net] nameser` |
| V2-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 28] No space left on device / [disk] /work: total=1048576 used=0` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.max: 67108864 / [frame] allocating frame buffer 4096x4096x10 (16` |
| V4-r01 | ambiguous | 환경 | 환경 O |  `scenarios/tests/test_tree.py::test_config_tree_depth Fatal Python error: Segment` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] cpu.max: 10000 100000 / [cgroup] cpu.stat: usage_usec 2258349 \| user_u` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / name = '/work/cache',` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `sut/worker_pool.py:17: in run_checks     t.start() E RuntimeError: can't start n` |

### 실행 정보

- 모드: ollama, 모델: gemma4:12b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum), 생각 모델(think=False)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1841, 최대 5124
- 응답 시간(성공 건): 평균 4.0초, 최대 4.7초
