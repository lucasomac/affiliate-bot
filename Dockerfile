# ── Build stage ───────────────────────────────────────────────────────────────
FROM python:3.11-slim AS base

# Evita geração de .pyc e força output sem buffer (logs em tempo real)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instala dependências antes de copiar o código (aproveita cache do Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── App stage ─────────────────────────────────────────────────────────────────
COPY . .

# Variáveis de ambiente devem ser injetadas pela plataforma de cloud (não no Dockerfile)
# Exemplo Railway/Render: configure TELEGRAM_BOT_TOKEN e ML_AFFILIATE_ID no painel

CMD ["python", "run.py"]
