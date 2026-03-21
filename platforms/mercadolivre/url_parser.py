import re
from urllib.parse import urlparse

from utils.logger import get_logger

logger = get_logger(__name__)

# Padrões de URL válidos do Mercado Livre
_ML_DOMAINS = (
    "mercadolivre.com.br",
    "mercadolibre.com",       # versão internacional
    "mercadolivre.com",
    "mlm.mercadolivre.com.br",
)

# Código do produto: MLB seguido de números (com ou sem hífen separador)
# Exemplos válidos: MLB123456789 | MLB-123456789 | MLB-1234-5678
_PRODUCT_CODE_PATTERN = re.compile(r"(MLB-?\d[\d-]*\d)", re.IGNORECASE)


def is_mercadolivre_url(url: str) -> bool:
    """
    Verifica se a URL pertence ao domínio do Mercado Livre.

    Args:
        url: URL a ser verificada.

    Returns:
        True se o domínio for reconhecido como Mercado Livre.
    """
    try:
        hostname = urlparse(url).hostname or ""
        return any(domain in hostname for domain in _ML_DOMAINS)
    except Exception:
        return False


def extract_product_code(url: str) -> str:
    """
    Extrai o código do produto (ex: MLB-123456789) de uma URL do Mercado Livre.

    Suporta os formatos de URL mais comuns:
    - https://www.mercadolivre.com.br/produto-nome/p/MLB123456789
    - https://produto.mercadolivre.com.br/MLB-123456789-descricao
    - https://www.mercadolivre.com.br/.../MLB123456789

    Args:
        url: URL do produto no Mercado Livre.

    Returns:
        Código do produto em letras maiúsculas. Ex: 'MLB-123456789'.

    Raises:
        ValueError: Se nenhum código MLB for encontrado na URL.
    """
    match = _PRODUCT_CODE_PATTERN.search(url)

    if not match:
        logger.warning("Código MLB não encontrado na URL: %s", url)
        raise ValueError(
            f"Não foi possível extrair o código do produto da URL: '{url}'. "
            "Certifique-se de que é um link válido do Mercado Livre."
        )

    code = match.group(1).upper()
    logger.debug("Código extraído: %s — URL: %s", code, url)
    return code
