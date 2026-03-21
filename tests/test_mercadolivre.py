"""
Testes unitários para o módulo Mercado Livre.

Execução:
    python -m unittest discover -s tests -v    # sem pytest
    pytest tests/ -v                            # com pytest instalado

Cobertura:
- url_parser: is_mercadolivre_url, extract_product_code
- processor:  can_handle, extract_product_code, generate_affiliate_link, process
- router:     resolve, process, supported_platforms, extra_platforms
"""

import unittest
from unittest.mock import patch, MagicMock

# Carrega conftest (env vars + stubs) antes de qualquer import do projeto
import tests.conftest  # noqa: F401
from bot.middlewares.platform_router import PlatformRouter
from platforms.base_platform import AffiliateResult
from platforms.mercadolivre.processor import MercadoLivrePlatform
# ── Imports do projeto (após stubs) ───────────────────────────────────────────
from platforms.mercadolivre.url_parser import is_mercadolivre_url, extract_product_code

_AFFILIATE_ID = "TEST_AFFILIATE_123"
_PATCH_TARGET = "platforms.mercadolivre.processor.settings"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_platform() -> MercadoLivrePlatform:
    return MercadoLivrePlatform()


def _make_router() -> PlatformRouter:
    return PlatformRouter()


# ── TestIsMercadolivreUrl ──────────────────────────────────────────────────────

class TestIsMercadolivreUrl(unittest.TestCase):

    def test_url_br_valida(self):
        self.assertTrue(is_mercadolivre_url(
            "https://www.mercadolivre.com.br/produto/p/MLB123456789"
        ))

    def test_url_internacional_valida(self):
        self.assertTrue(is_mercadolivre_url(
            "https://www.mercadolibre.com/produto/MLB123456789"
        ))

    def test_url_mlm_valida(self):
        self.assertTrue(is_mercadolivre_url(
            "https://mlm.mercadolivre.com.br/aff/produto?matt_tool=123"
        ))

    def test_url_subdominio_valida(self):
        self.assertTrue(is_mercadolivre_url(
            "https://produto.mercadolivre.com.br/MLB-123456789-descricao"
        ))

    def test_url_shopee_invalida(self):
        self.assertFalse(is_mercadolivre_url("https://shopee.com.br/produto-123"))

    def test_url_amazon_invalida(self):
        self.assertFalse(is_mercadolivre_url("https://www.amazon.com.br/dp/B08N5WRWNW"))

    def test_url_vazia(self):
        self.assertFalse(is_mercadolivre_url(""))

    def test_url_malformada(self):
        self.assertFalse(is_mercadolivre_url("nao_e_uma_url"))

    def test_url_sem_schema(self):
        self.assertFalse(is_mercadolivre_url("www.mercadolivre.com.br/produto"))


# ── TestExtractProductCode ────────────────────────────────────────────────────

class TestExtractProductCode(unittest.TestCase):

    def test_codigo_com_hifen(self):
        url = "https://www.mercadolivre.com.br/produto/MLB-123456789"
        self.assertEqual(extract_product_code(url), "MLB-123456789")

    def test_codigo_sem_hifen(self):
        url = "https://www.mercadolivre.com.br/produto/p/MLB123456789"
        self.assertEqual(extract_product_code(url), "MLB123456789")

    def test_codigo_no_path_com_descricao(self):
        url = "https://produto.mercadolivre.com.br/MLB-987654321-nome-do-produto"
        self.assertEqual(extract_product_code(url), "MLB-987654321")

    def test_codigo_retornado_em_maiusculo(self):
        url = "https://www.mercadolivre.com.br/produto/mlb123456789"
        self.assertEqual(extract_product_code(url), "MLB123456789")

    def test_ausencia_de_codigo_levanta_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            extract_product_code("https://www.mercadolivre.com.br/sem-codigo")
        self.assertIn("Não foi possível extrair", str(ctx.exception))

    def test_url_raiz_levanta_value_error(self):
        with self.assertRaises(ValueError):
            extract_product_code("https://www.mercadolivre.com.br/")

    def test_string_vazia_levanta_value_error(self):
        with self.assertRaises(ValueError):
            extract_product_code("")


# ── TestMercadoLivrePlatform ──────────────────────────────────────────────────

class TestMercadoLivrePlatform(unittest.TestCase):

    def setUp(self):
        self.platform = _make_platform()

    def test_nome_da_plataforma(self):
        self.assertEqual(self.platform.name, "Mercado Livre")

    def test_can_handle_url_valida(self):
        self.assertTrue(self.platform.can_handle(
            "https://www.mercadolivre.com.br/produto/MLB123456789"
        ))

    def test_can_handle_url_invalida(self):
        self.assertFalse(self.platform.can_handle(
            "https://www.amazon.com.br/dp/B08N5WRWNW"
        ))

    def test_extract_product_code_delega_ao_parser(self):
        url = "https://www.mercadolivre.com.br/produto/MLB-111222333"
        self.assertEqual(self.platform.extract_product_code(url), "MLB-111222333")

    def test_generate_affiliate_link_adiciona_matt_tool(self):
        url = "https://www.mercadolivre.com.br/produto/p/MLB123456789"
        with patch(_PATCH_TARGET) as mock_s:
            mock_s.ML_AFFILIATE_ID = "MY_ID_456"
            result = self.platform.generate_affiliate_link(url)
        self.assertIn("matt_tool=MY_ID_456", result)

    def test_generate_affiliate_link_preserva_outros_params(self):
        url = "https://www.mercadolivre.com.br/produto?cor=azul&tamanho=M"
        with patch(_PATCH_TARGET) as mock_s:
            mock_s.ML_AFFILIATE_ID = "MY_ID"
            result = self.platform.generate_affiliate_link(url)
        self.assertIn("cor=azul", result)
        self.assertIn("tamanho=M", result)
        self.assertIn("matt_tool=MY_ID", result)

    def test_generate_affiliate_link_sobrescreve_matt_tool_existente(self):
        url = "https://www.mercadolivre.com.br/produto?matt_tool=ID_ANTIGO"
        with patch(_PATCH_TARGET) as mock_s:
            mock_s.ML_AFFILIATE_ID = "ID_NOVO"
            result = self.platform.generate_affiliate_link(url)
        self.assertIn("matt_tool=ID_NOVO", result)
        self.assertNotIn("ID_ANTIGO", result)

    def test_generate_affiliate_link_remove_fragmento(self):
        url = "https://www.mercadolivre.com.br/produto/MLB123456789#descricao"
        with patch(_PATCH_TARGET) as mock_s:
            mock_s.ML_AFFILIATE_ID = "MY_ID"
            result = self.platform.generate_affiliate_link(url)
        self.assertNotIn("#", result)

    def test_process_retorna_affiliate_result_completo(self):
        url = "https://www.mercadolivre.com.br/produto/MLB-123456789"
        with patch(_PATCH_TARGET) as mock_s:
            mock_s.ML_AFFILIATE_ID = "TEST_ID"
            result = self.platform.process(url)

        self.assertIsInstance(result, AffiliateResult)
        self.assertEqual(result.platform_name, "Mercado Livre")
        self.assertEqual(result.product_code, "MLB-123456789")
        self.assertEqual(result.original_link, url)
        self.assertIn("matt_tool=TEST_ID", result.affiliate_link)

    def test_process_url_sem_codigo_levanta_value_error(self):
        with self.assertRaises(ValueError):
            self.platform.process("https://www.mercadolivre.com.br/sem-codigo")


# ── TestPlatformRouter ────────────────────────────────────────────────────────

class TestPlatformRouter(unittest.TestCase):

    def setUp(self):
        self.router = _make_router()

    def test_supported_platforms_contem_mercado_livre(self):
        self.assertIn("Mercado Livre", self.router.supported_platforms)

    def test_resolve_url_ml_retorna_plataforma_correta(self):
        url = "https://www.mercadolivre.com.br/produto/MLB123456789"
        platform = self.router.resolve(url)
        self.assertIsNotNone(platform)
        self.assertEqual(platform.name, "Mercado Livre")

    def test_resolve_url_desconhecida_retorna_none(self):
        url = "https://www.shopee.com.br/produto-123"
        self.assertIsNone(self.router.resolve(url))

    def test_process_url_ml_retorna_resultado(self):
        url = "https://www.mercadolivre.com.br/produto/MLB-999888777"
        with patch(_PATCH_TARGET) as mock_s:
            mock_s.ML_AFFILIATE_ID = "ROUTER_TEST"
            result = self.router.process(url)

        self.assertIsInstance(result, AffiliateResult)
        self.assertEqual(result.product_code, "MLB-999888777")

    def test_process_url_desconhecida_levanta_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            self.router.process("https://www.shopee.com.br/produto-123")
        self.assertIn("não reconhecida", str(ctx.exception))

    def test_extra_platforms_sao_registradas(self):
        mock_platform = MagicMock()
        mock_platform.name = "MockShop"
        mock_platform.can_handle.return_value = True

        router = PlatformRouter(extra_platforms=[mock_platform])
        self.assertIn("MockShop", router.supported_platforms)

    def test_extra_platform_recebe_url_quando_registrada(self):
        mock_platform = MagicMock()
        mock_platform.name = "MockShop"
        mock_platform.can_handle.return_value = True
        mock_platform.process.return_value = AffiliateResult(
            platform_name="MockShop",
            product_code="MOCK-001",
            affiliate_link="https://mockshop.com/aff/001",
            original_link="https://mockshop.com/001",
        )

        router = PlatformRouter(extra_platforms=[mock_platform])
        result = router.process("https://mockshop.com/001")

        self.assertEqual(result.platform_name, "MockShop")
        mock_platform.process.assert_called_once_with("https://mockshop.com/001")


# ── Runner ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    unittest.main(verbosity=2)

