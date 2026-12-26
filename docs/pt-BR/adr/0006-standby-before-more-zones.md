[English](../../adr/0006-standby-before-more-zones.md) | **Português**

# 0006. A réplica do banco vem antes de mais zonas para a aplicação

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Diagramas mostram três zonas, e o dinheiro vai primeiro para a aplicação, porque é fácil de copiar. O laboratório perde a zona 1 por cinco minutos, a dez requisições por segundo.

## Decisão

O banco ganha uma réplica síncrona em outra zona antes de a aplicação ganhar a terceira cópia. O cliente repete a chamada com a mesma chave.

## Opções recusadas

| Opção | Por que não |
|---|---|
| Três zonas só para a aplicação | 3.000 requisições com falha, exatamente como com uma zona |
| Tudo em uma zona, com um bom backup | Certo para uma ferramenta interna. A queda dura o mesmo que a da zona |
| Uma segunda região primeiro | Cara, e não conserta um banco em uma só zona |

## Consequências

900 requisições com falha em vez de 3.000, ou nenhuma, com 90 segundos de espera. O desenho espalhado também perde 100 requisições quando cai uma zona sem o primário. A réplica quase dobra o custo do banco.

## Sinal de que é hora de mudar

A promessa ao cliente é mais curta que o tempo do failover. Então leituras de um cache ou uma segunda região ativa precisam sustentar os primeiros minutos.
