FROM python 3.14-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python 3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONNUNBUFFERED=1
RUN useradd --create-home --uid 1001 appuser
WORKDIR /app
COPY --from=builder /install /usr/local
COPY app/ ./app
USER appuser
EXPOSE 8000
