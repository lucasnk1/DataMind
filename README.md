# DataMind - Automated Data Analyst

DataMind é uma aplicação interativa para análise automatizada de dados que combina processamento de dados, visualizações e chat com IA.

## 🚀 Funcionalidades

- Upload de até 5 bases de dados (CSV, XLSX, Parquet)
- Limpeza e processamento automático
- Dashboard interativo com Plotly
- Chat com IA para análise de dados
- Suporte a voz (Text-to-Speech e Speech-to-Text)
- Processamento em tempo real com WebSocket

## 🛠️ Tecnologias

### Backend
- FastAPI
- pandas + duckdb
- ydata-profiling
- OpenAI GPT
- WebSocket

### Frontend
- React + Vite
- TailwindCSS
- Plotly.js
- Web Speech API

## ⚙️ Configuração

1. Clone o repositório
2. Configure as variáveis de ambiente:

```bash
# backend/.env
OPENAI_API_KEY=sua_chave_api
```

3. Instale as dependências:

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # ou `venv\Scripts\activate` no Windows
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

## 🚀 Rodando o projeto

1. Inicie o backend:

```bash
cd backend
uvicorn main:app --reload
```

2. Inicie o frontend:

```bash
cd frontend
npm run dev
```

3. Acesse http://localhost:5173

## 📦 Estrutura do Projeto

```
datamind/
├── backend/
│   ├── main.py           # FastAPI app
│   ├── pipeline.py       # Processamento de dados
│   ├── ai_agent.py       # Integração com GPT
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   └── components/
    │       ├── Chat.jsx
    │       ├── Dashboard.jsx
    │       ├── FileUpload.jsx
    │       └── ProgressBar.jsx
    ├── package.json
    └── tailwind.config.js
```

## 📈 Exemplo de Uso

1. Faça upload de suas bases de dados
2. Aguarde o processamento automático
3. Explore o dashboard gerado
4. Use o chat para fazer perguntas como:
   - "Quais produtos venderam mais este mês?"
   - "Qual a tendência de vendas por região?"
   - "Mostre um gráfico de distribuição por categoria"

## 🤖 Chat com IA

O chat utiliza GPT-4 para:
- Analisar dados automaticamente
- Gerar visualizações relevantes
- Responder perguntas complexas
- Identificar tendências e padrões