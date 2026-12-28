FROM python:3.14-slim

WORKDIR /app
RUN useradd -r -s /usr/sbin/nologin todo-random
COPY todo-random.py .
USER todo-random

CMD ["python3", "todo-random.py"]
