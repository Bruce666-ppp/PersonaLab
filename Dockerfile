FROM node:24-bookworm-slim AS client
WORKDIR /build
COPY web/package*.json ./
RUN npm ci --ignore-scripts --no-fund --no-audit
COPY web/index.html web/tsconfig.json web/vite.config.ts ./
COPY web/src/ ./src/
COPY web/site/ ./site/
RUN npm run build

FROM mcr.microsoft.com/playwright/python:v1.66.0-noble
ENV LAB_CONTAINER=1 LAB_DATA=/data PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir --disable-pip-version-check -r requirements.txt \
    && mkdir -p /data && chown pwuser /data
COPY lab/ ./lab/
COPY --from=client /build/dist/ ./web/dist/
USER pwuser
EXPOSE 8000
ENTRYPOINT ["python", "-m", "lab"]
