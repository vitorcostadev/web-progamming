# Sistema de Gestão de Dívidas

Aplicação web desenvolvida para a disciplina de Programação Web, composta por um servidor web em Spring Boot e um cliente web independente na pasta que o consome.

## Tecnologias

- Java 21
- Spring Boot
- Spring Data JPA
- MySQL

## Estrutura do Projeto

```text
├── src/          # Servidor HTTP (Spring Boot)
├── web/          # Cliente Web (index.html, style.css, app.js)
├── uploads/      # Armazenamento local dos comprovantes em PDF
└── pom.xml       # Dependências do Maven
```

## Como Executar

### 1. Servidor Web

Configure o usuário e a senha do MySQL em `src/main/resources/application.properties`:

```properties
spring.datasource.url=jdbc:mysql://localhost:3306/nome_do_banco?createDatabaseIfNotExist=true&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC
spring.datasource.username=root
spring.datasource.password=sua_senha
```

Inicie o servidor na porta `8080`:

```bash
mvn spring-boot:run
```

### 2. Cliente Web

Abra o arquivo `web/index.html` em qualquer navegador para acessar a interface web.

## Endpoints

## `POST /clients`
Endpoint que cadastra um novo cliente (e endereço opcional).

- `201 Created`: Cliente cadastrado com sucesso.
- `400 Bad Request`: Dados obrigatórios ausentes ou inválidos.
- `409 Conflict`: CPF ou e-mail já cadastrado.

## `GET /clients`
Retorna todos os clientes cadastrados.

- `200 OK`: Lista de clientes retornada com sucesso.

## `GET /clients/{clientId}`
Consulta os dados de um cliente específico.

- `200 OK`: Dados do cliente retornados.
- `404 Not Found`: O cliente não existe.

## `POST /clients/{clientId}/debts`
Endpoint que cadastra uma dívida vinculada a um cliente existente.

- `201 Created`: A dívida foi cadastrada no cliente.
- `400 Bad Request`: Dados da dívida inválidos.
- `404 Not Found`: O cliente não existe.

## `GET /clients/{clientId}/debts`
Endpoint para realizar a consulta das dívidas de um determinado cliente.

- `200 OK`: Retorna as dívidas do cliente (retorna `[]` caso não possua dívidas).
- `404 Not Found`: O cliente não existe.

## `GET /debts/{id}`
Endpoint que consulta os dados (JSON) de uma dívida específica.

- `200 OK`: Retorna os dados da dívida.
- `404 Not Found`: A dívida não existe.

## `PATCH /debts/{id}`
Endpoint que atualiza parcialmente uma dívida (ex.: status de `PENDING` para `PAID`).

- `200 OK`: A atualização foi feita corretamente.
- `400 Bad Request`: Dados de atualização inválidos.
- `404 Not Found`: A dívida não existe.

## `DELETE /debts/{id}`
Endpoint que deleta uma dívida existente.

- `204 No Content`: A dívida foi deletada.
- `404 Not Found`: A dívida não existe.

## `POST /debts/{id}/receipt`
Endpoint que cadastra (upload) um comprovante PDF (`multipart/form-data`, campo `file`) a uma dívida existente.

- `200 OK`: O upload foi feito corretamente.
- `400 Bad Request`: Arquivo ausente, vazio ou em formato diferente de PDF.
- `404 Not Found`: A dívida não existe.

## `GET /debts/{id}/receipt`
Endpoint que retorna o comprovante de pagamento (`application/pdf`) de uma dívida.

- `200 OK`: Retorna o comprovante da dívida.
- `404 Not Found`: A dívida ou o comprovante não existe.
## Testes

Para executar a suíte de testes automatizados:
```bash
mvn test
```