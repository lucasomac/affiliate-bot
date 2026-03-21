from typing import List, Optional

from platforms.base_platform import BasePlatform, AffiliateResult
from platforms.mercadolivre import MercadoLivrePlatform
from utils.logger import get_logger

logger = get_logger(__name__)


class PlatformRouter:
    """
    Roteador central de plataformas de afiliados.

    Recebe qualquer URL e delega automaticamente para a plataforma correta.
    Para registrar uma nova plataforma (ex: Shopee, Amazon), basta instanciá-la
    e passá-la em `extra_platforms` — sem alterar handlers nem lógica do bot.

    Exemplo de extensão futura:
        router = PlatformRouter(extra_platforms=[ShopeePlatform(), AmazonPlatform()])
    """

    def __init__(self, extra_platforms: Optional[List[BasePlatform]] = None):
        # Plataformas registradas por padrão
        self._platforms: List[BasePlatform] = [
            MercadoLivrePlatform(),
        ]

        # Permite injetar plataformas adicionais em runtime
        if extra_platforms:
            self._platforms.extend(extra_platforms)

        logger.info(
            "PlatformRouter iniciado com %d plataforma(s): %s",
            len(self._platforms),
            [p.name for p in self._platforms],
        )

    def resolve(self, url: str) -> Optional[BasePlatform]:
        """
        Encontra a primeira plataforma capaz de processar a URL.

        Args:
            url: URL recebida pelo bot.

        Returns:
            Instância da plataforma compatível, ou None se nenhuma for encontrada.
        """
        for platform in self._platforms:
            if platform.can_handle(url):
                logger.debug("URL roteada para '%s': %s", platform.name, url)
                return platform

        logger.warning("Nenhuma plataforma encontrada para a URL: %s", url)
        return None

    def process(self, url: str) -> AffiliateResult:
        """
        Resolve a plataforma e processa a URL em uma única chamada.

        Args:
            url: URL do produto recebida pelo bot.

        Returns:
            AffiliateResult com código do produto e link de afiliado.

        Raises:
            ValueError: Se nenhuma plataforma suportar a URL fornecida.
        """
        platform = self.resolve(url)

        if platform is None:
            raise ValueError(
                f"URL não reconhecida por nenhuma plataforma cadastrada: '{url}'. "
                "Plataformas suportadas: "
                + ", ".join(p.name for p in self._platforms)
            )

        return platform.process(url)

    @property
    def supported_platforms(self) -> List[str]:
        """Retorna os nomes de todas as plataformas registradas."""
        return [p.name for p in self._platforms]
