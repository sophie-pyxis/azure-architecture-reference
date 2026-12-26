[English](../00-baseline.md) | **Português**

# Base comum a todas as arquiteturas

**Decisão:** identidades em vez de segredos, caminhos privados até os dados, tudo como código e um dono por custo.

**Quando isto está errado:** um protótipo com dados fictícios e data para acabar. Mantenha só as tags e o alerta de orçamento.

![Um vínculo ausente deixa a aplicação de fora](../img/pt/00-baseline.svg)

## Quebre

O incidente comum com acesso privado não está na rede. Está no DNS. O endpoint aparece como "aprovado", o acesso público está desligado, e a aplicação recebe um **403** que parece problema de permissão. A zona de DNS privado não está vinculada à rede, e o nome ainda leva ao endereço público.

| Desenho | Aplicação | Estranho com uma chave roubada |
|---|---|---|
| Acesso público ligado | lê | lê |
| Private endpoint, zona sem vínculo | 403 | 403 |
| Private endpoint, zona vinculada | lê | 403 |

Código: [`private_access.py`](../../src/archlab/private_access.py). Na AWS, a mesma armadilha é a opção "private DNS names" de um interface endpoint, junto com DNS support e DNS hostnames na rede. No Google Cloud, é a zona do Cloud DNS para o endereço do Private Service Connect.

**O que o laboratório não mostra:** rotas, firewalls entre redes, servidores de DNS no seu data center e quanto tempo uma resposta antiga fica em cache.

## Recusado, e por quê

| Opção | Por que não, aqui |
|---|---|
| Connection strings em configurações | Vazam e ninguém as troca. Uma identidade gerenciada não tem segredo |
| Mudanças no portal | O próximo apply as remove ou falha |
| Uma assinatura para todos os ambientes | Um erro em desenvolvimento chega à produção |
| Acesso público com lista de endereços permitidos | Endereços mudam, e podem ser compartilhados por outros serviços do provedor na região |

## Perguntas para mentoria

1. Um fornecedor só aceita chave de API. Onde ela fica e quem a troca?
2. Quais três alertas você criaria no primeiro dia?
3. Como dar acesso à produção às 3 da manhã e provar o que foi feito?

O que uma boa resposta contém: [guia de mentoria](mentoring.md). Fontes: [referências](references.md).
