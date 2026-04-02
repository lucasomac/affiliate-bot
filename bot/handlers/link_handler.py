import re
from typing import Optional
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from bot.middlewares.platform_router import PlatformRouter
from platforms.base_platform import AffiliateResult, ProductData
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


def _format_price(price: Optional[float], currency: Optional[str]) -> str:
    """Formata preço com símbolo da moeda."""
    if price is None:
        return "—"
    symbols = {"BRL": "R$", "USD": "US$", "ARS": "AR$"}
    symbol = symbols.get(currency or "", currency or "")
    return f"{symbol} {price:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _format_condition(condition: Optional[str]) -> str:
    """Traduz a condição do produto para PT-BR."""
    return {"new": "Novo", "used": "Usado", "not_specified": "Não informado"}.get(
        condition or "", condition or "—"
    )


def _build_result_message(result: AffiliateResult) -> str:
    """
    Monta a mensagem de resposta com os dados do produto.
    Se `product_data` estiver disponível, exibe informações enriquecidas.
    Caso contrário, exibe apenas o código e o link de afiliado.
    """
    pd: Optional[ProductData] = result.product_data
    lines = []

    # ── Cabeçalho ────────────────────────────────────────────────────────────
    lines.append(f"✅ <b>Produto processado — {_escape_html(result.platform_name)}</b>\n")

    # ── Dados enriquecidos (quando disponíveis) ───────────────────────────────
    if pd:
        if pd.title:
            lines.append(f"📌 <b>Título:</b> {_escape_html(pd.title)}")
        if pd.price is not None:
            lines.append(f"💰 <b>Preço:</b> {_format_price(pd.price, pd.currency)}")
        if pd.condition:
            lines.append(f"📦 <b>Condição:</b> {_format_condition(pd.condition)}")
        if pd.available_quantity is not None:
            lines.append(f"🏭 <b>Estoque:</b> {pd.available_quantity} unidade(s)")
        lines.append("")

    # ── Dados de afiliado (sempre presentes) ─────────────────────────────────
    lines.append(f"🏷️ <b>Código do produto:</b>\n<code>{_escape_html(result.product_code)}</code>\n")
    lines.append(f"🔗 <b>Link de afiliado:</b>\n{_escape_html(result.affiliate_link)}")

    return "\n".join(lines)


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
    2. Delega ao PlatformRouter para processar (código + link de afiliado)
    3. Consulta a API da plataforma para dados enriquecidos do produto
    4. Responde com todas as informações disponíveis formatadas
    5. Em caso de erro, responde com mensagem clara ao usuário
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

    platform = _router.resolve(url)
    if platform is None:
        await update.message.reply_text(_build_unsupported_message(), parse_mode=ParseMode.HTML)
        return

    try:
        # Processa URL → código + link de afiliado
        result: AffiliateResult = _router.process(url)

        # Enriquece com dados da API (genérico — funciona para qualquer plataforma)
        product_data = await platform.fetch_product_data(result.product_code)
        if product_data:
            logger.info(
                "Dados da API obtidos | plataforma=%s | título='%s' | preço=%s %s",
                result.platform_name,
                product_data.title,
                product_data.price,
                product_data.currency,
            )
        else:
            logger.info(
                "API não disponível ou sem dados | plataforma=%s | código=%s",
                result.platform_name,
                result.product_code,
            )

        result.product_data = product_data

        await update.message.reply_text(
            _build_result_message(result),
            parse_mode=ParseMode.HTML,
        )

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

