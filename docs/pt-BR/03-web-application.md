[English](../03-web-application.md) | **Português**

# Aplicação web

**Decisão:** Container Apps, um banco relacional com réplica em outra zona e uma fila. Migrar para AKS quando o time souber nomear o que o Container Apps não faz.

**Quando isto está errado:** vocês já operam bem Kubernetes, ou precisam de operators próprios ou de controle dos nós.

![Um pedido, do clique à cobrança](../img/pt/03-web-application.svg)

## Quebre com as mãos

`python3 tasks.py up` abre a loja em <http://127.0.0.1:8130>. Compre algo, desligue a zona, a fila ou o worker, e compare pedidos aceitos com cobranças. O botão no alto troca o idioma.

## Três regras para dinheiro

| Regra | Falha no laboratório | Sem a regra | Com ela |
|---|---|---|---|
| Uma chave de idempotência por compra, enviada também ao provedor | 20 workers caem após cobrar | 220 cobranças para 200 pedidos | 200 |
| Um outbox: pedido e mensagem na mesma transação | a fila some durante 60 de 200 pedidos | 60 pedidos nunca são pagos | 0 |
| Um limite de entregas e uma fila de dead letters | 1 de 100 pedidos nunca poderá ser pago | 9 pedidos pagos, e tudo para | 99 |

![Pedido e outbox no mesmo banco](../img/pt/outbox.svg)

![Os estados de uma mensagem](../img/pt/message.svg)

Service Bus e SQS entregam ao menos uma vez. A detecção de duplicatas olha identificadores de mensagem por um tempo limitado. Ela não sabe se o seu worker cobrou o cartão antes de cair. Só a chave sabe.

O laboratório mantém as mensagens em ordem estrita. É o pior caso para uma mensagem impossível, e é o que você tem com sessions no Service Bus ou grupos no SQS FIFO. Em uma fila sem ordem, a mensagem ruim gasta tentativas e não bloqueia as outras por completo.

## Zonas: conte a parte mais lenta de substituir

![Requisições com falha por desenho](../img/pt/zones.svg)

Aplicação em três zonas e banco em uma: 3.000 requisições com falha, o mesmo que com tudo em uma zona. A réplica do banco reduz para 900. Quando cai outra zona, o desenho espalhado ainda perde 100 requisições que o concentrado não perde. Com nova tentativa e a mesma chave, ninguém falha, e a maior espera é de 90 segundos.

Duas configurações decidem isso antes da primeira implantação. A redundância de zona de um ambiente do Container Apps só pode ser escolhida na criação. Um PostgreSQL flexible server na camada Burstable não pode ter réplica de alta disponibilidade.

**O que o laboratório não mostra:** pools de conexão após um failover, a carga sobre as zonas que ficam, caches de DNS e o seu próprio tempo para detectar a falha.

## Recusado, e por quê

| Opção | Por que não, aqui |
|---|---|
| Microsserviços desde o primeiro dia | Chamadas de rede e versões entre times que ainda não existem |
| Cosmos DB pela flexibilidade | Certo para padrões de acesso conhecidos em grande escala. Joins e relatórios viram trabalho |
| Um cache desde o início | Acrescente quando uma consulta lenta for medida e não puder ser corrigida |
| Enviar a mensagem após o commit | Uma queda entre os dois passos perde o pedido sem nenhum erro |

## Perguntas para mentoria

1. O Service Bus entrega uma mensagem duas vezes. O que acontece com o pagamento?
2. A região caiu. O que você prometeu, e quanto custou?
3. Qual número faria você migrar para AKS?

O que uma boa resposta contém: [guia de mentoria](mentoring.md). Registros das decisões: [0005](adr/0005-outbox-key-and-delivery-limit.md), [0006](adr/0006-standby-before-more-zones.md). Fontes: [referências](references.md).
