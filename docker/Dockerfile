FROM registry.access.redhat.com/ubi9/python-312-minimal:latest AS base

WORKDIR /opt/app

COPY requirements.txt .

RUN pip3 install --no-cache-dir --upgrade pip && \
    pip3 install --no-cache-dir -r requirements.txt

COPY --chown=1001:0 . .

USER 1001

# ── API + Temporal client ────────────────────────────────────────────────────
FROM base AS api

COPY --chown=1001:0 docker/entrypoint.sh /usr/local/bin/entrypoint.sh

EXPOSE ${API_PORT:-23200}

ENTRYPOINT ["entrypoint.sh"]
CMD uvicorn api.main:app --host ${API_HOST:-0.0.0.0} --port ${API_PORT:-23200}

# ── Temporal worker ──────────────────────────────────────────────────────────
FROM base AS worker

CMD ["python3", "-m", "temporal.worker"]

# ── Frontend ─────────────────────────────────────────────────────────────────
FROM node:22-alpine AS frontend-build

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json* ./

RUN npm ci

COPY frontend/ .

RUN npm run build

FROM nginx:alpine AS frontend

COPY docker/nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=frontend-build /app/dist /usr/share/nginx/html

EXPOSE ${FRONTEND_PORT:-80}
