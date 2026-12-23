## LLM 분류기 (qwen3-coder:30b) [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 9/13 (69%)
- 클래스별: 결함 4/5 (80%), 환경 4/5 (80%), 플래키 1/3 (33%)
- 난이도별: 쉬움 5/5 (100%), 애매함 4/8 (50%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 4 | 1 | 0 | 0 | 0 |
| 환경 | 1 | 4 | 0 | 0 | 0 |
| 플래키 | 2 | 0 | 1 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O |  `assert parse_ranges("1-5,8") == [1, 2, 3, 4, 5, 8] / AssertionError: assert [1, ` |
| D2-r01 | easy | 결함 | 결함 O |  `Fatal Python error: Segmentation fault / exit_code=-11 (killed by signal 11) / p` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `[cgroup] memory.max: 268435456 / memory.events: low 0 \| high 0 \| max 47 \| oom` |
| D4-r01 | ambiguous | 결함 | 결함 O |  `Failed: Timeout >15.0s / self._target(*self._args, **self._kwargs) File "/app/su` |
| D5-r01 | ambiguous | 결함 | 결함 O |  `INFO     status_service:test_client.py:18 status service listening on 127.0.0.1:` |
| F1-r03 | easy | 플래키 | 플래키 O |  `assert False / job not finished after fixed 0.15s sleep / same conditions, re-ru` |
| F2-r01 | ambiguous | 플래키 | 결함 X |  `assert 1500 == 2000 / threads = [threading.Thread(target=worker) for _ in range(` |
| F3-r01 | ambiguous | 플래키 | 결함 X |  `assert settings.get("timeout_sec") == 30 / AssertionError: assert 5 == 30 / test` |
| V1-r01 | easy | 환경 | 환경 O |  `socket.gaierror: [Errno -3] Temporary failure in name resolution / nameservers=1` |
| V2-r01 | easy | 환경 | 환경 O |  `[disk] /work: total=1048576 used=0 free=1048576 / [disk] /work: total=1048576 us` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `[cgroup] memory.max: 67108864 / [pytest] exit_code=-9 (killed by signal 9) elaps` |
| V4-r01 | ambiguous | 환경 | 결함 X |  `Fatal Python error: Segmentation fault / pytest] exit_code=-11 (killed by signal` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `FAILED scenarios/tests/test_digest.py::test_digest_all_blocks - Failed: Timeout ` |

### 실행 정보

- 모드: ollama, 모델: qwen3-coder:30b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1837, 최대 2721
- 응답 시간(성공 건): 평균 6.1초, 최대 9.6초
