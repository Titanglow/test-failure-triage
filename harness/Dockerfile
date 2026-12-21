# 1단계: 네이티브 라이브러리 빌드 (full 이미지에는 gcc가 들어 있음)
FROM python:3.12 AS build
COPY sut/native /src
RUN gcc -shared -fPIC -O0 -o /src/libchecksum.so /src/checksum.c \
 && gcc -shared -fPIC -O0 -o /src/libtree.so /src/tree.c

# 2단계: 실행 이미지
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir pytest==8.3.4 pytest-timeout==2.3.1 pytest-randomly==3.16.0
COPY pyproject.toml ./
COPY sut ./sut
COPY scenarios ./scenarios
COPY harness ./harness
COPY --from=build /src/libchecksum.so /src/libtree.so ./sut/native/
RUN mkdir -p /work /out && chmod 1777 /work /out
ENTRYPOINT ["python", "/app/harness/in_container.py"]
