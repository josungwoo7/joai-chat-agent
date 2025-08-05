FROM python:3.11-slim

# 기본 빌드 및 시스템 라이브러리 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    gcc \
    g++ \
    libffi-dev \
    libjpeg-dev \
    libpoppler-cpp-dev \
    libx11-dev \
    curl \
    git \
    ca-certificates \
    pkg-config \
    qemu-user-static \
    && rm -rf /var/lib/apt/lists/*

# Rust 설치 (orjson 등 빌드용)
RUN curl https://sh.rustup.rs -sSf | bash -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"

WORKDIR /app

# NumPy 먼저 설치 (다른 lib 의존 줄이기 위해)
COPY requirements.txt .
RUN pip install "numpy>=1.26.2,<1.27"

# 나머지 requirements 설치
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 앱 소스 복사
COPY . /app/
COPY ./templates /app/

EXPOSE 5500

CMD ["python", "app.py"]
