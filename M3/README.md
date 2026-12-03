# M3 — Sistema de Gestão de Dívidas

Aplicação web para cadastrar clientes e suas dívidas. A API é feita com
FastAPI, o frontend usa JavaScript nativo e os dados são persistidos em arquivos
JSON locais.

## Funcionalidades

- Cadastro e consulta de clientes, endereços e dívidas por uma API REST.
- Atualização e exclusão de dívidas.
- Upload e consulta de comprovantes PDF de até 5 MB.
- Interface web servida pela própria API.
- Cache de leitura em `localStorage` por até 24 horas, com opção para limpá-lo.

## Requisitos

- Python 3.10 ou superior.
- `pip` e o módulo `venv` do Python.
- Node.js 22 ou superior, somente para executar os testes JavaScript.

O Node.js não é necessário para iniciar a aplicação. O frontend não possui
dependências npm.

## Configuração do ambiente

Execute os comandos a partir desta pasta do projeto.

### Linux e macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

O ambiente `.venv` é local e não deve ser enviado ao Git. Se a ativação do
ambiente não estiver disponível, use diretamente o executável dentro de
`.venv`. Por exemplo, no Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
```

## Executar a aplicação

No Linux ou macOS, com o ambiente configurado:

```bash
./run.sh
```

O script inicia o Uvicorn em `http://127.0.0.1:8080`. Para alterar o endereço
ou a porta:

```bash
HOST=127.0.0.1 PORT=8081 ./run.sh
```

No Windows, inicie o servidor a partir da pasta do projeto:

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.server:app --host 127.0.0.1 --port 8080
```

Endereços locais:

- Interface web: <http://127.0.0.1:8080/>
- Documentação interativa da API: <http://127.0.0.1:8080/docs>
- Documentação ReDoc: <http://127.0.0.1:8080/redoc>

Encerre o servidor com `Ctrl+C`.

## Executar os testes

Com `.venv` ativado, rode os testes da API e da persistência:

```bash
python -m pytest -v
```

Os testes JavaScript usam o executor nativo do Node.js:

```bash
node --experimental-default-type=module --test tests/frontend_cache.test.js tests/frontend_validation.test.js
```

## Validações e dados locais

- O CPF deve conter exatamente 11 caracteres numéricos ASCII. A aplicação não
  verifica se o CPF existe nem calcula os dígitos verificadores.
- Os campos obrigatórios e os formatos de e-mail e CEP são validados no cliente
  e na API.
- Os comprovantes devem ser enviados em formato PDF e não podem ultrapassar 5 MB.
- Os dados da API são salvos em `data/data.json`; comprovantes ficam em
  `data/receipts/`. O diretório `data/` é ignorado pelo Git e pode conter dados
  pessoais: faça backups seguros e não o publique.
- Se a API ficar indisponível, a interface pode exibir os dados previamente
  armazenados no navegador. O cache expira após 24 horas e pode ser removido
  pelo botão **Limpar cache local**. Criar ou alterar registros exige conexão
  com o servidor.

## Estrutura principal

```text
src/
  api/
    routers/       # Rotas de clientes e dívidas
    schemas.py     # Validação e modelos de entrada/saída
    serializers.py # Conversão entre JSON persistido e respostas da API
  data.py          # Persistência em JSON
  server.py        # Criação e configuração da aplicação FastAPI
web/
  services/        # Comunicação HTTP com a API
  storage/         # Cache local
  ui/              # Renderização e validação dos formulários
  app.js           # Inicialização e coordenação da interface
tests/             # Testes Python e JavaScript
ENDPOINTS.md       # Referência dos endpoints
requirements.txt   # Dependências Python
run.sh             # Inicialização do servidor em Linux/macOS
```

Para detalhes sobre os endpoints, formatos de requisição e respostas, consulte
[ENDPOINTS.md](ENDPOINTS.md).
