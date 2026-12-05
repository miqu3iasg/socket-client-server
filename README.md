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

## Tecnologias previstas

- **Python:** linguagem utilizada no desenvolvimento do cliente e do servidor.
- **Sockets TCP:** comunicação entre cliente e servidor.
- **CustomTkinter:** desenvolvimento da interface gráfica do cliente.
- **JSON:** formato utilizado na troca de mensagens.
- **MySQL:** sistema de gerenciamento do banco de dados.
