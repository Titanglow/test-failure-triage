## LLM 분류기 (qwen2.5:1.5b) [+ 같은 조건 재실행 1회]

- 전체 정확도: 10/19 (53%)
- 클래스별: 결함 0/7 (0%), 환경 6/7 (86%), 플래키 4/5 (80%)
- 난이도별: 쉬움 4/7 (57%), 애매함 6/12 (50%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 0 | 5 | 2 | 0 | 0 |
| 환경 | 0 | 6 | 1 | 0 | 0 |
| 플래키 | 0 | 1 | 4 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 플래키 X |  `Full diff:   [...] / Full diff:   [...] / Full diff:   [...]` |
| D2-r01 | easy | 결함 | 플래키 X |  `같은 조건에서 같은 테스트를 다시 1회 실행: 실패 / 같은 코드와 환경에서 같은 입력으로도 결과가 달라지는 문제로, 타이밍이나 스레드 경합 등` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `system.log에서 메모리 사용량이 100% 초과된 상태로 종료됨 / system.log에서 메모리 사용량이 100% 초과된 상태로 종료됨` |
| D4-r01 | ambiguous | 결함 | 환경 X |  `timeout = -1 / stack: soft=8388608 hard=unlimited / cpu.stat: usage_usec 55276 \` |
| D5-r01 | ambiguous | 결함 | 환경 X |  `system.log: [net] interfaces=lo,eth0 / system.log: [mem] MemTotal:       1590258` |
| D6-r01 | ambiguous | 결함 | 환경 X |  `console.log: FileNotFoundError: [Errno 2] No such file or directory: '/work/expo` |
| D7-r01 | easy | 결함 | 환경 X |  `system.log에서 메모리 사용량이 증가한 것으로 보아, 메모리 제한이 설정되어 있는 것으로 추정됩니다. / system.log에서 메모리 ` |
| F1-r03 | easy | 플래키 | 플래키 O |  `AssertionError: job not finished after fixed 0.15s sleep / system.log에서 메모리 사용량이` |
| F2-r01 | ambiguous | 플래키 | 환경 X |  `system.log에서 메모리 사용량이 100%가 넘는 것으로 보아 메모리 제한이 설정되어 있지 않은 것 같음. / system.log에서 메모` |
| F3-r01 | ambiguous | 플래키 | 플래키 O |  `scenarios/tests/test_settings.py::test_default_timeout FAILED / scenarios/tests/` |
| F4-r01 | ambiguous | 플래키 | 플래키 O |  `scenarios/tests/test_tags.py::test_normalize_tags_removes_duplicates FAILED / sc` |
| F5-r02 | ambiguous | 플래키 | 플래키 O |  `Full diff:   +     'dut-b:ok',     'dut-a:ok',   -     'dut-b:ok',    / System l` |
| V1-r01 | easy | 환경 | 환경 O |  `system.log에서 메모리 사용량이 10억 바이트를 초과하여 OOM 오류가 발생했습니다. / system.log에서 메모리 사용량이 10억 ` |
| V2-r01 | easy | 환경 | 환경 O |  `console.log: OSError: [Errno 28] No space left on device / system.log: [ulimit] ` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `system.log에서 [ulimit] stack: soft=8388608 hard=unlimited와 [ulimit] nofile: soft=` |
| V4-r01 | ambiguous | 환경 | 플래키 X |  `같은 코드와 환경에서 같은 조건에서 실행했을 때마다 결과가 달라지는 실패 / 같은 조건에서 같은 테스트를 다시 1회 실행: 실패` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `console.log에서 'Failed: Timeout >20.0s'가 표시되어 OOM 오류가 발생했습니다. / system.log에서 'ela` |
| V6-r01 | easy | 환경 | 환경 O |  `system.log에서 /work/cache 디렉토리가 사용 중인 메모리가 매우 적습니다. / system.log에서 /work/cache 디렉` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `system.log에서 메모리 사용량이 10% 이상 증가하고, 사용 가능한 메모리가 줄어든다. / system.log에서 메모리 사용량이 10%` |

### 실행 정보

- 모드: ollama, 모델: qwen2.5:1.5b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1801, 최대 4596
- 응답 시간(성공 건): 평균 4.2초, 최대 5.1초
