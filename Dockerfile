# singo-mate MCP 서버 (비 마이 에이전트 공모전)
# 빌더 Git 소스 빌드는 이 Dockerfile 기준으로 이미지를 만든다.
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .

ENV PORT=8000
EXPOSE 8000

CMD ["python3", "server.py"]
