import re
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from bot.middlewares.platform_router import PlatformRouter
from platforms.base_platform import AffiliateResult
from utils.logger import get_logger

logger = get_logger(__name__)

_URL_PATTERN = re.compile(r"https?://\S+", re.IGNORECASE)
_router = PlatformRouter()


def _escape_html(text: str) -> str:
    """Escapa caracteres especiais do HTML para exibição segura."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _build_start_message() -> str:
    platforms = ", ".join(_router.supported_platforms)
    return (
        "👋 <b>Bem-vindo ao Bot de Afiliados!</b>\n\n"
        "Envie o link de qualquer produto e eu gero automaticamente:\n"
        "• 🔗 O link de afiliado com rastreamento\n"
        "• 🏷️ O código do produto para busca direta na plataforma\n\n"
        f"📦 <b>Plataformas suportadas:</b> {platforms}\n\n"
        "Digite /help para ver mais detalhes."
    )


def _build_help_message() -> str:
    return (
        "ℹ️ <b>Como usar o bot:</b>\n\n"
        "1️⃣ Copie o link do produto na loja\n"
        "2️⃣ Cole aqui no chat e envie\n"
        "3️⃣ O bot retorna o link de afiliado e o código do produto\n\n"
        "<b>Comandos disponíveis:</b>\n"
        "/start — Apresentação do bot\n"
        "/help  — Esta mensagem de ajuda\n\n"
        "<b>Exemplo de link aceito:</b>\n"
        "<code>https://www.mercadolivre.com.br/produto/p/MLB123456789</code>\n\n"
        "⚠️ Envie apenas um link por mensagem para melhor resultado."
    )


def _build_result_message(result: AffiliateResult) -> str:
    return (
        f"✅ <b>Produto processado — {_escape_html(result.platform_name)}</b>\n\n"
        f"🏷️ <b>Código do produto:</b>\n<code>{_escape_html(result.product_code)}</code>\n\n"
        f"🔗 <b>Link de afiliado:</b>\n{_escape_html(result.affiliate_link)}"
    )


def _build_error_message(error: Exception) -> str:
    return (
        "❌ <b>Não foi possível processar o link.</b>\n\n"
        f"Motivo: {_escape_html(str(error))}\n\n"
        "Verifique se o link é válido e tente novamente.\n"
        "Em caso de dúvidas, use /help."
    )


def _build_unsupported_message() -> str:
    platforms = ", ".join(_router.supported_platforms)
    return (
        "⚠️ <b>Nenhum link reconhecido na mensagem.</b>\n\n"
        f"Plataformas suportadas: <b>{platforms}</b>\n\n"
        "Envie um link válido ou use /help para mais informações."
    )


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Responde ao comando /start com a mensagem de boas-vindas."""
    user = update.effective_user
    logger.info("Comando /start recebido | user_id=%s", user.id if user else "unknown")
    await update.message.reply_text(_build_start_message(), parse_mode=ParseMode.HTML)


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Responde ao comando /help com as instruções de uso."""
    user = update.effective_user
    logger.info("Comando /help recebido | user_id=%s", user.id if user else "unknown")
    await update.message.reply_text(_build_help_message(), parse_mode=ParseMode.HTML)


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

    url_match = _URL_PATTERN.search(message_text)

    if not url_match:
        await update.message.reply_text(_build_unsupported_message(), parse_mode=ParseMode.HTML)
        return

    url = url_match.group(0).rstrip(")")

    if _router.resolve(url) is None:
        await update.message.reply_text(_build_unsupported_message(), parse_mode=ParseMode.HTML)
        return

    try:
        result: AffiliateResult = _router.process(url)

        await update.message.reply_text(_build_result_message(result), parse_mode=ParseMode.HTML)

        logger.info(
            "Resultado entregue | user_id=%s | platform=%s | code=%s",
            user.id if user else "unknown",
            result.platform_name,
            result.product_code,
        )

    except ValueError as exc:
        logger.warning("Erro de validação ao processar URL: %s", exc)
        await update.message.reply_text(_build_error_message(exc), parse_mode=ParseMode.HTML)

    except Exception as exc:
        logger.exception("Erro inesperado ao processar URL '%s': %s", url, exc)
        await update.message.reply_text(
            "🚨 Ocorreu um erro inesperado. Tente novamente mais tarde.",
            parse_mode=ParseMode.HTML,
        )
