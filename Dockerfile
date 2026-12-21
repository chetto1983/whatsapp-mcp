# syntax=docker/dockerfile:1.7

# Fused remote MCP image:
# - Authenticated tenant gateway on :8081 supervising isolated Go runtimes.
# - One remote Python MCP server on :8080 for every OAuth subject.

FROM golang:1.27.5-bookworm AS bridge-build

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src/whatsapp-bridge
COPY whatsapp-bridge/go.mod whatsapp-bridge/go.sum ./
RUN go mod download
COPY whatsapp-bridge/ ./
RUN CGO_ENABLED=1 go build -trimpath -ldflags="-s -w" -o /out/whatsapp-bridge .

FROM python:3.11-slim

# apt-get upgrade takes the security fixes the base image trails: on 2026-11-09 Aura's weekly
# scan found apt 3.0.3 (CVE-2026-109518) and zlib1g 1.3.1-1+b1 (CVE-2026-76844, CVE-2026-85091)
# in its Debian 13 layer. The publish workflows pass the ISO week as APT_WEEK, which every RUN
# below receives, so the layer leaves the GHA cache and runs again once a week. The echo only
# makes that dependency visible in the command. The echo also names shadow
# CVE-2026-150246 (Aura #398 weekly scan, 2026-12-21): changing it busts the
# cached apt layer so the upgrade below reruns and picks up the fixed shadow
# package instead of reusing a pre-fix layer from the same ISO week.
ARG APT_WEEK=""
RUN echo "apt week: ${APT_WEEK} shadow CVE-2026-150246" >/dev/null \
    && apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends ca-certificates curl ffmpeg \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv==0.13.5 setuptools==84.2.1

WORKDIR /app
COPY whatsapp-mcp-server/ ./whatsapp-mcp-server/
COPY whatsapp-bridge/ ./whatsapp-bridge/
COPY --from=bridge-build /out/whatsapp-bridge /usr/local/bin/whatsapp-bridge
COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh

RUN cd /app/whatsapp-mcp-server \
    && uv sync --locked --no-dev \
    && sed -i 's/\r$//' /usr/local/bin/entrypoint.sh \
    && chmod +x /usr/local/bin/entrypoint.sh

ENV WHATSAPP_GATEWAY_HOST=0.0.0.0
ENV WHATSAPP_GATEWAY_PORT=8081
ENV WHATSAPP_API_URL=http://127.0.0.1:8081/api
ENV WHATSAPP_STORE_ROOT=/app/whatsapp-bridge/store
ENV WHATSAPP_MCP_TRANSPORT=http
ENV WHATSAPP_MCP_HOST=0.0.0.0
ENV WHATSAPP_MCP_PORT=8080
ENV WHATSAPP_MCP_ALLOWED_HOSTS=127.0.0.1:*,localhost:*,[::1]:*,whatsapp:*
ENV WHATSAPP_MCP_ALLOWED_ORIGINS=http://127.0.0.1:*,http://localhost:*,http://[::1]:*,http://whatsapp:*

EXPOSE 8080 8081

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -fsS http://localhost:8081/healthz || exit 1

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
