"""
Stub do módulo telegram para permitir testes sem instalar python-telegram-bot.
Usado apenas no ambiente de CI/testes locais sem acesso à ‘internet’.
"""
from unittest.mock import MagicMock

# Stub das classes usadas nos imports do projeto
Update = MagicMock
Application = MagicMock


class ParseMode:
    MARKDOWN = "Markdown"
    HTML = "HTML"


class ContextTypes:
    DEFAULT_TYPE = MagicMock


class filters:
    TEXT = MagicMock()
    COMMAND = MagicMock()

    @staticmethod
    def __and__(other):
        return MagicMock()


class CommandHandler:
    def __init__(self, *args, **kwargs):
        pass


class MessageHandler:
    def __init__(self, *args, **kwargs):
        pass


# Submodule stubs
constants = MagicMock()
constants.ParseMode = ParseMode

ext = MagicMock()
ext.Application = Application
ext.CommandHandler = CommandHandler
ext.MessageHandler = MessageHandler
ext.ContextTypes = ContextTypes
ext.filters = filters
