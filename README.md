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

> Os modelos de dados ainda estão sendo revisados e podem ser alterados durante o decorrer do projeto. Essa é somente a estrutura inicial nessa primeira fase do processo de implementação.

| Campo     | Tipo        | Descrição                                 |
| --------- | ----------- | ----------------------------------------- |
| `id`      | inteiro > 0 | Identificador único, gerado pelo servidor |
| `cliente` | texto       | Nome do cliente                           |
| `servico` | texto       | Serviço contratado                        |
| `data`    | texto       | Data do agendamento                       |
| `hora`    | texto       | Hora do agendamento                       |

O `id` é sempre atribuído pelo servidor. O cliente nunca o envia no cadastro.

### Estrutura das requisições

Toda requisição é um objeto com o campo `acao` e, conforme a ação, os campos `id` e/ou `dados`:

| Campo   | Obrigatório em         | Descrição                                                             |
| ------- | ---------------------- | --------------------------------------------------------------------- |
| `acao`  | todas                  | Nome da operação: `listar`, `criar`, `atualizar`, `excluir` ou `sair` |
| `id`    | `atualizar`, `excluir` | Inteiro maior que zero                                                |
| `dados` | `criar`, `atualizar`   | Objeto com `cliente`, `servico`, `data` e `hora`, todos não vazios    |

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

Retorna todos os agendamentos cadastrados.

Requisição:

```json
{ "acao": "listar" }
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
        "cliente": "Ana",
        "servico": "Corte",
        "data": "10/12/2026",
        "hora": "14:00"
    }
}
```

Resposta:

```json
{
    "status": "ok",
    "dados": {
        "id": 1,
        "cliente": "Ana",
        "servico": "Corte",
        "data": "10/12/2026",
        "hora": "14:00"
    }
}
```

#### `atualizar`

Substitui os dados de um agendamento existente. Todos os campos de `dados` são obrigatórios, mesmo os que não mudaram. Devolve o registro atualizado.

Requisição:

```json
{
    "acao": "atualizar",
    "id": 1,
    "dados": {
        "cliente": "Ana",
        "servico": "Corte e barba",
        "data": "10/12/2026",
        "hora": "14:30"
    }
}
```

Resposta:

```json
{
    "status": "ok",
    "dados": {
        "id": 1,
        "cliente": "Ana",
        "servico": "Corte e barba",
        "data": "10/12/2026",
        "hora": "14:30"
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
C → {"acao":"criar","dados":{"cliente":"Ana","servico":"Corte","data":"10/12/2026","hora":"14:00"}}
S → {"status":"ok","dados":{"id":1,"cliente":"Ana","servico":"Corte","data":"10/12/2026","hora":"14:00"}}
C → {"acao":"excluir","id":99}
S → {"status":"erro","mensagem":"Agendamento 99 não encontrado."}
C → {"acao":"listar"}
S → {"status":"ok","dados":[{"id":1,"cliente":"Ana","servico":"Corte","data":"10/12/2026","hora":"14:00"}]}
C → {"acao":"sair"}
```

## Tecnologias previstas

- **Python:** linguagem utilizada no desenvolvimento do cliente e do servidor.
- **Sockets TCP:** comunicação entre cliente e servidor.
- **CustomTkinter:** desenvolvimento da interface gráfica do cliente.
- **JSON:** formato utilizado na troca de mensagens.
- **MySQL:** sistema de gerenciamento do banco de dados.
