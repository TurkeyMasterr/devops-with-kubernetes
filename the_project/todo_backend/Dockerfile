FROM python:3.14-slim

WORKDIR /app
RUN useradd -r -s /usr/sbin/nologin todo-app

COPY backend.py requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

USER todo-app

CMD ["python3", "backend.py"]
