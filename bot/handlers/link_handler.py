import re

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from bot.middlewares.platform_router import PlatformRouter
from platforms.base_platform import AffiliateResult
from utils.logger import get_logger

logger = get_logger(__name__)

# Regex simples para detetar se a mensagem contém uma URL
_URL_PATTERN = re.compile(r"https?://\S+", re.IGNORECASE)

# Instância compartilhada do roteador — criada uma vez, reutilizada em todos os handlers
_router = PlatformRouter()


# ── Mensagens de resposta ──────────────────────────────────────────────────────

def _build_start_message() -> str:
    platforms = ", ".join(_router.supported_platforms)
    return (
        "👋 *Bem-vindo ao Bot de Afiliados!*\n\n"
        "Envie o link de qualquer produto e eu gero automaticamente:\n"
        "• 🔗 O link de afiliado com rastreamento\n"
        "• 🏷️ O código do produto para busca direta na plataforma\n\n"
        f"📦 *Plataformas suportadas:* {platforms}\n\n"
        "Digite /help para ver mais detalhes."
    )


def _build_help_message() -> str:
    return (
        "ℹ️ *Como usar o bot:*\n\n"
        "1️⃣ Copie o link do produto na loja\n"
        "2️⃣ Cole aqui no chat e envie\n"
        "3️⃣ O bot retorna o link de afiliado e o código do produto\n\n"
        "*Comandos disponíveis:*\n"
        "/start — Apresentação do bot\n"
        "/help  — Esta mensagem de ajuda\n\n"
        "*Exemplo de link aceito:*\n"
        "`https://www.mercadolivre.com.br/produto/p/MLB123456789`\n\n"
        "⚠️ Envie apenas um link por mensagem para melhor resultado."
    )


def _build_result_message(result: AffiliateResult) -> str:
    return (
        f"✅ *Produto processado — {result.platform_name}*\n\n"
        f"🏷️ *Código do produto:*\n`{result.product_code}`\n\n"
        f"🔗 *Link de afiliado:*\n{result.affiliate_link}"
    )


def _build_error_message(error: Exception) -> str:
    return (
        "❌ *Não foi possível processar o link.*\n\n"
        f"Motivo: {error}\n\n"
        "Verifique se o link é válido e tente novamente.\n"
        "Em caso de dúvidas, use /help."
    )


def _build_unsupported_message() -> str:
    platforms = ", ".join(_router.supported_platforms)
    return (
        "⚠️ *Nenhum link reconhecido na mensagem.*\n\n"
        f"Plataformas suportadas: *{platforms}*\n\n"
        "Envie um link válido ou use /help para mais informações."
    )


# ── Handlers ──────────────────────────────────────────────────────────────────

async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Responde ao comando /start com a mensagem de boas-vindas."""
    user = update.effective_user
    logger.info("Comando /start recebido | user_id=%s", user.id if user else "unknown")

    await update.message.reply_text(
        _build_start_message(),
        parse_mode=ParseMode.MARKDOWN,
    )


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Responde ao comando /help com as instruções de uso."""
    user = update.effective_user
    logger.info("Comando /help recebido | user_id=%s", user.id if user else "unknown")

    await update.message.reply_text(
        _build_help_message(),
        parse_mode=ParseMode.MARKDOWN,
    )


async def link_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Processa mensagens de texto contendo URLs.

    Fluxo:
    1. Extrai a primeira URL da mensagem
    2. Delega ao PlatformRouter para identificar a plataforma e processar
    3. Responde com o código do produto e o link de afiliado formatados
    4. Em caso de erro, responde com mensagem clara ao usuário
    """
    user = update.effective_user
    message_text = update.message.text or ""

    logger.info(
        "Mensagem recebida | user_id=%s | texto='%s'",
        user.id if user else "unknown",
        message_text[:80],
    )

    # Extrai a URL da mensagem
    url_match = _URL_PATTERN.search(message_text)

    if not url_match:
        logger.debug("Mensagem sem URL detectada, ignorando.")
        await update.message.reply_text(
            _build_unsupported_message(),
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    url = url_match.group(0).rstrip(")")  # remove parêntese ao final se houver

    # Verifica se alguma plataforma suporta a URL antes de processar
    if _router.resolve(url) is None:
        await update.message.reply_text(
            _build_unsupported_message(),
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    # Processa e responde
    try:
        result: AffiliateResult = _router.process(url)

        await update.message.reply_text(
            _build_result_message(result),
            parse_mode=ParseMode.MARKDOWN,
        )

        logger.info(
            "Resultado entregue | user_id=%s | platform=%s | code=%s",
            user.id if user else "unknown",
            result.platform_name,
            result.product_code,
        )

    except ValueError as exc:
        logger.warning("Erro de validação ao processar URL: %s", exc)
        await update.message.reply_text(
            _build_error_message(exc),
            parse_mode=ParseMode.MARKDOWN,
        )

    except Exception as exc:
        logger.exception("Erro inesperado ao processar URL '%s': %s", url, exc)
        await update.message.reply_text(
            "🚨 Ocorreu um erro inesperado. Tente novamente mais tarde.",
            parse_mode=ParseMode.MARKDOWN,
        )
