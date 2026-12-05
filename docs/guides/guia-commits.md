---
title: Diretrizes de Commits
tags:
    - documentação
lang: pt-BR
---

# Diretrizes de Commits

Fala rapaziada, esse arquivo aqui define como devemos fazer nossos commits durante o desenvolvimento do projeto. A ideia é manter tudo organizado, facilitar o entendimento das alterações e permitir que qualquer pessoa do grupo consiga acompanhar o que foi feito por cada integrante. Esse aqui é o padrão que a gente usa no mercado.

# 1. Princípios

1. **Pequenos:** cada commit deve representar uma única alteração lógica. Evite agrupar várias mudanças diferentes.
2. **Frequentes:** faça commits sempre que concluir uma parte coerente do trabalho. Não acumule muitas alterações antes de registrar o progresso.
3. **Descritivos:** a mensagem deve deixar claro o que foi alterado.
4. **Organizados:** evite enviar código que você sabe que está quebrado ou que impede o funcionamento do projeto.
5. **Separados por responsabilidade:** alterações no cliente, servidor, protocolo e documentação devem ser organizadas de acordo com o que foi modificado.

## 2. Formato

As mensagens devem seguir esta estrutura:

```text
<tipo>(<escopo>): <descrição>

<explicação opcional>
```

- **Tipo:** indica a natureza da alteração.
- **Escopo:** indica a parte do projeto que foi modificada.
- **Descrição:** resume o que foi feito.

A descrição deve:

- Começar com letra minúscula.
- Utilizar o tempo imperativo (ex.: `adiciona`, `corrige`, `implementa`).
- Ser curta e objetiva.
- Não terminar com ponto final.
- Preferencialmente ter até 72 caracteres.

A explicação adicional é opcional. Utilize-a quando a alteração precisar de mais contexto, principalmente para explicar por que algo foi modificado.

## 3. Tipos de commit

| Tipo       | Quando utilizar                                                                                |
| ---------- | ---------------------------------------------------------------------------------------------- |
| `feat`     | Adição de uma nova funcionalidade.                                                             |
| `fix`      | Correção de um erro ou comportamento inesperado.                                               |
| `docs`     | Alterações na documentação, como README e comentários.                                         |
| `refactor` | Reorganização do código sem alterar seu comportamento.                                         |
| `test`     | Criação ou alteração de testes.                                                                |
| `style`    | Alterações de formatação, espaços e organização visual do código, sem mudar seu funcionamento. |
| `build`    | Alterações nas dependências ou ferramentas de construção do projeto.                           |
| `chore`    | Tarefas gerais de manutenção que não se encaixam nos outros tipos.                             |

## 4. Escopos

O escopo identifica a parte do projeto afetada pela alteração.

Utilize, preferencialmente, os seguintes escopos:

| Escopo      | Área                                                            |
| ----------- | --------------------------------------------------------------- |
| `cliente`   | Interface gráfica e funcionalidades do cliente.                 |
| `servidor`  | Processamento de requisições e lógica do servidor.              |
| `protocolo` | Comunicação entre cliente e servidor, incluindo mensagens JSON. |
| `banco`     | Integração com o MySQL e operações no banco de dados.           |
| `docs`      | Documentação do projeto.                                        |
| `config`    | Configurações e dependências do projeto.                        |

O escopo deve corresponder a área principal afetada. Caso não seja necessário ou a alteração envolva várias áreas, ele pode ser omitido.

## 5. Exemplos

### Bons commits

Adição de uma funcionalidade:

```text
feat(cliente): adiciona formulário de cadastro
```

Correção de um erro:

```text
fix(servidor): trata requisições com JSON inválido
```

Alteração no protocolo:

```text
feat(protocolo): adiciona campo de identificação nas respostas
```

Alteração na documentação:

```text
docs: documenta a arquitetura no README
```

Reorganização do código:

```text
refactor(servidor): separa as operações do CRUD
```

Criação de testes:

```text
test(banco): adiciona testes para exclusão de registros
```

Quando necessário, adicione uma explicação:

```text
fix(servidor): trata conexões encerradas pelo cliente

A conexão encerrada inesperadamente provocava uma exceção
que interrompia o processamento do servidor.

Adiciona o tratamento adequado para permitir que o servidor
continue aguardando novas conexões.
```

### Maus commits

Evite mensagens genéricas ou que agrupem alterações diferentes:

```text
atualizações
corrige bug
mudanças no projeto
WIP
```

Também evite:

```text
feat(cliente): adiciona cadastro e corrige erro no servidor
```

Nesse caso, existem duas alterações diferentes, que devem ser registradas em commits separados.

## 6. Boas práticas

- Faça commits após concluir uma alteração coerente.
- Antes de fazer um commit, revise os arquivos modificados.
- Evite incluir arquivos que não pertencem ao projeto, como ambientes virtuais (`venv/`), arquivos temporários e `__pycache__/`.
- Nunca inclua senhas, credenciais ou informações sensíveis nos commits.
- Não misture alterações de formatação com modificações na lógica do programa.
- Quando modificar o protocolo de comunicação, verifique se as mudanças são compatíveis entre cliente e servidor.
- Sempre que possível, teste a parte modificada antes de enviar o commit.

## 7. Nome das branches

Para manter a organização do trabalho, utilize o seguinte padrão:

```text
<tipo>/<descrição-curta>
```

Exemplos:

```text
feat/tela-cadastro
feat/comunicacao-tcp
fix/tratamento-json
docs/readme-inicial
refactor/operacoes-crud
```

Utilize nomes curtos, em letras minúsculas e separados por hífens.

**Objetivo:** manter um histórico de desenvolvimento organizado, facilitando a identificação das alterações e o acompanhamento da contribuição de cada integrante do grupo.
