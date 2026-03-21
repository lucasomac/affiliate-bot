# 🤖 Affiliate Bot — Telegram

Bot para geração automática de links de afiliados a partir de links de produtos.  
Envie um link, receba o **link de afiliado** e o **código do produto** prontos para compartilhar.

---

## ✨ Funcionalidades

- 🔗 Gera link de afiliado com rastreamento automático
- 🏷️ Extrai o código do produto para busca direta na plataforma
- 📦 Arquitetura extensível — adicione novas plataformas sem alterar o código existente
- 🛡️ Tratamento de erros com mensagens amigáveis ao usuário
- 📋 Logs estruturados prontos para monitoramento em cloud

**Plataformas suportadas:**
| Plataforma | Status |
|---|---|
| Mercado Livre | ✅ Disponível |
| Shopee | 🔜 Em breve |
| Amazon | 🔜 Em breve |

---

## 🗂️ Estrutura do Projeto

```
affiliate-bot/
├── bot/
│   ├── main.py                        # Entry point — registra handlers e inicia polling
│   ├── handlers/
│   │   └── link_handler.py            # Handlers: /start, /help, mensagens com link
│   └── middlewares/
│       └── platform_router.py         # Roteador — detecta a plataforma pela URL
├── platforms/
│   ├── base_platform.py               # Classe abstrata + AffiliateResult
│   └── mercadolivre/
│       ├── processor.py               # Implementação MercadoLivrePlatform
│       └── url_parser.py              # Parser de URLs e extração de código MLB
├── config/
│   └── settings.py                    # Configurações via variáveis de ambiente
├── utils/
│   └── logger.py                      # Logger centralizado
├── tests/
│   ├── conftest.py                    # Setup global de testes (env + stubs)
│   ├── telegram_stub.py               # Stub do python-telegram-bot para CI offline
│   └── test_mercadolivre.py           # 33 testes unitários
├── .env.example                       # Template de variáveis de ambiente
├── Dockerfile                         # Imagem para deploy em cloud
├── pytest.ini                         # Configuração do pytest
├── requirements.txt                   # Dependências do projeto
└── run.py                             # Ponto de entrada para execução
```

---

## 🚀 Rodando Localmente

### Pré-requisitos

- Python 3.11+
- Token de bot criado via [@BotFather](https://t.me/BotFather) no Telegram
- ID de afiliado do [Programa de Afiliados do Mercado Livre](https://www.mercadolivre.com.br/afiliados)

### 1. Clone e configure o ambiente

```bash
git clone https://github.com/seu-usuario/affiliate-bot.git
cd affiliate-bot

python -m venv .venv
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Edite o arquivo `.env`:

```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
ML_AFFILIATE_ID=seu_id_de_afiliado_aqui
LOG_LEVEL=INFO
```

### 4. Execute o bot

```bash
python run.py
```

---

## 🧪 Rodando os Testes

```bash
# Com pytest (recomendado)
pytest tests/ -v

# Sem pytest (apenas stdlib)
python -m unittest discover -s tests -v
```

Resultado esperado:
```
Ran 33 tests in 0.005s — OK
```

---

## ☁️ Deploy em Cloud

O bot usa **polling** — não precisa de porta exposta nem configuração de webhook.  
Basta um container rodando continuamente.

### Railway

1. Crie um novo projeto em [railway.app](https://railway.app)
2. Conecte o repositório GitHub
3. Adicione as variáveis de ambiente no painel:
   - `TELEGRAM_BOT_TOKEN`
   - `ML_AFFILIATE_ID`
   - `LOG_LEVEL=INFO`
4. O deploy ocorre automaticamente a cada push na branch `main`

### Render

1. Crie um **Background Worker** em [render.com](https://render.com)
2. Conecte o repositório e configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python run.py`
3. Adicione as variáveis de ambiente nas configurações do serviço

### Docker (qualquer VPS)

```bash
docker build -t affiliate-bot .

docker run -d \
  --name affiliate-bot \
  --restart unless-stopped \
  -e TELEGRAM_BOT_TOKEN=seu_token \
  -e ML_AFFILIATE_ID=seu_id \
  -e LOG_LEVEL=INFO \
  affiliate-bot
```

---

## 🔌 Adicionando uma Nova Plataforma

O projeto foi projetado para ser extensível. Para adicionar Shopee, Amazon ou qualquer outra plataforma:

### 1. Crie o módulo da plataforma

```
platforms/
└── shopee/
    ├── __init__.py
    ├── processor.py     ← implemente ShopeeP latform
    └── url_parser.py    ← lógica de parsing da URL
```

### 2. Implemente `BasePlatform`

```python
# platforms/shopee/processor.py
from platforms.base_platform import BasePlatform

class ShopeePlatform(BasePlatform):

    @property
    def name(self) -> str:
        return "Shopee"

    def can_handle(self, url: str) -> bool:
        return "shopee.com.br" in url

    def extract_product_code(self, url: str) -> str:
        # sua lógica de extração aqui
        ...

    def generate_affiliate_link(self, url: str) -> str:
        # sua lógica de geração de link aqui
        ...
```

### 3. Registre no roteador

```python
# bot/main.py — dentro de build_application()
from platforms.shopee import ShopeePlatform

router = PlatformRouter(extra_platforms=[ShopeePlatform()])
```

Nenhum outro arquivo precisa ser alterado. ✅

---

## 🔑 Variáveis de Ambiente

| Variável | Obrigatória | Descrição |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | ✅ | Token gerado pelo @BotFather |
| `ML_AFFILIATE_ID` | ✅ | ID de afiliado do Mercado Livre |
| `LOG_LEVEL` | ❌ | Nível de log: `DEBUG`, `INFO`, `WARNING`, `ERROR` (padrão: `INFO`) |

---

## 📋 Comandos do Bot

| Comando | Descrição |
|---|---|
| `/start` | Apresentação e plataformas suportadas |
| `/help` | Instruções detalhadas de uso |
| `<link>` | Processa o link e retorna código + link de afiliado |

---

## 🧱 Decisões de Arquitetura

- **`BasePlatform` abstrata** — garante que toda plataforma implemente a mesma interface, tornando o roteador e os handlers agnósticos de plataforma
- **`AffiliateResult` dataclass** — resultado padronizado que desacopla a lógica de negócio da formatação das mensagens do Telegram
- **`PlatformRouter`** — ponto único de entrada para processar qualquer URL; novas plataformas são injetadas sem modificar código existente (Open/Closed Principle)
- **Polling em vez de Webhook** — mais simples para deploy inicial; não exige domínio, certificado TLS ou porta exposta
- **Variáveis obrigatórias validadas na inicialização** — o bot falha rapidamente com mensagem clara se uma configuração estiver faltando, evitando erros silenciosos em produção

---

## 📄 Licença

MIT
