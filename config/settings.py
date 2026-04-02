import os
from dotenv import load_dotenv

load_dotenv()


def _require(var: str) -> str:
    """Lê uma variável de ambiente obrigatória ou lança erro descritivo."""
    value = os.getenv(var)
    if not value:
        raise EnvironmentError(
            f"Variável de ambiente obrigatória não definida: '{var}'. "
            f"Consulte o arquivo .env.example para referência."
        )
    return value


class Settings:
    """Centraliza o acesso a todas as configurações do projeto."""

    # ── Telegram ──────────────────────────────────
    TELEGRAM_BOT_TOKEN: str = _require("TELEGRAM_BOT_TOKEN")

    # ── Mercado Livre ──────────────────────────────
    ML_AFFILIATE_ID: str = _require("ML_AFFILIATE_ID")
    ML_AFFILIATE_WORD: str = _require("ML_AFFILIATE_WORD")

    # ── Geral ──────────────────────────────────────
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()


settings = Settings()
