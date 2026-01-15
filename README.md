# 📱 Agendador WhatsApp

Sistema de agendamento de mensagens WhatsApp utilizando a API **uazapi.dev**.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)

## ✨ Funcionalidades

- ✅ Agendar mensagens para data/hora específica
- ✅ Interface web responsiva com Bootstrap 5
- ✅ Worker em background verificando a cada 30 segundos
- ✅ Validação de número de telefone (formato brasileiro)
- ✅ Status de envio: pendente, enviado, erro
- ✅ Logs detalhados para monitoramento

## 🛠️ Tecnologias

- **Backend:** Python 3.9+ / Flask
- **Banco de Dados:** SQLite
- **Scheduler:** APScheduler
- **Frontend:** HTML5 / Bootstrap 5 / JavaScript
- **API:** uazapi.dev (WhatsApp)

## 📁 Estrutura do Projeto

```
agendador/
├── .env                    # Variáveis de ambiente (API credentials)
├── .gitignore              # Arquivos ignorados pelo Git
├── requirements.txt        # Dependências Python
├── app.py                  # Aplicação Flask principal
├── database.py             # Módulo SQLite
├── scheduler.py            # Worker de background
├── uazapi_client.py        # Cliente da API uazapi.dev
├── templates/
│   └── index.html          # Frontend
└── static/
    └── style.css           # Estilos customizados
```

## 🚀 Instalação

### 1. Clone o repositório

```bash
git clone <seu-repositorio>
cd agendador
```

### 2. Crie o ambiente virtual

```bash
python -m venv venv
```

### 3. Ative o ambiente virtual

**Windows:**
```bash
.\venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Configure as credenciais

Edite o arquivo `.env` com suas credenciais da API uazapi.dev:

```env
API_KEY=sua_api_key_aqui
INSTANCE_ID=sua_instance_id_aqui
BASE_URL=https://api.uazapi.com
```

### 6. Execute a aplicação

```bash
python app.py
```

Acesse: **http://localhost:5000**

## 📡 API Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Interface web |
| GET | `/api/agendamentos` | Lista todos os agendamentos |
| POST | `/api/agendamentos` | Cria novo agendamento |
| DELETE | `/api/agendamentos/<id>` | Remove um agendamento |

### Exemplo de criação via cURL:

```bash
curl -X POST http://localhost:5000/api/agendamentos \
  -H "Content-Type: application/json" \
  -d '{
    "numero": "5511999998888",
    "mensagem": "Olá! Esta é uma mensagem agendada.",
    "data_envio": "2025-01-15 19:50:00"
  }'
```

## 📋 Formato dos Dados

### Número de Telefone
- Formato: `55` + DDD (2 dígitos) + número (8 ou 9 dígitos)
- Exemplo: `5511999998888`

### Data de Envio
- Formato: `YYYY-MM-DD HH:MM:SS`
- Exemplo: `2025-01-15 19:50:00`

### Status do Agendamento
| Status | Descrição |
|--------|-----------|
| `pendente` | Aguardando horário de envio |
| `enviado` | Mensagem enviada com sucesso |
| `erro` | Falha no envio |

## ⚙️ Como Funciona

1. O usuário agenda uma mensagem via interface web ou API
2. O worker verifica a cada **30 segundos** se há mensagens pendentes
3. Mensagens com `data_envio <= agora` são enviadas via API uazapi.dev
4. O status é atualizado para `enviado` ou `erro`

## 📝 Logs

A aplicação gera logs no console com informações sobre:
- Inicialização do banco de dados
- Criação de agendamentos
- Processamento pelo worker
- Envios bem-sucedidos e falhas

## 🔧 Desenvolvimento

Para executar em modo de desenvolvimento com recarregamento automático, altere em `app.py`:

```python
app.run(debug=True)  # Atenção: pode causar duplicação do scheduler
```

## 📄 Licença

MIT License

---

Desenvolvido com ❤️ usando Flask e uazapi.dev
