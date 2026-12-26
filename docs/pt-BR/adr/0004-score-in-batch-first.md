[English](../../adr/0004-score-in-batch-first.md) | **Português**

# 0004. Primeiro, escores em lote

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Um endpoint é a primeira ideia de muitos times. Ele traz máquinas à espera, um plantão e uma nova forma de falhar. No laboratório, perde 6.000 de 24.000 leituras em uma queda de seis horas.

## Decisão

Os escores são gravados como nova versão de uma tabela, conferidos e publicados com a troca de um ponteiro. Um endpoint entra quando fatos novos mudam decisões suficientes. O laboratório conta: 34 de 10.000 com 1% de clientes ativos, 1.652 com 50%.

## Opções recusadas

| Opção | Por que não |
|---|---|
| Um endpoint por modelo como padrão | Paga por uma prontidão que ninguém mediu |
| Sobrescrever a tabela | Uma execução ruim destrói a última boa resposta |
| Conferir só o número de linhas | Um modelo errado passa nessa conferência |

## Consequências

As respostas podem ter 30 horas após uma queda, e quem lê precisa ver a idade. Voltar atrás é uma gravação pequena.

## Sinal de que é hora de mudar

A contagem de decisões alteradas, multiplicada pelo custo de uma, supera o custo mensal do endpoint e do seu plantão.
