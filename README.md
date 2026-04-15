# Curl Request App - HTTP Request Chatbot

Uma aplicação web interativa que funciona como um chatbot para fazer requisições HTTP em tempo real através de WebSocket.

## Características

- 🌐 **Interface Web Moderna**: Chatbot com design responsivo
- ⚡ **Comunicação em Tempo Real**: WebSocket para respostas instantâneas
- 🔧 **Suporte Completo HTTP**: GET, POST, PUT, DELETE, PATCH, HEAD, OPTIONS
- 📝 **Headers Customizados**: Envie headers personalizados com suas requisições
- 📦 **Suporte JSON**: Envie e receba dados em formato JSON
- 🚀 **FastAPI**: Backend rápido e eficiente
- 📱 **Responsivo**: Funciona em desktop, tablet e mobile

## Requisitos

- Python 3.9+
- pip (gerenciador de pacotes Python)

## Instalação

### 1. Clonar o repositório

```bash
git clone <repository-url>
cd hacka
```

### 2. Criar ambiente virtual (opcional, mas recomendado)

```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

## Uso

### Iniciar o servidor

```bash
cd backend
python main.py
```

O servidor vai rodar em `http://localhost:8000`

### Abrir no navegador

Acesse `http://localhost:8000` no seu navegador de preferência.

## Exemplos de Requisições

### GET Simples
```
GET https://api.github.com/users/github
```

### POST com JSON
```
POST https://httpbin.org/post with {"name": "John", "age": 30}
```

### PUT com Headers
```
PUT https://httpbin.org/put header Authorization: Bearer token123 with {"status": "active"}
```

### DELETE com Headers
```
DELETE https://httpbin.org/delete header Authorization: Bearer mytoken
```

### GET com Headers Customizados
```
GET https://api.github.com/users header Accept: application/vnd.github.v3+json
```

## Formato de Comandos

### Sintaxe Básica
```
METHOD URL [header KEY: VALUE] [with {...}]
```

### Partes:
- **METHOD**: HTTP method (GET, POST, PUT, DELETE, PATCH, HEAD, OPTIONS)
- **URL**: URL completa da requisição (com http:// ou https://)
- **header**: Adicionar headers customizados (opcional)
  - Formato: `header CHAVE: VALOR`
  - Múltiplos headers: repita `header KEY: VALUE`
- **with**: Corpo da requisição em JSON (opcional)
  - Formato: `with {...}`

### Exemplos Detalhados

1. **GET simples**
   ```
   GET https://jsonplaceholder.typicode.com/posts/1
   ```

2. **POST com corpo JSON**
   ```
   POST https://jsonplaceholder.typicode.com/posts with {"title": "Test", "body": "Content"}
   ```

3. **PUT com header customizado**
   ```
   PUT https://httpbin.org/put header Authorization: Bearer token
   ```

4. **DELETE**
   ```
   DELETE https://jsonplaceholder.typicode.com/posts/1
   ```

5. **Múltiplos headers**
   ```
   POST https://api.example.com/data header Authorization: Bearer token header X-Custom: value with {"data": "test"}
   ```

## Estrutura do Projeto

```
hacka/
├── backend/
│   ├── main.py                 # Aplicação FastAPI principal
│   ├── requirements.txt         # Dependências Python
│   ├── handlers/
│   │   ├── __init__.py
│   │   └── curl_handler.py     # Processador de requisições HTTP
│   └── models/
│       ├── __init__.py
│       └── schemas.py          # Modelos Pydantic
├── frontend/
│   ├── index.html              # Interface HTML do chatbot
│   ├── style.css               # Estilos CSS
│   └── script.js               # Lógica JavaScript/WebSocket
├── requirements.txt            # Dependências do projeto
├── .gitignore                  # Arquivos a ignorar no git
└── README.md                   # Este arquivo
```

## Tecnologias Utilizadas

- **Backend**:
  - FastAPI 0.104.1 - Framework web rápido
  - Uvicorn 0.24.0 - Servidor ASGI
  - Requests 2.31.0 - Cliente HTTP
  - Pydantic 2.5.0 - Validação de dados

- **Frontend**:
  - HTML5
  - CSS3
  - JavaScript Vanilla (WebSocket)

## Recursos Principais

### Parser de Requisições
O `curl_handler.py` é responsável por:
- Analisar comandos em linguagem natural
- Extrair método HTTP, URL, headers e body
- Fazer requisições HTTP usando a biblioteca `requests`
- Formatar e retornar respostas

### Interface WebSocket
- Comunicação bidirecional em tempo real
- Servidor suporta múltiplas conexões simultâneas
- Envio e recebimento de mensagens JSON

### Tratamento de Erros
- Validação de URLs
- Tratamento de timeouts
- Erros de conexão
- Parsing de resposta (JSON ou texto)

## Desenvolvimento

### Executar em modo desenvolvimento
```bash
cd backend
python main.py
```

O servidor recarrega automaticamente quando há mudanças no código.

### Debug
Logs detalhados são exibidos no console durante a execução.

## Recursos Futuros

- [ ] Histórico de requisições persistente
- [ ] Salvar requisições favoritas
- [ ] Rate limiting
- [ ] Autenticação básica
- [ ] Importação de requisições (curl, Postman, etc)
- [ ] Validação de SSL customizável
- [ ] Proxy support
- [ ] Testes unitários

## Licença

Este projeto é de código aberto.

## Contribuições

Contribuições são bem-vindas! Sinta-se livre para abrir issues e pull requests.

## Suporte

Para dúvidas ou problemas, abra uma issue no repositório.
