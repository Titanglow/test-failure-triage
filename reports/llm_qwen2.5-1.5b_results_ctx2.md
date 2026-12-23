## LLM 분류기 (qwen2.5:1.5b) [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 6/13 (46%)
- 클래스별: 결함 0/5 (0%), 환경 4/5 (80%), 플래키 2/3 (67%)
- 난이도별: 쉬움 3/5 (60%), 애매함 3/8 (38%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 0 | 3 | 2 | 0 | 0 |
| 환경 | 0 | 4 | 1 | 0 | 0 |
| 플래키 | 0 | 1 | 2 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 플래키 X |  `같은 조건에서 같은 테스트를 다시 1회 실행: 실패 / 메모리·CPU·디스크·네트워크·ulimit 제한을 모두 푼 환경에서 1회 실행: 실패` |
| D2-r01 | easy | 결함 | 플래키 X |  `같은 조건에서 같은 테스트를 다시 1회 실행: 실패 / 메모리·CPU·디스크·네트워크·ulimit 제한을 모두 푼 환경에서 1회 실행: 실패` |
| D3-r01 | ambiguous | 결함 | 환경 X |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| D4-r01 | ambiguous | 결함 | 환경 X |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| D5-r01 | ambiguous | 결함 | 환경 X |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| F1-r03 | easy | 플래키 | 플래키 O |  `같은 조건에서 같은 테스트를 다시 1회 실행: 통과 / 메모리·CPU·디스크·네트워크·ulimit 제한을 모두 푼 환경에서 1회 실행: 통과` |
| F2-r01 | ambiguous | 플래키 | 환경 X |  `system.log에서 메모리 사용량이 3327541248 KB로 매우 높은 값이 나왔습니다. / 메모리 사용량이 14758852 KB로 매우 ` |
| F3-r01 | ambiguous | 플래키 | 플래키 O |  `scenarios/tests/test_settings.py::test_default_timeout FAILED / scenarios/tests/` |
| V1-r01 | easy | 환경 | 환경 O |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| V2-r01 | easy | 환경 | 환경 O |  `system.log: [ulimit] stack: soft=8388608 hard=unlimited / system.log: [ulimit] n` |
| V3-r01 | ambiguous | 환경 | 환경 O |  `system.log: [mem] MemTotal:       15902588 kB / system.log: [mem] MemAvailable: ` |
| V4-r01 | ambiguous | 환경 | 플래키 X |  `같은 조건에서 같은 테스트를 다시 1회 실행: 실패 / 메모리·CPU·디스크·네트워크·ulimit 제한을 모두 푼 환경에서 1회 실행: 통과` |
| V5-r01 | ambiguous | 환경 | 환경 O |  `console.log: [pytest] exit_code=1 elapsed_sec=22.00 / system.log: [ulimit] stack` |

### 실행 정보

- 모드: ollama, 모델: qwen2.5:1.5b, num_ctx 8192, temperature 0, 타임아웃 120초, 재시도 2회, 응답 상한 1024토큰, 출력 형식: JSON 스키마(라벨 3종 enum)
- LLM 실패(llm_error): 0건 (오답으로 셈, 다른 값으로 채우지 않음)
- 로그 자르기: head_tail, console 12000자 / system 4000자 한도. 잘린 케이스 없음
- 프롬프트 토큰: 최소 1837, 최대 2721
- 응답 시간(성공 건): 평균 3.7초, 최대 9.5초
