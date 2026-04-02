from urllib.parse import urlparse, urlunparse, urlencode, parse_qs
from typing import Optional

import httpx

from platforms.base_platform import BasePlatform, AffiliateResult, ProductData
from platforms.mercadolivre.url_parser import (
    is_mercadolivre_url,
    extract_product_code,
)
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)

_AFFILIATE_PARAM = "matt_tool"
_AFFILIATE_WORD_PARAM = "matt_word"
_API_BASE_URL = "https://api.mercadolibre.com/items"


class MercadoLivrePlatform(BasePlatform):
    """
    Implementação da plataforma Mercado Livre.

    Responsável por:
    - Reconhecer URLs do ML
    - Extrair o código do produto (MLB-XXXXXXXXX)
    - Gerar o link de afiliado com rastreamento
    - Consultar a API pública de catálogo para dados enriquecidos do produto
    """

    @property
    def name(self) -> str:
        return "Mercado Livre"

    def can_handle(self, url: str) -> bool:
        """Retorna True para qualquer URL do domínio Mercado Livre."""
        result = is_mercadolivre_url(url)
        logger.debug("can_handle('%s') → %s", url, result)
        return result

    def extract_product_code(self, url: str) -> str:
        """Delega a extração ao parser especializado."""
        return extract_product_code(url)

    def generate_affiliate_link(self, url: str) -> str:
        """
        Gera o link de afiliado anexando o parâmetro de rastreamento à URL.

        O parâmetro `matt_tool` é o identificador oficial do afiliado no
        programa do Mercado Livre. A URL original é preservada integralmente;
        apenas o parâmetro de rastreamento é adicionado (ou sobrescrito, caso
        já exista na URL recebida).
        """
        parsed = urlparse(url)

        existing_params = parse_qs(parsed.query, keep_blank_values=True)
        existing_params[_AFFILIATE_PARAM] = [settings.ML_AFFILIATE_ID]
        existing_params[_AFFILIATE_WORD_PARAM] = [settings.ML_AFFILIATE_WORD]

        flat_params = {k: v[0] for k, v in existing_params.items()}
        new_query = urlencode(flat_params)

        affiliate_url = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            "",
        ))

        logger.info(
            "Link de afiliado gerado | plataforma=%s | affiliate_id=%s",
            self.name,
            settings.ML_AFFILIATE_ID,
        )
        return affiliate_url

    async def fetch_product_data(self, product_code: str) -> Optional[ProductData]:
        """
        Consulta a API pública de catálogo do Mercado Livre e retorna os dados
        enriquecidos do produto.

        Endpoint: GET https://api.mercadolibre.com/items/{product_code}
        Não requer autenticação para itens públicos.

        Args:
            product_code: Código MLB do produto (ex: MLB123456789).

        Returns:
            ProductData preenchido com os campos disponíveis, ou None em caso de erro.
        """
        # Remove hífen para garantir compatibilidade com a API (MLB123 não MLB-123)
        code = product_code.replace("-", "")
        url = f"{_API_BASE_URL}/{code}"

        logger.info("Consultando API | plataforma=%s | url=%s", self.name, url)

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)

            logger.debug(
                "Resposta da API | plataforma=%s | status=%s | body=%s",
                self.name,
                response.status_code,
                response.text[:2000],  # limita o log a 2000 chars
            )

            if response.status_code != 200:
                logger.warning(
                    "API retornou status inesperado | plataforma=%s | status=%s",
                    self.name,
                    response.status_code,
                )
                return None

            data = response.json()

            return ProductData(
                title=data.get("title"),
                price=data.get("price"),
                currency=data.get("currency_id"),
                condition=data.get("condition"),
                thumbnail=data.get("thumbnail"),
                permalink=data.get("permalink"),
                available_quantity=data.get("available_quantity"),
                raw=data,
            )

        except httpx.TimeoutException:
            logger.warning("Timeout ao consultar API | plataforma=%s | código=%s", self.name, code)
            return None
        except Exception as exc:
            logger.exception("Erro ao consultar API | plataforma=%s | erro=%s", self.name, exc)
            return None

    def process(self, url: str) -> AffiliateResult:
        """
        Sobrescreve o método base apenas para adicionar log detalhado.
        A lógica de orquestração permanece no BasePlatform.
        """
        logger.info("Processando URL do %s: %s", self.name, url)
        result = super().process(url)
        logger.info("Processamento concluído | código=%s", result.product_code)
        return result

