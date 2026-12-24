## 규칙 기반 분류기 [+ 같은 조건 재실행 1회 + 제한 푼 환경 1회]

- 전체 정확도: 15/19 (79%)
- 클래스별: 결함 5/7 (71%), 환경 7/7 (100%), 플래키 3/5 (60%)
- 난이도별: 쉬움 6/7 (86%), 애매함 9/12 (75%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 5 | 0 | 0 | 2 | 0 |
| 환경 | 0 | 7 | 0 | 0 | 0 |
| 플래키 | 0 | 2 | 3 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O | DEFECT_ASSERT `AssertionError` |
| D2-r01 | easy | 결함 | 결함 O | DEFECT_CRASH `Fatal Python error` |
| D3-r01 | ambiguous | 결함 | 결함 O | CTX_FAILS_WITHOUT_LIMITS `제한을 풀어도 실패` |
| D4-r01 | ambiguous | 결함 | 결함 O | CTX_FAILS_WITHOUT_LIMITS `제한을 풀어도 실패` |
| D5-r01 | ambiguous | 결함 | 결함 O | CTX_FAILS_WITHOUT_LIMITS `제한을 풀어도 실패` |
| D6-r01 | ambiguous | 결함 | 판정 불가 X |  `` |
| D7-r01 | easy | 결함 | 판정 불가 X |  `` |
| F1-r03 | easy | 플래키 | 플래키 O | CTX_RETRY_PASSED `같은 조건 재실행 통과` |
| F2-r01 | ambiguous | 플래키 | 환경 X | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| F3-r01 | ambiguous | 플래키 | 환경 X | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| F4-r01 | ambiguous | 플래키 | 플래키 O | CTX_RETRY_PASSED `같은 조건 재실행 통과` |
| F5-r02 | ambiguous | 플래키 | 플래키 O | CTX_RETRY_PASSED `같은 조건 재실행 통과` |
| V1-r01 | easy | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| V2-r01 | easy | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| V3-r01 | ambiguous | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| V4-r01 | ambiguous | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| V5-r01 | ambiguous | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| V6-r01 | easy | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
| V7-r01 | ambiguous | 환경 | 환경 O | CTX_PASSES_WITHOUT_LIMITS `제한을 풀면 통과` |
