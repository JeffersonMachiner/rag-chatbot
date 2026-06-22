# 🤖 Chatbot RAG — Base de Conhecimento em PDF

Chatbot que responde perguntas **somente** com base em um PDF carregado pelo usuário.  
Implementa a arquitetura **RAG (Retrieval-Augmented Generation)** de forma simples e direta.

---

## 🗂️ Estrutura do Projeto

```
rag-chatbot/
├── app.py              # Servidor Flask + lógica RAG
├── requirements.txt    # Dependências
├── uploads/            # PDFs enviados (criado automaticamente)
└── templates/
    └── index.html      # Interface web
```

---

## ⚙️ Como rodar

### 1. Clone o repositório
```bash
git clone https://github.com/SEU_USUARIO/rag-chatbot.git
cd rag-chatbot
```

### 2. Crie um ambiente virtual e instale as dependências
```bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 3. Configure a chave da API da Anthropic
```bash
export ANTHROPIC_API_KEY="sua-chave-aqui"   # Linux/Mac
set ANTHROPIC_API_KEY=sua-chave-aqui        # Windows
```

### 4. Rode o servidor
```bash
python app.py
```

### 5. Acesse no navegador
```
http://localhost:5000
```

---

## 🧠 Como funciona o RAG

1. **Upload** — O usuário envia um PDF.  
2. **Indexação** — O texto é extraído e dividido em pedaços (chunks).  
3. **Recuperação** — Quando o usuário pergunta, os chunks mais relevantes são selecionados por busca por palavras-chave.  
4. **Geração** — O modelo recebe apenas esses chunks como contexto e responde sem inventar nada.

---

## 🛠️ Tecnologias

| Camada | Tecnologia |
|---|---|
| Servidor web | Flask |
| Extração de PDF | pdfplumber |
| Modelo de linguagem | Claude (Anthropic API) |
| Interface | HTML + CSS + JS puro |

---

## ✅ Requisitos atendidos

- [x] Perguntas em linguagem natural
- [x] Respostas baseadas **somente** no PDF
- [x] O chatbot diz "Não encontrei essa informação" quando não sabe
- [x] Interface web funcional
- [x] Código simples e comentado
