[English](../../adr/0005-outbox-key-and-delivery-limit.md) | **Português**

# 0005. Outbox, chave e limite de entregas

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Um pedido passa por um banco, uma fila e um provedor de pagamento. Nenhuma transação cobre os três, e cada um pode falhar entre dois passos.

## Decisão

Três regras pequenas. O pedido e sua mensagem são gravados em uma transação (outbox). Cada compra tem uma chave que viaja até o provedor. Uma mensagem que falha dez vezes sai da fila e espera uma pessoa.

## Opções recusadas

| Opção | Por que não |
|---|---|
| Enviar a mensagem após o commit | 60 de 200 pedidos nunca são pagos quando a fila cai |
| Uma chave nova por tentativa | 20 cobranças a mais quando 20 workers caem |
| Confiar no "exatamente uma vez" da fila | Cobre a fila, não o cartão. E é limitado no tempo ou a uma região |
| Uma transação distribuída | O provedor de pagamento não participa dela |

## Consequências

O relay pode enviar uma mensagem duas vezes, e isso é inofensivo. O outbox precisa de limpeza. Alguém precisa ser dono das dead letters, ou o limite só esconde a perda.

## Sinal de que é hora de mudar

Os pedidos por segundo passam do que um relay consegue enviar em ordem. Então use o fluxo de mudanças do banco em vez de uma tabela consultada em intervalos.
