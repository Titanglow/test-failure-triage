# 1단계 MVP 설계

## 1. 분류 기준 (라벨 정의)
라벨은 사람이 로그를 보고 정하지 않습니다. **실패를 만든 방법**과 **재실행 결과**로 정해집니다.

| 라벨 | 정의 | 고칠 곳 |
|---|---|---|
| `product_defect` | 정상 환경에서 N회(기본 5회) 모두 실패 | 테스트 대상(SUT) 코드 |
| `environment` | 정상 환경에서는 통과, 특정 제약(메모리·디스크·네트워크·ulimit·CPU)을 걸었을 때만 매번 실패 | 인프라 / 설정 |
| `flaky` | 같은 코드·같은 환경에서 N회 중 일부만 실패 (0% < 통과율 < 100%) | 테스트 코드 / 동기화 |

케이스 폴더에 `spec.txt`와 `test_source.txt`가 함께 있으면 라벨이 하나 늘어납니다. 데이터셋 19개에는 이 파일이 없어 해당하지 않습니다 (D-035).

| 라벨 | 정의 | 고칠 곳 |
|---|---|---|
| `test_defect` | 제품은 요구사항대로 동작했는데 테스트가 틀려서 실패 | 테스트케이스 / 테스트 코드 |

## 2. 실패 시나리오 (19개: 1차 13개 + 2차 6개)

| ID | 라벨 | 난이도 | 일으키는 방법 | 애매한 이유 |
|---|---|---|---|---|
| D1 | 결함 | 쉬움 | 파서 off-by-one → AssertionError | 없음 |
| D2 | 결함 | 쉬움 | ctypes 널 포인터 접근 → segfault | 없음 |
| D3 | 결함 | 애매 | LRU 캐시가 축출 시 데이터를 안 지움 → `--memory 256m`에서 OOM(137) | V3와 같은 OOM. size가 capacity를 넘어 계속 커지는지 봐야 함 |
| D4 | 결함 | 애매 | 이체 양방향 락 순서 데드락 → pytest-timeout | V5와 같은 타임아웃. 두 스레드가 락 대기에서 멈췄는지, 진행 로그가 없는지 봐야 함 |
| D5 | 결함 | 애매 | 클라이언트 포트 설정 버그(8081) → ConnectionRefused | 환경 문제처럼 보임. 서비스는 8080에서 대기 중(로그) |
| V1 | 환경 | 쉬움 | `--network none` → 이름 해석 실패 | 없음 |
| V2 | 환경 | 쉬움 | tmpfs `size=1m` → ENOSPC | 없음 |
| V3 | 환경 | 애매 | 160MB 프레임 버퍼가 `--memory 64m`을 초과 → OOM | D3와 구분. 사용량이 일정하다가 한 번에 초과 |
| V4 | 환경 | 애매 | 스택 1MB 제한 → 네이티브 재귀(약 2MB 사용)가 segfault | D2와 구분. system.log의 stack 한도를 봐야 함 |
| V5 | 환경 | 애매 | `--cpus 0.1` → 타임아웃 | D4와 구분. 진행 로그는 계속 나오는데 느림, nr_throttled 큼 |
| F1 | 플래키 | 쉬움 | 고정 sleep 대기 → 가끔 실패 (10회 실행) | 없음 |
| F2 | 플래키 | 애매 | 공유 카운터 레이스 → AssertionError (10회 실행) | D1처럼 보임 |
| F3 | 플래키 | 애매 | 앞 테스트가 전역 설정을 바꿈, 실행 순서 무작위(pytest-randomly) (10회 실행) | 결함처럼 보임. 순서에 따라서만 실패 |
| D6 | 결함 | 애매 | 내보내기 경로의 상위 폴더를 만들지 않음 → FileNotFoundError | V2·V6처럼 파일 쓰기 실패로 보임. 디스크·권한은 정상, 경로가 없을 뿐 |
| D7 | 결함 | 쉬움 | 설정 include 순환 → RecursionError | 없음 |
| V6 | 환경 | 쉬움 | `--read-only` → 캐시 폴더 생성 시 EROFS | D6와 같은 "쓰기 실패". 메시지가 Read-only file system |
| V7 | 환경 | 애매 | `--pids-limit 16` → 스레드 32개 생성 중 `can't start new thread` | 코드 버그처럼 보임. system.log의 pids 한도를 봐야 함 |
| F4 | 플래키 | 애매 | set을 list로 바꿔 순서 비교, 해시 시드가 프로세스마다 다름 (10회 실행) | D1처럼 AssertionError. 값은 같고 순서만 다름 |
| F5 | 플래키 | 애매 | 스레드 완료 순서대로 결과를 모아 순서 비교 (10회 실행) | F4와 같은 "순서만 다름". 원인은 스레드 타이밍 |

- 1차 13개: 쉬움 5개, 애매함 8개. 2차 6개를 더한 19개: 쉬움 7개, 애매함 12개.
- 애매한 짝: D3↔V3(OOM), D4↔V5(타임아웃), D2↔V4(segfault), D1↔F2(AssertionError), D5↔V1(연결 실패). 2차: D6↔V6↔V2(파일 쓰기 실패), F4↔F5↔D1(값은 같고 순서만 다름), V7(스레드를 못 만듦, 코드 버그처럼 보임).
- 한계: 19개도 표본이 작아 1개 차이가 약 5%p입니다(1차 13개 기준 약 8%p). 결과표에 케이스 수를 함께 적습니다.

## 3. 라벨 형식 (`dataset/labels.jsonl`, 케이스당 한 줄)

```json
{"case_id": "D3-r01", "scenario": "D3", "label": "product_defect",
 "difficulty": "ambiguous",
 "induced_by": {"docker": ["--memory=256m", "--memory-swap=256m"], "pytest_args": []},
 "nodeid": "scenarios/tests/test_cache.py::test_bulk_load_respects_capacity",
 "rerun": {"runs": 5, "failed": 5, "baseline_failed": true},
 "label_check": {"ok": true, "reason": "5/5 실패"},
 "expected_signals": ["exit 137", "RSS 반복마다 증가"],
 "rationale": "메모리 제한이 없어도 용량 초과로 실패(기준 실행), 제한과 무관한 누수",
 "artifacts": {"junit": "cases/D3-r01/junit.xml",
               "console": "cases/D3-r01/console.log",
               "system": "cases/D3-r01/system.log"},
 "generated_at": "2026-12-23T10:46:39+00:00", "git_sha": "2935042"}
```

| 필드 | 채우는 곳 |
|---|---|
| `label`, `difficulty`, `induced_by`, `expected_signals`, `rationale` | `scenarios/registry.yaml`에서 하네스가 복사 |
| `rerun` | 하네스가 실제로 N회 돌린 결과 (`baseline_failed` = 제약 없는 기준 실행의 실패 여부) |
| `label_check` | 실행 결과가 라벨 정의와 맞는지 하네스가 검사한 결과 |
| `artifacts`, `generated_at`, `git_sha` | 하네스가 생성 시 기록 |

분류기는 `label`, `rationale`, `expected_signals`를 볼 수 없습니다. 평가 단계(`triage/evaluate.py`)에서만 정답과 맞춰 봅니다.

## 4. 분류기 입력
분류기는 **실패한 실행 1회분**(junit.xml, console.log, system.log)만 봅니다. N회 재실행 결과(`rerun`)와 docker 제약(`induced_by`)은 라벨을 정하고 검증하는 데만 쓰고 분류기에는 주지 않습니다. 재실행 통계를 주면 플래키는 바로 맞히게 되어 비교 의미가 없어지기 때문입니다.

프로세스가 죽은 경우(segfault 등)에는 junit.xml이 만들어지지 않을 수 있습니다. 실제 CI에서도 생기는 일이라 그대로 둡니다.

## 5. 시스템 로그 수집
Windows의 Docker(WSL2)에서는 컨테이너가 dmesg를 못 읽는 경우가 많습니다. 그래서 `system.log`에는 다음을 기록합니다.
- pytest 종료 코드(시그널로 죽었으면 시그널 번호)와 컨테이너 종료 코드 (137 = SIGKILL)
- cgroup `memory.events`(oom_kill), `memory.peak`, `cpu.stat`(nr_throttled)
- `ulimit -a`, `df -h`, 네트워크 인터페이스 상태
- 주기적 RSS 샘플 (메모리 시나리오)

## 6. 폴더 구조

```
test-failure-triage/
├─ README.md
├─ pyproject.toml              # pip install -e ".[dev,ui,report]"
├─ Dockerfile                  # 화면(Streamlit) 이미지 (3단계, D-031)
├─ allurerc.mjs                # Allure 보고서 설정 (3단계, D-032)
├─ .streamlit/config.toml      # 화면을 이 PC(localhost)에서만 열기
├─ .github/workflows/
│  ├─ ci.yml                   # 단위 테스트, 규칙 수치 재현, 화면 이미지, Allure (D-030)
│  └─ scenarios.yml            # GitHub 서버 Docker에서 실패 19개 재현 + 라벨 검증
├─ config/settings.yaml        # mode: mock|ollama, model, num_ctx, timeout, retries, num_predict
├─ sut/                        # 테스트 대상 (일부러 버그를 심은 작은 코드)
│  └─ native/                  # checksum.c (D2 NULL 역참조), tree.c (V4 재귀)
├─ scenarios/
│  ├─ registry.yaml            # 시나리오 정의 + 정답 라벨 + 결함 파일(cause_files)
│  └─ tests/                   # 실패를 일으키는 pytest 테스트
├─ harness/
│  ├─ Dockerfile               # 시나리오 실행 이미지 (화면 이미지와 따로)
│  ├─ in_container.py, sysinfo.py
│  └─ run_scenarios.py         # docker run × N회 → junit/console/system 로그 수집 → 라벨 검증
├─ dataset/                    # 집 PC에서 생성한 실제 로그 (커밋함)
│  ├─ cases/<case_id>/
│  └─ labels.jsonl
├─ triage/
│  ├─ loader.py                # junit + 로그 → Case
│  ├─ truncate.py              # 긴 로그 자르기 + 방식 기록
│  ├─ rule_classifier.py
│  ├─ llm_classifier.py        # Ollama / Mock, 재시도·타임아웃·실패 표시
│  ├─ evaluate.py              # 클래스별 정확도, 혼동행렬
│  ├─ report.py                # 결함 리포트 초안 + 품질 측정 (2단계, D-027·D-029)
│  └─ pipeline.py              # LangGraph: 분류 → 결함이면 리포트 (D-028)
├─ app/streamlit_app.py        # 화면: 결과 비교 · 케이스 보기 · 직접 실행
├─ reports/                    # rule_results, llm_<모델>_results, defect_reports_<모델> (.md + .json)
├─ evals/                      # 케이스 × 분류기 평가 (Allure용, 기본 pytest 경로 아님)
├─ docs/images/                # README 스크린샷
└─ tests/                      # 핵심 로직 단위 테스트
```
