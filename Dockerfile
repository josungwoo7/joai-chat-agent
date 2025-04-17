FROM python:3.11-slim
# 빌드 의존성 사전 설치
# 빌드 의존성 사전 설치
RUN apt-get update && apt-get install -y \
    build-essential cmake\
    && rm -rf /var/lib/apt/lists/*
RUN apt-get update && apt-get install -y qemu-user-static
WORKDIR /app
COPY requirements.txt .
RUN pip install "numpy>=1.26.2,<1.27"
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
COPY . /app/
COPY ./templates /app/

EXPOSE 5500
CMD ["python", "app.py"]