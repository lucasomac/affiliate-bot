import asyncio

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from bot.handlers.link_handler import start_handler, help_handler, link_handler
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


def build_application() -> Application:
    """
    Constrói e configura a aplicação do Telegram com todos os handlers registrados.

    Separar a construção do `run` facilita testes de integração futuros,
    onde é possível construir a aplicação sem executá-la.

    Returns:
        Instância configurada do Application pronta para execução.
    """
    app = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # ── Comandos ──────────────────────────────────
    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help", help_handler))

    # ── Mensagens de texto (captura qualquer texto que não seja comando) ──
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, link_handler)
    )

    logger.info("Handlers registrados: /start, /help, mensagens de texto")
    return app


def main() -> None:
    """
    Entry point principal do bot.

    Inicializa a aplicação e inicia o polling — modo de operação que
    consulta continuamente a API do Telegram por novas mensagens.
    Para produção em cloud, o polling é suficiente e não requer
    configuração de webhook ou porta exposta.
    """
    logger.info("Iniciando Affiliate Bot...")

    # Cria explicitamente o event loop — necessário para Python 3.10+
    # Em Python 3.14 o asyncio.get_event_loop() não cria mais o loop automaticamente
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = build_application()

    logger.info("Bot em execução. Aguardando mensagens (Ctrl+C para encerrar)...")

    # `run_polling` gerencia o loop de eventos internamente,
    # incluindo shutdown gracioso ao receber SIGINT/SIGTERM
    app.run_polling(
        poll_interval=1.0,        # intervalo entre chamadas à API (segundos)
        timeout=10,               # timeout de long-polling
        drop_pending_updates=True # ignora mensagens acumuladas antes de iniciar
    )


if __name__ == "__main__":
    main()
