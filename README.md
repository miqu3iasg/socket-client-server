# Sistema de gerenciamento cliente-servidor via sockets

## Sobre o projeto

Este projeto consiste no desenvolvimento de um sistema **cliente-servidor em Python**, utilizando sockets TCP para permitir a comunicação entre duas aplicações executadas em computadores diferentes.

O sistema será desenvolvido como projeto final da disciplina, com foco na aplicação prática dos conceitos de comunicação em redes, arquitetura cliente-servidor e operações de manipulação de dados (CRUD).

**Professor:** Wild Barreto, eminentíssimo magnânimo doutor, grão-mestre das ciências computacionais, excelentíssimo guardião dos saberes tecnológicos e magnânimo arquiteto da virtude acadêmica, ó selvagem.

## Objetivo

O objetivo é transformar o projeto desenvolvido anteriormente em um sistema cliente-servidor, no qual o cliente será responsável pela interação com o usuário, enquanto o servidor ficará responsável pelo processamento das requisições e pelo gerenciamento dos dados.

A aplicação deverá implementar as quatro operações fundamentais de um CRUD:

- **Create:** cadastrar novos registros.
- **Read:** consultar e listar registros existentes.
- **Update:** atualizar registros.
- **Delete:** excluir registros.

A comunicação entre cliente e servidor será realizada por meio de sockets TCP, utilizando mensagens no formato JSON.

## Arquitetura

O sistema será dividido em três componentes principais:

### Cliente

Desenvolvido em Python com a biblioteca CustomTkinter, será responsável pela interface gráfica e pela interação com o usuário.

O cliente permitirá realizar as operações de cadastro, consulta, atualização e exclusão. Todas as solicitações serão enviadas ao servidor por meio de um socket TCP.

O cliente não terá acesso direto ao banco de dados. Toda operação envolvendo os dados deverá passar pelo servidor.

### Servidor

Desenvolvido em Python, será responsável por receber, interpretar e processar as requisições enviadas pelo cliente.

O servidor executará as operações solicitadas, realizará a comunicação com o banco de dados e enviará uma resposta ao cliente, indicando o resultado da operação ou uma eventual ocorrência de erro.

### Banco de dados

Será utilizado o MySQL para armazenar os registros do sistema.

O acesso ao banco de dados será exclusivo do servidor, que ficará responsável por executar as consultas e operações de manipulação dos dados.

### Comunicação entre os componentes

A comunicação seguirá o modelo cliente-servidor, utilizando o protocolo de transporte TCP.

As mensagens serão estruturadas no formato JSON, com cada mensagem ocupando uma única linha e sendo terminada pelo caractere `\n`. Para cada requisição recebida, o servidor deverá enviar uma resposta correspondente.

A arquitetura pode ser representada da seguinte maneira:

```mermaid
flowchart LR
    A["Cliente<br/>Python + CustomTkinter"]
    B["Servidor<br/>Python + Sockets TCP"]
    C[("Banco de dados<br/>MySQL")]

    A <-->|"Requisições e respostas<br/>JSON sobre TCP"| B
    B <-->|"Consultas e operações<br/>SQL"| C
```

Dessa forma, o cliente e o servidor poderão ser executados em computadores diferentes, comunicando-se pela rede. O servidor centralizará o processamento das requisições e o acesso aos dados, mantendo a separação de responsabilidades entre os componentes.

## Protocolo de comunicação

Esta seção define o contrato entre cliente e servidor. Qualquer alteração nela deve ser feita em conjunto pelos dois lados, pois afeta ambas as implementações.

### Transporte e formato das mensagens

| Característica | Definição                                 |
| -------------- | ----------------------------------------- |
| Transporte     | TCP                                       |
| Formato        | JSON (objeto)                             |
| Codificação    | UTF-8                                     |
| Delimitação    | Uma mensagem por linha, terminada em `\n` |
| Modelo         | Requisição e resposta, de forma síncrona  |

Regras gerais:

- Cada mensagem é um **único objeto JSON em uma só linha**, sem quebras de linha internas, e termina obrigatoriamente com `\n`. Esse caractere é o que indica onde a mensagem acaba, já que o TCP é um fluxo de bytes e não preserva os limites das mensagens.
- Para **cada requisição** o servidor envia **exatamente uma resposta**, com uma única exceção: a ação `sair`, que não tem resposta.
- O cliente envia uma requisição por vez e aguarda a resposta antes de enviar a próxima.
- Caracteres acentuados são enviados como UTF-8 puro (por exemplo, `"João"` e `"Serviço"`), sem escape `\uXXXX`.

### Ciclo de vida da conexão

1. O cliente abre a conexão TCP com o servidor (endereço e porta informados pelo usuário).
2. O cliente envia requisições e recebe uma resposta para cada uma, quantas vezes precisar.
3. O cliente envia `{"acao": "sair"}` e fecha a conexão. O servidor não responde e encerra a sessão.
4. Se o cliente fechar a conexão sem enviar `sair` (queda de rede, fechamento forçado), o servidor também encerra a sessão normalmente e continua atendendo os demais clientes.

O servidor atende **vários clientes ao mesmo tempo**. Os dados são compartilhados entre todos eles.

### Modelo de dados para agendamento

> Os modelos de dados ainda estão sendo revisados e podem ser alterados durante o decorrer do projeto. Essa é somente a estrutura inicial nessa primeira fase do processo de implementação. Os nomes das colunas abaixo refletem o `database/schema.sql`; a view `vw_agendamentos` expõe nomes amigáveis (`cliente`, `barbeiro`, `servico`, `data_agendamento`, `horario`, `status`) para o `listar`.

| Campo              | Tipo         | Descrição                                  |
| ------------------ | ------------ | ------------------------------------------ |
| `id`               | inteiro > 0  | Identificador único, gerado pelo servidor  |
| `cliente_id`       | inteiro > 0  | ID do cliente (FK para tabela `cliente`)   |
| `barbeiro_id`      | inteiro > 0  | ID do barbeiro (FK para tabela `barbeiro`) |
| `servico_id`       | inteiro > 0  | ID do serviço (FK para tabela `servico`)   |
| `data_agendamento` | texto (DATE) | Data do agendamento                        |
| `horario`          | texto (TIME) | Hora do agendamento                        |
| `pagamento`        | texto        | `APOS_CORTE` ou `PIX_ONLINE`               |
| `observacao`       | texto        | Texto livre, opcional                      |
| `status`           | texto        | `AGENDADO` ou `ATENDIDO`                   |

O `id` é sempre atribuído pelo servidor. O cliente nunca o envia no cadastro.

### Estrutura das requisições

Toda requisição é um objeto com o campo `acao` e, conforme a ação, os campos `id` e/ou `dados`:

| Campo   | Obrigatório em         | Descrição                                                                                                                       |
| ------- | ---------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `acao`  | todas                  | Nome da operação: `listar`, `criar`, `atualizar`, `excluir` ou `sair`                                                           |
| `id`    | `atualizar`, `excluir` | Inteiro maior que zero                                                                                                          |
| `dados` | `criar`                | Objeto com `cliente_id`, `barbeiro_id`, `servico_id`, `data_agendamento`, `horario`, `pagamento` e, opcionalmente, `observacao` |
| `dados` | `atualizar`            | Objeto com `status` (`AGENDADO` ou `ATENDIDO`)                                                                                  |
| `dados` | `listar`               | Objeto com `cliente_id`                                                                                                         |

### Estrutura das respostas

Toda resposta é um objeto com o campo `status`, que vale `"ok"` ou `"erro"`.

**Sucesso:**

```json
{"status": "ok", "dados": ...}
```

ou, quando não há dados a devolver:

```json
{ "status": "ok", "mensagem": "Texto descritivo" }
```

**Erro:**

```json
{ "status": "erro", "mensagem": "Texto descritivo do problema" }
```

A `mensagem` de erro é pensada para ser exibida diretamente ao usuário final.

### Operações

#### `listar`

Retorna os agendamentos cadastrados, filtrados pelo cliente informado em `dados.cliente_id`.

Requisição:

```json
{ "acao": "listar", "dados": { "cliente_id": 1 } }
```

Resposta (lista vazia quando não há registros):

```json
{
    "status": "ok",
    "dados": [
        {
            "id": 1,
            "cliente": "Ana",
            "servico": "Corte",
            "data": "10/12/2026",
            "hora": "14:00"
        },
        {
            "id": 2,
            "cliente": "João",
            "servico": "Barba",
            "data": "10/12/2026",
            "hora": "15:00"
        }
    ]
}
```

#### `criar`

Cadastra um novo agendamento. Devolve o registro criado, já com o `id`.

Requisição:

```json
{
    "acao": "criar",
    "dados": {
        "cliente_id": 1,
        "barbeiro_id": 1,
        "servico_id": 1,
        "data_agendamento": "2026-12-10",
        "horario": "14:00",
        "pagamento": "PIX_ONLINE",
        "observacao": null
    }
}
```

Resposta:

```json
{
    "status": "ok",
    "dados": {
        "id": 1,
        "cliente_id": 1,
        "barbeiro_id": 1,
        "servico_id": 1,
        "data_agendamento": "2026-12-10",
        "horario": "14:00",
        "pagamento": "PIX_ONLINE",
        "observacao": null,
        "status": "AGENDADO"
    }
}
```

#### `atualizar`

Altera o `status` de um agendamento existente (`AGENDADO` ou `ATENDIDO`). Devolve o registro atualizado.

Requisição:

```json
{
    "acao": "atualizar",
    "id": 1,
    "dados": {
        "status": "ATENDIDO"
    }
}
```

Resposta:

```json
{
    "status": "ok",
    "dados": {
        "id": 1,
        "cliente_id": 1,
        "barbeiro_id": 1,
        "servico_id": 1,
        "data_agendamento": "2026-12-10",
        "horario": "14:30",
        "pagamento": "PIX_ONLINE",
        "observacao": null,
        "status": "ATENDIDO"
    }
}
```

#### `excluir`

Remove um agendamento pelo `id`.

Requisição:

```json
{ "acao": "excluir", "id": 1 }
```

Resposta:

```json
{ "status": "ok", "mensagem": "Agendamento 1 excluído." }
```

#### `sair`

Informa ao servidor que o cliente vai encerrar a conexão. **Não há resposta.**

Requisição:

```json
{ "acao": "sair" }
```

### Tratamento de erros

O servidor valida todas as requisições, mesmo que o cliente já faça validações próprias, e responde com `status: "erro"` em vez de encerrar a conexão ou falhar. Depois de uma resposta de erro, a conexão continua aberta e o cliente pode enviar novas requisições.

| Situação                                                    | Exemplo de mensagem                       |
| ----------------------------------------------------------- | ----------------------------------------- |
| Linha que não é um JSON válido                              | `JSON inválido.`                          |
| JSON válido, mas que não é um objeto                        | `Requisição inválida.`                    |
| Ação ausente ou desconhecida                                | `Ação desconhecida: 'abc'.`               |
| `dados` ausente ou que não é um objeto                      | `Campo 'dados' ausente ou inválido.`      |
| Campo obrigatório vazio ou ausente                          | `O campo 'cliente' não pode ficar vazio.` |
| `id` ausente, não inteiro ou menor ou igual a zero          | `ID inválido.`                            |
| `id` sem registro correspondente                            | `Agendamento 99 não encontrado.`          |
| Falha interna do servidor (por exemplo, banco indisponível) | `Erro interno do servidor.`               |

As mensagens acima são exemplos. O que o cliente deve tratar de forma fixa é o campo `status`, e não o texto da `mensagem`.

### Exemplo de sessão

As linhas abaixo mostram o que trafega pela rede (`C →` é o cliente enviando, `S →` é o servidor respondendo):

```text
C → {"acao":"criar","dados":{"cliente_id":1,"barbeiro_id":1,"servico_id":1,"data_agendamento":"2026-12-10","horario":"14:00","pagamento":"PIX_ONLINE","observacao":null}}
S → {"status":"ok","dados":{"id":1,"cliente_id":1,"barbeiro_id":1,"servico_id":1,"data_agendamento":"2026-12-10","horario":"14:00","pagamento":"PIX_ONLINE","observacao":null,"status":"AGENDADO"}}
C → {"acao":"listar","dados":{"cliente_id":1}}
S → {"status":"ok","dados":[{"id":1,"cliente":"Ana","servico":"Corte","barbeiro":"Beto","data_agendamento":"2026-12-10","horario":"14:00","status":"AGENDADO"}]}
C → {"acao":"excluir","id":99}
S → {"status":"erro","mensagem":"Agendamento 99 não encontrado."}
C → {"acao":"sair"}
```

## Tecnologias previstas

- **Python:** linguagem utilizada no desenvolvimento do cliente e do servidor.
- **Sockets TCP:** comunicação entre cliente e servidor.
- **CustomTkinter:** desenvolvimento da interface gráfica do cliente.
- **JSON:** formato utilizado na troca de mensagens.
- **MySQL:** sistema de gerenciamento do banco de dados.

## Como executar

### Pré-requisitos

- Python 3.10+
- `pip` e `venv`
- MySQL instalado localmente

### 1. Instalar as dependências

A partir da raiz do projeto, crie e ative um ambiente virtual:

```bash
python -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

pip install -r requirements.txt
```

As dependências estão em `requirements.txt`: `python-dotenv`, `mysql-connector-python` e `customtkinter`.

### 2. Criar o banco de dados

Tenha um MySQL disponível (instalado localmente, por exemplo). Em seguida, crie o banco e as tabelas executando o schema:

```bash
mysql -u root -p socket_db < database/schema.sql
```

Opcionalmente, populado com dados de teste:

```bash
mysql -u root -p socket_db < database/seed.sql
```

O schema cria o banco `socket_db` com as tabelas `cliente`, `barbeiro`, `servico`, `agendamento` e a view `vw_agendamentos`.

### 3. Configurar as variáveis de ambiente

Copie o exemplo para um arquivo `.env` e preencha com os seus valores:

```bash
cp .env.example .env
```

O arquivo `.env` **não** é versionado (já consta no `.gitignore`). Preencha pelo menos:

```
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_DATABASE=socket_db
MYSQL_USER=seu_usuario
MYSQL_PASSWORD=minha_senha
```

O servidor lê essas variáveis via `python-dotenv` e só o servidor acessa o MySQL; o cliente nunca se conecta ao banco.

### 4. Rodar o servidor

A partir da raiz do projeto:

```bash
python -m server.server
```

O servidor escuta em `0.0.0.0:5000`. Para a apresentação em dois computadores, mostre o IP da máquina (ex. `ipconfig` no Windows) para que o cliente se conecte por ele. O firewall do Windows pode bloquear o Python na primeira execução.

> **Por que não `python server/server.py`?** Esse comando falha com `ModuleNotFoundError: repository`, pois o Python não encontra o pacote `repository` ao executar o arquivo diretamente. Sempre use `python -m server.server` a partir da raiz.

Encerre o servidor com `Ctrl+C`; o encerramento é feito de forma limpa.

### 5. Rodar o cliente

```bash
python client/tela_cliente.py
```

O cliente abre uma tela em CustomTkinter. Informe o IP e a porta do servidor e clique em **Conectar**. Em seguida, use as abas **Criar**, **Listar**, **Atualizar** e **Remover** para realizar o CRUD. Toda operação trafega pelo socket TCP; se o servidor estiver desligado ou responder com erro, a tela mostra um aviso sem fechar o programa.

### 6. Testar sem o cliente (netcat)

O servidor pode ser testado isoladamente com `nc`, digitando cada requisição JSON seguida de Enter:

```bash
nc IP_DO_SERVIDOR 5000
```

Exemplos de mensagens (cada uma terminada com `\n`, ou seja, pressionando Enter):

```text
{"acao":"criar","dados":{"cliente_id":1,"barbeiro_id":1,"servico_id":1,"data_agendamento":"2026-12-10","horario":"14:00","pagamento":"PIX_ONLINE","observacao":null}}
{"acao":"listar","dados":{"cliente_id":1}}
{"acao":"atualizar","id":1,"dados":{"status":"ATENDIDO"}}
{"acao":"excluir","id":1}
{"acao":"sair"}
```

Para cada requisição (exceto `sair`), o servidor responde com exatamente uma linha JSON.

### 7. Apresentação em dois computadores

1. Inicie o servidor em um computador e mostre o IP da máquina (`ipconfig` no Windows).
2. Conecte o cliente pelo outro computador, informando esse IP e a porta `5000`.
3. Faça o CRUD completo com o terminal do servidor visível, mostrando cada pedido recebido e o resultado.
4. Mostre os dados gravados no MySQL.
5. Mostre um erro sendo tratado (por exemplo, servidor desligado ou requisição inválida).
