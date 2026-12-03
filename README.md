# Programação Web

Projeto acadêmico da disciplina de Programação Web, composto por três etapas independentes: M1, M2 e M3.

## Tecnologias

- Node.js e Express
- Java 21 e Spring Boot
- Maven
- MySQL

## Dependências

### M1

- Node.js 18 ou superior
- npm
- Express
- express-session

Instale as dependências do projeto na raiz do repositório:

```bash
npm ci
```

Confira as versões instaladas:

```bash
node --version
npm --version
```

### M2

- Node.js 18 ou superior
- npm
- Express

Instale as dependências do projeto na raiz do repositório:

```bash
npm ci
```

Use `npm install` se quiser instalar ou atualizar as dependências com base em `package.json`.

### M3

- Java 21
- Maven
- Spring Boot
- Spring Data JPA
- Spring Validation
- MySQL
- H2 Database (testes)

## Estrutura do Projeto

```text
M1/src/html/       Página de login da M1
M1/src/js/         Servidor e lógica da M1
M2/src/public/     HTML, CSS e JavaScript da M2
M2/src/shared/     Validação compartilhada pela M2
M2/src/js/         Servidor Express da M2
M3/src/            Servidor Spring Boot da M3
M3/web/            Cliente Web da M3
M3/pom.xml         Dependências do Maven da M3
```

## M1 — Login e sessões

Inicie a M1 a partir da pasta `M1`:

```bash
cd M1
node src/js/index.js
```

Abra <http://localhost:3000/login>. Contas de exemplo, definidas em `M1/src/js/constants.js`:

| Usuário | Senha |
| --- | --- |
| `Joao` | `1234` |
| `Maria` | `5678` |

A aplicação inclui uma área protegida, opção de manter a sessão por três dias, logout e histórico de acessos em memória. O histórico é apagado quando o processo do servidor termina.

## M2 — Cadastro de obras do museu

Na raiz do repositório, inicie o servidor da M2:

```bash
npm run M2
```

Abra <http://localhost:3000/register>. A página permite cadastrar obras, validar os campos, consultar o detalhamento ao selecionar uma linha e excluir uma obra após confirmação. Os dados inseridos pelo formulário ficam na página e são perdidos ao recarregá-la.

O servidor também oferece `POST /register`, que recebe os dados como JSON, valida a obra e devolve o resultado. Esse endpoint não persiste dados. Não há banco de dados. Os requisitos completos estão em [M2/REQUIREMENTS.md](M2/REQUIREMENTS.md).

M1 e M2 usam a porta `3000`; encerre um servidor antes de iniciar o outro.

## M3 — Sistema de gestão de dívidas

A M3 é composta por um servidor Spring Boot e um cliente Web independente.

### 1. Banco de dados

Crie um banco MySQL chamado `web_m3` ou ajuste a configuração em `M3/src/main/resources/application.properties`:

```properties
spring.datasource.url=jdbc:mysql://localhost:3306/web_m3?createDatabaseIfNotExist=true&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC
spring.datasource.username=root
spring.datasource.password=sua_senha
```

### 2. Servidor Web

Na pasta `M3`, inicie o servidor na porta `8080`:

```bash
cd M3
mvn spring-boot:run
```

### 3. Cliente Web

Abra o arquivo `M3/web/index.html` em qualquer navegador para acessar a interface web.

## Testes

### M2

Na pasta `M2`, execute:

```bash
node index.js
```

Os testes verificam os requisitos da M2 no formulário, na validação, no cadastro e no tema CSS.

### M3

Na pasta `M3`, execute:

```bash
mvn test
```
