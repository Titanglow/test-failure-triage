## 규칙 기반 분류기 [+ 같은 조건 재실행 1회]

- 전체 정확도: 10/19 (53%)
- 클래스별: 결함 2/7 (29%), 환경 5/7 (71%), 플래키 3/5 (60%)
- 난이도별: 쉬움 6/7 (86%), 애매함 4/12 (33%)

### 혼동행렬 (행: 정답, 열: 예측)

| 정답 \ 예측 | 결함 | 환경 | 플래키 | 판정 불가 | LLM 실패 |
|---|---|---|---|---|---|
| 결함 | 2 | 3 | 0 | 2 | 0 |
| 환경 | 1 | 5 | 0 | 1 | 0 |
| 플래키 | 2 | 0 | 3 | 0 | 0 |

### 케이스별

| 케이스 | 난이도 | 정답 | 예측 | 근거 |
|---|---|---|---|---|
| D1-r01 | easy | 결함 | 결함 O | DEFECT_ASSERT `AssertionError` |
| D2-r01 | easy | 결함 | 결함 O | DEFECT_CRASH `Fatal Python error` |
| D3-r01 | ambiguous | 결함 | 환경 X | ENV_OOM `oom_kill 1` |
| D4-r01 | ambiguous | 결함 | 환경 X | ENV_TIMEOUT `Failed: Timeout >` |
| D5-r01 | ambiguous | 결함 | 환경 X | ENV_CONNECTION `ConnectionRefusedError` |
| D6-r01 | ambiguous | 결함 | 판정 불가 X |  `` |
| D7-r01 | easy | 결함 | 판정 불가 X |  `` |
| F1-r03 | easy | 플래키 | 플래키 O | CTX_RETRY_PASSED `같은 조건 재실행 통과` |
| F2-r01 | ambiguous | 플래키 | 결함 X | DEFECT_ASSERT `E       assert ` |
| F3-r01 | ambiguous | 플래키 | 결함 X | DEFECT_ASSERT `AssertionError` |
| F4-r01 | ambiguous | 플래키 | 플래키 O | CTX_RETRY_PASSED `같은 조건 재실행 통과` |
| F5-r02 | ambiguous | 플래키 | 플래키 O | CTX_RETRY_PASSED `같은 조건 재실행 통과` |
| V1-r01 | easy | 환경 | 환경 O | ENV_NETWORK `Temporary failure in name resolution` |
| V2-r01 | easy | 환경 | 환경 O | ENV_DISK `No space left on device` |
| V3-r01 | ambiguous | 환경 | 환경 O | ENV_OOM `oom_kill 1` |
| V4-r01 | ambiguous | 환경 | 결함 X | DEFECT_CRASH `Fatal Python error` |
| V5-r01 | ambiguous | 환경 | 환경 O | ENV_TIMEOUT `Failed: Timeout >` |
| V6-r01 | easy | 환경 | 환경 O | ENV_DISK `Read-only file system` |
| V7-r01 | ambiguous | 환경 | 판정 불가 X |  `` |
