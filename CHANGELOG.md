# CHANGELOG

Todas as mudanças relevantes do projeto serão documentadas aqui.
Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/).

---

## [1.0.0] - 2026-03-21 🎉

### Added
- `README.md` completo (Etapa 9):
  - Descrição do projeto e tabela de plataformas suportadas
  - Estrutura completa do projeto comentada
  - Guia de instalação e execução local passo a passo
  - Instruções de deploy para Railway, Render e Docker/VPS
  - Guia de extensão — como adicionar uma nova plataforma
  - Tabela de variáveis de ambiente
  - Referência de comandos do bot
  - Seção de decisões de arquitetura documentadas

### Changed
- Projeto marcado como `1.0.0` — todas as 9 etapas concluídas ✅

---

## [0.8.0] - 2026-03-21

### Added
- `tests/test_mercadolivre.py` — 33 testes unitários (Etapa 8), todos passando ✅
  - `TestIsMercadolivreUrl` (9 testes) — URLs válidas/inválidas, subdomínios, edge cases
  - `TestExtractProductCode` (7 testes) — formatos com/sem hífen, maiúsculas, erros
  - `TestMercadoLivrePlatform` (10 testes) — nome, can_handle, geração de link, process
  - `TestPlatformRouter` (7 testes) — resolve, process, extra_platforms, erros
- `tests/conftest.py` — setup global de testes:
  - Injeta variáveis de ambiente antes de qualquer import do projeto
  - Registra stubs do módulo `telegram` para execução sem dependências externas
- `tests/telegram_stub.py` — stub completo do `python-telegram-bot` para CI offline
- `pytest.ini` — configuração do pytest com `testpaths`, `addopts` e `asyncio_mode`

---

## [0.7.0] - 2026-03-21

### Added
- `bot/main.py` — entry point principal do bot (Etapa 7):
  - `build_application()` — constrói e registra todos os handlers separadamente do `run`
  - `main()` — inicializa o bot com `run_polling` com shutdown gracioso via SIGINT/SIGTERM
  - Configurações de polling: `poll_interval=1.0s`, `timeout=10s`, `drop_pending_updates=True`
- `run.py` — ponto de entrada único na raiz do projeto para execução local e em cloud
- `Dockerfile` — imagem baseada em `python:3.11-slim` com build em dois estágios
  - Variáveis de ambiente injetadas pelo painel da plataforma cloud (não hardcoded)
- `.dockerignore` — exclui `.env`, caches e arquivos desnecessários da imagem Docker
- `bot/__init__.py` — exporta `main` e `build_application`

---

## [0.6.0] - 2026-03-21

### Added
- `bot/handlers/link_handler.py` — handlers do Telegram (Etapa 6):
  - `start_handler` — responde ao `/start` com apresentação e plataformas suportadas
  - `help_handler` — responde ao `/help` com instruções detalhadas de uso
  - `link_handler` — processa mensagens com URLs:
    - Extrai a primeira URL via regex
    - Delega ao `PlatformRouter` para identificar a plataforma
    - Retorna código do produto e link de afiliado formatados em Markdown
    - Trata `ValueError` com mensagem de erro clara ao usuário
    - Trata exceções inesperadas sem expor detalhes internos
  - Funções `_build_*` isoladas para construção das mensagens (fácil manutenção)
  - Log detalhado em cada etapa com `user_id` para rastreabilidade
- `bot/handlers/__init__.py` — exporta os três handlers

---

## [0.5.0] - 2026-03-21

### Added
- `bot/middlewares/platform_router.py` — roteador central de plataformas (Etapa 5):
  - `PlatformRouter` descobre automaticamente qual plataforma processa a URL
  - `resolve(url)` — retorna a plataforma compatível ou `None`
  - `process(url)` — resolve + processa em uma única chamada, lança `ValueError` descritivo se não suportada
  - `supported_platforms` — propriedade que lista os nomes das plataformas registradas
  - Suporte a `extra_platforms` no construtor para injeção de novas plataformas sem alterar o código existente
- `bot/middlewares/__init__.py` — exporta `PlatformRouter`

---

## [0.4.0] - 2026-03-21

### Added
- `platforms/mercadolivre/url_parser.py` — parser de URLs do Mercado Livre (Etapa 4):
  - `is_mercadolivre_url(url)` — valida domínios ML (BR, internacional e mlm)
  - `extract_product_code(url)` — extrai código MLB via regex, suporta formatos com e sem hífen
  - Erro descritivo `ValueError` quando o código não é encontrado
- `platforms/mercadolivre/processor.py` — implementação concreta de `BasePlatform`:
  - `MercadoLivrePlatform` implementa `can_handle`, `extract_product_code`, `generate_affiliate_link`
  - `generate_affiliate_link` preserva query params existentes, adicionando `matt_tool=<affiliate_id>`
  - `process()` sobrescrito apenas para logging detalhado, orquestração mantida no `BasePlatform`
- `platforms/mercadolivre/__init__.py` — exporta `MercadoLivrePlatform`
- `platforms/__init__.py` — exporta `BasePlatform`, `AffiliateResult` e `MercadoLivrePlatform`

---

## [0.3.0] - 2026-03-21

### Added
- `platforms/base_platform.py` — classe abstrata `BasePlatform` (Etapa 3):
  - `AffiliateResult` dataclass com resultado padronizado para todas as plataformas
  - Propriedade abstrata `name` — nome legível da plataforma
  - Método abstrato `can_handle(url)` — detecta se a plataforma processa a URL
  - Método abstrato `extract_product_code(url)` — extrai o código do produto
  - Método abstrato `generate_affiliate_link(url)` — gera o link de afiliado
  - Método concreto `process(url)` — orquestra extração + geração em um único retorno
- `config/settings.py` — centralização de configurações via variáveis de ambiente:
  - Função `_require()` para validação de variáveis obrigatórias com erro descritivo
  - Singleton `settings` acessível em todo o projeto
- `utils/logger.py` — logger centralizado:
  - Formato padronizado com timestamp, nível e nome do módulo
  - Nível configurável via `LOG_LEVEL` no `.env`
  - Função `get_logger(name)` para uso em qualquer módulo

---

## [0.2.0] - 2026-03-21

### Added
- `requirements.txt` com dependências versionadas (Etapa 2):
  - `python-telegram-bot==21.11.1` — biblioteca principal do bot (async)
  - `httpx==0.28.1` — cliente HTTP assíncrono para chamadas à API de afiliados
  - `python-dotenv==1.1.0` — carregamento seguro de variáveis de ambiente
  - `pytest==8.3.5` + `pytest-asyncio==0.25.3` — framework de testes
  - `typing-extensions==4.13.1` — compatibilidade de tipagem
- `.env.example` com todas as variáveis documentadas:
  - `TELEGRAM_BOT_TOKEN` — token do bot gerado pelo @BotFather
  - `ML_AFFILIATE_ID` — ID de afiliado do Mercado Livre
  - `LOG_LEVEL` — nível de log configurável

---

## [0.1.0] - 2026-03-21

### Added
- Estrutura inicial do projeto criada (Etapa 1)
- Diretórios principais: `bot/`, `platforms/`, `config/`, `utils/`, `tests/`
- Subdiretórios: `bot/handlers/`, `bot/middlewares/`, `platforms/mercadolivre/`
- Arquivos `__init__.py` em todos os módulos Python
- Arquivos placeholder para implementação futura:
  - `bot/main.py`
  - `bot/handlers/link_handler.py`
  - `bot/middlewares/platform_router.py`
  - `platforms/base_platform.py`
  - `platforms/mercadolivre/processor.py`
  - `platforms/mercadolivre/url_parser.py`
  - `config/settings.py`
  - `utils/logger.py`
  - `tests/test_mercadolivre.py`
  - `.env.example`
  - `requirements.txt`
  - `README.md`
