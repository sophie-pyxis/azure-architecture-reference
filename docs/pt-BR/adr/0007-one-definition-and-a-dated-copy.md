[English](../../adr/0007-one-definition-and-a-dated-copy.md) | **Português**

# 0007. Uma definição e uma cópia com idade à vista

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Três relatórios honestos mostram três receitas para a mesma região. Consultas diretas mandam cada clique ao warehouse e caem junto com ele.

## Decisão

A métrica é definida uma vez em um modelo semântico. Os relatórios leem uma cópia atualizada em horários fixos, que mostra a hora do número. Uma atualização que falha mantém a cópia antiga e dispara um alerta.

## Opções recusadas

| Opção | Por que não |
|---|---|
| Um modelo por relatório | As definições voltam a se separar |
| DirectQuery em tudo | 3.000 consultas em vez de 24 no dia do laboratório, e 1.000 cliques com erro |
| Uma cópia sem a hora | Quem lê não distingue um número antigo de um novo |
| Um cache compartilhado sem o papel na chave | 750 de 1.000 respostas são de outra pessoa |

## Consequências

As respostas podem ter três horas no laboratório. Uma definição errada está errada em todo lugar ao mesmo tempo; por isso, mudar o modelo pede revisão e publicação gradual.

## Sinal de que é hora de mudar

Uma decisão depende do número dos últimos minutos. Então só esse relatório usa consulta direta.
