---
title: Diretrizes de Pull Requests
tags:
    - documentação
lang: pt-BR
---

# Diretrizes de Pull Requests

Rapaziada, esse arquivo explica como devemos criar e organizar nossos Pull Requests (PRs) durante o desenvolvimento do projeto. A ideia é simples, antes de juntar nossas alterações na branch principal (`main`), devemos abrir um PR para que o outro integrante possa revisar o que foi feito.

Isso ajuda a evitar conflitos, identificar possíveis erros e manter o código organizado. Além disso, permite que os dois integrantes acompanhem as alterações feitas no projeto.

## 1. O que é um Pull Request?

Um Pull Request é uma solicitação para integrar as alterações de uma branch em outra.

Por exemplo, quando alguém termina uma funcionalidade na branch `feat/tela-cadastro`, pode abrir um PR solicitando que essas alterações sejam adicionadas à `main`.

Antes da integração, o outro integrante poderá analisar o código, deixar comentários e solicitar ajustes, caso necessário.

## 2. Template de Pull Request

O template ficará localizado em:

```text
.github/PULL_REQUEST_TEMPLATE.md
```

O GitHub utilizará esse arquivo automaticamente ao criar novos Pull Requests no repositório.

Ao abrir um PR, preencha as seções do template. Não deixe informações importantes sem explicação. Caso alguma seção não se aplique à alteração, informe isso brevemente.

O template serve como um checklist para garantir que o autor explique o que foi alterado e como verificou o funcionamento.

## 3. Princípios

1. **Uma responsabilidade por PR:** cada PR deve tratar de uma funcionalidade, correção ou alteração específica. Evite misturar assuntos diferentes.
2. **Pequenos:** procure manter os PRs objetivos e fáceis de revisar. Alterações muito grandes devem ser divididas quando possível.
3. **Descritivos:** a descrição deve explicar o que foi alterado, por que a mudança foi feita e como ela pode ser testada.
4. **Testados:** antes de solicitar a revisão, verifique se as alterações funcionam corretamente.
5. **Revisados:** sempre que possível, peça ao outro integrante para revisar suas alterações antes de integrá-las à `main`.

## 4. Título do Pull Request

O título deve seguir o mesmo padrão utilizado nas mensagens de commit (Conventional Commits):

```text
<tipo>(<escopo>): <descrição>
```

Exemplos:

```text
feat(cliente): adiciona formulário de cadastro
fix(servidor): corrige tratamento de requisições inválidas
feat(protocolo): implementa comunicação TCP
docs: atualiza documentação da arquitetura
```

Utilize os mesmos tipos e escopos definidos no arquivo de diretrizes de commits.

O título deve ser curto e descrever claramente a principal alteração do PR.

## 5. Descrição do Pull Request

Ao preencher a descrição, explique os pontos principais da alteração.

| Seção           | O que escrever                                                                              |
| --------------- | ------------------------------------------------------------------------------------------- |
| **Resumo**      | Explique brevemente o que foi feito e qual era o objetivo da alteração.                     |
| **Alterações**  | Liste as principais mudanças realizadas.                                                    |
| **Como testar** | Explique como verificar se a alteração funciona corretamente.                               |
| **Observações** | Informe detalhes importantes, limitações ou possíveis impactos em outras partes do projeto. |

Não é necessário escrever textos longos. O importante é fornecer informações suficientes para que o outro integrante entenda a alteração sem precisar investigar todo o código primeiro.

## 6. Checklist antes de abrir um PR

Antes de solicitar uma revisão, confira:

- [ ] O título segue o padrão Conventional Commits.
- [ ] O PR trata de uma alteração específica.
- [ ] O código foi revisado pelo próprio autor.
- [ ] As alterações foram testadas.
- [ ] O cliente e o servidor continuam compatíveis, quando a mudança envolver a comunicação entre eles.
- [ ] A documentação foi atualizada, quando necessário.
- [ ] Nenhuma senha, credencial ou informação sensível foi adicionada.
- [ ] Arquivos desnecessários, como `venv/`, `__pycache__/` e arquivos temporários, não foram incluídos.
- [ ] Os commits seguem as diretrizes do projeto.

## 7. Revisão dos Pull Requests

A revisão deve verificar se as alterações estão corretas e se seguem a organização definida para o projeto.

Durante a revisão, observe principalmente:

- **Funcionamento:** a alteração faz o que foi proposto?
- **Organização:** o código está estruturado e segue os padrões do projeto?
- **Integração:** a mudança afeta o funcionamento do cliente, servidor ou banco de dados?
- **Erros:** existem possíveis falhas ou casos que não foram tratados?
- **Documentação:** as informações continuam atualizadas?

Caso encontre algum problema, deixe um comentário explicando o que precisa ser corrigido.

O autor deve responder aos comentários, realizar os ajustes necessários e solicitar uma nova revisão.

Atenção: a revisão é sobre o código, não sobre quem escreveu. O objetivo é melhorar o projeto em conjunto.

## 8. Integração das alterações

Depois que o PR for revisado e os ajustes necessários forem realizados, as alterações poderão ser integradas à branch `main`.

Algumas recomendações:

- Não integre alterações que ainda apresentem erros conhecidos.
- Resolva os comentários pendentes antes da integração.
- Evite integrar PRs que dependam de outras alterações ainda não integradas.
- Após a integração, a branch utilizada no desenvolvimento pode ser excluída.

**Objetivo:** manter um processo de desenvolvimento organizado, permitindo que os integrantes revisem as alterações uns dos outros antes de integrá-las ao projeto principal.
