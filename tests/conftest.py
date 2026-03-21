"""
Configuração global de testes.
Define variáveis de ambiente antes de qualquer import do projeto,
evitando o EnvironmentError do settings.py em ambiente de CI.
"""
import os
import sys

# ── Variáveis de ambiente para testes ────────────────────────────────────────
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "TEST_TOKEN_PLACEHOLDER")
os.environ.setdefault("ML_AFFILIATE_ID", "TEST_AFFILIATE_ID")
os.environ.setdefault("LOG_LEVEL", "WARNING")  # silencia logs durante testes

# ── Garante que a raiz do projeto está no PYTHONPATH ─────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ── Stubs do módulo telegram (não instalado no ambiente de CI) ────────────────
import tests.telegram_stub as _tg_stub
sys.modules.setdefault("telegram", _tg_stub)
sys.modules.setdefault("telegram.ext", _tg_stub.ext)
sys.modules.setdefault("telegram.constants", _tg_stub.constants)
