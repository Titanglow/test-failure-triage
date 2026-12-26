# test-failure-triage

[![CI](https://github.com/Titanglow/test-failure-triage/actions/workflows/ci.yml/badge.svg)](https://github.com/Titanglow/test-failure-triage/actions/workflows/ci.yml) [![Scenarios](https://github.com/Titanglow/test-failure-triage/actions/workflows/scenarios.yml/badge.svg)](https://github.com/Titanglow/test-failure-triage/actions/workflows/scenarios.yml)

Linux 테스트 실패 로그를 **실제 결함 / 환경 문제 / 플래키**로 자동 분류하는 QA 에이전트입니다.
규칙 기반(정규식) 분류기와 로컬 LLM 분류기의 정확도를 같은 데이터로 나란히 비교합니다.

> 개인 포트폴리오 2호. 1호 [srs-qa-agent](https://github.com/Titanglow/srs-qa-agent)(SRS → TC 생성, 테스트 설계 자동화)에 이어, 2호는 **실패 분석 자동화**입니다.

### 한눈에 보기
- **데이터**: Docker로 실제 실패를 일으킨 19개 케이스(결함 7 · 환경 7 · 플래키 5)이고, 정답 라벨은 만들 때 기록했습니다. 집 PC와 GitHub Actions에서 각각 처음부터 다시 만들어 19/19 같은 라벨을 확인했습니다.
- **결과**: 실패 로그만 보고 분류했을 때 정규식 규칙은 **8/19**, 로컬 LLM 중 가장 나은 gemma4:12b는 **15/19**였습니다. 처음 보는 유형으로 추가한 6개에서는 규칙 1/6, gemma4:12b 5/6입니다.
- **한계도 수치로**: 메모리 누수(결함)와 스택 제한(환경)은 로그만으로는 6개 분류기가 모두 틀렸습니다. "제한을 풀고 다시 돌린 결과"를 넣어 주자 gemma4:12b는 17/19로 올랐습니다.
- **결함 리포트 초안**: 재현 스텝은 하네스 기록으로 채우고, LLM은 원인 요약과 의심 위치만 씁니다. 인용한 로그 줄이 실제 로그에 있는지까지 검사합니다.
- **바로 실행**: GPU 없이 `docker build -t test-failure-triage-app . && docker run --rm -p 127.0.0.1:8501:8501 test-failure-triage-app` 후 http://localhost:8501 에서 결과 비교와 분류 → 리포트 흐름(Mock)을 볼 수 있습니다.

## 무엇을
- Docker 안에서 **실제로** 실패(OOM, segfault, 타임아웃, 디스크 가득 참, 네트워크 차단, 간헐 실패)를 일으킵니다. 로그는 손으로 만들지 않습니다.
- 실패를 만들 때 정답 라벨을 함께 기록합니다.
- 입력은 `pytest --junitxml` 결과 + 콘솔 로그 + 시스템 정보(종료 코드, cgroup, ulimit)입니다.
- 규칙 기반 분류기와 LLM 분류기의 클래스별 정확도와 혼동행렬을 냅니다.

## 왜
- 실패 원인을 가르는 일(트리아지)은 QA 시간을 많이 쓰는데, 에러 메시지만으로는 답이 안 나오는 경우가 많습니다. 예를 들어 같은 OOM이라도 코드의 메모리 누수(결함)일 수도, 컨테이너 메모리 제한이 너무 낮은 것(환경)일 수도 있습니다.
- 그래서 데이터셋에 **쉬운 케이스**(메시지만 봐도 답이 나옴)와 **애매한 케이스**(문맥을 봐야 함)를 섞어, 정규식이 어디까지 되고 LLM이 어디서 차이를 내는지 수치로 보여 줍니다.

## 결과

### 데이터셋 (현재)
| 구분 | 결함 | 환경 | 플래키 | 합계 |
|---|---|---|---|---|
| 쉬움 | 3 | 3 | 1 | 7 |
| 애매함 | 4 | 4 | 4 | 12 |
| 합계 | 7 | 7 | 5 | 19 |

19개 모두 집 PC(Docker Desktop WSL2)에서 생성했고, 하네스의 라벨 검증을 통과했습니다. 1차 13개에 2차 6개(D6·D7·V6·V7·F4·F5, D-034)를 더했습니다. 2차 플래키는 F4 6/10, F5 4/10 실패였습니다.

다른 기계에서도 같은 라벨이 나오는지 GitHub Actions(ubuntu, Docker)에서 19개를 처음부터 다시 일으켜 봤고, 19/19 라벨 검증을 통과했습니다(플래키 실패 횟수는 F1 6, F2 7, F3 7, F4 7, F5 5회/10회, 약 6분). [실행 기록](https://github.com/Titanglow/test-failure-triage/actions/runs/51456320569)

각 케이스의 재실행 결과(예: F1은 10회 중 6회 실패)는 `dataset/labels.jsonl`의 `rerun`에 있습니다.

### 분류 정확도
19개 케이스, 분류기 입력은 실패 1회분 로그(junit.xml, console.log, system.log)입니다.

| 분류기 | 전체 | 쉬움 | 애매함 | 결함 | 환경 | 플래키 | 2차 6개 |
|---|---|---|---|---|---|---|---|
| 규칙 기반 (정규식 8개) | 8/19 (42%) | 6/7 | 2/12 | 2/7 | 5/7 | 1/5 | 1/6 |
| LLM qwen2.5:1.5b | 9/19 (47%) | 4/7 | 5/12 | 0/7 | 6/7 | 3/5 | 4/6 |
| LLM qwen2.5:7b | 10/19 (53%) | 6/7 | 4/12 | 5/7 | 4/7 | 1/5 | 3/6 |
| LLM llama3.1:8b | 10/19 (53%) | 6/7 | 4/12 | 4/7 | 6/7 | 0/5 | 4/6 |
| **LLM gemma4:12b** | **15/19 (79%)** | **7/7** | **8/12** | **6/7** | **6/7** | **3/5** | **5/6** |
| LLM qwen3-coder:30b | 12/19 (63%) | 6/7 | 6/12 | 5/7 | 6/7 | 1/5 | 5/6 |

- 규칙은 2차 시나리오에 맞춰 고치지 않았습니다(D-017). 새 6개 중 V6(`Read-only file system`)만 맞혔고, D6·D7·V7은 어느 규칙에도 걸리지 않아 판정 불가, F4·F5는 `AssertionError`만 보고 결함으로 분류했습니다. 1차 13개에서 54%였던 정확도가 42%로 내려갔습니다. **정규식 목록에 없는 실패가 들어오면 바로 무너진다**는 것이 이번 확장에서 확인한 점입니다.
- LLM은 처음 보는 유형에도 버텼습니다. 새 6개에서 gemma4:12b와 qwen3-coder:30b가 5/6, llama3.1:8b와 qwen2.5:1.5b가 4/6입니다. D6(폴더 미생성)·D7(설정 순환)·V7(프로세스 수 제한)은 7B 이상 모델 대부분이 맞혔습니다.
- gemma4:12b가 가장 높습니다(15/19). 규칙 기반과의 차이는 13개 기준 3개에서 19개 기준 7개로 벌어졌습니다.
- 모델이 크다고 낫지 않았습니다. 30B 코드 모델은 12/19로 gemma4:12b보다 낮고, 플래키는 1/5입니다.
- qwen2.5:1.5b는 결함을 하나도 못 맞혔습니다(0/7). 결함 7개를 모두 환경으로 답했고, D3 1건은 응답 상한 1024토큰에 걸려 LLM 실패(llm_error)로 오답 처리했습니다.
- **D3(메모리 누수)와 V4(스택 제한 segfault)는 여전히 6개 분류기가 모두 틀렸습니다.** 실패 1회분 로그로는 구별할 정보가 없습니다. 아래 재실행 실험에서 다룹니다.
- **같은 설정으로 다시 돌린 결과가 거의 같았습니다.** temperature 0으로 1차 13개를 다시 분류했더니 65개 응답 중 64개가 지난번과 같았고, 바뀐 1개는 qwen3-coder:30b의 V5(결함 → 환경, 정답 쪽으로)입니다.
- 이번 실행의 평균 응답 시간은 4.1초(gemma4:12b)~20.8초(qwen2.5:7b)입니다. 모델 적재 상태에 따라 달라서 실행마다 `reports/`에 기록합니다.
- 혼동행렬과 케이스별 근거: [reports/rule_results.md](reports/rule_results.md), `reports/llm_<모델>_results.md`
- 표본이 19개라 1개 차이가 약 5%p입니다.

### 결함 리포트 초안 (2단계)
정답이 결함인 7개 케이스에 대해 모델마다 리포트를 1회씩 만들었습니다. 재현 스텝은 하네스 기록으로 만들고, LLM은 제목·원인 요약·의심 위치·근거 인용만 씁니다.

| 모델 | 의심 위치 적중 | 결함 파일이 로그에 나온 5개 | 로그에 안 나온 2개에서 "알 수 없음" | 근거 인용 일치 | 평균 응답 |
|---|---|---|---|---|---|
| qwen2.5:1.5b | 5/7 | 5/5 | 0/2 | 12/21줄 | 3.8초 |
| qwen2.5:7b | 6/7 | 5/5 | 0/2 | 16/19줄 | 15.1초 |
| llama3.1:8b | 5/7 | 5/5 | 1/2 | 19/21줄 | 3.9초 |
| gemma4:12b | 5/7 | 5/5 | 1/2 | 21/21줄 | 5.0초 |
| qwen3-coder:30b | 5/7 | 5/5 | 1/2 | 21/21줄 | 11.9초 |

- **의심 위치 적중**: LLM이 쓴 의심 위치의 파일 이름이 실제 버그 파일과 같은지 셉니다. `test_parser.py`는 `parser.py`로 치지 않습니다.
- 스택 트레이스나 로그에 버그 파일이 나온 D2·D4·D5·D6·D7은 5개 모델이 모두 맞혔습니다.
- D1(파서)과 D3(캐시)은 로그 어디에도 버그 파일 이름이 없습니다. 이 둘에서는 "알 수 없음"이 정직한 답인데, 모델마다 한쪽은 테스트 파일을 버그 위치로 지목했습니다. qwen2.5:7b가 D1을 맞힌 것도 `sut/scenarios/parser.py`라는 없는 경로를 테스트 이름에서 짐작한 것입니다.
- **근거 인용 일치**: 인용한 줄이 실제 로그에 그대로 있는지(공백만 무시) 셉니다. gemma4:12b와 qwen3-coder:30b만 21줄 모두 실제 줄이었고, qwen2.5:1.5b는 21줄 중 9줄이 로그에 없는 문장이었습니다.
- 리포트 전문: `reports/defect_reports_<모델>.md`

### 추가 실험: 재실행 정보를 주면
실패 로그에 실제로 다시 돌린 결과를 더해 주고 다시 분류했습니다(D-033). 재실행 결과는 집 PC에서 시나리오마다 실제로 돌린 값(`dataset/retries.jsonl`)이고, 원래 로그는 그대로입니다.

| 분류기 | 로그만 | + 같은 조건 재실행 1회 | + 제한 푼 환경 1회 | D3·V4 (단계 2) |
|---|---|---|---|---|
| 규칙 기반 | 8/19 | 10/19 | 15/19 | 둘 다 맞힘 |
| qwen2.5:1.5b | 9/19 | 10/19 | 10/19 | 둘 다 틀림 |
| qwen2.5:7b | 10/19 | 15/19 | 13/19 | 둘 다 틀림 |
| llama3.1:8b | 10/19 | 11/19 | 11/19 | 둘 다 틀림 |
| **gemma4:12b** | **15/19** | **16/19** | **17/19** | 둘 다 맞힘 |
| qwen3-coder:30b | 12/19 | 12/19 | 15/19 | 둘 다 틀림 |

- **"제한을 풀면 통과/실패"가 D3·V4를 가르는 정보였습니다.** 규칙 기반과 gemma4:12b는 이 정보로 둘 다 맞혔습니다. 다른 LLM 4종은 정보를 받고도 D3·V4를 여전히 틀렸습니다.
- gemma4:12b는 단계 2에서 17/19로, 결함 7/7, 환경 7/7을 모두 맞혔습니다. 틀린 2개는 플래키 F2·F3입니다.
- **재시도 1회는 플래키에 대해 운입니다.** 같은 조건 재실행이 통과한 건 F1·F4·F5이고, F2·F3은 다시 실패했습니다. 그래서 F2·F3은 "제한 푼 환경에서는 통과"만 보고 규칙 기반과 gemma4:12b가 환경으로 잘못 분류했습니다. 제약이 없는 시나리오에서는 "제한 푼 환경"이 사실상 재실행 한 번이라, 통과하면 환경이 아니라 플래키일 수 있습니다.
- 정보를 더 줬는데 점수가 내려간 경우도 있습니다(qwen2.5:7b 15 → 13). 프롬프트가 길어지면서 답이 흔들린 몫이 섞여 있습니다.
- 규칙 기반의 단계 2는 라벨 정의(제약 없이 통과 = 환경)를 거의 그대로 옮긴 것이라 상한선에 가깝습니다. 그런데도 D6·D7(규칙에 없는 결함)은 판정 불가로 남아 15/19에서 멈췄습니다.
- 표본 19개, 재실행 1회 기록이라 수치는 이 데이터 기준의 관찰입니다.
- 케이스별 결과: `reports/*_results_ctx1.md`, `reports/*_results_ctx2.md`

### 테스트가 틀린 경우 (`test_defect`)

다른 도구에서 넘긴 케이스에 테스트 정보가 있으면 "테스트 문제"도 가려냅니다. 케이스 폴더에 아래 두 파일을 함께 넣으면 켜지고, 없으면 위 표와 똑같이 세 가지로만 분류합니다.

| 파일 | 내용 |
|---|---|
| `spec.txt` | 요구사항과 테스트케이스 |
| `test_source.txt` | 실행한 테스트 코드 |

LLM이 만든 테스트를 분류하는 [qa-pipeline](https://github.com/Titanglow/qa-pipeline)에서 필요해 넣었습니다. 처음 보는 앱 세 개를 `gemma4:12b`로 재니, 버그 없는 앱에서 난 FAIL 37건 중 34건을 테스트 문제로 가려냈습니다. ([측정 기록](https://github.com/Titanglow/qa-pipeline/blob/main/docs/measurements.md)) ([결정 기록 D-035](docs/decisions.md))

## 실행 흐름

```mermaid
flowchart LR
    subgraph GEN["1. 데이터 생성 (집 PC, Docker)"]
        R[scenarios/registry.yaml<br/>시나리오 + 정답 라벨] --> H[harness/run_scenarios.py]
        H -->|docker run × N회<br/>메모리·디스크·네트워크·ulimit·CPU 제한| T[scenarios/tests<br/>pytest 실행]
        T --> A[dataset/cases/&lt;case_id&gt;/<br/>junit.xml · console.log · system.log]
        H --> L[dataset/labels.jsonl]
    end

    subgraph TRI["2. 분류"]
        A --> LD[triage/loader.py<br/>Case 만들기]
        LD --> TR[triage/truncate.py<br/>긴 로그 자르기 + 방식 기록]
        TR --> RC[rule_classifier.py<br/>정규식]
        TR --> LC[llm_classifier.py<br/>Ollama / Mock<br/>재시도·타임아웃·num_ctx]
    end

    subgraph EV["3. 평가"]
        RC --> E[triage/evaluate.py]
        LC --> E
        L --> E
        E --> O[reports/rule_results.md<br/>reports/llm_&lt;모델&gt;_results.md<br/>클래스별 정확도 · 혼동행렬]
    end

    subgraph RP["4. 결함 리포트 (2단계)"]
        RC --> P{triage/pipeline.py<br/>LangGraph<br/>결함으로 분류?}
        LC --> P
        P -->|예| RG[triage/report.py<br/>LLM: 제목·원인 요약·의심 위치<br/>하네스 기록: 재현 스텝]
        L --> RG
        RG --> DR[reports/defect_reports_&lt;모델&gt;.md<br/>위치 적중 · 근거 인용 일치]
    end

    O --> UI[app/streamlit_app.py<br/>결과 비교 · 케이스 보기 · 직접 실행]
    DR --> UI
```

- 분류기는 `labels.jsonl`의 정답·근거를 볼 수 없습니다. 평가 단계에서만 정답과 맞춰 봅니다.
- LLM 호출이 실패하면 결과를 `llm_error`로 표시하고, 다른 값으로 채우지 않습니다.
- GPU가 없어도 `mode: mock` 또는 작은 모델로 끝까지 돌아갑니다.

## 실행 방법

### 1) 실패 데이터 만들기 (Docker 필요)
```bash
pip install -e ".[dev]"
python -m harness.run_scenarios                 # 등록된 시나리오 전부
python -m harness.run_scenarios --only D1,V1    # 일부만
```
- 시나리오마다 제약 없는 기준 실행 1회 + 제약을 건 본 실행 N회(기본 5회, 플래키는 10회)를 돌립니다.
- 결과가 라벨 정의와 맞는지 자동으로 검사하고(`=== 라벨 검증 ===`), 첫 번째 실패한 실행을 `dataset/cases/`에, 정답을 `dataset/labels.jsonl`에 남깁니다.
- 컨테이너가 시작되지 않거나 멈추는 등 인프라 오류는 테스트 실패로 세지 않고 `INVALID`로 표시합니다. Docker 자체 출력은 `dataset/runs/<시나리오>/<회차>.docker.log`에 남습니다.
- V1의 기준 실행은 외부 DNS(pypi.org)가 되어야 통과합니다.
- 전체 19개는 약 6분 걸립니다. D3의 기준 실행은 메모리 제한 없이 약 1.3GB를 씁니다.

### 2) 분류·평가
```bash
python -m triage.evaluate --classifier rule   # reports/rule_results.md, .json 생성
```

LLM 분류기 (집 PC, Ollama 필요):
```bash
ollama pull qwen2.5:7b
python -m triage.evaluate --classifier llm --mode ollama --model qwen2.5:7b
```
- 결과는 `reports/llm_<모델>_results.md`에 남고, 응답 시간·프롬프트 토큰·로그 자르기 여부·LLM 실패 건수도 함께 기록됩니다.
- GPU가 없으면 `--mode mock`으로 파이프라인이 끝까지 도는지만 확인할 수 있습니다. Mock 결과는 정확도로 보고하지 않습니다.

### 3) 단위 테스트
```bash
pytest
```

결함 리포트 초안 (2단계, 정답이 결함인 7개 케이스):
```bash
python -m triage.report --mode ollama --model gemma4:12b
python -m triage.pipeline --classifier rule --mode ollama --model gemma4:12b   # 분류 → 결함이면 리포트
```
- 결과는 `reports/defect_reports_<모델>.md`. 재현 스텝은 하네스 기록으로 만들고, LLM은 제목·원인 요약·의심 위치만 씁니다.

Docker로 화면만 띄우기 (Python 설치 없이):
```bash
docker build -t test-failure-triage-app .
docker run --rm -p 127.0.0.1:8501:8501 test-failure-triage-app
# 브라우저에서 http://localhost:8501
# 호스트의 Ollama를 쓰려면: -e OLLAMA_BASE_URL=http://host.docker.internal:11434
```

화면 (Streamlit):
```bash
pip install -e ".[dev,ui]"
streamlit run app/streamlit_app.py
```
![Streamlit 결과 비교 화면](docs/images/streamlit_results.png)

- **결과 비교**: 저장된 분류 정확도·혼동행렬·리포트 수치를 모델별로 봅니다.
- **케이스 보기**: 케이스마다 로그, 정답, 저장된 예측, 결함 리포트를 한 화면에서 봅니다.
- **직접 실행**: 케이스를 고르거나 로그 파일을 올려 분류 → 리포트를 돌립니다. GPU가 없으면 규칙 기반 + Mock으로 흐름만 확인합니다.

Allure 보고서 (케이스별 분류 결과):
```bash
pip install -e ".[dev,report]"
python -m pytest evals -p no:randomly --alluredir allure-results
npx allure generate allure-results      # allure-report/index.html (파일 하나, Node.js 필요)
```
- 규칙 기반 19개는 지금 코드로 다시 분류하고, LLM 5종은 GPU가 필요해 `reports/`에 저장된 결과를 읽습니다. 보고서의 "실패"는 분류기가 틀린 케이스이고, 통과 수(64/114)는 위 정확도 표의 합과 같습니다.
- 각 케이스에는 입력 로그, 예측, 정답 라벨과 만든 방법, 결함 리포트 초안이 첨부됩니다.
- GitHub Actions의 `CI` 실행마다 `allure-report` 아티팩트로 내려받을 수 있습니다.

추가 실험: 재실행 정보를 주면 (Docker 필요):
```bash
python -m harness.record_retries                       # 시나리오마다 같은 조건 1회 + 제한 푼 환경 1회 → dataset/retries.jsonl
python -m triage.evaluate --classifier rule --context 1  # 0=로그만, 1=+같은 조건 재실행, 2=+제한 푼 환경
python -m triage.evaluate --classifier llm --mode ollama --model gemma4:12b --context 2
```

## 진행 단계
- [x] **1단계 MVP**: 실패 시나리오 13개 + 정답 라벨 + 규칙 기반 분류기 + LLM 분류기 + 정확도 비교표
  - [x] 쉬운 시나리오 5개(D1, D2, V1, V2, F1) + 실행 하네스 + 라벨 자동 검증
  - [x] 쉬운 5개 데이터셋 생성 (집 PC, Docker Desktop WSL2 / cgroup v2, 5개 모두 라벨 검증 OK)
  - [x] 애매한 시나리오 8개 (D3~D5, V3~V5, F2, F3) 구현, 클라우드 Docker에서 라벨 검증 13/13 OK
  - [x] 집 PC에서 13개 전체 데이터셋 생성 (13/13 라벨 검증 OK)
  - [x] 2차 시나리오 6개 추가 → 19개 (집 PC · GitHub Actions 라벨 검증 19/19 OK), 규칙 기반 · LLM 5종 · 재실행 실험 19개 기준 재평가 (D-034)
  - [x] 규칙 기반 분류기 + 평가(클래스별·난이도별 정확도, 혼동행렬)
  - [x] LLM 분류기 코드 (Ollama / Mock, 재시도·타임아웃·num_ctx 경고·실패 표시)
  - [x] 집 PC에서 Ollama 실행 → 비교표 (모델 5종)
- [x] **2단계**: 결함 리포트 초안 생성(제목·재현 스텝·원인 요약), Streamlit UI
  - [x] 리포트 생성기: 재현 스텝은 하네스 기록에서, 제목·원인 요약·의심 위치는 LLM (D-027)
  - [x] 리포트 품질 측정: 의심 위치 적중, 근거 인용 일치
  - [x] LangGraph 흐름: 분류 → 결함이면 리포트 (D-028)
  - [x] 집 PC에서 Ollama로 리포트 생성 → 수치 (모델 5종)
  - [x] Streamlit 화면: 결과 비교 · 케이스 보기 · 직접 실행(케이스 선택 또는 로그 파일 올리기)
- [x] **추가 실험**: 재실행 정보(같은 조건 1회, 제한 푼 환경 1회)를 주면 정확도가 얼마나 오르나 (D-033)
  - [x] 재실행 기록 하네스, 분류기 입력 옵션, pytest
  - [x] 집 PC에서 재실행 기록 + 분류 → 수치 (규칙 + LLM 5종 × 2단계)
- [x] **3단계**: Docker 패키징, GitHub Actions, Allure Report
  - [x] GitHub Actions `CI`: push마다 단위 테스트, 저장된 규칙 기반 수치 재현 확인, 분류 → 리포트 흐름(Mock) (D-030)
  - [x] GitHub Actions `Scenarios`: 실패 시나리오 19개를 GitHub 서버 Docker에서 다시 만들어 라벨 검증 (19/19 OK)
  - [x] Docker 패키징: 이미지 하나로 화면 띄우기, CI에서 이미지 빌드·기동 확인
  - [x] Allure Report: 케이스 × 분류기 114개(19 × 6)를 테스트 하나씩으로 펼친 보고서 (CI 아티팩트, D-032)

## 문서
- [설계](docs/design.md): 라벨 정의, 실패 시나리오 목록, 라벨 형식, 폴더 구조
- [결정 기록](docs/decisions.md): 무엇을 왜 그렇게 정했는지
- [발표 자료 (PPT)](docs/portfolio/test-failure-triage_발표.pptx) · [포트폴리오 문서 (Word)](docs/portfolio/test-failure-triage_포트폴리오.docx): 위 결과를 12장 슬라이드와 5쪽 문서로 정리

## 기술 스택
Python, pytest, Docker, Ollama, LangGraph, Streamlit(2단계)
