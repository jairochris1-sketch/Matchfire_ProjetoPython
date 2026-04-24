# Matchfire

Matchfire é uma plataforma de relacionamentos (estilo Tinder) com foco no público da região Nordeste do Brasil. O projeto é construído com tecnologias modernas e rápidas, entregando uma experiência de usuário premium e altamente responsiva.

## 🚀 Tecnologias Utilizadas

- **Backend:** Python + FastAPI
- **Banco de Dados:** SQLite + SQLAlchemy (ORM)
- **Frontend / Templates:** Jinja2 (SSR) + HTML5
- **Estilização:** Tailwind CSS (via CDN para prototipagem rápida)
- **Integração Externa:** API do IBGE (para buscar dinamicamente Estados e Cidades)

## 📁 Estrutura do Projeto

```
Matchfire_ProjetoPython/
├── app/
│   ├── main.py              # Ponto de entrada do FastAPI
│   ├── config.py            # Configurações gerais (Settings)
│   ├── database.py          # Conexão com SQLite via SQLAlchemy
│   ├── models/              # Modelos de banco de dados
│   ├── routes/              # Rotas da aplicação (separadas)
│   ├── services/            # Lógicas de serviço (ex: integração IBGE)
│   ├── static/              # Arquivos estáticos (CSS, JS, Imagens)
│   └── templates/           # Templates HTML Jinja2
├── requirements.txt         # Dependências do projeto
└── README.md                # Este arquivo
```

## ⚙️ Como Executar o Projeto

1. Crie um ambiente virtual e ative-o:
   ```bash
   python -m venv venv
   # No Windows:
   venv\Scripts\activate
   # No Linux/Mac:
   source venv/bin/activate
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Execute a aplicação usando Uvicorn:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Acesse no navegador:
   - Aplicação: http://127.0.0.1:8000
   - Documentação da API (Swagger): http://127.0.0.1:8000/docs
