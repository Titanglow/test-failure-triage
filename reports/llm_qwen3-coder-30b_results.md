## LLM 분류기 (qwen3-coder:30b)

- 전체 정확도: 12/19 (63%)
- 클래스별: 결함 5/7 (71%), 환경 6/7 (86%), 플래키 1/5 (20%)
- 난이도별: 쉬움 6/7 (86%), 애매함 6/12 (50%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 5 | 2 | 0 | 0 | 0 |
| 환경 | 1 | 6 | 0 | 0 | 0 |
| 플래키 | 4 | 0 | 1 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `assert parse_ranges("1-5,8") == [1, 2, 3, 4, 5, 8] / AssertionError: assert [1, ` |
| D2-r01 | easy | 결함 | 결함 O |  `Fatal Python error: Segmentation fault / File "/app/sut/checksum.py", line 16 in` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.max: 268435456 / memory.events: low 0 \| high 0 \| max 0 \| oom ` |
| D4-r01 | ambiguous | 결함 | 결함 O |  `File "/app/sut/transfer.py", line 16, in transfer / with dst.lock: / Failed: Tim` |
| D5-r01 | ambiguous | 결함 | 환경 X |  `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:` |
| D6-r01 | ambiguous | 결함 | 결함 O |  `stats = {'failed': 1, 'runs': 12}, day = '2026-12-24', work_dir = '/work' / def ` |
| D7-r01 | easy | 결함 | 결함 O |  `E   RecursionError: maximum recursion depth exceeded / sut/config_loader.py:14: ` |
| F1-r03 | easy | 플래키 | 결함 X |  `assert job.done, "job not finished after fixed 0.15s sleep" / AsyncJob object at` |
| F2-r01 | ambiguous | 플래키 | 결함 X |  `assert 1500 == 2000 / memory.peak: 32960512 / exit_code=1 elapsed_sec=0.18` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `assert settings.get("timeout_sec") == 30 / where 5 = <function get at 0x70fc7213` |
| F4-r01 | ambiguous | 플래키 | 결함 X |  `assert normalize_tags(["Linux ", "linux", "Kernel", ""]) == ["linux", "kernel"] ` |
| F5-r02 | ambiguous | 플래키 | 플래키 O |  `Using --randomly-seed=1029119286 / assert collect(["dut-a", "dut-b"]) == ["dut-a` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / [net] nameser` |
| V2-r01 | easy | 환경 | 환경 O |  `[disk] /work: total=1048576 used=0 free=1048576 / [disk] /work: total=1048576 us` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.max: 67108864 / memory.events: low 0 \| high 0 \| max 46 \| oom ` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `Fatal Python error: Segmentation fault / File "/app/sut/tree.py", line 13 in con` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `timeout: 20.0s / cpu.stat: usage_usec 2258349 \| user_usec 2204670 \| system_use` |
| V6-r01 | easy | 환경 | 환경 O |  `OSError: [Errno 30] Read-only file system: '/work/cache' / [disk] /work: total=1` |
| V7-r01 | ambiguous | 환경 | 환경 O |  `ulimit] nofile: soft=1048576 hard=1048576 / ulimit] stack: soft=8388608 hard=unl` |

### 실행 정보

- 모드: ollama, 모델: qwen3-coder:30b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1704, 최대 4499
- 응답 시간(성공 건): 평균 16.7초, 최대 23.6초
