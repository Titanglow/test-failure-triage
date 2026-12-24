## LLM 분류기 (qwen2.5:1.5b)

- 전체 정확도: 9/19 (47%)
- 클래스별: 결함 0/7 (0%), 환경 6/7 (86%), 플래키 3/5 (60%)
- 난이도별: 쉬움 4/7 (57%), 애매함 5/12 (42%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 0 | 4 | 2 | 0 | 1 |
| 환경 | 0 | 6 | 1 | 0 | 0 |
| 플래키 | 0 | 2 | 3 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 플래키 X |  `scenarios/tests/test_parser.py::test_parse_ranges_inclusive FAILED / scenarios/t` |
| D2-r01 | easy | 결함 | 플래키 X |  `测试结果在不同的执行环境中表现出不同的行为，导致测试结果的不可重复性。 / 测试结果在不同的执行环境中表现出不同的行为，导致测试结果的不可重复性。 / 测试结果` |
| D3-r01 | ambiguous | 결함 | LLM 실패 X | ValueError: 응답 상한(num_predict=1024) 도달로 잘림 (2016자) `` |
| D4-r01 | ambiguous | 결함 | 환경 X |  `system.log: [mem] MemTotal:       15902588 kB / system.log: [mem] MemAvailable: ` |
| D5-r01 | ambiguous | 결함 | 환경 X |  `system.log: [net] interfaces=lo,eth0 / system.log: [mem] MemTotal:       1590258` |
| D6-r01 | ambiguous | 결함 | 환경 X |  `path = export_daily({` |
| D7-r01 | easy | 결함 | 환경 X |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| F1-r03 | easy | 플래키 | 플래키 O |  `AssertionError: job not finished after fixed 0.15s sleep / Assertion False / The` |
| F2-r01 | ambiguous | 플래키 | 환경 X |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| F3-r01 | ambiguous | 플래키 | 환경 X |  `system.log: [net] interfaces=lo,eth0 / system.log: [mem] MemTotal:       1590258` |
| F4-r01 | ambiguous | 플래키 | 플래키 O |  `AssertionError: assert ['kernel', 'linux'] == ['linux', 'kernel'] / At index 0 d` |
| F5-r02 | ambiguous | 플래키 | 플래키 O |  `scenarios/tests/test_collector.py::test_collect_two_devices FAILED / scenarios/t` |
| V1-r01 | easy | 환경 | 환경 O |  `system.log: [net] MemTotal:       15902588 kB / system.log: [net] MemAvailable: ` |
| V2-r01 | easy | 환경 | 환경 O |  `system.log: [net] interfaces=lo,eth0 / system.log: [mem] MemTotal:       1590258` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `system.log: [mem] MemTotal:       15902588 kB / system.log: [mem] MemAvailable: ` |
| V4-r01 | ambiguous | 환경 | 플래키 X |  `Fatal Python error: Segmentation fault / current thread 0x000071c6eed26340 (most` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `scenarios/tests/test_digest.py::test_digest_all_blocks [digest] block 1/20 done ` |
| V6-r01 | easy | 환경 | 환경 O |  `system.log: [net] MemTotal:       15902592 kB / system.log: [net] MemAvailable: ` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `system.log: [mem] MemTotal:       15902592 kB / system.log: [mem] MemAvailable: ` |

### 실행 정보

- 모드: ollama, 모델: qwen2.5:1.5b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 1건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1704, 최대 4499
- 응답 시간(성공 건): 평균 4.1초, 최대 4.9초
