# Sanad as a public Hugging Face Space (Docker SDK). Nothing about visitors is stored on the server (public mode).
# The Space repository holds only this folder: the code is taken from GitHub at build time (SANAD_REF: a branch or a tag).
ARG SANAD_REF=main

FROM node:22-slim AS web
ARG SANAD_REF
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 --branch ${SANAD_REF} https://github.com/Ayyoubsghuri/Sanad.git /src
WORKDIR /src/frontend
RUN npm ci --legacy-peer-deps && npm run build

FROM python:3.12-slim
ARG SANAD_REF
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 user
RUN git clone --depth 1 --branch ${SANAD_REF} https://github.com/Ayyoubsghuri/Sanad.git /src
# the small reranker needs torch: the CPU build only (much smaller than the default one)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir "/src/backend[local-models]"
COPY --from=web /src/frontend/dist /app/frontend
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh && cp -r /src/backend /app/backend && chown -R user:user /app

USER user
ENV HOME=/home/user \
    LEGALRAG_PUBLIC_MODE=true \
    LEGALRAG_HOST=0.0.0.0 \
    LEGALRAG_PORT=7860 \
    LEGALRAG_FRONTEND_DIR=/app/frontend \
    LEGALRAG_DATA_DIR=/home/user/sanad-data \
    LEGALRAG_EMBEDDINGS_SOURCE=cloudflare \
    LEGALRAG_NER_ENABLED=false \
    HF_HUB_DISABLE_PROGRESS_BARS=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app/backend
EXPOSE 7860
CMD ["/app/start.sh"]
