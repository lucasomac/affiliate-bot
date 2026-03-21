from urllib.parse import urlparse, urlunparse, urlencode, parse_qs

from config.settings import settings
from platforms.base_platform import BasePlatform, AffiliateResult
from platforms.mercadolivre.url_parser import (
    is_mercadolivre_url,
    extract_product_code,
)
from utils.logger import get_logger

logger = get_logger(__name__)

# Parâmetro de rastreamento oficial do programa de afiliados do ML
# Referência: https://developers.mercadolivre.com.br/pt_br/afiliados
_AFFILIATE_PARAM = "matt_tool"


class MercadoLivrePlatform(BasePlatform):
    """
    Implementação da plataforma Mercado Livre.

    Responsável por:
    - Reconhecer URLs do ML
    - Extrair o código do produto (MLB-XXXXXXXXX)
    - Gerar o link de afiliado com rastreamento

    Para adicionar outra plataforma no futuro, basta criar uma classe
    análoga a esta herdando de BasePlatform — sem alterar nada aqui.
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

        O parâmetro 'matt_tool' é o identificador oficial do afiliado no
        programa do Mercado Livre. A URL original é preservada integralmente;
        apenas o parâmetro de rastreamento é adicionado (ou sobrescrito, caso
        já exista na URL recebida).

        Args:
            url: URL original do produto no Mercado Livre.

        Returns:
            URL com o parâmetro `matt_tool=<affiliate_id>` adicionado.
        """
        parsed = urlparse(url)

        # Preserva query params existentes, sobrescrevendo apenas o de afiliado
        existing_params = parse_qs(parsed.query, keep_blank_values=True)
        existing_params[_AFFILIATE_PARAM] = [settings.ML_AFFILIATE_ID]

        # Reconstrói a query ‘string’ mantendo a ordem dos parâmetros originais
        flat_params = {k: v[0] for k, v in existing_params.items()}
        new_query = urlencode(flat_params)

        affiliate_url = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            "",  # remove fragment (#âncora) para links limpos
        ))

        logger.info(
            "Link de afiliado gerado | plataforma=%s | affiliate_id=%s",
            self.name,
            settings.ML_AFFILIATE_ID,
        )
        return affiliate_url

    def process(self, url: str) -> AffiliateResult:
        """
        Sobrescreve o método base apenas para adicionar log detalhado.
        A lógica de orquestração permanece no BasePlatform.
        """
        logger.info("Processando URL do %s: %s", self.name, url)
        result = super().process(url)
        logger.info(
            "Processamento concluído | código=%s", result.product_code
        )
        return result
