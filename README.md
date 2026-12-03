# Programação Web

Repositório acadêmico da disciplina de Programação Web, organizado em três
etapas independentes. Cada etapa tem sua própria aplicação e pode ser executada
separadamente.

## Visão geral

| Etapa | Aplicação | Tecnologias | Endereço local |
| --- | --- | --- | --- |
| [M1](M1/) | Login, sessões e histórico de acessos | Node.js, Express e express-session | <http://localhost:3000/login> |
| [M2](M2/) | Cadastro e validação de obras de museu | Node.js, Express e JavaScript | <http://localhost:3000/register> |
| [M3](M3/) | Gestão de clientes e dívidas | Python, FastAPI e JavaScript | <http://127.0.0.1:8080/> |

M1 e M2 compartilham as dependências Node.js instaladas na raiz do repositório.
M3 tem dependências Python próprias. Não é necessário instalar MySQL, Java ou
Maven: a M3 persiste os dados em arquivos JSON locais.

## Requisitos

- Git para clonar o repositório.
- Node.js 22 ou superior recomendado para executar todas as aplicações e os
  testes JavaScript da M3. M1 e M2, isoladamente, requerem Node.js 18 ou
  superior.
- Python 3.10 ou superior, `pip` e o módulo `venv` para configurar e executar a
  M3.

Confira as versões instaladas:

```bash
node --version
npm --version
python3 --version
```

## Instalação

Clone o projeto e instale as dependências Node.js a partir da raiz:

```bash
git clone https://github.com/vitorcostadev/web-progamming.git
cd web-progamming
npm install
```

O comando `npm install` instala as dependências usadas por M1 e M2. A interface
web da M2 não tem dependências próprias.

### Configurar a M3

A M3 usa um ambiente virtual Python. Os comandos abaixo criam o ambiente dentro
de `M3/.venv`, instalam as dependências da API e verificam a instalação.

#### Linux e macOS

```bash
cd M3
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
cd ..
```

#### Windows (PowerShell)

```powershell
cd M3
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
cd ..
```

O ambiente `.venv` e os dados locais da M3 são ignorados pelo Git. Para
desativar o ambiente virtual, execute `deactivate`.

## Executar as aplicações

Cada aplicação deve ser iniciada em seu próprio terminal. Encerre o servidor
com `Ctrl+C`.

### M1 — Login e sessões

No terminal, a partir da raiz do repositório:

```bash
cd M1
node src/js/index.js
```

Acesse <http://localhost:3000/login>. Contas para teste:

| Usuário | Senha |
| --- | --- |
| `Joao` | `1234` |
| `Maria` | `5678` |

A aplicação demonstra login, sessão com opção de permanência por três dias,
logout e histórico de acessos. O histórico fica em memória e é perdido quando
o servidor é encerrado. As credenciais são fixas para fins acadêmicos; não use
esta aplicação como sistema de autenticação em produção.

### M2 — Cadastro de obras de museu

Execute o comando a partir da raiz do repositório:

```bash
npm run M2
```

Acesse <http://localhost:3000/register>. O formulário valida os campos e
permite cadastrar, consultar o detalhamento e excluir obras na tabela. Os
registros existem apenas na página e não são salvos em banco de dados. O
servidor também oferece `POST /register` para validar dados enviados como
JSON; esse endpoint igualmente não persiste registros.

M1 e M2 usam a porta `3000`; execute apenas uma delas por vez.
Os requisitos detalhados da M2 estão em [M2/REQUIREMENTS.md](M2/REQUIREMENTS.md).

### M3 — Gestão de clientes e dívidas

A M3 não precisa de banco de dados externo. Na primeira execução, cria
automaticamente `M3/data/data.json`; comprovantes enviados pela aplicação ficam
em `M3/data/receipts/`. Faça cópias de segurança desses dados e não publique
arquivos que possam conter informações pessoais.

#### Linux e macOS

Com as dependências instaladas, inicie o servidor a partir da raiz:

```bash
cd M3
./run.sh
```

O servidor inicia em <http://127.0.0.1:8080/>. O script aceita configurações
opcionais de endereço e porta:

```bash
HOST=127.0.0.1 PORT=8081 ./run.sh
```

#### Windows (PowerShell)

Inicie o comando dentro da pasta `M3`:

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.server:app --host 127.0.0.1 --port 8080
```

Endereços da M3:

- Aplicação: <http://127.0.0.1:8080/>
- Documentação interativa da API: <http://127.0.0.1:8080/docs>
- Documentação ReDoc: <http://127.0.0.1:8080/redoc>

A interface não precisa de instalação npm. Ela é servida pela própria API e
mantém um cache de leitura no navegador por até 24 horas. Consulte o
[README da M3](M3/README.md) e a [referência dos endpoints](M3/ENDPOINTS.md)
para detalhes de funcionalidades, validações e respostas da API.

## Testes

### M2

Na raiz do repositório, execute os testes da M2:

```bash
npm test
```

O script `npm test` executa `node M2/index.js`, usando o executor de testes
nativo do Node.js.

### M3

Os testes Python devem ser executados na pasta `M3`, com o ambiente virtual
ativado:

```bash
python -m pytest -v
```

No Windows, também é possível chamar o Python do ambiente diretamente:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Os testes JavaScript da M3 usam o executor nativo do Node.js 22 ou superior:

```bash
node --experimental-default-type=module --test tests/frontend_cache.test.js tests/frontend_validation.test.js
```

Execute esse comando dentro da pasta `M3`.

## Estrutura do repositório

```text
M1/
  src/html/       Página de login
  src/js/         Servidor Express, sessões e usuários de demonstração
M2/
  src/public/     Formulário, estilos e scripts do navegador
  src/shared/     Validação compartilhada entre servidor e navegador
  src/js/         Servidor Express
  REQUIREMENTS.md Requisitos da atividade
M3/
  src/api/        Rotas, validação e serialização da API FastAPI
  src/data.py     Persistência local em JSON
  web/            Interface JavaScript servida pela API
  tests/          Testes Python e JavaScript
  README.md       Configuração e documentação detalhadas da M3
  ENDPOINTS.md    Referência dos endpoints
package.json      Dependências e comandos Node.js compartilhados por M1/M2
```
