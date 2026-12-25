FROM python:3.14-slim

WORKDIR /app

RUN useradd -r -s /usr/sbin/nologin todo-app

COPY backend.py .

USER todo-app

CMD ["python3", "backend.py"]
