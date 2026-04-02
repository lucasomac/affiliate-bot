from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict, Any


@dataclass
class ProductData:
    """
    Dados enriquecidos do produto retornados pela API da plataforma.
    Campos opcionais — cada plataforma preenche o que sua API disponibiliza.
    """
    title: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    condition: Optional[str] = None        # "new" | "used"
    thumbnail: Optional[str] = None        # URL da imagem principal
    permalink: Optional[str] = None        # URL canônica do produto
    available_quantity: Optional[int] = None
    raw: Dict[str, Any] = field(default_factory=dict)  # resposta bruta da API


@dataclass
class AffiliateResult:
    """Resultado padronizado retornado por qualquer plataforma."""
    platform_name: str
    product_code: str
    affiliate_link: str
    original_link: str
    product_data: Optional[ProductData] = None  # preenchido se a API for chamada


class BasePlatform(ABC):
    """
    Interface base que toda plataforma de afiliados deve implementar.

    Ao adicionar uma nova plataforma (ex: Shopee, Amazon), basta criar
    uma classe que herde de BasePlatform e implemente os três métodos abaixo.
    O roteador detectará e usará a nova plataforma automaticamente.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Nome legível da plataforma. Ex: 'Mercado Livre'."""

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """
        Verifica se esta plataforma é responsável por processar a URL.

        Args:
            url: URL recebida pelo bot.

        Returns:
            True se a plataforma reconhece e sabe processar a URL.
        """

    @abstractmethod
    def extract_product_code(self, url: str) -> str:
        """
        Extrai o código único do produto a partir da URL.

        Args:
            url: URL do produto na plataforma.

        Returns:
            Código do produto. Ex: 'MLB-XXXXXXXXX' no Mercado Livre.

        Raises:
            ValueError: Se o código não puder ser extraído da URL.
        """

    @abstractmethod
    def generate_affiliate_link(self, url: str) -> str:
        """
        Gera o link de afiliado a partir da URL original do produto.

        Args:
            url: URL do produto na plataforma.

        Returns:
            URL com os parâmetros de rastreamento do afiliado.

        Raises:
            ValueError: Se o link de afiliado não puder ser gerado.
        """

    def process(self, url: str) -> AffiliateResult:
        """
        Orquestra a extração do código e geração do link de afiliado.
        Método concreto — não precisa ser sobrescrito pelas subclasses.

        Args:
            url: URL do produto na plataforma.

        Returns:
            AffiliateResult com todos os dados do produto processado.
        """
        product_code = self.extract_product_code(url)
        affiliate_link = self.generate_affiliate_link(url)

        return AffiliateResult(
            platform_name=self.name,
            product_code=product_code,
            affiliate_link=affiliate_link,
            original_link=url,
        )

    async def fetch_product_data(self, product_code: str) -> Optional[ProductData]:
        """
        Consulta a API da plataforma e retorna os dados enriquecidos do produto.

        Método opcional — retorna None por padrão.
        Plataformas que possuem API pública devem sobrescrever este método.

        Args:
            product_code: Código do produto extraído da URL.

        Returns:
            ProductData com os campos disponíveis, ou None se não implementado.
        """
        return None
