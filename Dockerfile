# 화면(Streamlit) 실행 이미지. 저장된 결과·데이터셋을 보고, 규칙 기반 + Mock으로 흐름을 돌린다.
# 실패 시나리오를 만드는 이미지는 harness/Dockerfile (따로 있음).
#   docker build -t test-failure-triage-app .
#   docker run --rm -p 127.0.0.1:8501:8501 test-failure-triage-app
# 호스트의 Ollama를 쓰려면: -e OLLAMA_BASE_URL=http://host.docker.internal:11434
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY sut ./sut
COPY harness ./harness
COPY scenarios ./scenarios
COPY triage ./triage
RUN pip install --no-cache-dir ".[ui]"
COPY config ./config
COPY app ./app
COPY dataset ./dataset
COPY reports ./reports
COPY .streamlit ./.streamlit
EXPOSE 8501
# 컨테이너 안에서는 0.0.0.0으로 열어야 -p 로 연결된다. 밖에서 막는 건 -p 127.0.0.1:... 로 한다.
# 이미지 안 파일은 바뀌지 않으므로 파일 감시는 끈다 (WSL 감시 안내 메시지도 없어짐)
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.fileWatcherType=none"]
