[English](../../adr/0001-labs-instead-of-diagrams.md) | **Português**

# 0001. Laboratórios em vez de diagramas

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

A primeira versão deste repositório tinha cinco documentos e sete figuras. Ela dizia "nada foi implantado". Dava para concordar ou discordar, mas não para conferir.

## Decisão

Cada arquitetura ganha um pequeno programa que mostra a propriedade que a justifica, quebra essa propriedade e mede a diferença. Os documentos continuam curtos e tiram os números de `docs/results.json`.

## Opções recusadas

| Opção | Por que não |
|---|---|
| Documentos melhores e mais figuras | Continuaria sem nada que o leitor possa quebrar |
| Uma implantação real com código de infraestrutura | Custa dinheiro, exige conta, e as pessoas confiariam nela sem rodar |
| Uma só aplicação grande de exemplo | É difícil enxergar quatro propriedades dentro de um mesmo programa |

## Consequências

Os números provam regras, não serviços. Cada documento diz o que o seu laboratório não mostra. Um teste reconstrói figuras e tabelas, então mudar o código obriga a mudar os documentos.

## Sinal de que é hora de mudar

Alguém faz uma pergunta que só um serviço real responde, e há quem pague por essa resposta todo mês.
