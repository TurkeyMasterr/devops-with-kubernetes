FROM python:3.14-slim

EXPOSE 3000

WORKDIR /app

RUN useradd -r -s /usr/sbin/nologin todo-app

COPY app.py .

USER todo-app

CMD ["python3", "app.py"]

